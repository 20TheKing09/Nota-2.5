"""General utilities: info, say, embed, random, test, help."""

from __future__ import annotations

import random as rnd
from typing import TYPE_CHECKING

import discord
from discord import app_commands
from discord.ext import commands

from bot.checks import owner_only
from bot.embeds import ACCENT, info_embed, ok_embed, panel_embed, ICON
from bot.i18n import t
from bot.ui_views import PaginationView

if TYPE_CHECKING:
    from bot.core import NotaBot


class UtilitiesCog(commands.Cog):
    def __init__(self, bot: NotaBot) -> None:
        self.bot = bot

    async def _lang(self, g: discord.Guild) -> str:
        return await self.bot.db.get_guild_language(g.id)

    def _create_help_pages(self, guild: discord.Guild) -> list[discord.Embed]:
        """Create paginated help embeds."""
        guild_name = guild.name if guild else "Your Server"
        base_color = ACCENT

        pages = []

        # Page 1: Welcome
        p1 = discord.Embed(
            title=f"{ICON['book']} Nota Bot Commands",
            description="A complete moderation & economy bot with 20+ modules\n\n"
            "This is an **interactive help menu**. Use the buttons below to navigate.\n\n"
            "💡 **Tip:** You can also use `/language` to switch between English and Français.",
            color=base_color,
        )
        p1.add_field(
            name="What's inside?",
            value="🛡️ Moderation • 📊 Leveling • 💰 Economy & Shop • 🎮 Games\n"
            "🎫 Tickets • 📅 Events • 🎁 Giveaways • ⭐ Polls\n"
            "🔊 Voice Tools • 📝 Logs & Transcripts • 🤖 AI & More",
            inline=False,
        )
        pages.append(p1)

        # Page 2: Moderation
        p2 = panel_embed(
            "Moderation Commands",
            "Manage users, warnings, and server safety.",
            color=0xED4245,
            guild=guild,
        )
        p2.add_field(
            name="👥 User Management",
            value="`/ban user [reason]` - Ban a member\n"
            "`/unban user_id [reason]` - Unban user\n"
            "`/kick user [reason]` - Kick a member\n"
            "`/timeout user minutes [reason]` - Mute user (Discord timeout)\n"
            "`/untimeout user` - Remove timeout",
            inline=False,
        )
        p2.add_field(
            name="⚠️ Warnings & Blacklist",
            value="`/warn user [reason]` - Warn member\n"
            "`/warns user` - View warnings\n"
            "`/clearwarns user [number]` - Clear warnings\n"
            "`/blacklist user` - Blacklist from commands\n"
            "`/blacklistlist` - View blacklist",
            inline=False,
        )
        p2.add_field(
            name="🧹 Cleanup",
            value="`/clear number` - Delete messages\n"
            "`/clearroom` - Delete all messages in channel",
            inline=False,
        )
        pages.append(p2)

        # Page 3: Channels & Roles
        p3 = panel_embed(
            "Channels & Roles Commands",
            "Control permissions and channel settings.",
            color=0x5865F2,
            guild=guild,
        )
        p3.add_field(
            name="🔒 Channel Control",
            value="`/lock` - Lock channel\n"
            "`/unlock` - Unlock channel\n"
            "`/slowmode seconds` - Set slowmode\n"
            "`/lockdown` - Lock all text channels\n"
            "`/hideall` - Hide all channels\n"
            "`/vlock` - Lock voice channel",
            inline=False,
        )
        p3.add_field(
            name="🎖️ Role Management",
            value="`/roleadd user role` - Add role\n"
            "`/roleremove user role` - Remove role\n"
            "`/rolelock user` - Prevent role changes\n"
            "`/temprole user role days` - Temp role\n"
            "`/rankup user role` - Promote\n"
            "`/derank user role` - Demote",
            inline=False,
        )
        pages.append(p3)

        # Page 4: Leveling
        p4 = panel_embed(
            "Leveling Commands",
            "Track user activity and progression.",
            color=0xEB459E,
            guild=guild,
        )
        p4.add_field(
            name="📊 Check Stats",
            value="`/rank [user]` - View user level & XP\n"
            "`/leaderboard [page]` - Message XP ranking\n"
            "`/vrank [user]` - Voice time stats\n"
            "`/vleaderboard` - Voice time ranking",
            inline=False,
        )
        p4.add_field(
            name="⚙️ Configure",
            value="`/level config` - Set XP rates\n"
            "`/level mention role [boost]` - Boost XP for role\n"
            "Staff: `/level admin add user xp` - Add XP\n"
            "Staff: `/level admin reset user` - Reset stats",
            inline=False,
        )
        pages.append(p4)

        # Page 5: Economy & Shop (IMPROVED)
        p5 = panel_embed(
            "💰 Economy & Shop Commands",
            "Complete economy system with games!",
            color=0xF0B232,
            guild=guild,
        )
        p5.add_field(
            name="💸 User Commands",
            value="`/economy balance [user]` - Check balance\n"
            "`/economy profile [user]` - Detailed economy profile\n"
            "`/economy daily` - Daily reward (once per day)\n"
            "`/economy work` - Earn coins (4h cooldown)\n"
            "`/economy beg` - Beg for small coins (30m cooldown)\n"
            "`/economy fish` - Fish for coins (2h cooldown)\n"
            "`/economy mine` - Mine for coins (3h cooldown)",
            inline=False,
        )
        p5.add_field(
            name="😈 Risky Commands\n",
            value="`/economy crime` - Heist (2h, 40% catch)\n"
            "`/economy rob user` - Steal coins (6h, risky!)\n"
            "`/economy pay user amount` - Transfer coins",
            inline=False,
        )
        p5.add_field(
            name="🛒 Shop System",
            value="`/shop list` - Browse items\n"
            "`/shop buy item_id` - Purchase item\n"
            "`/shop inventory` - View your items\n"
            "**Admin:** `/shop add item_name price`\n"
            "**Admin:** `/shop remove item_id`",
            inline=False,
        )
        p5.add_field(
            name="🎰 Gambling Games",
            value="`/games coinflip amount` - 50/50 bet\n"
            "`/games slots amount` - Slot machine\n"
            "`/games dice amount` - Roll dice (6x multiplier)",
            inline=False,
        )
        p5.add_field(
            name="📊 Leaderboards & Admin",
            value="`/economy leaderboard` - Top richest users\n"
            "**Admin:** `/economy give user amount`\n"
            "**Admin:** `/economy remove user amount`\n"
            "**Admin:** `/economy set user amount`\n"
            "**Admin:** `/economy reset user`\n"
            "**Owner:** `/economy wipe` - Reset all data",
            inline=False,
        )
        pages.append(p5)

        # Page 6: Fun & Games
        p6 = panel_embed(
            "Fun & Games Commands",
            "Have fun with the community!",
            color=0x00FF00,
            guild=guild,
        )
        p6.add_field(
            name="🎮 Games",
            value="`/game blackjack` - Play blackjack\n"
            "`/game roulette` - Spin the wheel\n"
            "`/game trivia` - Answer questions\n"
            "`/game tictactoe user` - Tic Tac Toe\n"
            "`/game leaderboard` - Game rankings",
            inline=False,
        )
        p6.add_field(
            name="📅 Events & Polls",
            value="`/event create title time [reminder]` - Create event\n"
            "`/poll create title option1 option2 ...` - Run a poll\n"
            "Button-based participation (no commands!)",
            inline=False,
        )
        p6.add_field(
            name="🎁 Giveaways (IMPROVED)",
            value="`/giveaway start prize days [level_min]` - Start giveaway\n"
            "`/giveaway end channel message_id` - End manually\n"
            "`/giveaway edit channel message_id [prize] [days]` - Edit active\n"
            "`/giveaway reroll channel message_id` - Pick new winner\n"
            "`/giveaway blacklist channel message_id user` - Block user\n"
            "👥 Click **View Entries** button to see participants!",
            inline=False,
        )
        pages.append(p6)

        # Page 7: Tickets & Moderation Tools
        p7 = panel_embed(
            "Tickets & Support System",
            "Professional support ticket system.",
            color=0x5865F2,
            guild=guild,
        )
        p7.add_field(
            name="🎫 Setup",
            value="`/ticket setup` - Configure categories & roles\n"
            "`/ticket category type` - Map ticket type\n"
            "`/ticket panel` - Post ticket creation panel",
            inline=False,
        )
        p7.add_field(
            name="🎫 Usage",
            value="Members: Click buttons on the panel\n"
            "`/ticket assign user` - Assign ticket\n\n"
            "Automatic features:\n"
            "📝 Auto-transcripts to file\n"
            "🔐 Staff role visibility\n"
            "📌 Message history saved",
            inline=False,
        )
        pages.append(p7)

        # Page 8: Modules & Settings
        p8 = panel_embed(
            "Management Commands",
            "Configure your bot experience.",
            color=0x9B84EC,
            guild=guild,
        )
        p8.add_field(
            name="⚙️ Server Settings",
            value="`/language` - Change UI language (EN/FR)\n"
            "`/module list` - See active modules\n"
            "`/module enable name` - Activate module\n"
            "`/module disable name` - Deactivate module",
            inline=False,
        )
        p8.add_field(
            name="📊 Analytics",
            value="`/stats overview` - Server statistics\n"
            "`/stats voice` - Voice channel stats\n"
            "`/user-card` - Member profile",
            inline=False,
        )
        p8.add_field(
            name="📝 Logs & Channels",
            value="`/logs channel type` - Set log channel\n"
            "`/masterlog` - Hub centralized logs\n"
            "`/welcome setup` - Configure welcome/goodbye",
            inline=False,
        )
        pages.append(p8)

        # Page 9: Advanced Features
        p9 = panel_embed(
            "Advanced Features",
            "AI, temp voice, and more!",
            color=0x00D4FF,
            guild=guild,
        )
        p9.add_field(
            name="🤖 AI Features",
            value="`/ask question` - Ask AI anything\n"
            "`/faq add question answer` - Add FAQ\n"
            "**Requires:** `OPENAI_API_KEY` environment variable",
            inline=False,
        )
        p9.add_field(
            name="🔊 Voice Tools",
            value="`/tempvc setup` - Auto temp voice\n"
            "Members create voice channels on-demand\n"
            "Auto-deletes when empty",
            inline=False,
        )
        p9.add_field(
            name="🛡️ Welcome & Security",
            value="`/welcome setup` - Welcome messages\n"
            "`/autorole` - Auto-assign roles\n"
            "`/security raid` - Enable raid protection",
            inline=False,
        )
        pages.append(p9)

        # Page 10: Tips & Support
        p10 = discord.Embed(
            title="📖 Tips & Support",
            description="Make the most of Nota Bot!",
            color=ACCENT,
        )
        p10.add_field(
            name="💡 Quick Tips",
            value="✅ Use `/help` anytime to get back here\n"
            "✅ Commands work with buttons - no spam!\n"
            "✅ All embeds are mobile-friendly\n"
            "✅ Toggle modules without restarting\n"
            "✅ Economy resets per server",
            inline=False,
        )
        p10.add_field(
            name="⚡ Permissions Required",
            value="Most commands need `Manage Guild` permission\n"
            "Some need `Moderate Members` or `Manage Roles`\n"
            "Owner-only commands marked in help",
            inline=False,
        )
        p10.add_field(
            name="🔗 More Info",
            value="Use `/language` to switch to Français\n"
            "Report bugs: Message the owner\n"
            "Suggest features: We love feedback!",
            inline=False,
        )
        p10.set_footer(text=f"Page 10/10 • {guild_name}", icon_url=guild.icon.url if guild.icon else None)
        pages.append(p10)

        return pages

    @app_commands.command(name="help", description="Browse Nota Bot commands (public, anyone can see)")
    async def help_cmd(self, interaction: discord.Interaction) -> None:
        assert interaction.guild
        pages = self._create_help_pages(interaction.guild)
        view = PaginationView(pages=pages, user=interaction.user)
        view.update_buttons()

        await interaction.response.send_message(
            embed=view.get_embed(),
            view=view,
            ephemeral=False,  # PUBLIC: Everyone can see this help menu!
        )

    @app_commands.command(name="avatar", description="Show a member's avatar")
    @app_commands.describe(member="Member (default: you)")
    async def avatar_cmd(self, interaction: discord.Interaction, member: discord.Member | None = None) -> None:
        assert interaction.guild
        lang = await self._lang(interaction.guild)
        m = member or interaction.user
        assert isinstance(m, discord.Member)
        embed = discord.Embed(title=t(lang, "util.avatar"), color=ACCENT)
        embed.set_image(url=m.display_avatar.url)
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="serverinfo", description="Server information")
    async def serverinfo_cmd(self, interaction: discord.Interaction) -> None:
        assert interaction.guild
        g = interaction.guild
        embed = discord.Embed(title=g.name, color=ACCENT)
        if g.icon:
            embed.set_thumbnail(url=g.icon.url)
        embed.add_field(name="ID", value=str(g.id), inline=True)
        embed.add_field(name="Owner", value=str(g.owner), inline=True)
        embed.add_field(name="Members", value=str(g.member_count), inline=True)
        embed.add_field(name="Channels", value=str(len(g.channels)), inline=True)
        embed.add_field(name="Roles", value=str(len(g.roles)), inline=True)
        embed.add_field(name="Boost tier", value=str(g.premium_tier), inline=True)
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="userinfo", description="Member information")
    @app_commands.describe(member="Member (default: you)")
    async def userinfo_cmd(self, interaction: discord.Interaction, member: discord.Member | None = None) -> None:
        assert interaction.guild
        m = member or interaction.user
        assert isinstance(m, discord.Member)
        embed = discord.Embed(title=str(m), color=m.color if m.color.value else ACCENT)
        embed.set_thumbnail(url=m.display_avatar.url)
        embed.add_field(name="ID", value=str(m.id), inline=True)
        embed.add_field(name="Joined", value=discord.utils.format_dt(m.joined_at, "R") if m.joined_at else "—", inline=True)
        embed.add_field(name="Created", value=discord.utils.format_dt(m.created_at, "R"), inline=True)
        embed.add_field(name="Top role", value=m.top_role.mention, inline=True)
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="say", description="Make the bot send a message (owner)")
    @app_commands.describe(channel="Target channel", text="Message content")
    @owner_only()
    async def say_cmd(
        self,
        interaction: discord.Interaction,
        channel: discord.TextChannel,
        text: str,
    ) -> None:
        await interaction.response.send_message("Sent.", ephemeral=True)
        await channel.send(text[:2000])

    @app_commands.command(name="embed", description="Send a custom embed (owner)")
    @app_commands.describe(
        channel="Target channel",
        title="Embed title",
        body="Embed description",
        color="Hex color e.g. 5865F2",
    )
    @owner_only()
    async def embed_cmd(
        self,
        interaction: discord.Interaction,
        channel: discord.TextChannel,
        title: str,
        body: str,
        color: str = "5865F2",
    ) -> None:
        try:
            c = int(color.lstrip("#"), 16)
        except ValueError:
            c = ACCENT
        embed = discord.Embed(title=title[:256], description=body[:4000], color=c)
        await interaction.response.send_message("Sent.", ephemeral=True)
        await channel.send(embed=embed)

    @app_commands.command(name="random", description="Pick two random members (excluding bots)")
    async def random_cmd(self, interaction: discord.Interaction) -> None:
        assert interaction.guild
        lang = await self._lang(interaction.guild)
        humans = [m for m in interaction.guild.members if not m.bot]
        if len(humans) < 2:
            await interaction.response.send_message("Not enough members.", ephemeral=True)
            return
        a, b = rnd.sample(humans, 2)
        await interaction.response.send_message(
            embed=info_embed("Random", t(lang, "util.random", a=a.mention, b=b.mention))
        )

    @app_commands.command(name="test", description="Bot latency and shard info")
    async def test_cmd(self, interaction: discord.Interaction) -> None:
        lang = await self._lang(interaction.guild) if interaction.guild else "en"
        ms = int(self.bot.latency * 1000) if self.bot.latency else 0
        await interaction.response.send_message(
            embed=info_embed(
                "Test",
                t(lang, "util.test", ms=ms, gw=ms),
            ),
            ephemeral=True,
        )

    @app_commands.command(name="banner", description="Get user or server banner")
    @app_commands.describe(member="Member (default: you)")
    async def banner_cmd(
        self,
        interaction: discord.Interaction,
        member: discord.Member | None = None,
    ) -> None:
        """Voir la bannière d'un utilisateur ou du serveur."""
        if member:
            # Bannière utilisateur
            user = await self.bot.fetch_user(member.id)
            if user.banner:
                embed = discord.Embed(
                    title=f"{member}'s Banner",
                    color=ACCENT,
                )
                embed.set_image(url=user.banner.url)
                await interaction.response.send_message(embed=embed)
            else:
                await interaction.response.send_message(
                    f"{member} doesn't have a banner.",
                    ephemeral=True,
                )
        else:
            # Bannière du serveur
            if interaction.guild and interaction.guild.banner:
                embed = discord.Embed(
                    title=f"{interaction.guild.name}'s Banner",
                    color=ACCENT,
                )
                embed.set_image(url=interaction.guild.banner.url)
                await interaction.response.send_message(embed=embed)
            else:
                await interaction.response.send_message(
                    "No banner available.",
                    ephemeral=True,
                )

    @app_commands.command(name="roleinfo", description="Get information about a role")
    @app_commands.describe(role="Role to inspect")
    async def roleinfo_cmd(self, interaction: discord.Interaction, role: discord.Role) -> None:
        """Informations sur un rôle."""
        assert interaction.guild
        
        embed = discord.Embed(
            title=f"Role: {role.name}",
            description=f"ID: `{role.id}`",
            color=role.color if role.color.value else ACCENT,
        )
        
        embed.add_field(name="Members", value=str(len(role.members)), inline=True)
        embed.add_field(name="Position", value=str(role.position), inline=True)
        embed.add_field(name="Created", value=discord.utils.format_dt(role.created_at, "R"), inline=True)
        
        perms = []
        if role.permissions.administrator:
            perms.append("Administrator")
        if role.permissions.manage_guild:
            perms.append("Manage Guild")
        if role.permissions.manage_messages:
            perms.append("Manage Messages")
        if role.permissions.moderate_members:
            perms.append("Moderate Members")
        if role.permissions.ban_members:
            perms.append("Ban Members")
        if role.permissions.kick_members:
            perms.append("Kick Members")
        
        if perms:
            embed.add_field(name="Key Permissions", value=", ".join(perms), inline=False)
        
        embed.add_field(name="Mentionable", value="Yes" if role.mentionable else "No", inline=True)
        embed.add_field(name="Hoisted", value="Yes" if role.hoist else "No", inline=True)
        
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="ping", description="Check bot ping and latency")
    async def ping_cmd(self, interaction: discord.Interaction) -> None:
        """Vérifier la latence du bot."""
        lang = await self._lang(interaction.guild) if interaction.guild else "en"
        ms = int(self.bot.latency * 1000) if self.bot.latency else 0
        
        embed = discord.Embed(
            title="🏓 Ping",
            color=ACCENT,
        )
        embed.add_field(name="Bot Latency", value=f"**{ms}** ms", inline=False)
        
        await interaction.response.send_message(embed=embed, ephemeral=True)

    @app_commands.command(name="uptime", description="Bot uptime")
    async def uptime_cmd(self, interaction: discord.Interaction) -> None:
        """Afficher le temps d'activité du bot."""
        from datetime import datetime, timezone
        
        delta = datetime.now(timezone.utc) - self.bot.start_time
        days = delta.days
        hours, remainder = divmod(delta.seconds, 3600)
        minutes, _ = divmod(remainder, 60)
        
        embed = discord.Embed(
            title="⏱️ Uptime",
            description=f"**{days}** days, **{hours}** hours, **{minutes}** minutes",
            color=ACCENT,
        )
        
        await interaction.response.send_message(embed=embed, ephemeral=True)


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(UtilitiesCog(bot))  # type: ignore[arg-type]
