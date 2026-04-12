"""Per-guild feature toggles (economy, fun, moderation, etc.)."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from bot.database import Database


DEFAULT_ON = 1


async def module_enabled(db: "Database", guild_id: int, name: str) -> bool:
    row = await db.get_module_flags(guild_id)
    key = f"module_{name}"
    return bool(row.get(key, DEFAULT_ON))


async def require_module_embed(db: "Database", guild_id: int, name: str) -> Any | None:
    """Return a discord.Embed if module is disabled, else None."""
    if await module_enabled(db, guild_id, name):
        return None
    import discord

    from bot.embeds import err_embed

    labels = {
        "economy": "Economy",
        "fun": "Fun & games",
        "moderation": "Moderation",
        "leveling": "Leveling",
        "tickets": "Tickets",
        "stats": "Statistics",
    }
    label = labels.get(name, name.title())
    return err_embed(
        "Module disabled",
        f"The **{label}** module is turned off on this server. Ask an admin to use `/module enable`.",
    )
