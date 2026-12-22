"""Bot entrypoint: build the dispatcher and run long polling."""

from __future__ import annotations

import asyncio
import logging

from html import escape

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage

from aiogram.types import ErrorEvent

from . import api, customize, texts
from .. import db
from ..config import settings
from .middlewares import ButtonTapMiddleware, ForceJoinMiddleware
from .routers import all_routers
from .activation import run_activation_scanner
from .auto_approve import run_auto_approver
from .backups import run_backup_scheduler
from .digest import run_digest_scheduler
from .festival import run_festival_watcher
from .forecast import run_forecast_scheduler
from .server_fees import run_server_fee_scheduler
from .warnings import run_warning_scanner
from .weekly import run_weekly_scheduler

logger = logging.getLogger(__name__)


async def _report_error(event: ErrorEvent, bot: Bot) -> bool:
    """Whatever goes wrong while handling a tap or a message is logged in
    full, and a superadmin who caused it is told what failed instead of
    being met with silence."""
    update = event.update
    logger.error(
        f"update {update.update_id} failed: {type(event.exception).__name__}: {event.exception}",
        exc_info=event.exception,
    )
    query = update.callback_query
    user = query.from_user if query else (update.message.from_user if update.message else None)
    if user is None or user.id not in settings.superadmin_id_list:
        return True
    reason = f"{type(event.exception).__name__}: {event.exception}"
    try:
        if query:
            await query.answer(texts.UPDATE_FAILED_TOAST, show_alert=False)
        await bot.send_message(user.id, texts.UPDATE_FAILED.format(reason=escape(reason[:600])))
    except Exception:
        pass
    return True


def build_dispatcher() -> Dispatcher:
    dp = Dispatcher(storage=MemoryStorage())
    dp.errors.register(_report_error)
    force_join = ForceJoinMiddleware()
    dp.message.outer_middleware(ButtonTapMiddleware())
    dp.message.outer_middleware(force_join)
    dp.callback_query.outer_middleware(force_join)
    for router in all_routers:
        dp.include_router(router)
    return dp


async def run() -> None:
    if not settings.bot_token:
        raise RuntimeError("BOT_TOKEN is not set — configure it in .env")
    if not settings.nexra_panel_api_url or not settings.nexra_panel_bot_api_key:
        raise RuntimeError(
            "NEXRA_PANEL_API_URL / NEXRA_PANEL_BOT_API_KEY are not set — configure them in .env"
        )
    db.init_db()
    # Before anything is sent: the texts and buttons changed from the panel.
    customize.apply()
    bot = Bot(
        token=settings.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = build_dispatcher()
    logger.info("starting bot polling")
    await bot.delete_webhook(drop_pending_updates=True)
    background = [
        asyncio.create_task(run_warning_scanner(bot)),
        asyncio.create_task(run_activation_scanner(bot)),
        asyncio.create_task(run_weekly_scheduler(bot)),
        asyncio.create_task(run_backup_scheduler(bot)),
        asyncio.create_task(run_forecast_scheduler(bot)),
        asyncio.create_task(run_auto_approver(bot)),
        asyncio.create_task(run_digest_scheduler(bot)),
        asyncio.create_task(run_server_fee_scheduler(bot)),
        asyncio.create_task(run_festival_watcher(bot)),
    ]
    management = await api.start(bot)
    try:
        await dp.start_polling(bot)
    finally:
        for task in background:
            task.cancel()
        if management:
            await management.cleanup()
        await bot.session.close()


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    asyncio.run(run())


if __name__ == "__main__":
    main()
