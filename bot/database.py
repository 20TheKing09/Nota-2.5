"""Async SQLite persistence for Nota Bot."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

import aiosqlite

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "notabot.db"


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


class Database:
    def __init__(self, path: Path | None = None) -> None:
        self.path = path or DB_PATH
        self._conn: Optional[aiosqlite.Connection] = None

    async def connect(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = await aiosqlite.connect(self.path)
        self._conn.row_factory = aiosqlite.Row
        await self._conn.execute("PRAGMA foreign_keys = ON")
        await self._init_schema()

    async def close(self) -> None:
        if self._conn:
            await self._conn.close()
            self._conn = None

    @property
    def conn(self) -> aiosqlite.Connection:
        if not self._conn:
            raise RuntimeError("Database not connected")
        return self._conn

    async def _fetchall(self, query: str, params: tuple[Any, ...] = ()) -> list[aiosqlite.Row]:
        async with self.conn.execute(query, params) as cur:
            rows = await cur.fetchall()
            return list(rows)

    async def _fetchone(
        self, query: str, params: tuple[Any, ...] = ()
    ) -> aiosqlite.Row | None:
        async with self.conn.execute(query, params) as cur:
            return await cur.fetchone()

    async def _init_schema(self) -> None:
        await self.conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS guild_settings (
                guild_id INTEGER PRIMARY KEY,
                language TEXT NOT NULL DEFAULT 'en',
                raid_mode INTEGER NOT NULL DEFAULT 0,
                security_config TEXT,
                bot_channel_id INTEGER,
                confession_channel_id INTEGER,
                confession_log_id INTEGER,
                confession_enabled INTEGER NOT NULL DEFAULT 0,
                welcome_enabled INTEGER NOT NULL DEFAULT 0,
                goodbye_enabled INTEGER NOT NULL DEFAULT 0,
                welcome_channel_ids TEXT,
                goodbye_channel_ids TEXT,
                welcome_message TEXT,
                goodbye_message TEXT,
                welcome_color INTEGER,
                autorole_enabled INTEGER NOT NULL DEFAULT 0,
                autorole_role_id INTEGER,
                autorole_trigger TEXT,
                autorole_ignore_offline INTEGER NOT NULL DEFAULT 0,
                lockdown_active INTEGER NOT NULL DEFAULT 0,
                lockdown_snapshot TEXT,
                hideall_exempt_channel_id INTEGER,
                hideall_snapshot TEXT,
                master_hub_guild_id INTEGER,
                master_enabled INTEGER NOT NULL DEFAULT 0,
                master_defaults TEXT,
                master_server_map TEXT,
                master_whitelist TEXT
            );

            CREATE TABLE IF NOT EXISTS warns (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                guild_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                moderator_id INTEGER NOT NULL,
                reason TEXT,
                created_at TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_warns_guild_user ON warns(guild_id, user_id);

            CREATE TABLE IF NOT EXISTS blacklist (
                guild_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                moderator_id INTEGER,
                reason TEXT,
                created_at TEXT NOT NULL,
                PRIMARY KEY (guild_id, user_id)
            );

            CREATE TABLE IF NOT EXISTS level_data (
                guild_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                xp INTEGER NOT NULL DEFAULT 0,
                voice_seconds INTEGER NOT NULL DEFAULT 0,
                PRIMARY KEY (guild_id, user_id)
            );

            CREATE TABLE IF NOT EXISTS level_config (
                guild_id INTEGER PRIMARY KEY,
                msg_xp INTEGER NOT NULL DEFAULT 15,
                msg_cooldown REAL NOT NULL DEFAULT 60.0,
                vocal_xp_per_min REAL NOT NULL DEFAULT 5.0,
                levelup_channel_id INTEGER,
                levelup_enabled INTEGER NOT NULL DEFAULT 1,
                levelup_message TEXT
            );

            CREATE TABLE IF NOT EXISTS log_channels (
                guild_id INTEGER NOT NULL,
                log_type TEXT NOT NULL,
                channel_id INTEGER NOT NULL,
                PRIMARY KEY (guild_id, log_type)
            );

            CREATE TABLE IF NOT EXISTS temp_roles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                guild_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                role_id INTEGER NOT NULL,
                expires_at TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_temp_roles_exp ON temp_roles(expires_at);

            CREATE TABLE IF NOT EXISTS role_locks (
                guild_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                locked INTEGER NOT NULL DEFAULT 1,
                PRIMARY KEY (guild_id, user_id)
            );

            CREATE TABLE IF NOT EXISTS whitelist_users (
                user_id INTEGER PRIMARY KEY
            );

            CREATE TABLE IF NOT EXISTS message_xp_cooldown (
                guild_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                last_at REAL NOT NULL,
                PRIMARY KEY (guild_id, user_id)
            );

            CREATE TABLE IF NOT EXISTS backups_meta (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                guild_id INTEGER NOT NULL,
                filename TEXT NOT NULL,
                scope TEXT NOT NULL,
                created_at TEXT NOT NULL,
                label TEXT
            );

            CREATE TABLE IF NOT EXISTS global_settings (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                master_hub_guild_id INTEGER,
                master_enabled INTEGER NOT NULL DEFAULT 0,
                master_defaults TEXT,
                master_server_map TEXT,
                master_whitelist TEXT
            );
            INSERT OR IGNORE INTO global_settings (id) VALUES (1);

            CREATE TABLE IF NOT EXISTS economy_wallet (
                guild_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                balance INTEGER NOT NULL DEFAULT 0,
                last_daily TEXT,
                PRIMARY KEY (guild_id, user_id)
            );

            CREATE TABLE IF NOT EXISTS economy_config (
                guild_id INTEGER PRIMARY KEY,
                currency_name TEXT NOT NULL DEFAULT 'coin',
                currency_symbol TEXT NOT NULL DEFAULT '🪙',
                daily_base INTEGER NOT NULL DEFAULT 100
            );

            CREATE TABLE IF NOT EXISTS ticket_settings (
                guild_id INTEGER PRIMARY KEY,
                category_id INTEGER,
                support_role_id INTEGER,
                transcript_channel_id INTEGER
            );

            CREATE TABLE IF NOT EXISTS tickets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                guild_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                channel_id INTEGER NOT NULL UNIQUE,
                status TEXT NOT NULL DEFAULT 'open',
                created_at TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_tickets_guild_user ON tickets(guild_id, user_id);

            CREATE TABLE IF NOT EXISTS ticket_categories (
                guild_id INTEGER NOT NULL,
                cat_key TEXT NOT NULL,
                category_id INTEGER NOT NULL,
                label TEXT NOT NULL,
                emoji TEXT,
                PRIMARY KEY (guild_id, cat_key)
            );

            CREATE TABLE IF NOT EXISTS guild_stats_daily (
                guild_id INTEGER NOT NULL,
                day TEXT NOT NULL,
                messages INTEGER NOT NULL DEFAULT 0,
                voice_minutes INTEGER NOT NULL DEFAULT 0,
                joins INTEGER NOT NULL DEFAULT 0,
                PRIMARY KEY (guild_id, day)
            );

            CREATE TABLE IF NOT EXISTS shop_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                guild_id INTEGER NOT NULL,
                item_type TEXT NOT NULL,
                name TEXT NOT NULL,
                price INTEGER NOT NULL,
                rarity TEXT NOT NULL DEFAULT 'common',
                role_id INTEGER,
                xp_boost_percent INTEGER DEFAULT 0,
                duration_hours INTEGER DEFAULT 0,
                display_order INTEGER DEFAULT 0,
                in_shop INTEGER NOT NULL DEFAULT 1
            );

            CREATE TABLE IF NOT EXISTS user_inventory (
                guild_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                item_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL DEFAULT 1,
                PRIMARY KEY (guild_id, user_id, item_id)
            );

            CREATE TABLE IF NOT EXISTS user_boosts (
                guild_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                double_xp_until TEXT,
                PRIMARY KEY (guild_id, user_id)
            );

            CREATE TABLE IF NOT EXISTS achievement_progress (
                guild_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                ach_key TEXT NOT NULL,
                progress INTEGER NOT NULL DEFAULT 0,
                unlocked INTEGER NOT NULL DEFAULT 0,
                PRIMARY KEY (guild_id, user_id, ach_key)
            );

            CREATE TABLE IF NOT EXISTS daily_quest_progress (
                guild_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                day TEXT NOT NULL,
                msg_count INTEGER NOT NULL DEFAULT 0,
                voice_join INTEGER NOT NULL DEFAULT 0,
                cmd_count INTEGER NOT NULL DEFAULT 0,
                claimed INTEGER NOT NULL DEFAULT 0,
                PRIMARY KEY (guild_id, user_id, day)
            );

            CREATE TABLE IF NOT EXISTS game_stats (
                guild_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                blackjack_wins INTEGER DEFAULT 0,
                blackjack_losses INTEGER DEFAULT 0,
                roulette_plays INTEGER DEFAULT 0,
                ttt_wins INTEGER DEFAULT 0,
                trivia_score INTEGER DEFAULT 0,
                PRIMARY KEY (guild_id, user_id)
            );

            CREATE TABLE IF NOT EXISTS polls_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                guild_id INTEGER NOT NULL,
                channel_id INTEGER NOT NULL,
                message_id INTEGER NOT NULL,
                author_id INTEGER NOT NULL,
                ends_at TEXT NOT NULL,
                options_json TEXT NOT NULL,
                votes_json TEXT NOT NULL DEFAULT '{}'
            );

            CREATE TABLE IF NOT EXISTS giveaways_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                guild_id INTEGER NOT NULL,
                channel_id INTEGER NOT NULL,
                message_id INTEGER,
                prize TEXT NOT NULL,
                ends_at TEXT NOT NULL,
                ended INTEGER NOT NULL DEFAULT 0,
                winner_id INTEGER,
                min_level INTEGER DEFAULT 0,
                required_role_id INTEGER,
                host_id INTEGER NOT NULL
            );

            CREATE TABLE IF NOT EXISTS giveaway_entry (
                giveaway_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                PRIMARY KEY (giveaway_id, user_id)
            );

            CREATE TABLE IF NOT EXISTS giveaway_bl (
                giveaway_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                PRIMARY KEY (giveaway_id, user_id)
            );

            CREATE TABLE IF NOT EXISTS server_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                guild_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                description TEXT,
                starts_at TEXT NOT NULL,
                announce_channel_id INTEGER,
                message_id INTEGER,
                reminder_minutes_before INTEGER DEFAULT 60,
                reminder_sent INTEGER DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS temp_vc_settings (
                guild_id INTEGER PRIMARY KEY,
                hub_channel_id INTEGER NOT NULL,
                category_id INTEGER NOT NULL
            );

            CREATE TABLE IF NOT EXISTS temp_vc_channel (
                channel_id INTEGER PRIMARY KEY,
                guild_id INTEGER NOT NULL,
                owner_id INTEGER NOT NULL,
                user_limit INTEGER DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS faq_entries (
                guild_id INTEGER NOT NULL,
                trigger_word TEXT NOT NULL,
                response TEXT NOT NULL,
                PRIMARY KEY (guild_id, trigger_word)
            );

            CREATE TABLE IF NOT EXISTS guild_ai_settings (
                guild_id INTEGER PRIMARY KEY,
                server_rules_context TEXT,
                mod_ai_enabled INTEGER DEFAULT 0,
                mod_action TEXT DEFAULT 'flag',
                mod_notify_channel_id INTEGER,
                summary_messages_trigger INTEGER DEFAULT 100
            );

            CREATE TABLE IF NOT EXISTS level_rewards (
                guild_id INTEGER NOT NULL,
                level INTEGER NOT NULL,
                role_id INTEGER NOT NULL,
                PRIMARY KEY (guild_id, level)
            );

            CREATE TABLE IF NOT EXISTS ticket_types (
                guild_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                emoji TEXT NOT NULL DEFAULT '🎫',
                PRIMARY KEY (guild_id, name)
            );
            """
        )
        await self.conn.commit()
        await self._migrate_legacy()

    async def _migrate_legacy(self) -> None:
        """Add columns to older SQLite schemas (ignore errors if already present)."""

        async def add_col(table: str, coldef: str) -> None:
            try:
                await self.conn.execute(f"ALTER TABLE {table} ADD COLUMN {coldef}")
                await self.conn.commit()
            except Exception:
                pass

        await add_col("tickets", "category_key TEXT")
        await add_col("tickets", "assigned_staff_id INTEGER")
        await add_col("tickets", "ticket_log_id INTEGER")
        await add_col("economy_wallet", "work_last TEXT")
        await add_col("economy_wallet", "crime_last TEXT")
        await add_col("economy_wallet", "rob_last TEXT")
        await add_col("level_data", "voice_active_seconds INTEGER DEFAULT 0")
        for col in (
            "module_economy INTEGER NOT NULL DEFAULT 1",
            "module_fun INTEGER NOT NULL DEFAULT 1",
            "module_moderation INTEGER NOT NULL DEFAULT 1",
            "module_leveling INTEGER NOT NULL DEFAULT 1",
            "module_tickets INTEGER NOT NULL DEFAULT 1",
            "module_stats INTEGER NOT NULL DEFAULT 1",
        ):
            await add_col("guild_settings", col)
        try:
            await self.conn.execute(
                "UPDATE tickets SET category_key = 'general' WHERE category_key IS NULL"
            )
            await self.conn.commit()
        except Exception:
            pass

    async def get_guild_language(self, guild_id: int) -> str:
        row = await self._fetchone(
            "SELECT language FROM guild_settings WHERE guild_id = ?", (guild_id,)
        )
        if not row:
            return "en"
        return row["language"] or "en"

    async def set_guild_language(self, guild_id: int, language: str) -> None:
        await self.conn.execute(
            """
            INSERT INTO guild_settings (guild_id, language) VALUES (?, ?)
            ON CONFLICT(guild_id) DO UPDATE SET language = excluded.language
            """,
            (guild_id, language),
        )
        await self.conn.commit()

    async def get_or_create_guild_row(self, guild_id: int) -> dict[str, Any]:
        r = await self._fetchone("SELECT * FROM guild_settings WHERE guild_id = ?", (guild_id,))
        if r:
            return dict(r)
        await self.conn.execute(
            "INSERT INTO guild_settings (guild_id) VALUES (?)", (guild_id,)
        )
        await self.conn.commit()
        r2 = await self._fetchone(
            "SELECT * FROM guild_settings WHERE guild_id = ?", (guild_id,)
        )
        return dict(r2) if r2 else {}

    async def update_guild_settings(self, guild_id: int, **fields: Any) -> None:
        if not fields:
            return
        await self.get_or_create_guild_row(guild_id)
        keys = ", ".join(f"{k} = ?" for k in fields)
        values = list(fields.values())
        values.append(guild_id)
        await self.conn.execute(
            f"UPDATE guild_settings SET {keys} WHERE guild_id = ?", values
        )
        await self.conn.commit()

    # --- Warns ---
    async def add_warn(
        self, guild_id: int, user_id: int, moderator_id: int, reason: str | None
    ) -> int:
        cur = await self.conn.execute(
            """
            INSERT INTO warns (guild_id, user_id, moderator_id, reason, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (guild_id, user_id, moderator_id, reason, _utc_now()),
        )
        await self.conn.commit()
        return int(cur.lastrowid or 0)

    async def get_warns(self, guild_id: int, user_id: int) -> list[dict[str, Any]]:
        rows = await self._fetchall(
            """
            SELECT * FROM warns WHERE guild_id = ? AND user_id = ? ORDER BY id DESC
            """,
            (guild_id, user_id),
        )
        return [dict(r) for r in rows]

    async def clear_warns(self, guild_id: int, user_id: int) -> int:
        cur = await self.conn.execute(
            "DELETE FROM warns WHERE guild_id = ? AND user_id = ?",
            (guild_id, user_id),
        )
        await self.conn.commit()
        return int(cur.rowcount or 0)

    # --- Blacklist ---
    async def add_blacklist(
        self,
        guild_id: int,
        user_id: int,
        moderator_id: int | None,
        reason: str | None,
    ) -> None:
        await self.conn.execute(
            """
            INSERT INTO blacklist (guild_id, user_id, moderator_id, reason, created_at)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(guild_id, user_id) DO UPDATE SET
                moderator_id = excluded.moderator_id,
                reason = excluded.reason,
                created_at = excluded.created_at
            """,
            (guild_id, user_id, moderator_id, reason, _utc_now()),
        )
        await self.conn.commit()

    async def remove_blacklist(self, guild_id: int, user_id: int) -> bool:
        cur = await self.conn.execute(
            "DELETE FROM blacklist WHERE guild_id = ? AND user_id = ?",
            (guild_id, user_id),
        )
        await self.conn.commit()
        return cur.rowcount > 0

    async def list_blacklist(self, guild_id: int) -> list[dict[str, Any]]:
        rows = await self._fetchall("SELECT * FROM blacklist WHERE guild_id = ?", (guild_id,))
        return [dict(r) for r in rows]

    async def is_blacklisted(self, guild_id: int, user_id: int) -> bool:
        row = await self._fetchone(
            "SELECT 1 FROM blacklist WHERE guild_id = ? AND user_id = ? LIMIT 1",
            (guild_id, user_id),
        )
        return row is not None

    # --- Level ---
    async def get_level_row(self, guild_id: int, user_id: int) -> dict[str, Any]:
        row = await self._fetchone(
            "SELECT * FROM level_data WHERE guild_id = ? AND user_id = ?",
            (guild_id, user_id),
        )
        if row:
            return dict(row)
        return {"guild_id": guild_id, "user_id": user_id, "xp": 0, "voice_seconds": 0}

    async def set_level_xp(self, guild_id: int, user_id: int, xp: int) -> None:
        await self.conn.execute(
            """
            INSERT INTO level_data (guild_id, user_id, xp) VALUES (?, ?, ?)
            ON CONFLICT(guild_id, user_id) DO UPDATE SET xp = excluded.xp
            """,
            (guild_id, user_id, xp),
        )
        await self.conn.commit()

    async def add_level_xp(self, guild_id: int, user_id: int, delta: int) -> int:
        row = await self.get_level_row(guild_id, user_id)
        new_xp = max(0, row.get("xp", 0) + delta)
        await self.set_level_xp(guild_id, user_id, new_xp)
        return new_xp

    async def add_voice_seconds(self, guild_id: int, user_id: int, seconds: int) -> None:
        await self.conn.execute(
            """
            INSERT INTO level_data (guild_id, user_id, voice_seconds) VALUES (?, ?, ?)
            ON CONFLICT(guild_id, user_id) DO UPDATE SET
                voice_seconds = level_data.voice_seconds + excluded.voice_seconds
            """,
            (guild_id, user_id, seconds),
        )
        await self.conn.commit()

    async def reset_level_member(self, guild_id: int, user_id: int) -> None:
        await self.conn.execute(
            "DELETE FROM level_data WHERE guild_id = ? AND user_id = ?",
            (guild_id, user_id),
        )
        await self.conn.commit()

    async def leaderboard(self, guild_id: int, limit: int = 10) -> list[dict[str, Any]]:
        rows = await self._fetchall(
            """
            SELECT user_id, xp FROM level_data WHERE guild_id = ?
            ORDER BY xp DESC LIMIT ?
            """,
            (guild_id, limit),
        )
        return [dict(r) for r in rows]

    async def vleaderboard(self, guild_id: int, limit: int = 10) -> list[dict[str, Any]]:
        rows = await self._fetchall(
            """
            SELECT user_id, voice_seconds FROM level_data WHERE guild_id = ?
            ORDER BY voice_seconds DESC LIMIT ?
            """,
            (guild_id, limit),
        )
        return [dict(r) for r in rows]

    async def get_level_config(self, guild_id: int) -> dict[str, Any]:
        row = await self._fetchone("SELECT * FROM level_config WHERE guild_id = ?", (guild_id,))
        if row:
            return dict(row)
        return {
            "guild_id": guild_id,
            "msg_xp": 15,
            "msg_cooldown": 60.0,
            "vocal_xp_per_min": 5.0,
            "levelup_channel_id": None,
            "levelup_enabled": 1,
            "levelup_message": None,
        }

    async def upsert_level_config(self, guild_id: int, **fields: Any) -> None:
        base = await self.get_level_config(guild_id)
        base.update({k: v for k, v in fields.items() if v is not None})
        await self.conn.execute(
            """
            INSERT INTO level_config (
                guild_id, msg_xp, msg_cooldown, vocal_xp_per_min,
                levelup_channel_id, levelup_enabled, levelup_message
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(guild_id) DO UPDATE SET
                msg_xp = excluded.msg_xp,
                msg_cooldown = excluded.msg_cooldown,
                vocal_xp_per_min = excluded.vocal_xp_per_min,
                levelup_channel_id = excluded.levelup_channel_id,
                levelup_enabled = excluded.levelup_enabled,
                levelup_message = excluded.levelup_message
            """,
            (
                guild_id,
                base.get("msg_xp", 15),
                base.get("msg_cooldown", 60.0),
                base.get("vocal_xp_per_min", 5.0),
                base.get("levelup_channel_id"),
                base.get("levelup_enabled", 1),
                base.get("levelup_message"),
            ),
        )
        await self.conn.commit()

    # --- Logs ---
    async def set_log_channel(
        self, guild_id: int, log_type: str, channel_id: int
    ) -> None:
        await self.conn.execute(
            """
            INSERT INTO log_channels (guild_id, log_type, channel_id) VALUES (?, ?, ?)
            ON CONFLICT(guild_id, log_type) DO UPDATE SET channel_id = excluded.channel_id
            """,
            (guild_id, log_type, channel_id),
        )
        await self.conn.commit()

    async def remove_log_channel(self, guild_id: int, log_type: str) -> None:
        await self.conn.execute(
            "DELETE FROM log_channels WHERE guild_id = ? AND log_type = ?",
            (guild_id, log_type),
        )
        await self.conn.commit()

    async def get_log_channels(self, guild_id: int) -> dict[str, int]:
        rows = await self._fetchall(
            "SELECT log_type, channel_id FROM log_channels WHERE guild_id = ?",
            (guild_id,),
        )
        return {r["log_type"]: r["channel_id"] for r in rows}

    # --- Whitelist (bot owner feature) ---
    async def whitelist_add(self, user_id: int) -> None:
        await self.conn.execute(
            "INSERT OR IGNORE INTO whitelist_users (user_id) VALUES (?)", (user_id,)
        )
        await self.conn.commit()

    async def whitelist_remove(self, user_id: int) -> None:
        await self.conn.execute(
            "DELETE FROM whitelist_users WHERE user_id = ?", (user_id,)
        )
        await self.conn.commit()

    async def whitelist_list(self) -> list[int]:
        rows = await self._fetchall("SELECT user_id FROM whitelist_users")
        return [r["user_id"] for r in rows]

    async def is_whitelisted(self, user_id: int) -> bool:
        row = await self._fetchone(
            "SELECT 1 FROM whitelist_users WHERE user_id = ? LIMIT 1", (user_id,)
        )
        return row is not None

    # --- Temp roles ---
    async def add_temp_role(
        self, guild_id: int, user_id: int, role_id: int, expires_at: str
    ) -> int:
        cur = await self.conn.execute(
            """
            INSERT INTO temp_roles (guild_id, user_id, role_id, expires_at)
            VALUES (?, ?, ?, ?)
            """,
            (guild_id, user_id, role_id, expires_at),
        )
        await self.conn.commit()
        return int(cur.lastrowid or 0)

    async def temp_roles_for_member(
        self, guild_id: int, user_id: int
    ) -> list[dict[str, Any]]:
        rows = await self._fetchall(
            """
            SELECT * FROM temp_roles WHERE guild_id = ? AND user_id = ?
            ORDER BY id DESC
            """,
            (guild_id, user_id),
        )
        return [dict(r) for r in rows]

    async def remove_temp_role_entry(self, entry_id: int) -> None:
        await self.conn.execute("DELETE FROM temp_roles WHERE id = ?", (entry_id,))
        await self.conn.commit()

    async def due_temp_roles(self, now_iso: str) -> list[dict[str, Any]]:
        rows = await self._fetchall(
            "SELECT * FROM temp_roles WHERE expires_at <= ?", (now_iso,)
        )
        return [dict(r) for r in rows]

    # --- Role lock ---
    async def set_role_lock(self, guild_id: int, user_id: int, locked: bool) -> None:
        await self.conn.execute(
            """
            INSERT INTO role_locks (guild_id, user_id, locked) VALUES (?, ?, ?)
            ON CONFLICT(guild_id, user_id) DO UPDATE SET locked = excluded.locked
            """,
            (guild_id, user_id, 1 if locked else 0),
        )
        await self.conn.commit()

    async def is_role_locked(self, guild_id: int, user_id: int) -> bool:
        row = await self._fetchone(
            "SELECT locked FROM role_locks WHERE guild_id = ? AND user_id = ?",
            (guild_id, user_id),
        )
        return bool(row and row["locked"])

    # --- XP cooldown ---
    async def get_msg_cooldown(self, guild_id: int, user_id: int) -> float | None:
        row = await self._fetchone(
            "SELECT last_at FROM message_xp_cooldown WHERE guild_id = ? AND user_id = ?",
            (guild_id, user_id),
        )
        if not row:
            return None
        return float(row["last_at"])

    async def set_msg_cooldown(self, guild_id: int, user_id: int, last_at: float) -> None:
        await self.conn.execute(
            """
            INSERT INTO message_xp_cooldown (guild_id, user_id, last_at) VALUES (?, ?, ?)
            ON CONFLICT(guild_id, user_id) DO UPDATE SET last_at = excluded.last_at
            """,
            (guild_id, user_id, last_at),
        )
        await self.conn.commit()

    # --- Backup meta ---
    async def add_backup_meta(
        self,
        guild_id: int,
        filename: str,
        scope: str,
        label: str | None = None,
    ) -> int:
        cur = await self.conn.execute(
            """
            INSERT INTO backups_meta (guild_id, filename, scope, created_at, label)
            VALUES (?, ?, ?, ?, ?)
            """,
            (guild_id, filename, scope, _utc_now(), label),
        )
        await self.conn.commit()
        return int(cur.lastrowid or 0)

    async def list_backups(self, guild_id: int) -> list[dict[str, Any]]:
        rows = await self._fetchall(
            "SELECT * FROM backups_meta WHERE guild_id = ? ORDER BY id DESC",
            (guild_id,),
        )
        return [dict(r) for r in rows]

    async def rename_backup(self, backup_id: int, guild_id: int, new_label: str) -> bool:
        cur = await self.conn.execute(
            """
            UPDATE backups_meta SET label = ? WHERE id = ? AND guild_id = ?
            """,
            (new_label, backup_id, guild_id),
        )
        await self.conn.commit()
        return int(cur.rowcount or 0) > 0

    async def get_global_settings(self) -> dict[str, Any]:
        row = await self._fetchone("SELECT * FROM global_settings WHERE id = 1", ())
        if row:
            return dict(row)
        return {
            "id": 1,
            "master_hub_guild_id": None,
            "master_enabled": 0,
            "master_defaults": None,
            "master_server_map": None,
            "master_whitelist": None,
        }

    async def update_global_settings(self, **fields: Any) -> None:
        if not fields:
            return
        keys = ", ".join(f"{k} = ?" for k in fields)
        values = list(fields.values())
        values.append(1)
        await self.conn.execute(
            f"UPDATE global_settings SET {keys} WHERE id = ?", values
        )
        await self.conn.commit()

    # --- Economy ---
    async def get_economy_config(self, guild_id: int) -> dict[str, Any]:
        row = await self._fetchone("SELECT * FROM economy_config WHERE guild_id = ?", (guild_id,))
        if row:
            return dict(row)
        return {
            "guild_id": guild_id,
            "currency_name": "coin",
            "currency_symbol": "🪙",
            "daily_base": 100,
        }

    async def upsert_economy_config(self, guild_id: int, **fields: Any) -> None:
        base = await self.get_economy_config(guild_id)
        base.update({k: v for k, v in fields.items() if v is not None})
        await self.conn.execute(
            """
            INSERT INTO economy_config (guild_id, currency_name, currency_symbol, daily_base)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(guild_id) DO UPDATE SET
                currency_name = excluded.currency_name,
                currency_symbol = excluded.currency_symbol,
                daily_base = excluded.daily_base
            """,
            (
                guild_id,
                base.get("currency_name", "coin"),
                base.get("currency_symbol", "🪙"),
                base.get("daily_base", 100),
            ),
        )
        await self.conn.commit()

    async def get_wallet(self, guild_id: int, user_id: int) -> dict[str, Any]:
        row = await self._fetchone(
            "SELECT * FROM economy_wallet WHERE guild_id = ? AND user_id = ?",
            (guild_id, user_id),
        )
        if row:
            return dict(row)
        return {"guild_id": guild_id, "user_id": user_id, "balance": 0, "last_daily": None}

    async def set_balance(self, guild_id: int, user_id: int, balance: int) -> None:
        await self.conn.execute(
            """
            INSERT INTO economy_wallet (guild_id, user_id, balance) VALUES (?, ?, ?)
            ON CONFLICT(guild_id, user_id) DO UPDATE SET balance = excluded.balance
            """,
            (guild_id, user_id, max(0, balance)),
        )
        await self.conn.commit()

    async def add_balance(self, guild_id: int, user_id: int, delta: int) -> int:
        w = await self.get_wallet(guild_id, user_id)
        new_b = max(0, int(w.get("balance") or 0) + delta)
        await self.set_balance(guild_id, user_id, new_b)
        return new_b

    async def set_last_daily(self, guild_id: int, user_id: int, iso: str) -> None:
        await self.conn.execute(
            """
            INSERT INTO economy_wallet (guild_id, user_id, balance, last_daily) VALUES (?, ?, 0, ?)
            ON CONFLICT(guild_id, user_id) DO UPDATE SET last_daily = excluded.last_daily
            """,
            (guild_id, user_id, iso),
        )
        await self.conn.commit()

    async def economy_leaderboard(self, guild_id: int, limit: int = 10) -> list[dict[str, Any]]:
        rows = await self._fetchall(
            """
            SELECT user_id, balance FROM economy_wallet WHERE guild_id = ?
            ORDER BY balance DESC LIMIT ?
            """,
            (guild_id, limit),
        )
        return [dict(r) for r in rows]

    # --- Tickets ---
    async def get_ticket_settings(self, guild_id: int) -> dict[str, Any]:
        row = await self._fetchone(
            "SELECT * FROM ticket_settings WHERE guild_id = ?", (guild_id,)
        )
        if row:
            return dict(row)
        return {
            "guild_id": guild_id,
            "category_id": None,
            "support_role_id": None,
            "transcript_channel_id": None,
        }

    async def upsert_ticket_settings(self, guild_id: int, **fields: Any) -> None:
        base = await self.get_ticket_settings(guild_id)
        base.update({k: v for k, v in fields.items()})
        await self.conn.execute(
            """
            INSERT INTO ticket_settings (guild_id, category_id, support_role_id, transcript_channel_id)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(guild_id) DO UPDATE SET
                category_id = excluded.category_id,
                support_role_id = excluded.support_role_id,
                transcript_channel_id = excluded.transcript_channel_id
            """,
            (
                guild_id,
                base.get("category_id"),
                base.get("support_role_id"),
                base.get("transcript_channel_id"),
            ),
        )
        await self.conn.commit()

    async def get_open_ticket(self, guild_id: int, user_id: int) -> dict[str, Any] | None:
        row = await self._fetchone(
            """
            SELECT * FROM tickets WHERE guild_id = ? AND user_id = ? AND status = 'open'
            LIMIT 1
            """,
            (guild_id, user_id),
        )
        return dict(row) if row else None

    async def add_ticket(
        self,
        guild_id: int,
        user_id: int,
        channel_id: int,
        category_key: str = "general",
    ) -> int:
        cur = await self.conn.execute(
            """
            INSERT INTO tickets (guild_id, user_id, channel_id, status, created_at, category_key)
            VALUES (?, ?, ?, 'open', ?, ?)
            """,
            (guild_id, user_id, channel_id, _utc_now(), category_key[:32]),
        )
        await self.conn.commit()
        return int(cur.lastrowid or 0)

    async def close_ticket_by_channel(self, channel_id: int) -> dict[str, Any] | None:
        row = await self._fetchone(
            "SELECT * FROM tickets WHERE channel_id = ? AND status = 'open'", (channel_id,)
        )
        if not row:
            return None
        await self.conn.execute(
            "UPDATE tickets SET status = 'closed' WHERE channel_id = ?", (channel_id,)
        )
        await self.conn.commit()
        return dict(row)

    async def get_ticket_by_channel(self, channel_id: int) -> dict[str, Any] | None:
        row = await self._fetchone("SELECT * FROM tickets WHERE channel_id = ?", (channel_id,))
        return dict(row) if row else None

    async def get_module_flags(self, guild_id: int) -> dict[str, Any]:
        row = await self._fetchone("SELECT * FROM guild_settings WHERE guild_id = ?", (guild_id,))
        if not row:
            return {}
        d = dict(row)
        return {
            "module_economy": d.get("module_economy", 1),
            "module_fun": d.get("module_fun", 1),
            "module_moderation": d.get("module_moderation", 1),
            "module_leveling": d.get("module_leveling", 1),
            "module_tickets": d.get("module_tickets", 1),
            "module_stats": d.get("module_stats", 1),
        }

    async def set_module_flag(self, guild_id: int, name: str, enabled: bool) -> None:
        col = f"module_{name}"
        if col not in (
            "module_economy",
            "module_fun",
            "module_moderation",
            "module_leveling",
            "module_tickets",
            "module_stats",
        ):
            return
        await self.get_or_create_guild_row(guild_id)
        await self.conn.execute(
            f"UPDATE guild_settings SET {col} = ? WHERE guild_id = ?",
            (1 if enabled else 0, guild_id),
        )
        await self.conn.commit()

    # --- Ticket categories ---
    async def add_ticket_category(
        self,
        guild_id: int,
        cat_key: str,
        category_id: int,
        label: str,
        emoji: str | None = None,
    ) -> None:
        await self.conn.execute(
            """
            INSERT INTO ticket_categories (guild_id, cat_key, category_id, label, emoji)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(guild_id, cat_key) DO UPDATE SET
                category_id = excluded.category_id,
                label = excluded.label,
                emoji = excluded.emoji
            """,
            (guild_id, cat_key[:32], category_id, label[:80], emoji),
        )
        await self.conn.commit()

    async def list_ticket_categories(self, guild_id: int) -> list[dict[str, Any]]:
        rows = await self._fetchall(
            "SELECT * FROM ticket_categories WHERE guild_id = ? ORDER BY cat_key",
            (guild_id,),
        )
        return [dict(r) for r in rows]

    async def get_ticket_category(self, guild_id: int, cat_key: str) -> dict[str, Any] | None:
        row = await self._fetchone(
            "SELECT * FROM ticket_categories WHERE guild_id = ? AND cat_key = ?",
            (guild_id, cat_key),
        )
        return dict(row) if row else None

    async def remove_ticket_category(self, guild_id: int, cat_key: str) -> None:
        await self.conn.execute(
            "DELETE FROM ticket_categories WHERE guild_id = ? AND cat_key = ?",
            (guild_id, cat_key),
        )
        await self.conn.commit()

    async def assign_ticket_staff(self, channel_id: int, staff_id: int) -> None:
        await self.conn.execute(
            "UPDATE tickets SET assigned_staff_id = ? WHERE channel_id = ? AND status = 'open'",
            (staff_id, channel_id),
        )
        await self.conn.commit()

    async def set_ticket_settings(
        self,
        guild_id: int,
        category_id: int | None = None,
        support_role_id: int | None = None,
        transcript_channel_id: int | None = None,
    ) -> None:
        """Configurer les paramètres des tickets."""
        await self.conn.execute(
            """
            INSERT INTO ticket_settings (guild_id, category_id, support_role_id, transcript_channel_id)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(guild_id) DO UPDATE SET
                category_id = COALESCE(excluded.category_id, category_id),
                support_role_id = COALESCE(excluded.support_role_id, support_role_id),
                transcript_channel_id = COALESCE(excluded.transcript_channel_id, transcript_channel_id)
            """,
            (guild_id, category_id, support_role_id, transcript_channel_id),
        )
        await self.conn.commit()

    async def get_ticket_by_channel(self, guild_id: int, channel_id: int) -> dict[str, Any] | None:
        """Récupérer un ticket par guild et channel."""
        row = await self._fetchone(
            "SELECT * FROM tickets WHERE guild_id = ? AND channel_id = ?",
            (guild_id, channel_id),
        )
        return dict(row) if row else None

    async def close_ticket(
        self,
        guild_id: int,
        channel_id: int,
        closer_id: int,
    ) -> None:
        """Fermer un ticket."""
        await self.conn.execute(
            """
            UPDATE tickets 
            SET status = 'closed', assigned_staff_id = ?, created_at = ?
            WHERE guild_id = ? AND channel_id = ?
            """,
            (closer_id, _utc_now(), guild_id, channel_id),
        )
        await self.conn.commit()

    async def claim_ticket(self, guild_id: int, channel_id: int, staff_id: int) -> None:
        """Claim un ticket par un staff."""
        await self.conn.execute(
            """
            UPDATE tickets 
            SET assigned_staff_id = ?
            WHERE guild_id = ? AND channel_id = ? AND status = 'open'
            """,
            (staff_id, guild_id, channel_id),
        )
        await self.conn.commit()

    async def save_ticket_transcript(
        self, guild_id: int, channel_id: int, transcript: str
    ) -> None:
        """Sauvegarder le transcript d'un ticket."""
        await self.conn.execute(
            """
            UPDATE tickets 
            SET ticket_log_id = 1
            WHERE guild_id = ? AND channel_id = ?
            """,
            (guild_id, channel_id),
        )
        await self.conn.commit()

    # --- Stats ---
    async def increment_stat(
        self, guild_id: int, day: str, field: str, amount: int = 1
    ) -> None:
        if field not in ("messages", "voice_minutes", "joins"):
            return
        await self.conn.execute(
            f"""
            INSERT INTO guild_stats_daily (guild_id, day, {field}) VALUES (?, ?, ?)
            ON CONFLICT(guild_id, day) DO UPDATE SET
                {field} = guild_stats_daily.{field} + excluded.{field}
            """,
            (guild_id, day, amount),
        )
        await self.conn.commit()

    async def get_stats_range(
        self, guild_id: int, days: list[str]
    ) -> list[dict[str, Any]]:
        if not days:
            return []
        placeholders = ",".join("?" * len(days))
        rows = await self._fetchall(
            f"""
            SELECT * FROM guild_stats_daily
            WHERE guild_id = ? AND day IN ({placeholders})
            ORDER BY day ASC
            """,
            (guild_id, *days),
        )
        return [dict(r) for r in rows]

    # --- Economy cooldowns ---
    async def get_eco_cooldowns(self, guild_id: int, user_id: int) -> dict[str, Any]:
        row = await self._fetchone(
            "SELECT work_last, crime_last, rob_last FROM economy_wallet WHERE guild_id = ? AND user_id = ?",
            (guild_id, user_id),
        )
        if not row:
            return {"work_last": None, "crime_last": None, "rob_last": None}
        return dict(row)

    async def set_eco_cooldown(
        self, guild_id: int, user_id: int, field: str, iso: str
    ) -> None:
        if field not in ("work_last", "crime_last", "rob_last"):
            return
        await self.conn.execute(
            f"""
            INSERT INTO economy_wallet (guild_id, user_id, balance, {field}) VALUES (?, ?, 0, ?)
            ON CONFLICT(guild_id, user_id) DO UPDATE SET {field} = excluded.{field}
            """,
            (guild_id, user_id, iso),
        )
        await self.conn.commit()

    # --- Shop ---
    async def add_shop_item(
        self,
        guild_id: int,
        item_type: str,
        name: str,
        price: int,
        rarity: str = "common",
        role_id: int | None = None,
        xp_boost_percent: int = 0,
        duration_hours: int = 0,
    ) -> int:
        cur = await self.conn.execute(
            """
            INSERT INTO shop_items (
                guild_id, item_type, name, price, rarity, role_id, xp_boost_percent, duration_hours
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                guild_id,
                item_type,
                name[:80],
                price,
                rarity[:16],
                role_id,
                xp_boost_percent,
                duration_hours,
            ),
        )
        await self.conn.commit()
        return int(cur.lastrowid or 0)

    async def list_shop_items(self, guild_id: int, limit: int = 25) -> list[dict[str, Any]]:
        day_seed = datetime.now(timezone.utc).timetuple().tm_yday
        rows = await self._fetchall(
            """
            SELECT * FROM shop_items WHERE guild_id = ? AND in_shop = 1
            ORDER BY (id + ?) % 7, display_order, price LIMIT ?
            """,
            (guild_id, day_seed, limit),
        )
        return [dict(r) for r in rows]

    async def get_shop_item(self, item_id: int) -> dict[str, Any] | None:
        row = await self._fetchone("SELECT * FROM shop_items WHERE id = ?", (item_id,))
        return dict(row) if row else None

    async def delete_shop_item(self, item_id: int, guild_id: int) -> bool:
        cur = await self.conn.execute(
            "DELETE FROM shop_items WHERE id = ? AND guild_id = ?", (item_id, guild_id)
        )
        await self.conn.commit()
        return int(cur.rowcount or 0) > 0

    async def add_inventory(self, guild_id: int, user_id: int, item_id: int, qty: int = 1) -> None:
        await self.conn.execute(
            """
            INSERT INTO user_inventory (guild_id, user_id, item_id, quantity) VALUES (?, ?, ?, ?)
            ON CONFLICT(guild_id, user_id, item_id) DO UPDATE SET
                quantity = user_inventory.quantity + excluded.quantity
            """,
            (guild_id, user_id, item_id, qty),
        )
        await self.conn.commit()

    # --- Boosts ---
    async def get_boost(self, guild_id: int, user_id: int) -> dict[str, Any]:
        row = await self._fetchone(
            "SELECT * FROM user_boosts WHERE guild_id = ? AND user_id = ?",
            (guild_id, user_id),
        )
        if row:
            return dict(row)
        return {"double_xp_until": None}

    async def set_double_xp_until(
        self, guild_id: int, user_id: int, iso: str | None
    ) -> None:
        await self.conn.execute(
            """
            INSERT INTO user_boosts (guild_id, user_id, double_xp_until) VALUES (?, ?, ?)
            ON CONFLICT(guild_id, user_id) DO UPDATE SET double_xp_until = excluded.double_xp_until
            """,
            (guild_id, user_id, iso),
        )
        await self.conn.commit()

    async def has_active_double_xp(self, guild_id: int, user_id: int) -> bool:
        row = await self._fetchone(
            "SELECT double_xp_until FROM user_boosts WHERE guild_id = ? AND user_id = ?",
            (guild_id, user_id),
        )
        if not row or not row["double_xp_until"]:
            return False
        try:
            until = datetime.fromisoformat(
                str(row["double_xp_until"]).replace("Z", "+00:00")
            )
            return until > datetime.now(timezone.utc)
        except ValueError:
            return False

    # --- Achievements ---
    async def bump_achievement(
        self, guild_id: int, user_id: int, key: str, delta: int, threshold: int
    ) -> tuple[int, bool]:
        row = await self._fetchone(
            """
            SELECT progress, unlocked FROM achievement_progress
            WHERE guild_id = ? AND user_id = ? AND ach_key = ?
            """,
            (guild_id, user_id, key),
        )
        prog = int(row["progress"]) if row else 0
        unlocked = bool(row["unlocked"]) if row else False
        if unlocked:
            return prog, False
        prog += delta
        new_unlock = prog >= threshold
        un = 1 if new_unlock else 0
        await self.conn.execute(
            """
            INSERT INTO achievement_progress (guild_id, user_id, ach_key, progress, unlocked)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(guild_id, user_id, ach_key) DO UPDATE SET
                progress = excluded.progress,
                unlocked = CASE WHEN achievement_progress.unlocked = 1 OR excluded.unlocked = 1
                    THEN 1 ELSE 0 END
            """,
            (guild_id, user_id, key, prog, un),
        )
        await self.conn.commit()
        return prog, new_unlock

    async def list_achievements(self, guild_id: int, user_id: int) -> list[dict[str, Any]]:
        rows = await self._fetchall(
            "SELECT * FROM achievement_progress WHERE guild_id = ? AND user_id = ? AND unlocked = 1",
            (guild_id, user_id),
        )
        return [dict(r) for r in rows]

    # --- Daily quests ---
    async def get_quest_row(self, guild_id: int, user_id: int, day: str) -> dict[str, Any]:
        row = await self._fetchone(
            "SELECT * FROM daily_quest_progress WHERE guild_id = ? AND user_id = ? AND day = ?",
            (guild_id, user_id, day),
        )
        if row:
            return dict(row)
        return {
            "msg_count": 0,
            "voice_join": 0,
            "cmd_count": 0,
            "claimed": 0,
        }

    async def bump_quest(
        self, guild_id: int, user_id: int, day: str, field: str, amount: int = 1
    ) -> None:
        if field not in ("msg_count", "voice_join", "cmd_count"):
            return
        await self.conn.execute(
            f"""
            INSERT INTO daily_quest_progress (guild_id, user_id, day, {field})
            VALUES (?, ?, ?, ?)
            ON CONFLICT(guild_id, user_id, day) DO UPDATE SET
                {field} = daily_quest_progress.{field} + excluded.{field}
            """,
            (guild_id, user_id, day, amount),
        )
        await self.conn.commit()

    async def set_quest_claimed(self, guild_id: int, user_id: int, day: str) -> None:
        await self.conn.execute(
            """
            INSERT INTO daily_quest_progress (guild_id, user_id, day, claimed)
            VALUES (?, ?, ?, 1)
            ON CONFLICT(guild_id, user_id, day) DO UPDATE SET claimed = 1
            """,
            (guild_id, user_id, day),
        )
        await self.conn.commit()

    # --- Game stats ---
    async def bump_game_stat(
        self, guild_id: int, user_id: int, field: str, delta: int = 1
    ) -> None:
        allowed = (
            "blackjack_wins",
            "blackjack_losses",
            "roulette_plays",
            "ttt_wins",
            "trivia_score",
        )
        if field not in allowed:
            return
        await self.conn.execute(
            f"""
            INSERT INTO game_stats (guild_id, user_id, {field}) VALUES (?, ?, ?)
            ON CONFLICT(guild_id, user_id) DO UPDATE SET
                {field} = game_stats.{field} + excluded.{field}
            """,
            (guild_id, user_id, delta),
        )
        await self.conn.commit()

    async def get_game_stats(self, guild_id: int, user_id: int) -> dict[str, Any]:
        row = await self._fetchone(
            "SELECT * FROM game_stats WHERE guild_id = ? AND user_id = ?",
            (guild_id, user_id),
        )
        if row:
            return dict(row)
        return {k: 0 for k in ("blackjack_wins", "blackjack_losses", "roulette_plays", "ttt_wins", "trivia_score")}

    async def game_leaderboard(self, guild_id: int, limit: int = 10) -> list[dict[str, Any]]:
        rows = await self._fetchall(
            """
            SELECT user_id, trivia_score, ttt_wins, blackjack_wins FROM game_stats
            WHERE guild_id = ? ORDER BY (trivia_score + ttt_wins * 5 + blackjack_wins * 3) DESC LIMIT ?
            """,
            (guild_id, limit),
        )
        return [dict(r) for r in rows]

    # --- Polls ---
    async def create_poll(
        self,
        guild_id: int,
        channel_id: int,
        message_id: int,
        author_id: int,
        ends_at: str,
        options: list[str],
    ) -> int:
        opts = json.dumps(options)
        cur = await self.conn.execute(
            """
            INSERT INTO polls_data (guild_id, channel_id, message_id, author_id, ends_at, options_json, votes_json)
            VALUES (?, ?, ?, ?, ?, ?, '{}')
            """,
            (guild_id, channel_id, message_id, author_id, ends_at, opts),
        )
        await self.conn.commit()
        return int(cur.lastrowid or 0)

    async def get_poll_by_message(self, message_id: int) -> dict[str, Any] | None:
        row = await self._fetchone(
            "SELECT * FROM polls_data WHERE message_id = ?", (message_id,)
        )
        return dict(row) if row else None

    async def update_poll_votes(self, poll_id: int, votes_json: str) -> None:
        await self.conn.execute(
            "UPDATE polls_data SET votes_json = ? WHERE id = ?", (votes_json, poll_id)
        )
        await self.conn.commit()

    # --- Giveaways ---
    async def create_giveaway(
        self,
        guild_id: int,
        channel_id: int,
        prize: str,
        ends_at: str,
        host_id: int,
        min_level: int = 0,
        required_role_id: int | None = None,
    ) -> int:
        cur = await self.conn.execute(
            """
            INSERT INTO giveaways_data (
                guild_id, channel_id, prize, ends_at, host_id, min_level, required_role_id
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (guild_id, channel_id, prize[:200], ends_at, host_id, min_level, required_role_id),
        )
        await self.conn.commit()
        return int(cur.lastrowid or 0)

    async def set_giveaway_message(self, gid: int, message_id: int) -> None:
        await self.conn.execute(
            "UPDATE giveaways_data SET message_id = ? WHERE id = ?", (message_id, gid)
        )
        await self.conn.commit()

    async def get_giveaway_by_message(self, message_id: int) -> dict[str, Any] | None:
        row = await self._fetchone(
            "SELECT * FROM giveaways_data WHERE message_id = ? AND ended = 0", (message_id,)
        )
        return dict(row) if row else None

    async def giveaway_add_entry(self, giveaway_id: int, user_id: int) -> None:
        await self.conn.execute(
            "INSERT OR IGNORE INTO giveaway_entry (giveaway_id, user_id) VALUES (?, ?)",
            (giveaway_id, user_id),
        )
        await self.conn.commit()

    async def giveaway_entries(self, giveaway_id: int) -> list[int]:
        rows = await self._fetchall(
            "SELECT user_id FROM giveaway_entry WHERE giveaway_id = ?", (giveaway_id,)
        )
        return [r["user_id"] for r in rows]

    async def giveaway_blacklist_add(self, giveaway_id: int, user_id: int) -> None:
        await self.conn.execute(
            "INSERT OR IGNORE INTO giveaway_bl (giveaway_id, user_id) VALUES (?, ?)",
            (giveaway_id, user_id),
        )
        await self.conn.commit()

    async def giveaway_is_bl(self, giveaway_id: int, user_id: int) -> bool:
        row = await self._fetchone(
            "SELECT 1 FROM giveaway_bl WHERE giveaway_id = ? AND user_id = ?",
            (giveaway_id, user_id),
        )
        return row is not None

    async def end_giveaway(self, giveaway_id: int, winner_id: int | None) -> None:
        await self.conn.execute(
            "UPDATE giveaways_data SET ended = 1, winner_id = ? WHERE id = ?",
            (winner_id, giveaway_id),
        )
        await self.conn.commit()

    async def due_giveaways(self, now_iso: str) -> list[dict[str, Any]]:
        rows = await self._fetchall(
            "SELECT * FROM giveaways_data WHERE ended = 0 AND ends_at <= ?", (now_iso,)
        )
        return [dict(r) for r in rows]

    async def get_giveaway_row_by_message(self, message_id: int) -> dict[str, Any] | None:
        row = await self._fetchone(
            "SELECT * FROM giveaways_data WHERE message_id = ?", (message_id,)
        )
        return dict(row) if row else None

    # --- Server events ---
    async def create_server_event(
        self,
        guild_id: int,
        title: str,
        description: str | None,
        starts_at: str,
        announce_channel_id: int | None,
        reminder_minutes_before: int,
    ) -> int:
        cur = await self.conn.execute(
            """
            INSERT INTO server_events (
                guild_id, title, description, starts_at, announce_channel_id, reminder_minutes_before
            ) VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                guild_id,
                title[:120],
                (description or "")[:2000],
                starts_at,
                announce_channel_id,
                reminder_minutes_before,
            ),
        )
        await self.conn.commit()
        return int(cur.lastrowid or 0)

    async def set_event_message(self, event_id: int, message_id: int) -> None:
        await self.conn.execute(
            "UPDATE server_events SET message_id = ? WHERE id = ?", (message_id, event_id)
        )
        await self.conn.commit()

    async def list_events_pending_reminder(self) -> list[dict[str, Any]]:
        rows = await self._fetchall(
            "SELECT * FROM server_events WHERE reminder_sent = 0", ()
        )
        return [dict(r) for r in rows]

    async def mark_event_reminder(self, event_id: int) -> None:
        await self.conn.execute(
            "UPDATE server_events SET reminder_sent = 1 WHERE id = ?", (event_id,)
        )
        await self.conn.commit()

    # --- Temp VC ---
    async def get_temp_vc_settings(self, guild_id: int) -> dict[str, Any] | None:
        row = await self._fetchone(
            "SELECT * FROM temp_vc_settings WHERE guild_id = ?", (guild_id,)
        )
        return dict(row) if row else None

    async def set_temp_vc_settings(
        self, guild_id: int, hub_channel_id: int, category_id: int
    ) -> None:
        await self.conn.execute(
            """
            INSERT INTO temp_vc_settings (guild_id, hub_channel_id, category_id) VALUES (?, ?, ?)
            ON CONFLICT(guild_id) DO UPDATE SET
                hub_channel_id = excluded.hub_channel_id,
                category_id = excluded.category_id
            """,
            (guild_id, hub_channel_id, category_id),
        )
        await self.conn.commit()

    async def register_temp_vc(
        self, channel_id: int, guild_id: int, owner_id: int, user_limit: int
    ) -> None:
        await self.conn.execute(
            """
            INSERT INTO temp_vc_channel (channel_id, guild_id, owner_id, user_limit)
            VALUES (?, ?, ?, ?)
            """,
            (channel_id, guild_id, owner_id, user_limit),
        )
        await self.conn.commit()

    async def get_temp_vc(self, channel_id: int) -> dict[str, Any] | None:
        row = await self._fetchone(
            "SELECT * FROM temp_vc_channel WHERE channel_id = ?", (channel_id,)
        )
        return dict(row) if row else None

    async def unregister_temp_vc(self, channel_id: int) -> None:
        await self.conn.execute(
            "DELETE FROM temp_vc_channel WHERE channel_id = ?", (channel_id,)
        )
        await self.conn.commit()

    # --- FAQ & AI settings ---
    async def add_faq(self, guild_id: int, trigger_word: str, response: str) -> None:
        await self.conn.execute(
            """
            INSERT INTO faq_entries (guild_id, trigger_word, response) VALUES (?, ?, ?)
            ON CONFLICT(guild_id, trigger_word) DO UPDATE SET response = excluded.response
            """,
            (guild_id, trigger_word.lower()[:40], response[:1900]),
        )
        await self.conn.commit()

    async def list_faq(self, guild_id: int) -> list[dict[str, Any]]:
        rows = await self._fetchall(
            "SELECT * FROM faq_entries WHERE guild_id = ?", (guild_id,)
        )
        return [dict(r) for r in rows]

    # === MISSING METHODS - ADDED FOR ECONOMY & LEVELING ===
    
    async def get_user_inventory(self, guild_id: int, user_id: int) -> list[tuple[int, int]]:
        """Get user's inventory items: [(item_id, quantity), ...]"""
        rows = await self._fetchall(
            "SELECT item_id, quantity FROM user_inventory WHERE guild_id = ? AND user_id = ?",
            (guild_id, user_id)
        )
        return [(row["item_id"], row["quantity"]) for row in rows]
    
    async def get_mention_boosts(self, guild_id: int) -> list[tuple[int, float]]:
        """Get XP boost multipliers for roles: [(role_id, multiplier), ...]"""
        rows = await self._fetchall(
            "SELECT role_id, xp_boost_percent FROM shop_items WHERE guild_id = ? AND item_type = 'role_boost'",
            (guild_id,)
        )
        return [(row["role_id"], 1.0 + (row["xp_boost_percent"] / 100.0)) for row in rows if row["role_id"]]
    
    async def get_top_wallets(self, guild_id: int, limit: int = 10) -> list[dict[str, Any]]:
        """Alias for economy_leaderboard for backwards compatibility"""
        return await self.economy_leaderboard(guild_id, limit)

    async def get_ai_settings(self, guild_id: int) -> dict[str, Any]:
        row = await self._fetchone(
            "SELECT * FROM guild_ai_settings WHERE guild_id = ?", (guild_id,)
        )
        if row:
            return dict(row)
        return {
            "server_rules_context": None,
            "mod_ai_enabled": 0,
            "mod_action": "flag",
            "mod_notify_channel_id": None,
            "summary_messages_trigger": 100,
        }

    async def upsert_ai_settings(self, guild_id: int, **fields: Any) -> None:
        base = await self.get_ai_settings(guild_id)
        for k, v in fields.items():
            base[k] = v
        await self.conn.execute(
            """
            INSERT INTO guild_ai_settings (
                guild_id, server_rules_context, mod_ai_enabled, mod_action,
                mod_notify_channel_id, summary_messages_trigger
            ) VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(guild_id) DO UPDATE SET
                server_rules_context = excluded.server_rules_context,
                mod_ai_enabled = excluded.mod_ai_enabled,
                mod_action = excluded.mod_action,
                mod_notify_channel_id = excluded.mod_notify_channel_id,
                summary_messages_trigger = excluded.summary_messages_trigger
            """,
            (
                guild_id,
                base.get("server_rules_context"),
                int(base.get("mod_ai_enabled") or 0),
                base.get("mod_action") or "flag",
                base.get("mod_notify_channel_id"),
                int(base.get("summary_messages_trigger") or 100),
            ),
        )
        await self.conn.commit()

    async def add_voice_active_seconds(
        self, guild_id: int, user_id: int, seconds: int
    ) -> None:
        await self.conn.execute(
            """
            INSERT INTO level_data (guild_id, user_id, voice_active_seconds) VALUES (?, ?, ?)
            ON CONFLICT(guild_id, user_id) DO UPDATE SET
                voice_active_seconds = level_data.voice_active_seconds + excluded.voice_active_seconds
            """,
            (guild_id, user_id, seconds),
        )
        await self.conn.commit()
    # --- Level Rewards (auto-role on level-up) ---
    async def add_level_reward(self, guild_id: int, level: int, role_id: int) -> None:
        await self.conn.execute(
            """
            INSERT INTO level_rewards (guild_id, level, role_id) VALUES (?, ?, ?)
            ON CONFLICT(guild_id, level) DO UPDATE SET role_id = excluded.role_id
            """,
            (guild_id, max(1, level), role_id),
        )
        await self.conn.commit()

    async def get_level_rewards(self, guild_id: int) -> list[tuple[int, int]]:
        rows = await self._fetchall(
            "SELECT level, role_id FROM level_rewards WHERE guild_id = ? ORDER BY level ASC",
            (guild_id,),
        )
        return [(r["level"], r["role_id"]) for r in rows]

    async def get_level_reward_role(self, guild_id: int, level: int) -> int | None:
        row = await self._fetchone(
            "SELECT role_id FROM level_rewards WHERE guild_id = ? AND level = ?",
            (guild_id, level),
        )
        return row["role_id"] if row else None

    # --- Ticket Types (custom flexible types) ---
    async def add_ticket_type(self, guild_id: int, name: str, emoji: str) -> None:
        await self.conn.execute(
            """
            INSERT INTO ticket_types (guild_id, name, emoji) VALUES (?, ?, ?)
            ON CONFLICT(guild_id, name) DO UPDATE SET emoji = excluded.emoji
            """,
            (guild_id, name[:50], emoji[:10]),
        )
        await self.conn.commit()

    async def get_ticket_types(self, guild_id: int) -> list[tuple[str, str]]:
        rows = await self._fetchall(
            "SELECT name, emoji FROM ticket_types WHERE guild_id = ? ORDER BY name ASC",
            (guild_id,),
        )
        return [(r["name"], r["emoji"]) for r in rows]

    async def remove_ticket_type(self, guild_id: int, name: str) -> None:
        await self.conn.execute(
            "DELETE FROM ticket_types WHERE guild_id = ? AND name = ?",
            (guild_id, name),
        )
        await self.conn.commit()

    # --- Config Reset ---
    async def reset_guild_config(self, guild_id: int) -> None:
        """Permanently delete all guild-specific settings."""
        await self.conn.execute("DELETE FROM guild_settings WHERE guild_id = ?", (guild_id,))
        await self.conn.execute("DELETE FROM economy_config WHERE guild_id = ?", (guild_id,))
        await self.conn.execute("DELETE FROM economy_wallet WHERE guild_id = ?", (guild_id,))
        await self.conn.execute("DELETE FROM level_rewards WHERE guild_id = ?", (guild_id,))
        await self.conn.execute("DELETE FROM ticket_types WHERE guild_id = ?", (guild_id,))
        await self.conn.execute("DELETE FROM faq_entries WHERE guild_id = ?", (guild_id,))
        await self.conn.execute("DELETE FROM ticket_settings WHERE guild_id = ?", (guild_id,))
        await self.conn.commit()

    async def add_level_reward(self, guild_id: int, level: int, role_id: int) -> None:
        await self.conn.execute(
            """
            INSERT INTO level_rewards (guild_id, level, role_id) VALUES (?, ?, ?)
            ON CONFLICT(guild_id, level) DO UPDATE SET role_id = excluded.role_id
            """,
            (guild_id, max(1, level), role_id),
        )
        await self.conn.commit()

    async def get_level_rewards(self, guild_id: int) -> list[tuple[int, int]]:
        rows = await self._fetchall(
            "SELECT level, role_id FROM level_rewards WHERE guild_id = ? ORDER BY level ASC",
            (guild_id,),
        )
        return [(r["level"], r["role_id"]) for r in rows]

    async def get_level_reward_role(self, guild_id: int, level: int) -> int | None:
        row = await self._fetchone(
            "SELECT role_id FROM level_rewards WHERE guild_id = ? AND level = ?",
            (guild_id, level),
        )
        return row["role_id"] if row else None

    # --- Ticket Types (custom flexible types) ---
    async def add_ticket_type(self, guild_id: int, name: str, emoji: str) -> None:
        await self.conn.execute(
            """
            INSERT INTO ticket_types (guild_id, name, emoji) VALUES (?, ?, ?)
            ON CONFLICT(guild_id, name) DO UPDATE SET emoji = excluded.emoji
            """,
            (guild_id, name[:50], emoji[:10]),
        )
        await self.conn.commit()

    async def get_ticket_types(self, guild_id: int) -> list[tuple[str, str]]:
        rows = await self._fetchall(
            "SELECT name, emoji FROM ticket_types WHERE guild_id = ? ORDER BY name ASC",
            (guild_id,),
        )
        return [(r["name"], r["emoji"]) for r in rows]

    async def remove_ticket_type(self, guild_id: int, name: str) -> None:
        await self.conn.execute(
            "DELETE FROM ticket_types WHERE guild_id = ? AND name = ?",
            (guild_id, name),
        )
        await self.conn.commit()

    # --- Config Reset ---
    async def reset_guild_config(self, guild_id: int) -> None:
        """Permanently delete all guild-specific settings."""
        await self.conn.execute("DELETE FROM guild_settings WHERE guild_id = ?", (guild_id,))
        await self.conn.execute("DELETE FROM economy_config WHERE guild_id = ?", (guild_id,))
        await self.conn.execute("DELETE FROM economy_wallet WHERE guild_id = ?", (guild_id,))
        await self.conn.execute("DELETE FROM level_rewards WHERE guild_id = ?", (guild_id,))
        await self.conn.execute("DELETE FROM ticket_types WHERE guild_id = ?", (guild_id,))
        await self.conn.execute("DELETE FROM faq_entries WHERE guild_id = ?", (guild_id,))
        await self.conn.execute("DELETE FROM ticket_settings WHERE guild_id = ?", (guild_id,))
        await self.conn.commit()


