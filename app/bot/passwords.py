"""What a customer may choose as a panel's username and password, whether for a
new panel or when changing a password. The superadmin's own forms don't use it.

Kept lenient: a length, a letter and a digit, and not one of the combinations
everybody tries first. The length and the letter-and-digit part are the Nexra
panel's own rule for panels made by resellers, checked here so that a bad
choice is asked again straight away.
"""

from __future__ import annotations

import re

from . import texts

MIN_USERNAME = 5
MIN_PASSWORD = 6

_USERNAME = re.compile(rf"^[A-Za-z0-9_.-]{{{MIN_USERNAME},32}}$")

# Runs along the alphabet, the digits and the keyboard's rows.
_RUNS = ("abcdefghijklmnopqrstuvwxyz", "01234567890", "qwertyuiop", "asdfghjkl", "zxcvbnm")
_WORDS = {
    "pass", "password", "passwd", "admin", "administrator", "user", "username", "test",
    "root", "login", "welcome", "nexra", "panel", "vpn", "iran", "qwertz", "iloveyou",
}
_COMMON = {"p@ssw0rd", "p@ssword1", "passw0rd", "pa55word", "1q2w3e", "1q2w3e4r", "1q2w3e4r5t", "q1w2e3", "q1w2e3r4"}


def username_ok(username: str) -> bool:
    return bool(_USERNAME.match(username))


def _obvious(part: str) -> bool:
    """One stretch of letters or digits that carries no secret on its own."""
    if len(set(part)) == 1 or part in _WORDS:
        return True
    return any(part in run or part in run[::-1] for run in _RUNS)


def is_easy(password: str, username: str = "") -> bool:
    """abc123, pass1234, admin@123, a111111, or the username itself. Anything with one
    part that isn't obvious (ali12345, nexra2026) passes."""
    low = password.lower()
    if low in _COMMON or low == username.lower():
        return True
    # Many short parts (k7m2x9) or several symbols are random enough as they are.
    parts = re.findall(r"[a-z]+|\d+", low)
    symbols = len(re.sub(r"[a-z\d]", "", low))
    return symbols < 2 and len(parts) <= 2 and all(map(_obvious, parts))


def problem(password: str, username: str = "") -> str | None:
    """What to tell the customer about this password; None if it will do."""
    if not (
        MIN_PASSWORD <= len(password) <= 64
        and all(33 <= ord(c) <= 126 for c in password)
        and re.search(r"[A-Za-z]", password)
        and re.search(r"[0-9]", password)
    ):
        return texts.INVALID_SUBPANEL_PASSWORD
    if is_easy(password, username):
        return texts.EASY_PASSWORD
    return None
