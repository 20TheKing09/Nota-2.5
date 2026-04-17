"""Admin and moderation tools: warn, ban, kick, timeout, clear, etc."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import TYPE_CHECKING

import discord
from discord import app_commands
from discord.ext import commands

from bot.embeds import ACCENT, ok_embed, panel_embed

if TYPE_CHECKING:
    from bot.core import NotaBot


class AdminCog(commands.Cog):
    """Utility admin commands (dedicated moderation commands in moderation.py, channel/role commands in channels_roles.py)."""
    
    def __init__(self, bot: NotaBot) -> None:
        self.bot = bot


async def setup(bot: commands.Bot) -> None:
    """Load the admin cog."""
    await bot.add_cog(AdminCog(bot))
