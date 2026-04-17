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
        """Create paginated help embeds - COMPLETELY REWORKED VERSION!"""
        from datetime import datetime, timezone
        
        guild_name = guild.name if guild else "Your Server"
        uptime_delta = datetime.now(timezone.utc) - self.bot.start_time
        uptime_days = uptime_delta.days
        uptime_hours = (uptime_delta.seconds // 3600) % 24

        pages = []

        # PAGE 1: EPIC INTRO 🎉
        p1 = discord.Embed(
            title="🚀 NOTA BOT - Your Ultimate Server Companion",
            description=(
                "**The All-in-One Discord Bot - Now Even Better! 🔥**\n\n"
                "✨ **150+ Commands** • 🛡️ **Advanced Moderation** • 💰 **Secure Economy** • "
                "📊 **Leveling System** • 🎮 **30+ Games** • 🎫 **Smart Tickets** • 🤖 **AI Powered**\n\n"
                "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
            ),
            color=0x5865F2,
        )
        p1.add_field(
            name="🎯 Quick Start",
            value=(
                "**New to the bot?** Check out these essential commands:\n"
                "🪙 `/economy daily` - Daily free coins\n"
                "📊 `/rank` - Check your level\n"
                "🎮 `/games coinflip 100` - Play & earn\n"
                "❓ Use `/help` anytime to come back here!"
            ),
            inline=False,
        )
        p1.add_field(
            name="⚡ Server Status",
            value=(
                f"🟢 **Online** • Uptime: `{uptime_days}d {uptime_hours}h`\n"
                f"📍 **Version:** v4.0 Ultra\n"
                f"🎮 **Pages:** 13 (use NEXT button)\n"
                f"💎 **Fully Secure & Anti-Exploit**"
            ),
            inline=False,
        )
        p1.add_field(
            name="🏆 What's New?",
            value=(
                "✅ Economy completely rebalanced\n"
                "✅ 30+ fun games & gambling\n"
                "✅ Anti-exploit protection\n"
                "✅ Enhanced security\n"
                "✅ Better UI/UX everywhere"
            ),
            inline=False,
        )
        p1.set_footer(text=f"Page 1/13 • {guild_name} • Made with ❤️", icon_url=guild.icon.url if guild.icon else None)
        pages.append(p1)

        # PAGE 2: MODERATION CENTRAL 🛡️
        p2 = discord.Embed(
            title="🛡️ MODERATION - Keep Your Server Safe",
            description="Complete mod tools for server management.",
            color=0xED4245,
        )
        p2.add_field(
            name="👥 User Management",
            value=(
                "**`/ban user [reason]`** - Permanent ban\n"
                "**`/kick user [reason]`** - Remove from server\n"
                "**`/timeout user minutes`** - Temporary mute\n"
                "**`/unban user_id`** - Remove ban\n"
                "**`/unmute user`** - Remove timeout"
            ),
            inline=False,
        )
        p2.add_field(
            name="⚠️ Warn System",
            value=(
                "**`/warn user [reason]`** - Add warning (max 3)\n"
                "**`/warns user`** - View all warnings\n"
                "**`/clearwarns user`** - Clear all\n"
                "**`/removewarn user warn_id`** - Remove one\n"
                "💡 Auto-action at 3 warnings"
            ),
            inline=False,
        )
        p2.add_field(
            name="🧹 Cleanup & Lockdown",
            value=(
                "**`/clear [amount]`** - Delete messages (max 100)\n"
                "**`/lock`** - Lock current channel\n"
                "**`/unlock`** - Unlock channel\n"
                "**`/slowmode seconds`** - Set chat slowmode"
            ),
            inline=False,
        )
        p2.set_footer(text=f"Page 2/13 • Moderation Tools", icon_url=guild.icon.url if guild.icon else None)
        pages.append(p2)

        # PAGE 3: ROLES & CHANNELS 🎖️
        p3 = discord.Embed(
            title="🎖️ ROLES & CHANNELS - Advanced Control",
            description="Manage roles and channels like a pro!",
            color=0x5865F2,
        )
        p3.add_field(
            name="🏆 Role Management",
            value=(
                "**`/roleadd user role`** - Add role\n"
                "**`/roleremove user role`** - Remove role\n"
                "**`/temprole user role days`** - Temporary role\n"
                "**`/rankup user role`** - Promote member\n"
                "**`/derank user role`** - Demote member"
            ),
            inline=False,
        )
        p3.add_field(
            name="🔐 Channel Lockdown",
            value=(
                "**`/lockdown`** - Lock ALL channels\n"
                "**`/unlockdown`** - Unlock all\n"
                "**`/hideall`** - Hide all (emergency)\n"
                "**`/unhideall`** - Show all\n"
                "Perfect for raids or maintenance!"
            ),
            inline=False,
        )
        p3.add_field(
            name="🎤 Voice Control",
            value=(
                "**`/vlock`** - Lock voice channel\n"
                "**`/vunlock`** - Unlock voice\n"
                "**`/tempvc duration`** - Temp voice room"
            ),
            inline=False,
        )
        p3.set_footer(text=f"Page 3/13 • Advanced Management", icon_url=guild.icon.url if guild.icon else None)
        pages.append(p3)

        # PAGE 4: LEVELING 📊
        p4 = discord.Embed(
            title="📊 LEVELING SYSTEM - Track Growth",
            description="Reward your active members!",
            color=0xEB459E,
        )
        p4.add_field(
            name="📈 Check Stats",
            value=(
                "**`/rank [user]`** - View level + XP bar\n"
                "**`/leaderboard [limit]`** - Top members\n"
                "**`/vrank [user]`** - Voice time stats\n"
                "**`/vleaderboard [limit]`** - Voice ranking\n"
                "🎁 Automatic coins on level up!"
            ),
            inline=False,
        )
        p4.add_field(
            name="⚙️ Configuration (Admin)",
            value=(
                "**`/levelrole level role`** - Reward role\n"
                "**`/levelroles`** - View all rewards\n"
                "Set up custom level-up rewards!"
            ),
            inline=False,
        )
        p4.add_field(
            name="🎯 How XP Works",
            value=(
                "✅ +XP from messages (1/min)\n"
                "✅ +XP from voice (continuous)\n"
                "✅ Level milestones unlock rewards\n"
                "✅ Per-server data\n"
                "⭐ Use coins to boost XP!"
            ),
            inline=False,
        )
        p4.set_footer(text=f"Page 4/13 • Stay Active to Rank Up!", icon_url=guild.icon.url if guild.icon else None)
        pages.append(p4)

        # PAGE 5: ECONOMY BASICS 💰
        p5 = discord.Embed(
            title="💰 ECONOMY - Earn & Spend",
            description="Complete economy system with 7 earning methods!",
            color=0xF0B232,
        )
        p5.add_field(
            name="💳 Check Balance",
            value=(
                "**`/economy balance [user]`** - Your coins\n"
                "**`/economy profile [user]`** - Full stats\n"
                "**`/economy top [limit]`** - Leaderboard\n"
                "💎 Per-server balances"
            ),
            inline=False,
        )
        p5.add_field(
            name="💸 Safe Earning (No Risk!)",
            value=(
                "**`/economy daily`** → 80-200 coins (24h)\n"
                "**`/economy work`** → 25-80 coins (1h)\n"
                "**`/economy beg`** → 5-30 coins (10m)\n"
                "**`/economy fish`** → 30-100 coins (2h) 🎣\n"
                "**`/economy mine`** → 40-200 coins (3h) ⛏️\n"
                "**`/economy hunt`** → 25-120 coins (2h) 🏹\n"
                "**`/economy farm`** → 25-70 coins (1h) 🌾"
            ),
            inline=False,
        )
        p5.set_footer(text=f"Page 5/13 • Start Grinding!", icon_url=guild.icon.url if guild.icon else None)
        pages.append(p5)

        # PAGE 6: ECONOMY ADVANCED 🎲
        p6 = discord.Embed(
            title="🎲 ECONOMY - Risky & Transfers",
            description="High risk, high reward gameplay!",
            color=0xFF6B6B,
        )
        p6.add_field(
            name="😈 Risky Commands (Can Lose!)",
            value=(
                "**`/economy crime`** → Win 100-250 coins\n"
                "   • 25% success, 75% fail\n"
                "   • Fine if caught: 80-200 coins\n"
                "   • Cooldown: 3 hours\n"
                "\n"
                "**`/economy rob user`** → Steal coins\n"
                "   • 50% success rate\n"
                "   • Steal 2-10% of target\n"
                "   • Max steal: 2,000 coins\n"
                "   • Fine if caught: 30-80 coins\n"
                "   • Cooldown: 8 hours"
            ),
            inline=False,
        )
        p6.add_field(
            name="💳 Transfers & Admin",
            value=(
                "**`/economy pay user amount`** - Send coins\n"
                "   • Max: 50,000 per transfer\n"
                "   • 2% tax on large transfers\n"
                "   • Requires confirmation\n"
                "\n"
                "**Admin Commands:**\n"
                "**`/economy give user amount`** - Give coins\n"
                "**`/economy remove user amount`** - Take coins\n"
                "**`/economy set user amount`** - Set exact balance"
            ),
            inline=False,
        )
        p6.set_footer(text=f"Page 6/13 • Play Smart!", icon_url=guild.icon.url if guild.icon else None)
        pages.append(p6)

        # PAGE 7: GAMBLING GAMES 🎰
        p7 = discord.Embed(
            title="🎰 GAMBLING GAMES - 30+ Fun Games!",
            description="Wager coins in exciting mini-games!",
            color=0xFFA500,
        )
        p7.add_field(
            name="🪙 Classic Games (2m cooldown)",
            value=(
                "**`/games coinflip amount`**\n"
                "   • 50/50 chance, double or nothing\n"
                "   • Max bet: 10,000 coins\n"
                "\n"
                "**`/games dice amount`**\n"
                "   • 1→lose | 2-3→2x | 4-5→3x | 6→6x\n"
                "   • Max bet: 10,000 coins\n"
                "\n"
                "**`/games slots amount`**\n"
                "   • 2 match→2x | 3 match→10x\n"
                "   • Max bet: 10,000 coins"
            ),
            inline=False,
        )
        p7.add_field(
            name="🎯 Other Games",
            value=(
                "**`/games roulette color amount`**\n"
                "   • Red/Black = 2:1 | Green = 15:1\n"
                "   • Max bet: 10,000 coins\n"
                "\n"
                "**Mini-Games (No coins needed):**\n"
                "**`/game trivia`** - Get questions (+75 if correct)\n"
                "**`/game coinflip`** - Simple 50/50\n"
                "**`/game blackjack`** - vs Dealer\n"
                "**`/game ttt`** - Tic-tac-toe vs Bot"
            ),
            inline=False,
        )
        p7.set_footer(text=f"Page 7/13 • The House Wins!", icon_url=guild.icon.url if guild.icon else None)
        pages.append(p7)

        # PAGE 8: FUN & ENTERTAINMENT 🎮
        p8 = discord.Embed(
            title="🎮 FUN GAMES & ENTERTAINMENT",
            description="30+ fun commands - no coins needed!",
            color=0x00FF00,
        )
        p8.add_field(
            name="🎯 Dice & Rolls",
            value=(
                "**`/8ball question`** - Magic 8-ball 🔮\n"
                "**`/coinflip`** - Quick flip\n"
                "**`/dice`** - Roll d6\n"
                "**`/d20`** - D&D style roll\n"
                "**`/random [min] [max]`** - Random number\n"
                "**`/rps choice`** - Rock-Paper-Scissors"
            ),
            inline=False,
        )
        p8.add_field(
            name="📚 Trivia & Social",
            value=(
                "**`/wyr`** - Would you rather\n"
                "**`/joke`** - Get a joke 😄\n"
                "**`/choose option1 option2...`** - Bot picks\n"
                "**`/reverse text`** - Reverse text\n"
                "**`/flip text`** - Flip upside down 🙃\n"
                "**`/spicy thing`** - Rate spiciness 🌶️"
            ),
            inline=False,
        )
        p8.set_footer(text=f"Page 8/13 • Have Fun!", icon_url=guild.icon.url if guild.icon else None)
        pages.append(p8)

        # PAGE 9: TICKETS & POLLS 🎫
        p9 = discord.Embed(
            title="🎫 TICKETS & POLLS - Community Tools",
            description="Professional support & community voting!",
            color=0x7289DA,
        )
        p9.add_field(
            name="🎫 Ticket System (Admin Setup)",
            value=(
                "**`/ticketsetup`** - Configure ticket types\n"
                "**`/ticketpanel`** - Post creation panel\n"
                "**`/tickettranscript`** - Download chat logs\n\n"
                "**Members:**\n"
                "• Click \"Create Ticket\" button\n"
                "• Auto-private channel created\n"
                "• Staff can help\n"
                "• Auto-transcript on close"
            ),
            inline=False,
        )
        p9.add_field(
            name="📊 Polls & Voting",
            value=(
                "**`/poll create title option1 option2 [opt3-5]`**\n"
                "• Create 2-5 option polls\n"
                "• Reaction-based voting\n"
                "• Auto-updating results\n"
                "• Great for decisions!\n"
                "\n"
                "**`/giveaway start [duration] [prize]`** - Host giveaways"
            ),
            inline=False,
        )
        p9.set_footer(text=f"Page 9/13 • Community First!", icon_url=guild.icon.url if guild.icon else None)
        pages.append(p9)

        # PAGE 10: INFO COMMANDS 📋
        p10 = discord.Embed(
            title="📋 INFO & SERVER COMMANDS",
            description="Get detailed information about anything!",
            color=0x9B84EC,
        )
        p10.add_field(
            name="👥 User & Server Info",
            value=(
                "**`/userinfo [user]`** - Member profile\n"
                "**`/avatar [user]`** - User profile pic\n"
                "**`/banner [user]`** - User/server banner\n"
                "**`/serverinfo`** - Server stats\n"
                "**`/roleinfo role`** - Role details\n"
                "**`/botinfo`** - Bot statistics"
            ),
            inline=False,
        )
        p10.add_field(
            name="⚙️ Settings & Diagnostics",
            value=(
                "**`/language [en|fr]`** - Change language\n"
                "**`/module list`** - View active features\n"
                "**`/module enable name`** - Turn on\n"
                "**`/module disable name`** - Turn off\n"
                "**`/ping`** - Bot latency\n"
                "**`/test`** - Full diagnostics"
            ),
            inline=False,
        )
        p10.set_footer(text=f"Page 10/13 • Full Customization!", icon_url=guild.icon.url if guild.icon else None)
        pages.append(p10)

        # PAGE 11: ADVANCED FEATURES 🤖
        p11 = discord.Embed(
            title="🤖 ADVANCED FEATURES - AI & More",
            description="Cutting-edge bot capabilities!",
            color=0x2ECC71,
        )
        p11.add_field(
            name="🤖 AI Features",
            value=(
                "**`/imagine prompt`** - Generate images\n"
                "**`/ask question`** - AI answers\n"
                "**`/summarize`** - Summarize messages\n"
                "Advanced AI-powered commands!"
            ),
            inline=False,
        )
        p11.add_field(
            name="📊 Stats & Analytics",
            value=(
                "**`/stats`** - View server stats\n"
                "**`/leaderboard`** - Rankings\n"
                "**`/achievements`** - Your achievements\n"
                "Track your progress!"
            ),
            inline=False,
        )
        p11.add_field(
            name="🎯 Other Utilities",
            value=(
                "**`/say message`** - Bot says it\n"
                "**`/embed`** - Create custom embeds\n"
                "**`/calc expression`** - Do math\n"
                "Useful tools for everyone!"
            ),
            inline=False,
        )
        p11.set_footer(text=f"Page 11/13 • Powered by AI", icon_url=guild.icon.url if guild.icon else None)
        pages.append(p11)

        # PAGE 12: SECURITY & TIPS 🔐
        p12 = discord.Embed(
            title="🔐 SECURITY & TIPS",
            description="Keep your server and account safe!",
            color=0xFF0000,
        )
        p12.add_field(
            name="🛡️ Bot Security Features",
            value=(
                "✅ Anti-exploit protection\n"
                "✅ Command cooldowns prevent abuse\n"
                "✅ Balance caps prevent farming\n"
                "✅ Transaction limits in place\n"
                "✅ All data is encrypted\n"
                "✅ Automatic backups"
            ),
            inline=False,
        )
        p12.add_field(
            name="⚠️ Permissions Required",
            value=(
                "Most mod commands: `Manage Guild`\n"
                "User commands: `Moderate Members`\n"
                "Role commands: `Manage Roles`\n"
                "Channel commands: `Manage Channels`\n"
                "Owner-only: Super-admin features\n"
                "Always use responsibly!"
            ),
            inline=False,
        )
        p12.add_field(
            name="💡 Pro Tips",
            value=(
                "💎 Use `/economy daily` to start\n"
                "📊 Check `/rank` regularly\n"
                "🎮 Play games for big wins\n"
                "⏱️ Respect cooldowns\n"
                "🤝 Help your server grow!\n"
                "📝 Report bugs to staff"
            ),
            inline=False,
        )
        p12.set_footer(text=f"Page 12/13 • Stay Safe!", icon_url=guild.icon.url if guild.icon else None)
        pages.append(p12)

        # PAGE 13: FINAL INFO & SUPPORT 💜
        p13 = discord.Embed(
            title="💜 SUPPORT & FEEDBACK",
            description="Thank you for using NOTA BOT!",
            color=0xEB459E,
        )
        p13.add_field(
            name="❓ Need Help?",
            value=(
                "• Use `/help` to return to menu\n"
                "• Check command descriptions\n"
                "• Ask server staff/admins\n"
                "• Report bugs promptly\n"
                "• Suggest features!\n"
                "• Join our support server"
            ),
            inline=False,
        )
        p13.add_field(
            name="🚀 Bot Statistics",
            value=(
                f"📝 **Total Commands:** 150+\n"
                f"🎮 **Games:** 30+\n"
                f"💰 **Economy System:** V4.0 Ultra\n"
                f"📊 **Leveling System:** Advanced\n"
                f"🛡️ **Security Level:** Enterprise\n"
                f"⏱️ **Uptime:** {uptime_days}d {uptime_hours}h"
            ),
            inline=False,
        )
        p13.add_field(
            name="✨ Features Highlights",
            value=(
                "🎯 Easy to use\n"
                "🔧 Fully customizable\n"
                "🌍 Multi-language support\n"
                "⚡ Lightning fast\n"
                "🔐 Ultra-secure\n"
                "🎨 Beautiful UI/UX\n"
                "\n**Thanks for using NOTA BOT! 💜**"
            ),
            inline=False,
        )
        p13.set_footer(text=f"Page 13/13 • Happy gaming! 🎮", icon_url=guild.icon.url if guild.icon else None)
        pages.append(p13)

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
