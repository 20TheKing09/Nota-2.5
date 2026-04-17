"""
UTILITIES & ADVANCED FEATURES V1
Includes: Investing, Loans, Businesses, & More

NEW COMMANDS:
- /economy invest: Invest coins for returns
- /economy loan: Borrow coins with interest
- /economy business: Start passive income business
- /shop sell: Sell items back
- /economy tip: Quick payment without confirmation
"""

import asyncio
import random
from datetime import datetime, timedelta, timezone
from typing import TYPE_CHECKING

import discord
from discord import app_commands
from discord.ext import commands, tasks

from bot.embeds import ok_embed, err_embed, hero_embed, panel_embed
from bot.modules_util import module_enabled

if TYPE_CHECKING:
    from bot.core import Bot

SUCCESS = 0x00FF00
ERROR = 0xFF0000
GOLD = 0xFFD700

# ========================================================================
# UTILITIES & ADVANCED ECONOMY COG
# ========================================================================

class UtilitiesV1Cog(commands.Cog):
    """Advanced economy features: investing, loans, businesses"""
    
    def __init__(self, bot: "Bot"):
        self.bot = bot
        self._business_tick.start()

    def cog_unload(self) -> None:
        self._business_tick.cancel()

    # ====================================================================
    # HELPER METHODS
    # ====================================================================

    def _fmt_money(self, cfg: dict, amount: int) -> str:
        """Format coins with symbol and K/M notation."""
        if amount >= 1_000_000:
            return f"{cfg.get('currency_symbol', '$')}{amount / 1_000_000:.1f}M"
        elif amount >= 1_000:
            return f"{cfg.get('currency_symbol', '$')}{amount / 1_000:.1f}K"
        else:
            return f"{cfg.get('currency_symbol', '$')}{amount}"

    def _clamp_balance(self, amount: int) -> int:
        """Clamp balance to valid range."""
        return max(0, min(amount, 100_000_000))

    async def _get_balance(self, guild_id: int, user_id: int) -> int:
        """Get user's balance."""
        wallet = await self.bot.db.get_wallet(guild_id, user_id)
        return wallet.get("balance", 0) if wallet else 0

    async def _add_balance(self, guild_id: int, user_id: int, delta: int) -> int:
        """Add/subtract from balance."""
        current = await self._get_balance(guild_id, user_id)
        new_bal = self._clamp_balance(current + delta)
        await self.bot.db.set_balance(guild_id, user_id, new_bal)
        return new_bal

    # ====================================================================
    # BACKGROUND TASKS
    # ====================================================================

    @tasks.loop(hours=1)
    async def _business_tick(self) -> None:
        """Award business passive income every hour."""
        # TODO: Implement business income payouts
        pass

    @_business_tick.before_loop
    async def _before_business(self) -> None:
        await self.bot.wait_until_ready()

    # ====================================================================
    # COMMAND GROUPS
    # ====================================================================

    economy = app_commands.Group(
        name="economy",
        description="Economy commands",
    )
    
    shop = app_commands.Group(
        name="shop",
        description="Shop commands",
    )

    # ====================================================================
    # ECONOMY: INVESTING
    # ====================================================================

    @economy.command(name="invest", description="📈 Invest coins for returns")
    @app_commands.describe(
        amount="Amount to invest (min 100)",
        duration="Days to lock (1-30)",
    )
    async def econ_invest(
        self,
        interaction: discord.Interaction,
        amount: app_commands.Range[int, 100, 10_000_000],
        duration: app_commands.Range[int, 1, 30] = 7,
    ) -> None:
        """Invest coins for guaranteed returns over time."""
        assert interaction.guild
        
        if not await module_enabled(self.bot, interaction.guild.id, "economy"):
            await interaction.response.send_message(
                embed=err_embed("Module Disabled", "Economy is disabled."),
                ephemeral=True,
            )
            return
        
        cfg = await self.bot.db.get_economy_config(interaction.guild.id)
        bal = await self._get_balance(interaction.guild.id, interaction.user.id)
        
        if bal < amount:
            await interaction.response.send_message(
                embed=err_embed(
                    "Insufficient Funds",
                    f"You only have {self._fmt_money(cfg, bal)}.",
                ),
                ephemeral=True,
            )
            return
        
        # Calculate returns (varies by duration)
        # 1-7 days: 5% return
        # 8-15 days: 10% return
        # 16-30 days: 15% return
        if duration <= 7:
            rate = 0.05
        elif duration <= 15:
            rate = 0.10
        else:
            rate = 0.15
        
        returns = int(amount * rate)
        total_return = amount + returns
        
        # Lock investment
        await self._add_balance(interaction.guild.id, interaction.user.id, -amount)
        
        # TODO: Store investment in DB with unlock date
        unlock_date = datetime.now(timezone.utc) + timedelta(days=duration)
        
        embed = hero_embed(
            "📈 Investment Created",
            f"You invested {self._fmt_money(cfg, amount)}\n"
            f"**Rate:** {rate*100:.0f}%\n"
            f"**Duration:** {duration} days\n"
            f"**Returns:** {self._fmt_money(cfg, returns)}\n"
            f"**Total Return:** {self._fmt_money(cfg, total_return)}\n\n"
            f"**Unlocks:** <t:{int(unlock_date.timestamp())}:R>",
            color=GOLD,
            user=interaction.user,
        )
        
        await interaction.response.send_message(embed=embed)

    # ====================================================================
    # ECONOMY: LOANS
    # ====================================================================

    @economy.command(name="loan", description="💳 Borrow coins with interest")
    @app_commands.describe(amount="Amount to borrow (min 100)")
    async def econ_loan(
        self,
        interaction: discord.Interaction,
        amount: app_commands.Range[int, 100, 1_000_000],
    ) -> None:
        """Borrow coins with 10% interest due in 7 days."""
        assert interaction.guild
        
        if not await module_enabled(self.bot, interaction.guild.id, "economy"):
            await interaction.response.send_message(
                embed=err_embed("Module Disabled", "Economy is disabled."),
                ephemeral=True,
            )
            return
        
        cfg = await self.bot.db.get_economy_config(interaction.guild.id)
        
        # Check if user has active loan
        # TODO: Add loan tracking to DB
        
        # Calculate interest
        interest = int(amount * 0.10)  # 10% interest
        total_owed = amount + interest
        due_date = datetime.now(timezone.utc) + timedelta(days=7)
        
        # Grant coins
        await self._add_balance(interaction.guild.id, interaction.user.id, amount)
        
        # TODO: Store loan in DB
        
        embed = hero_embed(
            "💳 Loan Approved",
            f"**Borrowed:** {self._fmt_money(cfg, amount)}\n"
            f"**Interest:** {self._fmt_money(cfg, interest)} (10%)\n"
            f"**Total Due:** {self._fmt_money(cfg, total_owed)}\n\n"
            f"**Due:** <t:{int(due_date.timestamp())}:R>\n\n"
            f"⚠️ *Miss deadline and you'll lose coins!*",
            color=0xFF9800,
            user=interaction.user,
        )
        
        await interaction.response.send_message(embed=embed)

    # ====================================================================
    # ECONOMY: BUSINESS
    # ====================================================================

    @economy.command(name="business", description="🏢 Start a passive income business")
    @app_commands.describe(
        type="Business type: coffee, shop, casino, or farm"
    )
    async def econ_business(
        self,
        interaction: discord.Interaction,
        type: str = "coffee",
    ) -> None:
        """Start a business for passive income."""
        assert interaction.guild
        
        if not await module_enabled(self.bot, interaction.guild.id, "economy"):
            await interaction.response.send_message(
                embed=err_embed("Module Disabled", "Economy is disabled."),
                ephemeral=True,
            )
            return
        
        cfg = await self.bot.db.get_economy_config(interaction.guild.id)
        
        # Business configs
        businesses = {
            "coffee": {"cost": 500, "income": "20-30/h", "emoji": "☕"},
            "shop": {"cost": 1000, "income": "40-60/h", "emoji": "🏪"},
            "farm": {"cost": 750, "income": "30-50/h", "emoji": "🌾"},
            "casino": {"cost": 2000, "income": "100-150/h", "emoji": "🎰"},
        }
        
        type = type.lower()
        if type not in businesses:
            await interaction.response.send_message(
                embed=err_embed(
                    "Invalid Type",
                    f"Choose: {', '.join(businesses.keys())}",
                ),
                ephemeral=True,
            )
            return
        
        biz = businesses[type]
        bal = await self._get_balance(interaction.guild.id, interaction.user.id)
        
        if bal < biz["cost"]:
            await interaction.response.send_message(
                embed=err_embed(
                    "Insufficient Funds",
                    f"You need {self._fmt_money(cfg, biz['cost'])}.\n"
                    f"You have {self._fmt_money(cfg, bal)}.",
                ),
                ephemeral=True,
            )
            return
        
        # Create business
        await self._add_balance(interaction.guild.id, interaction.user.id, -biz["cost"])
        
        # TODO: Store business in DB
        
        embed = hero_embed(
            "🏢 Business Started",
            f"{biz['emoji']} **{type.capitalize()}**\n\n"
            f"**Initial Cost:** {self._fmt_money(cfg, biz['cost'])}\n"
            f"**Income:** {biz['income']}\n\n"
            f"Your business will generate income every hour!\n"
            f"Use `/economy business-info` to check status.",
            color=GOLD,
            user=interaction.user,
        )
        
        await interaction.response.send_message(embed=embed)

    # ====================================================================
    # SHOP: SELL
    # ====================================================================

    @shop.command(name="sell", description="🛍️ Sell item back for coins")
    @app_commands.describe(item_id="Item ID")
    async def shop_sell(
        self,
        interaction: discord.Interaction,
        item_id: int,
    ) -> None:
        """Sell an item from your inventory (50% of buy price)."""
        assert interaction.guild
        
        if not await module_enabled(self.bot, interaction.guild.id, "economy"):
            await interaction.response.send_message(
                embed=err_embed("Module Disabled", "Economy is disabled."),
                ephemeral=True,
            )
            return
        
        item = await self.bot.db.get_shop_item(item_id)
        
        if not item or item["guild_id"] != interaction.guild.id:
            await interaction.response.send_message(
                embed=err_embed("Not Found", "Item not found."),
                ephemeral=True,
            )
            return
        
        cfg = await self.bot.db.get_economy_config(interaction.guild.id)
        price = int(item["price"])
        sell_price = int(price * 0.5)  # 50% of original
        
        # Check inventory
        rows = await self.bot.db.get_user_inventory(interaction.guild.id, interaction.user.id)
        has_item = any(iid == item_id for iid, qty in rows)
        
        if not has_item:
            await interaction.response.send_message(
                embed=err_embed("Don't Own", "You don't have this item."),
                ephemeral=True,
            )
            return
        
        # Sell
        await self.bot.db.add_inventory(interaction.guild.id, interaction.user.id, item_id, -1)
        await self._add_balance(interaction.guild.id, interaction.user.id, sell_price)
        
        await interaction.response.send_message(
            embed=ok_embed(
                "Item Sold ✅",
                f"Sold **{item['name']}** for {self._fmt_money(cfg, sell_price)}",
            )
        )

    # ====================================================================
    # ECONOMY: TIP
    # ====================================================================

    @economy.command(name="tip", description="🤝 Quick tip to member (no confirmation)")
    @app_commands.describe(member="Recipient", amount="Amount to tip")
    async def econ_tip(
        self,
        interaction: discord.Interaction,
        member: discord.Member,
        amount: app_commands.Range[int, 1, 1_000_000],
    ) -> None:
        """Send a quick tip without confirmation."""
        assert interaction.guild
        
        if not await module_enabled(self.bot, interaction.guild.id, "economy"):
            await interaction.response.send_message(
                embed=err_embed("Module Disabled", "Economy is disabled."),
                ephemeral=True,
            )
            return
        
        if member.id == interaction.user.id:
            await interaction.response.send_message(
                embed=err_embed("Invalid", "Can't tip yourself."),
                ephemeral=True,
            )
            return
        
        if member.bot:
            await interaction.response.send_message(
                embed=err_embed("Invalid", "Can't tip bots."),
                ephemeral=True,
            )
            return
        
        cfg = await self.bot.db.get_economy_config(interaction.guild.id)
        bal = await self._get_balance(interaction.guild.id, interaction.user.id)
        
        if bal < amount:
            await interaction.response.send_message(
                embed=err_embed(
                    "Insufficient Funds",
                    f"You only have {self._fmt_money(cfg, bal)}.",
                ),
                ephemeral=True,
            )
            return
        
        # Transfer immediately (no confirmation)
        await self._add_balance(interaction.guild.id, interaction.user.id, -amount)
        await self._add_balance(interaction.guild.id, member.id, amount)
        
        embed = ok_embed(
            "🤝 Tips Sent!",
            f"Tipped {member.mention} {self._fmt_money(cfg, amount)}",
        )
        
        await interaction.response.send_message(embed=embed)


async def setup(bot: commands.Bot) -> None:
    """Load the Utilities cog."""
    await bot.add_cog(UtilitiesV1Cog(bot))  # type: ignore[arg-type]
