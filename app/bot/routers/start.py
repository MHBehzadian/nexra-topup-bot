"""/start: superadmin menu, linkage check, main menu, the admin's panel list,
and a one-time heads-up to every superadmin the first time a given Telegram
user ever starts the bot.

Someone with no panel and no history with us also gets the profit
calculator's invitation. Two /start links come from the panel's public
calculator page: `partner…` opens the partnership form with their numbers,
`calc` opens the calculator itself."""

from __future__ import annotations

from aiogram import Bot, F, Router
from aiogram.filters import CommandObject, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from .. import calc, festival, keyboards, sales, texts
from ..filters import Label
from .festival import show_festival
from ..forecast import render
from ..middlewares import take_resume
from ..nav import cancel_and_show_menu, forget_section, menu_kb_for
from ..panels import format_panel_line, owned_panel, safe_get_admins
from ... import db
from ...config import settings
from ...services.nexra_panel import NexraPanelError
from .calc import open_calculator, send_offer
from .partnership import begin_partnership

router = Router(name="start")


async def _notify_superadmins_of_new_user(bot: Bot, message: Message, admins: list[dict]) -> None:
    user = message.from_user
    username = f"@{user.username}" if user.username else "—"
    if admins:
        text = texts.NEW_START_NOTIFICATION_LINKED.format(
            full_name=user.full_name,
            username=username,
            telegram_id=user.id,
            admin_username="، ".join(a["username"] for a in admins),
        )
    else:
        text = texts.NEW_START_NOTIFICATION_UNLINKED.format(
            full_name=user.full_name, username=username, telegram_id=user.id
        )
    for superadmin_id in settings.superadmin_id_list:
        try:
            await bot.send_message(
                superadmin_id, text, reply_markup=keyboards.message_user_kb(user.id)
            )
        except Exception:
            continue


@router.message(CommandStart())
async def start(message: Message, bot: Bot, command: CommandObject, state: FSMContext) -> None:
    # /start is a way out of anything: whatever the bot was waiting for is
    # dropped, so the next message is read afresh (a forwarded message opens
    # the sender's card again, rather than being taken for an answer).
    await state.clear()
    is_new_user = not db.user_exists(message.from_user.id)
    db.upsert_user(message.from_user.id, message.from_user.username, message.from_user.full_name)

    if message.from_user.id in settings.superadmin_id_list:
        # /start is a reset, so it also drops whichever section they were in.
        forget_section(message.from_user.id)
        await message.answer(texts.SUPERADMIN_WELCOME, reply_markup=keyboards.superadmin_menu_kb())
        if command.args == "offer":
            await send_offer(message, asked=True)
        return

    # Asked now rather than taken from the last minute's check: a restart is
    # how a festival that just began reaches someone's menu.
    await festival.refresh()
    admins = await safe_get_admins(message, announce=False)
    if admins is None:
        return
    if is_new_user:
        await _notify_superadmins_of_new_user(bot, message, admins)

    if not admins:
        partner_link, numbers = calc.parse_payload(command.args)
        if partner_link:
            # From «درخواست همکاری» on the panel's calculator page: straight
            # into the form, which is all they came for.
            await begin_partnership(message, state, numbers, source="site")
            return
        await message.answer(
            texts.START_UNLINKED.format(telegram_id=message.from_user.id),
            reply_markup=await menu_kb_for(message.from_user.id),
        )
        if (command.args or "").strip() == "calc":
            await open_calculator(message)
        elif command.args == "offer":
            await send_offer(message, asked=True)
        elif not db.has_billing_account(message.from_user.id):
            await send_offer(message)
        return

    # Deliberately no volume figures here: with several panels a combined total
    # is meaningless, and per-panel numbers belong in «🗄 پنل‌های من».
    await message.answer(
        texts.START_LINKED.format(name=message.from_user.full_name),
        reply_markup=keyboards.main_menu_kb(),
    )
    await tell_if_suspended(message)

    # Came from an announcement's button: straight into the festival while
    # one is running (otherwise the fresh menu above was the whole point).
    if command.args == "go" and festival.is_live():
        await show_festival(message, message.from_user.id)
    # Came from a post's «بیا با هم حساب کنیم»: the calculator's invitation,
    # whoever they are.
    elif command.args == "offer":
        await send_offer(message, asked=True)


async def tell_if_suspended(message: Message) -> None:
    """A locked customer is told so wherever they look for the panel: the lock
    changes the password, and on its own that only ever reads as "wrong
    password"."""
    locked = db.list_suspensions(message.from_user.id)
    if locked:
        await message.answer(
            texts.SUSPENDED_REMINDER.format(panels="، ".join(r["username"] for r in locked)),
            reply_markup=keyboards.suspended_kb(),
        )


@router.message(Label("BTN_PANEL_LOGIN"))
async def panel_login(message: Message) -> None:
    await message.answer(texts.PANEL_LOGIN_TEXT, reply_markup=keyboards.panel_login_kb())
    await tell_if_suspended(message)


@router.message(Label("BTN_MY_PANELS", "BTN_BALANCE"))
async def my_panels(message: Message) -> None:
    admins = await safe_get_admins(message)
    if admins is None:
        return
    if not admins:
        # Same button for everyone: with no panel it becomes the activation
        # screen, carrying the numeric ID they need to forward to support.
        await message.answer(
            texts.PANEL_ACTIVATION.format(telegram_id=message.from_user.id),
            reply_markup=keyboards.panel_request_kb(),
        )
        return
    text = texts.PANELS_LIST_HEADER + "".join(format_panel_line(a) for a in admins)
    await message.answer(text, reply_markup=keyboards.panel_history_kb(admins))


@router.callback_query(F.data.startswith("hist:"))
async def panel_history(call: CallbackQuery) -> None:
    username = call.data.split(":", 1)[1]
    # Callback data comes from the client, so a panel named in it has to be
    # one they actually own. The superadmin may look at any of them.
    if call.from_user.id not in settings.superadmin_id_list:
        try:
            if not await owned_panel(call.from_user.id, username):
                await call.answer(texts.NOT_LINKED_RETRY, show_alert=True)
                return
        except NexraPanelError:
            await call.answer(texts.PANEL_UNREACHABLE, show_alert=True)
            return
    await call.answer()
    await call.message.answer(sales.history(username))


@router.message(Label("BTN_BACK"))
async def back_to_menu(message: Message, state: FSMContext) -> None:
    """One Back for everyone: this router is registered first, so a copy in the
    superadmin router could never run. Dropping the remembered section is what
    makes it land on the root menu rather than back where it started."""
    await state.clear()
    forget_section(message.from_user.id)
    await message.answer(
        texts.BACK_TO_MENU, reply_markup=await menu_kb_for(message.from_user.id)
    )


@router.message(Label("BTN_FORECAST"))
async def show_forecast(message: Message) -> None:
    admins = await safe_get_admins(message)
    if admins is None:
        return
    if not admins:
        await message.answer(texts.FORECAST_NO_PANELS)
        return
    for admin in admins:
        rendered = render(admin["username"], admin.get("traffic") or 0)
        if rendered is None:
            continue
        body, show_buy = rendered
        await message.answer(
            texts.FORECAST_TITLE + body,
            reply_markup=keyboards.topup_panel_kb(admin["username"]) if show_buy else None,
        )


@router.message(Label("BTN_CANCEL"))
async def cancel(message: Message, state: FSMContext) -> None:
    await cancel_and_show_menu(message, state)


@router.callback_query((F.data == "fj_check") | F.data.startswith("fj_check:"))
async def recheck_join(call: CallbackQuery, bot: Bot, state: FSMContext) -> None:
    # ForceJoinMiddleware only lets this callback through once membership is
    # confirmed (or the gate is off), so reaching this handler already means OK.
    # Rather than asking for /start again, carry on with it: with the link they
    # came in by, if the gate stopped one.
    await call.answer(texts.FORCE_JOIN_CONFIRMED)
    token = call.data.split(":", 1)[1] if ":" in call.data else "s"
    payload = take_resume(call.from_user.id, token)
    if payload is None:
        payload = ""
    try:
        await call.message.delete()
    except Exception:
        pass
    as_start = call.message.model_copy(update={
        "from_user": call.from_user,
        "text": f"/start {payload}".strip(),
        "entities": None,
        "reply_markup": None,
    }).as_(bot)
    await start(as_start, bot, CommandObject(prefix="/", command="start", args=payload or None), state)
