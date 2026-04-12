"""Daily quests and achievements."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import TYPE_CHECKING

import discord
from discord import app_commands
from discord.ext import commands

from bot.embeds import ok_embed, panel_embed
from bot.modules_util import require_module_embed

if TYPE_CHECKING:
    from bot.core import NotaBot


def _day_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


ACH_LABELS: dict[str, tuple[str, str]] = {
    "messages_sent": ("Chatterbox", "Sent 1,000 messages"),
    "voice_hours": ("Voice regular", "10 hours total in voice (tracked in minutes)"),
}


class EngagementCog(commands.Cog):
    def __init__(self, bot: NotaBot) -> None:
        self.bot = bot

    quests = app_commands.Group(name="quests", description="Daily quests")

    @quests.command(name="status", description="Today's quest progress")
    async def quests_status(self, interaction: discord.Interaction) -> None:
        assert interaction.guild
        emb = await require_module_embed(self.bot.db, interaction.guild.id, "fun")
        if emb:
            await interaction.response.send_message(embed=emb, ephemeral=True)
            return
        day = _day_utc()
        row = await self.bot.db.get_quest_row(interaction.guild.id, interaction.user.id, day)
        need_msg, need_v, need_cmd = 20, 1, 1
        lines = [
            f"📨 **Messages** — {row.get('msg_count', 0)}/{need_msg}",
            f"🎧 **Join voice** — {row.get('voice_join', 0)}/{need_v}",
            f"⌨️ **Slash commands** — {row.get('cmd_count', 0)}/{need_cmd}",
            "",
            "Use `/quests claim` when all goals are met.",
        ]
        if int(row.get("claimed") or 0):
            lines.append("\n✅ **Reward claimed today.**")
        await interaction.response.send_message(
            embed=panel_embed("Daily quests", "\n".join(lines), color=0x57F287),
            ephemeral=True,
        )

    @quests.command(name="claim", description="Claim quest rewards (resets at UTC midnight)")
    async def quests_claim(self, interaction: discord.Interaction) -> None:
        assert interaction.guild
        emb = await require_module_embed(self.bot.db, interaction.guild.id, "fun")
        if emb:
            await interaction.response.send_message(embed=emb, ephemeral=True)
            return
        day = _day_utc()
        row = await self.bot.db.get_quest_row(interaction.guild.id, interaction.user.id, day)
        if int(row.get("claimed") or 0):
            await interaction.response.send_message(
                "You already claimed today.", ephemeral=True
            )
            return
        if int(row.get("msg_count") or 0) < 20:
            await interaction.response.send_message(
                "Not enough messages today (20).", ephemeral=True
            )
            return
        if int(row.get("voice_join") or 0) < 1:
            await interaction.response.send_message(
                "Join a voice channel at least once today.", ephemeral=True
            )
            return
        if int(row.get("cmd_count") or 0) < 1:
            await interaction.response.send_message(
                "Use at least one slash command today.", ephemeral=True
            )
            return
        await self.bot.db.set_quest_claimed(interaction.guild.id, interaction.user.id, day)
        await self.bot.db.add_balance(interaction.guild.id, interaction.user.id, 250)
        await self.bot.db.add_level_xp(interaction.guild.id, interaction.user.id, 120)
        await interaction.response.send_message(
            embed=ok_embed(
                "Quest complete",
                "+**250** coins · +**120** XP",
            ),
            ephemeral=True,
        )

    @app_commands.command(name="achievements", description="Badges you unlocked on this server")
    async def achievements_cmd(self, interaction: discord.Interaction) -> None:
        assert interaction.guild
        emb = await require_module_embed(self.bot.db, interaction.guild.id, "fun")
        if emb:
            await interaction.response.send_message(embed=emb, ephemeral=True)
            return
        rows = await self.bot.db.list_achievements(interaction.guild.id, interaction.user.id)
        if not rows:
            await interaction.response.send_message(
                embed=panel_embed(
                    "Achievements",
                    "No unlocks yet — keep chatting and hanging in voice!",
                    color=0x99AAB5,
                ),
                ephemeral=True,
            )
            return
        lines = []
        for r in rows:
            key = r.get("ach_key", "")
            title, desc = ACH_LABELS.get(key, (key.replace("_", " ").title(), ""))
            lines.append(f"🏆 **{title}** — _{desc}_")
        await interaction.response.send_message(
            embed=panel_embed("Your achievements", "\n".join(lines), color=0xFEE75C),
            ephemeral=True,
        )


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(EngagementCog(bot))  # type: ignore[arg-type]
