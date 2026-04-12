"""Server utilities: info, stats, invite, ping, etc."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import TYPE_CHECKING

import discord
from discord import app_commands
from discord.ext import commands

from bot.embeds import ACCENT, panel_embed

if TYPE_CHECKING:
    from bot.core import NotaBot


class ServerUtilsCog(commands.Cog):
    """Server information and utility commands."""
    
    def __init__(self, bot: NotaBot) -> None:
        self.bot = bot

    # PING
    @app_commands.command(name="ping", description="🏓 Check bot latency/ping")
    async def ping(self, interaction: discord.Interaction) -> None:
        """Check how fast the bot responds."""
        latency = round(self.bot.latency * 1000)
        embed = discord.Embed(
            title="🏓 Pong!",
            description=f"**Bot latency:** `{latency}ms`",
            color=ACCENT,
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)

    # SERVER INFO
    @app_commands.command(name="serverinfo", description="📊 Get detailed server information")
    async def serverinfo(self, interaction: discord.Interaction) -> None:
        """See detailed information about your server."""
        if not interaction.guild:
            return
        
        guild = interaction.guild
        created_at = guild.created_at.strftime("%Y-%m-%d")
        members = guild.member_count or 0
        bots = sum(1 for m in guild.members if m.bot)
        humans = members - bots
        
        embed = discord.Embed(
            title=f"📊 {guild.name}",
            color=ACCENT,
        )
        
        if guild.icon:
            embed.set_thumbnail(url=guild.icon.url)
        
        embed.add_field(name="ID", value=f"`{guild.id}`", inline=False)
        embed.add_field(name="Created", value=created_at, inline=True)
        embed.add_field(name="Owner", value=guild.owner.mention if guild.owner else "Unknown", inline=True)
        embed.add_field(name="Members", value=f"{members} ({humans} humans, {bots} bots)", inline=False)
        embed.add_field(name="Roles", value=str(len(guild.roles)), inline=True)
        embed.add_field(name="Channels", value=str(len(guild.channels)), inline=True)
        
        await interaction.response.send_message(embed=embed)

    # USER INFO
    @app_commands.command(name="userinfo", description="👤 Get information about a user")
    @app_commands.describe(user="User to check (default: yourself)")
    async def userinfo(self, interaction: discord.Interaction, user: discord.User | None = None) -> None:
        """See information about a user."""
        target = user or interaction.user
        
        embed = discord.Embed(
            title=f"👤 {target.name}",
            color=ACCENT,
        )
        
        embed.set_thumbnail(url=target.avatar.url if target.avatar else None)
        embed.add_field(name="ID", value=f"`{target.id}`", inline=False)
        embed.add_field(name="Created Account", value=target.created_at.strftime("%Y-%m-%d"), inline=True)
        embed.add_field(name="Status", value=str(target.status).replace("Status.", ""), inline=True)
        
        if isinstance(target, discord.Member) and interaction.guild:
            embed.add_field(name="Joined Server", value=target.joined_at.strftime("%Y-%m-%d"), inline=True)
            embed.add_field(name="Roles", value=f"{len(target.roles)-1}" if len(target.roles) > 1 else "0", inline=True)
        
        await interaction.response.send_message(embed=embed)

    # AVATAR
    @app_commands.command(name="avatar", description="🖼️ Get a user's avatar")
    @app_commands.describe(user="User to check (default: yourself)")
    async def avatar(self, interaction: discord.Interaction, user: discord.User | None = None) -> None:
        """Show a user's profile avatar."""
        target = user or interaction.user
        
        embed = discord.Embed(
            title=f"Avatar - {target.name}",
            color=ACCENT,
        )
        embed.set_image(url=target.avatar.url if target.avatar else None)
        embed.add_field(name="📥 Download", value=f"[Click here]({target.avatar.url})" if target.avatar else "No avatar", inline=False)
        
        await interaction.response.send_message(embed=embed)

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
