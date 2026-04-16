"""
FUN & GAMES COMMANDS V2 — MASSIVELY EXPANDED
8ball, Dice, Coinflip, Rock-Paper-Scissors, Jokes, Trivia, Would You Rather, and MUCH MORE!
"""

from __future__ import annotations

import random
from typing import TYPE_CHECKING

import discord
from discord import app_commands
from discord.ext import commands

from bot.embeds import ACCENT, MIDNIGHT, PREMIUM, ok_embed, err_embed, SUCCESS

if TYPE_CHECKING:
    from bot.core import NotaBot

# ============================================================================
# FUN & GAMES COG
# ============================================================================

class FunV2Cog(commands.Cog):
    """Fun and games commands - expanded edition"""
    
    def __init__(self, bot: NotaBot) -> None:
        self.bot = bot

    # ========================================================================
    # MAGIC 8-BALL
    # ========================================================================

    @app_commands.command(name="8ball", description="🔮 Ask the magic 8-ball")
    @app_commands.describe(question="Your yes/no question")
    async def eight_ball(self, interaction: discord.Interaction, question: str) -> None:
        """Ask the magic 8-ball for wisdom."""
        responses = [
            # Positive (6)
            "Yes, definitely! ✅", "Absolutely! ✅", "For sure! ✅",
            "Very likely! ✅", "Count on it! ✅", "Definitely yes! ✅",
            # Neutral (5)
            "Maybe... 🤔", "Ask again later 🤔", "Uncertain... 🤔",
            "Don't count on it 🤔", "Signs point to maybe 🤔",
            # Negative (6)
            "No, definitely not... ❌", "Not a chance... ❌", "Don't bet on it... ❌",
            "Absolutely not... ❌", "Very unlikely... ❌", "Nope! ❌",
        ]
        
        answer = random.choice(responses)
        embed = discord.Embed(
            title="🔮 Magic 8-Ball",
            description=f"**Q:** {question}\n\n**A:** {answer}",
            color=PREMIUM,
        )
        await interaction.response.send_message(embed=embed)

    # ========================================================================
    # COIN & DICE
    # ========================================================================

    @app_commands.command(name="coinflip", description="🪙 Flip a coin")
    async def coinflip(self, interaction: discord.Interaction) -> None:
        """Flip a coin and get heads or tails."""
        result = random.choice(["Heads 👑", "Tails 🪙"])
        embed = discord.Embed(
            title="🪙 Coin Flip",
            description=f"**Result:** {result}",
            color=0xF0B232,
        )
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="dice", description="🎲 Roll a d6")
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

    @app_commands.command(name="d20", description="🎲 Roll a d20 (DND style)")
    async def d20(self, interaction: discord.Interaction) -> None:
        """Roll a 20-sided dice (DND style)."""
        roll = random.randint(1, 20)
        if roll == 20:
            desc = f"**🎉 NATURAL 20! CRITICAL HIT!**"
            color = 0x00FF00
        elif roll == 1:
            desc = f"**😭 NATURAL 1! CRITICAL FAIL!**"
            color = 0xFF0000
        else:
            desc = f"**You rolled: {roll}**"
            color = ACCENT
        
        embed = discord.Embed(title="🎲 D20 Roll", description=desc, color=color)
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="random", description="🎰 Generate a random number")
    @app_commands.describe(min="Minimum (default: 1)", max="Maximum (default: 100)")
    async def random_number(self, interaction: discord.Interaction, min: int = 1, max: int = 100) -> None:
        """Generate a random number between min and max."""
        if min > max:
            min, max = max, min
        
        number = random.randint(min, max)
        embed = discord.Embed(
            title="🎰 Random Number",
            description=f"**Between {min} and {max}:** `{number}`",
            color=0x5865F2,
        )
        await interaction.response.send_message(embed=embed)

    # ========================================================================
    # ROCK PAPER SCISSORS
    # ========================================================================

    @app_commands.command(name="rps", description="✌️ Rock Paper Scissors")
    @app_commands.describe(choice="Your choice: rock, paper, or scissors")
    async def rock_paper_scissors(self, interaction: discord.Interaction, choice: str) -> None:
        """Play rock paper scissors with the bot."""
        choices = ["rock", "paper", "scissors"]
        user_choice = choice.lower()
        
        if user_choice not in choices:
            await interaction.response.send_message(
                embed=err_embed("Invalid", "Choose: rock, paper, or scissors"),
                ephemeral=True,
            )
            return
        
        bot_choice = random.choice(choices)
        
        # Determine winner
        if user_choice == bot_choice:
            result = "Draw! 🤝"
            color = 0xFFFF00
        elif (user_choice == "rock" and bot_choice == "scissors") or \
             (user_choice == "paper" and bot_choice == "rock") or \
             (user_choice == "scissors" and bot_choice == "paper"):
            result = "🎉 You win!"
            color = 0x00FF00
        else:
            result = "😭 You lose!"
            color = 0xFF0000
        
        embed = discord.Embed(title="✌️ Rock Paper Scissors", color=color)
        embed.add_field(name="Your choice", value=user_choice.capitalize(), inline=True)
        embed.add_field(name="Bot's choice", value=bot_choice.capitalize(), inline=True)
        embed.add_field(name="Result", value=result, inline=False)
        
        await interaction.response.send_message(embed=embed)

    # ========================================================================
    # JOKES
    # ========================================================================

    @app_commands.command(name="joke", description="😄 Get a random joke")
    async def joke(self, interaction: discord.Interaction) -> None:
        """Tell a (hopefully) funny joke."""
        jokes = [
            ("Why don't scientists trust atoms?", "Because they make up everything!"),
            ("Why did the scarecrow win an award?", "He was outstanding in his field!"),
            ("What do you call fake spaghetti?", "An impasta!"),
            ("Why don't eggs tell jokes?", "They'd crack each other up!"),
            ("What do you call a fish wearing a bowtie?", "Sofishticated!"),
            ("Why did the coffee file a police report?", "It got mugged!"),
            ("What's the best thing about Switzerland?", "I don't know, but their flag is a big plus!"),
            ("Why did the math book look sad?", "Because it had too many problems!"),
            ("How do you organize a space party?", "You planet!"),
            ("Why don't skeletons fight each other?", "They don't have the guts!"),
            ("What did the ocean say to the beach?", "Nothing, it just waved!"),
            ("Why did the cookie go to the doctor?", "Because it felt crumbly!"),
            ("What do you call a sleeping bull?", "A dozer!"),
            ("Why don't eggs tell jokes?", "They'd crack each other up!"),
            ("What did one wall say to the other wall?", "I'll meet you at the corner!"),
        ]
        
        question, answer = random.choice(jokes)
        embed = discord.Embed(
            title="😄 Joke Time!",
            description=f"**Q:** {question}\n**A:** {answer}",
            color=PREMIUM,
        )
        await interaction.response.send_message(embed=embed)

    # ========================================================================
    # WOULD YOU RATHER
    # ========================================================================

    @app_commands.command(name="wyr", description="🤔 Would you rather...")
    async def would_you_rather(self, interaction: discord.Interaction) -> None:
        """Get a random would you rather question."""
        questions = [
            ("Fly or be invisible?", "🦅"),
            ("Have the ability to fly or be able to breathe underwater?", "🌊"),
            ("Go to space or to the ocean?", "🚀"),
            ("Have a pet dragon or a pet phoenix?", "🐉"),
            ("Travel to the past or the future?", "⏰"),
            ("Have super speed or super strength?", "💪"),
            ("Never have to sleep or never have to eat?", "😴"),
            ("Be able to talk to animals or speak all languages?", "🗣️"),
            ("Always tell the truth or always get away with lies?", "🤥"),
            ("Live in a castle or a spaceship?", "🏰"),
        ]
        
        question, emoji = random.choice(questions)
        embed = discord.Embed(
            title=f"{emoji} Would You Rather...",
            description=question,
            color=ACCENT,
        )
        embed.set_footer(text="React to choose your answer in chat!")
        await interaction.response.send_message(embed=embed)

    # ========================================================================
    # TRIVIA (SIMPLE)
    # ========================================================================

    @app_commands.command(name="trivia", description="🧠 Quick trivia question")
    async def trivia(self, interaction: discord.Interaction) -> None:
        """Get a quick trivia question."""
        questions = [
            {
                "question": "What is the capital of France?",
                "options": ["Paris", "Lyon", "Marseille", "Nice"],
                "answer": "Paris",
            },
            {
                "question": "What is the largest planet in our solar system?",
                "options": ["Saturn", "Jupiter", "Neptune", "Uranus"],
                "answer": "Jupiter",
            },
            {
                "question": "What is the highest mountain in the world?",
                "options": ["Mount Everest", "Mount Kilimanjaro", "Mount Denali", "Mount Elbrus"],
                "answer": "Mount Everest",
            },
            {
                "question": "What is the capital of Japan?",
                "options": ["Tokyo", "Kyoto", "Osaka", "Nagoya"],
                "answer": "Tokyo",
            },
            {
                "question": "What is the smallest country in the world?",
                "options": ["Monaco", "Vatican City", "San Marino", "Liechtenstein"],
                "answer": "Vatican City",
            },
            {
                "question": "What year did World War 2 end?",
                "options": ["1943", "1944", "1945", "1946"],
                "answer": "1945",
            },
            {
                "question": "How many bones are in the human body?",
                "options": ["186", "206", "226", "246"],
                "answer": "206",
            },
            {
                "question": "What is the chemical symbol for gold?",
                "options": ["Gd", "Go", "Au", "Ag"],
                "answer": "Au",
            },
        ]
        
        q = random.choice(questions)
        opts = q["options"].copy()
        random.shuffle(opts)
        
        embed = discord.Embed(
            title="🧠 Trivia Question",
            description=q["question"],
            color=ACCENT,
        )
        
        for i, opt in enumerate(opts, 1):
            embed.add_field(name=f"Option {i}", value=opt, inline=False)
        
        embed.set_footer(text=f"The answer is: {q['answer']} (shown for testing)")
        await interaction.response.send_message(embed=embed)

    # ========================================================================
    # TEXT FUN
    # ========================================================================

    @app_commands.command(name="reverse", description="🔄 Reverse text")
    @app_commands.describe(text="Text to reverse")
    async def reverse_text(self, interaction: discord.Interaction, text: str) -> None:
        """Reverse your text."""
        reversed_text = text[::-1]
        embed = discord.Embed(
            title="🔄 Reversed Text",
            description=f"**Original:** {text}\n**Reversed:** {reversed_text}",
            color=ACCENT,
        )
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="flip", description="🙃 Flip text upside down")
    @app_commands.describe(text="Text to flip")
    async def flip_text(self, interaction: discord.Interaction, text: str) -> None:
        """Flip text upside down."""
        flip_map = {
            'a': 'ɐ', 'b': 'q', 'c': 'ɔ', 'd': 'p', 'e': 'ǝ', 'f': 'ɟ', 'g': 'ƃ', 'h': 'ɥ',
            'i': 'ᴉ', 'j': 'ɾ', 'k': 'ʞ', 'l': 'l', 'm': 'ɯ', 'n': 'u', 'o': 'o', 'p': 'd',
            'q': 'b', 'r': 'ɹ', 's': 's', 't': 'ʇ', 'u': 'n', 'v': 'ʌ', 'w': 'ʍ', 'x': 'x',
            'y': 'ʎ', 'z': 'z', '0': '0', '1': 'Ɩ', '2': 'ᄅ', '3': 'Ɛ', '4': 'ㄣ', '5': 'ϛ',
            '6': '9', '7': 'ㄥ', '8': '8', '9': '6', '.': '˙', ',': '\'', '?': '¿', '!': '¡',
        }
        
        flipped = ''.join(flip_map.get(c.lower(), c) for c in reversed(text))
        embed = discord.Embed(
            title="🙃 Flipped Text",
            description=f"**Original:** {text}\n**Flipped:** {flipped}",
            color=ACCENT,
        )
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="choose", description="🎯 Choose between options")
    @app_commands.describe(options="Options separated by commas (e.g., pizza, burger, tacos)")
    async def choose(self, interaction: discord.Interaction, options: str) -> None:
        """Let the bot choose between your options."""
        choices = [x.strip() for x in options.split(",") if x.strip()]
        
        if len(choices) < 2:
            await interaction.response.send_message(
                embed=err_embed("Invalid", "Please provide at least 2 options separated by commas"),
                ephemeral=True,
            )
            return
        
        chosen = random.choice(choices)
        embed = discord.Embed(
            title="🎯 I Choose...",
            description=f"**{chosen}** ✨",
            color=PREMIUM,
        )
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="spicy", description="🌶️ Rate spiciness")
    @app_commands.describe(thing="What to rate")
    async def spicy(self, interaction: discord.Interaction, thing: str) -> None:
        """Rate the spiciness of something."""
        rating = random.randint(0, 10)
        peppers = "🌶️" * rating + "⬜" * (10 - rating)
        embed = discord.Embed(
            title="🌶️ Spiciness Rating",
            description=f"**{thing}** spiciness:\n{peppers}\n**{rating}/10**",
            color=0xFF6B00 if rating >= 7 else 0xFFAA00 if rating >= 4 else 0xFFFF00,
        )
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="simp", description="Simp detector")
    @app_commands.describe(member="Who to check")
    async def simp_detector(self, interaction: discord.Interaction, member: discord.Member) -> None:
        """Detect simp levels (completely random)."""
        simp_level = random.randint(0, 100)
        username = member.name
        
        if simp_level >= 80:
            description = f"🚨 {username} is **EXTREMELY SIMPING!** 🚨"
        elif simp_level >= 60:
            description = f"⚠️ {username} is heavily simping"
        elif simp_level >= 40:
            description = f"😏 {username} is moderately simping"
        elif simp_level >= 20:
            description = f"✨ {username} is lightly simping"
        else:
            description = f"✅ {username} is not simping at all!"
        
        embed = discord.Embed(
            title="💔 SIMP DETECTOR 💔",
            description=f"{description}\n\n**Simp Level:** {'█' * (simp_level // 10)}{'░' * (10 - simp_level // 10)} {simp_level}%",
            color=0xFF69B4,
        )
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="gay", description="🏳️‍🌈 Check gay level")
    @app_commands.describe(member="Member to check")
    async def gay_meter(self, interaction: discord.Interaction, member: discord.Member) -> None:
        """Check someone's 'gay level' (completely random & for fun)."""
        level = random.randint(0, 100)
        username = member.name
        
        bar = "🌈" * (level // 10) + "⬜" * (10 - level // 10)
        embed = discord.Embed(
            title="🏳️‍🌈 Gay Meter 🏳️‍🌈",
            description=f"**{username}'s Pride Level:**\n{bar}\n{level}%",
            color=0xFF6B9D,
        )
        await interaction.response.send_message(embed=embed)


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(FunV2Cog(bot))  # type: ignore[arg-type]
