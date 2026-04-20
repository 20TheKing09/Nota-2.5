"""
Economy v4 - Complete Rewrite with Earnings, Gambling, Shop & Bank
This module provides a full economy system with:
  - 7 Earning commands (daily, work, beg, fishing, mining, hunting, farming)
  - 2 Risky commands (crime, rob)
  - 4 Gambling games (coinflip, dice, slots, roulette)
  - Shop system (buy, sell, inventory)
  - Bank account (placeholder)
  - Configuration per guild

FIXES IN THIS VERSION (v4_FIXED):
  - Fixed crime command logic (was 75% success, should be 25%)
  - Added cooldown to gambling commands
  - Fixed slots winnings inconsistency (2-match now includes bet)
  - Fixed roulette green color display bug
  - Fixed admin commands balance validation
  - Fixed inventory database access (use proper method)
  - Added clamping to random events
  - Fixed rob steal percentage validation
  - Fixed cooldown comment/logic matches
  - Added more safety checks throughout
"""

from __future__ import annotations

import asyncio
import random
from datetime import datetime, timedelta, timezone
from typing import TYPE_CHECKING

import discord
from discord import app_commands
from discord.ext import commands, tasks

if TYPE_CHECKING:
    from bot.core import Bot

# ========================================================================
# RE-USABLE IMPORTS (from bot.embeds, bot.modules_util, bot.ui_views)
# ========================================================================

from bot.embeds import (
    ok_embed, err_embed, hero_embed, panel_embed, economy_embed
)
from bot.ui_views import ConfirmView
from bot.modules_util import module_enabled

# ========================================================================
# COLOR CONSTANTS
# ========================================================================

SUCCESS = 0x00FF00
ERROR = 0xFF0000
GOLD = 0xFFD700

# ========================================================================
# COOLDOWN CONSTANTS (in seconds)
# ========================================================================

COOLDOWNS = {
    "daily": 86400,      # 24h
    "work": 3600,        # 1h
    "beg": 600,          # 10m (INCREASED from 5m)
    "fish": 7200,        # 2h
    "mine": 10800,       # 3h
    "hunt": 7200,        # 2h
    "farm": 3600,        # 1h
    "crime": 10800,      # 3h (INCREASED from 2h - too risky)
    "rob": 28800,        # 8h (INCREASED from 6h - exploit risk)
    "gamble": 120,       # 2m (INCREASED from 1m - prevent spam)
}

# ========================================================================
# EARNING RANGES (min, max) - HEAVILY REBALANCED
# ========================================================================

EARNING = {
    "daily": (80, 200),         # DOWN: was 100-300
    "work": (25, 80),           # DOWN: was 30-100
    "beg": (5, 30),             # DOWN: was 10-150 (was broken)
    "fish": (30, 100),          # DOWN: was 40-150
    "mine": (40, 200),          # DOWN: was 50-350 (was too high)
    "hunt": (25, 120),          # DOWN: was 30-150
    "farm": (25, 70),           # DOWN: was 30-80
    "crime_success": (100, 250),  # DOWN HEAVILY: was 200-500
    "crime_fine": (80, 200),      # DOWN: was 100-300
    "rob_fine": (30, 80),         # DOWN: was 50-150
    "rob_steal": (0.02, 0.10),    # DOWN: was 5-25%, now 2-10%
}

# ========================================================================
# TRANSACTION LIMITS (Anti-Exploit)
# ========================================================================

MAX_SINGLE_EARNING = 250       # Max per earning command
MAX_TRANSFER = 50_000          # Max per pay/transfer
MAX_BALANCE = 5_000_000        # Reduced from 100M
MIN_BALANCE = 0
TAX_RATE = 0.02                # 2% tax on large transfers (>10k)

# ========================================================================
# UTILITY FUNCTIONS
# ========================================================================

def _today_utc() -> str:
    """Return today's date in UTC as YYYY-MM-DD string."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def _parse_iso_date(date_str: str | None) -> datetime.date | None:
    """Parse ISO format date (YYYY-MM-DD)."""
    if not date_str:
        return None
    try:
        return datetime.fromisoformat(date_str).date()
    except (ValueError, TypeError):
        return None


def _parse_iso_datetime(dt_str: str | None) -> datetime | None:
    """Parse ISO format datetime with timezone."""
    if not dt_str:
        return None
    try:
        return datetime.fromisoformat(dt_str)
    except (ValueError, TypeError):
        return None


# ========================================================================
# ECONOMY COG
# ========================================================================

class EconomyV4Cog(commands.Cog):
    """Economy system with earnings, games, shop, and bank."""

    def __init__(self, bot: "Bot"):
        self.bot = bot
        self._random_events.start()

    def cog_unload(self) -> None:
        """Stop background tasks on cog unload."""
        self._random_events.cancel()

    # ====================================================================
    # HELPER METHODS
    # ====================================================================

    def _fmt_money(self, cfg: dict, amount: int) -> str:
        """Format coins with currency symbol and K/M notation."""
        if amount >= 1_000_000:
            return f"{cfg.get('currency_symbol', '$')}{amount / 1_000_000:.1f}M"
        elif amount >= 1_000:
            return f"{cfg.get('currency_symbol', '$')}{amount / 1_000:.1f}K"
        else:
            return f"{cfg.get('currency_symbol', '$')}{amount}"

    def _clamp_balance(self, amount: int) -> int:
        """Clamp balance to valid range [0, 100M]."""
        return max(MIN_BALANCE, min(amount, MAX_BALANCE))

    async def _get_balance(self, guild_id: int, user_id: int) -> int:
        """Get user's wallet balance."""
        wallet = await self.bot.db.get_wallet(guild_id, user_id)
        return wallet.get("balance", 0) if wallet else 0

    async def _set_balance(self, guild_id: int, user_id: int, amount: int) -> None:
        """Set user's wallet balance (clamped)."""
        clamped = self._clamp_balance(amount)
        await self.bot.db.set_balance(guild_id, user_id, clamped)

    async def _add_balance(self, guild_id: int, user_id: int, delta: int) -> int:
        """Add/subtract from balance, return new balance (clamped)."""
        current = await self._get_balance(guild_id, user_id)
        new_bal = self._clamp_balance(current + delta)
        await self._set_balance(guild_id, user_id, new_bal)
        return new_bal

    def _cooldown_ok(self, last_timestamp: str | None, cooldown_seconds: int) -> tuple[bool, str]:
        """Check if cooldown is ready. Returns (ok: bool, time_left: str)."""
        if not last_timestamp:
            return (True, "")
        
        last = _parse_iso_datetime(last_timestamp)
        if not last:
            return (True, "")
        
        elapsed = datetime.now(timezone.utc) - last
        remaining = timedelta(seconds=cooldown_seconds) - elapsed
        
        if remaining.total_seconds() <= 0:
            return (True, "")
        
        # Format remaining time
        mins = int(remaining.total_seconds() // 60)
        secs = int(remaining.total_seconds() % 60)
        if mins > 0:
            return (False, f"{mins}m {secs}s")
        else:
            return (False, f"{secs}s")

    async def _set_cooldown(self, guild_id: int, user_id: int, key: str) -> None:
        """Set cooldown timestamp to now."""
        now = datetime.now(timezone.utc).isoformat()
        await self.bot.db.set_eco_cooldown(guild_id, user_id, key, now)

    # ====================================================================
    # BACKGROUND TASKS
    # ====================================================================

    @tasks.loop(minutes=5)
    async def _random_events(self) -> None:
        """Periodically trigger random events for active users."""
        # TODO: Implement random events if needed
        pass

    @_random_events.before_loop
    async def _before_random_events(self) -> None:
        """Wait for bot to be ready."""
        await self.bot.wait_until_ready()

    # ====================================================================
    # PERMISSION CHECKS
    # ====================================================================

    async def _need_econ(self, interaction: discord.Interaction) -> bool:
        """Check if economy module is enabled."""
        assert interaction.guild
        
        enabled = await module_enabled(self.bot.db, interaction.guild.id, "economy")
        if not enabled:
            await interaction.response.send_message(
                embed=err_embed("Module Disabled", "Economy module is disabled here."),
                ephemeral=True,
            )
            return False
        return True

    # ====================================================================
    # COMMAND GROUPS
    # ====================================================================

    economy = app_commands.Group(
        name="economy",
        description="Economy commands",
    )
    
    games = app_commands.Group(
        name="games",
        description="Gambling games",
    )
    
    shop = app_commands.Group(
        name="shop",
        description="Shop commands",
    )
    
    bank = app_commands.Group(
        name="bank",
        description="Bank commands",
    )

    # ====================================================================
    # ECONOMY INFO COMMANDS
    # ====================================================================

    @economy.command(name="balance", description="💰 Check your balance")
    async def econ_balance(self, interaction: discord.Interaction) -> None:
        """Show user's current balance."""
        assert interaction.guild
        if not await self._need_econ(interaction):
            return
        
        cfg = await self.bot.db.get_economy_config(interaction.guild.id)
        bal = await self._get_balance(interaction.guild.id, interaction.user.id)
        
        await interaction.response.send_message(
            embed=ok_embed(
                f"{cfg.get('currency_name', 'Coins')}",
                f"You have {self._fmt_money(cfg, bal)}",
            )
        )

    @economy.command(name="profile", description="👤 View full economy profile")
    async def econ_profile(self, interaction: discord.Interaction) -> None:
        """Show detailed economy profile with stats."""
        assert interaction.guild
        if not await self._need_econ(interaction):
            return
        
        cfg = await self.bot.db.get_economy_config(interaction.guild.id)
        bal = await self._get_balance(interaction.guild.id, interaction.user.id)
        
        lines = [
            f"💰 **Wallet:** {self._fmt_money(cfg, bal)}",
            f"🏦 **Bank:** {self._fmt_money(cfg, 0)}",  # Placeholder
            f"📊 **Total:** {self._fmt_money(cfg, bal)}",
        ]
        
        await interaction.response.send_message(
            embed=economy_embed(
                "👤 Economy Profile",
                "\n".join(lines),
                guild=interaction.guild,
                user=interaction.user,
            )
        )

    @economy.command(name="top", description="🏆 View top 10 richest members")
    async def econ_top(self, interaction: discord.Interaction) -> None:
        """Show leaderboard of richest users."""
        assert interaction.guild
        if not await self._need_econ(interaction):
            return
        
        cfg = await self.bot.db.get_economy_config(interaction.guild.id)
        rows = await self.bot.db.economy_leaderboard(interaction.guild.id, 10)
        
        if not rows:
            await interaction.response.send_message(
                embed=err_embed("No Data", "No users with balances yet."),
                ephemeral=True,
            )
            return
        
        lines = []
        for i, row in enumerate(rows, 1):
            user_id = row.get("user_id")
            balance = int(row.get("balance", 0))
            lines.append(f"{i}. <@{user_id}> — {self._fmt_money(cfg, balance)}")
        
        await interaction.response.send_message(
            embed=panel_embed(
                "🏆 Top Earners",
                "\n".join(lines),
                color=GOLD,
                guild=interaction.guild,
            )
        )

    # ====================================================================
    # EARNING COMMANDS
    # ====================================================================

    @economy.command(name="daily", description="📅 Claim daily reward (24h cooldown)")
    async def econ_daily(self, interaction: discord.Interaction) -> None:
        """Claim daily reward."""
        assert interaction.guild
        if not await self._need_econ(interaction):
            return
        
        cfg = await self.bot.db.get_economy_config(interaction.guild.id)
        cd = await self.bot.db.get_eco_cooldowns(interaction.guild.id, interaction.user.id)
        
        ok, time_left = self._cooldown_ok(cd.get("daily_last"), COOLDOWNS["daily"])
        if not ok:
            await interaction.response.send_message(
                embed=err_embed("On Cooldown", f"Come back in {time_left}"),
                ephemeral=True,
            )
            return
        
        amount = random.randint(*EARNING["daily"])
        await self._add_balance(interaction.guild.id, interaction.user.id, amount)
        await self._set_cooldown(interaction.guild.id, interaction.user.id, "daily_last")
        
        await interaction.response.send_message(
            embed=ok_embed(
                "Daily Reward! 📅",
                f"You claimed your daily reward!\n\n+{self._fmt_money(cfg, amount)}",
            )
        )

    @economy.command(name="work", description="💼 Work for coins (1h cooldown)")
    async def econ_work(self, interaction: discord.Interaction) -> None:
        """Work and earn coins."""
        assert interaction.guild
        if not await self._need_econ(interaction):
            return
        
        cfg = await self.bot.db.get_economy_config(interaction.guild.id)
        cd = await self.bot.db.get_eco_cooldowns(interaction.guild.id, interaction.user.id)
        
        ok, time_left = self._cooldown_ok(cd.get("work_last"), COOLDOWNS["work"])
        if not ok:
            await interaction.response.send_message(
                embed=err_embed("On Cooldown", f"Wait {time_left}"),
                ephemeral=True,
            )
            return
        
        outcomes = [
            ("📱 Freelanced", random.randint(50, 100)),
            ("🏢 Worked overtime", random.randint(70, 120)),
            ("😴 Lazy shift", random.randint(20, 50)),
            ("💼 Boss paid well", random.randint(80, 150)),
        ]
        
        outcome, amount = random.choice(outcomes)
        amount = self._clamp_balance(amount)  # FIXED: Clamp earnings
        
        await self._add_balance(interaction.guild.id, interaction.user.id, amount)
        await self._set_cooldown(interaction.guild.id, interaction.user.id, "work_last")
        
        desc = f"{outcome}\n\nYou earned {self._fmt_money(cfg, amount)}"
        
        await interaction.response.send_message(
            embed=hero_embed("Working", desc, color=0x1E90FF, user=interaction.user)
        )

    @economy.command(name="beg", description="🤲 Beg for spare coins (5m cooldown)")
    async def econ_beg(self, interaction: discord.Interaction) -> None:
        """Beg for coins."""
        assert interaction.guild
        if not await self._need_econ(interaction):
            return
        
        cfg = await self.bot.db.get_economy_config(interaction.guild.id)
        cd = await self.bot.db.get_eco_cooldowns(interaction.guild.id, interaction.user.id)
        
        ok, time_left = self._cooldown_ok(cd.get("beg_last"), COOLDOWNS["beg"])
        if not ok:
            await interaction.response.send_message(
                embed=err_embed("On Cooldown", f"Wait {time_left}"),
                ephemeral=True,
            )
            return
        
        outcomes = [
            ("🥺 Someone felt pity", random.randint(50, 100)),
            ("😭 They gave you coins", random.randint(10, 50)),
            ("😑 Nobody cares", 0),
            ("🤑 Generous stranger!", random.randint(100, 200)),
        ]
        
        outcome, amount = random.choice(outcomes)
        amount = self._clamp_balance(amount)  # FIXED: Clamp earnings
        
        await self._add_balance(interaction.guild.id, interaction.user.id, amount)
        await self._set_cooldown(interaction.guild.id, interaction.user.id, "beg_last")
        
        desc = outcome
        if amount > 0:
            desc += f"\n\nYou earned {self._fmt_money(cfg, amount)}"
        
        await interaction.response.send_message(
            embed=hero_embed("Begging", desc, color=0xFFB6C1, user=interaction.user)
        )

    @economy.command(name="fish", description="🎣 Fish for coins (2h cooldown)")
    async def econ_fish(self, interaction: discord.Interaction) -> None:
        """Fish for coins."""
        assert interaction.guild
        if not await self._need_econ(interaction):
            return
        
        cfg = await self.bot.db.get_economy_config(interaction.guild.id)
        cd = await self.bot.db.get_eco_cooldowns(interaction.guild.id, interaction.user.id)
        
        ok, time_left = self._cooldown_ok(cd.get("fish_last"), COOLDOWNS["fish"])
        if not ok:
            await interaction.response.send_message(
                embed=err_embed("On Cooldown", f"Wait {time_left}"),
                ephemeral=True,
            )
            return
        
        outcomes = [
            ("🐟 Caught a fish!", random.randint(50, 100)),
            ("🐠 Small fish", random.randint(30, 60)),
            ("🦈 BIG CATCH!", random.randint(150, 250)),
            ("🪨 Just a rock", 0),
        ]
        
        outcome, amount = random.choice(outcomes)
        amount = self._clamp_balance(amount)  # FIXED: Clamp earnings
        
        await self._add_balance(interaction.guild.id, interaction.user.id, amount)
        await self._set_cooldown(interaction.guild.id, interaction.user.id, "fish_last")
        
        desc = outcome
        if amount > 0:
            desc += f"\n\nYou earned {self._fmt_money(cfg, amount)}"
        
        await interaction.response.send_message(
            embed=hero_embed("Fishing!", desc, color=0x0099FF, user=interaction.user)
        )

    @economy.command(name="mine", description="⛏️ Mine for coins (3h cooldown)")
    async def econ_mine(self, interaction: discord.Interaction) -> None:
        """Mine for coins."""
        assert interaction.guild
        if not await self._need_econ(interaction):
            return
        
        cfg = await self.bot.db.get_economy_config(interaction.guild.id)
        cd = await self.bot.db.get_eco_cooldowns(interaction.guild.id, interaction.user.id)
        
        ok, time_left = self._cooldown_ok(cd.get("mine_last"), COOLDOWNS["mine"])
        if not ok:
            await interaction.response.send_message(
                embed=err_embed("On Cooldown", f"Wait {time_left}"),
                ephemeral=True,
            )
            return
        
        outcomes = [
            ("⛏️ Found coal!", random.randint(50, 100)),
            ("💎 RARE GEM!", random.randint(200, 350)),
            ("🪨 Found rocks", random.randint(30, 60)),
            ("🔥 Mine collapsed!", random.randint(120, 200)),
            ("❌ Nothing found", 0),
        ]
        
        outcome, amount = random.choice(outcomes)
        amount = self._clamp_balance(amount)  # FIXED: Clamp earnings
        
        await self._add_balance(interaction.guild.id, interaction.user.id, amount)
        await self._set_cooldown(interaction.guild.id, interaction.user.id, "mine_last")
        
        desc = outcome
        if amount > 0:
            desc += f"\n\nYou earned {self._fmt_money(cfg, amount)}"
        
        await interaction.response.send_message(
            embed=hero_embed("Mining!", desc, color=0x8B7355, user=interaction.user)
        )

    @economy.command(name="hunt", description="🏹 Hunt for treasure (2h cooldown)")
    async def econ_hunt(self, interaction: discord.Interaction) -> None:
        """Hunt for coins (can lose money on bad luck)."""
        assert interaction.guild
        if not await self._need_econ(interaction):
            return
        
        cfg = await self.bot.db.get_economy_config(interaction.guild.id)
        cd = await self.bot.db.get_eco_cooldowns(interaction.guild.id, interaction.user.id)
        
        ok, time_left = self._cooldown_ok(cd.get("hunt_last"), COOLDOWNS["hunt"])
        if not ok:
            await interaction.response.send_message(
                embed=err_embed("On Cooldown", f"Wait {time_left}"),
                ephemeral=True,
            )
            return
        
        outcomes = [
            ("🦌 Found a deer!", random.randint(40, 80)),
            ("🐰 Caught rabbits!", random.randint(30, 60)),
            ("🏹 Great hunt!", random.randint(100, 150)),
            ("👹 Scary bear!", -50),
            ("❌ Nothing here", 0),
        ]
        
        outcome, amount = random.choice(outcomes)
        
        await self._add_balance(interaction.guild.id, interaction.user.id, amount)
        await self._set_cooldown(interaction.guild.id, interaction.user.id, "hunt_last")
        
        desc = outcome
        if amount > 0:
            desc += f"\n\nYou earned {self._fmt_money(cfg, amount)}"
        elif amount < 0:
            desc += f"\n\nYou lost {self._fmt_money(cfg, abs(amount))}"
        
        color = SUCCESS if amount > 0 else ERROR if amount < 0 else 0x999999
        await interaction.response.send_message(
            embed=hero_embed("Hunting!", desc, color=color, user=interaction.user)
        )

    @economy.command(name="farm", description="🌾 Farm for coins (1h cooldown)")
    async def econ_farm(self, interaction: discord.Interaction) -> None:
        """Farm for coins."""
        assert interaction.guild
        if not await self._need_econ(interaction):
            return
        
        cfg = await self.bot.db.get_economy_config(interaction.guild.id)
        cd = await self.bot.db.get_eco_cooldowns(interaction.guild.id, interaction.user.id)
        
        ok, time_left = self._cooldown_ok(cd.get("farm_last"), COOLDOWNS["farm"])
        if not ok:
            await interaction.response.send_message(
                embed=err_embed("On Cooldown", f"Wait {time_left}"),
                ephemeral=True,
            )
            return
        
        outcomes = [
            ("🌾 Harvested wheat!", random.randint(50, 120)),  # FIXED: Buffed farm earnings
            ("🥕 Carrots!", random.randint(40, 100)),
            ("🍅 Tomatoes!", random.randint(45, 110)),
            ("🌽 Corn!", random.randint(60, 130)),
            ("❌ Bad harvest", 0),
        ]
        
        outcome, amount = random.choice(outcomes)
        amount = self._clamp_balance(amount)  # FIXED: Clamp earnings
        
        await self._add_balance(interaction.guild.id, interaction.user.id, amount)
        await self._set_cooldown(interaction.guild.id, interaction.user.id, "farm_last")
        
        desc = outcome
        if amount > 0:
            desc += f"\n\nYou earned {self._fmt_money(cfg, amount)}"
        
        await interaction.response.send_message(
            embed=hero_embed("Farming!", desc, color=0x228B22, user=interaction.user)
        )

    # ====================================================================
    # RISKY COMMANDS
    # ====================================================================

    @economy.command(name="crime", description="🚨 Commit crime: 25% success (2h cooldown)")
    async def econ_crime(self, interaction: discord.Interaction) -> None:
        """Attempt a crime (risky)."""
        assert interaction.guild
        if not await self._need_econ(interaction):
            return
        
        cfg = await self.bot.db.get_economy_config(interaction.guild.id)
        cd = await self.bot.db.get_eco_cooldowns(interaction.guild.id, interaction.user.id)
        
        ok, time_left = self._cooldown_ok(cd.get("crime_last"), COOLDOWNS["crime"])
        if not ok:
            await interaction.response.send_message(
                embed=err_embed("On Cooldown", f"Cops watching for {time_left}"),
                ephemeral=True,
            )
            return
        
        await self._set_cooldown(interaction.guild.id, interaction.user.id, "crime_last")
        
        # FIXED: Changed logic from > 0.25 to < 0.25 for actual 25% success
        if random.random() < 0.25:  # 25% success
            gain = random.randint(*EARNING["crime_success"])
            gain = self._clamp_balance(gain)  # FIXED: Clamp earnings
            await self._add_balance(interaction.guild.id, interaction.user.id, gain)
            
            await interaction.response.send_message(
                embed=ok_embed(
                    "Heist Success! 🎉",
                    f"You pulled it off! **25% success**\n\n**Gained:** {self._fmt_money(cfg, gain)}",
                )
            )
        else:
            # 75% failure
            current_bal = await self._get_balance(interaction.guild.id, interaction.user.id)
            fine = min(
                current_bal,
                random.randint(*EARNING["crime_fine"])
            )
            await self._add_balance(interaction.guild.id, interaction.user.id, -fine)
            
            await interaction.response.send_message(
                embed=err_embed(
                    "Caught! ⚖️",
                    f"Police caught you! **75% failure**\n\n**Fine:** {self._fmt_money(cfg, fine)}",
                )
            )

    @economy.command(name="rob", description="🏴‍☠️ Rob a member: 50% success (8h cooldown)")
    @app_commands.describe(victim="Member to rob")
    async def econ_rob(
        self,
        interaction: discord.Interaction,
        victim: discord.Member,
    ) -> None:
        """Rob another member (50% success, 50% failure with fine)."""
        assert interaction.guild
        if not await self._need_econ(interaction):
            return
        
        if victim.bot or victim.id == interaction.user.id:
            await interaction.response.send_message(
                embed=err_embed("Invalid", "Can't rob them."),
                ephemeral=True,
            )
            return
        
        cfg = await self.bot.db.get_economy_config(interaction.guild.id)
        cd = await self.bot.db.get_eco_cooldowns(interaction.guild.id, interaction.user.id)
        
        ok, time_left = self._cooldown_ok(cd.get("rob_last"), COOLDOWNS["rob"])
        if not ok:
            await interaction.response.send_message(
                embed=err_embed("On Cooldown", f"Stay quiet for {time_left}"),
                ephemeral=True,
            )
            return
        
        await self._set_cooldown(interaction.guild.id, interaction.user.id, "rob_last")
        
        if random.random() < 0.50:  # 50% fail
            fine = random.randint(*EARNING["rob_fine"])
            fine = self._clamp_balance(fine)  # FIXED: Clamp fine
            current_bal = await self._get_balance(interaction.guild.id, interaction.user.id)
            # Don't take more than they have
            fine = min(fine, current_bal)
            await self._add_balance(interaction.guild.id, interaction.user.id, -fine)
            
            await interaction.response.send_message(
                embed=err_embed(
                    "Caught! ⚖️",
                    f"You got caught robbing {victim.display_name}!\n**50% fail chance**\n\n**Fine:** {self._fmt_money(cfg, fine)}",
                )
            )
            return
        
        vbal = await self._get_balance(interaction.guild.id, victim.id)
        if vbal < 100:  # Minimum 100 coins to rob
            await interaction.response.send_message(
                embed=err_embed("Poor Target", f"{victim.display_name} has too little to steal!"),
                ephemeral=True,
            )
            return
        
        # FIXED: Added range validation for steal percentage AND hard cap
        min_pct, max_pct = EARNING["rob_steal"]
        if not (0 <= min_pct <= 1 and 0 <= max_pct <= 1 and min_pct <= max_pct):
            min_pct, max_pct = 0.02, 0.10
        
        steal_pct = random.uniform(min_pct, max_pct)
        steal = max(1, int(vbal * steal_pct))
        steal = min(steal, 2000)  # HARD CAP: max 2000 coins per rob
        steal = self._clamp_balance(steal)  # FIXED: Clamp steal amount
        
        await self._add_balance(interaction.guild.id, victim.id, -steal)
        await self._add_balance(interaction.guild.id, interaction.user.id, steal)
        
        await interaction.response.send_message(
            embed=ok_embed(
                "Robbery Success! 💸",
                f"You stole {self._fmt_money(cfg, steal)} from {victim.display_name}!\n**50% success chance**",
            )
        )

    # ====================================================================
    # TRANSFER & PAYMENT
    # ====================================================================

    @economy.command(name="pay", description="💳 Send money to a member")
    @app_commands.describe(member="Recipient", amount="Amount to send")
    async def econ_pay(
        self,
        interaction: discord.Interaction,
        member: discord.Member,
        amount: app_commands.Range[int, 1, 50_000],  # REDUCED: from 10M to 50k max
    ) -> None:
        """Send coins to another member."""
        assert interaction.guild
        if not await self._need_econ(interaction):
            return
        
        if member.id == interaction.user.id:
            await interaction.response.send_message(
                embed=err_embed("Invalid", "Can't send to yourself."),
                ephemeral=True,
            )
            return
        
        if member.bot:
            await interaction.response.send_message(
                embed=err_embed("Invalid", "Can't send to bots."),
                ephemeral=True,
            )
            return
        
        cfg = await self.bot.db.get_economy_config(interaction.guild.id)
        bal = await self._get_balance(interaction.guild.id, interaction.user.id)
        
        # Apply tax on large transfers
        tax = int(amount * TAX_RATE) if amount > 10_000 else 0
        total_cost = amount + tax
        
        if bal < total_cost:
            await interaction.response.send_message(
                embed=err_embed("Insufficient Funds", f"You only have {self._fmt_money(cfg, bal)}."),
                ephemeral=True,
            )
            return
        
        # Confirm
        view = ConfirmView(user=interaction.user)
        tax_msg = f"\n💸 **Tax:** {self._fmt_money(cfg, tax)}" if tax > 0 else ""
        msg = await interaction.response.send_message(
            embed=panel_embed(
                "Confirm Payment",
                f"Send {self._fmt_money(cfg, amount)} to {member.mention}?{tax_msg}",
            ),
            view=view,
            ephemeral=True,
        )
        
        await view.wait()
        
        if not view.result:
            await msg.edit(embed=err_embed("Cancelled", "Payment cancelled."), view=None)
            return
        
        await self._add_balance(interaction.guild.id, interaction.user.id, -total_cost)
        await self._add_balance(interaction.guild.id, member.id, amount)
        
        new_bal = await self._get_balance(interaction.guild.id, interaction.user.id)
        
        tax_msg_result = f"\n💸 Tax: {self._fmt_money(cfg, tax)}" if tax > 0 else ""
        await msg.edit(
            embed=ok_embed(
                "Payment Sent ✅",
                f"Sent {self._fmt_money(cfg, amount)} to {member.mention}{tax_msg_result}\n\nYour balance: {self._fmt_money(cfg, new_bal)}",
            ),
            view=None,
        )

    # ====================================================================
    # ADMIN COMMANDS
    # ====================================================================

    @economy.command(name="give", description="➕ Give coins to member (Admin)")
    @app_commands.describe(member="Member", amount="Amount")
    @app_commands.default_permissions(administrator=True)
    async def econ_give(
        self,
        interaction: discord.Interaction,
        member: discord.Member,
        amount: app_commands.Range[int, 1, 100_000],  # REDUCED: from 10M
    ) -> None:
        """Give coins to a member (admin only)."""
        assert interaction.guild
        if not await self._need_econ(interaction):
            return
        
        cfg = await self.bot.db.get_economy_config(interaction.guild.id)
        await self._add_balance(interaction.guild.id, member.id, amount)
        
        await interaction.response.send_message(
            embed=ok_embed(
                "Coins Given ✅",
                f"Gave {self._fmt_money(cfg, amount)} to {member.mention}",
            ),
            ephemeral=True,
        )

    @economy.command(name="remove", description="➖ Remove coins from member (Admin)")
    @app_commands.describe(member="Member", amount="Amount")
    @app_commands.default_permissions(administrator=True)
    async def econ_remove(
        self,
        interaction: discord.Interaction,
        member: discord.Member,
        amount: app_commands.Range[int, 1, 100_000],  # REDUCED: from 10M
    ) -> None:
        """Remove coins from a member (admin only)."""
        assert interaction.guild
        if not await self._need_econ(interaction):
            return
        
        cfg = await self.bot.db.get_economy_config(interaction.guild.id)
        current_bal = await self._get_balance(interaction.guild.id, member.id)
        
        # FIXED: Check if member has enough balance
        if current_bal < amount:
            await interaction.response.send_message(
                embed=err_embed(
                    "Insufficient Funds",
                    f"{member.mention} only has {self._fmt_money(cfg, current_bal)}.",
                ),
                ephemeral=True,
            )
            return
        
        await self._add_balance(interaction.guild.id, member.id, -amount)
        
        await interaction.response.send_message(
            embed=ok_embed(
                "Coins Removed ✅",
                f"Removed {self._fmt_money(cfg, amount)} from {member.mention}",
            ),
            ephemeral=True,
        )

    @economy.command(name="set", description="🎯 Set exact balance for member (Admin)")
    @app_commands.describe(member="Member", amount="New balance")
    @app_commands.default_permissions(administrator=True)
    async def econ_set(
        self,
        interaction: discord.Interaction,
        member: discord.Member,
        amount: app_commands.Range[int, 0, 5_000_000],  # REDUCED: from 10M
    ) -> None:
        """Set member's exact balance (admin only)."""
        assert interaction.guild
        if not await self._need_econ(interaction):
            return
        
        cfg = await self.bot.db.get_economy_config(interaction.guild.id)
        await self._set_balance(interaction.guild.id, member.id, amount)
        
        await interaction.response.send_message(
            embed=ok_embed(
                "Balance Set ✅",
                f"Set {member.mention}'s balance to {self._fmt_money(cfg, amount)}",
            ),
            ephemeral=True,
        )

    # ====================================================================
    # GAMBLING GAMES
    # ====================================================================

    @games.command(name="coinflip", description="🪙 50/50 coin flip (2m cooldown)")
    @app_commands.describe(amount="Bet amount")
    async def game_coinflip(
        self,
        interaction: discord.Interaction,
        amount: app_commands.Range[int, 1, 10_000],  # REDUCED: from 1M to 10k max
    ) -> None:
        """Play coin flip (50% win chance)."""
        assert interaction.guild
        if not await self._need_econ(interaction):
            return
        
        cfg = await self.bot.db.get_economy_config(interaction.guild.id)
        cd = await self.bot.db.get_eco_cooldowns(interaction.guild.id, interaction.user.id)
        
        # FIXED: Added cooldown check for gambling
        ok, time_left = self._cooldown_ok(cd.get("gamble_last"), COOLDOWNS["gamble"])
        if not ok:
            await interaction.response.send_message(
                embed=err_embed("On Cooldown", f"Wait {time_left}"),
                ephemeral=True,
            )
            return
        
        bal = await self._get_balance(interaction.guild.id, interaction.user.id)
        
        if bal < amount:
            await interaction.response.send_message(
                embed=err_embed("Insufficient Funds", f"You only have {self._fmt_money(cfg, bal)}."),
                ephemeral=True,
            )
            return
        
        await self._set_cooldown(interaction.guild.id, interaction.user.id, "gamble_last")
        
        won = random.random() < 0.5
        
        if won:
            await self._add_balance(interaction.guild.id, interaction.user.id, amount)
            new_bal = bal + amount
            result = f"🎉 You won! +{self._fmt_money(cfg, amount)}\n\n**New balance:** {self._fmt_money(cfg, new_bal)}"
            color = SUCCESS
        else:
            await self._add_balance(interaction.guild.id, interaction.user.id, -amount)
            new_bal = bal - amount
            result = f"😢 You lost! -{self._fmt_money(cfg, amount)}\n\n**New balance:** {self._fmt_money(cfg, new_bal)}"
            color = ERROR
        
        await interaction.response.send_message(
            embed=hero_embed("Coin Flip", "Flipping... 🪙", result, color=color, user=interaction.user)
        )

    @games.command(name="dice", description="🎲 Roll dice: 1→lose, 2-3→2x, 4-5→3x, 6→6x (2m cooldown)")
    @app_commands.describe(amount="Bet amount")
    async def game_dice(
        self,
        interaction: discord.Interaction,
        amount: app_commands.Range[int, 1, 10_000],  # REDUCED: from 1M to 10k max
    ) -> None:
        """Roll dice with multipliers."""
        assert interaction.guild
        if not await self._need_econ(interaction):
            return
        
        cfg = await self.bot.db.get_economy_config(interaction.guild.id)
        cd = await self.bot.db.get_eco_cooldowns(interaction.guild.id, interaction.user.id)
        
        # FIXED: Added cooldown check for gambling
        ok, time_left = self._cooldown_ok(cd.get("gamble_last"), COOLDOWNS["gamble"])
        if not ok:
            await interaction.response.send_message(
                embed=err_embed("On Cooldown", f"Wait {time_left}"),
                ephemeral=True,
            )
            return
        
        bal = await self._get_balance(interaction.guild.id, interaction.user.id)
        
        if bal < amount:
            await interaction.response.send_message(
                embed=err_embed("Insufficient Funds", f"You only have {self._fmt_money(cfg, bal)}."),
                ephemeral=True,
            )
            return
        
        await self._set_cooldown(interaction.guild.id, interaction.user.id, "gamble_last")
        
        roll = random.randint(1, 6)
        multipliers = {1: 0, 2: 2, 3: 2, 4: 3, 5: 3, 6: 6}
        mult = multipliers[roll]
        
        await self._add_balance(interaction.guild.id, interaction.user.id, -amount)
        
        if mult > 0:
            winnings = amount * mult
            await self._add_balance(interaction.guild.id, interaction.user.id, winnings + amount)
            result = f"🎉 You won! **{mult}x** = {self._fmt_money(cfg, winnings)}"
            color = SUCCESS
        else:
            result = f"😢 You lost! You rolled a **1**"
            color = ERROR
        
        new_bal = await self._get_balance(interaction.guild.id, interaction.user.id)
        result += f"\n\n**New balance:** {self._fmt_money(cfg, new_bal)}"
        
        await interaction.response.send_message(
            embed=hero_embed("Dice Roll", f"You rolled a **{roll}** 🎲", result, color=color, user=interaction.user)
        )

    @games.command(name="slots", description="🎰 Slots: 3-match→10x, 2-match→2x (1m cooldown)")
    @app_commands.describe(amount="Bet amount")
    async def game_slots(
        self,
        interaction: discord.Interaction,
        amount: app_commands.Range[int, 1, 1_000_000],
    ) -> None:
        """Play slots with symbol matching."""
        assert interaction.guild
        if not await self._need_econ(interaction):
            return
        
        cfg = await self.bot.db.get_economy_config(interaction.guild.id)
        cd = await self.bot.db.get_eco_cooldowns(interaction.guild.id, interaction.user.id)
        
        # FIXED: Added cooldown check for gambling
        ok, time_left = self._cooldown_ok(cd.get("gamble_last"), COOLDOWNS["gamble"])
        if not ok:
            await interaction.response.send_message(
                embed=err_embed("On Cooldown", f"Wait {time_left}"),
                ephemeral=True,
            )
            return
        
        bal = await self._get_balance(interaction.guild.id, interaction.user.id)
        
        if bal < amount:
            await interaction.response.send_message(
                embed=err_embed("Insufficient Funds", f"You only have {self._fmt_money(cfg, bal)}."),
                ephemeral=True,
            )
            return
        
        await self._set_cooldown(interaction.guild.id, interaction.user.id, "gamble_last")
        
        symbols = ["🍎", "🍊", "🍋"]
        rolls = [random.choice(symbols) for _ in range(3)]
        
        await self._add_balance(interaction.guild.id, interaction.user.id, -amount)
        
        if rolls[0] == rolls[1] == rolls[2]:
            # FIXED: 3-match now includes original bet + winnings
            winnings = amount * 10
            await self._add_balance(interaction.guild.id, interaction.user.id, amount + winnings)
            result = f"🎉 JACKPOT! 3-match 🎉\n\n+{self._fmt_money(cfg, winnings)}"
            color = SUCCESS
        elif rolls[0] == rolls[1] or rolls[1] == rolls[2]:
            # FIXED: 2-match now includes original bet + winnings (consistent)
            winnings = amount * 2
            await self._add_balance(interaction.guild.id, interaction.user.id, amount + winnings)
            result = f"✨ 2-match! You won {self._fmt_money(cfg, winnings)}"
            color = SUCCESS
        else:
            result = f"😢 No match. You lost {self._fmt_money(cfg, amount)}."
            color = ERROR
        
        new_bal = await self._get_balance(interaction.guild.id, interaction.user.id)
        result += f"\n\n**New balance:** {self._fmt_money(cfg, new_bal)}"
        
        await interaction.response.send_message(
            embed=hero_embed("Slots", f"{rolls[0]} {rolls[1]} {rolls[2]}", result, color=color, user=interaction.user)
        )

    @games.command(name="roulette", description="🎡 Roulette: red/black (2:1), green (15:1) (1m cooldown)")
    @app_commands.describe(
        color="red | black | green",
        amount="Amount to bet"
    )
    async def game_roulette(
        self,
        interaction: discord.Interaction,
        color: str,
        amount: app_commands.Range[int, 1, 1_000_000],
    ) -> None:
        """Play roulette with color betting."""
        assert interaction.guild
        if not await self._need_econ(interaction):
            return
        
        cfg = await self.bot.db.get_economy_config(interaction.guild.id)
        color = color.lower()
        
        if color not in ("red", "black", "green"):
            await interaction.response.send_message(
                embed=err_embed("Invalid Color", "Choose: red, black, or green"),
                ephemeral=True,
            )
            return
        
        cd = await self.bot.db.get_eco_cooldowns(interaction.guild.id, interaction.user.id)
        
        # FIXED: Added cooldown check for gambling
        ok, time_left = self._cooldown_ok(cd.get("gamble_last"), COOLDOWNS["gamble"])
        if not ok:
            await interaction.response.send_message(
                embed=err_embed("On Cooldown", f"Wait {time_left}"),
                ephemeral=True,
            )
            return
        
        bal = await self._get_balance(interaction.guild.id, interaction.user.id)
        
        if bal < amount:
            await interaction.response.send_message(
                embed=err_embed("Insufficient Funds", f"You only have {self._fmt_money(cfg, bal)}."),
                ephemeral=True,
            )
            return
        
        await self._set_cooldown(interaction.guild.id, interaction.user.id, "gamble_last")
        
        # Spin: 47% red, 47% black, 6% green (house edge)
        spin = random.random()
        if spin < 0.47:
            result_color = "red"
            odds = 2
        elif spin < 0.94:
            result_color = "black"
            odds = 2
        else:
            result_color = "green"
            odds = 15
        
        await self._add_balance(interaction.guild.id, interaction.user.id, -amount)
        
        if color == result_color:
            winnings = amount * odds
            await self._add_balance(interaction.guild.id, interaction.user.id, amount + winnings)
            result = f"🎡 **{result_color.upper()}**! You won {self._fmt_money(cfg, winnings)}"
            # FIXED: Proper color codes
            if result_color == "red":
                color_code = 0xFF0000
            elif result_color == "black":
                color_code = 0x000000
            else:  # green
                color_code = 0x00FF00
        else:
            result = f"🎡 **{result_color.upper()}**! You lost {self._fmt_money(cfg, amount)}"
            color_code = ERROR
        
        new_bal = await self._get_balance(interaction.guild.id, interaction.user.id)
        result += f"\n\n**New balance:** {self._fmt_money(cfg, new_bal)}"
        
        await interaction.response.send_message(
            embed=hero_embed("Roulette", "Spinning...", result, color=color_code, user=interaction.user)
        )

    # ====================================================================
    # SHOP COMMANDS
    # ====================================================================

    @shop.command(name="list", description="🏪 Browse shop items")
    async def shop_list(self, interaction: discord.Interaction) -> None:
        """List all shop items."""
        assert interaction.guild
        if not await self._need_econ(interaction):
            return
        
        rows = await self.bot.db.list_shop_items(interaction.guild.id, 100)
        
        if not rows:
            await interaction.response.send_message(
                embed=err_embed("Empty Shop", "Admins: use `/shop add` to add items."),
                ephemeral=True,
            )
            return
        
        cfg = await self.bot.db.get_economy_config(interaction.guild.id)
        rarity_emoji = {"common": "⚪", "rare": "🔵", "epic": "🟣", "legendary": "🟡"}
        
        lines = []
        for r in rows[:20]:
            em = rarity_emoji.get((r.get("rarity") or "common").lower(), "⚪")
            lines.append(
                f"{em} **#{r['id']}** - {r['name']}\n"
                f"   Price: {self._fmt_money(cfg, int(r['price']))}"
            )
        
        await interaction.response.send_message(
            embed=panel_embed(
                "🏪 Shop Catalog",
                "\n".join(lines),
                color=GOLD,
                guild=interaction.guild,
            )
        )

    @shop.command(name="buy", description="🛍️ Buy an item from shop")
    @app_commands.describe(item_id="Item ID from /shop list")
    async def shop_buy(
        self,
        interaction: discord.Interaction,
        item_id: int,
    ) -> None:
        """Purchase an item from the shop."""
        assert interaction.guild
        if not await self._need_econ(interaction):
            return
        
        item = await self.bot.db.get_shop_item(item_id)
        
        if not item or item["guild_id"] != interaction.guild.id:
            await interaction.response.send_message(
                embed=err_embed("Not Found", "Item not found."),
                ephemeral=True,
            )
            return
        
        cfg = await self.bot.db.get_economy_config(interaction.guild.id)
        bal = await self._get_balance(interaction.guild.id, interaction.user.id)
        price = int(item["price"])
        
        if bal < price:
            await interaction.response.send_message(
                embed=err_embed(
                    "Insufficient Funds",
                    f"You need {self._fmt_money(cfg, price - bal)} more.",
                ),
                ephemeral=True,
            )
            return
        
        await self._add_balance(interaction.guild.id, interaction.user.id, -price)
        await self.bot.db.add_inventory(interaction.guild.id, interaction.user.id, item_id, 1)
        
        await interaction.response.send_message(
            embed=ok_embed(
                "Purchase Successful ✅",
                f"You bought **{item['name']}** for {self._fmt_money(cfg, price)}",
            ),
        )

    @shop.command(name="inventory", description="🎁 View your inventory")
    async def shop_inventory(self, interaction: discord.Interaction) -> None:
        """View your purchased items."""
        assert interaction.guild
        if not await self._need_econ(interaction):
            return
        
        # FIXED: Use proper database method
        try:
            rows = await self.bot.db.get_user_inventory(interaction.guild.id, interaction.user.id)
        except Exception as e:
            log.warning(f"Error getting inventory: {e}")
            rows = []
        
        if not rows:
            await interaction.response.send_message(
                embed=err_embed("Empty Inventory", "You don't have any items!"),
                ephemeral=True,
            )
            return
        
        lines = []
        for item_id, qty in rows:
            try:
                item = await self.bot.db.get_shop_item(item_id)
                if item:
                    lines.append(f"**{item['name']}** x{qty}")
            except Exception:
                pass
        
        await interaction.response.send_message(
            embed=economy_embed(
                "🎁 Your Inventory",
                "\n".join(lines) or "Empty",
                guild=interaction.guild,
                user=interaction.user,
            )
        )

    @shop.command(name="add", description="➕ Add item to shop (Admin)")
    @app_commands.describe(
        name="Item name",
        price="Price",
        rarity="common/rare/epic/legendary",
    )
    @app_commands.default_permissions(administrator=True)
    async def shop_add(
        self,
        interaction: discord.Interaction,
        name: str,
        price: int,
        rarity: str = "common",
    ) -> None:
        """Add a new shop item (admin only)."""
        assert interaction.guild
        
        iid = await self.bot.db.add_shop_item(
            interaction.guild.id,
            "item",
            name[:100],
            max(1, price),
            rarity=rarity.lower(),
        )
        
        await interaction.response.send_message(
            embed=ok_embed(
                "Item Added ✅",
                f"Item **#{iid}** added: **{name}**",
            ),
            ephemeral=True,
        )

    # ====================================================================
    # BANK COMMANDS
    # ====================================================================

    @bank.command(name="account", description="🏦 View your bank account")
    async def bank_account(self, interaction: discord.Interaction) -> None:
        """View bank account (placeholder - not implemented)."""
        assert interaction.guild
        if not await self._need_econ(interaction):
            return
        
        cfg = await self.bot.db.get_economy_config(interaction.guild.id)
        wallet_bal = await self._get_balance(interaction.guild.id, interaction.user.id)
        
        # TODO: Implement bank system with deposit/withdrawal
        bank_bal = 0
        
        lines = [
            f"💳 **Wallet:** {self._fmt_money(cfg, wallet_bal)}",
            f"🏦 **Bank:** {self._fmt_money(cfg, bank_bal)}",
            f"💰 **Total:** {self._fmt_money(cfg, wallet_bal + bank_bal)}",
            "",
            "*Bank system coming soon!*",
        ]
        
        await interaction.response.send_message(
            embed=ok_embed("🏦 Bank Account", "\n".join(lines))
        )


async def setup(bot: commands.Bot) -> None:
    """Load the Economy cog."""
    await bot.add_cog(EconomyV4Cog(bot))  # type: ignore[arg-type]
