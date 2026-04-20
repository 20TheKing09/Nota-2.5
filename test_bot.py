#!/usr/bin/env python3
"""Test script to validate bot startup and command count."""

import sys
sys.path.insert(0, '.')

from bot.core import NotaBot

async def test_startup():
    """Test bot initialization without connecting to Discord."""
    try:
        bot = NotaBot()
        print(f"✅ Bot initialized successfully")
        print(f"📊 Bot info: {bot.user if bot.user else 'Not connected'}")
        
        # Check command tree
        commands_list = []
        for cmd in bot.tree._get_all_commands():
            commands_list.append(cmd.name)
        
        print(f"📝 Total slash commands: {len(commands_list)}")
        print(f"📋 Commands: {', '.join(sorted(set(commands_list))[:20])}...")
        
        return True
    except Exception as e:
        print(f"❌ Error: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    import asyncio
    success = asyncio.run(test_startup())
    sys.exit(0 if success else 1)
