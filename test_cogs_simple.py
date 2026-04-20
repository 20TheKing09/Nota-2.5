"""Test cog loading without sync"""
import asyncio
import sys

async def test_cogs():
    try:
        from bot.core import NotaBot
        
        bot = NotaBot()
        print("[OK] Bot instance created")
        
        # Load cogs without syncing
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
        
        for ext in cogs_to_load:
            try:
                await bot.load_extension(ext)
                print(f"[OK] Loaded {ext.split('.')[-1]}")
            except Exception as e:
                cog_name = ext.split('.')[-1]
                print(f"[ERROR] Failed to load {cog_name}")
                print(f"  {type(e).__name__}: {e}")
                import traceback
                traceback.print_exc()
        
        # Count commands
        total_cmds = len(bot.tree._get_all_commands())
        print(f"\n[INFO] Total commands: {total_cmds}")
        
        if total_cmds > 100:
            print(f"[WARNING] {total_cmds} exceeds Discord 100-command limit")
            return False
        else:
            print("[OK] Under 100-command limit")
            return True
        
    except Exception as e:
        print(f"[ERROR] {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = asyncio.run(test_cogs())
    sys.exit(0 if success else 1)
