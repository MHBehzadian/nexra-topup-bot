"""Bot middlewares."""

from __future__ import annotations

import logging

from aiogram import BaseMiddleware
from aiogram.dispatcher.event.bases import UNHANDLED
from aiogram.types import CallbackQuery, Message
from aiogram.types import User as TgUser

from .. import db
from ..config import settings
from . import customize, keyboards, texts
from .states import Announce

logger = logging.getLogger(__name__)

_MEMBER_OK = {"member", "administrator", "creator"}

# The /start link someone came in with (a channel post's button, the site's
# «درخواست همکاری») while the gate stopped them: «عضو شدم» carries on with it,
# so joining doesn't lose where they were headed. In the button's callback
# data when it fits (64 bytes), here otherwise; a restart loses only these.
_pending_start: dict[int, str] = {}
_CB_PREFIX = "fj_check:"


def _resume_token(user_id: int, event) -> str:
    if not isinstance(event, Message) or not (event.text or "").startswith("/start"):
        return ""
    parts = event.text.split(maxsplit=1)
    payload = parts[1].strip() if len(parts) > 1 else ""
    if not payload:
        return "s"  # a bare /start: still worth running again for them
    if len(_CB_PREFIX) + 2 + len(payload) <= 64:
        return "p:" + payload
    _pending_start[user_id] = payload
    return "m"


def take_resume(user_id: int, token: str) -> str | None:
    """The /start payload «عضو شدم» resumes ("" for a bare /start), or None
    when the gate stopped something other than /start."""
    if token.startswith("p:"):
        return token[2:]
    if token == "m":
        return _pending_start.pop(user_id, "")
    if token == "s":
        return ""
    return None


class ForceJoinMiddleware(BaseMiddleware):
    """If force-join is turned on and a channel is configured (both set by the
    superadmin from inside the bot), users must join that channel before using
    the bot. Superadmins bypass. If membership can't be checked (e.g. the bot
    isn't an admin of the channel), users are let through rather than locked out.
    """

    async def __call__(self, handler, event, data):
        tg_user: TgUser | None = data.get("event_from_user")
        bot = data.get("bot")
        if tg_user is None or tg_user.id in settings.superadmin_id_list:
            return await handler(event, data)

        enabled = db.get_setting("force_join_enabled") == "1"
        channel = db.get_setting("force_join_channel")
        if not enabled or not channel:
            return await handler(event, data)

        try:
            member = await bot.get_chat_member(channel, tg_user.id)
            ok = member.status in _MEMBER_OK
        except Exception as exc:
            # Fail open: a misconfigured channel must not lock everyone out of a
            # paid service. Logged loudly because it silently disables the gate.
            logger.warning("force-join check failed for channel %s: %s", channel, exc)
            ok = True

        if ok:
            return await handler(event, data)

        if isinstance(event, CallbackQuery):
            await event.answer(texts.FORCE_JOIN_TEXT, show_alert=True)
        try:
            await bot.send_message(
                tg_user.id, texts.FORCE_JOIN_TEXT,
                reply_markup=keyboards.force_join_kb(channel, _resume_token(tg_user.id, event)),
            )
        except Exception:
            # Nothing left to do if we can't even message them — swallowing it
            # keeps one blocked user from raising out of every update.
            pass
        return None


class ButtonTapMiddleware(BaseMiddleware):
    """Hands a tap on a reply button with a premium icon to the handlers as the
    button's plain label, so they recognise it (see customize.tapped_label)."""

    async def __call__(self, handler, event, data):
        if not isinstance(event, Message):
            return await handler(event, data)
        # Typing a button's label for a post: the premium emoji in front of it
        # is the point, so it must not be read as a tap and stripped.
        if data.get("raw_state") == Announce.label.state:
            return await handler(event, data)
        label = customize.tapped_label(event.text, event.entities)
        if label is not None:
            event = event.model_copy(update={"text": label, "entities": None})
        result = await handler(event, data)
        if result is UNHANDLED and event.text:
            # Nothing took it. Logged exactly as it arrived, so a button whose
            # tap still isn't recognised shows what Telegram really sent.
            logger.info(
                "unhandled message from %s: text=%r entities=%r",
                event.from_user.id if event.from_user else None,
                event.text,
                [(e.type, e.offset, e.length) for e in event.entities or []],
            )
        return result
