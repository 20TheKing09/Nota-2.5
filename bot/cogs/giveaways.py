"""Giveaways: enter button, conditions, reroll, blacklist, auto-draw."""

from __future__ import annotations

import random
from datetime import datetime, timedelta, timezone
from typing import TYPE_CHECKING

import discord
from discord import app_commands
from discord.ext import commands, tasks

from bot.cogs.leveling_v2 import level_from_xp
from bot.embeds import panel_embed, giveaway_embed, err_embed, ok_embed, ICON
from bot.modules_util import require_module_embed
from bot.ui_views import ConfirmView

if TYPE_CHECKING:
    from bot.core import NotaBot


class GiveawayEnterView(discord.ui.View):
    def __init__(self) -> None:
        super().__init__(timeout=None)

    @discord.ui.button(
        label="Enter giveaway",
        style=discord.ButtonStyle.success,
        custom_id="notabot:gwe",
        emoji="🎁",
    )
    async def enter(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        db = getattr(interaction.client, "db", None)
        if not db or not interaction.guild or not interaction.message:
            await interaction.response.send_message(
                embed=err_embed("Error", "Giveaway is unavailable."),
                ephemeral=True,
            )
            return
        row = await db.get_giveaway_by_message(interaction.message.id)
        if not row:
            await interaction.response.send_message(
                embed=err_embed("Expired", "This giveaway has ended."),
                ephemeral=True,
            )
            return
        if await db.giveaway_is_bl(row["id"], interaction.user.id):
            await interaction.response.send_message(
                embed=err_embed("Blocked", "You cannot enter this giveaway."),
                ephemeral=True,
            )
            return
        if row.get("required_role_id"):
            role = interaction.guild.get_role(int(row["required_role_id"]))
            if not role or not isinstance(interaction.user, discord.Member) or role not in interaction.user.roles:
                await interaction.response.send_message(
                    embed=err_embed("Missing Role", f"You need {role.mention if role else 'the required role'}."),
                    ephemeral=True,
                )
                return
        if int(row.get("min_level") or 0) > 0:
            lr = await db.get_level_row(interaction.guild.id, interaction.user.id)
            user_level = level_from_xp(int(lr.get("xp") or 0))
            required = int(row["min_level"])
            if user_level < required:
                await interaction.response.send_message(
                    embed=err_embed(
                        "Level Too Low",
                        f"You need level **{required}** (you have **{user_level}**)",
                    ),
                    ephemeral=True,
                )
                return
        
        # Check if already entered
        entries = await db.giveaway_entries(row["id"])
        already_entered = interaction.user.id in entries
        
        if already_entered:
            await interaction.response.send_message(
                embed=err_embed("Already Entered", f"You've already entered this giveaway! (#{entries.index(interaction.user.id) + 1} entry)"),
                ephemeral=True,
            )
            return
        
        await db.giveaway_add_entry(row["id"], interaction.user.id)
        entries = await db.giveaway_entries(row["id"])
        
        await interaction.response.send_message(
            embed=ok_embed(f"Entered!", f"You're in the draw! {ICON['fire']}\n\n**Current Entries:** {len(entries)}"),
            ephemeral=True,
        )

    @discord.ui.button(
        label="View Entries",
        style=discord.ButtonStyle.secondary,
        custom_id="notabot:gwe_view",
        emoji="👥",
    )
    async def view_entries(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        db = getattr(interaction.client, "db", None)
        if not db or not interaction.guild or not interaction.message:
            await interaction.response.send_message(
                embed=err_embed("Error", "Giveaway is unavailable."),
                ephemeral=True,
            )
            return
        row = await db.get_giveaway_by_message(interaction.message.id)
        if not row:
            await interaction.response.send_message(
                embed=err_embed("Expired", "This giveaway has ended."),
                ephemeral=True,
            )
            return
        
        entries = await db.giveaway_entries(row["id"])
        
        desc = f"**Prize:** {row['prize']}\n"
        desc += f"📊 **Total Entries:** {len(entries)}\n\n"
        
        if entries:
            desc += "**Participants:**\n"
            for idx, user_id in enumerate(entries[:10], 1):  # Show first 10
                member = interaction.guild.get_member(user_id)
                if member:
                    desc += f"{idx}. {member.mention}\n"
            if len(entries) > 10:
                desc += f"\n... and {len(entries) - 10} more"
        else:
            desc += "_No entries yet!_"
        
        await interaction.response.send_message(
            embed=giveaway_embed("Giveaway Entries", desc, guild=interaction.guild),
            ephemeral=True,
        )


class GiveawaysCog(commands.Cog):
    def __init__(self, bot: NotaBot) -> None:
        self.bot = bot
        self._gw_loop.start()

    def cog_unload(self) -> None:
        self._gw_loop.cancel()

    async def cog_load(self) -> None:
        self.bot.add_view(GiveawayEnterView())

    @tasks.loop(minutes=1)
    async def _gw_loop(self) -> None:
        """Auto-draw winners when giveaway time ends."""
        now = datetime.now(timezone.utc).isoformat()
        due = await self.bot.db.due_giveaways(now)
        for g in due:
            guild = self.bot.get_guild(g["guild_id"])
            if not guild:
                await self.bot.db.end_giveaway(g["id"], None)
                continue
            entries = await self.bot.db.giveaway_entries(g["id"])
            winner = random.choice(entries) if entries else None
            await self.bot.db.end_giveaway(g["id"], winner)
            ch = guild.get_channel(g["channel_id"])
            if isinstance(ch, discord.TextChannel) and g.get("message_id"):
                try:
                    msg = await ch.fetch_message(int(g["message_id"]))
                    w = guild.get_member(winner) if winner else None
                    
                    desc = f"**Prize:** {g['prize']}\n\n"
                    if w:
                        desc += f"🏆 **Winner:** {w.mention}\n"
                    else:
                        desc += f"😢 **No one entered!**\n"
                    
                    desc += f"Entries: **{len(entries or [])}**"
                    
                    await msg.edit(
                        embed=giveaway_embed(
                            "Giveaway Ended",
                            desc,
                            guild=guild,
                        ),
                        view=None,
                    )
                    
                    # Announce winner in channel
                    if w:
                        await ch.send(f"🎉 Congratulations {w.mention}! You won **{g['prize']}**!")
                        
                except discord.HTTPException:
                    pass

    @_gw_loop.before_loop
    async def _before_gw(self) -> None:
        await self.bot.wait_until_ready()

    giveaway = app_commands.Group(name="giveaway", description="Pro giveaways")

    @giveaway.command(name="start", description="Start a timed giveaway with duration in days")
    @app_commands.describe(
        prize="Prize name (e.g., 'Steam Gift Card $25')",
        days="Duration in days (1-7)",
        min_level="Minimum level requirement (0 = anyone can join)",
        required_role="Optional role requirement",
    )
    @app_commands.default_permissions(manage_guild=True)
    async def gw_start(
        self,
        interaction: discord.Interaction,
        prize: str,
        days: app_commands.Range[int, 1, 7],
        min_level: int = 0,
        required_role: discord.Role | None = None,
    ) -> None:
        assert interaction.guild and interaction.channel
        emb = await require_module_embed(self.bot.db, interaction.guild.id, "fun")
        if emb:
            await interaction.response.send_message(embed=emb, ephemeral=True)
            return
        
        # Validate prize name
        if not prize or len(prize.strip()) < 2:
            await interaction.response.send_message(
                embed=err_embed("Invalid Prize", "Prize name must be at least 2 characters."),
                ephemeral=True,
            )
            return
        
        prize = prize.strip()[:100]  # Limit length
        
        ends = datetime.now(timezone.utc) + timedelta(days=days)
        gid = await self.bot.db.create_giveaway(
            interaction.guild.id,
            interaction.channel.id,
            prize,
            ends.isoformat(),
            interaction.user.id,
            min_level=min_level,
            required_role_id=required_role.id if required_role else None,
        )
        
        lines = [
            f"## {ICON['giveaway']} **{prize}**",
            "",
            "Click the button below to participate!",
            f"⏰ Ends <t:{int(ends.timestamp())}:R>",
        ]
        
        if min_level > 0:
            lines.append(f"{ICON['level']} **Minimum Level:** {min_level}")
        
        if required_role:
            lines.append(f"{ICON['role']} **Required Role:** {required_role.mention}")
        
        lines.append("")
        lines.append("_May the odds be in your favor!_")
        
        e = giveaway_embed(
            "New Giveaway",
            "\n".join(lines),
            guild=interaction.guild,
        )
        
        await interaction.response.send_message(embed=e, view=GiveawayEnterView())
        msg = await interaction.original_response()
        await self.bot.db.set_giveaway_message(gid, msg.id)

    @giveaway.command(name="reroll", description="Pick a new winner from ended giveaway")
    @app_commands.describe(
        channel="Channel where giveaway message is",
        message_id="Message ID of the giveaway",
    )
    @app_commands.default_permissions(manage_guild=True)
    async def gw_reroll(
        self,
        interaction: discord.Interaction,
        channel: discord.TextChannel,
        message_id: str,
    ) -> None:
        assert interaction.guild
        
        try:
            msg_id = int(message_id)
        except ValueError:
            await interaction.response.send_message(
                embed=err_embed("Invalid", "Message ID must be a number."),
                ephemeral=True,
            )
            return
        
        row = await self.bot.db.get_giveaway_row_by_message(msg_id)
        if not row or not int(row.get("ended") or 0):
            await interaction.response.send_message(
                embed=err_embed("Not Found", "No ended giveaway found on that message."),
                ephemeral=True,
            )
            return
        
        entries = await self.bot.db.giveaway_entries(row["id"])
        if not entries:
            await interaction.response.send_message(
                embed=err_embed("No Entries", "No one entered this giveaway."),
                ephemeral=True,
            )
            return
        
        winner_id = random.choice(entries)
        winner = interaction.guild.get_member(winner_id)
        
        await interaction.response.send_message(
            embed=ok_embed(
                "Rerolled!",
                f"New winner: {winner.mention if winner else f'<@{winner_id}>'}",
            ),
        )

    @giveaway.command(name="blacklist", description="Block user from a giveaway")
    @app_commands.describe(
        channel="Channel where giveaway message is",
        message_id="Message ID of the giveaway",
        user="User to block",
    )
    @app_commands.default_permissions(manage_guild=True)
    async def gw_bl(
        self,
        interaction: discord.Interaction,
        channel: discord.TextChannel,
        message_id: str,
        user: discord.User,
    ) -> None:
        try:
            msg_id = int(message_id)
        except ValueError:
            await interaction.response.send_message(
                embed=err_embed("Invalid", "Message ID must be a number."),
                ephemeral=True,
            )
            return
        
        row = await self.bot.db.get_giveaway_by_message(msg_id)
        if not row:
            await interaction.response.send_message(
                embed=err_embed("Not Found", "No active giveaway on that message."),
                ephemeral=True,
            )
            return
        
        await self.bot.db.giveaway_blacklist_add(row["id"], user.id)
        await interaction.response.send_message(
            embed=ok_embed("Blacklisted", f"**{user}** has been blocked from this giveaway."),
            ephemeral=True,
        )

    @giveaway.command(name="end", description="Manually end a giveaway and pick winner")
    @app_commands.describe(
        channel="Channel where giveaway message is",
        message_id="Message ID of the giveaway",
    )
    @app_commands.default_permissions(manage_guild=True)
    async def gw_end(
        self,
        interaction: discord.Interaction,
        channel: discord.TextChannel,
        message_id: str,
    ) -> None:
        assert interaction.guild
        try:
            msg_id = int(message_id)
        except ValueError:
            await interaction.response.send_message(
                embed=err_embed("Invalid", "Message ID must be a number."),
                ephemeral=True,
            )
            return
        
        row = await self.bot.db.get_giveaway_by_message(msg_id)
        if not row or int(row.get("ended") or 0):
            await interaction.response.send_message(
                embed=err_embed("Not Found", "No active giveaway found on that message."),
                ephemeral=True,
            )
            return
        
        entries = await self.bot.db.giveaway_entries(row["id"])
        winner = random.choice(entries) if entries else None
        await self.bot.db.end_giveaway(row["id"], winner)
        
        try:
            msg = await channel.fetch_message(msg_id)
            w = interaction.guild.get_member(winner) if winner else None
            
            desc = f"**Prize:** {row['prize']}\n\n"
            if w:
                desc += f"🏆 **Winner:** {w.mention}\n"
            else:
                desc += f"😢 **No one entered!**\n"
            
            desc += f"📊 **Entries:** {len(entries or [])}"
            
            await msg.edit(
                embed=giveaway_embed(
                    "Giveaway Ended",
                    desc,
                    guild=interaction.guild,
                ),
                view=None,
            )
        except discord.HTTPException:
            pass
        
        await interaction.response.send_message(
            embed=ok_embed("Ended", f"Giveaway ended! {f'{w.mention} won!' if w else 'No one entered.'}"),
            ephemeral=True,
        )

    @giveaway.command(name="edit", description="Edit an active giveaway's prize or duration")
    @app_commands.describe(
        channel="Channel where giveaway message is",
        message_id="Message ID of the giveaway",
        prize="New prize name (optional)",
        days="New duration in days (optional)",
    )
    @app_commands.default_permissions(manage_guild=True)
    async def gw_edit(
        self,
        interaction: discord.Interaction,
        channel: discord.TextChannel,
        message_id: str,
        prize: str | None = None,
        days: app_commands.Range[int, 1, 7] | None = None,
    ) -> None:
        assert interaction.guild
        try:
            msg_id = int(message_id)
        except ValueError:
            await interaction.response.send_message(
                embed=err_embed("Invalid", "Message ID must be a number."),
                ephemeral=True,
            )
            return
        
        row = await self.bot.db.get_giveaway_by_message(msg_id)
        if not row or int(row.get("ended") or 0):
            await interaction.response.send_message(
                embed=err_embed("Not Found", "No active giveaway found on that message."),
                ephemeral=True,
            )
            return
        
        if not prize and not days:
            await interaction.response.send_message(
                embed=err_embed("Invalid", "You must specify at least prize or days."),
                ephemeral=True,
            )
            return
        
        # Update prize if provided
        if prize:
            prize = prize.strip()[:100]
            await self.bot.db.conn.execute(
                "UPDATE giveaways SET prize = ? WHERE id = ?",
                (prize, row["id"])
            )
            await self.bot.db.conn.commit()
        
        # Update end time if provided
        new_ends = None
        if days is not None:
            new_ends = datetime.now(timezone.utc) + timedelta(days=days)
            await self.bot.db.conn.execute(
                "UPDATE giveaways SET ends_at = ? WHERE id = ?",
                (new_ends.isoformat(), row["id"])
            )
            await self.bot.db.conn.commit()
        
        try:
            msg = await channel.fetch_message(msg_id)
            entries = await self.bot.db.giveaway_entries(row["id"])
            
            final_prize = prize if prize else row["prize"]
            ends_at = new_ends if new_ends else datetime.fromisoformat(row["ends_at"])
            
            lines = [
                f"## {ICON['giveaway']} **{final_prize}**",
                "",
                "Click the button below to participate!",
                f"⏰ Ends <t:{int(ends_at.timestamp())}:R>",
            ]
            
            if int(row.get("min_level") or 0) > 0:
                lines.append(f"{ICON['level']} **Minimum Level:** {int(row['min_level'])}")
            
            if row.get("required_role_id"):
                role = interaction.guild.get_role(int(row["required_role_id"]))
                if role:
                    lines.append(f"{ICON['role']} **Required Role:** {role.mention}")
            
            lines.append("")
            lines.append(f"📊 **Current Entries:** {len(entries or [])}")
            lines.append("")
            lines.append("_May the odds be in your favor!_")
            
            await msg.edit(
                embed=giveaway_embed(
                    "Updated Giveaway",
                    "\n".join(lines),
                    guild=interaction.guild,
                ),
            )
        except discord.HTTPException:
            pass
        
        changes = []
        if prize:
            changes.append(f"Prize: {prize}")
        if days is not None:
            changes.append(f"Duration: {days} day(s)")
        
        await interaction.response.send_message(
            embed=ok_embed("Updated", f"Giveaway edited:\n" + "\n".join(f"• {c}" for c in changes)),
            ephemeral=True,
        )


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(GiveawaysCog(bot))  # type: ignore[arg-type]
