"""Superadmin-facing: configure the per-GB price, the card-to-card numbers, the
force-join channel, and the bulk-credentials-export PIN."""

from __future__ import annotations

import asyncio

from aiogram import Bot, F, Router
from aiogram.exceptions import TelegramBadRequest
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from .. import (
    auto_approve,
    bills,
    cards,
    customize,
    digest,
    enforcement,
    keyboards,
    sales,
    subpanels,
    texts,
    traffic,
    server_fees,
)
from ..backups import send_backup
from ..filters import Label, SuperadminFilter
from ..invoices import MAX_DUE_DAYS, describe_due, due_at_for, due_in_days
from ..nav import ALL_MENU_TEXTS, menu_kb_for, remember_section, superadmin_kb
from ..states import (
    Broadcast,
    CreateAdmin,
    ExportCredentials,
    GrantTraffic,
    GrantWallet,
    NewInvoice,
    SetEurRate,
    PanelHistory,
    RecordPartPayment,
    SetBulkPin,
    SetCardNumber,
    SetForceJoinChannel,
    SetPricePerGb,
    ToggleWeekly,
)
from ... import db
from ...billing import apply_wallet_to_debts
from ...config import settings
from ...services import eur_rate
from ...services.nexra_panel import NexraPanelError, nexra_panel
from ...units import bytes_to_gb

router = Router(name="admin_settings")
router.message.filter(SuperadminFilter())
router.callback_query.filter(SuperadminFilter())


# button name -> (name of the prompt text, section)
_SECTIONS = {
    "BTN_SEC_PANELS": ("SECTION_PANELS", "panels"),
    "BTN_SEC_FINANCE": ("SECTION_FINANCE", "finance"),
    "BTN_SEC_USERS": ("SECTION_USERS", "users"),
    "BTN_SEC_SETTINGS": ("SECTION_SETTINGS", "settings"),
    "BTN_TUTORIALS": ("SECTION_TUTORIALS", "tutorials"),
    "BTN_SEC_SALES_BOTS": ("SECTION_SALES_BOTS", "sales_bots"),
    "BTN_SEC_TUNNELS": ("SECTION_TUNNELS", "tunnels"),
}


@router.message(Label(*_SECTIONS))
async def open_section(message: Message, state: FSMContext) -> None:
    # Leaving a half-finished flow by tapping a section is a deliberate exit, so
    # drop the state rather than letting the next answer land in it.
    await state.clear()
    button = next(n for n in _SECTIONS if message.text in customize.labels_for(n))
    prompt_name, section = _SECTIONS[button]
    prompt = getattr(texts, prompt_name)
    remember_section(message.from_user.id, section)
    await message.answer(prompt, reply_markup=superadmin_kb(message.from_user.id))


@router.message(Label("BTN_SET_PRICE"))
async def start_set_price(message: Message, state: FSMContext) -> None:
    await state.set_state(SetPricePerGb.value)
    await message.answer(texts.ASK_PRICE_PER_GB, reply_markup=keyboards.cancel_kb())


@router.message(SetPricePerGb.value, ~F.text.in_(ALL_MENU_TEXTS))
async def finish_set_price(message: Message, state: FSMContext) -> None:
    await state.clear()
    raw = (message.text or "").strip().replace(",", "")
    try:
        price = float(raw)
        if price <= 0:
            raise ValueError
    except ValueError:
        await message.answer(texts.INVALID_PRICE, reply_markup=superadmin_kb(message.from_user.id))
        return
    db.set_setting("price_per_gb", str(price))
    await message.answer(
        texts.PRICE_SET_CONFIRM.format(price=int(price)), reply_markup=superadmin_kb(message.from_user.id)
    )


@router.message(Label("BTN_BOT_FEES"))
async def show_bot_fees(message: Message) -> None:
    rows = await server_fees.upcoming()
    menu = superadmin_kb(message.from_user.id)
    if rows is None:
        await message.answer(texts.PANEL_UNREACHABLE, reply_markup=menu)
        return
    if not rows:
        await message.answer(texts.BOT_FEES_NONE, reply_markup=menu)
        return
    lines = []
    for sales_bot, at in rows:
        name, panel = server_fees.bot_name(sales_bot), sales_bot.get("admin_username") or "-"
        if at is None:
            lines.append(texts.BOT_FEES_ADMIN_OFF.format(bot=name, panel=panel))
        else:
            lines.append(
                texts.BOT_FEES_ADMIN_LINE.format(
                    bot=name,
                    panel=panel,
                    when=server_fees.describe_next(at),
                    note="" if sales_bot.get("telegram_id") else texts.BOT_FEES_NO_TELEGRAM,
                )
            )
    header = texts.BOT_FEES_ADMIN_HEADER.format(eur=settings.bot_fee_eur)
    for chunk in digest.split(header + "\n".join(lines)):
        await message.answer(chunk, reply_markup=menu)


@router.message(Label("BTN_SET_EUR_RATE"))
async def show_eur_rate(message: Message) -> None:
    """Only shows the price. Setting one is a button away: opening this to
    look must not leave the bot waiting for a number, or the next thing sent
    (a forwarded message, say) is taken for one."""
    live = await eur_rate.fetch()
    manual = eur_rate.manual()
    await message.answer(
        texts.EUR_RATE_STATUS.format(
            live=f"{live:,} تومان" if live else texts.EUR_RATE_UNAVAILABLE,
            manual=f"{manual:,} تومان" if manual else texts.EUR_RATE_NOT_SET,
            fee=f"{int(-(-settings.bot_fee_eur * live // 1000) * 1000):,} تومان" if live else "—",
            eur=settings.bot_fee_eur,
        ),
        reply_markup=keyboards.eur_rate_kb(),
    )


@router.callback_query(F.data == "eur_manual")
async def start_set_eur_rate(call: CallbackQuery, state: FSMContext) -> None:
    await call.answer()
    await state.set_state(SetEurRate.value)
    await call.message.answer(texts.ASK_EUR_RATE, reply_markup=keyboards.cancel_kb())


@router.message(SetEurRate.value, ~F.text.in_(ALL_MENU_TEXTS))
async def finish_set_eur_rate(message: Message, state: FSMContext) -> None:
    raw = (message.text or "").strip().replace(",", "").replace("٬", "")
    if raw == "-":
        await state.clear()
        eur_rate.set_manual(None)
        await message.answer(texts.EUR_RATE_CLEARED, reply_markup=superadmin_kb(message.from_user.id))
        return
    try:
        rate = int(float(raw))
    except ValueError:
        rate = 0
    if rate <= 0:
        await message.answer(texts.INVALID_PRICE)
        return
    await state.clear()
    eur_rate.set_manual(rate)
    await message.answer(
        texts.EUR_RATE_SAVED.format(rate=rate), reply_markup=superadmin_kb(message.from_user.id)
    )


@router.message(Label("BTN_SET_CARD"))
async def show_cards(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer(cards.overview(), reply_markup=keyboards.cards_kb(db.list_cards()))


async def _redraw_cards(call: CallbackQuery) -> None:
    try:
        await call.message.edit_text(
            cards.overview(), reply_markup=keyboards.cards_kb(db.list_cards())
        )
    except TelegramBadRequest:
        pass  # nothing changed, or the message is too old to edit


@router.callback_query(F.data == "card_add")
async def start_add_card(call: CallbackQuery, state: FSMContext) -> None:
    await call.answer()
    await state.set_state(SetCardNumber.value)
    await call.message.answer(texts.ASK_CARD_NUMBER, reply_markup=keyboards.cancel_kb())


@router.callback_query(F.data.startswith("card_del:"))
async def delete_card(call: CallbackQuery) -> None:
    db.delete_card(int(call.data.split(":", 1)[1]))
    await call.answer(texts.CARD_DELETED_TOAST)
    await _redraw_cards(call)


@router.callback_query(F.data == "card_mix")
async def reshuffle_cards(call: CallbackQuery) -> None:
    db.reshuffle_cards()
    await call.answer(texts.CARDS_RESHUFFLED_TOAST, show_alert=True)
    await _redraw_cards(call)


@router.message(SetCardNumber.value, ~F.text.in_(ALL_MENU_TEXTS))
async def finish_set_card(message: Message, state: FSMContext) -> None:
    await state.clear()
    card_number = (message.text or "").strip()
    if not card_number:
        await message.answer(texts.INVALID_CARD_NUMBER, reply_markup=superadmin_kb(message.from_user.id))
        return
    added = db.add_card(card_number)
    await message.answer(
        texts.CARD_SET_CONFIRM if added else texts.CARD_EXISTS,
        reply_markup=superadmin_kb(message.from_user.id),
    )
    await message.answer(cards.overview(), reply_markup=keyboards.cards_kb(db.list_cards()))


@router.message(Label("BTN_SET_FORCE_JOIN_CHANNEL"))
async def start_set_channel(message: Message, state: FSMContext) -> None:
    await state.set_state(SetForceJoinChannel.value)
    await message.answer(texts.ASK_FORCE_JOIN_CHANNEL, reply_markup=keyboards.cancel_kb())


async def _report_channel_access(message: Message, bot: Bot, channel: str) -> None:
    """Say whether the gate can actually work.

    The middleware deliberately fails open when it can't read the channel, so a
    bot that isn't an admin there lets everyone straight through — silently. The
    superadmin needs to hear about that at the moment they configure it, not
    discover it from users who never got asked to join.
    """
    try:
        await bot.get_chat_member(channel, bot.id)
    except Exception as exc:
        await message.answer(
            texts.FORCE_JOIN_BOT_NOT_ADMIN.format(channel=channel, error=exc),
            reply_markup=superadmin_kb(message.from_user.id),
        )
        return
    await message.answer(texts.FORCE_JOIN_CHECK_OK.format(channel=channel))


@router.message(SetForceJoinChannel.value, ~F.text.in_(ALL_MENU_TEXTS))
async def finish_set_channel(message: Message, state: FSMContext, bot: Bot) -> None:
    await state.clear()
    channel = (message.text or "").strip()
    if not channel.startswith("@"):
        await message.answer(texts.INVALID_CHANNEL, reply_markup=superadmin_kb(message.from_user.id))
        return
    db.set_setting("force_join_channel", channel)
    await message.answer(
        texts.FORCE_JOIN_CHANNEL_SET.format(channel=channel),
        reply_markup=superadmin_kb(message.from_user.id),
    )
    await _report_channel_access(message, bot, channel)


@router.message(Label("BTN_TOGGLE_FORCE_JOIN"))
async def toggle_force_join(message: Message, bot: Bot) -> None:
    channel = db.get_setting("force_join_channel")
    currently_on = db.get_setting("force_join_enabled") == "1"
    if not currently_on and not channel:
        await message.answer(texts.FORCE_JOIN_NO_CHANNEL_YET)
        return
    db.set_setting("force_join_enabled", "0" if currently_on else "1")
    await message.answer(
        texts.FORCE_JOIN_ENABLED_OFF if currently_on else texts.FORCE_JOIN_ENABLED_ON
    )
    if not currently_on:
        await _report_channel_access(message, bot, channel)


@router.message(Label("BTN_SET_BULK_PIN"))
async def start_set_bulk_pin(message: Message, state: FSMContext) -> None:
    await state.set_state(SetBulkPin.value)
    await message.answer(texts.ASK_BULK_PIN_SET, reply_markup=keyboards.cancel_kb())


@router.message(SetBulkPin.value, ~F.text.in_(ALL_MENU_TEXTS))
async def finish_set_bulk_pin(message: Message, state: FSMContext) -> None:
    await state.clear()
    pin = (message.text or "").strip()
    if not pin:
        await message.answer(texts.INVALID_BULK_PIN, reply_markup=superadmin_kb(message.from_user.id))
        return
    db.set_setting("bulk_password_pin", pin)
    await message.answer(texts.BULK_PIN_SET_CONFIRM, reply_markup=superadmin_kb(message.from_user.id))


@router.message(Label("BTN_EXPORT_ALL_PASSWORDS"))
async def start_export_credentials(message: Message, state: FSMContext) -> None:
    if not db.get_setting("bulk_password_pin"):
        await message.answer(texts.BULK_PIN_NOT_SET)
        return
    await state.set_state(ExportCredentials.pin)
    await message.answer(texts.ASK_BULK_PIN_ENTER, reply_markup=keyboards.cancel_kb())


@router.message(ExportCredentials.pin, ~F.text.in_(ALL_MENU_TEXTS))
async def finish_export_credentials(message: Message, state: FSMContext) -> None:
    await state.clear()
    entered_pin = (message.text or "").strip()
    correct_pin = db.get_setting("bulk_password_pin")
    if not correct_pin or entered_pin != correct_pin:
        await message.answer(texts.BULK_PIN_WRONG, reply_markup=superadmin_kb(message.from_user.id))
        return

    try:
        credentials = await nexra_panel.get_all_credentials()
    except NexraPanelError as exc:
        await message.answer(
            texts.SYNC_FAILED.format(error=exc), reply_markup=superadmin_kb(message.from_user.id)
        )
        return
    if not credentials:
        await message.answer(texts.NO_CREDENTIALS, reply_markup=superadmin_kb(message.from_user.id))
        return

    lines = [texts.CREDENTIALS_LIST_HEADER]
    chunks: list[str] = []
    current = lines[0]
    for admin in credentials:
        line = texts.CREDENTIALS_LINE.format(
            username=admin["username"],
            telegram_id=admin.get("telegram_id") or "—",
            password=admin["marzban_password"],
        )
        if len(current) + len(line) > 3500:
            chunks.append(current)
            current = ""
        current += line
    chunks.append(current)

    for i, chunk in enumerate(chunks):
        is_last = i == len(chunks) - 1
        await message.answer(chunk, reply_markup=superadmin_kb(message.from_user.id) if is_last else None)


@router.message(Label("BTN_ALL_PANELS"))
async def list_all_panels(message: Message) -> None:
    try:
        admins = await nexra_panel.list_all_admins()
    except NexraPanelError as exc:
        await message.answer(texts.SYNC_FAILED.format(error=exc))
        return
    if not admins:
        await message.answer(texts.NO_PANELS)
        return

    header = texts.ALL_PANELS_HEADER.format(count=len(admins))
    chunks: list[str] = []
    current = header
    for a in admins:
        line = texts.ADMIN_PANEL_LINE.format(
            username=a["username"],
            status="" if a.get("is_active") else texts.PANEL_INACTIVE_MARK,
            remaining_gb=bytes_to_gb(a.get("traffic")),
            initial_gb=bytes_to_gb(a.get("initial_traffic")),
            telegram_id=a.get("telegram_id") or "—",
        )
        if len(current) + len(line) > 3500:
            chunks.append(current)
            current = ""
        current += line
    chunks.append(current)

    for chunk in chunks:
        await message.answer(chunk)


@router.message(Label("BTN_GRANT_TRAFFIC"))
async def start_grant(message: Message, state: FSMContext) -> None:
    await state.set_state(GrantTraffic.username)
    await message.answer(texts.ASK_GRANT_USERNAME, reply_markup=keyboards.cancel_kb())


@router.message(GrantTraffic.username, ~F.text.in_(ALL_MENU_TEXTS))
async def get_grant_username(message: Message, state: FSMContext) -> None:
    username = (message.text or "").strip()
    if not username:
        await message.answer(texts.ASK_GRANT_USERNAME, reply_markup=keyboards.cancel_kb())
        return
    await state.update_data(grant_username=username)
    await state.set_state(GrantTraffic.amount)
    await message.answer(
        texts.ASK_GRANT_AMOUNT.format(username=username), reply_markup=keyboards.cancel_kb()
    )


@router.message(GrantTraffic.amount, ~F.text.in_(ALL_MENU_TEXTS))
async def finish_grant(message: Message, state: FSMContext, bot: Bot) -> None:
    raw = (message.text or "").strip().replace(",", ".")
    try:
        amount = float(raw)
        if amount <= 0:
            raise ValueError
    except ValueError:
        await message.answer(texts.INVALID_AMOUNT_GB)
        return

    data = await state.get_data()
    await state.clear()
    _, reply = await traffic.change(bot, data["grant_username"], amount, traffic.ADD)
    await message.answer(reply, reply_markup=superadmin_kb(message.from_user.id))


@router.message(Label("BTN_NEW_INVOICE"))
async def start_invoice(message: Message, state: FSMContext) -> None:
    await state.set_state(NewInvoice.target)
    await message.answer(texts.ASK_INVOICE_TARGET, reply_markup=keyboards.cancel_kb())


@router.message(NewInvoice.target, ~F.text.in_(ALL_MENU_TEXTS))
async def invoice_target(message: Message, state: FSMContext) -> None:
    raw = (message.text or "").strip()
    if not raw.lstrip("-").isdigit():
        await message.answer(texts.ASK_INVOICE_TARGET)
        return
    await state.update_data(invoice_target=int(raw))
    await state.set_state(NewInvoice.amount)
    await message.answer(texts.ASK_INVOICE_AMOUNT, reply_markup=keyboards.cancel_kb())


@router.message(NewInvoice.amount, ~F.text.in_(ALL_MENU_TEXTS))
async def invoice_amount(message: Message, state: FSMContext) -> None:
    raw = (message.text or "").strip().replace(",", "").replace("٬", "")
    if not raw.isdigit() or int(raw) <= 0:
        await message.answer(texts.INVALID_WALLET_AMOUNT)
        return
    await state.update_data(invoice_amount=int(raw))
    await state.set_state(NewInvoice.description)
    await message.answer(texts.ASK_INVOICE_DESCRIPTION, reply_markup=keyboards.cancel_kb())


@router.message(NewInvoice.description, ~F.text.in_(ALL_MENU_TEXTS))
async def invoice_description(message: Message, state: FSMContext) -> None:
    description = (message.text or "").strip()
    if not description:
        await message.answer(texts.ASK_INVOICE_DESCRIPTION)
        return
    await state.update_data(invoice_description=description)
    await state.set_state(NewInvoice.due)
    await message.answer(texts.ASK_INVOICE_DUE, reply_markup=keyboards.invoice_due_kb())


@router.callback_query(F.data.startswith("invoice_due:"), NewInvoice.due)
async def invoice_due(call: CallbackQuery, state: FSMContext, bot: Bot) -> None:
    await call.answer()
    await _issue_invoice(call.message, call.from_user.id, state, bot, due_at_for(call.data.split(":", 1)[1]))


@router.message(NewInvoice.due, ~F.text.in_(ALL_MENU_TEXTS))
async def invoice_due_typed(message: Message, state: FSMContext, bot: Bot) -> None:
    """Any number of days, typed: 5 means the deadline is five days from now."""
    raw = (message.text or "").strip()
    try:
        days = int(raw)
    except ValueError:
        days = 0
    if not 1 <= days <= MAX_DUE_DAYS:
        await message.answer(texts.INVALID_INVOICE_DUE, reply_markup=keyboards.invoice_due_kb())
        return
    await _issue_invoice(message, message.from_user.id, state, bot, due_in_days(days))


async def _issue_invoice(
    message: Message, issuer_id: int, state: FSMContext, bot: Bot, due_at: str | None
) -> None:
    data = await state.get_data()
    await state.clear()

    target_id = data["invoice_target"]
    # Checked before the invoice exists — afterwards everyone is a customer.
    was_customer = db.has_billing_account(target_id)
    invoice_id = db.create_invoice(
        telegram_id=target_id,
        amount=data["invoice_amount"],
        description=data["invoice_description"],
        due_at=due_at,
        # From now on a deadline has teeth: unpaid by then, the panels lock.
        locks=True,
    )

    delivered = True
    try:
        await bot.send_message(
            target_id,
            texts.INVOICE_FOR_CUSTOMER.format(
                id=invoice_id,
                amount=data["invoice_amount"],
                description=data["invoice_description"],
                due=describe_due(due_at),
            )
            + (texts.INVOICE_LOCK_NOTE if due_at else ""),
            reply_markup=keyboards.pay_invoice_kb(invoice_id),
        )
    except Exception:
        delivered = False

    await message.answer(
        texts.INVOICE_CREATED.format(
            id=invoice_id,
            telegram_id=target_id,
            amount=data["invoice_amount"],
            due=describe_due(due_at),
        ),
        reply_markup=superadmin_kb(issuer_id),
    )
    if not delivered:
        await message.answer(texts.INVOICE_CREATE_NOT_DELIVERED)
    elif not was_customer:
        # A first bill is what opens the wallet and invoices to them, and a reply
        # keyboard only changes when a message arrives carrying the new one.
        try:
            await bot.send_message(
                target_id, texts.ACCOUNT_ACTIVATED, reply_markup=await menu_kb_for(target_id)
            )
        except Exception:
            pass


@router.message(Label("BTN_INVOICES", "BTN_DEBTS"))
async def list_invoices(message: Message) -> None:
    """Everything owed — invoices and weekly credit alike — grouped by customer,
    most urgent first, each with its own warning buttons.

    BTN_DEBTS is only matched so a keyboard still showing the old separate debts
    button lands somewhere sensible.
    """
    customers = bills.by_customer(bills.open_bills())
    if not customers:
        await message.answer(texts.NO_INVOICES)
        return
    await message.answer(bills.render_summary(customers))
    for customer in customers:
        await message.answer(
            bills.render_customer(customer), reply_markup=keyboards.bill_actions_kb(customer)
        )


async def _refresh_customer_card(call: CallbackQuery, telegram_id: int) -> None:
    """Redraw the card in place, so it reflects what just happened."""
    refreshed = bills.by_customer(bills.open_bills(telegram_id))
    if not refreshed:
        return
    try:
        await call.message.edit_text(
            bills.render_customer(refreshed[0]),
            reply_markup=keyboards.bill_actions_kb(refreshed[0]),
        )
    except Exception:
        pass


@router.callback_query(F.data.startswith("warnall:"))
async def warn_customer(call: CallbackQuery, bot: Bot) -> None:
    telegram_id = int(call.data.split(":", 1)[1])
    items = sorted(bills.open_bills(telegram_id), key=bills.urgency, reverse=True)
    if not items:
        await call.answer(texts.WARNING_BILL_GONE, show_alert=True)
        return
    try:
        await bot.send_message(
            telegram_id,
            bills.render_warning_for(items),
            reply_markup=keyboards.bill_pay_all_kb(items),
        )
    except Exception:
        await call.answer(texts.WARNING_NOT_DELIVERED, show_alert=True)
        return

    for bill in items:
        bills.mark_warned(bill)
    await call.answer(texts.WARNING_SENT_TOAST)
    await _refresh_customer_card(call, telegram_id)


@router.callback_query(F.data.startswith("delpick:"))
async def pick_bill_to_delete(call: CallbackQuery) -> None:
    telegram_id = int(call.data.split(":", 1)[1])
    items = sorted(bills.open_bills(telegram_id), key=bills.urgency, reverse=True)
    if not items:
        await call.answer(texts.WARNING_BILL_GONE, show_alert=True)
        return
    await call.answer()
    # One debt needs no choosing.
    if len(items) == 1:
        await _ask_delete_confirmation(call, items[0])
        return
    await call.message.answer(
        texts.CHOOSE_INVOICE_TO_DELETE, reply_markup=keyboards.bills_delete_kb(items)
    )


async def _ask_delete_confirmation(call: CallbackQuery, bill) -> None:
    if bill.kind == "invoice":
        prompt = texts.CONFIRM_DELETE_BILL_INVOICE.format(id=bill.invoice_id, amount=bill.amount)
    else:
        prompt = texts.CONFIRM_DELETE_BILL_WEEKLY.format(
            username=bill.username, amount=bill.amount
        )
    # Writing off money is irreversible, so it takes a second tap.
    await call.message.answer(prompt, reply_markup=keyboards.confirm_bill_delete_kb(bill))


# Kept for the per-bill buttons on cards sent before this was simplified.
@router.callback_query(F.data.startswith("warn:"))
async def send_nonpayment_warning(call: CallbackQuery, bot: Bot) -> None:
    bill = bills.find(call.data.split(":", 1)[1])
    if bill is None or bill.telegram_id is None:
        await call.answer(texts.WARNING_BILL_GONE, show_alert=True)
        return
    try:
        await bot.send_message(
            bill.telegram_id, bills.render_warning(bill), reply_markup=keyboards.bill_pay_kb(bill)
        )
    except Exception:
        await call.answer(texts.WARNING_NOT_DELIVERED, show_alert=True)
        return

    bills.mark_warned(bill)
    await call.answer(texts.WARNING_SENT_TOAST)
    await _refresh_customer_card(call, bill.telegram_id)


@router.callback_query(F.data.startswith("billdel:"))
async def confirm_bill_delete(call: CallbackQuery) -> None:
    bill = bills.find(call.data.split(":", 1)[1])
    if bill is None:
        await call.answer(texts.WARNING_BILL_GONE, show_alert=True)
        return
    await call.answer()
    await _ask_delete_confirmation(call, bill)


@router.callback_query(F.data.startswith("billdelok:"))
async def do_bill_delete(call: CallbackQuery, bot: Bot) -> None:
    bill = bills.find(call.data.split(":", 1)[1])
    if bill is None:
        await call.answer(texts.WARNING_BILL_GONE, show_alert=True)
        return

    if bill.kind == "invoice":
        if not db.cancel_invoice(bill.invoice_id):
            await call.answer(texts.BILL_DELETE_FAILED, show_alert=True)
            return
        done = texts.BILL_DELETED_INVOICE.format(id=bill.invoice_id)
        notice = texts.BILL_WRITTEN_OFF_INVOICE_CUSTOMER.format(id=bill.invoice_id)
    else:
        # Zeroing the debt also clears its overdue stamp, so a panel that buys
        # on credit again starts clean instead of being chased for this one.
        db.clear_debt(bill.username)
        done = texts.BILL_DELETED_WEEKLY.format(username=bill.username)
        notice = texts.BILL_WRITTEN_OFF_WEEKLY_CUSTOMER.format(username=bill.username)

    # Not a payment, so nothing goes in the ledger — but the customer is told,
    # or the last thing they heard stays a reminder saying they still owe it.
    await call.answer()
    await call.message.answer(done, reply_markup=superadmin_kb(call.from_user.id))
    await _notify_customer(call, bot, bill.telegram_id, notice)


@router.callback_query(F.data == "billdel_no")
async def cancel_bill_delete(call: CallbackQuery) -> None:
    await call.answer()
    await call.message.answer(
        texts.DELETE_CANCELLED, reply_markup=superadmin_kb(call.from_user.id)
    )


async def _notify_customer(call: CallbackQuery, bot: Bot, telegram_id: int | None, text: str) -> None:
    if telegram_id is None:
        return
    try:
        await bot.send_message(telegram_id, text)
    except Exception:
        await call.message.answer(texts.BILL_NOTICE_NOT_DELIVERED)


# ---- recording a payment made outside the bot --------------------------------

@router.callback_query(F.data.startswith("paidpick:"))
async def pick_bill_to_mark_paid(call: CallbackQuery) -> None:
    telegram_id = int(call.data.split(":", 1)[1])
    items = sorted(bills.open_bills(telegram_id), key=bills.urgency, reverse=True)
    if not items:
        await call.answer(texts.WARNING_BILL_GONE, show_alert=True)
        return
    await call.answer()
    if len(items) == 1:
        await _ask_paid_confirmation(call, items[0])
        return
    await call.message.answer(
        texts.CHOOSE_BILL_TO_MARK_PAID, reply_markup=keyboards.bills_mark_paid_kb(items)
    )


async def _ask_paid_confirmation(call: CallbackQuery, bill) -> None:
    if bill.kind == "invoice":
        prompt = texts.CONFIRM_MARK_PAID_INVOICE.format(id=bill.invoice_id, amount=bill.amount)
    else:
        prompt = texts.CONFIRM_MARK_PAID_WEEKLY.format(username=bill.username, amount=bill.amount)
    await call.message.answer(prompt, reply_markup=keyboards.confirm_bill_paid_kb(bill))


@router.callback_query(F.data.startswith("billpaid:"))
async def confirm_bill_paid(call: CallbackQuery) -> None:
    bill = bills.find(call.data.split(":", 1)[1])
    if bill is None:
        await call.answer(texts.WARNING_BILL_GONE, show_alert=True)
        return
    await call.answer()
    await _ask_paid_confirmation(call, bill)


@router.callback_query(F.data.startswith("billpaidok:"))
async def do_bill_paid(call: CallbackQuery, bot: Bot) -> None:
    bill = bills.find(call.data.split(":", 1)[1])
    amount = bills.mark_paid(bill) if bill is not None else None
    if amount is None:
        await call.answer(texts.WARNING_BILL_GONE, show_alert=True)
        return

    if bill.kind == "invoice":
        done = texts.BILL_MARKED_PAID_INVOICE.format(id=bill.invoice_id)
        notice = texts.INVOICE_PAID_CUSTOMER.format(id=bill.invoice_id)
    else:
        done = texts.BILL_MARKED_PAID_WEEKLY.format(username=bill.username, amount=amount)
        notice = texts.BILL_MARKED_PAID_WEEKLY_CUSTOMER.format(
            username=bill.username, amount=amount
        )
    await call.answer()
    await call.message.answer(done, reply_markup=superadmin_kb(call.from_user.id))
    await _notify_customer(call, bot, bill.telegram_id, notice)


@router.callback_query(F.data == "billpaid_no")
async def cancel_bill_paid(call: CallbackQuery) -> None:
    await call.answer()
    await call.message.answer(
        texts.MARK_PAID_CANCELLED, reply_markup=superadmin_kb(call.from_user.id)
    )


# ---- recording part of a bill as paid ----------------------------------------

@router.callback_query(F.data.startswith("partpick:"))
async def pick_bill_to_mark_part_paid(call: CallbackQuery, state: FSMContext) -> None:
    telegram_id = int(call.data.split(":", 1)[1])
    items = sorted(bills.open_bills(telegram_id), key=bills.urgency, reverse=True)
    if not items:
        await call.answer(texts.WARNING_BILL_GONE, show_alert=True)
        return
    await call.answer()
    if len(items) == 1:
        await _ask_part_amount(call, state, items[0])
        return
    await call.message.answer(
        texts.CHOOSE_BILL_TO_MARK_PART_PAID,
        reply_markup=keyboards.bills_mark_paid_kb(items, action="billpart"),
    )


@router.callback_query(F.data.startswith("billpart:"))
async def pick_part_paid_bill(call: CallbackQuery, state: FSMContext) -> None:
    bill = bills.find(call.data.split(":", 1)[1])
    if bill is None:
        await call.answer(texts.WARNING_BILL_GONE, show_alert=True)
        return
    await call.answer()
    await _ask_part_amount(call, state, bill)


async def _ask_part_amount(call: CallbackQuery, state: FSMContext, bill) -> None:
    if bill.kind == "invoice":
        prompt = texts.ASK_RECORD_PART_INVOICE.format(id=bill.invoice_id, remaining=bill.amount)
    else:
        prompt = texts.ASK_RECORD_PART_WEEKLY.format(username=bill.username, remaining=bill.amount)
    await state.set_state(RecordPartPayment.amount)
    await state.update_data(bill_key=bill.key)
    await call.message.answer(prompt, reply_markup=keyboards.cancel_kb())


@router.message(RecordPartPayment.amount, ~F.text.in_(ALL_MENU_TEXTS))
async def finish_part_paid(message: Message, state: FSMContext, bot: Bot) -> None:
    data = await state.get_data()
    # Looked up again rather than trusted from when the button was pressed: a
    # receipt may have been approved against it while the amount was typed.
    bill = bills.find(data["bill_key"])
    if bill is None:
        await state.clear()
        await message.answer(
            texts.WARNING_BILL_GONE, reply_markup=superadmin_kb(message.from_user.id)
        )
        return

    raw = (message.text or "").strip().replace(",", "").replace("٬", "")
    if not raw.isdigit() or not 0 < int(raw) <= bill.amount:
        await message.answer(texts.INVALID_PART_AMOUNT.format(remaining=bill.amount))
        return
    await state.clear()

    result = bills.record_payment(bill, int(raw))
    if result is None:
        await message.answer(
            texts.WARNING_BILL_GONE, reply_markup=superadmin_kb(message.from_user.id)
        )
        return
    paid, remaining = result

    if bill.kind == "invoice":
        done = texts.PART_RECORDED_INVOICE.format(
            id=bill.invoice_id, paid=paid, remaining=remaining
        )
        notice = (
            texts.INVOICE_PART_PAID_CUSTOMER.format(
                id=bill.invoice_id, paid=paid, remaining=remaining
            )
            if remaining > 0
            else texts.INVOICE_PAID_CUSTOMER.format(id=bill.invoice_id)
        )
    else:
        done = texts.PART_RECORDED_WEEKLY.format(
            username=bill.username, paid=paid, remaining=remaining
        )
        notice = (
            texts.SETTLEMENT_PARTIAL_ADMIN.format(
                username=bill.username, paid=paid, remaining=remaining
            )
            if remaining > 0
            else texts.SETTLEMENT_APPROVED_ADMIN.format(username=bill.username)
        )
    await message.answer(done, reply_markup=superadmin_kb(message.from_user.id))
    if bill.telegram_id is not None:
        try:
            await bot.send_message(bill.telegram_id, notice)
        except Exception:
            await message.answer(texts.BILL_NOTICE_NOT_DELIVERED)
        await enforcement.settle_up(bot, bill.telegram_id)


@router.message(Label("BTN_SALES_REPORT"))
async def show_sales(message: Message) -> None:
    await message.answer(sales.report())


@router.message(Label("BTN_PANEL_HISTORY"))
async def start_panel_history(message: Message, state: FSMContext) -> None:
    await state.set_state(PanelHistory.username)
    await message.answer(texts.ASK_HISTORY_USERNAME, reply_markup=keyboards.cancel_kb())


@router.message(PanelHistory.username, ~F.text.in_(ALL_MENU_TEXTS))
async def finish_panel_history(message: Message, state: FSMContext) -> None:
    await state.clear()
    username = (message.text or "").strip()
    await message.answer(
        sales.history(username), reply_markup=superadmin_kb(message.from_user.id)
    )


@router.message(Label("BTN_DIGEST"))
async def show_digest(message: Message) -> None:
    for chunk in digest.split(await digest.build()):
        await message.answer(chunk)


@router.message(Label("BTN_TOGGLE_AUTO_APPROVE"))
async def toggle_auto_approve(message: Message) -> None:
    turning_on = not auto_approve.is_enabled()
    auto_approve.set_enabled(turning_on)
    await message.answer(
        texts.AUTO_APPROVE_ON if turning_on else texts.AUTO_APPROVE_OFF,
        reply_markup=superadmin_kb(message.from_user.id),
    )


@router.message(Label("BTN_CREATE_ADMIN"))
async def start_create_admin(message: Message, state: FSMContext) -> None:
    await state.set_state(CreateAdmin.username)
    await message.answer(texts.ASK_NEW_ADMIN_USERNAME, reply_markup=keyboards.cancel_kb())


@router.message(CreateAdmin.username, ~F.text.in_(ALL_MENU_TEXTS))
async def create_admin_username(message: Message, state: FSMContext) -> None:
    username = (message.text or "").strip()
    if not username:
        await message.answer(texts.ASK_NEW_ADMIN_USERNAME)
        return
    await state.update_data(new_username=username)
    await state.set_state(CreateAdmin.password)
    await message.answer(texts.ASK_NEW_ADMIN_PASSWORD, reply_markup=keyboards.cancel_kb())


@router.message(CreateAdmin.password, ~F.text.in_(ALL_MENU_TEXTS))
async def create_admin_password(message: Message, state: FSMContext) -> None:
    password = (message.text or "").strip()
    if not password:
        await message.answer(texts.INVALID_PASSWORD)
        return
    await state.update_data(new_password=password)

    try:
        panels = await nexra_panel.list_panels()
    except NexraPanelError as exc:
        await state.clear()
        await message.answer(
            texts.CREATE_ADMIN_FAILED.format(error=exc),
            reply_markup=superadmin_kb(message.from_user.id),
        )
        return

    if not panels:
        await state.clear()
        await message.answer(texts.NO_MARZBAN_PANELS, reply_markup=superadmin_kb(message.from_user.id))
        return

    # A single panel needs no choosing; skip straight to the next question.
    if len(panels) == 1:
        await state.update_data(new_panel=panels[0])
        await state.set_state(CreateAdmin.traffic)
        await message.answer(texts.ASK_NEW_ADMIN_TRAFFIC, reply_markup=keyboards.cancel_kb())
        return

    await state.update_data(panel_choices=panels)
    await state.set_state(CreateAdmin.panel)
    await message.answer(
        texts.ASK_NEW_ADMIN_PANEL, reply_markup=keyboards.panel_name_picker_kb(panels)
    )


@router.callback_query(F.data.startswith("newadmin_panel:"), CreateAdmin.panel)
async def create_admin_panel(call: CallbackQuery, state: FSMContext) -> None:
    data = await state.get_data()
    choices = data.get("panel_choices") or []
    index = int(call.data.split(":", 1)[1])
    # A keyboard left over from an earlier, abandoned run would point at a list
    # this state no longer has.
    if index >= len(choices):
        await call.answer(texts.PANEL_CHOICE_EXPIRED, show_alert=True)
        return

    await state.update_data(new_panel=choices[index])
    await state.set_state(CreateAdmin.traffic)
    await call.answer()
    await call.message.answer(texts.ASK_NEW_ADMIN_TRAFFIC, reply_markup=keyboards.cancel_kb())


@router.message(CreateAdmin.panel, ~F.text.in_(ALL_MENU_TEXTS))
async def create_admin_panel_typed(message: Message, state: FSMContext) -> None:
    """Typing instead of tapping would otherwise go unanswered."""
    data = await state.get_data()
    await message.answer(
        texts.ASK_NEW_ADMIN_PANEL,
        reply_markup=keyboards.panel_name_picker_kb(data.get("panel_choices") or []),
    )


@router.message(CreateAdmin.traffic, ~F.text.in_(ALL_MENU_TEXTS))
async def create_admin_traffic(message: Message, state: FSMContext) -> None:
    try:
        traffic = float((message.text or "").strip().replace(",", "."))
        if traffic < 0:
            raise ValueError
    except ValueError:
        await message.answer(texts.INVALID_AMOUNT_GB)
        return
    await state.update_data(new_traffic=traffic)
    await state.set_state(CreateAdmin.expiry)
    await message.answer(texts.ASK_NEW_ADMIN_EXPIRY, reply_markup=keyboards.cancel_kb())


@router.message(CreateAdmin.expiry, ~F.text.in_(ALL_MENU_TEXTS))
async def create_admin_expiry(message: Message, state: FSMContext) -> None:
    raw = (message.text or "").strip()
    if raw == "-":
        expiry = None
    elif raw.isdigit() and int(raw) > 0:
        expiry = int(raw)
    else:
        await message.answer(texts.ASK_NEW_ADMIN_EXPIRY)
        return
    await state.update_data(new_expiry=expiry)
    await state.set_state(CreateAdmin.telegram_id)
    await message.answer(texts.ASK_NEW_ADMIN_TELEGRAM, reply_markup=keyboards.cancel_kb())


@router.message(CreateAdmin.telegram_id, ~F.text.in_(ALL_MENU_TEXTS))
async def create_admin_finish(message: Message, state: FSMContext, bot: Bot) -> None:
    raw = (message.text or "").strip()
    if raw == "-":
        target_id = None
    elif raw.lstrip("-").isdigit():
        target_id = int(raw)
    else:
        await message.answer(texts.ASK_NEW_ADMIN_TELEGRAM)
        return

    data = await state.get_data()
    await state.clear()
    await message.answer(texts.CREATING_ADMIN)

    try:
        await nexra_panel.create_admin(
            username=data["new_username"],
            password=data["new_password"],
            panel=data["new_panel"],
            traffic_gb=data["new_traffic"],
            expiry_days=data["new_expiry"],
            telegram_id=target_id,
        )
    except NexraPanelError as exc:
        await message.answer(
            texts.CREATE_ADMIN_FAILED.format(error=exc),
            reply_markup=superadmin_kb(message.from_user.id),
        )
        return

    if target_id:
        # The menu is built from this cached flag, so without it the new owner
        # would keep the unlinked one. Set before anything is sent, so the
        # activation notice doesn't go out on top of the details below.
        db.ensure_user(target_id)
        db.set_user_linked(target_id, True)

    # One message for both: what the superadmin sees is exactly what the customer
    # gets, so it can be forwarded to anyone who wasn't linked yet.
    summary = subpanels.credentials(data["new_username"], data["new_password"], data["new_traffic"])
    await message.answer(
        summary,
        reply_markup=superadmin_kb(message.from_user.id),
        link_preview_options=subpanels.NO_PREVIEW,
    )

    if not target_id:
        return
    try:
        # Carries the full menu, so theirs changes without another /start.
        await bot.send_message(
            target_id,
            summary,
            reply_markup=None if target_id in settings.superadmin_id_list else keyboards.main_menu_kb(),
            link_preview_options=subpanels.NO_PREVIEW,
        )
    except Exception:
        await message.answer(texts.CREATE_ADMIN_NOT_DELIVERED)


@router.message(Label("BTN_BACKUP"))
async def manual_backup(message: Message, bot: Bot) -> None:
    await message.answer(texts.BACKUP_RUNNING)
    if not await send_backup(bot, targets=[message.from_user.id]):
        await message.answer(texts.BACKUP_FAILED, reply_markup=superadmin_kb(message.from_user.id))


@router.message(Label("BTN_TOGGLE_WEEKLY"))
async def start_toggle_weekly(message: Message, state: FSMContext) -> None:
    await state.set_state(ToggleWeekly.username)
    enabled = db.list_weekly_enabled()
    current = ("\n\nفعال‌ها: " + "، ".join(enabled)) if enabled else ""
    await message.answer(texts.ASK_WEEKLY_USERNAME + current, reply_markup=keyboards.cancel_kb())


@router.message(ToggleWeekly.username, ~F.text.in_(ALL_MENU_TEXTS))
async def finish_toggle_weekly(message: Message, state: FSMContext) -> None:
    await state.clear()
    username = (message.text or "").strip()
    if not username:
        await message.answer(texts.ASK_WEEKLY_USERNAME, reply_markup=superadmin_kb(message.from_user.id))
        return
    now_on = not db.is_weekly_enabled(username)
    db.set_weekly_enabled(username, now_on)
    template = texts.WEEKLY_ENABLED_ON if now_on else texts.WEEKLY_ENABLED_OFF
    await message.answer(
        template.format(username=username), reply_markup=superadmin_kb(message.from_user.id)
    )


@router.message(Label("BTN_GRANT_WALLET"))
async def start_grant_wallet(message: Message, state: FSMContext) -> None:
    await state.set_state(GrantWallet.telegram_id)
    await message.answer(texts.ASK_GRANT_WALLET_ID, reply_markup=keyboards.cancel_kb())


@router.message(GrantWallet.telegram_id, ~F.text.in_(ALL_MENU_TEXTS))
async def get_grant_wallet_id(message: Message, state: FSMContext) -> None:
    raw = (message.text or "").strip()
    if not raw.lstrip("-").isdigit():
        await message.answer(texts.INVALID_WALLET_AMOUNT)
        return
    await state.update_data(target_telegram_id=int(raw))
    await state.set_state(GrantWallet.amount)
    await message.answer(texts.ASK_GRANT_WALLET_AMOUNT, reply_markup=keyboards.cancel_kb())


@router.message(GrantWallet.amount, ~F.text.in_(ALL_MENU_TEXTS))
async def finish_grant_wallet(message: Message, state: FSMContext, bot: Bot) -> None:
    raw = (message.text or "").strip().replace(",", "")
    if not raw.isdigit() or int(raw) <= 0:
        await message.answer(texts.INVALID_WALLET_AMOUNT)
        return

    data = await state.get_data()
    await state.clear()
    target_id, amount = data["target_telegram_id"], int(raw)

    db.add_wallet_balance(target_id, amount)
    db.record_sale(
        telegram_id=target_id, username=None, gb=0, amount=amount, method=db.WALLET_CHARGE_METHOD
    )
    apply_wallet_to_debts(target_id)
    balance = db.get_wallet_balance(target_id)

    await message.answer(
        texts.GRANT_WALLET_SUCCESS.format(telegram_id=target_id, balance=balance),
        reply_markup=superadmin_kb(message.from_user.id),
    )
    try:
        await bot.send_message(
            target_id, texts.WALLET_CHARGED_ADMIN.format(amount=amount, balance=balance)
        )
    except Exception:
        pass


@router.message(Label("BTN_BROADCAST"))
async def start_broadcast(message: Message, state: FSMContext) -> None:
    await state.set_state(Broadcast.text)
    await message.answer(texts.ASK_BROADCAST_TEXT, reply_markup=keyboards.cancel_kb())


@router.message(Broadcast.text, ~F.text.in_(ALL_MENU_TEXTS))
async def finish_broadcast(message: Message, state: FSMContext, bot: Bot) -> None:
    await state.clear()
    # html_text, not text: the plain text drops every entity the superadmin
    # wrote with — premium emoji, bold, links — and sent as HTML, a bare "<" in
    # it broke the whole message.
    body = message.html_text if (message.text or message.caption) else ""
    media = bool(message.photo or message.video or message.animation or message.document)
    if not body.strip() and not media:
        await message.answer(texts.BROADCAST_EMPTY, reply_markup=superadmin_kb(message.from_user.id))
        return

    sent = failed = 0
    for telegram_id in db.list_known_users():
        try:
            if media:
                await bot.copy_message(
                    telegram_id,
                    from_chat_id=message.chat.id,
                    message_id=message.message_id,
                    caption=texts.BROADCAST_PREFIX + body,
                )
            else:
                await bot.send_message(telegram_id, texts.BROADCAST_PREFIX + body)
            sent += 1
        except Exception:
            failed += 1
        # Telegram allows about 30 messages a second; a larger list sent flat
        # out starts failing part-way through.
        await asyncio.sleep(0.05)

    await message.answer(
        texts.BROADCAST_RESULT.format(sent=sent, failed=failed),
        reply_markup=superadmin_kb(message.from_user.id),
    )


@router.message(Label("BTN_SYNC_TELEGRAM_IDS"))
async def sync_telegram_ids(message: Message) -> None:
    await message.answer(texts.SYNC_RUNNING)
    try:
        result = await nexra_panel.sync_telegram_ids()
    except NexraPanelError as exc:
        await message.answer(
            texts.SYNC_FAILED.format(error=exc), reply_markup=superadmin_kb(message.from_user.id)
        )
        return

    updated = result.get("updated") or []
    if not updated:
        await message.answer(texts.SYNC_RESULT_NONE, reply_markup=superadmin_kb(message.from_user.id))
        return

    text = texts.SYNC_RESULT_HEADER.format(count=len(updated))
    for a in updated:
        text += texts.SYNC_RESULT_LINE.format(username=a["username"], telegram_id=a["telegram_id"])
    await message.answer(text, reply_markup=superadmin_kb(message.from_user.id))
