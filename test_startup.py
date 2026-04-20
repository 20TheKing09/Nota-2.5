"""
Quick bot startup test - check for command sync errors
"""

import asyncio
import os
import sys
from dotenv import load_dotenv

load_dotenv()

async def test_bot_startup():
    """Test bot startup and sync commands."""
    try:
        from bot.core import NotaBot
        
        bot = NotaBot()
        print("✅ Bot instance created")
        
        # Test setup_hook (loads cogs)
        await bot.setup_hook()
        print(f"✅ Cogs loaded successfully")
        
        # Count commands
        total_cmds = len(bot.tree._get_all_commands())
        print(f"✅ Total commands registered: {total_cmds}")
        
        if total_cmds > 100:
            print(f"⚠️  WARNING: {total_cmds} > 100 (global limit)")
        else:
            print(f"✅ Within Discord's 100-command global limit")
        
        # List commands
        commands = []
        for cmd in bot.tree._get_all_commands():
            if hasattr(cmd, 'name'):
                commands.append(cmd.name)
        
        print(f"\n📋 Commands: {', '.join(sorted(set(commands))[:30])}...")
        print("\n✅ Bot startup test PASSED")
        return True
        
    except Exception as e:
        print(f"❌ Bot startup test FAILED: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = asyncio.run(test_bot_startup())
    sys.exit(0 if success else 1)
