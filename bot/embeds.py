"""Consistent embed styling for Nota Bot — premium UI system."""

from __future__ import annotations

import discord

# Color palette
ACCENT = 0x5865F2  # Blurple
SUCCESS = 0x57F287  # Green
WARNING = 0xFEE75C  # Yellow
ERROR = 0xED4245  # Red
INFO = 0x5865F2  # Blurple
LEVEL = 0xEB459E  # Pink
MOD = 0xED4245  # Red
WELCOME = 0x9B84EC  # Purple
PREMIUM = 0xF47FFF  # Magenta
MIDNIGHT = 0x2B2D31  # Dark
GOLD = 0xF0B232  # Gold
CYAN = 0x00D4FF
LIME = 0x00FF00

def _footer_with_guild(guild: discord.Guild | None = None, guild_name: str = "Nota Bot") -> tuple[str, str | None]:
    """Generate footer text with server name."""
    if guild:
        return f"Nota Bot • {guild.name}", guild.icon.url if guild.icon else None
    return "Nota Bot • crafted for your community", None




# Emoji icons for consistent styling
ICON = {
    "success": "✅",
    "error": "❌",
    "warning": "⚠️",
    "info": "ℹ️",
    "loading": "⏳",
    "money": "💰",
    "level": "📊",
    "role": "🎖️",
    "user": "👤",
    "settings": "⚙️",
    "ticket": "🎫",
    "event": "📅",
    "giveaway": "🎁",
    "moderation": "🛡️",
    "pin": "📌",
    "voice": "🎤",
    "book": "📖",
    "star": "⭐",
    "fire": "🔥",
    "timeout": "⏸️",
}


def ok_embed(
    title: str,
    description: str = "",
    *,
    guild: discord.Guild | None = None,
    thumbnail: str | None = None,
    fields: list[tuple[str, str, bool]] | None = None,
) -> discord.Embed:
    """Success embed with cleanup."""
    e = discord.Embed(
        title=f"{ICON['success']} {title}",
        description=description or None,
        color=SUCCESS,
    )
    footer_text, footer_icon = _footer_with_guild(guild)
    e.set_footer(text=footer_text, icon_url=footer_icon)
    if thumbnail:
        e.set_thumbnail(url=thumbnail)
    if fields:
        for name, value, inline in fields:
            e.add_field(name=name, value=value, inline=inline)
    return e


def err_embed(
    title: str,
    description: str = "",
    *,
    guild: discord.Guild | None = None,
    fields: list[tuple[str, str, bool]] | None = None,
) -> discord.Embed:
    """Error embed."""
    e = discord.Embed(
        title=f"{ICON['error']} {title}",
        description=description or None,
        color=ERROR,
    )
    footer_text, footer_icon = _footer_with_guild(guild)
    e.set_footer(text=footer_text, icon_url=footer_icon)
    if fields:
        for name, value, inline in fields:
            e.add_field(name=name, value=value, inline=inline)
    return e


def info_embed(
    title: str,
    description: str = "",
    *,
    guild: discord.Guild | None = None,
    thumbnail: str | None = None,
    fields: list[tuple[str, str, bool]] | None = None,
) -> discord.Embed:
    """Info embed."""
    e = discord.Embed(
        title=f"{ICON['info']} {title}",
        description=description or None,
        color=INFO,
    )
    footer_text, footer_icon = _footer_with_guild(guild)
    e.set_footer(text=footer_text, icon_url=footer_icon)
    if thumbnail:
        e.set_thumbnail(url=thumbnail)
    if fields:
        for name, value, inline in fields:
            e.add_field(name=name, value=value, inline=inline)
    return e


def warn_embed(
    title: str,
    description: str = "",
    *,
    guild: discord.Guild | None = None,
    fields: list[tuple[str, str, bool]] | None = None,
) -> discord.Embed:
    """Warning embed."""
    e = discord.Embed(
        title=f"{ICON['warning']} {title}",
        description=description or None,
        color=WARNING,
    )
    footer_text, footer_icon = _footer_with_guild(guild)
    e.set_footer(text=footer_text, icon_url=footer_icon)
    if fields:
        for name, value, inline in fields:
            e.add_field(name=name, value=value, inline=inline)
    return e


def load_embed(
    title: str,
    *,
    guild: discord.Guild | None = None,
) -> discord.Embed:
    """Loading state embed."""
    e = discord.Embed(
        title=f"{ICON['loading']} {title}",
        color=ACCENT,
    )
    footer_text, footer_icon = _footer_with_guild(guild)
    e.set_footer(text=footer_text, icon_url=footer_icon)
    return e


def panel_embed(
    title: str,
    description: str,
    *,
    color: int = PREMIUM,
    thumbnail_url: str | None = None,
    guild: discord.Guild | None = None,
    fields: list[tuple[str, str, bool]] | None = None,
) -> discord.Embed:
    """Premium panel-style embed."""
    e = discord.Embed(
        title=f"◆ {title}",
        description=description,
        color=color,
    )
    footer_text, footer_icon = _footer_with_guild(guild)
    e.set_footer(text=footer_text, icon_url=footer_icon)
    if thumbnail_url:
        e.set_thumbnail(url=thumbnail_url)
    if fields:
        for name, value, inline in fields:
            e.add_field(name=name, value=value, inline=inline)
    return e


def hero_embed(
    title: str,
    subtitle: str,
    body: str,
    *,
    color: int = ACCENT,
    user: discord.abc.User | None = None,
    guild: discord.Guild | None = None,
    fields: list[tuple[str, str, bool]] | None = None,
) -> discord.Embed:
    """Large hero embed."""
    e = discord.Embed(
        title=title,
        description=f"*{subtitle}*\n\n{body}",
        color=color,
    )
    footer_text, footer_icon = _footer_with_guild(guild)
    e.set_footer(text=footer_text, icon_url=footer_icon)
    if user:
        e.set_thumbnail(url=user.display_avatar.url)
    if fields:
        for name, value, inline in fields:
            e.add_field(name=name, value=value, inline=inline)
    return e


def level_embed(
    title: str,
    description: str,
    *,
    guild: discord.Guild | None = None,
    user: discord.abc.User | None = None,
) -> discord.Embed:
    """Level/rank embed."""
    e = discord.Embed(
        title=f"{ICON['level']} {title}",
        description=description,
        color=LEVEL,
    )
    footer_text, footer_icon = _footer_with_guild(guild)
    e.set_footer(text=footer_text, icon_url=footer_icon)
    if user:
        e.set_thumbnail(url=user.display_avatar.url)
    return e


def economy_embed(
    title: str,
    description: str = "",
    *,
    guild: discord.Guild | None = None,
    user: discord.abc.User | None = None,
    fields: list[tuple[str, str, bool]] | None = None,
) -> discord.Embed:
    """Economy/money embed."""
    e = discord.Embed(
        title=f"{ICON['money']} {title}",
        description=description or None,
        color=GOLD,
    )
    footer_text, footer_icon = _footer_with_guild(guild)
    e.set_footer(text=footer_text, icon_url=footer_icon)
    if user:
        e.set_thumbnail(url=user.display_avatar.url)
    if fields:
        for name, value, inline in fields:
            e.add_field(name=name, value=value, inline=inline)
    return e


def mod_embed(
    title: str,
    description: str = "",
    *,
    guild: discord.Guild | None = None,
    fields: list[tuple[str, str, bool]] | None = None,
) -> discord.Embed:
    """Moderation embed."""
    e = discord.Embed(
        title=f"{ICON['moderation']} {title}",
        description=description or None,
        color=MOD,
    )
    footer_text, footer_icon = _footer_with_guild(guild)
    e.set_footer(text=footer_text, icon_url=footer_icon)
    if fields:
        for name, value, inline in fields:
            e.add_field(name=name, value=value, inline=inline)
    return e


def event_embed(
    title: str,
    description: str = "",
    *,
    guild: discord.Guild | None = None,
    fields: list[tuple[str, str, bool]] | None = None,
) -> discord.Embed:
    """Event embed."""
    e = discord.Embed(
        title=f"{ICON['event']} {title}",
        description=description or None,
        color=CYAN,
    )
    footer_text, footer_icon = _footer_with_guild(guild)
    e.set_footer(text=footer_text, icon_url=footer_icon)
    if fields:
        for name, value, inline in fields:
            e.add_field(name=name, value=value, inline=inline)
    return e


def giveaway_embed(
    title: str,
    description: str = "",
    *,
    guild: discord.Guild | None = None,
    fields: list[tuple[str, str, bool]] | None = None,
) -> discord.Embed:
    """Giveaway embed."""
    e = discord.Embed(
        title=f"{ICON['giveaway']} {title}",
        description=description or None,
        color=LIME,
    )
    footer_text, footer_icon = _footer_with_guild(guild)
    e.set_footer(text=footer_text, icon_url=footer_icon)
    if fields:
        for name, value, inline in fields:
            e.add_field(name=name, value=value, inline=inline)
    return e


def ticket_embed(
    title: str,
    description: str = "",
    *,
    guild: discord.Guild | None = None,
    fields: list[tuple[str, str, bool]] | None = None,
) -> discord.Embed:
    """Ticket embed."""
    e = discord.Embed(
        title=f"{ICON['ticket']} {title}",
        description=description or None,
        color=ACCENT,
    )
    footer_text, footer_icon = _footer_with_guild(guild)
    e.set_footer(text=footer_text, icon_url=footer_icon)
    if fields:
        for name, value, inline in fields:
            e.add_field(name=name, value=value, inline=inline)
    return e


def branded_footer(text: str = "Nota Bot") -> str:
    """Return branded text."""
    return text

    e.set_footer(text=NOTA_FOOTER)
    return e


def bar_line(value: int, max_value: int, width: int = 14) -> str:
    if max_value <= 0:
        max_value = 1
    filled = int(width * min(value, max_value) / max_value)
    return f"`{'█' * filled}{'░' * (width - filled)}` {value}/{max_value}"


def mini_sparkline(values: list[int], labels: list[str] | None = None) -> str:
    """ASCII sparkline from non-negative values (no external chart lib)."""
    if not values:
        return "—"
    mx = max(max(values), 1)
    chars = "▁▂▃▄▅▆▇"
    line = "".join(chars[min(len(chars) - 1, int(v / mx * (len(chars) - 1)))] for v in values)
    out = f"`{line}`"
    if labels and len(labels) == len(values):
        out += "\n`" + " ".join(f"{l[:3]}" for l in labels) + "`"
    return out
