"""Global listeners: stats, quests, achievements, FAQ, lightweight mod scan."""

from __future__ import annotations

import time
from datetime import datetime, timezone
from typing import TYPE_CHECKING

import discord
from discord.ext import commands

from bot.modules_util import module_enabled

if TYPE_CHECKING:
    from bot.core import NotaBot

DEFAULT_TOXIC = (
    "kill yourself",
    "kys",
    "nazi",
    "rape",
    "faggot",
    "nigger",
)


def _day_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


class ListenersCog(commands.Cog):
    def __init__(self, bot: NotaBot) -> None:
        self.bot = bot

    @commands.Cog.listener()
    async def on_interaction(self, interaction: discord.Interaction) -> None:
        if interaction.type is not discord.InteractionType.application_command:
            return
        if not interaction.guild:
            return
        if await module_enabled(self.bot.db, interaction.guild.id, "fun"):
            await self.bot.db.bump_quest(
                interaction.guild.id, interaction.user.id, _day_utc(), "cmd_count", 1
            )

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message) -> None:
        if message.author.bot or not message.guild:
            return
        gid = message.guild.id
        uid = message.author.id

        if await module_enabled(self.bot.db, gid, "stats"):
            await self.bot.db.increment_stat(gid, _day_utc(), "messages", 1)

        if await module_enabled(self.bot.db, gid, "fun"):
            await self.bot.db.bump_quest(gid, uid, _day_utc(), "msg_count", 1)
            prog, unlocked = await self.bot.db.bump_achievement(
                gid, uid, "messages_sent", 1, 1000
            )
            if unlocked:
                await self.bot.db.add_balance(gid, uid, 500)
                await self.bot.db.add_level_xp(gid, uid, 200)

        if not await module_enabled(self.bot.db, gid, "fun"):
            rows = []
        else:
            rows = await self.bot.db.list_faq(gid)
        low = message.content.lower()
        for row in rows:
            tw = row["trigger_word"].lower()
            if tw in low.split() or tw in low:
                try:
                    await message.channel.send(
                        embed=discord.Embed(
                            title="FAQ",
                            description=row["response"][:2000],
                            color=0x57F287,
                        ),
                        reference=message,
                        mention_author=False,
                    )
                except discord.HTTPException:
                    pass
                break

        ai = await self.bot.db.get_ai_settings(gid)
        if not await module_enabled(self.bot.db, gid, "moderation"):
            return
        if not int(ai.get("mod_ai_enabled") or 0):
            return
        text = message.content.lower()
        hit = any(t in text for t in DEFAULT_TOXIC)
        if not hit:
            return
        action = (ai.get("mod_action") or "flag").lower()
        ch_id = ai.get("mod_notify_channel_id")
        if action == "delete":
            try:
                await message.delete()
            except discord.HTTPException:
                pass
        if ch_id:
            ch = message.guild.get_channel(int(ch_id))
            if isinstance(ch, discord.TextChannel):
                try:
                    await ch.send(
                        f"⚠️ Flagged message in {message.channel.mention} from {message.author.mention}\n```{message.content[:500]}```"
                    )
                except discord.HTTPException:
                    pass

    @commands.Cog.listener()
    async def on_member_join(self, member: discord.Member) -> None:
        if await module_enabled(self.bot.db, member.guild.id, "stats"):
            await self.bot.db.increment_stat(member.guild.id, _day_utc(), "joins", 1)

    @commands.Cog.listener()
    async def on_voice_state_update(
        self,
        member: discord.Member,
        before: discord.VoiceState,
        after: discord.VoiceState,
    ) -> None:
        if member.bot or not member.guild:
            return
        gid = member.guild.id
        uid = member.id

        if before.channel is None and after.channel is not None:
            if await module_enabled(self.bot.db, gid, "fun"):
                await self.bot.db.bump_quest(gid, uid, _day_utc(), "voice_join", 1)

        if before.channel and after.channel and before.channel == after.channel:
            return
        if before.channel is None and after.channel is None:
            return

        now = time.monotonic()
        key = (gid, uid)
        if after.channel and not before.channel:
            self.bot._vc_join[key] = now
        elif before.channel and not after.channel:
            start = self.bot._vc_join.pop(key, None)
            if start:
                minutes = max(0, int((now - start) / 60))
                if minutes and await module_enabled(self.bot.db, gid, "stats"):
                    await self.bot.db.increment_stat(gid, _day_utc(), "voice_minutes", minutes)
                if minutes and await module_enabled(self.bot.db, gid, "fun"):
                    await self.bot.db.add_voice_active_seconds(gid, uid, int((now - start)))
                    _, u = await self.bot.db.bump_achievement(
                        gid, uid, "voice_hours", minutes, 600
                    )
                    if u:
                        await self.bot.db.add_balance(gid, uid, 1000)


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(ListenersCog(bot))  # type: ignore[arg-type]
