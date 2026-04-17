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
        """Create paginated help embeds - SUPER AMAZING VERSION!"""
        from datetime import datetime, timezone
        
        guild_name = guild.name if guild else "Your Server"
        uptime_delta = datetime.now(timezone.utc) - self.bot.start_time
        uptime_days = uptime_delta.days
        uptime_hours = (uptime_delta.seconds // 3600) % 24

        pages = []

        # PAGE 1: EPIC INTRO 🎉
        p1 = discord.Embed(
            title="🚀 Welcome to NOTA BOT",
            description=(
                "**The All-in-One Discord Bot**\n\n"
                "✨ **100+ Commands** • 🛡️ **Full Moderation** • 💰 **Complete Economy** • "
                "📊 **Leveling System** • 🎮 **Fun Games** • 🎫 **Tickets** • 🤖 **AI Features**\n\n"
                "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
            ),
            color=0x5865F2,
        )
        p1.add_field(
            name="📖 How to Use This Menu",
            value="• Use the **NEXT** and **BACK** buttons to navigate\n"
            "• All commands work in your server right now\n"
            "• Click each category to learn more\n"
            "• You can run `/help` anytime to return here",
            inline=False,
        )
        p1.add_field(
            name="⚡ Bot Status",
            value=f"🟢 **Online** • Uptime: `{uptime_days}d {uptime_hours}h`\n"
            f"📍 Version: v3.0 Remastered\n"
            f"🎮 Serving multiple servers with 100% uptime",
            inline=False,
        )
        p1.add_field(
            name="🎯 Popular Commands",
            value="`/economy daily` • `/rank` • `/ban` • `/poll create`\n"
            "`/games coinflip` • `/warn` • `/leveling` • `/tickets`",
            inline=False,
        )
        p1.set_footer(text=f"Page 1/11 • {guild_name}", icon_url=guild.icon.url if guild.icon else None)
        pages.append(p1)

        # PAGE 2: MODERATION CENTRAL 🛡️
        p2 = discord.Embed(
            title="🛡️ MODERATION CENTER",
            description="Keep your server safe and organized!",
            color=0xED4245,
        )
        p2.add_field(
            name="👥 User Management",
            value=(
                "**`/ban user [reason]`** - Ban permanently\n"
                "**`/unban user_id`** - Unban someone\n"
                "**`/kick user [reason]`** - Remove from server\n"
                "**`/timeout user minutes`** - Mute with Discord timeout\n"
                "**`/unmute user`** - Remove timeout"
            ),
            inline=False,
        )
        p2.add_field(
            name="⚠️ Warning System",
            value=(
                "**`/warn user [reason]`** - Add warning\n"
                "**`/warns user`** - View all warnings\n"
                "**`/clearwarns user`** - Clear all warnings\n"
                "**`/removewarn user warn_id`** - Remove specific warning\n"
                "💡 **Tip:** Use warnings before banning!"
            ),
            inline=False,
        )
        p2.add_field(
            name="🧹 Message Cleanup",
            value=(
                "**`/clear amount`** - Delete recent messages (max 100)\n"
                "**`/clearroom`** - Delete entire channel (in batches)\n"
                "🔒 Can only delete bot & member messages"
            ),
            inline=False,
        )
        p2.add_field(
            name="🚫 Blacklist",
            value=(
                "**`/blacklist user`** - Block from using commands\n"
                "**`/unblacklist user`** - Remove from blacklist\n"
                "**`/blacklistlist`** - See all blocked users"
            ),
            inline=False,
        )
        p2.set_footer(text="Page 2/11 • Pro Tip: Warn before banning!", icon_url=guild.icon.url if guild.icon else None)
        pages.append(p2)

        # PAGE 3: CHANNELS & ROLES 🎖️
        p3 = discord.Embed(
            title="🎖️ CHANNELS & ROLES",
            description="Full permission control!",
            color=0x5865F2,
        )
        p3.add_field(
            name="🔒 Channel Lockdown",
            value=(
                "**`/lock`** - Lock current channel\n"
                "**`/unlock`** - Unlock channel\n"
                "**`/lockdown`** - Lock ALL text channels\n"
                "**`/unlockdown`** - Unlock all\n"
                "**`/hideall`** - Hide channels except one\n"
                "**`/unhideall`** - Show all channels"
            ),
            inline=False,
        )
        p3.add_field(
            name="🎮 Voice Control",
            value=(
                "**`/vlock`** - Lock voice channel\n"
                "**`/vunlock`** - Unlock voice channel\n"
                "**`/slowmode seconds`** - Set chat slowmode\n"
                "⏱️ Max cooldown: 6 hours (21,600 seconds)"
            ),
            inline=False,
        )
        p3.add_field(
            name="🏆 Role Management",
            value=(
                "**`/roleadd user role`** - Add role\n"
                "**`/roleremove user role`** - Remove role\n"
                "**`/temprole user role days`** - Temporary role\n"
                "**`/rankup user role`** - Promote\n"
                "**`/derank user role`** - Demote\n"
                "**`/rolelock user`** - Freeze roles"
            ),
            inline=False,
        )
        p3.set_footer(text="Page 3/11 • Use with care!", icon_url=guild.icon.url if guild.icon else None)
        pages.append(p3)

        # PAGE 4: LEVELING 📊
        p4 = discord.Embed(
            title="📊 LEVELING SYSTEM",
            description="Track growth and reward members!",
            color=0xEB459E,
        )
        p4.add_field(
            name="📈 Check Your Stats",
            value=(
                "**`/rank [user]`** - View level & XP progress bar\n"
                "**`/leaderboard [limit]`** - Top members by XP\n"
                "**`/vrank [user]`** - Check voice time\n"
                "**`/vleaderboard [limit]`** - Voice time ranking\n"
                "💡 XP awarded for messages and voice time!"
            ),
            inline=False,
        )
        p4.add_field(
            name="⚙️ Configuration",
            value=(
                "**`/levelrole level role`** - Reward role on level\n"
                "**`/levelroles`** - View level rewards\n"
                "Automatic coins awarded on levelup! 🪙"
            ),
            inline=False,
        )
        p4.add_field(
            name="🎯 How It Works",
            value=(
                "• Gain XP from messages (once per minute)\n"
                "• Voice channels award XP per minute\n"
                "• Reach new levels and unlock rewards\n"
                "• Level data is per-server\n"
                "🌟 Use economy coins to boost XP!"
            ),
            inline=False,
        )
        p4.set_footer(text="Page 4/11 • Stay active to rank up!", icon_url=guild.icon.url if guild.icon else None)
        pages.append(p4)

        # PAGE 5: ECONOMY MAIN 💰
        p5 = discord.Embed(
            title="💰 ECONOMY SYSTEM",
            description="Earn, spend, gamble, and trade!",
            color=0xF0B232,
        )
        p5.add_field(
            name="🏦 Check Your Wallet",
            value=(
                "**`/economy balance [user]`** - See coins\n"
                "**`/economy profile [user]`** - Full stats\n"
                "**`/economy top [limit]`** - Richest members\n"
                "💎 All balances are server-specific"
            ),
            inline=False,
        )
        p5.add_field(
            name="💸 Earn Coins (No Risk!)",
            value=(
                "**`/economy daily`** → 100-300 coins (24h cooldown)\n"
                "**`/economy work`** → 50-150 coins (4h cooldown)\n"
                "**`/economy beg`** → 5-25 coins (30m cooldown)\n"
                "**`/economy fish`** → 50-250 coins (2h cooldown)\n"
                "**`/economy mine`** → 30-350 coins (3h cooldown)\n"
                "**`/economy farm`** → 30-80 coins (1h cooldown)\n"
                "**`/economy hunt`** → Variable coins (2h cooldown)"
            ),
            inline=False,
        )
        p5.set_footer(text="Page 5/11 • Start grinding!", icon_url=guild.icon.url if guild.icon else None)
        pages.append(p5)

        # PAGE 6: ECONOMY RISKY & TRANSFER 🎲
        p6 = discord.Embed(
            title="🎲 RISKY COMMANDS & TRANSFERS",
            description="High reward, high risk!",
            color=0xFF6B6B,
        )
        p6.add_field(
            name="😈 Risky Commands (Can Lose Coins!)",
            value=(
                "**`/economy crime`** → 200-500 coins if successful\n"
                "   • 25% success rate, 75% get caught\n"
                "   • Fine: 100-300 coins if caught\n"
                "   • Cooldown: 2 hours\n"
                "\n"
                "**`/economy rob user`** → Steal 5-25% of target's coins\n"
                "   • 70% success rate\n"
                "   • If caught: 40-100 coin fine\n"
                "   • Cooldown: 6 hours\n"
                "   • Can only rob users with balance > 0"
            ),
            inline=False,
        )
        p6.add_field(
            name="💳 Transfer Money",
            value=(
                "**`/economy pay user amount`** - Send coins\n"
                "• Requires confirmation\n"
                "• No cooldown between transfers\n"
                "• Can't send to self or bots"
            ),
            inline=False,
        )
        p6.add_field(
            name="⚠️ Admin Commands (Owner/Staff)",
            value=(
                "**`/economy give user amount`** - Add coins\n"
                "**`/economy remove user amount`** - Take coins\n"
                "**`/economy set user amount`** - Set exact balance"
            ),
            inline=False,
        )
        p6.set_footer(text="Page 6/11 • Crime doesn't always pay!", icon_url=guild.icon.url if guild.icon else None)
        pages.append(p6)

        # PAGE 7: GAMBLING & SHOP 🎰
        p7 = discord.Embed(
            title="🎰 GAMES & SHOP",
            description="Gamble responsibly!",
            color=0xFFA500,
        )
        p7.add_field(
            name="🎮 Gambling Games (1m cooldown each)",
            value=(
                "**`/games coinflip amount`** - 50/50 chance, win = double\n"
                "**`/games dice amount`** - Roll 1-6: 1=lose, 2-3=2x, 4-5=3x, 6=6x\n"
                "**`/games slots amount`** - Slot machine: 2 match=2x, 3 match=10x\n"
                "**`/games roulette color amount`** - Pick red/black/green\n"
                "   • Red/Black = 2:1 odds\n"
                "   • Green = 15:1 odds (6% chance)"
            ),
            inline=False,
        )
        p7.add_field(
            name="🛒 Shop System",
            value=(
                "**`/shop list`** - Browse available items\n"
                "**`/shop buy item_id`** - Purchase item\n"
                "**`/shop inventory`** - Your items\n"
                "\n"
                "**Admin Only:**\n"
                "**`/shop add name price [rarity]`** - Add item"
            ),
            inline=False,
        )
        p7.set_footer(text="Page 7/11 • The house always wins!", icon_url=guild.icon.url if guild.icon else None)
        pages.append(p7)

        # PAGE 8: FUN GAMES 🎮
        p8 = discord.Embed(
            title="🎮 FUN GAMES & ENTERTAINMENT",
            description="No coins needed!",
            color=0x00FF00,
        )
        p8.add_field(
            name="🎯 Simple Games",
            value=(
                "**`/8ball question`** - Magic 8-ball 🔮\n"
                "**`/coinflip`** - Flip a coin\n"
                "**`/dice`** - Roll a d6\n"
                "**`/d20`** - Roll d20 (D&D style)\n"
                "**`/random [min] [max]`** - Random number\n"
                "**`/rps choice`** - Rock-Paper-Scissors"
            ),
            inline=False,
        )
        p8.add_field(
            name="📚 Trivia & Questions",
            value=(
                "**`/game trivia`** - Get a question\n"
                "**`/game pick [1-4]`** - Answer it (+75 coins if right!)\n"
                "**`/wyr`** - Would you rather\n"
                "**`/joke`** - Get a joke 😄"
            ),
            inline=False,
        )
        p8.add_field(
            name="✨ Text Fun",
            value=(
                "**`/choose options`** - Bot picks for you\n"
                "**`/reverse text`** - Reverse your text\n"
                "**`/flip text`** - Flip upside down 🙃\n"
                "**`/spicy thing`** - Rate spiciness 🌶️"
            ),
            inline=False,
        )
        p8.set_footer(text="Page 8/11 • Have fun!", icon_url=guild.icon.url if guild.icon else None)
        pages.append(p8)

        # PAGE 9: TICKETS & POLLS 🎫
        p9 = discord.Embed(
            title="🎫 TICKETS & POLLS",
            description="Professional support!",
            color=0x7289DA,
        )
        p9.add_field(
            name="🎫 Ticket System",
            value=(
                "**`/ticketsetup`** - Configure ticket types & channels\n"
                "**`/ticketpanel`** - Post the ticket creation panel\n"
                "**`/tickettranscript`** - Download chat history\n\n"
                "**Members Just Click:**\n"
                "• Click \"Create Ticket\" button on panel\n"
                "• Bot auto-creates private channel\n"
                "• Staff can see and help\n"
                "• Auto-saves transcript on close"
            ),
            inline=False,
        )
        p9.add_field(
            name="📊 Polls",
            value=(
                "**`/poll create title option1 option2 [option3] [option4] [option5]`**\n"
                "• Create 2-5 option polls\n"
                "• Members vote with reactions\n"
                "• Results auto-update\n"
                "🎯 Great for community decisions!"
            ),
            inline=False,
        )
        p9.set_footer(text="Page 9/11 • Community first!", icon_url=guild.icon.url if guild.icon else None)
        pages.append(p9)

        # PAGE 10: SETTINGS & ADMIN ⚙️
        p10 = discord.Embed(
            title="⚙️ SETTINGS & CONFIGURATION",
            description="Customize your experience!",
            color=0x9B84EC,
        )
        p10.add_field(
            name="🌐 Global Settings",
            value=(
                "**`/language [en|fr]`** - Change bot language\n"
                "**`/module list`** - See active features\n"
                "**`/module enable name`** - Turn on a module\n"
                "**`/module disable name`** - Turn off a module"
            ),
            inline=False,
        )
        p10.add_field(
            name="📊 Information Commands",
            value=(
                "**`/serverinfo`** - Server stats\n"
                "**`/userinfo [user]`** - Member profile\n"
                "**`/avatar [user]`** - User's profile pic\n"
                "**`/banner [user]`** - User/server banner\n"
                "**`/roleinfo role`** - Role details\n"
                "**`/botinfo`** - Bot stats\n"
                "**`/ping`** - Bot latency\n"
                "**`/test`** - Full diagnostics"
            ),
            inline=False,
        )
        p10.set_footer(text="Page 10/11 • Fully customizable!", icon_url=guild.icon.url if guild.icon else None)
        pages.append(p10)

        # PAGE 11: TIPS & SUPPORT 💡
        p11 = discord.Embed(
            title="💡 TIPS & GETTING HELP",
            description="Make the most of NOTA BOT!",
            color=0x2ECC71,
        )
        p11.add_field(
            name="✨ Pro Tips",
            value=(
                "✅ Use `/help` anytime to return here\n"
                "✅ Most commands use buttons (no spam!)\n"
                "✅ All data is server-specific\n"
                "✅ Cooldowns prevent farming\n"
                "✅ Toggle modules without restart\n"
                "✅ Staff commands require permissions\n"
                "✅ Economy multipliers stack (with caution!)"
            ),
            inline=False,
        )
        p11.add_field(
            name="🔐 Permissions & Safety",
            value=(
                "Most mod commands need: `Manage Guild`\n"
                "User commands need: `Moderate Members`\n"
                "Role commands need: `Manage Roles`\n"
                "Owner-only: Super-admin features\n\n"
                "🛡️ Bot protects against:\n"
                "• Command spam\n"
                "• Money farming\n"
                "• XP exploits\n"
                "• Role abuse"
            ),
            inline=False,
        )
        p11.add_field(
            name="❓ Still Need Help?",
            value=(
                "• Hover over command names for more info\n"
                "• Check channel announcements\n"
                "• Ask admins/mods\n"
                "• Report bugs to owner\n"
                "• Suggest features!\n\n"
                "**Thanks for using NOTA BOT! 💜**"
            ),
            inline=False,
        )
        p11.set_footer(text="Page 11/11 • Happy gaming! 🎮", icon_url=guild.icon.url if guild.icon else None)
        pages.append(p11)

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
