"""Fun & Games commands - 8ball, dice, coin, guess, trivia, etc."""

from __future__ import annotations

import random
from typing import TYPE_CHECKING

import discord
from discord import app_commands
from discord.ext import commands

from bot.embeds import ACCENT, MIDNIGHT, PREMIUM

if TYPE_CHECKING:
    from bot.core import NotaBot


class FunCog(commands.Cog):
    """Fun and games commands."""
    
    def __init__(self, bot: NotaBot) -> None:
        self.bot = bot

    # 8-BALL
    @app_commands.command(name="8ball", description="🔮 Ask the magic 8-ball a yes/no question")
    @app_commands.describe(question="Your yes/no question")
    async def eight_ball(self, interaction: discord.Interaction, question: str) -> None:
        """Ask the magic 8-ball for wisdom."""
        responses = [
            # Positive
            "Yes, definitely! ✅",
            "Absolutely! ✅",
            "For sure! ✅",
            "Very likely! ✅",
            "Count on it! ✅",
            # Neutral
            "Maybe... 🤔",
            "Ask again later 🤔",
            "Uncertain... 🤔",
            "Don't count on it 🤔",
            "Signs point to maybe 🤔",
            # Negative
            "No, definitely not... ❌",
            "Not a chance... ❌",
            "Don't bet on it... ❌",
            "Absolutely not... ❌",
            "Very unlikely... ❌",
        ]
        
        answer = random.choice(responses)
        embed = discord.Embed(
            title="🔮 Magic 8-Ball",
            description=f"**Q:** {question}\n\n**A:** {answer}",
            color=PREMIUM,
        )
        await interaction.response.send_message(embed=embed)

    # COIN FLIP
    @app_commands.command(name="coinflip", description="🪙 Flip a coin (Heads or Tails)")
    async def coinflip(self, interaction: discord.Interaction) -> None:
        """Flip a coin and get heads or tails."""
        result = random.choice(["Heads 👑", "Tails 🪙"])
        embed = discord.Embed(
            title="🪙 Coin Flip",
            description=f"**Result:** {result}",
            color=0xF0B232,
        )
        await interaction.response.send_message(embed=embed)

    # DICE ROLL
    @app_commands.command(name="dice", description="🎲 Roll a dice (1-6)")
    async def dice(self, interaction: discord.Interaction) -> None:
        """Roll a standard 6-sided dice."""
        roll = random.randint(1, 6)
        emojis = ["⚫", "⚪", "🔴", "🟢", "🟡", "🟣"]
        embed = discord.Embed(
            title="🎲 Dice Roll",
            description=f"**You rolled:** {emojis[roll-1]} **{roll}**",
            color=ACCENT,
        )
        await interaction.response.send_message(embed=embed)

    # RANDOM NUMBER
    @app_commands.command(name="random", description="🎰 Generate a random number")
    @app_commands.describe(
        min="Minimum number (default: 1)",
        max="Maximum number (default: 100)",
    )
    async def random_number(self, interaction: discord.Interaction, min: int = 1, max: int = 100) -> None:
        """Generate a random number between min and max."""
        if min > max:
            min, max = max, min
        
        number = random.randint(min, max)
        embed = discord.Embed(
            title="🎰 Random Number",
            description=f"**Random number between {min} and {max}:** `{number}`",
            color=0x5865F2,
        )
        await interaction.response.send_message(embed=embed)

    # CHOOSE / PICK
    @app_commands.command(name="choose", description="🤔 Pick a random option from your choices")
    @app_commands.describe(options="Options separated by | (e.g., pizza|burger|sushi)")
    async def choose(self, interaction: discord.Interaction, options: str) -> None:
        """Let the bot pick a random option for you."""
        choices = [o.strip() for o in options.split("|") if o.strip()]
        
        if len(choices) < 2:
            return await interaction.response.send_message(
                "❌ Please provide at least 2 options separated by |",
                ephemeral=True,
            )
        
        pick = random.choice(choices)
        embed = discord.Embed(
            title="🤔 I Choose...",
            description=f"**» {pick} «**",
            color=PREMIUM,
        )
        await interaction.response.send_message(embed=embed)

    # ROCK PAPER SCISSORS
    @app_commands.command(name="rps", description="✌️ Play Rock Paper Scissors with the bot")
    @app_commands.describe(choice="Your choice: rock, paper, or scissors")
    @app_commands.choices(
        choice=[
            app_commands.Choice(name="Rock", value="rock"),
            app_commands.Choice(name="Paper", value="paper"),
            app_commands.Choice(name="Scissors", value="scissors"),
        ]
    )
    async def rock_paper_scissors(self, interaction: discord.Interaction, choice: app_commands.Choice[str]) -> None:
        """Play Rock Paper Scissors."""
        user_choice = choice.value
        bot_choice = random.choice(["rock", "paper", "scissors"])
        
        # Determine winner
        if user_choice == bot_choice:
            result = "🤝 It's a tie!"
            color = 0xFEE75C
        elif (
            (user_choice == "rock" and bot_choice == "scissors") or
            (user_choice == "paper" and bot_choice == "rock") or
            (user_choice == "scissors" and bot_choice == "paper")
        ):
            result = "🎉 You win!"
            color = 0x57F287
        else:
            result = "😢 Bot wins!"
            color = 0xED4245
        
        embed = discord.Embed(
            title="✌️ Rock Paper Scissors",
            color=color,
        )
        embed.add_field(name="Your choice", value=user_choice.capitalize(), inline=True)
        embed.add_field(name="Bot's choice", value=bot_choice.capitalize(), inline=True)
        embed.add_field(name="Result", value=result, inline=False)
        
        await interaction.response.send_message(embed=embed)

    # JOKE
    @app_commands.command(name="joke", description="😄 Get a random joke")
    async def joke(self, interaction: discord.Interaction) -> None:
        """Tell you a (hopefully) funny joke."""
        jokes = [
            ("Why don't scientists trust atoms?", "Because they make up everything!"),
            ("Did you hear about the mathematician who's afraid of negative numbers?", "He'll stop at nothing to avoid them!"),
            ("Why did the scarecrow win an award?", "He was outstanding in his field!"),
            ("What do you call fake spaghetti?", "An impasta!"),
            ("Why don't eggs tell jokes?", "They'd crack each other up!"),
            ("What do you call a fish wearing a bowtie?", "Sœfish!"),
            ("Why did the coffee file a police report?", "It got mugged!"),
            ("What's the best thing about Switzerland?", "I don't know, but their flag is a big plus!"),
        ]
        
        question, answer = random.choice(jokes)
        embed = discord.Embed(
            title="😄 Joke Time!",
            description=f"**Q:** {question}\n**A:** {answer}",
            color=PREMIUM,
        )
        await interaction.response.send_message(embed=embed)

    # FLIP TEXT (upside down)
    @app_commands.command(name="flip", description="🙃 Flip your text upside down")
    @app_commands.describe(text="Text to flip")
    async def flip_text(self, interaction: discord.Interaction, text: str) -> None:
        """Flip text upside down."""
        flip_map = {
            'a': 'ɐ', 'b': 'q', 'c': 'ɔ', 'd': 'p', 'e': 'ǝ', 'f': 'ɟ', 'g': 'ƃ', 'h': 'ɥ',
            'i': 'ᴉ', 'j': 'ɾ', 'k': 'ʞ', 'l': 'l', 'm': 'ɯ', 'n': 'u', 'o': 'o', 'p': 'd',
            'q': 'b', 'r': 'ɹ', 's': 's', 't': 'ʇ', 'u': 'n', 'v': 'ʌ', 'w': 'ʍ', 'x': 'x',
            'y': 'ʎ', 'z': 'z',
        }
        
        flipped = ''.join(flip_map.get(c.lower(), c) for c in reversed(text))
        embed = discord.Embed(
            title="🙃 Flipped Text",
            description=f"**Original:** {text}\n**Flipped:** {flipped}",
            color=ACCENT,
        )
        await interaction.response.send_message(embed=embed)


async def setup(bot: commands.Bot) -> None:
    """Load the fun cog."""
    await bot.add_cog(FunCog(bot))
