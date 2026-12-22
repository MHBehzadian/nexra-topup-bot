"""Tells a customer their panel is connected, and opens the full menu for them.

A panel is linked to a Telegram account in the Nexra panel, which has no way to
tell the bot. Without this the customer kept the "no panel yet" menu until they
thought to send /start again. Telegram swaps the menu as soon as a message
carrying the new one arrives, so the notice itself is all it takes.
"""

from __future__ import annotations

import asyncio
import json
import logging
from html import escape

from aiogram import Bot
from aiogram.exceptions import TelegramBadRequest, TelegramForbiddenError

from . import keyboards, texts
from .. import db
from ..config import settings
from ..services.nexra_panel import nexra_panel
from ..units import bytes_to_gb

logger = logging.getLogger(__name__)

SCAN_SECONDS = 60

# Owners the bot already had on the old menu when this first ran. Theirs is no
# new panel, so they aren't messaged out of the blue; their menu opens the next
# time they look at their panels.
_BASELINE_KEY = "activation_baseline"


async def announce(bot: Bot, telegram_id: int, panels: list[dict]) -> bool:
    """Send the notice, once ever per customer. True if it went out."""
    if telegram_id in settings.superadmin_id_list or db.is_user_linked(telegram_id):
        return False
    lines = "".join(
        texts.PANEL_ACTIVATED_LINE.format(
            username=escape(p["username"]), remaining_gb=bytes_to_gb(p.get("traffic"))
        )
        for p in panels
    )
    # Marked first: /start or a tap meanwhile must not send it a second time.
    db.set_user_linked(telegram_id, True)
    try:
        await bot.send_message(
            telegram_id,
            texts.PANEL_ACTIVATED.format(panels=lines),
            reply_markup=keyboards.main_menu_kb(),
        )
        return True
    except (TelegramForbiddenError, TelegramBadRequest) as exc:
        # Blocked, or never started the bot: /start gives them the full menu.
        logger.info("could not tell %s their panel is active: %s", telegram_id, exc)
        return False
    except Exception:
        db.unlink_user(telegram_id)  # a passing failure: the next scan tries again
        raise


async def scan_once(bot: Bot) -> int:
    waiting = set(db.list_unlinked_users())
    stored = db.get_setting(_BASELINE_KEY)
    if stored is not None and not waiting:
        return 0

    owners: dict[int, list[dict]] = {}
    for admin in await nexra_panel.list_all_admins():
        telegram_id = admin.get("telegram_id")
        if telegram_id in waiting and admin.get("is_active", True):
            owners.setdefault(telegram_id, []).append(admin)

    if stored is None:
        db.set_setting(_BASELINE_KEY, json.dumps(sorted(owners)))
        return 0

    baseline = set(json.loads(stored))
    sent = 0
    for telegram_id, panels in owners.items():
        if telegram_id in baseline:
            continue
        try:
            sent += await announce(bot, telegram_id, panels)
        except Exception as exc:
            logger.error("activation notice to %s failed: %s", telegram_id, exc)
    return sent


async def run_activation_scanner(bot: Bot) -> None:
    while True:
        try:
            count = await scan_once(bot)
            if count:
                logger.info(f"opened the full menu for {count} new panel owner(s)")
        except Exception as exc:  # never let one bad pass kill the loop
            logger.error(f"activation scan failed: {exc}")
        await asyncio.sleep(SCAN_SECONDS)
