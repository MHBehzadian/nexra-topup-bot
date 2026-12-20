"""The profit calculator, in the chat: four questions in one message that is
edited in place, numbers moved up and down with buttons, and the result as an
image with the way into the partnership form under it. The arithmetic and
the callback format are in bot/calc.py."""

from __future__ import annotations

import asyncio
import logging
from dataclasses import replace

from aiogram import Bot, F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import BufferedInputFile, CallbackQuery, InlineKeyboardMarkup, Message
from aiogram.utils.keyboard import InlineKeyboardBuilder

from .. import calc, calc_card, keyboards, texts
from ..calc import Calc, fa
from ..filters import Label
from .partnership import begin_partnership

logger = logging.getLogger(__name__)

router = Router(name="calc")


# ------------------------------------------------------------------ screens


def _delta(label: str, c: Calc, step: str, **change) -> tuple[str, str]:
    return label, replace(c, **change).clamped().cb(step)


def _nav(kb: InlineKeyboardBuilder, c: Calc, step: int) -> None:
    """Next on the left and Back on the right: the order Persian reads in."""
    keyboards._b(kb, "BTN_CALC_NEXT", callback_data=c.cb(str(step + 1)))
    if step > 1:
        keyboards._b(kb, "BTN_CALC_BACK", callback_data=c.cb(str(step - 1)))


def _presets(kb: InlineKeyboardBuilder, c: Calc, step: str, field: str, values, current: int, label, **also) -> int:
    """The usual answers in one row, the chosen one ticked: most people pick
    one of these and never need the ➖ ➕ row under it."""
    return _row(kb, [
        _delta(("✓ " if n == current else "") + label(n), c, step, **{field: n}, **also)
        for n in values
    ])


def _row(kb: InlineKeyboardBuilder, buttons: list[tuple[str, str]]) -> int:
    for label, data in buttons:
        kb.button(text=label, callback_data=data)
    return len(buttons)


def screen(step: str, c: Calc, ppg: float, free_gb: int) -> tuple[str, InlineKeyboardMarkup]:
    kb = InlineKeyboardBuilder()
    rows: list[int] = []
    header = texts.CALC_STEP_HEADER.format(step=fa(int(step))) + "\n\n"
    r = calc.compute(c, ppg, free_gb)

    if step == "1":
        body = texts.CALC_ASK_CUSTOMERS.format(customers=fa(c.customers))
        rows.append(_presets(kb, c, "1", "customers", calc.CUSTOMER_PRESETS, c.customers, fa))
        rows.append(_row(kb, [
            _delta("➖", c, "1", customers=c.customers - 1),
            _delta("➕", c, "1", customers=c.customers + 1),
        ]))
    elif step == "2":
        # A new service size gets a new suggested price on the next screen.
        body = texts.CALC_ASK_GB.format(gb=fa(c.gb), cost=fa(r.service_cost))
        rows.append(_presets(kb, c, "2", "gb", calc.GB_PRESETS, c.gb, lambda n: f"{fa(n)} گیگ", price_k=0))
        rows.append(_row(kb, [
            _delta(f"➖ {fa(5)} گیگ", c, "2", gb=c.gb - 5, price_k=0),
            _delta(f"➕ {fa(5)} گیگ", c, "2", gb=c.gb + 5, price_k=0),
        ]))
    elif step == "3":
        # The suggested price becomes theirs the moment they see it, so the
        # buttons move it from there.
        suggested = calc.suggested_price_k(c.gb, ppg)
        if not c.price_k:
            c = replace(c, price_k=suggested)
        body = texts.CALC_ASK_PRICE.format(
            gb=fa(c.gb), price=fa(r.price), cost=fa(r.service_cost), per=fa(r.per_service)
        )
        if r.per_service <= 0:
            body += "\n\n" + texts.CALC_PRICE_LOSS
        else:
            body += "\n\n" + texts.CALC_RUNNING.format(profit=fa(r.profit))
        k = c.price_k
        rows.append(_presets(kb, c, "3", "price_k", calc.price_presets_k(suggested), k, lambda n: f"{fa(n)} هزار"))
        rows.append(_row(kb, [
            _delta(f"➖ {fa(10)} هزار", c, "3", price_k=max(k - 10, calc.PRICE_MIN_K)),
            _delta(f"➕ {fa(10)} هزار", c, "3", price_k=k + 10),
        ]))
    else:  # "4"
        body = texts.CALC_ASK_BOT.format(free_gb=fa(free_gb))
        keyboards._b(kb, "BTN_CALC_BOT_YES", callback_data=replace(c, bot=1).cb("r"))
        keyboards._b(kb, "BTN_CALC_BOT_NO", callback_data=replace(c, bot=0).cb("r"))
        rows.append(2)
        keyboards._b(kb, "BTN_CALC_BACK", callback_data=c.cb("3"))
        rows.append(1)
        kb.adjust(*rows)
        return header + body, kb.as_markup()

    _nav(kb, c, int(step))
    rows.append(2 if int(step) > 1 else 1)
    kb.adjust(*rows)
    return header + body, kb.as_markup()


def result_text(c: Calc, r: calc.Result, free_gb: int) -> str:
    if r.per_service <= 0:
        return texts.CALC_RESULT_LOSS.format(price=fa(r.price), gb=fa(c.gb))
    if c.bot == 1:
        bot = (
            texts.CALC_BOT_FREE.format(free_gb=fa(free_gb), days=fa(r.bot_free_days))
            if r.bot_free_days is not None
            else texts.CALC_BOT_CONDITION.format(free_gb=fa(free_gb))
        )
    else:
        bot = texts.CALC_BOT_NONE
    return texts.CALC_RESULT.format(
        customers=fa(c.customers), gb=fa(c.gb), price=fa(r.price), revenue=fa(r.revenue),
        volume=fa(r.volume_gb), cost=fa(r.cost), profit=fa(r.profit), bot=bot,
    )


def result_kb(c: Calc, loss: bool) -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    if not loss:
        keyboards._b(kb, "BTN_CALC_APPLY", callback_data=c.cb("a"))
    keyboards._b(kb, "BTN_CALC_EDIT", callback_data=c.cb("1" if not loss else "3"))
    kb.adjust(1)
    return kb.as_markup()


def offer_kb() -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    keyboards._b(kb, "BTN_CALC_START", callback_data=Calc().cb("1"))
    return kb.as_markup()


# ------------------------------------------------------------------ handlers


async def send_offer(message: Message, *, asked: bool = False) -> None:
    """The invitation under /start for someone with no panel, and for anyone
    who came from a post's «بیا با هم حساب کنیم» button (asked: then they hear
    why it isn't there rather than nothing)."""
    if calc.price_per_gb() is None:
        if asked:
            await message.answer(texts.CALC_UNAVAILABLE)
        return
    await message.answer(texts.CALC_OFFER, reply_markup=offer_kb())


async def open_calculator(message: Message) -> None:
    ppg = calc.price_per_gb()
    if ppg is None:
        await message.answer(texts.CALC_UNAVAILABLE)
        return
    text, kb = screen("1", Calc(), ppg, calc.free_bot_gb())
    await message.answer(text, reply_markup=kb)


@router.message(Label("BTN_CALC"))
async def calc_button(message: Message, state: FSMContext) -> None:
    await state.clear()
    await open_calculator(message)


async def _show(call: CallbackQuery, text: str, kb: InlineKeyboardMarkup) -> None:
    """Edit the calculator in place; from the result image (a photo, which
    can't become text) start a fresh message instead."""
    if call.message and call.message.text:
        try:
            await call.message.edit_text(text, reply_markup=kb)
            return
        except Exception as exc:
            # Tapping the preset already chosen changes nothing.
            if "message is not modified" in str(exc):
                return
            logger.debug(f"calculator edit failed: {exc}")
    await call.message.answer(text, reply_markup=kb)


@router.callback_query(F.data.startswith("cl:"))
async def calc_tap(call: CallbackQuery, state: FSMContext, bot: Bot) -> None:
    parsed = calc.parse_callback(call.data)
    ppg = calc.price_per_gb()
    if parsed is None or ppg is None:
        await call.answer(texts.CALC_UNAVAILABLE, show_alert=True)
        return
    step, c = parsed
    free_gb = calc.free_bot_gb()

    if step in calc.STEPS:
        await call.answer()
        text, kb = screen(step, c, ppg, free_gb)
        await _show(call, text, kb)
        return

    if step == "a":
        await call.answer()
        await begin_partnership(call.message, state, c, source="bot")
        return

    # step == "r": the result.
    await call.answer()
    if not c.price_k:
        c = replace(c, price_k=calc.suggested_price_k(c.gb, ppg))
    r = calc.compute(c, ppg, free_gb)
    text = result_text(c, r, free_gb)
    kb = result_kb(c, loss=r.per_service <= 0)

    png = None
    if r.per_service > 0:
        if call.message and call.message.text:
            try:
                await call.message.edit_text(texts.CALC_RENDERING)
            except Exception:
                pass
        png = await asyncio.to_thread(calc_card.render, c, r, free_gb)

    if png:
        photo = BufferedInputFile(png, filename="nexra-profit.png")
        if len(text) <= 1024:  # Telegram's limit for a caption
            await call.message.answer_photo(photo, caption=text, reply_markup=kb)
        else:
            await call.message.answer_photo(photo)
            await call.message.answer(text, reply_markup=kb)
        try:
            await call.message.delete()
        except Exception:
            pass
    else:
        await _show(call, text, kb)
