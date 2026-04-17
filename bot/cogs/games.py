"""Mini-games: roulette, coinflip, trivia (pick), simplified blackjack."""

from __future__ import annotations

import random
import time
from typing import TYPE_CHECKING

import discord
from discord import app_commands
from discord.ext import commands

from bot.embeds import hero_embed, panel_embed
from bot.modules_util import require_module_embed

if TYPE_CHECKING:
    from bot.core import NotaBot

TRIVIA = [
    ("Capital of France?", ["London", "Paris", "Berlin", "Madrid"], 1),
    ("2 + 2 = ?", ["3", "4", "5", "22"], 1),
    ("Python is a…", ["Snake species", "Programming language", "CPU", "OS"], 1),
]


def _card() -> int:
    return random.randint(1, 11)


class GamesCog(commands.Cog):
    def __init__(self, bot: NotaBot) -> None:
        self.bot = bot
        self._trivia_pending: dict[int, tuple[int, int, float]] = {}

    game = app_commands.Group(name="game", description="Fun mini-games")

    async def _fun(self, interaction: discord.Interaction) -> bool:
        assert interaction.guild
        emb = await require_module_embed(self.bot.db, interaction.guild.id, "fun")
        if emb:
            await interaction.response.send_message(embed=emb, ephemeral=True)
            return False
        return True

    @game.command(name="roulette", description="Bet red, black, or green (optional wager)")
    @app_commands.describe(bet="red | black | green", wager="Use economy coins", amount="Amount")
    async def game_roulette(
        self,
        interaction: discord.Interaction,
        bet: str,
        wager: bool = False,
        amount: int = 0,
    ) -> None:
        if not await self._fun(interaction):
            return
        b = bet.lower().strip()
        if b not in ("red", "black", "green"):
            await interaction.response.send_message("Use **red**, **black**, or **green**.", ephemeral=True)
            return
        n = random.randint(0, 36)
        color = "green" if n == 0 else ("red" if n % 2 == 1 else "black")
        win = b == color
        mult = 14 if b == "green" and win else (2 if win else 0)
        payout_txt = ""
        if wager and amount > 0 and interaction.guild:
            bal = int((await self.bot.db.get_wallet(interaction.guild.id, interaction.user.id)).get("balance") or 0)
            if bal < amount:
                await interaction.response.send_message("Not enough coins.", ephemeral=True)
                return
            if win:
                gain = amount * mult
                await self.bot.db.add_balance(interaction.guild.id, interaction.user.id, gain - amount)
                payout_txt = f"\n**Payout:** {gain} coins"
            else:
                await self.bot.db.add_balance(interaction.guild.id, interaction.user.id, -amount)
                payout_txt = f"\n**Lost:** {amount} coins"
            await self.bot.db.bump_game_stat(interaction.guild.id, interaction.user.id, "roulette_plays", 1)
        await interaction.response.send_message(
            embed=hero_embed(
                "Roulette",
                f"**{n}** · {color}",
                f"Your bet: **{b}** → {'WIN' if win else 'LOSE'}{payout_txt}",
                color=0x57F287 if win else 0xED4245,
                user=interaction.user,
            )
        )

    @game.command(name="coinflip", description="Heads or tails")
    @app_commands.describe(guess="heads | tails")
    async def game_coin(self, interaction: discord.Interaction, guess: str) -> None:
        if not await self._fun(interaction):
            return
        g = guess.lower().strip()
        if g not in ("heads", "tails"):
            await interaction.response.send_message("**heads** or **tails**.", ephemeral=True)
            return
        side = random.choice(["heads", "tails"])
        win = g == side
        await interaction.response.send_message(
            embed=panel_embed(
                "Coin flip",
                f"**{side.upper()}** — you {'won' if win else 'lost'}.",
                color=0xF0B232 if win else 0x99AAB5,
            )
        )

    @game.command(name="trivia", description="Get a question — then use /game pick")
    async def game_trivia(self, interaction: discord.Interaction) -> None:
        if not await self._fun(interaction):
            return
        q, opts, correct = random.choice(TRIVIA)
        self._trivia_pending[interaction.user.id] = (
            interaction.guild.id if interaction.guild else 0,
            correct,
            time.monotonic(),
        )
        body = "\n".join(f"**{i+1}.** {o}" for i, o in enumerate(opts))
        await interaction.response.send_message(
            embed=panel_embed("Trivia", f"{q}\n\n{body}\n\n→ `/game pick` with **1–4**", color=0x5865F2),
            ephemeral=True,
        )

    @game.command(name="pick", description="Answer active trivia (1–4)")
    @app_commands.describe(choice="Option number")
    async def game_pick(
        self,
        interaction: discord.Interaction,
        choice: app_commands.Range[int, 1, 4],
    ) -> None:
        if not await self._fun(interaction):
            return
        pending = self._trivia_pending.get(interaction.user.id)
        if not pending or time.monotonic() - pending[2] > 120:
            # Clean up expired entry to prevent memory leak
            self._trivia_pending.pop(interaction.user.id, None)
            await interaction.response.send_message("No active trivia. Run `/game trivia`.", ephemeral=True)
            return
        gid, correct, _ = pending
        del self._trivia_pending[interaction.user.id]
        ok = (choice - 1) == correct
        if ok and interaction.guild:
            await self.bot.db.bump_game_stat(interaction.guild.id, interaction.user.id, "trivia_score", 1)
            await self.bot.db.add_balance(interaction.guild.id, interaction.user.id, 75)
            _, u = await self.bot.db.bump_achievement(
                interaction.guild.id, interaction.user.id, "trivia_master", 1, 50
            )
            if u:
                await self.bot.db.add_balance(interaction.guild.id, interaction.user.id, 300)
        await interaction.response.send_message(
            embed=panel_embed("Result", "Correct! +75 coins." if ok else "Wrong answer.", color=0x57F287 if ok else 0xED4245),
            ephemeral=True,
        )

    @game.command(name="blackjack", description="Quick hand vs dealer (dealer hits to 17)")
    async def game_blackjack(self, interaction: discord.Interaction) -> None:
        if not await self._fun(interaction):
            return
        ph, dh = _card() + _card(), _card() + _card()
        while dh < 17:
            dh += _card()
        win = ph <= 21 and (dh > 21 or ph > dh)
        if interaction.guild:
            if win:
                await self.bot.db.bump_game_stat(
                    interaction.guild.id, interaction.user.id, "blackjack_wins", 1
                )
            else:
                await self.bot.db.bump_game_stat(
                    interaction.guild.id, interaction.user.id, "blackjack_losses", 1
                )
        await interaction.response.send_message(
            embed=hero_embed(
                "Blackjack",
                f"You **{ph}** · Dealer **{dh}**",
                "**You win!**" if win else "**Dealer wins.**",
                color=0x57F287 if win else 0xED4245,
                user=interaction.user,
            )
        )

    @game.command(name="ttt", description="Quick match vs bot (symbolic)")
    async def game_ttt_quick(self, interaction: discord.Interaction) -> None:
        if not await self._fun(interaction):
            return
        outcome = random.choices(["win", "lose", "draw"], weights=[0.35, 0.35, 0.3])[0]
        if interaction.guild and outcome == "win":
            await self.bot.db.bump_game_stat(interaction.guild.id, interaction.user.id, "ttt_wins", 1)
        msg = {"win": "You win the line!", "lose": "Bot blocks you.", "draw": "Stalemate."}[outcome]
        await interaction.response.send_message(
            embed=panel_embed("Tic-tac-toe", msg, color=0x5865F2),
            ephemeral=True,
        )

    @game.command(name="leaderboard", description="Combined mini-game standings")
    async def game_lb(self, interaction: discord.Interaction) -> None:
        if not await self._fun(interaction):
            return
        assert interaction.guild
        rows = await self.bot.db.game_leaderboard(interaction.guild.id, 10)
        lines = []
        for i, r in enumerate(rows, 1):
            u = interaction.guild.get_member(r["user_id"])
            nm = u.display_name if u else r["user_id"]
            lines.append(
                f"`{i}.` {nm} · trivia **{r['trivia_score']}** · TTT **{r['ttt_wins']}** · BJ **{r['blackjack_wins']}**"
            )
        await interaction.response.send_message(
            embed=panel_embed("Game hall of fame", "\n".join(lines) or "—", color=0xEB459E),
            ephemeral=True,
        )


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(GamesCog(bot))  # type: ignore[arg-type]
