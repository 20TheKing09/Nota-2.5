"""Enable or disable major bot modules per server."""

from __future__ import annotations

from typing import TYPE_CHECKING

import discord
from discord import app_commands
from discord.ext import commands

from bot.embeds import ok_embed, panel_embed

if TYPE_CHECKING:
    from bot.core import NotaBot


class ModulesToggleCog(commands.Cog):
    def __init__(self, bot: NotaBot) -> None:
        self.bot = bot

    module = app_commands.Group(name="module", description="Toggle bot features")

    @module.command(name="enable", description="Turn a module back on")
    @app_commands.describe(name="Which module")
    @app_commands.choices(
        name=[
            app_commands.Choice(name="Economy", value="economy"),
            app_commands.Choice(name="Fun & games", value="fun"),
            app_commands.Choice(name="Moderation", value="moderation"),
            app_commands.Choice(name="Leveling", value="leveling"),
            app_commands.Choice(name="Tickets", value="tickets"),
            app_commands.Choice(name="Server stats", value="stats"),
        ]
    )
    @app_commands.default_permissions(manage_guild=True)
    async def module_enable(
        self,
        interaction: discord.Interaction,
        name: app_commands.Choice[str],
    ) -> None:
        assert interaction.guild
        await self.bot.db.set_module_flag(interaction.guild.id, name.value, True)
        await interaction.response.send_message(
            embed=ok_embed("Module enabled", f"**{name.name}** is now active."),
            ephemeral=True,
        )

    @module.command(name="disable", description="Turn a module off")
    @app_commands.describe(name="Which module")
    @app_commands.choices(
        name=[
            app_commands.Choice(name="Economy", value="economy"),
            app_commands.Choice(name="Fun & games", value="fun"),
            app_commands.Choice(name="Moderation", value="moderation"),
            app_commands.Choice(name="Leveling", value="leveling"),
            app_commands.Choice(name="Tickets", value="tickets"),
            app_commands.Choice(name="Server stats", value="stats"),
        ]
    )
    @app_commands.default_permissions(manage_guild=True)
    async def module_disable(
        self,
        interaction: discord.Interaction,
        name: app_commands.Choice[str],
    ) -> None:
        assert interaction.guild
        await self.bot.db.set_module_flag(interaction.guild.id, name.value, False)
        await interaction.response.send_message(
            embed=ok_embed("Module disabled", f"**{name.name}** is now off."),
            ephemeral=True,
        )

    @module.command(name="list", description="Show which modules are on or off")
    @app_commands.default_permissions(manage_guild=True)
    async def module_list(self, interaction: discord.Interaction) -> None:
        assert interaction.guild
        flags = await self.bot.db.get_module_flags(interaction.guild.id)
        lines = []
        for key, label in (
            ("economy", "Economy"),
            ("fun", "Fun & games"),
            ("moderation", "Moderation"),
            ("leveling", "Leveling"),
            ("tickets", "Tickets"),
            ("stats", "Server stats"),
        ):
            on = bool(flags.get(f"module_{key}", 1))
            lines.append(f"{'🟢' if on else '🔴'} **{label}**")
        await interaction.response.send_message(
            embed=panel_embed("Modules", "\n".join(lines), color=0x5865F2),
            ephemeral=True,
        )


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(ModulesToggleCog(bot))  # type: ignore[arg-type]
