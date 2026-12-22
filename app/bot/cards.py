"""The cards customers pay to. There can be several: each customer is given one
at random and keeps it, so the money is spread over the cards while nobody sees
a different number from one payment to the next.
"""

from __future__ import annotations

from html import escape

from . import texts
from .. import db


def number_for(telegram_id: int) -> str | None:
    """The card this customer pays to, or None if no card is set at all."""
    return db.card_for(telegram_id)


def receipt_note(number: str | None) -> str:
    """A line for the superadmin's copy of a receipt: which card to look for the
    money on. `number` is the one the customer was shown for this payment. Left
    out while there is only one card, when it would say nothing."""
    if not number or len(db.list_cards()) < 2:
        return ""
    return texts.CARD_RECEIPT_NOTE.format(card=escape(number))


def overview() -> str:
    cards = db.list_cards()
    if not cards:
        return texts.CARDS_NONE
    lines = "".join(
        texts.CARDS_LINE.format(n=n, card=escape(c.number), users=c.users)
        for n, c in enumerate(cards, 1)
    )
    return texts.CARDS_HEADER + lines + (texts.CARDS_FOOTER if len(cards) > 1 else "")
