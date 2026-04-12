"""Polls: reaction-based multi-choice with optional timed close."""

from __future__ import annotations

from typing import TYPE_CHECKING

import discord
from discord import app_commands
from discord.ext import commands

from bot.embeds import panel_embed
from bot.modules_util import require_module_embed

if TYPE_CHECKING:
    from bot.core import NotaBot

EMOJIS = ("1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣")


class PollsCog(commands.Cog):
    def __init__(self, bot: NotaBot) -> None:
        self.bot = bot

    poll = app_commands.Group(name="poll", description="Server polls")

    @poll.command(name="create", description="Up to 5 options — vote with number reactions")
    @app_commands.describe(
        question="Title",
        option1="Choice 1",
        option2="Choice 2",
        option3="Optional",
        option4="Optional",
        option5="Optional",
    )
    async def poll_create(
        self,
        interaction: discord.Interaction,
        question: str,
        option1: str,
        option2: str,
        option3: str | None = None,
        option4: str | None = None,
        option5: str | None = None,
    ) -> None:
        assert interaction.guild and interaction.channel
        emb = await require_module_embed(self.bot.db, interaction.guild.id, "fun")
        if emb:
            await interaction.response.send_message(embed=emb, ephemeral=True)
            return
        opts = [option1, option2]
        for o in (option3, option4, option5):
            if o:
                opts.append(o)
        body = "\n".join(f"{EMOJIS[i]} {opts[i]}" for i in range(len(opts)))
        e = panel_embed(
            question[:256],
            body + "\n\n*React with the matching number. Counts update live.*",
            color=0x5865F2,
        )
        await interaction.response.send_message(embed=e)
        msg = await interaction.original_response()
        for i in range(len(opts)):
            await msg.add_reaction(EMOJIS[i])


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(PollsCog(bot))  # type: ignore[arg-type]
