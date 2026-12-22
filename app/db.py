"""SQLite persistence for top-up requests: audit trail + idempotency guard.

A single small table, plain sqlite3 (no ORM needed). The request must survive
bot restarts because manual card-to-card review can take hours/days, and the
atomic pending->approved/rejected flip is what stops a double-tapped Approve
button from double-crediting an admin's traffic balance.
"""

from __future__ import annotations

import os
import random
import sqlite3
from dataclasses import dataclass
from datetime import datetime, timezone

from .config import settings


def _connect() -> sqlite3.Connection:
    directory = os.path.dirname(settings.sqlite_path)
    if directory:
        os.makedirs(directory, exist_ok=True)
    conn = sqlite3.connect(settings.sqlite_path)
    conn.row_factory = sqlite3.Row
    return conn


def _ensure_column(conn: sqlite3.Connection, table: str, column: str, ddl: str) -> None:
    """Add a column to an already-created table. There are no migrations here,
    so this is what lets an existing deployment pick up new columns on restart."""
    existing = [r["name"] for r in conn.execute(f"PRAGMA table_info({table})")]
    if column not in existing:
        conn.execute(f"ALTER TABLE {table} ADD COLUMN {column} {ddl}")


def init_db() -> None:
    with _connect() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS topup_requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                admin_telegram_id INTEGER NOT NULL,
                admin_username TEXT,
                requested_gb REAL NOT NULL,
                toman_amount INTEGER NOT NULL,
                receipt_path TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending',
                reviewed_by INTEGER,
                reject_reason TEXT,
                created_at TEXT NOT NULL,
                reviewed_at TEXT
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS bot_users (
                telegram_id INTEGER PRIMARY KEY,
                username TEXT,
                full_name TEXT,
                first_seen TEXT NOT NULL,
                last_seen TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS bot_settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS password_requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                admin_telegram_id INTEGER NOT NULL,
                admin_username TEXT,
                new_password TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending',
                created_at TEXT NOT NULL,
                applied_at TEXT,
                applied_by INTEGER
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS weekly_payment (
                username TEXT PRIMARY KEY,
                enabled INTEGER NOT NULL DEFAULT 0
            )
            """
        )
        # Money belongs to the person, so the wallet is keyed by Telegram ID —
        # unlike debts, which are per-panel because traffic is per-panel.
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS wallets (
                telegram_id INTEGER PRIMARY KEY,
                balance INTEGER NOT NULL DEFAULT 0,
                updated_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS debts (
                username TEXT PRIMARY KEY,
                telegram_id INTEGER,
                amount INTEGER NOT NULL DEFAULT 0,
                updated_at TEXT NOT NULL
            )
            """
        )
        # Manual invoices: ad-hoc charges for services given outside the panel
        # flow, so they carry their own description and deadline and are not
        # tied to any panel.
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS invoices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                telegram_id INTEGER NOT NULL,
                amount INTEGER NOT NULL,
                description TEXT,
                due_at TEXT,
                status TEXT NOT NULL DEFAULT 'pending',
                created_at TEXT NOT NULL,
                paid_at TEXT,
                last_reminded_date TEXT
            )
            """
        )
        # One row per panel per day. Both figures are needed because remaining
        # traffic also goes *up* when a panel is topped up, so consumption can
        # only be derived by comparing it against the granted total.
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS traffic_history (
                username TEXT NOT NULL,
                date TEXT NOT NULL,
                traffic_bytes INTEGER NOT NULL,
                initial_bytes INTEGER NOT NULL,
                PRIMARY KEY (username, date)
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS traffic_warnings (
                username TEXT PRIMARY KEY,
                last_bucket TEXT NOT NULL,
                notified_at TEXT NOT NULL
            )
            """
        )
        # Every sale as it happens. None of the payment paths leave a usable
        # trail by themselves: a card sale is only an approved receipt, a wallet
        # sale moves two balances, and weekly credit becomes a debt that vanishes
        # once it is settled.
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS sales (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                telegram_id INTEGER,
                username TEXT,
                gb REAL NOT NULL DEFAULT 0,
                amount INTEGER NOT NULL DEFAULT 0,
                method TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        # Panels locked for non-payment. The password that was in force before
        # the lock is kept here because that is the only copy once the panel's
        # own record has been overwritten with the lock password — without it a
        # customer who pays can never be given their panel back as it was.
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS suspensions (
                username TEXT PRIMARY KEY,
                telegram_id INTEGER NOT NULL,
                previous_password TEXT NOT NULL,
                suspended_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS tutorials (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                content_type TEXT NOT NULL,
                text TEXT,
                file_id TEXT,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS gift_codes (
                code TEXT PRIMARY KEY,
                gb REAL NOT NULL,
                created_at TEXT NOT NULL,
                created_by INTEGER,
                redeemed_by INTEGER,
                redeemed_at TEXT,
                username TEXT
            )
            """
        )
        # Everyone who entered a code after it was won, once each. Superseded by
        # gift_code_log; kept so its rows can be carried over.
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS gift_code_attempts (
                code TEXT NOT NULL,
                telegram_id INTEGER NOT NULL,
                attempted_at TEXT NOT NULL,
                PRIMARY KEY (code, telegram_id)
            )
            """
        )
        # Everyone who entered a code — winner, late, owing — once per person,
        # for the superadmin's report and the late arrivals' place in the queue.
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS gift_code_log (
                code TEXT NOT NULL,
                telegram_id INTEGER NOT NULL,
                name TEXT,
                first_at TEXT NOT NULL,
                last_at TEXT NOT NULL,
                outcome TEXT NOT NULL,
                debt INTEGER NOT NULL DEFAULT 0,
                tries INTEGER NOT NULL DEFAULT 1,
                PRIMARY KEY (code, telegram_id)
            )
            """
        )

        # A panel a reseller asked for, waiting for its traffic to be paid for:
        # it is only made, with that traffic, once the payment goes through
        # (see bot/subpanels.py). The password waits here until then.
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS pending_subpanels (
                username TEXT PRIMARY KEY,
                telegram_id INTEGER NOT NULL,
                source TEXT NOT NULL,
                password TEXT NOT NULL,
                white_label INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL
            )
            """
        )

        # The cards customers pay to, and which one each customer was given.
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS cards (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                number TEXT NOT NULL UNIQUE,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS card_assignments (
                telegram_id INTEGER PRIMARY KEY,
                card_id INTEGER NOT NULL
            )
            """
        )
        # The single card of before there could be several becomes the first of
        # them. Moved rather than copied, so deleting it later isn't undone by
        # the next restart.
        row = conn.execute("SELECT value FROM bot_settings WHERE key = 'card_number'").fetchone()
        if row:
            if row["value"].strip():
                conn.execute(
                    "INSERT OR IGNORE INTO cards (number, created_at) VALUES (?, ?)",
                    (row["value"].strip(), datetime.now(timezone.utc).isoformat()),
                )
            conn.execute("DELETE FROM bot_settings WHERE key = 'card_number'")

        # Servers the bot manages over SSH: sales bots are installed on them,
        # Backhaul monitors are read from them.
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS servers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                host TEXT NOT NULL,
                port INTEGER NOT NULL DEFAULT 22,
                username TEXT NOT NULL DEFAULT 'root',
                secret TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )

        # Columns added after the tables above first shipped. These must run last,
        # once every CREATE TABLE has been applied, so a fresh database has
        # something to alter.
        # 'topup' = buying traffic; 'settlement' = paying off a weekly-credit debt;
        # 'wallet' = topping up the wallet itself.
        _ensure_column(conn, "topup_requests", "kind", "TEXT NOT NULL DEFAULT 'topup'")
        # Cached last-known linkage, so building a menu never needs a network call.
        _ensure_column(conn, "bot_users", "is_linked", "INTEGER NOT NULL DEFAULT 0")
        # A tutorial either carries its own content or points at a channel post.
        _ensure_column(conn, "tutorials", "source_chat_id", "INTEGER")
        _ensure_column(conn, "tutorials", "source_message_id", "INTEGER")
        # When a debt passed its settlement date unpaid — drives daily chasing.
        _ensure_column(conn, "debts", "overdue_since", "TEXT")
        # 'unpaid' = locked by the weekly-credit rule and released by paying;
        # 'manual' = locked by hand, and only ever released by hand.
        _ensure_column(conn, "suspensions", "reason", "TEXT NOT NULL DEFAULT 'unpaid'")
        # Links a settlement receipt back to the manual invoice it pays off.
        _ensure_column(conn, "topup_requests", "invoice_id", "INTEGER")
        # When a non-payment warning was last sent for a bill, so the open list
        # can show it and nobody gets warned twice by accident.
        _ensure_column(conn, "invoices", "last_warned_at", "TEXT")
        # What has come in against an invoice so far; it stays open until this
        # reaches the amount.
        _ensure_column(conn, "invoices", "paid_amount", "INTEGER NOT NULL DEFAULT 0")
        # 1: the customer's panels lock the moment this invoice's deadline
        # passes unpaid (see bot/enforcement.py). Only invoices issued since
        # this shipped carry it; older ones keep their old, lock-free terms.
        _ensure_column(conn, "invoices", "locks", "INTEGER NOT NULL DEFAULT 0")
        _ensure_column(conn, "debts", "last_warned_at", "TEXT")
        # Traffic given free on top of what a festival receipt paid for.
        _ensure_column(conn, "topup_requests", "bonus_gb", "REAL NOT NULL DEFAULT 0")
        # A won code taken down by the superadmin: hidden and no longer
        # enterable, but kept, since it is what stops its winner winning twice.
        _ensure_column(conn, "gift_codes", "deleted", "INTEGER NOT NULL DEFAULT 0")
        # A condition on a code: the person entering it must have a panel with
        # at least this much traffic left. 0 for none.
        _ensure_column(conn, "gift_codes", "min_gb", "REAL NOT NULL DEFAULT 0")
        # The most traffic left on any of their panels when they entered it.
        _ensure_column(conn, "gift_code_log", "best_gb", "REAL")

        # Codes entered before the log existed: their winners and late arrivals.
        conn.execute(
            """
            INSERT OR IGNORE INTO gift_code_log (code, telegram_id, first_at, last_at, outcome)
            SELECT code, redeemed_by, redeemed_at, redeemed_at, 'won'
            FROM gift_codes WHERE redeemed_by IS NOT NULL
            """
        )
        conn.execute(
            """
            INSERT OR IGNORE INTO gift_code_log (code, telegram_id, first_at, last_at, outcome)
            SELECT code, telegram_id, attempted_at, attempted_at, 'late' FROM gift_code_attempts
            """
        )

    # Outside the transaction above: it opens its own connection.
    backfill_sales_from_requests()


@dataclass
class TopupRequest:
    id: int
    admin_telegram_id: int
    admin_username: str | None
    requested_gb: float
    toman_amount: int
    receipt_path: str
    status: str
    reviewed_by: int | None
    reject_reason: str | None
    created_at: str
    reviewed_at: str | None
    kind: str = "topup"
    invoice_id: int | None = None
    bonus_gb: float = 0


def create_request(
    *,
    admin_telegram_id: int,
    admin_username: str | None,
    requested_gb: float,
    toman_amount: int,
    receipt_path: str,
    kind: str = "topup",
    invoice_id: int | None = None,
    bonus_gb: float = 0,
) -> int:
    now = datetime.now(timezone.utc).isoformat()
    with _connect() as conn:
        cur = conn.execute(
            """
            INSERT INTO topup_requests
                (admin_telegram_id, admin_username, requested_gb, toman_amount, receipt_path,
                 status, created_at, kind, invoice_id, bonus_gb)
            VALUES (?, ?, ?, ?, ?, 'pending', ?, ?, ?, ?)
            """,
            (
                admin_telegram_id,
                admin_username,
                requested_gb,
                toman_amount,
                receipt_path,
                now,
                kind,
                invoice_id,
                bonus_gb,
            ),
        )
        return cur.lastrowid


def get_request(request_id: int) -> TopupRequest | None:
    with _connect() as conn:
        row = conn.execute(
            "SELECT * FROM topup_requests WHERE id = ?", (request_id,)
        ).fetchone()
        return TopupRequest(**dict(row)) if row else None


def mark_reviewed(
    request_id: int, *, status: str, reviewed_by: int, reason: str | None = None
) -> bool:
    """Atomically flip a pending request to approved/rejected.

    Returns False (no-op) if the request was already handled — this is the
    guard against a redelivered/double-tapped callback double-crediting traffic.
    """
    now = datetime.now(timezone.utc).isoformat()
    with _connect() as conn:
        cur = conn.execute(
            """
            UPDATE topup_requests
            SET status = ?, reviewed_by = ?, reviewed_at = ?, reject_reason = ?
            WHERE id = ? AND status = 'pending'
            """,
            (status, reviewed_by, now, reason, request_id),
        )
        return cur.rowcount == 1


def adjust_pending_request(request_id: int, *, amount: int, kind: str) -> bool:
    """Change what a receipt is worth before it is approved — the money that
    actually arrived rather than what the customer said they sent. Only while it
    is still pending; False if it was handled in the meantime."""
    with _connect() as conn:
        cur = conn.execute(
            "UPDATE topup_requests SET toman_amount = ?, kind = ? WHERE id = ? AND status = 'pending'",
            (amount, kind, request_id),
        )
        return cur.rowcount == 1


def revert_to_pending(request_id: int) -> None:
    """Roll back to pending if the panel API call failed after approval was recorded locally."""
    with _connect() as conn:
        conn.execute(
            "UPDATE topup_requests SET status = 'pending', reviewed_by = NULL, reviewed_at = NULL WHERE id = ?",
            (request_id,),
        )


def user_exists(telegram_id: int) -> bool:
    with _connect() as conn:
        row = conn.execute(
            "SELECT 1 FROM bot_users WHERE telegram_id = ?", (telegram_id,)
        ).fetchone()
        return row is not None


def upsert_user(telegram_id: int, username: str | None, full_name: str | None) -> None:
    """Record/refresh a bot user's info — needed so a superadmin can message them later."""
    now = datetime.now(timezone.utc).isoformat()
    with _connect() as conn:
        conn.execute(
            """
            INSERT INTO bot_users (telegram_id, username, full_name, first_seen, last_seen)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(telegram_id) DO UPDATE SET
                username = excluded.username,
                full_name = excluded.full_name,
                last_seen = excluded.last_seen
            """,
            (telegram_id, username, full_name, now, now),
        )


def ensure_user(telegram_id: int) -> None:
    """Make sure a row exists without touching a name we may already know —
    used when we learn of someone from a superadmin action rather than a /start."""
    now = datetime.now(timezone.utc).isoformat()
    with _connect() as conn:
        conn.execute(
            """
            INSERT INTO bot_users (telegram_id, username, full_name, first_seen, last_seen)
            VALUES (?, NULL, NULL, ?, ?)
            ON CONFLICT(telegram_id) DO NOTHING
            """,
            (telegram_id, now, now),
        )


def list_pending_requests() -> list[TopupRequest]:
    with _connect() as conn:
        rows = conn.execute(
            "SELECT * FROM topup_requests WHERE status = 'pending' ORDER BY created_at"
        ).fetchall()
        return [TopupRequest(**dict(row)) for row in rows]


def record_suspension(
    username: str, telegram_id: int, previous_password: str, reason: str = "unpaid"
) -> None:
    """Remembers a locked panel and the password to put back. Never overwrites
    an existing row: a second lock would otherwise store the lock password as
    the one to restore, stranding the customer on it for good."""
    now = datetime.now(timezone.utc).isoformat()
    with _connect() as conn:
        conn.execute(
            "INSERT OR IGNORE INTO suspensions "
            "(username, telegram_id, previous_password, suspended_at, reason) VALUES (?, ?, ?, ?, ?)",
            (username, telegram_id, previous_password, now, reason),
        )


def list_suspensions(telegram_id: int | None = None, reason: str | None = None) -> list[dict]:
    query = "SELECT * FROM suspensions WHERE 1=1"
    params: list = []
    if telegram_id is not None:
        query += " AND telegram_id = ?"
        params.append(telegram_id)
    if reason is not None:
        query += " AND reason = ?"
        params.append(reason)
    with _connect() as conn:
        rows = conn.execute(query + " ORDER BY suspended_at", params).fetchall()
        return [dict(r) for r in rows]


def get_suspension(username: str) -> dict | None:
    with _connect() as conn:
        row = conn.execute("SELECT * FROM suspensions WHERE username = ?", (username,)).fetchone()
        return dict(row) if row else None


def clear_suspension(username: str) -> None:
    with _connect() as conn:
        conn.execute("DELETE FROM suspensions WHERE username = ?", (username,))


def is_suspended(username: str) -> bool:
    with _connect() as conn:
        return (
            conn.execute(
                "SELECT 1 FROM suspensions WHERE username = ?", (username,)
            ).fetchone()
            is not None
        )


def get_setting(key: str) -> str | None:
    with _connect() as conn:
        row = conn.execute("SELECT value FROM bot_settings WHERE key = ?", (key,)).fetchone()
        return row["value"] if row else None


def set_setting(key: str, value: str) -> None:
    with _connect() as conn:
        conn.execute(
            """
            INSERT INTO bot_settings (key, value) VALUES (?, ?)
            ON CONFLICT(key) DO UPDATE SET value = excluded.value
            """,
            (key, value),
        )


# ---- cards customers pay to (bot/cards.py) -----------------------------------


@dataclass
class Card:
    id: int
    number: str
    # How many customers have been given this card.
    users: int


def list_cards() -> list[Card]:
    with _connect() as conn:
        rows = conn.execute(
            """
            SELECT c.id, c.number, COUNT(a.telegram_id) AS users
            FROM cards c LEFT JOIN card_assignments a ON a.card_id = c.id
            GROUP BY c.id ORDER BY c.id
            """
        ).fetchall()
        return [Card(**dict(r)) for r in rows]


def add_card(number: str) -> bool:
    """False if this card is already on the list."""
    now = datetime.now(timezone.utc).isoformat()
    with _connect() as conn:
        cur = conn.execute(
            "INSERT OR IGNORE INTO cards (number, created_at) VALUES (?, ?)", (number, now)
        )
        return cur.rowcount == 1


def replace_first_card(number: str) -> None:
    """For a Nexra panel that only knows of one card: change the first one (its
    customers follow it), or remove it when given nothing."""
    cards = list_cards()
    if not number:
        if cards:
            delete_card(cards[0].id)
    elif not cards:
        add_card(number)
    elif all(c.number != number for c in cards):
        with _connect() as conn:
            conn.execute("UPDATE cards SET number = ? WHERE id = ?", (number, cards[0].id))


def delete_card(card_id: int) -> bool:
    """Its customers are given another card the next time they pay."""
    with _connect() as conn:
        conn.execute("DELETE FROM card_assignments WHERE card_id = ?", (card_id,))
        return conn.execute("DELETE FROM cards WHERE id = ?", (card_id,)).rowcount == 1


def reshuffle_cards() -> None:
    """Forget who has which card; everyone draws again at their next payment."""
    with _connect() as conn:
        conn.execute("DELETE FROM card_assignments")


def card_for(telegram_id: int) -> str | None:
    """The card given to this customer, drawing one the first time. Drawn from
    the cards with the fewest customers, so the split stays even."""
    with _connect() as conn:
        row = conn.execute(
            "SELECT c.number FROM card_assignments a JOIN cards c ON c.id = a.card_id "
            "WHERE a.telegram_id = ?",
            (telegram_id,),
        ).fetchone()
    if row:
        return row["number"]
    cards = list_cards()
    if not cards:
        return None
    fewest = min(c.users for c in cards)
    card = random.choice([c for c in cards if c.users == fewest])
    with _connect() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO card_assignments (telegram_id, card_id) VALUES (?, ?)",
            (telegram_id, card.id),
        )
    return card.number


@dataclass
class PasswordRequest:
    id: int
    admin_telegram_id: int
    admin_username: str | None
    new_password: str
    status: str
    created_at: str
    applied_at: str | None
    applied_by: int | None


def create_password_request(
    *, admin_telegram_id: int, admin_username: str | None, new_password: str
) -> int:
    now = datetime.now(timezone.utc).isoformat()
    with _connect() as conn:
        cur = conn.execute(
            """
            INSERT INTO password_requests
                (admin_telegram_id, admin_username, new_password, status, created_at)
            VALUES (?, ?, ?, 'pending', ?)
            """,
            (admin_telegram_id, admin_username, new_password, now),
        )
        return cur.lastrowid


def get_password_request(request_id: int) -> PasswordRequest | None:
    with _connect() as conn:
        row = conn.execute(
            "SELECT * FROM password_requests WHERE id = ?", (request_id,)
        ).fetchone()
        return PasswordRequest(**dict(row)) if row else None


def mark_password_applied(request_id: int, *, applied_by: int | None) -> bool:
    """Atomically flip a pending password request to applied.

    Returns False (no-op) if it was already applied — the guard against a
    double-tapped confirm re-sending the panel update.
    """
    now = datetime.now(timezone.utc).isoformat()
    with _connect() as conn:
        cur = conn.execute(
            """
            UPDATE password_requests
            SET status = 'applied', applied_at = ?, applied_by = ?
            WHERE id = ? AND status = 'pending'
            """,
            (now, applied_by, request_id),
        )
        return cur.rowcount == 1


def revert_password_request(request_id: int) -> None:
    """Roll back to pending if the panel API call failed after being marked applied."""
    with _connect() as conn:
        conn.execute(
            "UPDATE password_requests SET status = 'pending', applied_at = NULL, applied_by = NULL WHERE id = ?",
            (request_id,),
        )


def get_wallet_balance(telegram_id: int) -> int:
    with _connect() as conn:
        row = conn.execute(
            "SELECT balance FROM wallets WHERE telegram_id = ?", (telegram_id,)
        ).fetchone()
        return row["balance"] if row else 0


def add_wallet_balance(telegram_id: int, amount: int) -> int:
    """Credit the wallet and return the new balance."""
    now = datetime.now(timezone.utc).isoformat()
    with _connect() as conn:
        conn.execute(
            """
            INSERT INTO wallets (telegram_id, balance, updated_at) VALUES (?, ?, ?)
            ON CONFLICT(telegram_id) DO UPDATE SET
                balance = balance + excluded.balance,
                updated_at = excluded.updated_at
            """,
            (telegram_id, amount, now),
        )
        row = conn.execute(
            "SELECT balance FROM wallets WHERE telegram_id = ?", (telegram_id,)
        ).fetchone()
        return row["balance"]


def spend_wallet(telegram_id: int, amount: int) -> bool:
    """Deduct the full amount, or nothing at all if the balance won't cover it.

    The balance check and the write happen in one statement so two concurrent
    spends can't both pass a check that only one of them could afford.
    """
    now = datetime.now(timezone.utc).isoformat()
    with _connect() as conn:
        cur = conn.execute(
            "UPDATE wallets SET balance = balance - ?, updated_at = ? "
            "WHERE telegram_id = ? AND balance >= ?",
            (amount, now, telegram_id, amount),
        )
        return cur.rowcount == 1


def drain_wallet(telegram_id: int, up_to: int) -> int:
    """Spend as much of `up_to` as the wallet holds; returns the amount taken."""
    now = datetime.now(timezone.utc).isoformat()
    with _connect() as conn:
        row = conn.execute(
            "SELECT balance FROM wallets WHERE telegram_id = ?", (telegram_id,)
        ).fetchone()
        available = row["balance"] if row else 0
        taken = min(available, up_to)
        if taken > 0:
            conn.execute(
                "UPDATE wallets SET balance = balance - ?, updated_at = ? WHERE telegram_id = ?",
                (taken, now, telegram_id),
            )
        return taken


def is_weekly_enabled(username: str) -> bool:
    with _connect() as conn:
        row = conn.execute(
            "SELECT enabled FROM weekly_payment WHERE username = ?", (username,)
        ).fetchone()
        return bool(row["enabled"]) if row else False


def set_weekly_enabled(username: str, enabled: bool) -> None:
    with _connect() as conn:
        conn.execute(
            """
            INSERT INTO weekly_payment (username, enabled) VALUES (?, ?)
            ON CONFLICT(username) DO UPDATE SET enabled = excluded.enabled
            """,
            (username, 1 if enabled else 0),
        )


def list_weekly_enabled() -> list[str]:
    with _connect() as conn:
        rows = conn.execute("SELECT username FROM weekly_payment WHERE enabled = 1").fetchall()
        return [r["username"] for r in rows]


def get_debt(username: str) -> int:
    with _connect() as conn:
        row = conn.execute("SELECT amount FROM debts WHERE username = ?", (username,)).fetchone()
        return row["amount"] if row else 0


def add_debt(username: str, telegram_id: int, amount: int) -> int:
    """Add to what this panel owes and return the new total."""
    now = datetime.now(timezone.utc).isoformat()
    with _connect() as conn:
        conn.execute(
            """
            INSERT INTO debts (username, telegram_id, amount, updated_at) VALUES (?, ?, ?, ?)
            ON CONFLICT(username) DO UPDATE SET
                amount = amount + excluded.amount,
                telegram_id = excluded.telegram_id,
                updated_at = excluded.updated_at
            """,
            (username, telegram_id, amount, now),
        )
        row = conn.execute("SELECT amount FROM debts WHERE username = ?", (username,)).fetchone()
        return row["amount"]


def reduce_debt(username: str, amount: int) -> int:
    """Pay part of a debt down (never below zero); returns what's still owed.

    Clearing the balance also clears the overdue flag, so a panel that settles
    and later buys again starts from a clean slate instead of being chased.
    """
    now = datetime.now(timezone.utc).isoformat()
    with _connect() as conn:
        conn.execute(
            "UPDATE debts SET amount = MAX(0, amount - ?), updated_at = ? WHERE username = ?",
            (amount, now, username),
        )
        conn.execute(
            "UPDATE debts SET overdue_since = NULL WHERE username = ? AND amount <= 0", (username,)
        )
        row = conn.execute("SELECT amount FROM debts WHERE username = ?", (username,)).fetchone()
        return row["amount"] if row else 0


def clear_debt(username: str) -> None:
    now = datetime.now(timezone.utc).isoformat()
    with _connect() as conn:
        conn.execute(
            "UPDATE debts SET amount = 0, overdue_since = NULL, updated_at = ? WHERE username = ?",
            (now, username),
        )


def mark_overdue(username: str) -> None:
    """Stamp a debt as past due. Keeps the original date if already stamped, so
    the 'days overdue' counter keeps climbing across weeks."""
    now = datetime.now(timezone.utc).isoformat()
    with _connect() as conn:
        conn.execute(
            "UPDATE debts SET overdue_since = ? WHERE username = ? AND overdue_since IS NULL",
            (now, username),
        )


def list_outstanding_debts() -> list[dict]:
    with _connect() as conn:
        rows = conn.execute(
            "SELECT username, telegram_id, amount, overdue_since, updated_at, last_warned_at "
            "FROM debts "
            "WHERE amount > 0 ORDER BY username"
        ).fetchall()
        return [dict(r) for r in rows]


@dataclass
class Invoice:
    id: int
    telegram_id: int
    amount: int
    description: str | None
    due_at: str | None
    status: str
    created_at: str
    paid_at: str | None
    last_reminded_date: str | None
    last_warned_at: str | None = None
    paid_amount: int = 0
    locks: int = 0

    @property
    def remaining(self) -> int:
        return max(0, self.amount - self.paid_amount)


def create_invoice(
    *,
    telegram_id: int,
    amount: int,
    description: str | None,
    due_at: str | None,
    locks: bool = False,
) -> int:
    now = datetime.now(timezone.utc).isoformat()
    with _connect() as conn:
        cur = conn.execute(
            """
            INSERT INTO invoices (telegram_id, amount, description, due_at, status, created_at, locks)
            VALUES (?, ?, ?, ?, 'pending', ?, ?)
            """,
            (telegram_id, amount, description, due_at, now, 1 if locks and due_at else 0),
        )
        return cur.lastrowid


def get_invoice(invoice_id: int) -> Invoice | None:
    with _connect() as conn:
        row = conn.execute("SELECT * FROM invoices WHERE id = ?", (invoice_id,)).fetchone()
        return Invoice(**dict(row)) if row else None


def list_pending_invoices(telegram_id: int | None = None) -> list[Invoice]:
    query = "SELECT * FROM invoices WHERE status = 'pending'"
    params: tuple = ()
    if telegram_id is not None:
        query += " AND telegram_id = ?"
        params = (telegram_id,)
    query += " ORDER BY created_at"
    with _connect() as conn:
        return [Invoice(**dict(r)) for r in conn.execute(query, params).fetchall()]


def mark_invoice_paid(invoice_id: int) -> bool:
    """Atomically settle a pending invoice; False if it was already handled."""
    now = datetime.now(timezone.utc).isoformat()
    with _connect() as conn:
        cur = conn.execute(
            "UPDATE invoices SET status = 'paid', paid_at = ?, paid_amount = amount "
            "WHERE id = ? AND status = 'pending'",
            (now, invoice_id),
        )
        return cur.rowcount == 1


def pay_invoice(invoice_id: int, amount: int) -> tuple[int, int] | None:
    """Put money against a pending invoice, closing it once nothing is left.

    Returns (applied, remaining): applied is capped at what was still owed, so
    the caller can tell whether part of the money was more than the invoice
    needed. None if the invoice was already settled or cancelled.
    """
    now = datetime.now(timezone.utc).isoformat()
    with _connect() as conn:
        # Read and write under one lock, so two payments landing at once cannot
        # both be applied against the same balance.
        conn.execute("BEGIN IMMEDIATE")
        row = conn.execute(
            "SELECT amount, paid_amount FROM invoices WHERE id = ? AND status = 'pending'",
            (invoice_id,),
        ).fetchone()
        if row is None:
            return None
        owed = max(0, row["amount"] - row["paid_amount"])
        applied = min(max(0, amount), owed)
        conn.execute(
            "UPDATE invoices SET paid_amount = paid_amount + ? WHERE id = ?",
            (applied, invoice_id),
        )
        remaining = owed - applied
        if remaining <= 0:
            conn.execute(
                "UPDATE invoices SET status = 'paid', paid_at = ? WHERE id = ?", (now, invoice_id)
            )
        return applied, remaining


def cancel_invoice(invoice_id: int) -> bool:
    with _connect() as conn:
        cur = conn.execute(
            "UPDATE invoices SET status = 'cancelled' WHERE id = ? AND status = 'pending'",
            (invoice_id,),
        )
        return cur.rowcount == 1


def set_invoice_reminded(invoice_id: int, date_stamp: str) -> None:
    with _connect() as conn:
        conn.execute(
            "UPDATE invoices SET last_reminded_date = ? WHERE id = ?", (date_stamp, invoice_id)
        )


# A payment towards a panel's weekly credit. It shares the sales ledger so the
# reports can find it, but it is not a sale: the credit was already counted as a
# "weekly" sale the day the traffic was handed over, so adding this to the takings
# would count the same money twice.
SETTLEMENT_METHOD = "settlement"
# Money put into someone's wallet — by an approved receipt or by the superadmin
# by hand. Money in, but not a sale: spending it later is recorded as a "wallet"
# sale, so counting it here too would count the same money twice.
WALLET_CHARGE_METHOD = "wallet_charge"
# Ledger entries that are payments rather than sales, kept out of the takings.
PAYMENT_METHODS = (SETTLEMENT_METHOD, WALLET_CHARGE_METHOD)


@dataclass
class Sale:
    id: int
    telegram_id: int | None
    username: str | None
    gb: float
    amount: int
    method: str
    created_at: str


def record_sale(
    *, telegram_id: int | None, username: str | None, gb: float, amount: int, method: str
) -> None:
    now = datetime.now(timezone.utc).isoformat()
    with _connect() as conn:
        conn.execute(
            "INSERT INTO sales (telegram_id, username, gb, amount, method, created_at) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (telegram_id, username, gb, amount, method, now),
        )


def list_sales_since(stamp: str) -> list[Sale]:
    with _connect() as conn:
        rows = conn.execute(
            "SELECT * FROM sales WHERE created_at >= ? ORDER BY created_at", (stamp,)
        ).fetchall()
        return [Sale(**dict(r)) for r in rows]


def list_sales_for(username: str, limit: int = 20) -> list[Sale]:
    """One panel's traffic history, newest first. Debt payments add no traffic,
    so they stay out of it."""
    with _connect() as conn:
        rows = conn.execute(
            "SELECT * FROM sales WHERE username = ? AND method != ? "
            "ORDER BY created_at DESC LIMIT ?",
            (username, SETTLEMENT_METHOD, limit),
        ).fetchall()
        return [Sale(**dict(r)) for r in rows]


def backfill_sales_from_requests() -> int:
    """Seed the ledger once from approved card receipts.

    Those are the only past sales written down anywhere. Wallet and weekly-credit
    purchases made before the ledger existed cannot be recovered — nothing
    recorded them — so the report only counts those from here on.
    """
    with _connect() as conn:
        if conn.execute(
            "SELECT 1 FROM bot_settings WHERE key = 'sales_backfilled'"
        ).fetchone():
            return 0
        rows = conn.execute(
            "SELECT admin_telegram_id, admin_username, requested_gb, toman_amount, "
            "COALESCE(reviewed_at, created_at) AS at FROM topup_requests "
            "WHERE status = 'approved' AND kind = 'topup'"
        ).fetchall()
        conn.executemany(
            "INSERT INTO sales (telegram_id, username, gb, amount, method, created_at) "
            "VALUES (?, ?, ?, ?, 'card', ?)",
            [
                (r["admin_telegram_id"], r["admin_username"], r["requested_gb"],
                 r["toman_amount"], r["at"])
                for r in rows
            ],
        )
        conn.execute("INSERT INTO bot_settings (key, value) VALUES ('sales_backfilled', '1')")
        return len(rows)


def mark_invoice_warned(invoice_id: int) -> None:
    now = datetime.now(timezone.utc).isoformat()
    with _connect() as conn:
        conn.execute("UPDATE invoices SET last_warned_at = ? WHERE id = ?", (now, invoice_id))


def mark_debt_warned(username: str) -> None:
    now = datetime.now(timezone.utc).isoformat()
    with _connect() as conn:
        conn.execute("UPDATE debts SET last_warned_at = ? WHERE username = ?", (now, username))


def get_debt_record(username: str) -> dict | None:
    """The whole debt row — who owes it, not just how much."""
    with _connect() as conn:
        row = conn.execute(
            "SELECT username, telegram_id, amount, overdue_since, updated_at, last_warned_at "
            "FROM debts WHERE username = ?",
            (username,),
        ).fetchone()
        return dict(row) if row else None


def has_billing_account(telegram_id: int) -> bool:
    """Whether we have any business with this person: a panel, or a bill of any
    kind at some point.

    Gates the wallet and the card number. Paid and cancelled invoices still
    count — settling up doesn't turn a customer back into a stranger.
    """
    with _connect() as conn:
        row = conn.execute(
            """
            SELECT 1 FROM bot_users WHERE telegram_id = ? AND is_linked = 1
            UNION ALL SELECT 1 FROM invoices WHERE telegram_id = ?
            UNION ALL SELECT 1 FROM debts WHERE telegram_id = ?
            LIMIT 1
            """,
            (telegram_id, telegram_id, telegram_id),
        ).fetchone()
        return row is not None


def record_traffic_snapshot(
    username: str, date_stamp: str, traffic_bytes: int, initial_bytes: int
) -> None:
    """Store today's reading, overwriting any earlier one for the same day."""
    with _connect() as conn:
        conn.execute(
            """
            INSERT INTO traffic_history (username, date, traffic_bytes, initial_bytes)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(username, date) DO UPDATE SET
                traffic_bytes = excluded.traffic_bytes,
                initial_bytes = excluded.initial_bytes
            """,
            (username, date_stamp, traffic_bytes, initial_bytes),
        )


def get_traffic_history(username: str, since_date: str) -> list[dict]:
    with _connect() as conn:
        rows = conn.execute(
            "SELECT date, traffic_bytes, initial_bytes FROM traffic_history "
            "WHERE username = ? AND date >= ? ORDER BY date",
            (username, since_date),
        ).fetchall()
        return [dict(r) for r in rows]


def prune_traffic_history(before_date: str) -> None:
    """Only a rolling window is ever used, so older rows are dead weight."""
    with _connect() as conn:
        conn.execute("DELETE FROM traffic_history WHERE date < ?", (before_date,))


def list_requests_for(telegram_id: int, limit: int = 10) -> list[TopupRequest]:
    with _connect() as conn:
        rows = conn.execute(
            "SELECT * FROM topup_requests WHERE admin_telegram_id = ? "
            "ORDER BY created_at DESC LIMIT ?",
            (telegram_id, limit),
        ).fetchall()
        return [TopupRequest(**dict(r)) for r in rows]


def deduct_wallet(telegram_id: int, amount: int) -> int:
    """Superadmin correction: take up to `amount`, never past zero. Returns the
    new balance."""
    now = datetime.now(timezone.utc).isoformat()
    with _connect() as conn:
        conn.execute(
            "UPDATE wallets SET balance = MAX(0, balance - ?), updated_at = ? WHERE telegram_id = ?",
            (amount, now, telegram_id),
        )
        row = conn.execute(
            "SELECT balance FROM wallets WHERE telegram_id = ?", (telegram_id,)
        ).fetchone()
        return row["balance"] if row else 0


def get_warning_bucket(username: str) -> str | None:
    with _connect() as conn:
        row = conn.execute(
            "SELECT last_bucket FROM traffic_warnings WHERE username = ?", (username,)
        ).fetchone()
        return row["last_bucket"] if row else None


def set_warning_bucket(username: str, bucket: str) -> None:
    now = datetime.now(timezone.utc).isoformat()
    with _connect() as conn:
        conn.execute(
            """
            INSERT INTO traffic_warnings (username, last_bucket, notified_at) VALUES (?, ?, ?)
            ON CONFLICT(username) DO UPDATE SET
                last_bucket = excluded.last_bucket,
                notified_at = excluded.notified_at
            """,
            (username, bucket, now),
        )


def clear_warning_bucket(username: str) -> None:
    """Called once a panel is topped back up, so the next drop warns again."""
    with _connect() as conn:
        conn.execute("DELETE FROM traffic_warnings WHERE username = ?", (username,))


def set_user_linked(telegram_id: int, linked: bool) -> None:
    """Mark that this account owns a panel. Deliberately one-way.

    Once someone has been a panel owner their menu stays the owner's menu. A
    lookup that comes back empty — a rename, a momentary gap, a panel being
    rebuilt — must never drop them back to the "request a panel" menu they left
    behind, so this can raise the flag but never lower it.
    """
    with _connect() as conn:
        conn.execute(
            "UPDATE bot_users SET is_linked = MAX(is_linked, ?) WHERE telegram_id = ?",
            (1 if linked else 0, telegram_id),
        )


def get_user(telegram_id: int) -> dict | None:
    with _connect() as conn:
        row = conn.execute(
            "SELECT telegram_id, username, full_name FROM bot_users WHERE telegram_id = ?",
            (telegram_id,),
        ).fetchone()
        return dict(row) if row else None


def unlink_user(telegram_id: int) -> None:
    """Only to take back a mark whose notice never went out (bot/activation.py);
    see set_user_linked for why nothing else lowers it."""
    with _connect() as conn:
        conn.execute("UPDATE bot_users SET is_linked = 0 WHERE telegram_id = ?", (telegram_id,))


def list_unlinked_users() -> list[int]:
    """Bot users still on the menu for people without a panel."""
    with _connect() as conn:
        rows = conn.execute("SELECT telegram_id FROM bot_users WHERE is_linked = 0").fetchall()
        return [r["telegram_id"] for r in rows]


def is_user_linked(telegram_id: int) -> bool:
    with _connect() as conn:
        row = conn.execute(
            "SELECT is_linked FROM bot_users WHERE telegram_id = ?", (telegram_id,)
        ).fetchone()
        return bool(row["is_linked"]) if row else False


def find_users_by_full_name(full_name: str) -> list[int]:
    """Everyone whose Telegram display name is exactly this. A forward from
    someone who hides their account carries only this name, so it is the one
    way left to tell who sent it."""
    with _connect() as conn:
        rows = conn.execute(
            "SELECT telegram_id FROM bot_users WHERE full_name = ?", (full_name,)
        ).fetchall()
        return [r["telegram_id"] for r in rows]


def list_known_users() -> list[int]:
    """Telegram IDs of everyone who has ever started the bot (broadcast targets)."""
    with _connect() as conn:
        rows = conn.execute("SELECT telegram_id FROM bot_users").fetchall()
        return [r["telegram_id"] for r in rows]


@dataclass
class Tutorial:
    id: int
    title: str
    content_type: str
    text: str | None
    file_id: str | None
    created_at: str
    source_chat_id: int | None = None
    source_message_id: int | None = None


def add_tutorial(
    *,
    title: str,
    content_type: str,
    text: str | None,
    file_id: str | None,
    source_chat_id: int | None = None,
    source_message_id: int | None = None,
) -> int:
    now = datetime.now(timezone.utc).isoformat()
    with _connect() as conn:
        cur = conn.execute(
            """
            INSERT INTO tutorials
                (title, content_type, text, file_id, created_at, source_chat_id, source_message_id)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (title, content_type, text, file_id, now, source_chat_id, source_message_id),
        )
        return cur.lastrowid


def delete_tutorial(tutorial_id: int) -> bool:
    with _connect() as conn:
        cur = conn.execute("DELETE FROM tutorials WHERE id = ?", (tutorial_id,))
        return cur.rowcount == 1


def list_tutorials() -> list[Tutorial]:
    with _connect() as conn:
        rows = conn.execute("SELECT * FROM tutorials ORDER BY created_at").fetchall()
        return [Tutorial(**dict(row)) for row in rows]


def get_tutorial(tutorial_id: int) -> Tutorial | None:
    with _connect() as conn:
        row = conn.execute(
            "SELECT * FROM tutorials WHERE id = ?", (tutorial_id,)
        ).fetchone()
        return Tutorial(**dict(row)) if row else None


# ------------------------------------------------------------------ festival


def count_festival_requests(telegram_id: int, since: str, status: str) -> int:
    """Festival purchases this person made since the festival started, by status."""
    with _connect() as conn:
        row = conn.execute(
            """
            SELECT COUNT(*) AS n FROM topup_requests
            WHERE kind = 'festival' AND admin_telegram_id = ? AND status = ? AND created_at >= ?
            """,
            (telegram_id, status, since),
        ).fetchone()
        return row["n"]


def festival_totals(since: str) -> dict:
    """What the festival has sold and given away so far, for the superadmin."""
    with _connect() as conn:
        bought = conn.execute(
            """
            SELECT COUNT(*) AS n, COALESCE(SUM(bonus_gb), 0) AS bonus,
                   COUNT(DISTINCT admin_telegram_id) AS people
            FROM topup_requests
            WHERE kind = 'festival' AND status = 'approved' AND created_at >= ?
            """,
            (since,),
        ).fetchone()
        pending = conn.execute(
            """
            SELECT COUNT(*) AS n FROM topup_requests
            WHERE kind = 'festival' AND status = 'pending' AND created_at >= ?
            """,
            (since,),
        ).fetchone()
        codes = conn.execute(
            """
            SELECT COUNT(*) AS total,
                   COALESCE(SUM(CASE WHEN redeemed_by IS NOT NULL THEN 1 ELSE 0 END), 0) AS used,
                   COALESCE(SUM(CASE WHEN username IS NOT NULL THEN gb ELSE 0 END), 0) AS gb
            FROM gift_codes
            """
        ).fetchone()
    return {
        "purchases": bought["n"],
        "people": bought["people"],
        "bonus_gb": bought["bonus"],
        "pending": pending["n"],
        "codes": codes["total"],
        "codes_used": codes["used"],
        "codes_gb": codes["gb"],
    }


def create_gift_code(code: str, gb: float, created_by: int, min_gb: float = 0) -> bool:
    """False if a code with this name already exists."""
    try:
        with _connect() as conn:
            conn.execute(
                "INSERT INTO gift_codes (code, gb, created_at, created_by, min_gb) "
                "VALUES (?, ?, ?, ?, ?)",
                (code, gb, datetime.now(timezone.utc).isoformat(), created_by, min_gb),
            )
        return True
    except sqlite3.IntegrityError:
        return False


def get_gift_code(code: str) -> dict | None:
    with _connect() as conn:
        row = conn.execute("SELECT * FROM gift_codes WHERE code = ?", (code,)).fetchone()
        return dict(row) if row else None


def list_gift_codes(limit: int = 60) -> list[dict]:
    with _connect() as conn:
        rows = conn.execute(
            "SELECT * FROM gift_codes WHERE deleted = 0 ORDER BY created_at DESC LIMIT ?",
            (limit,),
        ).fetchall()
        return [dict(r) for r in rows]


def delete_gift_code(code: str) -> bool:
    """Take a code down so nobody can enter it any more. One nobody has won is
    removed outright; a won one is only hidden (see the deleted column)."""
    with _connect() as conn:
        cur = conn.execute(
            "DELETE FROM gift_codes WHERE code = ? AND redeemed_by IS NULL", (code,)
        )
        if cur.rowcount == 1:
            return True
        cur = conn.execute(
            "UPDATE gift_codes SET deleted = 1 WHERE code = ? AND deleted = 0", (code,)
        )
        return cur.rowcount == 1


def gift_code_won_by(telegram_id: int, since: str) -> dict | None:
    """The code this person won during the festival, if any."""
    with _connect() as conn:
        row = conn.execute(
            "SELECT * FROM gift_codes WHERE redeemed_by = ? AND redeemed_at >= ? "
            "ORDER BY redeemed_at LIMIT 1",
            (telegram_id, since),
        ).fetchone()
        return dict(row) if row else None


def claim_gift_code(code: str, telegram_id: int, since: str) -> str:
    """Make this code theirs if nobody has it yet and they have won none.

    One UPDATE, so two people sending the same code at the same moment can't
    both win it: SQLite runs writes one at a time, and only the first finds it
    unclaimed. Returns "ok"; "invalid" (no such code); "taken" (someone else
    won it); "mine" (they won this one already); "already" (they won another).
    """
    now = datetime.now(timezone.utc).isoformat()
    with _connect() as conn:
        cur = conn.execute(
            """
            UPDATE gift_codes SET redeemed_by = ?, redeemed_at = ?
            WHERE code = ? AND redeemed_by IS NULL AND deleted = 0
              AND NOT EXISTS (
                  SELECT 1 FROM gift_codes WHERE redeemed_by = ? AND redeemed_at >= ?
              )
            """,
            (telegram_id, now, code, telegram_id, since),
        )
        if cur.rowcount == 1:
            return "ok"
        row = conn.execute(
            "SELECT redeemed_by, deleted FROM gift_codes WHERE code = ?", (code,)
        ).fetchone()
    if row is None or row["deleted"]:
        return "invalid"
    if row["redeemed_by"] == telegram_id:
        return "mine"
    if row["redeemed_by"] is None:
        return "already"
    return "taken"


def set_gift_code_panel(code: str, username: str | None) -> bool:
    """Record (or, with None, undo) which panel a won code was credited to.
    Setting it only succeeds once, so a double tap can't credit twice."""
    with _connect() as conn:
        if username is None:
            conn.execute("UPDATE gift_codes SET username = NULL WHERE code = ?", (code,))
            return True
        cur = conn.execute(
            "UPDATE gift_codes SET username = ? WHERE code = ? AND username IS NULL",
            (username, code),
        )
        return cur.rowcount == 1


def log_code_attempt(
    code: str,
    telegram_id: int,
    name: str | None,
    outcome: str,
    debt: int = 0,
    best_gb: float | None = None,
) -> int:
    """Note that this person entered this code, with how it went, and return
    where they came among everyone who entered it (1 for the first). Entering
    it again keeps their place and updates the outcome — except a win, which
    nothing after it replaces.

    outcome: "won", "already" (had won another code), or the reasons it was
    refused joined with "+": "late" (someone had it already), "debt" (unpaid
    bills), "low" (no panel with the code's minimum traffic left).
    """
    now = datetime.now(timezone.utc).isoformat()
    with _connect() as conn:
        conn.execute(
            """
            INSERT INTO gift_code_log
                (code, telegram_id, name, first_at, last_at, outcome, debt, tries, best_gb)
            VALUES (?, ?, ?, ?, ?, ?, ?, 1, ?)
            ON CONFLICT(code, telegram_id) DO UPDATE SET
                name = COALESCE(excluded.name, name),
                last_at = excluded.last_at,
                outcome = CASE WHEN outcome = 'won' THEN outcome ELSE excluded.outcome END,
                debt = excluded.debt,
                best_gb = COALESCE(excluded.best_gb, best_gb),
                tries = tries + 1
            """,
            (code, telegram_id, name, now, now, outcome, debt, best_gb),
        )
        row = conn.execute(
            """
            SELECT COUNT(*) AS n FROM gift_code_log
            WHERE code = ? AND first_at <= (
                SELECT first_at FROM gift_code_log WHERE code = ? AND telegram_id = ?
            )
            """,
            (code, code, telegram_id),
        ).fetchone()
    return row["n"]


def code_log(code: str) -> list[dict]:
    """Everyone who entered a code, in the order they first did."""
    with _connect() as conn:
        rows = conn.execute(
            """
            SELECT l.*, u.username AS tg_username, u.full_name AS tg_name
            FROM gift_code_log l LEFT JOIN bot_users u ON u.telegram_id = l.telegram_id
            WHERE l.code = ? ORDER BY l.first_at
            """,
            (code,),
        ).fetchall()
        return [dict(r) for r in rows]


def code_log_counts() -> dict[str, int]:
    with _connect() as conn:
        rows = conn.execute(
            "SELECT code, COUNT(*) AS n FROM gift_code_log GROUP BY code"
        ).fetchall()
        return {r["code"]: r["n"] for r in rows}


# ---- panels resellers asked for, made once paid (bot/subpanels.py) ----------

# A request nobody paid for stops holding its username after this long.
PENDING_SUBPANEL_DAYS = 7


@dataclass
class PendingSubpanel:
    username: str
    telegram_id: int
    source: str
    password: str
    white_label: bool


def _pending_cutoff() -> str:
    from datetime import timedelta

    return (datetime.now(timezone.utc) - timedelta(days=PENDING_SUBPANEL_DAYS)).isoformat()


def save_pending_subpanel(
    username: str, telegram_id: int, source: str, password: str, white_label: bool
) -> None:
    with _connect() as conn:
        conn.execute(
            """
            INSERT INTO pending_subpanels
                (username, telegram_id, source, password, white_label, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(username) DO UPDATE SET
                telegram_id = excluded.telegram_id, source = excluded.source,
                password = excluded.password, white_label = excluded.white_label,
                created_at = excluded.created_at
            """,
            (
                username,
                telegram_id,
                source,
                password,
                1 if white_label else 0,
                datetime.now(timezone.utc).isoformat(),
            ),
        )


def get_pending_subpanel(username: str, telegram_id: int) -> PendingSubpanel | None:
    """This person's request for this username, unless it has lapsed."""
    with _connect() as conn:
        row = conn.execute(
            """
            SELECT * FROM pending_subpanels
            WHERE username = ? AND telegram_id = ? AND created_at >= ?
            """,
            (username, telegram_id, _pending_cutoff()),
        ).fetchone()
    if not row:
        return None
    return PendingSubpanel(
        username=row["username"],
        telegram_id=row["telegram_id"],
        source=row["source"],
        password=row["password"],
        white_label=bool(row["white_label"]),
    )


def pending_subpanel_held_by_other(username: str, telegram_id: int) -> bool:
    """Whether someone else has asked for this username and may still pay."""
    with _connect() as conn:
        row = conn.execute(
            """
            SELECT 1 FROM pending_subpanels
            WHERE lower(username) = lower(?) AND telegram_id != ? AND created_at >= ?
            """,
            (username, telegram_id, _pending_cutoff()),
        ).fetchone()
    return row is not None


def delete_pending_subpanel(username: str) -> None:
    with _connect() as conn:
        conn.execute("DELETE FROM pending_subpanels WHERE username = ?", (username,))
# ------------------------------------------------------------------ servers


def add_server(name: str, host: str, port: int, username: str, secret: str) -> int:
    with _connect() as conn:
        cur = conn.execute(
            "INSERT INTO servers (name, host, port, username, secret, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            (name, host, port, username, secret, datetime.now(timezone.utc).isoformat()),
        )
        return int(cur.lastrowid)


def list_servers() -> list[sqlite3.Row]:
    with _connect() as conn:
        return conn.execute("SELECT * FROM servers ORDER BY id").fetchall()


def get_server(server_id: int) -> sqlite3.Row | None:
    with _connect() as conn:
        return conn.execute("SELECT * FROM servers WHERE id = ?", (server_id,)).fetchone()


def delete_server(server_id: int) -> None:
    with _connect() as conn:
        conn.execute("DELETE FROM servers WHERE id = ?", (server_id,))
