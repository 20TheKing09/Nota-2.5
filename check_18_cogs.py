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
    "bot.cogs.events",
    "bot.cogs.autorole",
    "bot.cogs.modules_toggle",
]

for c in cogs:
    try:
        __import__(c)
        print(f"✓ {c.split('.')[-1]}")
    except Exception as e:
        print(f"✗ {c.split('.')[-1]}: {e}")
        break
