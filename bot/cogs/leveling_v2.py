"""
XP, LEVELS, VOICE TIME & REWARDS SYSTEM V2 - FIXED
Now integrated with economy - earn coins on levelup!

FIXES:
- Better exception logging
- Proper config defaults
- In-memory voice tracking documented as short-lived
"""

from __future__ import annotations

import logging
import math
import time
from datetime import datetime, timezone
from typing import TYPE_CHECKING

import discord
from discord import app_commands
from discord.ext import commands, tasks

from bot.embeds import err_embed, level_embed, ok_embed, SUCCESS, GOLD
from bot.i18n import t
from bot.modules_util import module_enabled

if TYPE_CHECKING:
    from bot.core import NotaBot

log = logging.getLogger("notabot.leveling")

# In-memory voice join times: (guild_id, user_id) -> datetime UTC
# NOTE: This dict is cleared on bot restart and used for XP calculation
# It's not persisted - voice time records are stored in DB
_voice_join: dict[tuple[int, int], datetime] = {}

# XP/LEVEL FORMULAS
def level_from_xp(xp: int) -> int:
    if xp <= 0:
        return 1
    return max(1, int(math.sqrt(xp / 100.0)) + 1)

def xp_for_level(level: int) -> int:
    if level <= 1:
        return 0
    return (level - 1) ** 2 * 100

def xp_to_next_level(current_xp: int) -> int:
    """XP needed to reach next level"""
    current_level = level_from_xp(current_xp)
    next_level_xp = xp_for_level(current_level + 1)
    return next_level_xp - current_xp

# REWARDS CONST
LEVELUP_COINS = 50  # Coins awarded per level
LEVELUP_XP_BONUS = 0  # Bonus XP (if economy unlocks boosts)

class LevelingV2Cog(commands.Cog):
    """Leveling system with voice tracking & coin rewards"""
    
    def __init__(self, bot: NotaBot) -> None:
        self.bot = bot
        self._voice_task.start()

    def cog_unload(self) -> None:
        self._voice_task.cancel()

    async def _lang(self, g: discord.Guild) -> str:
        return await self.bot.db.get_guild_language(g.id)

    @tasks.loop(minutes=1)
    async def _voice_task(self) -> None:
        """Award voice XP every minute while in voice"""
        for key in list(_voice_join.keys()):
            guild_id, user_id = key
            guild = self.bot.get_guild(guild_id)
            if not guild:
                continue
            
            member = guild.get_member(user_id)
            if not member or not member.voice or not member.voice.channel:
                continue
            
            if not await module_enabled(self.bot.db, guild_id, "leveling"):
                continue
            
            cfg = await self.bot.db.get_level_config(guild_id)
            per_min = float(cfg.get("vocal_xp_per_min") or 5.0)
            
            # Apply double XP if active (don't stack with role boosts)
            has_double_xp = await self.bot.db.has_active_double_xp(guild_id, user_id)
            if has_double_xp:
                per_min *= 2.0
            else:
                # Apply role boosts only if no double XP active
                boosts = await self.bot.db.get_mention_boosts(guild_id)
                for role_id, multiplier in boosts:
                    if any(r.id == role_id for r in member.roles):
                        per_min = min(per_min * multiplier, per_min * 2.0)  # Cap at 2x multiplier
                        break
            
            row = await self.bot.db.get_level_row(guild_id, user_id)
            old_lvl = level_from_xp(int(row.get("xp") or 0))
            new_xp = await self.bot.db.add_level_xp(guild_id, user_id, int(per_min))
            new_lvl = level_from_xp(new_xp)
            
            if new_lvl > old_lvl:
                await self._on_levelup(guild, member, new_lvl, old_lvl)

    @_voice_task.before_loop
    async def _before_voice(self) -> None:
        await self.bot.wait_until_ready()

    async def _on_levelup(
        self,
        guild: discord.Guild,
        member: discord.Member,
        new_level: int,
        old_level: int,
    ) -> None:
        """Handle levelup - announce & give rewards"""
        guild_id = guild.id
        user_id = member.id
        
        # Get config with proper defaults
        cfg = await self.bot.db.get_level_config(guild_id)
        if not cfg.get("levelup_enabled", 1):  # Default to enabled
            return
        
        # Send levelup message
        msg_template = cfg.get("levelup_message") or "🎉 {user} reached **level {level}**!"
        ch_id = cfg.get("levelup_channel_id")
        channel = guild.get_channel(ch_id) if ch_id else None
        
        if isinstance(channel, discord.TextChannel):
            try:
                text = str(msg_template).format(user=member.mention, level=new_level, guild=guild.name)
                await channel.send(embed=level_embed("🎉 Level Up!", text, color=SUCCESS))
            except (discord.HTTPException, KeyError) as e:
                # Log error but don't crash
                log.warning(f"Cannot send levelup message to {ch_id}: {e}")
        
        # Award coins per level gained
        levels_gained = new_level - old_level
        coin_reward = LEVELUP_COINS * levels_gained
        
        try:
            # Get economy config
            econ_cfg = await self.bot.db.get_economy_config(guild_id)
            currency_symbol = econ_cfg.get("currency_symbol", "🪙")
            currency_name = econ_cfg.get("currency_name", "coin")
            
            # Add coins
            w = await self.bot.db.get_wallet(guild_id, user_id)
            current_balance = int(w.get("balance") or 0)
            new_balance = max(0, min(100_000_000, current_balance + coin_reward))
            await self.bot.db.set_balance(guild_id, user_id, new_balance)
        except Exception as e:
            # FIXED: Better error logging
            log.error(f"Failed to award levelup coins to {user_id}: {e}")
        
        # Try to assign level-based roles
        try:
            reward_role_id = await self.bot.db.get_level_reward_role(guild_id, new_level)
            if reward_role_id:
                reward_role = guild.get_role(reward_role_id)
                if reward_role and member:
                    if reward_role not in member.roles:
                        try:
                            await member.add_roles(reward_role)
                        except discord.Forbidden:
                            pass
        except Exception as e:
            log.error(f"Failed to assign level role to {user_id}: {e}")

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message) -> None:
        """Award message XP with cooldown"""
        if message.author.bot or not message.guild:
            return
        
        guild_id = message.guild.id
        user_id = message.author.id
        
        if not await module_enabled(self.bot.db, guild_id, "leveling"):
            return
        
        cfg = await self.bot.db.get_level_config(guild_id)
        cooldown_secs = float(cfg.get("msg_cooldown") or 60.0)
        
        # Check cooldown
        last = await self.bot.db.get_msg_cooldown(guild_id, user_id)
        now = time.monotonic()
        if last is not None and (now - last) < cooldown_secs:
            return
        
        await self.bot.db.set_msg_cooldown(guild_id, user_id, now)
        
        # Award XP
        add_xp = int(cfg.get("msg_xp") or 15)
        
        # Apply double XP if active
        if await self.bot.db.has_active_double_xp(guild_id, user_id):
            add_xp = int(add_xp * 2)
        
        # Apply role boosts
        member = message.guild.get_member(user_id)
        if member:
            boosts = await self.bot.db.get_mention_boosts(guild_id)
            for role_id, multiplier in boosts:
                if any(r.id == role_id for r in member.roles):
                    add_xp = int(add_xp * multiplier)
                    break
        
        # Check levelup
        old = await self.bot.db.get_level_row(guild_id, user_id)
        old_lvl = level_from_xp(int(old.get("xp") or 0))
        new_xp = await self.bot.db.add_level_xp(guild_id, user_id, add_xp)
        new_lvl = level_from_xp(new_xp)
        
        if new_lvl > old_lvl and message.guild:
            m = message.guild.get_member(user_id)
            if m:
                await self._on_levelup(message.guild, m, new_lvl, old_lvl)

    @commands.Cog.listener()
    async def on_voice_state_update(
        self,
        member: discord.Member,
        before: discord.VoiceState,
        after: discord.VoiceState,
    ) -> None:
        """Track voice join/leave for XP calculation"""
        if member.bot:
            return
        
        gid = member.guild.id
        uid = member.id
        key = (gid, uid)

        if before.channel is None and after.channel is not None:
            # User joined voice
            _voice_join[key] = datetime.now(timezone.utc)
        
        elif before.channel is not None and after.channel is None:
            # User left voice
            start = _voice_join.pop(key, None)
            if start:
                seconds = int((datetime.now(timezone.utc) - start).total_seconds())
                if seconds > 0:
                    await self.bot.db.add_voice_seconds(gid, uid, seconds)
        
        elif before.channel is not None and after.channel is not None and before.channel != after.channel:
            # User switched voice channels
            start = _voice_join.get(key)
            if start:
                seconds = int((datetime.now(timezone.utc) - start).total_seconds())
                if seconds > 0:
                    await self.bot.db.add_voice_seconds(gid, uid, seconds)
            _voice_join[key] = datetime.now(timezone.utc)

    # ========================================================================
    # COMMANDS
    # ========================================================================

    @app_commands.command(name="rank", description="🏆 Show your rank & XP progress")
    @app_commands.describe(member="Member to inspect (default: you)")
    async def rank_cmd(
        self,
        interaction: discord.Interaction,
        member: discord.Member | None = None,
    ) -> None:
        assert interaction.guild
        
        m = member or interaction.user
        assert isinstance(m, discord.Member)
        
        row = await self.bot.db.get_level_row(interaction.guild.id, m.id)
        xp = int(row.get("xp") or 0)
        vs = int(row.get("voice_seconds") or 0)
        lvl = level_from_xp(xp)
        
        # Get rank
        rows = await self.bot.db.leaderboard(interaction.guild.id, 999)
        rank = next((i + 1 for i, r in enumerate(rows) if r["user_id"] == m.id), 0)
        
        # Progress to next level
        current_level_xp = xp_for_level(lvl)
        next_level_xp = xp_for_level(lvl + 1)
        progress = max(0, xp - current_level_xp)
        total_needed = max(1, next_level_xp - current_level_xp)
        percent = (progress / total_needed) * 100
        
        bar_filled = int(percent / 5)
        progress_bar = "█" * bar_filled + "░" * (20 - bar_filled)
        
        # Voice time
        vh, vm = vs // 3600, (vs % 3600) // 60
        
        text = (
            f"```\n"
            f"═══════════════════════════════════════════════\n"
            f"                    LEVEL {lvl}\n"
            f"═══════════════════════════════════════════════\n"
            f"\n"
            f"📊 XP Progress: {progress_bar} {percent:.0f}%\n"
            f"   {xp:,} / {next_level_xp:,} XP\n\n"
            f"🏆 Rank:       #{rank if rank else '?'}\n"
            f"🎤 Voice Time: {vh}h {vm}m\n"
            f"```"
        )
        
        e = level_embed(f"{m.display_name}'s Rank", text, color=GOLD)
        e.set_thumbnail(url=m.display_avatar.url)
        e.add_field(name="Next Level", value=f"{total_needed - progress:,} XP needed", inline=True)
        
        await interaction.response.send_message(embed=e)

    @app_commands.command(name="leaderboard", description="🏆 Top members by XP")
    @app_commands.describe(limit="How many (5-25)")
    async def leaderboard_cmd(
        self,
        interaction: discord.Interaction,
        limit: app_commands.Range[int, 5, 25] = 10,
    ) -> None:
        assert interaction.guild
        
        rows = await self.bot.db.leaderboard(interaction.guild.id, limit)
        lines = []
        
        medals = ["🥇", "🥈", "🥉"]
        for i, r in enumerate(rows, 1):
            u = interaction.guild.get_member(r["user_id"])
            name = u.display_name if u else f"User {r['user_id']}"
            level = level_from_xp(int(r["xp"] or 0))
            medal = medals[i - 1] if i <= 3 else f"`{i}.`"
            lines.append(f"{medal} **{name}** — **{r['xp']}** XP (Lv. {level})")
        
        await interaction.response.send_message(
            embed=level_embed("🏆 XP Leaderboard", "\n".join(lines) or "—", color=GOLD)
        )

    @app_commands.command(name="vrank", description="🎤 Show your voice time")
    @app_commands.describe(member="Member (default: you)")
    async def vrank_cmd(
        self,
        interaction: discord.Interaction,
        member: discord.Member | None = None,
    ) -> None:
        assert interaction.guild
        
        m = member or interaction.user
        assert isinstance(m, discord.Member)
        
        row = await self.bot.db.get_level_row(interaction.guild.id, m.id)
        vs = int(row.get("voice_seconds") or 0)
        vh, vm, vsec = vs // 3600, (vs % 3600) // 60, vs % 60
        
        await interaction.response.send_message(
            embed=ok_embed(
                "🎤 Voice Time",
                f"**{vh}**h **{vm}**m **{vsec}**s in voice",
            )
        )

    @app_commands.command(name="vleaderboard", description="🎤 Top members by voice time")
    @app_commands.describe(limit="How many (5-25)")
    async def vleaderboard_cmd(
        self,
        interaction: discord.Interaction,
        limit: app_commands.Range[int, 5, 25] = 10,
    ) -> None:
        assert interaction.guild
        
        rows = await self.bot.db.vleaderboard(interaction.guild.id, limit)
        lines = []
        
        for i, r in enumerate(rows, 1):
            u = interaction.guild.get_member(r["user_id"])
            name = u.display_name if u else f"User {r['user_id']}"
            sec = int(r["voice_seconds"])
            h, m_ = sec // 3600, (sec % 3600) // 60
            lines.append(f"`{i}.` **{name}** — **{h}**h **{m_}**m")
        
        await interaction.response.send_message(
            embed=level_embed("🎤 Voice Leaderboard", "\n".join(lines) or "—", color=GOLD)
        )


async def setup(bot: commands.Bot) -> None:
    """Load the Leveling cog."""
    await bot.add_cog(LevelingV2Cog(bot))  # type: ignore[arg-type]
