"""Quick validation without full sync"""
import sys
import importlib

cogs_to_check = [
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
]

print("Checking imports...")
failed = []
for cog in cogs_to_check:
    try:
        importlib.import_module(cog)
        print(f"✓ {cog}")
    except Exception as e:
        print(f"✗ {cog}: {e}")
        failed.append(cog)

if failed:
    print(f"\n{len(failed)} cogs failed to import!")
    sys.exit(1)
else:
    print(f"\n✓ All {len(cogs_to_check)} cogs import successfully!")
    sys.exit(0)
