"""The euro's price in toman, for billing what is priced in euros.

Read from a JSON API (settings.eur_rate_url, the number at eur_rate_path).
When it can't be reached, the last price it gave is used for up to a week;
past that, a price the superadmin set by hand. With neither, there is no
price, and nothing priced in euros is billed until there is.
"""

from __future__ import annotations

import logging
import re
from datetime import datetime, timedelta, timezone

import httpx

from .. import db
from ..config import settings

logger = logging.getLogger(__name__)

_LAST_KEY = "eur_rate_last"  # "<toman>|<iso time>"
_MANUAL_KEY = "eur_rate_manual"  # "<toman>"
LAST_GOOD_FOR = timedelta(days=7)


def _number(value) -> float | None:
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        digits = re.sub(r"[^\d.]", "", value.translate(str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789")))
        try:
            return float(digits) if digits else None
        except ValueError:
            return None
    return None


async def fetch() -> int | None:
    """The price now, from the API, in toman; None if it couldn't be read."""
    try:
        async with httpx.AsyncClient(timeout=15, headers={"User-Agent": "Mozilla/5.0"}) as client:
            resp = await client.get(settings.eur_rate_url)
            resp.raise_for_status()
            data = resp.json()
        for part in settings.eur_rate_path.split("."):
            data = data[int(part)] if isinstance(data, list) else data[part]
        value = _number(data)
    except Exception as exc:
        logger.warning(f"euro price lookup failed: {type(exc).__name__}: {exc}")
        return None
    if not value or value <= 0:
        return None
    toman = value / 10 if settings.eur_rate_unit.lower() == "rial" else value
    # Anything outside this is a misread field, not a price.
    if not 10_000 <= toman <= 100_000_000:
        logger.warning(f"euro price {toman} toman looks wrong; ignored")
        return None
    rate = round(toman)
    db.set_setting(_LAST_KEY, f"{rate}|{datetime.now(timezone.utc).isoformat()}")
    return rate


def manual() -> int | None:
    raw = db.get_setting(_MANUAL_KEY)
    return int(raw) if raw and raw.isdigit() and int(raw) > 0 else None


def set_manual(rate: int | None) -> None:
    db.set_setting(_MANUAL_KEY, str(rate) if rate else "")


def last_good() -> tuple[int, datetime] | None:
    raw = db.get_setting(_LAST_KEY)
    if not raw or "|" not in raw:
        return None
    rate, _, at = raw.partition("|")
    try:
        return int(rate), datetime.fromisoformat(at)
    except ValueError:
        return None


async def current() -> tuple[int, str] | None:
    """(price in toman, where it came from: "api", "last" or "manual")."""
    rate = await fetch()
    if rate:
        return rate, "api"
    last = last_good()
    if last and datetime.now(timezone.utc) - last[1] <= LAST_GOOD_FOR:
        return last[0], "last"
    rate = manual()
    if rate:
        return rate, "manual"
    return None
