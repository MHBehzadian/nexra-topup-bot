"""Shared helpers for manual invoices — deadlines and formatting.

Invoices are deliberately independent of panels: they bill for anything done by
hand (a one-off setup, a migration, extra support) for someone who may not even
own a panel.
"""

from __future__ import annotations

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from . import texts

TEHRAN = ZoneInfo("Asia/Tehran")

# key -> (name of the button label in texts, offset from now; None means no
# deadline at all). Names rather than the labels, which can be changed from the
# Nexra panel after this module has loaded.
#
# Any number of days can also be typed instead. An invoice with a deadline
# locks the customer's panels the moment that deadline passes unpaid.
DUE_OPTIONS: dict[str, tuple[str, timedelta | None]] = {
    "1d": ("DUE_1_DAY", timedelta(days=1)),
    "3d": ("DUE_3_DAYS", timedelta(days=3)),
    "5d": ("DUE_5_DAYS", timedelta(days=5)),
    "1w": ("DUE_1_WEEK", timedelta(days=7)),
    "none": ("DUE_NONE", None),
}

# The longest deadline that can be typed.
MAX_DUE_DAYS = 365


def due_in_days(days: int) -> str:
    """The deadline `days` days from now, to the minute, as an ISO string."""
    return (datetime.now(TEHRAN) + timedelta(days=days)).isoformat()


def due_at_for(key: str) -> str | None:
    """Absolute deadline for a chosen option, as an ISO string (None = open-ended)."""
    label_offset = DUE_OPTIONS.get(key)
    if not label_offset:
        return None
    _, offset = label_offset
    if offset is None:
        return None
    return (datetime.now(TEHRAN) + offset).isoformat()


def describe_due(due_at: str | None) -> str:
    """Human-readable deadline, including how overdue it already is."""
    if not due_at:
        return texts.DUE_NONE
    try:
        due = datetime.fromisoformat(due_at).astimezone(TEHRAN)
    except Exception:
        return texts.DUE_NONE

    now = datetime.now(TEHRAN)
    stamp = due.strftime("%Y-%m-%d %H:%M")
    if now >= due:
        days = (now - due).days
        return f"{stamp} (سررسید گذشته — {days} روز)" if days else f"{stamp} (سررسید گذشته)"
    return stamp


def is_due(due_at: str | None) -> bool:
    """Whether this invoice has reached its deadline and should be chased."""
    if not due_at:
        return False
    try:
        return datetime.now(TEHRAN) >= datetime.fromisoformat(due_at).astimezone(TEHRAN)
    except Exception:
        return False
