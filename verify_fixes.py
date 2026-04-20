#!/usr/bin/env python3
"""
NOTA BOT - FINAL STATUS VERIFICATION
Confirms all 3 fixes and optimization complete
"""

import asyncio
import sys
from pathlib import Path

async def verify_fixes():
    """Verify all critical fixes are in place"""
    print("=" * 60)
    print("NOTA BOT - FINAL VERIFICATION")
    print("=" * 60)
    
    bot_dir = Path(__file__).parent
    
    # ✅ Fix #1: Python 3.10 type hints
    print("\n[1] Checking Python 3.10 type hint fix...")
    economy_file = bot_dir / "bot/cogs/economy_v4.py"
    with open(economy_file) as f:
        content = f.read()
        if "from __future__ import annotations" in content:
            print("    ✅ Type hint fix applied")
        else:
            print("    ❌ Type hint fix MISSING!")
            return False
    
    # ✅ Fix #2: Duplicate /config command
    print("\n[2] Checking duplicate /config fix...")
    settings_file = bot_dir / "bot/cogs/settings.py"
    security_file = bot_dir / "bot/cogs/security.py"
    
    with open(settings_file) as f:
        settings_has_config = 'name="config"' in f.read()
    with open(security_file) as f:
        security_content = f.read()
        security_has_config_cmd = '@app_commands.command(name="config")' in security_content
    
    if settings_has_config and not security_has_config_cmd:
        print("    ✅ /config command merged successfully")
    else:
        print("    ❌ /config command merge incomplete!")
        return False
    
    # ✅ Fix #3: Command limit
    print("\n[3] Testing 15-cog configuration...")
    try:
        from bot.core import NotaBot
        
        bot = NotaBot()
        await bot.db.connect()
        
        cogs_to_load = [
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
        
        for cog in cogs_to_load:
            await bot.load_extension(cog)
        
        cmd_count = len(bot.tree._get_all_commands())
        
        if cmd_count <= 100:
            print(f"    ✅ Command limit check passed: {cmd_count} / 100")
        else:
            print(f"    ❌ Over limit: {cmd_count} / 100")
            return False
            
    except Exception as e:
        print(f"    ❌ Error loading cogs: {e}")
        return False
    
    # ✅ All checks passed
    print("\n" + "=" * 60)
    print("✅ ALL FIXES VERIFIED - BOT READY FOR DEPLOYMENT")
    print("=" * 60)
    print(f"\nFinal Stats:")
    print(f"  • Type Hints: ✅ Fixed")
    print(f"  • Duplicate Commands: ✅ Fixed")
    print(f"  • Global Commands: ✅ {cmd_count}/100")
    print(f"  • Active Cogs: ✅ 15/27")
    print(f"\nNext Step: Set DISCORD_TOKEN in .env and run: python main.py")
    
    return True

if __name__ == "__main__":
    success = asyncio.run(verify_fixes())
    sys.exit(0 if success else 1)
