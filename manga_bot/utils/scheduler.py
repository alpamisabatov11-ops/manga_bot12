"""
scheduler.py — Avtomatik vazifalar (APScheduler)
"""

import logging
from datetime import datetime

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from aiogram import Bot

from config import config
from database import UserDB

logger = logging.getLogger(__name__)

scheduler = AsyncIOScheduler(timezone="Asia/Tashkent")


def setup_scheduler(bot: Bot, antiflood_middleware=None):
    """Barcha rejalashtirilgan vazifalarni sozlash"""

    # Har kuni belgilangan vaqtda avtomatik backup
    scheduler.add_job(
        auto_backup_job,
        trigger=CronTrigger(
            hour=config.backup.auto_backup_hour,
            minute=config.backup.auto_backup_minute,
        ),
        args=[bot],
        id="auto_backup",
        replace_existing=True,
    )

    # Har soat — premium muddati tugaganlarni tekshirish
    scheduler.add_job(
        check_premium_expiry_job,
        trigger=CronTrigger(minute=0),
        id="check_premium_expiry",
        replace_existing=True,
    )

    # Har kuni soat 10:00 — premium eslatmalar
    scheduler.add_job(
        premium_reminder_job,
        trigger=CronTrigger(hour=10, minute=0),
        args=[bot],
        id="premium_reminders",
        replace_existing=True,
    )

    # Har 5 daqiqada — antiflood tozalash
    if antiflood_middleware:
        scheduler.add_job(
            antiflood_middleware.cleanup,
            trigger="interval",
            minutes=5,
            id="antiflood_cleanup",
            replace_existing=True,
        )

    # Har kuni soat 03:30 — eski backuplarni tozalash
    scheduler.add_job(
        cleanup_backups_job,
        trigger=CronTrigger(hour=3, minute=30),
        id="cleanup_backups",
        replace_existing=True,
    )

    # Har kuni soat 20:00 — kuniga 1 marta bildirishnoma olganlarga (agar kerak bo'lsa)
    # Bu funksiya kelajakda kengaytiriladi

    scheduler.start()
    logger.info("✅ Scheduler ishga tushdi")


async def auto_backup_job(bot: Bot):
    """Avtomatik backup vazifasi"""
    try:
        from utils.backup import create_backup, send_backup_to_admin, cleanup_old_backups

        logger.info("🗄️ Avtomatik backup boshlandi...")
        backup_path = await create_backup("full")

        if backup_path:
            await send_backup_to_admin(bot, backup_path)
            cleanup_old_backups(keep_count=10)
            logger.info("✅ Avtomatik backup muvaffaqiyatli yakunlandi")
        else:
            logger.error("❌ Avtomatik backup muvaffaqiyatsiz")

    except Exception as e:
        logger.error(f"Avtomatik backup xatosi: {e}")


async def check_premium_expiry_job():
    """Premium muddati tugaganlarni tekshirish va o'chirish"""
    try:
        await UserDB.check_premium_expiry()
        logger.info("✅ Premium muddati tekshirildi")
    except Exception as e:
        logger.error(f"Premium tekshirish xatosi: {e}")


async def premium_reminder_job(bot: Bot):
    """Premium tugashi haqida eslatma yuborish"""
    try:
        from utils.channel_post import notify_premium_expiry
        await notify_premium_expiry(bot)
        logger.info("✅ Premium eslatmalar yuborildi")
    except Exception as e:
        logger.error(f"Premium eslatma xatosi: {e}")


async def cleanup_backups_job():
    """Eski backuplarni tozalash"""
    try:
        from utils.backup import cleanup_old_backups
        cleanup_old_backups(keep_count=10)
        logger.info("✅ Eski backuplar tozalandi")
    except Exception as e:
        logger.error(f"Backup tozalash xatosi: {e}")


def shutdown_scheduler():
    """Schedulerni to'xtatish"""
    if scheduler.running:
        scheduler.shutdown()
        logger.info("Scheduler to'xtatildi")
