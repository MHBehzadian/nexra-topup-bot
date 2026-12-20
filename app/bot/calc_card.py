"""The calculator's result as an image: one 1080x1350 card a prospect can keep
or pass on, saying what their numbers earn them as a Nexra reseller.

Light and plain: the wordmark, their customers a day, the monthly profit in
large blue figures, a bar of ticks splitting the sale into their share and
the traffic bought from us, three figures for the month, and the free sales
bot when they asked for one. Everything lines up on the right, as Persian
reads.

Persian needs real text shaping (joined letters, right-to-left), which Pillow
does only when it was built with libraqm and finds FriBiDi at runtime (the
Dockerfile installs it). Without either, `render` returns None and the bot
sends the same result as text alone.
"""

from __future__ import annotations

import io
import logging
from functools import lru_cache
from pathlib import Path

from . import texts
from .calc import Calc, Result, fa, fa_short

logger = logging.getLogger(__name__)

ASSETS = Path(__file__).resolve().parent.parent / "assets"
FONTS = ASSETS / "fonts"
WORDMARK = ASSETS / "nexra-wordmark.png"

W, H = 1080, 1350
MARGIN = 80
RIGHT, LEFT = W - MARGIN, MARGIN

WHITE = (255, 255, 255)
INK = (17, 24, 39)
MUTE = (75, 85, 99)
BLUE = (47, 109, 228)
BLUE_SOFT = (211, 222, 247)
RULE = (213, 220, 229)

TICKS = 50


def available() -> bool:
    try:
        from PIL import features
    except ImportError:
        return False
    try:
        return bool(features.check("raqm"))
    except Exception:
        return False


@lru_cache(maxsize=32)
def _font(weight: str, size: int):
    from PIL import ImageFont

    return ImageFont.truetype(
        str(FONTS / f"Vazirmatn-{weight}.ttf"), size, layout_engine=ImageFont.Layout.RAQM
    )


def _text(draw, xy, text, font, fill, anchor="rm"):
    """Right-to-left text; by default its right edge sits on x."""
    draw.text(xy, text, font=font, fill=fill, anchor=anchor, direction="rtl", language="fa")


def _width(draw, text, font) -> float:
    return draw.textlength(text, font=font, direction="rtl", language="fa")


def _fit(draw, text, weight, size, min_size, max_width):
    """The largest size up to `size` at which the text fits `max_width`."""
    while size > min_size and _width(draw, text, _font(weight, size)) > max_width:
        size -= 4
    return _font(weight, size)


def _check(draw, right, cy, size=26):
    """A tick mark whose right end sits on `right`."""
    s = size / 26
    points = [(right - 26 * s, cy), (right - 16 * s, cy + 10 * s), (right, cy - 10 * s)]
    draw.line(points, fill=BLUE, width=max(3, round(5 * s)), joint="curve")


def _draw(c: Calc, r: Result, free_gb: int) -> bytes:
    from PIL import Image, ImageDraw

    img = Image.new("RGB", (W, H), WHITE)
    draw = ImageDraw.Draw(img)

    # Wordmark, top right.
    if WORDMARK.exists():
        mark = Image.open(WORDMARK).convert("RGBA")
        mw = 296
        mark = mark.resize((mw, round(mark.height * mw / mark.width)), Image.LANCZOS)
        img.paste(mark, (RIGHT - mw, 92), mark)

    # Who this is for, and what it says.
    _text(draw, (RIGHT, 282), texts.CARD_LINE_CUSTOMERS.format(customers=fa(c.customers)),
          _fit(draw, texts.CARD_LINE_CUSTOMERS.format(customers=fa(c.customers)), "Black", 64, 40, RIGHT - LEFT), INK)
    _text(draw, (RIGHT, 368), texts.CARD_LINE_PROFIT, _font("Regular", 36), MUTE)

    # The profit, large and blue on the right; the currency on the left.
    unit_font = _font("Bold", 42)
    _text(draw, (LEFT, 536), texts.CARD_UNIT, unit_font, INK, anchor="lm")
    room = RIGHT - LEFT - _width(draw, texts.CARD_UNIT, unit_font) - 50
    big = fa(r.profit)
    _text(draw, (RIGHT, 500), big, _fit(draw, big, "Black", 176, 80, room), BLUE)

    # The sale split in ticks: their share on the right, the traffic on the left.
    share = 0 if r.revenue <= 0 else max(0, min(100, round(r.profit * 100 / r.revenue)))
    cost_share = 100 - share
    mine = round(TICKS * share / 100)
    step = (RIGHT - LEFT) / (TICKS - 1)
    tick_w, top, bottom = 7, 643, 713
    for i in range(TICKS):
        x = RIGHT - i * step  # counted from the right
        colour = BLUE if i < mine else BLUE_SOFT
        draw.rounded_rectangle((x - tick_w / 2, top, x + tick_w / 2, bottom), tick_w / 2, fill=colour)
    _text(draw, (RIGHT, 756), texts.CARD_SHARE_PROFIT.format(percent=fa(share)), _font("Bold", 28), INK)
    _text(draw, (LEFT, 756), texts.CARD_SHARE_COST.format(percent=fa(cost_share)), _font("Regular", 28), MUTE, anchor="lm")

    # Three figures for the month between two rules, right to left.
    draw.line((LEFT, 882, RIGHT, 882), fill=RULE, width=2)
    draw.line((LEFT, 1070, RIGHT, 1070), fill=RULE, width=2)
    stats = [
        (fa(r.services), texts.CARD_STAT_SERVICES),
        (fa_short(r.revenue), texts.CARD_STAT_REVENUE),
        (fa(r.volume_gb), texts.CARD_STAT_VOLUME),
    ]
    col = (RIGHT - LEFT) / 3
    pad = 39
    for i, (value, label) in enumerate(stats):
        col_right = RIGHT - i * col
        col_left = col_right - col
        right = col_right if i == 0 else col_right - pad
        if i < 2:
            sep = col_left
            draw.line((sep, 918, sep, 1034), fill=RULE, width=2)
        width = (right - (col_left + pad)) if i < 2 else (right - LEFT)
        _text(draw, (right, 952), value, _fit(draw, value, "Black", 48, 28, width), INK)
        _text(draw, (right, 1012), label, _font("Regular", 28), MUTE)

    # The free sales bot, when they asked for one.
    note_y = 1257
    if c.bot == 1:
        line = (
            texts.CARD_BOT_FREE
            if r.bot_free_days is not None
            else texts.CARD_BOT_CONDITION.format(free_gb=fa(free_gb))
        )
        _check(draw, RIGHT, 1201)
        _text(draw, (RIGHT - 46, 1201), line, _fit(draw, line, "Bold", 34, 24, RIGHT - LEFT - 46), INK)
    else:
        note_y = 1201
    _text(draw, (RIGHT, note_y), texts.CARD_NOTE, _font("Regular", 25), MUTE)

    out = io.BytesIO()
    img.save(out, "PNG", optimize=True)
    return out.getvalue()


def render(c: Calc, r: Result, free_gb: int) -> bytes | None:
    """The card as PNG bytes, or None where Persian can't be drawn properly."""
    if not available():
        return None
    try:
        return _draw(c, r, free_gb)
    except Exception:
        logger.exception("calculator card failed to render")
        return None
