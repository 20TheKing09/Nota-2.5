"""Bot startup test without unicode emojis"""
import asyncio
import os
import sys
from dotenv import load_dotenv

load_dotenv()

async def test_bot_startup():
    try:
        from bot.core import NotaBot
        
        bot = NotaBot()
        print("[OK] Bot instance created")
        
        await bot.setup_hook()
        print("[OK] Cogs loaded successfully")
        
        total_cmds = len(bot.tree._get_all_commands())
        print(f"[OK] Total commands registered: {total_cmds}")
        
        if total_cmds > 100:
            print(f"[ERROR] {total_cmds} > 100 (exceeds Discord limit)")
            return False
        else:
            print(f"[OK] Under Discord's 100-command global limit")
        
        print("\n[SUCCESS] Bot startup test PASSED")
        return True
        
    except Exception as e:
        print(f"[ERROR] Bot startup test FAILED: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = asyncio.run(test_bot_startup())
    sys.exit(0 if success else 1)
