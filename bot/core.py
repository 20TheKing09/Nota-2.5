"""Discord client core for Nota Bot."""

from __future__ import annotations

import logging
import os
from datetime import datetime, timezone
from typing import Any

import discord
from discord.ext import commands

from bot.database import Database

log = logging.getLogger("notabot")


class NotaBot(commands.Bot):
    """Main bot instance with shared database and owner configuration."""

    db: Database
    owner_ids: set[int]

    def __init__(self) -> None:
        intents = discord.Intents.default()
        intents.members = True
        intents.message_content = True
        intents.voice_states = True
        intents.guilds = True
        intents.moderation = True
        intents.presences = True

        raw = os.getenv("BOT_OWNER_IDS", "")
        owner_ids = {int(x.strip()) for x in raw.split(",") if x.strip().isdigit()}

        super().__init__(
            command_prefix=commands.when_mentioned_or("nota."),
            intents=intents,
            help_command=None,
        )
        self.owner_ids = owner_ids
        self.db = Database()
        self._vc_join: dict[tuple[int, int], float] = {}
        self.start_time = datetime.now(timezone.utc)

    async def setup_hook(self) -> None:
        await self.db.connect()
        cogs = [
            # ESSENTIAL COGS - Optimized to stay under 100 command limit
            "bot.cogs.listeners",
            "bot.cogs.settings",        # Config: 4 commands
            "bot.cogs.economy_v4",      # Economy: 4 groups  
            "bot.cogs.leveling_v2",     # Leveling: 4 commands
            "bot.cogs.utilities",       # Utils: 12 commands
            "bot.cogs.fun_v2",          # Fun: 8 commands (minimal)
            "bot.cogs.games",           # Games: 1 group
            "bot.cogs.welcome",         # Welcome: 1 group
            "bot.cogs.tickets",         # Tickets
            "bot.cogs.logs",            # Logging: 2 commands
            "bot.cogs.security",        # Security: 2 commands (small)
            "bot.cogs.confession",      # Confession: 1 command (small)
            "bot.cogs.engagement",      # Engagement: 1 group (small)
            "bot.cogs.polls",           # Polls: 1 group
            "bot.cogs.tempvoice",       # Temp voice: 1 group
            # DISABLED - Too many commands to fit in 100 limit
            # "bot.cogs.moderation",      # 14 individual commands
            # "bot.cogs.channels_roles",  # 17 individual commands
            # "bot.cogs.giveaways",       # Large
            # "bot.cogs.stats",           # Group with subcommands
            # "bot.cogs.masterlog",       # 14 subcommands
            # "bot.cogs.ai_features",     # Optional
            # "bot.cogs.owner",           # Admin only
            # "bot.cogs.modules_toggle",  # Optional
            # "bot.cogs.autorole",        # Optional
            # "bot.cogs.events",          # Listener onlyggle",  # Optional
            # "bot.cogs.autorole",        # Optional
            # "bot.cogs.events",          # Listener only
        ]
        for ext in cogs:
            try:
                await self.load_extension(ext)
                log.info("Loaded %s", ext)
            except Exception as e:
                log.exception("Failed %s: %s", ext, e)
        dev_guilds = os.getenv("DEV_GUILD_IDS", "")
        tree = self.tree
        if dev_guilds:
            for gid in dev_guilds.split(","):
                gid = gid.strip()
                if gid.isdigit():
                    g = discord.Object(id=int(gid))
                    tree.copy_global_to(guild=g)
                    await tree.sync(guild=g)
                    log.info("Synced commands to dev guild %s", gid)
        else:
            await tree.sync()
            log.info("Global command sync complete")

    async def on_ready(self) -> None:
        log.info("Logged in as %s (%s)", self.user, self.user.id if self.user else "?")
        await self.change_presence(
            activity=discord.Activity(
                type=discord.ActivityType.watching, name="your server · /help"
            )
        )

    async def close(self) -> None:
        await self.db.close()
        await super().close()

    async def get_lang(self, guild: discord.Guild | None) -> str:
        if not guild:
            return "en"
        return await self.db.get_guild_language(guild.id)


def is_owner(user_id: int, bot: NotaBot) -> bool:
    return user_id in bot.owner_ids
