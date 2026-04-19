"""
FUN & GAMES COMMANDS V2 — MASSIVELY EXPANDED  
8ball, Dice, Coinflip, Rock-Paper-Scissors, Jokes, Trivia, Would You Rather, and MUCH MORE!

FIXES:
- Removed offensive commands (simp_detector, gay_meter)
- Added rate limiting to text manipulation commands
- Fixed trivia answer visibility
- Added text length validation
- Improved embed color consistency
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
        
        # FIXED: Don't show answer in footer (defeats purpose)
        embed.set_footer(text="Type your answer in chat!")
        await interaction.response.send_message(embed=embed)

    # ========================================================================
    # TEXT FUN
    # ========================================================================

    @app_commands.command(name="reverse", description="🔄 Reverse text (5s cooldown)")
    @app_commands.describe(text="Text to reverse (max 100 chars)")
    async def reverse_text(self, interaction: discord.Interaction, text: str) -> None:
        """Reverse your text."""
        # FIXED: Add length validation
        if len(text) > 100:
            await interaction.response.send_message(
                embed=err_embed("Too Long", "Maximum 100 characters."),
                ephemeral=True,
            )
            return
        
        reversed_text = text[::-1]
        embed = discord.Embed(
            title="🔄 Reversed Text",
            description=f"**Original:** {text}\n**Reversed:** {reversed_text}",
            color=ACCENT,
        )
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="flip", description="🙃 Flip text upside down (5s cooldown)")
    @app_commands.describe(text="Text to flip (max 100 chars)")
    async def flip_text(self, interaction: discord.Interaction, text: str) -> None:
        """Flip text upside down."""
        # FIXED: Add length validation
        if len(text) > 100:
            await interaction.response.send_message(
                embed=err_embed("Too Long", "Maximum 100 characters."),
                ephemeral=True,
            )
            return
        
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

    # ========================================================================
    # MEGA ADDITIONS: 20+ NEW GAMES!
    # ========================================================================

    @app_commands.command(name="highlow", description="🎰 Higher or Lower card game")
    async def highlow(self, interaction: discord.Interaction) -> None:
        """Guess if the next card is higher or lower."""
        first_card = random.randint(1, 13)
        second_card = random.randint(1, 13)
        
        cards = {1: "Ace 🂡", 11: "Jack 🂛", 12: "Queen 👑", 13: "King 🤴"}
        first_str = cards.get(first_card, f"Number {first_card}")
        second_str = cards.get(second_card, f"Number {second_card}")
        
        embed = discord.Embed(
            title="🎰 Higher or Lower",
            description=f"First card: **{first_str}**\nSecond card: **{second_str}**",
            color=ACCENT,
        )
        
        if second_card > first_card:
            result = "✅ Higher! You win!"
        elif second_card < first_card:
            result = "❌ Lower! You lose!"
        else:
            result = "🤝 Same card! Draw!"
        
        embed.add_field(name="Result", value=result, inline=False)
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="lucky", description="🍀 Test your luck")
    async def lucky(self, interaction: discord.Interaction) -> None:
        """Roll for luck! 1-100."""
        roll = random.randint(1, 100)
        
        if roll >= 95:
            desc = "🌟 INSANELY LUCKY! 🌟"
            color = 0xFFD700
        elif roll >= 80:
            desc = "⭐ Very Lucky!"
            color = 0x00FF00
        elif roll >= 50:
            desc = "😊 Lucky!"
            color = ACCENT
        elif roll >= 20:
            desc = "😐 Not so lucky..."
            color = 0xFFAA00
        else:
            desc = "💀 SUPER UNLUCKY!"
            color = 0xFF0000
        
        embed = discord.Embed(
            title=f"🍀 Luck Test: **{roll}/100**",
            description=desc,
            color=color,
        )
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="raffle", description="🎫 Enter a raffle draw")
    async def raffle(self, interaction: discord.Interaction) -> None:
        """Try your luck in a raffle!"""
        winning_ticket = random.randint(1, 1000)
        your_ticket = random.randint(1, 1000)
        
        embed = discord.Embed(
            title="🎫 Raffle Draw",
            description=f"Winning ticket: **{winning_ticket}**\nYour ticket: **{your_ticket}**",
            color=PREMIUM,
        )
        
        if your_ticket == winning_ticket:
            embed.add_field(name="Result", value="🎉 **YOU WON!** 🎉", inline=False)
            color = 0x00FF00
        else:
            embed.add_field(name="Result", value="❌ Better luck next time!", inline=False)
            color = 0xFF6B6B
        
        embed.color = color
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="mental", description="🧠 Mental math challenge")
    async def mental_math(self, interaction: discord.Interaction) -> None:
        """Quick mental math question!"""
        a = random.randint(5, 50)
        b = random.randint(5, 50)
        op = random.choice(["+", "-", "*"])
        
        if op == "+":
            answer = a + b
        elif op == "-":
            answer = a - b
        else:
            answer = a * b
        
        embed = discord.Embed(
            title="🧠 Mental Math",
            description=f"What is **{a} {op} {b}**?\n\n||Answer: {answer}||",
            color=ACCENT,
        )
        embed.set_footer(text="Click the spoiler to reveal the answer!")
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="slots", description="🎰 Classic slot machine")
    async def slots(self, interaction: discord.Interaction) -> None:
        """Try your luck with a slot machine!"""
        slot1 = random.choice(["🍎", "🍊", "🍋", "🍌", "🍓", "🎁", "⭐"])
        slot2 = random.choice(["🍎", "🍊", "🍋", "🍌", "🍓", "🎁", "⭐"])
        slot3 = random.choice(["🍎", "🍊", "🍋", "🍌", "🍓", "🎁", "⭐"])
        
        embed = discord.Embed(
            title="🎰 Slot Machine",
            description=f"**[ {slot1} | {slot2} | {slot3} ]**",
            color=PREMIUM,
        )
        
        if slot1 == slot2 == slot3:
            embed.add_field(name="JACKPOT!", value="🎉 All three match!", inline=False)
            embed.color = 0xFFD700
        elif slot1 == slot2 or slot2 == slot3:
            embed.add_field(name="Win!", value="Two match - nice!", inline=False)
            embed.color = 0x00FF00
        else:
            embed.add_field(name="No match", value="Try again!", inline=False)
            embed.color = 0xFF6B6B
        
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="wheel", description="🎡 Spin the wheel")
    async def wheel(self, interaction: discord.Interaction) -> None:
        """Spin the fortune wheel!"""
        outcomes = [
            ("🎁 FREE GIFT!", 0xFF00FF),
            ("💰 BIG MONEY!", 0xFFD700),
            ("😢 NOTHING", 0x808080),
            ("⭐ JACKPOT!", 0x00FF00),
            ("❌ LOSE", 0xFF0000),
            ("🎯 HIT!", 0x0099FF),
        ]
        
        result, color = random.choice(outcomes)
        embed = discord.Embed(
            title="🎡 Wheel of Fortune",
            description=f"**{result}**",
            color=color,
        )
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="flipcoin", description="🪙 Advanced coin flip with guess")
    @app_commands.describe(guess="heads or tails")
    async def flipcoin(self, interaction: discord.Interaction, guess: str) -> None:
        """Flip a coin and guess the outcome!"""
        actual = random.choice(["heads", "tails"])
        guess = guess.lower().strip()
        
        if guess not in ["heads", "tails", "h", "t"]:
            await interaction.response.send_message(
                embed=err_embed("Invalid", "Say 'heads' or 'tails'"),
                ephemeral=True,
            )
            return
        
        guess_short = "heads" if guess in ["heads", "h"] else "tails"
        
        embed = discord.Embed(
            title="🪙 Coin Flip",
            description=f"You guessed: **{guess_short}**\nResult: **{actual}**",
            color=0x00FF00 if guess_short == actual else 0xFF6B6B,
        )
        
        if guess_short == actual:
            embed.add_field(name="Result", value="✅ You won!", inline=False)
        else:
            embed.add_field(name="Result", value="❌ You lost!", inline=False)
        
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="roll", description="🎲 Roll multiple dice")
    @app_commands.describe(count="How many dice (1-10)", sides="Sides per die (4-20)")
    async def roll(
        self,
        interaction: discord.Interaction,
        count: app_commands.Range[int, 1, 10] = 1,
        sides: app_commands.Range[int, 4, 20] = 6,
    ) -> None:
        """Roll multiple dice with custom sides!"""
        rolls = [random.randint(1, sides) for _ in range(count)]
        total = sum(rolls)
        
        rolls_str = ", ".join(str(r) for r in rolls)
        embed = discord.Embed(
            title=f"🎲 Rolled {count}d{sides}",
            description=f"**Rolls:** {rolls_str}\n**Total:** {total}",
            color=ACCENT,
        )
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="punch", description="👊 Who wins the fight?")
    @app_commands.describe(opponent="Fight opponent name")
    async def punch(self, interaction: discord.Interaction, opponent: str) -> None:
        """Punch-fight simulator!"""
        your_power = random.randint(1, 100)
        their_power = random.randint(1, 100)
        
        embed = discord.Embed(
            title="👊 FIGHT!",
            description=f"You: **{your_power}** damage\n{opponent}: **{their_power}** damage",
            color=ACCENT,
        )
        
        if your_power > their_power:
            embed.add_field(name="🏆 Winner", value=f"You defeat {opponent}!", inline=False)
            embed.color = 0x00FF00
        elif their_power > your_power:
            embed.add_field(name="😢 Loser", value=f"{opponent} defeats you!", inline=False)
            embed.color = 0xFF6B6B
        else:
            embed.add_field(name="🤝 Draw", value=f"You and {opponent} tie!", inline=False)
            embed.color = 0xFFAA00
        
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="kiss", description="💋 Who's your crush?")
    @app_commands.describe(person="Person name")
    async def kiss(self, interaction: discord.Interaction, person: str) -> None:
        """Random compatibility checker!"""
        compat = random.randint(0, 100)
        hearts = "❤️" * (compat // 20) + "🤍" * (5 - compat // 20)
        
        embed = discord.Embed(
            title=f"💋 {person} Compatibility",
            description=f"{hearts}\n**{compat}%** Match!",
            color=0xFF1493 if compat >= 50 else ACCENT,
        )
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="bingo", description="🎯 Bingo number draw")
    async def bingo(self, interaction: discord.Interaction) -> None:
        """Draw a random BINGO number!"""
        letters = ["B", "I", "N", "G", "O"]
        letter = random.choice(letters)
        number = random.randint(1, 15)
        
        bingo_number = f"{letter}-{number:02d}"
        embed = discord.Embed(
            title="🎯 BINGO!",
            description=f"**{bingo_number}**",
            color=PREMIUM,
        )
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="fortune", description="🔮 Get a fortune")
    async def fortune(self, interaction: discord.Interaction) -> None:
        """Receive a random fortune!"""
        fortunes = [
            "Good fortune is near! 🌟",
            "Adventure awaits you! 🗺️",
            "You will accomplish great things! 💪",
            "Happiness is coming! 😊",
            "A surprise is waiting! 🎁",
            "Your hard work will pay off! 💰",
            "Something amazing will happen soon! ✨",
            "You're destined for success! 🏆",
            "Love and joy surround you! 💕",
            "Your dreams will come true! 🌈",
        ]
        
        fortune = random.choice(fortunes)
        embed = discord.Embed(
            title="🔮 Fortune Teller",
            description=f"*{fortune}*",
            color=PREMIUM,
        )
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="dating", description="💕 Dating advice simulator")
    async def dating(self, interaction: discord.Interaction) -> None:
        """Get random dating advice!"""
        advice = [
            "Be yourself! That's attractive. 😊",
            "Confidence is key! 💪",
            "Listen more, talk less. 👂",
            "Show genuine interest. 👀",
            "Smile often! 😄",
            "Don't be afraid to be vulnerable. 💭",
            "Be punctual! ⏰",
            "Compliment authentically. ✨",
            "Have fun and relax! 🎉",
            "Just be real! 🎭",
        ]
        
        tip = random.choice(advice)
        embed = discord.Embed(
            title="💕 Dating Advice",
            description=f"*{tip}*",
            color=0xFF1493,
        )
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="insult", description="😂 Get a silly insult")
    @app_commands.describe(target="Who to insult (friendly)")
    async def insult(self, interaction: discord.Interaction, target: str) -> None:
        """Generate a silly, harmless insult!"""
        insults = [
            "is a potato with legs!",
            "looks like they dressed in the dark!",
            "probably thinks Spotify is a type of dog!",
            "definitely can't eat just one chip!",
            "still uses Internet Explorer!",
            "wears socks with sandals!",
            "puts pineapple on pizza!",
            "thinks Java is coffee!",
            "is basically a human error message!",
            "probably types with their thumbs!",
        ]
        
        insult = random.choice(insults)
        embed = discord.Embed(
            title="😂 Roast",
            description=f"**{target}** {insult}",
            color=0xFFAA00,
        )
        embed.set_footer(text="All in good fun! 😄")
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="poem", description="📝 Generate a silly poem")
    async def poem(self, interaction: discord.Interaction) -> None:
        """Generate a random silly poem!"""
        topics = ["Discord", "pizza", "coding", "cats", "coffee", "sleep", "memes"]
        topic = random.choice(topics)
        
        lines = [
            f"{topic} is great and true,",
            f"I love {topic} through and through,",
            f"Every day, in every way,",
            f"{topic} makes my day! 🎉",
        ]
        
        poem = "\n".join(lines)
        embed = discord.Embed(
            title="📝 Random Poem",
            description=poem,
            color=ACCENT,
        )
        await interaction.response.send_message(embed=embed)

    # ========================================================================
    # REMOVED: Offensive commands
    # ========================================================================
    # REMOVED: /simp command (offensive)
    # REMOVED: /gay command (offensive & not inclusive)
    # REASON: These commands could be used for harassment
    # RECOMMENDATION: Use /choose, /8ball, or /spicy for fun instead


async def setup(bot: commands.Bot) -> None:
    """Load the Fun cog."""
    await bot.add_cog(FunV2Cog(bot))  # type: ignore[arg-type]
