"""Admin and moderation tools: warn, ban, kick, timeout, clear, etc."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import TYPE_CHECKING

import discord
from discord import app_commands
from discord.ext import commands

from bot.embeds import ACCENT, ok_embed, panel_embed

if TYPE_CHECKING:
    from bot.core import NotaBot


class AdminCog(commands.Cog):
    """Utility admin commands (dedicated moderation commands in moderation.py, channel/role commands in channels_roles.py)."""
    
    def __init__(self, bot: NotaBot) -> None:
        self.bot = bot

    # SLOWMODE
    @app_commands.command(name="slowmode", description="🐢 Set channel slowmode")
    @app_commands.describe(seconds="Slowmode cooldown in seconds (0 = off)")
    @app_commands.default_permissions(manage_channels=True)
    async def slowmode(
        self,
        interaction: discord.Interaction,
        seconds: int = 0,
    ) -> None:
        """Set or remove channel slowmode."""
        if not interaction.channel or not isinstance(interaction.channel, discord.TextChannel):
            await interaction.response.send_message("❌ Can only run in text channels!", ephemeral=True)
            return
        
        seconds = max(0, min(21600, seconds))  # Max 6 hours
        
        try:
            await interaction.channel.edit(slowmode_delay=seconds)
            
            if seconds == 0:
                embed = discord.Embed(
                    title="🐢 Slowmode Disabled",
                    description="Messages can now be sent normally",
                    color=0x57F287,
                )
            else:
                embed = discord.Embed(
                    title="🐢 Slowmode Enabled",
                    description=f"Members must wait **{seconds} seconds** between messages",
                    color=ACCENT,
                )
            
            await interaction.response.send_message(embed=embed)
        except Exception as e:
            await interaction.response.send_message(f"❌ Failed: {str(e)[:100]}", ephemeral=True)


async def setup(bot: commands.Bot) -> None:
    """Load the admin cog."""
    await bot.add_cog(AdminCog(bot))
