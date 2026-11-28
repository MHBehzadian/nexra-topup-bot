"""Gregorian → Persian (Jalali) dates, for dates shown to customers."""

from __future__ import annotations

from datetime import date

MONTHS = (
    "فروردین", "اردیبهشت", "خرداد", "تیر", "مرداد", "شهریور",
    "مهر", "آبان", "آذر", "دی", "بهمن", "اسفند",
)
_FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")


def to_jalali(d: date) -> tuple[int, int, int]:
    """(year, month, day) in the Persian calendar."""
    gy, gm, gd = d.year, d.month, d.day
    g_days = (0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334)
    gy2 = gy + 1 if gm > 2 else gy
    days = (
        355666 + 365 * gy + (gy2 + 3) // 4 - (gy2 + 99) // 100 + (gy2 + 399) // 400
        + gd + g_days[gm - 1]
    )
    jy = -1595 + 33 * (days // 12053)
    days %= 12053
    jy += 4 * (days // 1461)
    days %= 1461
    if days > 365:
        jy += (days - 1) // 365
        days = (days - 1) % 365
    if days < 186:
        jm, jd = 1 + days // 31, 1 + days % 31
    else:
        jm, jd = 7 + (days - 186) // 30, 1 + (days - 186) % 30
    return jy, jm, jd


def fa_digits(value) -> str:
    return str(value).translate(_FA)


def long_date(d: date) -> str:
    """"۱۲ آذر ۱۴۰۵"."""
    y, m, day = to_jalali(d)
    return f"{fa_digits(day)} {MONTHS[m - 1]} {fa_digits(y)}"
