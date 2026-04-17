"""Server utilities: bot invite, bot info, etc."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import TYPE_CHECKING

import discord
from discord import app_commands
from discord.ext import commands

from bot.embeds import ACCENT

if TYPE_CHECKING:
    from bot.core import NotaBot


class ServerUtilsCog(commands.Cog):
    """Server utility commands (bot info, invite, etc)."""
    
    def __init__(self, bot: NotaBot) -> None:
        self.bot = bot

    # INVITE
    @app_commands.command(name="botinvite", description="🔗 Get the bot invite link")
    async def botinvite(self, interaction: discord.Interaction) -> None:
        """Get a link to invite this bot to your server."""
        embed = discord.Embed(
            title="🤖 Invite Nota Bot",
            description="Click the link below to add Nota Bot to your server!",
            color=ACCENT,
        )
        
        # Create invite URL with all needed permissions
        permissions = discord.Permissions(
            send_messages=True,
            embed_links=True,
            attach_files=True,
            read_message_history=True,
            manage_messages=True,
            manage_roles=True,
            kick_members=True,
            ban_members=True,
            administrator=False,
        )
        
        invite_url = discord.utils.oauth_url(
            self.bot.user.id,
            permissions=permissions,
        )
        
        embed.add_field(
            name="📥 Invite Link",
            value=f"[Click here]({invite_url})",
            inline=False,
        )
        
        await interaction.response.send_message(embed=embed, ephemeral=True)

    # BOT INFO
    @app_commands.command(name="botinfo", description="🤖 Get information about the bot")
    async def botinfo(self, interaction: discord.Interaction) -> None:
        """See information about Nota Bot."""
        bot_user = self.bot.user
        uptime_seconds = (datetime.now(timezone.utc) - self.bot.start_time).total_seconds()
        hours = int(uptime_seconds // 3600)
        minutes = int((uptime_seconds % 3600) // 60)
        
        embed = discord.Embed(
            title="🤖 Nota Bot Information",
            description="A powerful Discord bot with moderation, economy, leveling, and much more!",
            color=ACCENT,
        )
        
        if bot_user:
            embed.set_thumbnail(url=bot_user.avatar.url if bot_user.avatar else None)
        
        embed.add_field(name="Creator", value="Your beloved developer", inline=True)
        embed.add_field(name="Uptime", value=f"{hours}h {minutes}m", inline=True)
        embed.add_field(name="Version", value="v3.0 (Remastered)", inline=True)
        embed.add_field(
            name="Features",
            value="✓ Moderation\n✓ Economy\n✓ Leveling\n✓ Tickets\n✓ Fun Games\n✓ Tasks",
            inline=False,
        )
        
        await interaction.response.send_message(embed=embed)


async def setup(bot: commands.Bot) -> None:
    """Load the server utilities cog."""
    await bot.add_cog(ServerUtilsCog(bot))
