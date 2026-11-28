"""The monthly server fee for a customer's sales bot.

Every sales bot assigned to a customer in the Nexra panel is billed
settings.bot_fee_eur every 30 days, counted from the day the bot was made:
the first 30 days are free, and on day 30, 60, 90… an invoice for the next
30 days goes to the customer here, in toman at that day's euro price, and
the superadmins are told it went. It carries a deadline
(settings.bot_fee_due_days), so unpaid it locks the customer's panels like
any other invoice with one.

Bots that already existed when this shipped start from the next 30-day mark
after it, so nobody is billed for time already gone. A period is billed at
most once (db setting "botfee:<bot id>" holds the last one billed).
"""

from __future__ import annotations

import asyncio
import logging
import math
from datetime import datetime, timedelta, timezone

from aiogram import Bot

from . import keyboards, texts
from .invoices import TEHRAN, describe_due, due_in_days
from .. import db
from ..jalali import fa_digits, long_date
from ..config import settings
from ..services import eur_rate
from ..services.nexra_panel import NexraPanelError, nexra_panel

logger = logging.getLogger(__name__)

PERIOD = timedelta(days=30)
CHECK_EVERY_SECONDS = 600


def _key(bot_id: int) -> str:
    return f"botfee:{bot_id}"


def _period(created: datetime, now: datetime) -> int:
    """Which 30-day period of the bot's life `now` is in; 0 is the free first one."""
    return max(0, int((now - created) / PERIOD))


def _created(raw: str | None) -> datetime | None:
    if not raw:
        return None
    try:
        at = datetime.fromisoformat(raw)
    except ValueError:
        return None
    # The panel stores naive UTC.
    return at if at.tzinfo else at.replace(tzinfo=timezone.utc)


def bot_name(sales_bot: dict) -> str:
    if sales_bot.get("bot_username"):
        return "@" + sales_bot["bot_username"].lstrip("@")
    return sales_bot.get("name") or "-"


def next_due(sales_bot: dict, now: datetime | None = None) -> datetime | None:
    """When this bot's next server-fee invoice goes out; None if it won't
    (switched off, or no date it was made)."""
    created = _created(sales_bot.get("created_at"))
    if created is None or not sales_bot.get("is_active"):
        return None
    now = now or datetime.now(timezone.utc)
    stored = db.get_setting(_key(sales_bot["id"]))
    # Not seen yet: the period it is in now is the one it starts from.
    last = int(stored) if stored and stored.isdigit() else _period(created, now)
    return created + PERIOD * (last + 1)


def describe_next(at: datetime, now: datetime | None = None) -> str:
    """"۲۷ آذر ۱۴۰۵ (۲۰ روز دیگر)", by Tehran's calendar — the same as the
    panel shows it."""
    now = now or datetime.now(timezone.utc)
    local = at.astimezone(TEHRAN).date()
    days = (local - now.astimezone(TEHRAN).date()).days
    if days <= 0:
        return texts.BOT_FEE_WHEN_TODAY.format(date=long_date(local))
    return texts.BOT_FEE_WHEN_DAYS.format(date=long_date(local), days=fa_digits(days))


async def upcoming(telegram_id: int | None = None) -> list[tuple[dict, datetime | None]] | None:
    """Each sales bot (only this customer's, if given) with its next invoice
    date; None if the panel couldn't be asked."""
    try:
        bots = await nexra_panel.list_sales_bots()
    except NexraPanelError as exc:
        logger.warning(f"could not list sales bots: {exc}")
        return None
    if telegram_id is not None:
        bots = [b for b in bots if b.get("telegram_id") == telegram_id]
    now = datetime.now(timezone.utc)
    rows = [(b, next_due(b, now)) for b in bots]
    far = datetime.max.replace(tzinfo=timezone.utc)
    rows.sort(key=lambda r: r[1] or far)
    return rows


async def _tell(bot: Bot, chat_id: int, text: str, **kwargs) -> bool:
    try:
        await bot.send_message(chat_id, text, **kwargs)
        return True
    except Exception as exc:
        logger.error(f"could not send to {chat_id}: {type(exc).__name__}: {exc}")
        return False


async def _tell_superadmins(bot: Bot, text: str) -> None:
    for superadmin_id in settings.superadmin_id_list:
        await _tell(bot, superadmin_id, text)


async def _warn_once(bot: Bot, key: str, text: str) -> None:
    """A problem the superadmin should hear about once, not every 10 minutes."""
    if db.get_setting(key):
        return
    db.set_setting(key, datetime.now(timezone.utc).isoformat())
    await _tell_superadmins(bot, text)


async def bill(bot: Bot, sales_bot: dict, period: int, created: datetime, rate: int, source: str) -> int:
    """Issue the invoice for one period of one bot. Returns its id."""
    telegram_id = sales_bot["telegram_id"]
    start = created + PERIOD * period
    end = start + PERIOD
    amount = int(math.ceil(settings.bot_fee_eur * rate / 1000) * 1000)
    name = bot_name(sales_bot)
    description = texts.BOT_FEE_DESCRIPTION.format(
        bot=name,
        start=start.strftime("%Y-%m-%d"),
        end=end.strftime("%Y-%m-%d"),
        eur=settings.bot_fee_eur,
        rate=rate,
    )
    due_at = due_in_days(settings.bot_fee_due_days)
    invoice_id = db.create_invoice(
        telegram_id=telegram_id, amount=amount, description=description, due_at=due_at, locks=True
    )
    delivered = await _tell(
        bot,
        telegram_id,
        texts.INVOICE_FOR_CUSTOMER.format(
            id=invoice_id, amount=amount, description=description, due=describe_due(due_at)
        )
        + texts.INVOICE_LOCK_NOTE,
        reply_markup=keyboards.pay_invoice_kb(invoice_id),
    )
    await _tell_superadmins(
        bot,
        texts.BOT_FEE_ADMIN_NOTICE.format(
            id=invoice_id,
            bot=name,
            panel=sales_bot.get("admin_username") or "-",
            telegram_id=telegram_id,
            amount=amount,
            eur=settings.bot_fee_eur,
            rate=rate,
            source=getattr(texts, f"EUR_SOURCE_{source.upper()}"),
            due=describe_due(due_at),
        )
        + ("" if delivered else "\n\n" + texts.BOT_FEE_NOT_DELIVERED),
    )
    logger.info(f"bot fee invoice #{invoice_id} for bot {sales_bot['id']} period {period}: {amount} toman")
    return invoice_id


async def tick(bot: Bot) -> int:
    """One pass: bill every bot that has started a new 30 days. Returns how many."""
    try:
        bots = await nexra_panel.list_sales_bots()
    except NexraPanelError as exc:
        logger.warning(f"could not list sales bots: {exc}")
        return 0

    now = datetime.now(timezone.utc)
    rate: tuple[int, str] | None = None
    billed = 0
    for sales_bot in bots:
        created = _created(sales_bot.get("created_at"))
        if created is None:
            continue
        period = _period(created, now)
        stored = db.get_setting(_key(sales_bot["id"]))
        if stored is None or stored == "":
            # First sight of this bot: whatever period it is already in is not
            # billed (a new bot is in its free first 30 days anyway).
            db.set_setting(_key(sales_bot["id"]), str(period))
            continue
        last = int(stored) if stored.isdigit() else period
        if period <= last:
            continue
        if not sales_bot.get("is_active"):
            # Switched off: not billed, and not billed later for this time either.
            db.set_setting(_key(sales_bot["id"]), str(period))
            continue
        if not sales_bot.get("telegram_id"):
            await _warn_once(
                bot,
                f"botfee_noid:{sales_bot['id']}:{period}",
                texts.BOT_FEE_NO_TELEGRAM.format(
                    bot=sales_bot.get("name") or "-", panel=sales_bot.get("admin_username") or "-"
                ),
            )
            continue
        if rate is None:
            rate = await eur_rate.current()
        if rate is None:
            await _warn_once(bot, f"botfee_norate:{now:%Y-%m-%d}", texts.BOT_FEE_NO_RATE)
            return billed
        await bill(bot, sales_bot, period, created, rate[0], rate[1])
        # Only the period just begun: if the bot was down for longer, the
        # missed one isn't billed after the fact.
        db.set_setting(_key(sales_bot["id"]), str(period))
        billed += 1
    return billed


async def run_server_fee_scheduler(bot: Bot) -> None:
    while True:
        try:
            await tick(bot)
        except Exception as exc:  # one bad pass must not end the loop
            logger.error(f"bot server fee pass failed: {exc}")
        await asyncio.sleep(CHECK_EVERY_SECONDS)
