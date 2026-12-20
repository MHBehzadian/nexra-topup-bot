"""The calculator's result as an image: one 1080x1350 card a prospect can keep
or pass on, saying what their numbers earn them as a Nexra reseller.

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
LOGO = ASSETS / "nexra-logo.png"

W, H = 1080, 1350
NAVY = (11, 18, 32)
PANEL = (255, 255, 255, 16)
PANEL_LINE = (255, 255, 255, 30)
INK = (236, 243, 255)
MUTE = (150, 168, 196)
CYAN = (25, 227, 255)
BLUE = (45, 107, 255)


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


def _gradient(size: tuple[int, int]):
    """Cyan to blue, top-left to bottom-right, like the logo."""
    from PIL import Image

    w, h = size
    small = Image.new("RGB", (64, 64))
    px = small.load()
    for y in range(64):
        for x in range(64):
            t = (x + y) / 126
            px[x, y] = tuple(round(CYAN[i] + (BLUE[i] - CYAN[i]) * t) for i in range(3))
    return small.resize((max(w, 1), max(h, 1)))


def _text(draw, xy, text, font, fill, anchor="mm"):
    draw.text(xy, text, font=font, fill=fill, anchor=anchor, direction="rtl", language="fa")


def _gradient_text(img, xy, text, font, anchor="mm"):
    from PIL import Image, ImageDraw

    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).text(xy, text, font=font, fill=255, anchor=anchor, direction="rtl", language="fa")
    box = mask.getbbox()
    if not box:
        return
    grad = _gradient((box[2] - box[0], box[3] - box[1]))
    layer = Image.new("RGB", img.size)
    layer.paste(grad, box[:2])
    img.paste(layer, (0, 0), mask)


def _background():
    from PIL import Image, ImageDraw, ImageFilter

    img = Image.new("RGB", (W, H), NAVY)
    glow = Image.new("RGB", (W, H), NAVY)
    g = ImageDraw.Draw(glow)
    g.ellipse((-200, -380, 1280, 520), fill=(14, 70, 96))
    g.ellipse((-260, 900, 1340, 1700), fill=(20, 44, 120))
    return Image.blend(img, glow.filter(ImageFilter.GaussianBlur(160)), 0.9)


def _box(img, rect, radius, fill, outline=None):
    from PIL import Image, ImageDraw

    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).rounded_rectangle(rect, radius, fill=fill, outline=outline, width=2)
    img.paste(layer, (0, 0), layer)


def _pill(img, center_y, text, font):
    """A gradient pill with dark text, centred."""
    from PIL import Image, ImageDraw

    probe = ImageDraw.Draw(img)
    left, top, right, bottom = probe.textbbox((0, 0), text, font=font, direction="rtl", language="fa")
    w, h = right - left + 80, 84
    x0, y0 = (W - w) // 2, center_y - h // 2
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((x0, y0, x0 + w, y0 + h), h // 2, fill=255)
    layer = Image.new("RGB", img.size)
    layer.paste(_gradient((w, h)), (x0, y0))
    img.paste(layer, (0, 0), mask)
    _text(ImageDraw.Draw(img), (W // 2, center_y), text, font, NAVY)


def _draw(c: Calc, r: Result, free_gb: int, bot_username: str | None) -> bytes:
    from PIL import Image, ImageDraw

    img = _background()
    draw = ImageDraw.Draw(img)

    if LOGO.exists():
        logo = Image.open(LOGO).convert("RGBA")
        lw = 250
        logo = logo.resize((lw, round(logo.height * lw / logo.width)))
        img.paste(logo, ((W - lw) // 2, 90), logo)

    _text(draw, (W // 2, 360), texts.CARD_LINE_CUSTOMERS.format(customers=fa(c.customers)), _font("Bold", 50), INK)
    _text(draw, (W // 2, 436), texts.CARD_LINE_PROFIT, _font("Regular", 42), MUTE)

    big = fa(r.profit)
    size = 170
    while size > 90 and draw.textlength(big, font=_font("Black", size), direction="rtl", language="fa") > W - 140:
        size -= 10
    _gradient_text(img, (W // 2, 590), big, _font("Black", size))
    _text(draw, (W // 2, 720), texts.CARD_UNIT, _font("Bold", 46), INK)

    # Three boxes, right to left as Persian reads.
    stats = [
        (fa(r.services), texts.CARD_STAT_SERVICES),
        (fa_short(r.revenue), texts.CARD_STAT_REVENUE),
        (fa(r.volume_gb), texts.CARD_STAT_VOLUME),
    ]
    gap, margin = 28, 70
    bw = (W - 2 * margin - 2 * gap) // 3
    top, bh = 800, 170
    for i, (value, label) in enumerate(stats):
        x1 = W - margin - i * (bw + gap)
        x0 = x1 - bw
        _box(img, (x0, top, x1, top + bh), 30, PANEL, PANEL_LINE)
        cx = (x0 + x1) // 2
        vsize = 50
        while vsize > 30 and draw.textlength(value, font=_font("Black", vsize), direction="rtl", language="fa") > bw - 30:
            vsize -= 4
        _text(draw, (cx, top + 68), value, _font("Black", vsize), INK)
        _text(draw, (cx, top + 125), label, _font("Regular", 30), MUTE)

    if c.bot == 1:
        label = (
            texts.CARD_BOT_FREE
            if r.bot_free_days is not None
            else texts.CARD_BOT_CONDITION.format(free_gb=fa(free_gb))
        )
        _pill(img, 1068, label, _font("Bold", 36))

    footer_y = 1218
    _box(img, (margin, footer_y - 52, W - margin, footer_y + 52), 30, PANEL, PANEL_LINE)
    if bot_username:
        draw.text(
            (W // 2, footer_y), texts.CARD_FOOTER.format(bot_username=f"\u2066@{bot_username}\u2069"),
            font=_font("Bold", 38), fill=CYAN, anchor="mm", direction="rtl", language="fa",
        )
    else:
        _text(draw, (W // 2, footer_y), texts.CARD_NOTE, _font("Regular", 32), MUTE)
    if bot_username:
        _text(draw, (W // 2, 1310), texts.CARD_NOTE, _font("Regular", 26), MUTE)

    out = io.BytesIO()
    img.save(out, "PNG", optimize=True)
    return out.getvalue()


def render(c: Calc, r: Result, free_gb: int, bot_username: str | None) -> bytes | None:
    """The card as PNG bytes, or None where Persian can't be drawn properly."""
    if not available():
        return None
    try:
        return _draw(c, r, free_gb, bot_username)
    except Exception:
        logger.exception("calculator card failed to render")
        return None
