"""The reseller profit calculator: what someone with no panel yet would earn as
a Nexra reseller, worked out from their own numbers.

Four questions in one message that is edited in place: customers a day, the
size of the service they sell, its price, and whether they want their own
sales bot. Every button carries the whole state in its callback data
(`cl:<step>:<customers>:<gb>:<price>:<bot>`), so nothing is kept between taps
and a restart never loses anyone's place.

The same numbers arrive from the panel's public calculator page as a /start
payload (`partner_c5_g50_p250_b1`, price in thousands of toman), which is why
encoding and parsing live here, next to the arithmetic both sides share.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass, replace

from .. import db

DAYS = 30

CUSTOMERS_MIN, CUSTOMERS_MAX, CUSTOMERS_DEFAULT = 1, 500, 5
GB_MIN, GB_MAX, GB_DEFAULT = 5, 1000, 50
# Prices are counted in thousands of toman everywhere in the calculator: it
# keeps callback data short, and nobody prices a service to the toman.
PRICE_MIN_K, PRICE_MAX_K = 10, 50_000
FREE_BOT_GB_DEFAULT = 1000

CUSTOMER_PRESETS = (3, 5, 10, 20)
GB_PRESETS = (20, 30, 50, 100)

STEPS = ("1", "2", "3", "4")
PAYLOAD = re.compile(r"^partner(?:_c(\d{1,4})_g(\d{1,4})_p(\d{1,6})_b([01]))?$")
CALLBACK = re.compile(r"^cl:([1-4ra]):(\d{1,4}):(\d{1,4}):(\d{1,6}):(-1|0|1)$")


def _clamp(value: int, low: int, high: int) -> int:
    return max(low, min(high, value))


@dataclass(frozen=True)
class Calc:
    customers: int = CUSTOMERS_DEFAULT
    gb: int = GB_DEFAULT
    price_k: int = 0  # 0: not chosen yet, the suggested price is used
    bot: int = -1  # -1: not asked yet, 0: no, 1: yes

    def clamped(self) -> "Calc":
        return replace(
            self,
            customers=_clamp(self.customers, CUSTOMERS_MIN, CUSTOMERS_MAX),
            gb=_clamp(self.gb, GB_MIN, GB_MAX),
            price_k=0 if self.price_k <= 0 else _clamp(self.price_k, PRICE_MIN_K, PRICE_MAX_K),
            bot=self.bot if self.bot in (-1, 0, 1) else -1,
        )

    def cb(self, step: str) -> str:
        return f"cl:{step}:{self.customers}:{self.gb}:{self.price_k}:{self.bot}"

    def payload(self) -> str:
        """The /start payload that carries these numbers into the partnership form."""
        return f"partner_c{self.customers}_g{self.gb}_p{self.price_k}_b{max(self.bot, 0)}"


def parse_callback(data: str) -> tuple[str, Calc] | None:
    m = CALLBACK.match(data or "")
    if not m:
        return None
    step, c, g, p, b = m.groups()
    return step, Calc(int(c), int(g), int(p), int(b)).clamped()


def parse_payload(args: str | None) -> tuple[bool, Calc | None]:
    """(is a partnership link, the numbers it carries if any)."""
    m = PAYLOAD.match((args or "").strip())
    if not m:
        return False, None
    if m.group(1) is None:
        return True, None
    c, g, p, b = (int(x) for x in m.groups())
    return True, Calc(c, g, p, b).clamped()


# ------------------------------------------------------------------ settings


def price_per_gb() -> float | None:
    raw = db.get_setting("price_per_gb")
    try:
        value = float(raw) if raw else 0
    except ValueError:
        return None
    return value if value > 0 else None


def free_bot_gb() -> int:
    raw = db.get_setting("free_bot_gb")
    try:
        value = int(float(raw)) if raw else FREE_BOT_GB_DEFAULT
    except ValueError:
        return FREE_BOT_GB_DEFAULT
    return value if value > 0 else FREE_BOT_GB_DEFAULT


# ------------------------------------------------------------------ arithmetic


def suggested_price_k(gb: int, ppg: float) -> int:
    """About twice what the service costs, rounded up to 10 thousand toman."""
    return _clamp(math.ceil(gb * ppg * 2 / 10_000) * 10, PRICE_MIN_K, PRICE_MAX_K)


def price_presets_k(suggested_k: int) -> list[int]:
    """Four sale prices to tap, from the suggested one up: about ×1, ×1.25,
    ×1.5 and ×2, each rounded up to 10 thousand toman."""
    out: list[int] = []
    for f in (1, 1.25, 1.5, 2):
        v = _clamp(math.ceil(suggested_k * f / 10) * 10, PRICE_MIN_K, PRICE_MAX_K)
        if v not in out:
            out.append(v)
    return out


@dataclass(frozen=True)
class Result:
    services: int
    revenue: int
    volume_gb: int
    cost: int
    profit: int
    per_service: int
    price: int
    service_cost: int
    bot_free_days: int | None  # days of their own sales a free-bot charge covers


def compute(c: Calc, ppg: float, free_gb: int) -> Result:
    price_k = c.price_k or suggested_price_k(c.gb, ppg)
    price = price_k * 1000
    services = c.customers * DAYS
    volume = services * c.gb
    service_cost = round(c.gb * ppg)
    cost = round(volume * ppg)
    revenue = services * price
    daily_gb = c.customers * c.gb
    days = math.ceil(free_gb / daily_gb) if daily_gb else None
    return Result(
        services=services,
        revenue=revenue,
        volume_gb=volume,
        cost=cost,
        profit=revenue - cost,
        per_service=price - service_cost,
        price=price,
        service_cost=service_cost,
        # The free bot is worth promising only if they'd sell through the
        # charge within a month anyway.
        bot_free_days=days if days is not None and days <= DAYS else None,
    )


# ------------------------------------------------------------------ Persian numbers

_FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")


def fa(n: int | float | str) -> str:
    """Persian digits with a Persian thousands separator: ۱۲٬۵۰۰."""
    if isinstance(n, str):
        return n.translate(_FA)
    if isinstance(n, float) and not n.is_integer():
        return f"{n:,.1f}".replace(",", "٬").replace(".", "٫").translate(_FA)
    return f"{int(n):,}".replace(",", "٬").translate(_FA)


def fa_short(toman: int) -> str:
    """۳۷٫۵ میلیون, ۸۵۰ هزار: for the small boxes on the image."""
    if abs(toman) >= 1_000_000_000:
        value, unit = toman / 1_000_000_000, "میلیارد"
    elif abs(toman) >= 1_000_000:
        value, unit = toman / 1_000_000, "میلیون"
    else:
        value, unit = toman / 1000, "هزار"
    value = round(value, 1)
    return f"{fa(int(value) if value.is_integer() else value)} {unit}"
