"""🚀 ADVANCED ECONOMY SYSTEM V3 — Comprehensive money, shop, gambling, and admin features"""

from __future__ import annotations

import random
from datetime import datetime, timezone, timedelta
from typing import TYPE_CHECKING

import discord
from discord import app_commands
from discord.ext import commands

from bot.embeds import economy_embed, err_embed, hero_embed, ok_embed, panel_embed, ICON, GOLD, SUCCESS, ERROR
from bot.i18n import t
from bot.modules_util import module_enabled, require_module_embed
from bot.ui_views import PaginationView, ConfirmView

if TYPE_CHECKING:
    from bot.core import NotaBot


def _today_utc() -> datetime.date:
    return datetime.now(timezone.utc).date()


def _parse_daily_date(raw: str | None) -> datetime.date | None:
    if not raw:
        return None
    try:
        dt = datetime.fromisoformat(raw.replace("Z", "+00:00"))
        return dt.date()
    except ValueError:
        return None


class EconomyCog(commands.Cog):
    """Advanced economy system with admin controls, games, and rich features."""

    economy = app_commands.Group(name="economy", description="💰 Economy: earn, spend, admin controls")
    shop = app_commands.Group(name="shop", description="🏪 Buy items, manage shop")
    games = app_commands.Group(name="games", description="🎰 Gambling games")

    def __init__(self, bot: NotaBot) -> None:
        self.bot = bot

    async def _lang(self, g: discord.Guild) -> str:
        return await self.bot.db.get_guild_language(g.id)

    async def _need_econ(self, interaction: discord.Interaction) -> bool:
        assert interaction.guild
        emb = await require_module_embed(self.bot.db, interaction.guild.id, "economy")
        if emb:
            await interaction.response.send_message(embed=emb, ephemeral=True)
            return False
        return True

    def _cooldown_ok(self, last_iso: str | None, hours: float) -> bool:
        if not last_iso:
            return True
        try:
            last = datetime.fromisoformat(last_iso.replace("Z", "+00:00"))
        except ValueError:
            return True
        return (datetime.now(timezone.utc) - last).total_seconds() >= hours * 3600

    def _fmt_money(self, cfg: dict, amount: int) -> str:
        """Format money with symbol and name."""
        sym = cfg.get("currency_symbol") or "🪙"
        name = cfg.get("currency_name") or "coin"
        if amount > 1_000_000:
            return f"{sym} **{amount / 1_000_000:.1f}M** {name}"
        elif amount > 1_000:
            return f"{sym} **{amount / 1_000:.1f}K** {name}"
        return f"{sym} **{amount:,}** {name}"

    # ======== BALANCE & PROFILE COMMANDS ========

    @economy.command(name="balance", description="💰 Check your or someone's balance")
    @app_commands.describe(member="Member to check (default: you)")
    async def econ_balance(
        self,
        interaction: discord.Interaction,
        member: discord.Member | None = None,
    ) -> None:
        assert interaction.guild
        if not await self._need_econ(interaction):
            return
        
        cfg = await self.bot.db.get_economy_config(interaction.guild.id)
        m = member or interaction.user
        assert isinstance(m, discord.Member)
        
        w = await self.bot.db.get_wallet(interaction.guild.id, m.id)
        bal = int(w.get("balance") or 0)
        
        fields = [
            (f"{ICON['money']} Balance", self._fmt_money(cfg, bal), True),
            ("Status", "💎 Premium" if bal > 100_000 else "⭐ Regular", True),
        ]
        
        await interaction.response.send_message(
            embed=economy_embed(
                f"{m.display_name}'s Wallet",
                f"",
                guild=interaction.guild,
                user=m,
                fields=fields,
            )
        )

    @economy.command(name="profile", description="📊 View detailed economy profile")
    @app_commands.describe(member="Member to check (default: you)")
    async def econ_profile(
        self,
        interaction: discord.Interaction,
        member: discord.Member | None = None,
    ) -> None:
        assert interaction.guild
        if not await self._need_econ(interaction):
            return
        
        cfg = await self.bot.db.get_economy_config(interaction.guild.id)
        m = member or interaction.user
        assert isinstance(m, discord.Member)
        
        w = await self.bot.db.get_wallet(interaction.guild.id, m.id)
        bal = int(w.get("balance") or 0)
        inv_count = await self.bot.db.conn.execute(
            "SELECT COUNT(*) as cnt FROM inventory WHERE guild_id = ? AND user_id = ?",
            (interaction.guild.id, m.id)
        )
        inv_row = await inv_count.fetchone()
        inv_items = int(inv_row[0]) if inv_row and inv_row[0] else 0
        
        # Get rank
        rows = await self.bot.db.economy_leaderboard(interaction.guild.id, 999)
        rank = next((i + 1 for i, r in enumerate(rows) if r["user_id"] == m.id), 0)
        
        lines = [
            f"{ICON['money']} **Balance:** {self._fmt_money(cfg, bal)}",
            f"🏆 **Rank:** #{rank if rank else '?'}",
            f"🎁 **Inventory Items:** {inv_items}",
        ]
        
        await interaction.response.send_message(
            embed=economy_embed(
                f"{m.display_name}'s Economy Profile",
                "\n".join(lines),
                guild=interaction.guild,
                user=m,
                color=GOLD,
            )
        )

    # ======== EARN COMMANDS ========

    @economy.command(name="daily", description="📅 Daily reward (once per UTC day)")
    async def econ_daily(self, interaction: discord.Interaction) -> None:
        assert interaction.guild
        if not await self._need_econ(interaction):
            return
        
        cfg = await self.bot.db.get_economy_config(interaction.guild.id)
        base = int(cfg.get("daily_base") or 100)
        
        w = await self.bot.db.get_wallet(interaction.guild.id, interaction.user.id)
        last = _parse_daily_date(w.get("last_daily"))
        today = _today_utc()
        
        if last == today:
            await interaction.response.send_message(
                embed=err_embed(
                    "Daily Cooldown",
                    f"You already claimed today! ⏰ Come back tomorrow.",
                ),
                ephemeral=True,
            )
            return
        
        now_iso = datetime.now(timezone.utc).isoformat()
        await self.bot.db.add_balance(interaction.guild.id, interaction.user.id, base)
        await self.bot.db.set_last_daily(interaction.guild.id, interaction.user.id, now_iso)
        
        new_w = await self.bot.db.get_wallet(interaction.guild.id, interaction.user.id)
        bal = int(new_w.get("balance") or 0)
        
        await interaction.response.send_message(
            embed=ok_embed(
                "Daily Claimed!",
                f"You received {self._fmt_money(cfg, base)}\n\n**Total:** {self._fmt_money(cfg, bal)}",
            )
        )

    @economy.command(name="work", description="💼 Work for money (4h cooldown)")
    async def econ_work(self, interaction: discord.Interaction) -> None:
        assert interaction.guild
        if not await self._need_econ(interaction):
            return
        
        cfg = await self.bot.db.get_economy_config(interaction.guild.id)
        cd = await self.bot.db.get_eco_cooldowns(interaction.guild.id, interaction.user.id)
        
        if not self._cooldown_ok(cd.get("work_last"), 4):
            await interaction.response.send_message(
                embed=err_embed("Cooldown", "You're tired. Rest 4 hours."),
                ephemeral=True,
            )
            return
        
        tasks = [
            ("Fixed pipes", 80),
            ("Wrote code", 150),
            ("Walked cats", 70),
            ("Fixed AI", 200),
            ("Organized files", 50),
            ("Taught students", 120),
            ("Built software", 180),
            ("Designed UI", 100),
        ]
        task, base_pay = random.choice(tasks)
        modifier = random.uniform(0.5, 1.3)
        pay = int(base_pay * modifier)
        
        await self.bot.db.add_balance(interaction.guild.id, interaction.user.id, pay)
        await self.bot.db.set_eco_cooldown(
            interaction.guild.id,
            interaction.user.id,
            "work_last",
            datetime.now(timezone.utc).isoformat(),
        )
        
        await interaction.response.send_message(
            embed=hero_embed(
                "Work Complete",
                f"✅ {task}",
                f"You earned {self._fmt_money(cfg, pay)} 💪",
                color=SUCCESS,
                user=interaction.user,
            )
        )

    @economy.command(name="beg", description="🙏 Beg for small coins (30m cooldown)")
    async def econ_beg(self, interaction: discord.Interaction) -> None:
        assert interaction.guild
        if not await self._need_econ(interaction):
            return
        
        cfg = await self.bot.db.get_economy_config(interaction.guild.id)
        cd = await self.bot.db.get_eco_cooldowns(interaction.guild.id, interaction.user.id)
        
        if not self._cooldown_ok(cd.get("beg_last"), 0.5):  # 30 min
            await interaction.response.send_message(
                embed=err_embed("Cooldown", "You need to wait 30 minutes."),
                ephemeral=True,
            )
            return
        
        amount = random.randint(5, 25)
        
        await self.bot.db.add_balance(interaction.guild.id, interaction.user.id, amount)
        await self.bot.db.set_eco_cooldown(
            interaction.guild.id,
            interaction.user.id,
            "beg_last",
            datetime.now(timezone.utc).isoformat(),
        )
        
        messages = [
            f"A generous stranger gave you {self._fmt_money(cfg, amount)} 🤲",
            f"You found {self._fmt_money(cfg, amount)} on the street! 💵",
            f"Someone took pity and gave you {self._fmt_money(cfg, amount)} 🙏",
        ]
        
        await interaction.response.send_message(
            embed=ok_embed("Begging Successful", random.choice(messages))
        )

    @economy.command(name="fish", description="🎣 Fish for coins (2h cooldown)")
    async def econ_fish(self, interaction: discord.Interaction) -> None:
        assert interaction.guild
        if not await self._need_econ(interaction):
            return
        
        cfg = await self.bot.db.get_economy_config(interaction.guild.id)
        cd = await self.bot.db.get_eco_cooldowns(interaction.guild.id, interaction.user.id)
        
        if not self._cooldown_ok(cd.get("fish_last"), 2):
            await interaction.response.send_message(
                embed=err_embed("Cooldown", "Wait 2 hours before fishing again."),
                ephemeral=True,
            )
            return
        
        outcomes = [
            ("🐟 Caught a golden fish!", random.randint(50, 150)),
            ("🦐 Caught a shrimp!", random.randint(20, 50)),
            ("🐠 Caught a pufferfish!", random.randint(80, 200)),
            ("❌ Your hook broke! Maybe next time.", 0),
            ("🐟 Caught multiple fish!", random.randint(100, 250)),
        ]
        
        outcome, amount = random.choice(outcomes)
        
        await self.bot.db.add_balance(interaction.guild.id, interaction.user.id, amount)
        await self.bot.db.set_eco_cooldown(
            interaction.guild.id,
            interaction.user.id,
            "fish_last",
            datetime.now(timezone.utc).isoformat(),
        )
        
        desc = outcome
        if amount > 0:
            desc += f"\n\nYou earned {self._fmt_money(cfg, amount)}"
        
        await interaction.response.send_message(
            embed=hero_embed("Fishing!", desc, color=0x0099FF, user=interaction.user)
        )

    @economy.command(name="mine", description="⛏️ Mine for coins (3h cooldown)")
    async def econ_mine(self, interaction: discord.Interaction) -> None:
        assert interaction.guild
        if not await self._need_econ(interaction):
            return
        
        cfg = await self.bot.db.get_economy_config(interaction.guild.id)
        cd = await self.bot.db.get_eco_cooldowns(interaction.guild.id, interaction.user.id)
        
        if not self._cooldown_ok(cd.get("mine_last"), 3):
            await interaction.response.send_message(
                embed=err_embed("Cooldown", "Wait 3 hours before mining again."),
                ephemeral=True,
            )
            return
        
        outcomes = [
            ("⛏️ You found coal!", random.randint(30, 80)),
            ("💎 Rare gem found!", random.randint(150, 350)),
            ("🪨 Regular rock...", random.randint(20, 50)),
            ("🔥 The mine collapsed! Escaped with loot", random.randint(100, 200)),
            ("❌ No resources found.", 0),
        ]
        
        outcome, amount = random.choice(outcomes)
        
        await self.bot.db.add_balance(interaction.guild.id, interaction.user.id, amount)
        await self.bot.db.set_eco_cooldown(
            interaction.guild.id,
            interaction.user.id,
            "mine_last",
            datetime.now(timezone.utc).isoformat(),
        )
        
        desc = outcome
        if amount > 0:
            desc += f"\n\nYou earned {self._fmt_money(cfg, amount)}"
        
        await interaction.response.send_message(
            embed=hero_embed("Mining!", desc, color=0x8B7355, user=interaction.user)
        )

    # ======== RISKY COMMANDS ========

    @economy.command(name="crime", description="🚨 Risky: 40% fail = lose coins, 60% = big gain (2h cd)")
    async def econ_crime(self, interaction: discord.Interaction) -> None:
        assert interaction.guild
        if not await self._need_econ(interaction):
            return
        
        cfg = await self.bot.db.get_economy_config(interaction.guild.id)
        cd = await self.bot.db.get_eco_cooldowns(interaction.guild.id, interaction.user.id)
        
        if not self._cooldown_ok(cd.get("crime_last"), 2):
            await interaction.response.send_message(
                embed=err_embed("Cooldown", "The cops are watching. Wait 2 hours."),
                ephemeral=True,
            )
            return
        
        w = await self.bot.db.get_wallet(interaction.guild.id, interaction.user.id)
        bal = int(w.get("balance") or 0)
        
        await self.bot.db.set_eco_cooldown(
            interaction.guild.id,
            interaction.user.id,
            "crime_last",
            datetime.now(timezone.utc).isoformat(),
        )
        
        success_chance = 0.25  # 25% success = 75% fail rate
        if random.random() > success_chance:  # 75% chance of failure
            loss = min(bal, random.randint(30, 120))
            await self.bot.db.add_balance(interaction.guild.id, interaction.user.id, -loss)
            await interaction.response.send_message(
                embed=err_embed(
                    "Caught!",
                    f"🚨 The police caught you! **(75% fail chance)**\n\n**Fine:** {self._fmt_money(cfg, loss)}",
                )
            )
            return
        
        gain = random.randint(80, 250)
        await self.bot.db.add_balance(interaction.guild.id, interaction.user.id, gain)
        
        await interaction.response.send_message(
            embed=ok_embed(
                "Heist Success",
                f"You pulled it off! 🎉 **(25% success chance)**\n\n{self._fmt_money(cfg, gain)}",
            )
        )

    @economy.command(name="rob", description="🏴‍☠️ Rob a member (30% fail = fine, 70% = steal) (6h cd)")
    @app_commands.describe(victim="Member to rob")
    async def econ_rob(
        self,
        interaction: discord.Interaction,
        victim: discord.Member,
    ) -> None:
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
        
        if not self._cooldown_ok(cd.get("rob_last"), 6):
            await interaction.response.send_message(
                embed=err_embed("Cooldown", "Wait 6 hours before robbing again."),
                ephemeral=True,
            )
            return
        
        await self.bot.db.set_eco_cooldown(
            interaction.guild.id,
            interaction.user.id,
            "rob_last",
            datetime.now(timezone.utc).isoformat(),
        )
        
        fail_chance = 0.30  # 30% fail rate
        if random.random() < fail_chance:
            fine = random.randint(40, 100)
            await self.bot.db.add_balance(interaction.guild.id, interaction.user.id, -fine)
            await interaction.response.send_message(
                embed=err_embed(
                    "Caught Again!",
                    f"You got caught trying to rob {victim.display_name}! **(30% fail chance)**\n\n**Fine:** {self._fmt_money(cfg, fine)}",
                )
            )
            return
        
        vw = await self.bot.db.get_wallet(interaction.guild.id, victim.id)
        vbal = int(vw.get("balance") or 0)
        
        if vbal == 0:
            await interaction.response.send_message(
                embed=err_embed("Poor Target", f"{victim.display_name} has nothing!"),
                ephemeral=True,
            )
            return
        
        steal = max(1, int(vbal * random.uniform(0.05, 0.15)))
        steal = min(steal, vbal)
        
        await self.bot.db.add_balance(interaction.guild.id, victim.id, -steal)
        await self.bot.db.add_balance(interaction.guild.id, interaction.user.id, steal)
        
        await interaction.response.send_message(
            embed=ok_embed(
                "Robbery Success",
                f"You stole {self._fmt_money(cfg, steal)} from {victim.display_name}! 💸 **(70% success chance)**",
            )
        )

    # ======== TRANSFER COMMAND ========

    @economy.command(name="pay", description="💳 Send money to a member")
    @app_commands.describe(member="Recipient", amount="Amount")
    async def econ_pay(
        self,
        interaction: discord.Interaction,
        member: discord.Member,
        amount: app_commands.Range[int, 1, 10_000_000],
    ) -> None:
        assert interaction.guild
        if not await self._need_econ(interaction):
            return
        
        if member.id == interaction.user.id:
            await interaction.response.send_message(
                embed=err_embed("Invalid", "Can't send money to yourself."),
                ephemeral=True,
            )
            return
        
        if member.bot:
            await interaction.response.send_message(
                embed=err_embed("Invalid", "Can't send money to bots."),
                ephemeral=True,
            )
            return
        
        cfg = await self.bot.db.get_economy_config(interaction.guild.id)
        w = await self.bot.db.get_wallet(interaction.guild.id, interaction.user.id)
        bal = int(w.get("balance") or 0)
        
        if bal < amount:
            await interaction.response.send_message(
                embed=err_embed("Insufficient Funds", f"You only have {self._fmt_money(cfg, bal)}."),
                ephemeral=True,
            )
            return
        
        # Confirmation
        view = ConfirmView(user=interaction.user)
        msg = await interaction.response.send_message(
            embed=panel_embed(
                "Confirm Transfer",
                f"Send {self._fmt_money(cfg, amount)} to {member.mention}?",
            ),
            view=view,
            ephemeral=True,
        )
        
        await view.wait()
        
        if view.result is None:
            await msg.edit(embed=err_embed("Cancelled", "Timed out."), view=None)
            return
        
        if not view.result:
            await msg.edit(embed=err_embed("Cancelled", "Transfer cancelled."), view=None)
            return
        
        await self.bot.db.add_balance(interaction.guild.id, interaction.user.id, -amount)
        await self.bot.db.add_balance(interaction.guild.id, member.id, amount)
        
        # Get updated balance after transfer
        new_w = await self.bot.db.get_wallet(interaction.guild.id, interaction.user.id)
        new_bal = int(new_w.get("balance") or 0)
        
        await msg.edit(
            embed=ok_embed(
                "Transfer Complete",
                f"Sent {self._fmt_money(cfg, amount)} to {member.mention} ✅\n\nYour new balance: {self._fmt_money(cfg, new_bal)}",
            ),
            view=None,
        )

    # ======== LEADERBOARD ========

    @economy.command(name="leaderboard", description="📊 Richest members on server")
    @app_commands.describe(limit="How many users (5-25)")
    async def econ_leaderboard(
        self,
        interaction: discord.Interaction,
        limit: app_commands.Range[int, 5, 25] = 10,
    ) -> None:
        assert interaction.guild
        if not await self._need_econ(interaction):
            return
        
        cfg = await self.bot.db.get_economy_config(interaction.guild.id)
        rows = await self.bot.db.economy_leaderboard(interaction.guild.id, limit)
        
        if not rows:
            await interaction.response.send_message(
                embed=err_embed("Empty", "No economy data yet."),
                ephemeral=True,
            )
            return
        
        lines = []
        medals = ["🥇", "🥈", "🥉"]
        
        for i, r in enumerate(rows, 1):
            u = interaction.guild.get_member(r["user_id"])
            name = u.mention if u else f"`{r['user_id']}`"
            medal = medals[i - 1] if i <= 3 else f"`{i}.`"
            lines.append(
                f"{medal} {name} — {self._fmt_money(cfg, int(r['balance']))}"
            )
        
        await interaction.response.send_message(
            embed=economy_embed(
                "💰 Richest Members",
                "\n".join(lines),
                guild=interaction.guild,
            )
        )

    # ======== ADMIN COMMANDS ========

    @economy.command(name="give", description="➕ Give coins to a member (Admin)")
    @app_commands.describe(member="Member to gift", amount="Amount")
    @app_commands.default_permissions(administrator=True)
    async def econ_give(
        self,
        interaction: discord.Interaction,
        member: discord.Member,
        amount: app_commands.Range[int, 1, 10_000_000],
    ) -> None:
        assert interaction.guild
        if not await self._need_econ(interaction):
            return
        
        cfg = await self.bot.db.get_economy_config(interaction.guild.id)
        await self.bot.db.add_balance(interaction.guild.id, member.id, amount)
        
        await interaction.response.send_message(
            embed=ok_embed(
                "Coins Given",
                f"Gave {self._fmt_money(cfg, amount)} to {member.mention}",
            ),
            ephemeral=True,
        )

    @economy.command(name="remove", description="➖ Remove coins from a member (Admin)")
    @app_commands.describe(member="Member", amount="Amount")
    @app_commands.default_permissions(administrator=True)
    async def econ_remove(
        self,
        interaction: discord.Interaction,
        member: discord.Member,
        amount: app_commands.Range[int, 1, 10_000_000],
    ) -> None:
        assert interaction.guild
        if not await self._need_econ(interaction):
            return
        
        cfg = await self.bot.db.get_economy_config(interaction.guild.id)
        await self.bot.db.add_balance(interaction.guild.id, member.id, -amount)
        
        await interaction.response.send_message(
            embed=ok_embed(
                "Coins Removed",
                f"Removed {self._fmt_money(cfg, amount)} from {member.mention}",
            ),
            ephemeral=True,
        )

    @economy.command(name="set", description="🎯 Set coins to exact amount (Admin)")
    @app_commands.describe(member="Member", amount="New balance")
    @app_commands.default_permissions(administrator=True)
    async def econ_set(
        self,
        interaction: discord.Interaction,
        member: discord.Member,
        amount: app_commands.Range[int, 0, 10_000_000],
    ) -> None:
        assert interaction.guild
        if not await self._need_econ(interaction):
            return
        
        cfg = await self.bot.db.get_economy_config(interaction.guild.id)
        await self.bot.db.conn.execute(
            "UPDATE wallets SET balance = ? WHERE guild_id = ? AND user_id = ?",
            (amount, interaction.guild.id, member.id)
        )
        await self.bot.db.conn.commit()
        
        await interaction.response.send_message(
            embed=ok_embed(
                "Balance Set",
                f"Set {member.mention}'s balance to {self._fmt_money(cfg, amount)}",
            ),
            ephemeral=True,
        )

    @economy.command(name="reset", description="🔄 Reset economy data for a member (Admin)")
    @app_commands.describe(member="Member")
    @app_commands.default_permissions(administrator=True)
    async def econ_reset(
        self,
        interaction: discord.Interaction,
        member: discord.Member,
    ) -> None:
        assert interaction.guild
        if not await self._need_econ(interaction):
            return
        
        await self.bot.db.conn.execute(
            "DELETE FROM wallets WHERE guild_id = ? AND user_id = ?",
            (interaction.guild.id, member.id)
        )
        await self.bot.db.conn.execute(
            "DELETE FROM economy_cooldowns WHERE guild_id = ? AND user_id = ?",
            (interaction.guild.id, member.id)
        )
        await self.bot.db.conn.commit()
        
        await interaction.response.send_message(
            embed=ok_embed(
                "Economy Reset",
                f"Reset all economy data for {member.mention}",
            ),
            ephemeral=True,
        )

    @economy.command(name="wipe", description="⚠️ WIPE ALL ECONOMY DATA ON SERVER (Owner)")
    @app_commands.default_permissions(administrator=True)
    async def econ_wipe(self, interaction: discord.Interaction) -> None:
        assert interaction.guild
        if not await self._need_econ(interaction):
            return
        
        # Only owner can do this
        if interaction.user.id not in self.bot.owner_ids:
            await interaction.response.send_message(
                embed=err_embed("Permission Denied", "Only bot owner can wipe economy."),
                ephemeral=True,
            )
            return
        
        view = ConfirmView(user=interaction.user, timeout=15)
        msg = await interaction.response.send_message(
            embed=err_embed("CONFIRM WIPE", "This will delete ALL economy data on this server. Are you sure?"),
            view=view,
            ephemeral=True,
        )
        
        await view.wait()
        
        if view.result is None:
            await msg.edit(embed=err_embed("Cancelled", "Timed out."), view=None)
            return
        
        if not view.result:
            await msg.edit(embed=err_embed("Cancelled", "Wipe cancelled."), view=None)
            return
        
        await self.bot.db.conn.execute("DELETE FROM wallets WHERE guild_id = ?", (interaction.guild.id,))
        await self.bot.db.conn.execute("DELETE FROM economy_cooldowns WHERE guild_id = ?", (interaction.guild.id,))
        await self.bot.db.conn.commit()
        
        await msg.edit(
            embed=ok_embed("Wiped", "All economy data deleted from this server."),
            view=None,
        )

    # ======== SHOP COMMANDS ========

    @shop.command(name="list", description="🏪 Browse available items")
    async def shop_list(self, interaction: discord.Interaction) -> None:
        assert interaction.guild
        if not await self._need_econ(interaction):
            return
        
        rows = await self.bot.db.list_shop_items(interaction.guild.id, 100)
        
        if not rows:
            await interaction.response.send_message(
                embed=err_embed("Shop Empty", "Admins: use `/shop add` to add items."),
                ephemeral=True,
            )
            return
        
        cfg = await self.bot.db.get_economy_config(interaction.guild.id)
        items_per_page = 5
        pages = []
        
        rarity_emoji = {
            "common": "⚪",
            "rare": "🔵",
            "epic": "🟣",
            "legendary": "🟡",
        }
        
        for chunk in [rows[i:i+items_per_page] for i in range(0, len(rows), items_per_page)]:
            lines = []
            for r in chunk:
                em = rarity_emoji.get((r.get("rarity") or "common").lower(), "⚪")
                extra = ""
                if r.get("xp_boost_percent"):
                    extra += f" | **+{r['xp_boost_percent']}%** XP"
                if r.get("role_id"):
                    extra += " | Role"
                
                lines.append(
                    f"{em} **#{r['id']}** — {r['name']}\n"
                    f"   {self._fmt_money(cfg, int(r['price']))}{extra}"
                )
            
            e = panel_embed(
                "🏪 Shop Catalog",
                "\n".join(lines),
                color=GOLD,
                guild=interaction.guild,
            )
            pages.append(e)
        
        if pages:
            view = PaginationView(pages=pages, user=interaction.user)
            view.update_buttons()
            await interaction.response.send_message(
                embed=view.get_embed(),
                view=view,
            )

    @shop.command(name="buy", description="🛍️ Purchase an item from the shop")
    @app_commands.describe(item_id="Item ID from /shop list")
    async def shop_buy(
        self,
        interaction: discord.Interaction,
        item_id: int,
    ) -> None:
        assert interaction.guild
        if not await self._need_econ(interaction):
            return
        
        item = await self.bot.db.get_shop_item(item_id)
        
        if not item or item["guild_id"] != interaction.guild.id:
            await interaction.response.send_message(
                embed=err_embed("Invalid Item", "Item not found."),
                ephemeral=True,
            )
            return
        
        cfg = await self.bot.db.get_economy_config(interaction.guild.id)
        w = await self.bot.db.get_wallet(interaction.guild.id, interaction.user.id)
        bal = int(w.get("balance") or 0)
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
        
        await self.bot.db.add_balance(interaction.guild.id, interaction.user.id, -price)
        
        itype = item.get("item_type") or "item"
        if itype == "role" and item.get("role_id"):
            role = interaction.guild.get_role(int(item["role_id"]))
            if role and isinstance(interaction.user, discord.Member):
                try:
                    await interaction.user.add_roles(role, reason="Shop purchase")
                except discord.HTTPException:
                    await self.bot.db.add_balance(interaction.guild.id, interaction.user.id, price)
                    await interaction.response.send_message(
                        embed=err_embed("Error", "Could not assign role — refunded."),
                        ephemeral=True,
                    )
                    return
        
        if int(item.get("xp_boost_percent") or 0) > 0:
            hrs = int(item.get("duration_hours") or 1)
            until = datetime.now(timezone.utc).timestamp() + hrs * 3600
            await self.bot.db.set_double_xp_until(
                interaction.guild.id,
                interaction.user.id,
                datetime.fromtimestamp(until, tz=timezone.utc).isoformat(),
            )
        
        await self.bot.db.add_inventory(interaction.guild.id, interaction.user.id, item_id, 1)
        
        await interaction.response.send_message(
            embed=ok_embed(
                "Purchase Successful",
                f"You bought **{item['name']}** for {self._fmt_money(cfg, price)} ✅",
            ),
        )

    @shop.command(name="inventory", description="🎁 View your inventory")
    async def shop_inventory(self, interaction: discord.Interaction) -> None:
        assert interaction.guild
        if not await self._need_econ(interaction):
            return
        
        rows = await self.bot.db.conn.execute(
            "SELECT item_id, quantity FROM inventory WHERE guild_id = ? AND user_id = ?",
            (interaction.guild.id, interaction.user.id)
        )
        inv_rows = await rows.fetchall()
        
        if not inv_rows:
            await interaction.response.send_message(
                embed=err_embed("Empty Inventory", "You don't have any items!"),
                ephemeral=True,
            )
            return
        
        lines = []
        for item_id, qty in inv_rows:
            item = await self.bot.db.get_shop_item(item_id)
            if item:
                lines.append(f"**{item['name']}** x{qty}")
        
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
        price="Price in coins",
        rarity="common/rare/epic/legendary",
        item_type="item/role/boost",
    )
    @app_commands.default_permissions(administrator=True)
    async def shop_add(
        self,
        interaction: discord.Interaction,
        name: str,
        price: int,
        rarity: str = "common",
        item_type: str = "item",
    ) -> None:
        assert interaction.guild
        
        tlow = item_type.lower()
        if tlow not in ("item", "role", "boost"):
            await interaction.response.send_message(
                embed=err_embed("Invalid", "Type must be: item, role, or boost."),
                ephemeral=True,
            )
            return
        
        iid = await self.bot.db.add_shop_item(
            interaction.guild.id,
            tlow,
            name[:100],
            max(1, price),
            rarity=rarity.lower(),
        )
        
        await interaction.response.send_message(
            embed=ok_embed(
                "Item Added",
                f"Item **#{iid}** added to shop: **{name}**",
            ),
            ephemeral=True,
        )

    @shop.command(name="remove", description="➖ Remove item from shop (Admin)")
    @app_commands.describe(item_id="Item ID to remove")
    @app_commands.default_permissions(administrator=True)
    async def shop_remove(
        self,
        interaction: discord.Interaction,
        item_id: int,
    ) -> None:
        assert interaction.guild
        
        item = await self.bot.db.get_shop_item(item_id)
        if not item or item["guild_id"] != interaction.guild.id:
            await interaction.response.send_message(
                embed=err_embed("Not Found", "Item not found."),
                ephemeral=True,
            )
            return
        
        await self.bot.db.conn.execute("DELETE FROM shop_items WHERE id = ?", (item_id,))
        await self.bot.db.conn.commit()
        
        await interaction.response.send_message(
            embed=ok_embed("Removed", f"Item **{item['name']}** removed from shop."),
            ephemeral=True,
        )

    # ======== GAMBLING GAMES ========

    @games.command(name="coinflip", description="🪙 Flip a coin (50/50 chance)")
    @app_commands.describe(amount="Amount to bet")
    async def game_coinflip(
        self,
        interaction: discord.Interaction,
        amount: app_commands.Range[int, 1, 10_000_000],
    ) -> None:
        assert interaction.guild
        if not await self._need_econ(interaction):
            return
        
        cfg = await self.bot.db.get_economy_config(interaction.guild.id)
        w = await self.bot.db.get_wallet(interaction.guild.id, interaction.user.id)
        bal = int(w.get("balance") or 0)
        
        if bal < amount:
            await interaction.response.send_message(
                embed=err_embed("Insufficient Funds", f"You only have {self._fmt_money(cfg, bal)}."),
                ephemeral=True,
            )
            return
        
        won = random.random() < 0.5
        
        if won:
            await self.bot.db.add_balance(interaction.guild.id, interaction.user.id, amount)
            new_bal = bal + amount
            desc = f"🎉 You won! +{self._fmt_money(cfg, amount)}\n\nNew balance: {self._fmt_money(cfg, new_bal)}"
            color = SUCCESS
        else:
            await self.bot.db.add_balance(interaction.guild.id, interaction.user.id, -amount)
            new_bal = bal - amount
            desc = f"😢 You lost! -{self._fmt_money(cfg, amount)}\n\nNew balance: {self._fmt_money(cfg, new_bal)}"
            color = ERROR
        
        await interaction.response.send_message(
            embed=hero_embed("Coin Flip", "Flipping... 🪙", desc, color=color, user=interaction.user)
        )

    @games.command(name="slots", description="🎰 Play the slots machine")
    @app_commands.describe(amount="Amount to bet")
    async def game_slots(
        self,
        interaction: discord.Interaction,
        amount: app_commands.Range[int, 1, 10_000_000],
    ) -> None:
        assert interaction.guild
        if not await self._need_econ(interaction):
            return
        
        cfg = await self.bot.db.get_economy_config(interaction.guild.id)
        w = await self.bot.db.get_wallet(interaction.guild.id, interaction.user.id)
        bal = int(w.get("balance") or 0)
        
        if bal < amount:
            await interaction.response.send_message(
                embed=err_embed("Insufficient Funds", f"You only have {self._fmt_money(cfg, bal)}."),
                ephemeral=True,
            )
            return
        
        symbols = ["🍎", "🍊", "🍋"]
        rolls = [random.choice(symbols) for _ in range(3)]
        
        await self.bot.db.add_balance(interaction.guild.id, interaction.user.id, -amount)
        
        if rolls[0] == rolls[1] == rolls[2]:
            # Jackpot
            winnings = amount * 10
            await self.bot.db.add_balance(interaction.guild.id, interaction.user.id, amount + winnings)
            result = f"🎉 JACKPOT! Won {self._fmt_money(cfg, winnings)}!"
            color = SUCCESS
        elif rolls[0] == rolls[1] or rolls[1] == rolls[2]:
            # Small win
            winnings = amount * 2
            await self.bot.db.add_balance(interaction.guild.id, interaction.user.id, winnings)
            result = f"✨ Match! Won {self._fmt_money(cfg, winnings)}!"
            color = SUCCESS
        else:
            result = f"😢 No match. You lost {self._fmt_money(cfg, amount)}."
            color = ERROR
        
        await interaction.response.send_message(
            embed=hero_embed("Slots 🎰", f"{rolls[0]} {rolls[1]} {rolls[2]}", result, color=color, user=interaction.user)
        )

    @games.command(name="dice", description="🎲 Roll the dice (6-36x multiplier)")
    @app_commands.describe(amount="Amount to bet")
    async def game_dice(
        self,
        interaction: discord.Interaction,
        amount: app_commands.Range[int, 1, 10_000_000],
    ) -> None:
        assert interaction.guild
        if not await self._need_econ(interaction):
            return
        
        cfg = await self.bot.db.get_economy_config(interaction.guild.id)
        w = await self.bot.db.get_wallet(interaction.guild.id, interaction.user.id)
        bal = int(w.get("balance") or 0)
        
        if bal < amount:
            await interaction.response.send_message(
                embed=err_embed("Insufficient Funds", f"You only have {self._fmt_money(cfg, bal)}."),
                ephemeral=True,
            )
            return
        
        roll = random.randint(1, 6)
        
        await self.bot.db.add_balance(interaction.guild.id, interaction.user.id, -amount)
        
        winnings = amount * roll
        await self.bot.db.add_balance(interaction.guild.id, interaction.user.id, winnings)
        
        await interaction.response.send_message(
            embed=hero_embed("Dice Roll", f"You rolled a **{roll}** 🎲", f"Won {self._fmt_money(cfg, winnings)}!", color=SUCCESS, user=interaction.user)
        )


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(EconomyCog(bot))  # type: ignore[arg-type]
