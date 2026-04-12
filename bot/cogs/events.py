"""Events module - DISABLED per user request.

All event commands have been removed from the bot.
The /event command is no longer available.
"""

from __future__ import annotations

from typing import TYPE_CHECKING
from discord.ext import commands

if TYPE_CHECKING:
    from bot.core import NotaBot


class EventsCog(commands.Cog):
    """Events cog stub - all event commands have been disabled."""
    
    def __init__(self, bot: NotaBot) -> None:
        self.bot = bot


async def setup(bot: commands.Bot) -> None:
    # Events system is disabled
    pass

