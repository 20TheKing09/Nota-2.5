"""Test with updated cogs list"""
import asyncio
import sys

async def test_cogs():
    try:
        from bot.core import NotaBot
        
        bot = NotaBot()
        print("[OK] Bot instance created")
        
        # Load cogs exactly as in core.py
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
        ]
        
        failed = []
        for ext in cogs_to_load:
            try:
                await bot.load_extension(ext)
                print(f"[OK] {ext.split('.')[-1]}")
            except Exception as e:
                print(f"[FAIL] {ext.split('.')[-1]}: {e}")
                failed.append(ext)
        
        total_cmds = len(bot.tree._get_all_commands())
        print(f"\n[RESULT] Total commands: {total_cmds}/100")
        
        if total_cmds > 100:
            print(f"[ERROR] Exceeds limit by {total_cmds - 100}")
            return False
        
        print("[SUCCESS] Under Discord limit")
        return True
        
    except Exception as e:
        print(f"[FATAL] {type(e).__name__}: {e}")
        return False

if __name__ == "__main__":
    success = asyncio.run(test_cogs())
    sys.exit(0 if success else 1)
