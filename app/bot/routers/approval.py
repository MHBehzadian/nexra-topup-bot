"""Superadmin-facing: approve/reject receipts (with a reject reason), and
message any bot user directly through the bot."""

from __future__ import annotations

from html import escape

from aiogram import Bot, F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, FSInputFile, Message

from .. import auto_approve, keyboards, texts
from ..approvals import approve_request
from ..filters import Label, SuperadminFilter
from ..nav import ALL_MENU_TEXTS, forget_section, superadmin_kb
from ..states import ApprovePartial, MessageUser, RejectReason
from ... import db

router = Router(name="approval")

router.message.filter(SuperadminFilter())
router.callback_query.filter(SuperadminFilter())


# ---- on-demand list of pending requests --------------------------------------

@router.message(Label("BTN_PENDING_REQUESTS"))
async def list_pending(message: Message) -> None:
    # Reached from the root menu, so stop returning them into a section.
    forget_section(message.from_user.id)
    pending = db.list_pending_requests()
    if not pending:
        await message.answer(texts.NO_PENDING_REQUESTS)
        return
    for req in pending:
        caption = (
            f"🧾 درخواست شارژ حجم #{req.id}\n"
            f"▪️ پنل: {req.admin_username}\n"
            f"👤 آیدی عددی: {req.admin_telegram_id}\n"
            f"📊 حجم درخواستی: {req.requested_gb:g} گیگابایت"
            + (f" + {req.bonus_gb:g} گیگ هدیه جشنواره" if req.kind == "festival" else "")
            + f"\n💰 مبلغ: {req.toman_amount:,} تومان"
        )
        markup = keyboards.approval_kb(req.id, req.admin_telegram_id)
        try:
            await message.answer_photo(
                photo=FSInputFile(req.receipt_path), caption=caption, reply_markup=markup
            )
        except Exception:
            await message.answer(caption + "\n(⚠️ فایل رسید در دسترس نیست)", reply_markup=markup)


# ---- approve ----------------------------------------------------------------

@router.callback_query(F.data.startswith("topup_approve:"))
async def approve(call: CallbackQuery, bot: Bot) -> None:
    outcome = await approve_request(bot, int(call.data.split(":")[1]), call.from_user.id)
    # A pop-up holds at most 200 characters; a longer one (the panel's own
    # error, say) made Telegram refuse it, so the tap seemed to do nothing.
    message = outcome.message
    if len(message) > 190:
        await call.answer(message[:180] + "…", show_alert=outcome.alert)
        await call.message.answer(escape(message))
    else:
        await call.answer(message, show_alert=outcome.alert)
    if outcome.finished:
        try:
            await call.message.edit_reply_markup(reply_markup=None)
        except Exception:
            pass  # already without buttons, or too old to edit


# ---- reject (asks for a reason first) ----------------------------------------

@router.callback_query(F.data.startswith("topup_reject:"))
async def start_reject(call: CallbackQuery, state: FSMContext) -> None:
    request_id = int(call.data.split(":")[1])
    req = db.get_request(request_id)
    if req is None:
        await call.answer(texts.NOT_FOUND, show_alert=True)
        return
    if req.status != "pending":
        await call.answer(texts.ALREADY_HANDLED, show_alert=True)
        return

    # Typing a reason can take longer than the automatic approver's minute; the
    # rejection has to win that race.
    auto_approve.hold(request_id)
    await state.set_state(RejectReason.reason)
    await state.update_data(
        request_id=request_id,
        held_request_id=request_id,
        origin_chat_id=call.message.chat.id,
        origin_message_id=call.message.message_id,
    )
    await call.answer()
    await call.message.answer(texts.ASK_REJECT_REASON, reply_markup=keyboards.cancel_kb())


@router.message(RejectReason.reason, ~F.text.in_(ALL_MENU_TEXTS))
async def finish_reject(message: Message, state: FSMContext, bot: Bot) -> None:
    data = await state.get_data()
    await state.clear()
    request_id = data["request_id"]
    raw_reason = (message.text or "").strip()
    reason = None if raw_reason == "-" else raw_reason

    rejected = db.mark_reviewed(
        request_id, status="rejected", reviewed_by=message.from_user.id, reason=reason
    )
    # Released only once the status is written, so there is no gap in which the
    # automatic approver could slip in ahead of the rejection.
    auto_approve.release(request_id)
    if not rejected:
        await message.answer(texts.ALREADY_HANDLED, reply_markup=superadmin_kb(message.from_user.id))
        return

    req = db.get_request(request_id)
    try:
        text = (
            texts.REQUEST_REJECTED_ADMIN_WITH_REASON.format(reason=reason)
            if reason
            else texts.REQUEST_REJECTED_ADMIN
        )
        await bot.send_message(req.admin_telegram_id, text)
    except Exception:
        pass

    await message.answer(texts.REJECTED_TOAST, reply_markup=superadmin_kb(message.from_user.id))
    try:
        await bot.edit_message_reply_markup(
            chat_id=data["origin_chat_id"],
            message_id=data["origin_message_id"],
            reply_markup=None,
        )
    except Exception:
        pass


# ---- approve only part of what the receipt claims -----------------------------
# The receipt says one amount, the bank account shows less. Rather than reject
# and make them start over, take what arrived: it is approved as if the receipt
# had said that amount, and the customer is told the difference is still owed.

@router.callback_query(F.data.startswith("topup_partial:"))
async def start_partial_approve(call: CallbackQuery, state: FSMContext) -> None:
    request_id = int(call.data.split(":")[1])
    req = db.get_request(request_id)
    if req is None:
        await call.answer(texts.NOT_FOUND, show_alert=True)
        return
    if req.status != "pending":
        await call.answer(texts.ALREADY_HANDLED, show_alert=True)
        return

    # Same race as a rejection: the automatic approver must not approve the
    # full amount while the real one is being typed.
    auto_approve.hold(request_id)
    await state.set_state(ApprovePartial.amount)
    await state.update_data(
        request_id=request_id,
        held_request_id=request_id,
        origin_chat_id=call.message.chat.id,
        origin_message_id=call.message.message_id,
    )
    prompt = texts.ASK_PARTIAL_APPROVE_AMOUNT.format(amount=req.toman_amount)
    if req.kind in ("topup", "festival"):
        prompt += texts.PARTIAL_APPROVE_TOPUP_NOTE
    await call.answer()
    await call.message.answer(prompt, reply_markup=keyboards.cancel_kb())


@router.message(ApprovePartial.amount, ~F.text.in_(ALL_MENU_TEXTS))
async def finish_partial_approve(message: Message, state: FSMContext, bot: Bot) -> None:
    data = await state.get_data()
    request_id = data["request_id"]
    req = db.get_request(request_id)
    if req is None or req.status != "pending":
        await state.clear()
        auto_approve.release(request_id)
        await message.answer(texts.ALREADY_HANDLED, reply_markup=superadmin_kb(message.from_user.id))
        return

    raw = (message.text or "").strip().replace(",", "").replace("٬", "")
    if not raw.isdigit() or not 0 < int(raw) < req.toman_amount:
        await message.answer(
            texts.INVALID_PARTIAL_APPROVE_AMOUNT.format(amount=req.toman_amount)
        )
        return
    await state.clear()
    received, claimed = int(raw), req.toman_amount

    # Short money can't buy the traffic it was meant for, so a traffic purchase
    # becomes wallet credit; every other kind already pays down by the amount.
    # A festival purchase short of its price loses its place in the festival
    # with it: as wallet credit it no longer counts towards the five.
    kind = "wallet" if req.kind in ("topup", "festival") else req.kind
    if not db.adjust_pending_request(request_id, amount=received, kind=kind):
        auto_approve.release(request_id)
        await message.answer(texts.ALREADY_HANDLED, reply_markup=superadmin_kb(message.from_user.id))
        return

    outcome = await approve_request(bot, request_id, message.from_user.id)
    auto_approve.release(request_id)
    if not outcome.ok:
        await message.answer(outcome.message, reply_markup=superadmin_kb(message.from_user.id))
        return

    notice = (
        texts.PARTIAL_RECEIPT_TOPUP_CUSTOMER
        if req.kind in ("topup", "festival")
        else texts.PARTIAL_RECEIPT_CUSTOMER
    ).format(claimed=claimed, received=received)
    try:
        await bot.send_message(req.admin_telegram_id, notice)
    except Exception:
        pass

    await message.answer(
        texts.PARTIAL_APPROVED_DONE.format(id=request_id, received=received, claimed=claimed),
        reply_markup=superadmin_kb(message.from_user.id),
    )
    try:
        await bot.edit_message_reply_markup(
            chat_id=data["origin_chat_id"],
            message_id=data["origin_message_id"],
            reply_markup=None,
        )
    except Exception:
        pass


# ---- message any bot user ----------------------------------------------------

@router.callback_query(F.data.startswith("msg_user:"))
async def start_message_user(call: CallbackQuery, state: FSMContext) -> None:
    target_id = int(call.data.split(":")[1])
    await state.set_state(MessageUser.text)
    await state.update_data(target_telegram_id=target_id)
    await call.answer()
    await call.message.answer(texts.ASK_MESSAGE_TEXT, reply_markup=keyboards.cancel_kb())


@router.message(MessageUser.text, ~F.text.in_(ALL_MENU_TEXTS))
async def finish_message_user(message: Message, state: FSMContext, bot: Bot) -> None:
    data = await state.get_data()
    await state.clear()
    target_id = data["target_telegram_id"]
    try:
        await bot.send_message(target_id, texts.INCOMING_MESSAGE_PREFIX + (message.text or ""))
        await message.answer(texts.MESSAGE_SENT, reply_markup=superadmin_kb(message.from_user.id))
    except Exception:
        await message.answer(texts.MESSAGE_FAILED, reply_markup=superadmin_kb(message.from_user.id))
