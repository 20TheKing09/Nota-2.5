"""Server statistics and ASCII sparkline charts."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import TYPE_CHECKING

import discord
from discord import app_commands
from discord.ext import commands

from bot.embeds import bar_line, mini_sparkline, panel_embed
from bot.modules_util import module_enabled, require_module_embed

if TYPE_CHECKING:
    from bot.core import NotaBot


def _last_n_days(n: int) -> list[str]:
    base = datetime.now(timezone.utc).date()
    return [(base - timedelta(days=i)).isoformat() for i in range(n - 1, -1, -1)]


class StatsCog(commands.Cog):
    def __init__(self, bot: NotaBot) -> None:
        self.bot = bot

    stats = app_commands.Group(name="stats", description="Server analytics")

    @stats.command(name="overview", description="Messages, voice, joins — last 7 days")
    async def stats_overview(self, interaction: discord.Interaction) -> None:
        assert interaction.guild
        emb = await require_module_embed(self.bot.db, interaction.guild.id, "stats")
        if emb:
            await interaction.response.send_message(embed=emb, ephemeral=True)
            return
        days = _last_n_days(7)
        rows = await self.bot.db.get_stats_range(interaction.guild.id, days)
        by_day = {r["day"]: r for r in rows}
        msgs = [int(by_day.get(d, {}).get("messages") or 0) for d in days]
        voc = [int(by_day.get(d, {}).get("voice_minutes") or 0) for d in days]
        joins = [int(by_day.get(d, {}).get("joins") or 0) for d in days]
        short_labels = [d[5:] for d in days]
        e = panel_embed(
            "Server pulse",
            f"**{interaction.guild.name}** · rolling 7-day window (UTC)",
            color=0x5865F2,
        )
        e.add_field(
            name="Messages / day",
            value=f"{mini_sparkline(msgs, short_labels)}\n`max` **{max(msgs) if msgs else 0}**",
            inline=False,
        )
        e.add_field(
            name="Voice minutes / day",
            value=f"{mini_sparkline(voc, short_labels)}\n`max` **{max(voc) if voc else 0}**",
            inline=False,
        )
        e.add_field(
            name="New members / day",
            value=f"{mini_sparkline(joins, short_labels)}\n`total week` **{sum(joins)}**",
            inline=False,
        )
        today = days[-1]
        t = by_day.get(today, {})
        e.add_field(
            name="Today snapshot",
            value=(
                f"{bar_line(int(t.get('messages') or 0), max(max(msgs), 1))} msgs\n"
                f"{bar_line(int(t.get('voice_minutes') or 0), max(max(voc), 1))} voice min\n"
                f"{bar_line(int(t.get('joins') or 0), max(max(joins), 1))} joins"
            ),
            inline=False,
        )
        await interaction.response.send_message(embed=e, ephemeral=True)

    @stats.command(name="voice", description="Your tracked active voice time (this server)")
    async def stats_voice(self, interaction: discord.Interaction) -> None:
        assert interaction.guild
        if not await module_enabled(self.bot.db, interaction.guild.id, "stats"):
            emb = await require_module_embed(self.bot.db, interaction.guild.id, "stats")
            await interaction.response.send_message(embed=emb, ephemeral=True)
            return
        row = await self.bot.db.get_level_row(interaction.guild.id, interaction.user.id)
        total = int(row.get("voice_seconds") or 0)
        active = int(row.get("voice_active_seconds") or 0)
        h, m = total // 3600, (total % 3600) // 60
        ah, am = active // 3600, (active % 3600) // 60
        e = panel_embed(
            "Voice analytics",
            f"**Total connected:** {h}h {m}m\n**Active (non-AFK heuristic):** {ah}h {am}m",
            color=0xEB459E,
            thumbnail_url=interaction.user.display_avatar.url,
        )
        await interaction.response.send_message(embed=e, ephemeral=True)


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(StatsCog(bot))  # type: ignore[arg-type]
