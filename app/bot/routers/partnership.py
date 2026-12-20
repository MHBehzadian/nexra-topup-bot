"""Reseller applications: the entry point for someone who isn't a customer yet.

Collects an alias (not their real name), expected monthly volume and how they sell, then hands the lead to
the superadmin. Open to anyone — this is precisely the flow for people with no
panel linked.

Coming from the profit calculator (in the bot, or a /start link from the
panel's calculator page), the volume is already known from their numbers, so
that question is skipped and the numbers go to the superadmin with the lead.
"""

from __future__ import annotations

from dataclasses import asdict, replace

from aiogram import Bot, F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from .. import calc, keyboards, texts
from ..calc import Calc, fa
from ..filters import Label
from ..nav import ALL_MENU_TEXTS, menu_kb_for
from ..states import Partnership
from ...config import settings

router = Router(name="partnership")

# key -> name of its label in texts (names, since labels can change at runtime)
VOLUME_LABELS = {
    "u1": "VOL_UNDER_1TB",
    "1": "VOL_1TB",
    "2": "VOL_2TB",
    "3": "VOL_3TB",
    "o3": "VOL_OVER_3TB",
}


@router.message(Label("BTN_PARTNERSHIP"))
async def start_partnership(message: Message, state: FSMContext) -> None:
    await state.clear()
    await state.set_state(Partnership.name)
    await message.answer(texts.ASK_PARTNER_NAME, reply_markup=keyboards.cancel_kb())


def _volume_from(c: Calc) -> str:
    return texts.PARTNER_CALC_VOLUME.format(volume=fa(c.customers * calc.DAYS * c.gb))


async def begin_partnership(message: Message, state: FSMContext, c: Calc | None, *, source: str) -> None:
    """The form, entered from the calculator with its numbers. `message` is
    any message in their chat (the calculator's own, from a button)."""
    await state.clear()
    if c is not None:
        await state.update_data(
            partner_calc=asdict(c),
            partner_calc_source=source,
            partner_volume=_volume_from(c),
        )
    await state.set_state(Partnership.name)
    if c is not None and source == "site":
        await message.answer(texts.PARTNER_FROM_SITE.format(
            customers=fa(c.customers), gb=fa(c.gb), price=fa(_price_k(c) * 1000)
        ))
    await message.answer(texts.ASK_PARTNER_NAME, reply_markup=keyboards.cancel_kb())


def _price_k(c: Calc) -> int:
    if c.price_k:
        return c.price_k
    ppg = calc.price_per_gb()
    return calc.suggested_price_k(c.gb, ppg) if ppg else 0


def _calc_notice(data: dict) -> str:
    raw = data.get("partner_calc")
    if not raw:
        return ""
    c = Calc(**raw)
    ppg = calc.price_per_gb()
    price_k = _price_k(c)
    if ppg:
        profit = fa(calc.compute(replace(c, price_k=price_k), ppg, calc.free_bot_gb()).profit)
    else:
        profit = "—"
    return texts.PARTNER_NOTIFY_CALC.format(
        source=texts.PARTNER_CALC_SOURCE_SITE if data.get("partner_calc_source") == "site"
        else texts.PARTNER_CALC_SOURCE_BOT,
        customers=fa(c.customers),
        gb=fa(c.gb),
        price=fa(price_k * 1000) if price_k else "—",
        volume=fa(c.customers * calc.DAYS * c.gb),
        profit=profit,
        bot=texts.PARTNER_CALC_BOT_YES if c.bot == 1 else texts.PARTNER_CALC_BOT_NO,
    )


@router.message(Partnership.name, ~F.text.in_(ALL_MENU_TEXTS))
async def partner_name(message: Message, state: FSMContext) -> None:
    name = (message.text or "").strip()
    if not name:
        await message.answer(texts.ASK_PARTNER_NAME)
        return
    await state.update_data(partner_name=name)
    if (await state.get_data()).get("partner_volume"):
        # Known from the calculator.
        await state.set_state(Partnership.method)
        await message.answer(texts.ASK_PARTNER_METHOD, reply_markup=keyboards.cancel_kb())
        return
    await state.set_state(Partnership.volume)
    await message.answer(texts.ASK_PARTNER_VOLUME, reply_markup=keyboards.partner_volume_kb())


@router.callback_query(F.data.startswith("pvol:"), Partnership.volume)
async def partner_volume(call: CallbackQuery, state: FSMContext) -> None:
    key = call.data.split(":", 1)[1]
    await state.update_data(partner_volume=getattr(texts, VOLUME_LABELS.get(key, ""), key))
    await state.set_state(Partnership.method)
    await call.answer()
    await call.message.answer(texts.ASK_PARTNER_METHOD, reply_markup=keyboards.cancel_kb())


@router.message(Partnership.method, ~F.text.in_(ALL_MENU_TEXTS))
async def partner_method(message: Message, state: FSMContext, bot: Bot) -> None:
    method = (message.text or "").strip()
    if not method:
        await message.answer(texts.ASK_PARTNER_METHOD)
        return

    data = await state.get_data()
    await state.clear()

    await message.answer(
        texts.PARTNER_SUBMITTED, reply_markup=await menu_kb_for(message.from_user.id)
    )

    user = message.from_user
    notice = texts.PARTNER_NOTIFY_SUPERADMIN.format(
        name=data["partner_name"],
        mention=f"@{user.username}" if user.username else "—",
        telegram_id=user.id,
        volume=data["partner_volume"],
        method=method,
    ) + _calc_notice(data)
    for superadmin_id in settings.superadmin_id_list:
        try:
            await bot.send_message(
                superadmin_id, notice, reply_markup=keyboards.message_user_kb(user.id)
            )
        except Exception:
            continue
