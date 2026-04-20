"""Check imports one by one"""
import sys

cogs = [
    "bot.cogs.listeners",
    "bot.cogs.settings",
    "bot.cogs.economy_v4",
    "bot.cogs.leveling_v2",
    "bot.cogs.utilities",
    "bot.cogs.fun_v2",
    "bot.cogs.games",
    "bot.cogs.welcome",
    "bot.cogs.tickets",
    "bot.cogs.logs",
    "bot.cogs.security",
    "bot.cogs.confession",
    "bot.cogs.engagement",
    "bot.cogs.polls",
    "bot.cogs.tempvoice",
]

for cog in cogs:
    try:
        __import__(cog)
        print(f"✓ {cog.split('.')[-1]}")
    except Exception as e:
        print(f"✗ {cog.split('.')[-1]}")
        print(f"  {type(e).__name__}: {e}")
        sys.exit(1)

print("\n✓ All imports OK!")
