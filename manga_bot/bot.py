"""
bot.py — Manga uz Bot — Asosiy ishga tushirish fayli

Ishga tushirish: python bot.py
Render da: webhook orqali ishlaydi (PORT environment variable orqali)
"""

import asyncio
import logging
import sys

from aiohttp import web
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.webhook.aiohttp_server import SimpleRequestHandler, setup_application

from config import config
from database import init_db, close_db, SettingsDB

# ==============================
# LOGGING SOZLASH
# ==============================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
    ],
)
logger = logging.getLogger(__name__)


# ==============================
# MIDDLEWARE VA HANDLERLARNI ULASH
# ==============================

def register_middlewares(dp: Dispatcher, antiflood_mw):
    """Middlewarelarni to'g'ri tartibda ro'yxatdan o'tkazish"""
    from middlewares import (
        LoggingMiddleware, AuthMiddleware, LanguageMiddleware,
        SubscriptionMiddleware, AdminGuardMiddleware
    )

    # Tartib muhim: Logging birinchi (xatolarni ushlash uchun),
    # keyin Auth (is_admin aniqlanadi), Antiflood, Language (t aniqlanadi),
    # AdminGuard (admin: callbacklarni himoyalash), Subscription
    for event_type in ("message", "callback_query"):
        observer = getattr(dp, event_type)
        observer.outer_middleware(LoggingMiddleware())
        observer.outer_middleware(AuthMiddleware())
        observer.outer_middleware(antiflood_mw)
        observer.outer_middleware(LanguageMiddleware())
        observer.outer_middleware(AdminGuardMiddleware())
        observer.outer_middleware(SubscriptionMiddleware())


def register_handlers(dp: Dispatcher):
    """Barcha routerlarni ro'yxatdan o'tkazish"""

    # Admin routerlari (oldinroq ro'yxatdan o'tishi kerak — aniqroq mos kelishi uchun)
    from handlers.admin import panel, content, users, broadcast, statistics, backup, settings, admins, logs

    dp.include_router(panel.router)
    dp.include_router(content.router)
    dp.include_router(users.router)
    dp.include_router(broadcast.router)
    dp.include_router(statistics.router)
    dp.include_router(backup.router)
    dp.include_router(settings.router)
    dp.include_router(admins.router)
    dp.include_router(logs.router)

    # Foydalanuvchi routerlari
    from handlers import (
        start, manga, anime, search, favorites, history, profile,
        premium, referral, notifications, top, ongoing, random_content, comments
    )

    dp.include_router(start.router)
    dp.include_router(manga.router)
    dp.include_router(anime.router)
    dp.include_router(search.router)
    dp.include_router(favorites.router)
    dp.include_router(history.router)
    dp.include_router(profile.router)
    dp.include_router(premium.router)
    dp.include_router(referral.router)
    dp.include_router(notifications.router)
    dp.include_router(top.router)
    dp.include_router(ongoing.router)
    dp.include_router(random_content.router)
    dp.include_router(comments.router)

    logger.info("✅ Barcha handlerlar ro'yxatdan o'tdi")


async def set_bot_commands(bot: Bot):
    """Bot komandalar menyusini sozlash (chap pastdagi / tugmasi)"""
    from aiogram.types import BotCommand
    from locales import uz

    commands = [
        BotCommand(command="start", description=uz.COMMAND_START),
        BotCommand(command="help", description=uz.COMMAND_HELP),
        BotCommand(command="premium", description=uz.COMMAND_PREMIUM),
        BotCommand(command="ref", description=uz.COMMAND_REF),
    ]
    await bot.set_my_commands(commands)
    logger.info("✅ Bot komandalar menyusi sozlandi")


# ==============================
# WEBHOOK SETUP (Render uchun)
# ==============================

async def on_startup(bot: Bot):
    """Bot ishga tushganda bajariladigan amallar"""
    logger.info("🚀 Bot ishga tushmoqda...")

    await init_db()
    logger.info("✅ Ma'lumotlar bazasi ulandi")

    await set_bot_commands(bot)

    # Webhook sozlash (agar Render muhitida bo'lsa)
    if config.webhook.base_url:
        await bot.set_webhook(
            url=config.webhook.url,
            drop_pending_updates=True,
        )
        logger.info(f"✅ Webhook sozlandi: {config.webhook.url}")
    else:
        logger.warning("⚠️ WEBHOOK_BASE_URL sozlanmagan, polling rejimida ishga tushadi")

    logger.info("✅ Bot muvaffaqiyatli ishga tushdi!")


async def on_shutdown(bot: Bot):
    """Bot to'xtaganda bajariladigan amallar"""
    logger.info("🛑 Bot to'xtatilmoqda...")

    from utils.scheduler import shutdown_scheduler
    shutdown_scheduler()

    await bot.delete_webhook()
    await close_db()

    logger.info("✅ Bot to'xtatildi")


async def health_check(request):
    """Render uchun health check endpoint"""
    return web.Response(text="OK", status=200)


def main():
    """Asosiy funksiya — botni ishga tushiradi"""

    if not config.bot.token:
        logger.error("❌ BOT_TOKEN sozlanmagan! .env faylini tekshiring.")
        sys.exit(1)

    if not config.db.url:
        logger.error("❌ DATABASE_URL sozlanmagan! .env faylini tekshiring.")
        sys.exit(1)

    if not config.admin.president_id:
        logger.warning("⚠️ PRESIDENT_ADMIN_ID sozlanmagan! Admin panel ishlamaydi.")

    # Bot va Dispatcher yaratish
    bot = Bot(
        token=config.bot.token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher(storage=MemoryStorage())

    # Middleware uchun antiflood instance (cleanup uchun referensiya saqlanadi)
    from middlewares import AntiFloodMiddleware
    antiflood_mw = AntiFloodMiddleware()

    # Bot va antiflood ni har bir handlerga uzatish uchun data ga qo'shish
    dp["antiflood_mw"] = antiflood_mw

    register_middlewares(dp, antiflood_mw)
    register_handlers(dp)

    dp.startup.register(on_startup)
    dp.shutdown.register(on_shutdown)

    # Scheduler ishga tushirish (DB ulanganidan keyin)
    async def start_scheduler():
        from utils.scheduler import setup_scheduler
        setup_scheduler(bot, antiflood_mw)

    dp.startup.register(start_scheduler)

    # Render webhook rejimi yoki lokal polling rejimi
    if config.webhook.base_url:
        # WEBHOOK REJIMI (Render uchun)
        app = web.Application()
        app.router.add_get("/health", health_check)
        app.router.add_get("/", health_check)

        webhook_handler = SimpleRequestHandler(dispatcher=dp, bot=bot)
        webhook_handler.register(app, path=config.webhook.path)

        setup_application(app, dp, bot=bot)

        logger.info(f"🌐 Webhook server {config.webhook.host}:{config.webhook.port} da ishga tushyapti")
        web.run_app(app, host=config.webhook.host, port=config.webhook.port)
    else:
        # POLLING REJIMI (lokal test uchun)
        logger.info("🔄 Polling rejimida ishga tushyapti...")

        async def run_polling():
            await on_startup(bot)
            try:
                await dp.start_polling(bot)
            finally:
                await on_shutdown(bot)

        asyncio.run(run_polling())


if __name__ == "__main__":
    main()
