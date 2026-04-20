"""Quick import test."""
try:
    import bot.core
    print("✅ Bot imports OK - no errors")
    from bot.cogs import fun_v2, settings, security, economy_v4
    print("✅ All modified cogs import OK")
except Exception as e:
    print(f"❌ Import error: {e}")
    import traceback
    traceback.print_exc()
