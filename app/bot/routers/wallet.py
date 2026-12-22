"""The money side of the bot: wallet, invoices and weekly-credit payments.

A wallet top-up, an invoice payment and a debt settlement all go through the
same receipt → superadmin approval path as a traffic purchase; what differs is
the request's `kind`, which decides what approval actually does (approvals.py).

None of it opens to someone we have no business with yet. The wallet — and with
it the card number — appears once they own a panel or have been billed.
"""

from __future__ import annotations

import os
import uuid

from aiogram import Bot, F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, FSInputFile, Message

from .. import auto_approve, cards, keyboards, server_fees, texts
from ..filters import Label
from ..bills import open_bills, render_for_customer, urgency
from ..nav import ALL_MENU_TEXTS, menu_kb_for
from ..states import DebtPayment, InvoicePayment, PartPayment, PayAllBills, WalletTopUp
from ... import db
from ...config import settings

router = Router(name="wallet")


def _parse_toman(raw: str | None) -> int | None:
    cleaned = (raw or "").strip().replace(",", "").replace("٬", "")
    return int(cleaned) if cleaned.isdigit() and int(cleaned) > 0 else None


async def _save_receipt(message: Message, bot: Bot) -> str:
    os.makedirs(settings.media_dir, exist_ok=True)
    path = os.path.join(settings.media_dir, f"receipt_{uuid.uuid4().hex}.jpg")
    await bot.download(message.photo[-1], destination=path)
    return path


async def _send_to_superadmins(bot: Bot, path: str, caption: str, request_id: int, user_id: int) -> None:
    caption += auto_approve.caption_note()
    for superadmin_id in settings.superadmin_id_list:
        try:
            await bot.send_photo(
                superadmin_id,
                photo=FSInputFile(path),
                caption=caption,
                reply_markup=keyboards.approval_kb(request_id, user_id),
            )
        except Exception:
            continue


async def _has_access(message: Message, user_id: int) -> bool:
    """A hidden button isn't a gate — an old keyboard or typed text still gets
    here — so every way in to the card number checks this itself."""
    if db.has_billing_account(user_id):
        return True
    await message.answer(texts.WALLET_NOT_AVAILABLE, reply_markup=await menu_kb_for(user_id))
    return False


# ---- wallet balance & top-up -------------------------------------------------

@router.message(Label("BTN_WALLET"))
async def show_wallet(message: Message) -> None:
    if not await _has_access(message, message.from_user.id):
        return
    balance = db.get_wallet_balance(message.from_user.id)
    await message.answer(
        texts.WALLET_BALANCE.format(balance=balance), reply_markup=keyboards.wallet_kb()
    )


@router.callback_query(F.data == "wallet_charge")
async def start_wallet_charge(call: CallbackQuery, state: FSMContext) -> None:
    await call.answer()
    if not await _has_access(call.message, call.from_user.id):
        return
    await state.set_state(WalletTopUp.amount)
    await call.message.answer(texts.ASK_WALLET_AMOUNT, reply_markup=keyboards.wallet_amount_kb())


async def _ask_for_receipt(message: Message, state: FSMContext, amount: int, user_id: int) -> None:
    # This is where the card number is revealed, so it is gated here too, not
    # only at the menu: an amount picker left over in the chat must not get past.
    if not await _has_access(message, user_id):
        await state.clear()
        return

    card_number = cards.number_for(user_id)
    if not card_number:
        await state.clear()
        await message.answer(texts.CARD_NOT_CONFIGURED, reply_markup=await menu_kb_for(user_id))
        return

    await state.update_data(wallet_amount=amount, card=card_number)
    await state.set_state(WalletTopUp.receipt)
    await message.answer(
        texts.WALLET_CHARGE_INSTRUCTIONS.format(amount=amount, card_number=card_number),
        reply_markup=keyboards.cancel_kb(),
    )


@router.callback_query(F.data.startswith("wallet_amt:"), WalletTopUp.amount)
async def pick_wallet_amount(call: CallbackQuery, state: FSMContext) -> None:
    choice = call.data.split(":", 1)[1]
    await call.answer()
    if choice == "custom":
        await call.message.answer(
            texts.ASK_WALLET_CUSTOM_AMOUNT, reply_markup=keyboards.cancel_kb()
        )
        return
    await _ask_for_receipt(call.message, state, int(choice), call.from_user.id)


@router.message(WalletTopUp.amount, ~F.text.in_(ALL_MENU_TEXTS))
async def get_wallet_amount(message: Message, state: FSMContext) -> None:
    amount = _parse_toman(message.text)
    if amount is None:
        await message.answer(texts.INVALID_WALLET_AMOUNT)
        return
    await _ask_for_receipt(message, state, amount, message.from_user.id)


@router.message(WalletTopUp.receipt, ~F.text.in_(ALL_MENU_TEXTS))
async def get_wallet_receipt(message: Message, state: FSMContext, bot: Bot) -> None:
    if not message.photo:
        await message.answer(texts.NOT_A_PHOTO)
        return

    data = await state.get_data()
    await state.clear()
    amount = data["wallet_amount"]
    path = await _save_receipt(message, bot)

    request_id = db.create_request(
        admin_telegram_id=message.from_user.id,
        admin_username=None,
        requested_gb=0,
        toman_amount=amount,
        receipt_path=path,
        kind="wallet",
    )

    await message.answer(
        texts.WALLET_CHARGE_SUBMITTED, reply_markup=await menu_kb_for(message.from_user.id)
    )
    await _send_to_superadmins(
        bot,
        path,
        f"💼 درخواست شارژ کیف پول #{request_id}\n"
        f"👤 آیدی عددی: {message.from_user.id}\n"
        f"💰 مبلغ: {amount:,} تومان" + cards.receipt_note(data.get("card")),
        request_id,
        message.from_user.id,
    )


# ---- invoices and weekly credit, as one list ----------------------------------

@router.message(Label("BTN_MY_INVOICES"))
async def my_invoices(message: Message) -> None:
    # An invoice and a weekly-credit debt are the same thing to whoever owes
    # them, so they come as one list, most urgent first.
    bills = sorted(open_bills(message.from_user.id), key=urgency, reverse=True)
    # When their sales bots' next server-fee invoices go out, under what is owed.
    fees = await server_fees.upcoming(message.from_user.id) or []
    fee_text = ""
    if fees:
        fee_text = texts.BOT_FEE_UPCOMING_HEADER + "".join(
            texts.BOT_FEE_UPCOMING_LINE.format(
                bot=server_fees.bot_name(b), when=server_fees.describe_next(at), eur=settings.bot_fee_eur
            )
            if at
            else texts.BOT_FEE_UPCOMING_OFF.format(bot=server_fees.bot_name(b))
            for b, at in fees
        )
    if not bills:
        await message.answer(texts.NO_MY_INVOICES + ("\n\n" + fee_text if fee_text else ""))
        return

    if len(bills) > 1:
        await message.answer(
            texts.MY_BILLS_SUMMARY.format(total=sum(b.amount for b in bills), count=len(bills))
        )
    for bill in bills:
        await message.answer(render_for_customer(bill), reply_markup=keyboards.bill_pay_kb(bill))
    if fee_text:
        await message.answer(fee_text)


# ---- everything owed, paid in one go -----------------------------------------
# Offered from the lock notice, where paying bill by bill is exactly the friction
# that let the debt build up in the first place.

@router.callback_query(F.data == "bills_all")
async def show_all_bills(call: CallbackQuery) -> None:
    items = sorted(open_bills(call.from_user.id), key=urgency, reverse=True)
    await call.answer()
    if not items:
        await call.message.answer(texts.NO_MY_INVOICES)
        return
    await call.message.answer(
        texts.MY_BILLS_SUMMARY.format(total=sum(b.amount for b in items), count=len(items))
    )
    for bill in items:
        await call.message.answer(
            render_for_customer(bill), reply_markup=keyboards.bill_pay_kb(bill)
        )


@router.callback_query(F.data == "pay_all")
async def start_pay_all(call: CallbackQuery, state: FSMContext) -> None:
    items = open_bills(call.from_user.id)
    total = sum(b.amount for b in items)
    if total <= 0:
        await call.answer(texts.PAY_ALL_NOTHING, show_alert=True)
        return

    card_number = cards.number_for(call.from_user.id)
    if not card_number:
        await call.answer()
        await call.message.answer(texts.CARD_NOT_CONFIGURED)
        return

    await call.answer()
    await state.set_state(PayAllBills.receipt)
    await state.update_data(pay_all_amount=total, card=card_number)
    await call.message.answer(
        texts.PAY_ALL_INSTRUCTIONS.format(
            amount=total, count=len(items), card_number=card_number
        ),
        reply_markup=keyboards.cancel_kb(),
    )


@router.message(PayAllBills.receipt, ~F.text.in_(ALL_MENU_TEXTS))
async def get_pay_all_receipt(message: Message, state: FSMContext, bot: Bot) -> None:
    if not message.photo:
        await message.answer(texts.NOT_A_PHOTO)
        return

    data = await state.get_data()
    await state.clear()
    amount = data["pay_all_amount"]
    path = await _save_receipt(message, bot)

    request_id = db.create_request(
        admin_telegram_id=message.from_user.id,
        admin_username=None,
        requested_gb=0,
        toman_amount=amount,
        receipt_path=path,
        kind="settle_all",
    )

    await message.answer(
        texts.PAY_ALL_SUBMITTED, reply_markup=await menu_kb_for(message.from_user.id)
    )
    await _send_to_superadmins(
        bot,
        path,
        f"💳 رسید پرداخت همه فاکتورها (درخواست #{request_id})\n"
        f"👤 آیدی عددی: {message.from_user.id}\n"
        f"💰 مبلغ: {amount:,} تومان" + cards.receipt_note(data.get("card")),
        request_id,
        message.from_user.id,
    )


@router.callback_query(F.data.startswith("pay_invoice:"))
async def start_invoice_payment(call: CallbackQuery, state: FSMContext) -> None:
    invoice_id = int(call.data.split(":", 1)[1])
    invoice = db.get_invoice(invoice_id)
    if invoice is None:
        await call.answer(texts.INVOICE_NOT_FOUND, show_alert=True)
        return
    # An invoice belongs to one person; nobody else may pay or even see it.
    if invoice.telegram_id != call.from_user.id:
        await call.answer(texts.INVOICE_NOT_FOUND, show_alert=True)
        return
    if invoice.status != "pending":
        await call.answer(texts.INVOICE_ALREADY_PAID, show_alert=True)
        return

    card_number = cards.number_for(call.from_user.id)
    if not card_number:
        await call.answer()
        await call.message.answer(texts.CARD_NOT_CONFIGURED)
        return

    await call.answer()
    await state.set_state(InvoicePayment.receipt)
    await state.update_data(
        invoice_id=invoice_id, invoice_amount=invoice.remaining, partial=False, card=card_number
    )
    await call.message.answer(
        texts.INVOICE_PAYMENT_INSTRUCTIONS.format(
            amount=invoice.remaining, card_number=card_number
        ),
        reply_markup=keyboards.cancel_kb(),
    )


@router.message(InvoicePayment.receipt, ~F.text.in_(ALL_MENU_TEXTS))
async def get_invoice_receipt(message: Message, state: FSMContext, bot: Bot) -> None:
    if not message.photo:
        await message.answer(texts.NOT_A_PHOTO)
        return

    data = await state.get_data()
    await state.clear()
    invoice_id, amount = data["invoice_id"], data["invoice_amount"]
    partial = data.get("partial", False)
    path = await _save_receipt(message, bot)

    request_id = db.create_request(
        admin_telegram_id=message.from_user.id,
        admin_username=None,
        requested_gb=0,
        toman_amount=amount,
        receipt_path=path,
        kind="invoice",
        invoice_id=invoice_id,
    )

    await message.answer(
        texts.PART_RECEIPT_SUBMITTED if partial else texts.INVOICE_RECEIPT_SUBMITTED,
        reply_markup=await menu_kb_for(message.from_user.id),
    )
    caption = (
        f"🧾 رسید {'پرداخت بخشی از ' if partial else ''}فاکتور #{invoice_id} (درخواست #{request_id})\n"
        f"👤 آیدی عددی: {message.from_user.id}\n"
        f"💰 مبلغ: {amount:,} تومان"
    ) + cards.receipt_note(data.get("card"))
    if partial:
        caption += f"\n📌 باقی‌مانده‌ی فاکتور پیش از این پرداخت: {data['owed']:,} تومان"
    await _send_to_superadmins(bot, path, caption, request_id, message.from_user.id)


# ---- settling a weekly-credit debt -------------------------------------------

@router.callback_query(F.data.startswith("pay_debt:"))
async def start_debt_payment(call: CallbackQuery, state: FSMContext) -> None:
    username = call.data.split(":", 1)[1]
    debt = db.get_debt_record(username)
    # The panel named in callback data comes from the client, so it is checked
    # against who is asking — otherwise anyone could pull up another panel's
    # debt, and the card number along with it.
    if not debt or debt["amount"] <= 0 or debt["telegram_id"] != call.from_user.id:
        await call.answer(texts.NO_DEBT, show_alert=True)
        return
    amount = debt["amount"]

    card_number = cards.number_for(call.from_user.id)
    if not card_number:
        await call.answer()
        await call.message.answer(texts.CARD_NOT_CONFIGURED)
        return

    await call.answer()
    await state.set_state(DebtPayment.receipt)
    await state.update_data(debt_username=username, debt_amount=amount, partial=False, card=card_number)
    await call.message.answer(
        texts.DEBT_PAYMENT_INSTRUCTIONS.format(amount=amount, card_number=card_number),
        reply_markup=keyboards.cancel_kb(),
    )


@router.message(DebtPayment.receipt, ~F.text.in_(ALL_MENU_TEXTS))
async def get_debt_receipt(message: Message, state: FSMContext, bot: Bot) -> None:
    if not message.photo:
        await message.answer(texts.NOT_A_PHOTO)
        return

    data = await state.get_data()
    await state.clear()
    username, amount = data["debt_username"], data["debt_amount"]
    partial = data.get("partial", False)
    path = await _save_receipt(message, bot)

    request_id = db.create_request(
        admin_telegram_id=message.from_user.id,
        admin_username=username,
        requested_gb=0,
        toman_amount=amount,
        receipt_path=path,
        kind="settlement",
    )

    await message.answer(
        texts.PART_RECEIPT_SUBMITTED if partial else texts.SETTLEMENT_SUBMITTED,
        reply_markup=await menu_kb_for(message.from_user.id),
    )
    caption = (
        f"🗓 رسید {'پرداخت بخشی از ' if partial else ''}تسویه‌ی هفتگی #{request_id}\n"
        f"▪️ پنل: {username}\n"
        f"👤 آیدی عددی: {message.from_user.id}\n"
        f"💰 مبلغ: {amount:,} تومان"
    ) + cards.receipt_note(data.get("card"))
    if partial:
        caption += f"\n📌 بدهی پیش از این پرداخت: {data['owed']:,} تومان"
    await _send_to_superadmins(bot, path, caption, request_id, message.from_user.id)


# ---- paying only part of a bill ----------------------------------------------
# The customer names an amount, then the usual receipt step takes over: the
# receipt goes through the same request kinds as a full payment, and approval
# puts whatever it covers against what is owed and leaves the rest open.

@router.callback_query(F.data.startswith("pay_invoice_part:"))
async def start_invoice_part_payment(call: CallbackQuery, state: FSMContext) -> None:
    invoice_id = int(call.data.split(":", 1)[1])
    invoice = db.get_invoice(invoice_id)
    # An invoice belongs to one person; nobody else may pay or even see it.
    if invoice is None or invoice.telegram_id != call.from_user.id:
        await call.answer(texts.INVOICE_NOT_FOUND, show_alert=True)
        return
    if invoice.status != "pending" or invoice.remaining <= 0:
        await call.answer(texts.INVOICE_ALREADY_PAID, show_alert=True)
        return

    await call.answer()
    await state.set_state(PartPayment.amount)
    await state.update_data(part_kind="invoice", invoice_id=invoice_id, owed=invoice.remaining)
    await call.message.answer(
        texts.ASK_PART_AMOUNT.format(remaining=invoice.remaining),
        reply_markup=keyboards.cancel_kb(),
    )


@router.callback_query(F.data.startswith("pay_debt_part:"))
async def start_debt_part_payment(call: CallbackQuery, state: FSMContext) -> None:
    username = call.data.split(":", 1)[1]
    debt = db.get_debt_record(username)
    # Checked against who is asking, as with paying it in full.
    if not debt or debt["amount"] <= 0 or debt["telegram_id"] != call.from_user.id:
        await call.answer(texts.NO_DEBT, show_alert=True)
        return

    await call.answer()
    await state.set_state(PartPayment.amount)
    await state.update_data(part_kind="weekly", debt_username=username, owed=debt["amount"])
    await call.message.answer(
        texts.ASK_PART_AMOUNT.format(remaining=debt["amount"]),
        reply_markup=keyboards.cancel_kb(),
    )


@router.message(PartPayment.amount, ~F.text.in_(ALL_MENU_TEXTS))
async def get_part_amount(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    owed = data["owed"]
    amount = _parse_toman(message.text)
    if amount is None or amount > owed:
        await message.answer(texts.INVALID_PART_AMOUNT.format(remaining=owed))
        return

    card_number = cards.number_for(message.from_user.id)
    if not card_number:
        await state.clear()
        await message.answer(
            texts.CARD_NOT_CONFIGURED, reply_markup=await menu_kb_for(message.from_user.id)
        )
        return

    if data["part_kind"] == "invoice":
        await state.set_state(InvoicePayment.receipt)
        await state.update_data(invoice_amount=amount, partial=amount < owed, card=card_number)
        instructions = texts.INVOICE_PAYMENT_INSTRUCTIONS
    else:
        await state.set_state(DebtPayment.receipt)
        await state.update_data(debt_amount=amount, partial=amount < owed, card=card_number)
        instructions = texts.DEBT_PAYMENT_INSTRUCTIONS
    text = instructions.format(amount=amount, card_number=card_number)
    if amount < owed:
        text += "\n\n" + texts.PART_PAYMENT_NOTE
    await message.answer(text, reply_markup=keyboards.cancel_kb())
