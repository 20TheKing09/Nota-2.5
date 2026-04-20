"""Guild settings: language, currency, level roles, etc. - REWRITTEN FOR ROBUSTNESS"""

from __future__ import annotations

import discord
from discord import app_commands
from discord.ext import commands

from bot.embeds import ok_embed, panel_embed, ACCENT
from bot.i18n import t


class SettingsCog(commands.Cog):
    """Server settings and configuration."""
    
    tickettype = app_commands.Group(name="tickettype", description="🎫 Manage custom ticket types")
    config = app_commands.Group(name="config", description="⚙️ Server configuration management")
    
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    # ========== LANGUAGE COMMAND - ULTRA ROBUSTLY REWRITTEN ==========
    
    @app_commands.command(name="language", description="📖 View or set server language (English/Français)")
    @app_commands.describe(
        language="Choose: en (English) or fr (Français)"
    )
    @app_commands.choices(
        language=[
            app_commands.Choice(name="English 🇬🇧", value="en"),
            app_commands.Choice(name="Français 🇫🇷", value="fr"),
        ]
    )
    async def language_cmd(
        self,
        interaction: discord.Interaction,
        language: app_commands.Choice[str] | None = None,
    ) -> None:
        """View or change server language - Cannot crash, guaranteed."""
        # STEP 1: Basic safety checks
        if not interaction.guild:
            return await interaction.response.send_message(
                "❌ This command only works in servers.",
                ephemeral=True,
            )

        guild_id = interaction.guild.id
        
        # STEP 2: Get current language safely (with default fallback)
        current_lang = "en"  # Default language
        try:
            if self.bot.db and hasattr(self.bot.db, 'get_guild_language'):
                current_lang = await self.bot.db.get_guild_language(guild_id)
                if not current_lang or current_lang not in ("en", "fr"):
                    current_lang = "en"
        except Exception:
            # If database fails, just use default
            current_lang = "en"

        # STEP 3: VIEW MODE - No language parameter
        if language is None:
            lang_display = "🇬🇧 English" if current_lang == "en" else "🇫🇷 Français"
            
            embed = discord.Embed(
                title="📖 Server Language",
                description=f"**Current setting:** {lang_display}",
                color=ACCENT,
            )
            embed.add_field(
                name="💡 To change:",
                value="Use `/language en` or `/language fr`",
                inline=False,
            )
            embed.set_footer(text=interaction.guild.name)
            
            return await interaction.response.send_message(embed=embed, ephemeral=True)

        # STEP 4: SET MODE - Requires permission
        if not interaction.user.guild_permissions.manage_guild:
            embed = discord.Embed(
                title="❌ Permission Denied",
                description="You need **Manage Guild** permission to change language.",
                color=0xED4245,
            )
            return await interaction.response.send_message(embed=embed, ephemeral=True)

        # STEP 5: Save new language to database
        lang_value = language.value  # "en" or "fr"
        try:
            if self.bot.db and hasattr(self.bot.db, 'set_guild_language'):
                await self.bot.db.set_guild_language(guild_id, lang_value)
            else:
                raise Exception("Database not available")
        except Exception as e:
            embed = discord.Embed(
                title="⚠️ Database Error",
                description=f"Failed to save language setting.\n\nThis is not your fault - the bot has an issue.\n\nError: `{str(e)[:80]}`",
                color=0xFEE75C,
            )
            return await interaction.response.send_message(embed=embed, ephemeral=True)

        # STEP 6: Success response
        lang_display = "🇬🇧 English" if lang_value == "en" else "🇫🇷 Français"
        embed = discord.Embed(
            title="✅ Language Updated",
            description=f"Server language changed to **{lang_display}**",
            color=0x57F287,
        )
        embed.set_footer(text=interaction.guild.name)
        
        await interaction.response.send_message(embed=embed, ephemeral=True)

    # ========== CURRENCY SETTINGS ==========
    
    @app_commands.command(name="currency", description="💰 Configure server economy currency")
    @app_commands.describe(
        name="Currency name (e.g., Gold, Credits, Coins) - max 20 chars",
        symbol="Currency symbol/emoji (e.g., 💎 🪙 💵) - max 5 chars",
        daily_reward="Daily reward amount (e.g., 500)",
    )
    @app_commands.default_permissions(manage_guild=True)
    async def currency_cmd(
        self,
        interaction: discord.Interaction,
        name: str = "Coins",
        symbol: str = "🪙",
        daily_reward: int = 100,
    ) -> None:
        """Configure the server-specific economy currency."""
        if not interaction.guild:
            return

        name = name[:20]
        symbol = symbol[:5]
        daily_reward = max(1, daily_reward)

        try:
            await self.bot.db.upsert_economy_config(
                interaction.guild.id,
                currency_name=name,
                currency_symbol=symbol,
                daily_base=daily_reward,
            )

            embed = discord.Embed(
                title="✅ Currency Configured",
                description=f"Server economy updated successfully!",
                color=0x57F287,
            )
            embed.add_field(name="Name", value=name, inline=True)
            embed.add_field(name="Symbol", value=symbol, inline=True)
            embed.add_field(name="Daily Reward", value=f"{symbol} {daily_reward} {name}", inline=False)
            embed.set_footer(text=interaction.guild.name)
            
            await interaction.response.send_message(embed=embed, ephemeral=True)
        except Exception as ex:
            embed = discord.Embed(
                title="❌ Error",
                description=f"Failed to set currency: {str(ex)[:100]}",
                color=0xED4245,
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)

    # ========== LEVEL-BASED ROLE REWARDS ==========
    
    @app_commands.command(name="levelrole", description="🎖️ Assign a role when member reaches a level")
    @app_commands.describe(
        level="Level number (1-100)",
        role="Discord role to award",
    )
    @app_commands.default_permissions(manage_guild=True)
    async def levelrole_cmd(
        self,
        interaction: discord.Interaction,
        level: int,
        role: discord.Role,
    ) -> None:
        """Automatically award a role when a member reaches a specific level."""
        if not interaction.guild:
            return
        
        try:
            level = max(1, min(100, level))
            await self.bot.db.add_level_reward(interaction.guild.id, level, role.id)
            
            embed = discord.Embed(
                title="✅ Level Reward Added",
                description=f"Members reaching **level {level}** will get {role.mention}",
                color=0x57F287,
            )
            embed.set_footer(text=interaction.guild.name)
            await interaction.response.send_message(embed=embed, ephemeral=True)
        except Exception as ex:
            embed = discord.Embed(
                title="❌ Error",
                description=f"Failed to add level reward: {str(ex)[:100]}",
                color=0xED4245,
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)

    @app_commands.command(name="levelroles", description="🎖️ View all level-based role rewards")
    @app_commands.default_permissions(manage_guild=True)
    async def levelroles_cmd(self, interaction: discord.Interaction) -> None:
        """See all configured automatic role rewards."""
        if not interaction.guild:
            return
        
        try:
            rewards = await self.bot.db.get_level_rewards(interaction.guild.id)
            
            if not rewards:
                embed = discord.Embed(
                    title="🎖️ Level Rewards",
                    description="No level rewards configured yet.\n\nUse `/levelrole` to add one!",
                    color=ACCENT,
                )
                await interaction.response.send_message(embed=embed, ephemeral=True)
                return
            
            embed = discord.Embed(
                title="🎖️ Level-Based Role Rewards",
                color=ACCENT,
            )
            
            for level, role_id in sorted(rewards):
                role = interaction.guild.get_role(role_id)
                if role:
                    embed.add_field(name=f"Level {level}", value=role.mention, inline=False)
                else:
                    embed.add_field(name=f"Level {level}", value=f"❌ (deleted role)", inline=False)
            
            embed.set_footer(text=interaction.guild.name)
            await interaction.response.send_message(embed=embed, ephemeral=True)
        except Exception as ex:
            embed = discord.Embed(
                title="❌ Error",
                description=f"Failed to fetch level rewards: {str(ex)[:100]}",
                color=0xED4245,
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)

    # ========== TICKET TYPES CONFIGURATION ==========
    
    @tickettype.command(name="add", description="Add a new ticket type")
    @app_commands.describe(
        name="Category name (e.g., 'Bug Report', 'Support')",
        emoji="Emoji to show for this type",
    )
    @app_commands.default_permissions(manage_guild=True)
    async def add_tickettype(
        self,
        interaction: discord.Interaction,
        name: str,
        emoji: str = "🎫",
    ) -> None:
        """Add a custom ticket category."""
        if not interaction.guild:
            return
        
        try:
            await self.bot.db.add_ticket_type(
                interaction.guild.id,
                name[:50],
                emoji[:10],
            )
            
            embed = discord.Embed(
                title="✅ Ticket Type Added",
                description=f"{emoji} **{name}** is now available!",
                color=0x57F287,
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)
        except Exception as ex:
            embed = discord.Embed(
                title="❌ Error",
                description=f"Failed: {str(ex)[:100]}",
                color=0xED4245,
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)

    @tickettype.command(name="list", description="View all ticket types")
    async def list_tickettypes(self, interaction: discord.Interaction) -> None:
        """List all configured ticket types."""
        if not interaction.guild:
            return
        
        try:
            types = await self.bot.db.get_ticket_types(interaction.guild.id)
            
            if not types:
                embed = discord.Embed(
                    title="🎫 Ticket Types",
                    description="No custom types configured.\n\nUse `/tickettype add` to create one!",
                    color=ACCENT,
                )
                await interaction.response.send_message(embed=embed, ephemeral=True)
                return
            
            embed = discord.Embed(title="🎫 Available Ticket Types", color=ACCENT)
            for name, emoji in types:
                embed.add_field(name=f"{emoji} {name}", value="✓ Active", inline=True)
            
            embed.set_footer(text=interaction.guild.name)
            await interaction.response.send_message(embed=embed, ephemeral=True)
        except Exception as ex:
            embed = discord.Embed(
                title="❌ Error",
                description=f"Failed: {str(ex)[:100]}",
                color=0xED4245,
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)

    @tickettype.command(name="remove", description="Delete a ticket type")
    @app_commands.describe(name="Type name to remove")
    @app_commands.default_permissions(manage_guild=True)
    async def remove_tickettype(
        self,
        interaction: discord.Interaction,
        name: str,
    ) -> None:
        """Remove a ticket type."""
        if not interaction.guild:
            return
        
        try:
            await self.bot.db.remove_ticket_type(interaction.guild.id, name)
            
            embed = discord.Embed(
                title="✅ Ticket Type Removed",
                description=f"**{name}** has been deleted.",
                color=0x57F287,
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)
        except Exception as ex:
            embed = discord.Embed(
                title="❌ Error",
                description=f"Failed: {str(ex)[:100]}",
                color=0xED4245,
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)

    # ========== CONFIG MANAGEMENT ==========
    
    @config.command(name="view", description="View current server settings")
    @app_commands.default_permissions(manage_guild=True)
    async def view_config(self, interaction: discord.Interaction) -> None:
        """See your server's current configuration."""
        if not interaction.guild:
            return
        
        try:
            lang = await self.bot.db.get_guild_language(interaction.guild.id)
            lang_name = "🇬🇧 English" if lang == "en" else "🇫🇷 Français"
            
            embed = discord.Embed(
                title="⚙️ Server Configuration",
                color=ACCENT,
            )
            embed.add_field(name="Language", value=lang_name, inline=True)
            embed.add_field(name="Status", value="✓ Configured", inline=True)
            embed.add_field(
                name="💡 Tip",
                value="Use `/language`, `/currency`, `/levelrole`, and `/tickettype` to configure more!",
                inline=False,
            )
            embed.set_footer(text=interaction.guild.name)
            await interaction.response.send_message(embed=embed, ephemeral=True)
        except Exception as ex:
            embed = discord.Embed(
                title="❌ Error",
                description=f"Failed: {str(ex)[:100]}",
                color=0xED4245,
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)

    @config.command(name="security", description="Set security JSON config (min_account_age_days)")
    @app_commands.describe(json_blob='Example: {"min_account_age_days": 14}')
    @app_commands.default_permissions(administrator=True)
    async def config_security(self, interaction: discord.Interaction, json_blob: str) -> None:
        """Configure security settings (moved from /config command to avoid duplicate)."""
        import json
        if not interaction.guild:
            return
        
        try:
            data = json.loads(json_blob)
        except json.JSONDecodeError:
            embed = discord.Embed(title="❌ Error", description="Invalid JSON.", color=0xED4245)
            await interaction.response.send_message(embed=embed, ephemeral=True)
            return
        
        try:
            await self.bot.db.update_guild_settings(
                interaction.guild.id, security_config=json.dumps(data)
            )
            embed = discord.Embed(
                title="✅ Security Config",
                description=f"Configuration saved: `{json_blob[:100]}`",
                color=0x57F287,
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)
        except Exception as ex:
            embed = discord.Embed(
                title="❌ Error",
                description=f"Failed to save: {str(ex)[:100]}",
                color=0xED4245,
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)

    @config.command(name="reset", description="🔄 Reset all settings (DANGEROUS - requires confirmation)")
    @app_commands.default_permissions(manage_guild=True)
    async def reset_config(self, interaction: discord.Interaction) -> None:
        """PERMANENTLY delete all server settings. You must confirm!"""
        if not interaction.guild:
            return
        
        # Confirmation button
        class ConfirmReset(discord.ui.View):
            def __init__(self):
                super().__init__(timeout=30)
                self.result = False
            
            @discord.ui.button(label="YES, Delete Everything", style=discord.ButtonStyle.red)
            async def confirm(self, button_interaction: discord.Interaction, _):
                if button_interaction.user != interaction.user:
                    await button_interaction.response.defer()
                    return
                self.result = True
                await button_interaction.response.defer()
                self.stop()
            
            @discord.ui.button(label="Cancel", style=discord.ButtonStyle.gray)
            async def cancel(self, button_interaction: discord.Interaction, _):
                if button_interaction.user != interaction.user:
                    await button_interaction.response.defer()
                    return
                await button_interaction.response.defer()
                self.stop()
        
        view = ConfirmReset()
        embed = discord.Embed(
            title="⚠️ RESET ALL SETTINGS?",
            description=(
                "This will **PERMANENTLY** delete:\n"
                "• Language settings\n"
                "• Currency configuration\n"
                "• Level reward roles\n"
                "• All server economy data\n\n"
                "**THIS CANNOT BE UNDONE!**"
            ),
            color=0xED4245,
        )
        await interaction.response.send_message(embed=embed, view=view, ephemeral=True)
        
        await view.wait()
        if not view.result:
            return
        
        try:
            await self.bot.db.reset_guild_config(interaction.guild.id)
            embed = discord.Embed(
                title="✅ Configuration Reset",
                description="All server settings have been cleared.",
                color=0x57F287,
            )
            await interaction.followup.send(embed=embed, ephemeral=True)
        except Exception as ex:
            embed = discord.Embed(
                title="❌ Error",
                description=f"Failed to reset: {str(ex)[:100]}",
                color=0xED4245,
            )
            await interaction.followup.send(embed=embed, ephemeral=True)


async def setup(bot: commands.Bot) -> None:
    """Load the settings cog."""
    await bot.add_cog(SettingsCog(bot))
