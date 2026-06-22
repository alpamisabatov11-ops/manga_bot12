"""
backup.py — Ma'lumotlar bazasini backup qilish va tiklash
"""

import os
import json
import logging
import zipfile
from datetime import datetime
from typing import Optional

from aiogram import Bot

from config import config
from database import (
    get_session, User, Manga, Anime, Chapter, Episode,
    Favorite, ReadHistory, Notification, Comment, Rating,
    Like, Payment, PromoCode, Admin, BotSettings,
    select
)

logger = logging.getLogger(__name__)


def _serialize_row(row) -> dict:
    """SQLAlchemy obyektini dict ga aylantirish"""
    result = {}
    for column in row.__table__.columns:
        value = getattr(row, column.name)
        if isinstance(value, datetime):
            value = value.isoformat()
        result[column.name] = value
    return result


async def create_backup(backup_type: str = "full") -> Optional[str]:
    """
    Backup yaratish.
    backup_type: "full", "content", "users", "settings"
    
    Qaytaradi: fayl yo'li yoki None (xato bo'lsa)
    """
    try:
        os.makedirs(config.backup.backup_dir, exist_ok=True)

        timestamp = datetime.utcnow().strftime("%d%m%Y_%H%M")
        data = {"backup_type": backup_type, "created_at": datetime.utcnow().isoformat()}

        async with get_session() as session:
            if backup_type in ("full", "content"):
                mangas = await session.execute(select(Manga))
                data["mangas"] = [_serialize_row(m) for m in mangas.scalars().all()]

                chapters = await session.execute(select(Chapter))
                data["chapters"] = [_serialize_row(c) for c in chapters.scalars().all()]

                animes = await session.execute(select(Anime))
                data["animes"] = [_serialize_row(a) for a in animes.scalars().all()]

                episodes = await session.execute(select(Episode))
                data["episodes"] = [_serialize_row(e) for e in episodes.scalars().all()]

            if backup_type in ("full", "users"):
                users = await session.execute(select(User))
                data["users"] = [_serialize_row(u) for u in users.scalars().all()]

                favorites = await session.execute(select(Favorite))
                data["favorites"] = [_serialize_row(f) for f in favorites.scalars().all()]

                history = await session.execute(select(ReadHistory))
                data["read_history"] = [_serialize_row(h) for h in history.scalars().all()]

                notifications = await session.execute(select(Notification))
                data["notifications"] = [_serialize_row(n) for n in notifications.scalars().all()]

                comments = await session.execute(select(Comment))
                data["comments"] = [_serialize_row(c) for c in comments.scalars().all()]

                ratings = await session.execute(select(Rating))
                data["ratings"] = [_serialize_row(r) for r in ratings.scalars().all()]

                likes = await session.execute(select(Like))
                data["likes"] = [_serialize_row(l) for l in likes.scalars().all()]

                payments = await session.execute(select(Payment))
                data["payments"] = [_serialize_row(p) for p in payments.scalars().all()]

                promo_codes = await session.execute(select(PromoCode))
                data["promo_codes"] = [_serialize_row(p) for p in promo_codes.scalars().all()]

                admins = await session.execute(select(Admin))
                data["admins"] = [_serialize_row(a) for a in admins.scalars().all()]

            if backup_type in ("full", "settings"):
                settings = await session.execute(select(BotSettings))
                data["settings"] = [_serialize_row(s) for s in settings.scalars().all()]

        # JSON faylga yozish
        json_filename = f"backup_{backup_type}_{timestamp}.json"
        json_path = os.path.join(config.backup.backup_dir, json_filename)

        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2, default=str)

        # ZIP qilish
        zip_filename = f"backup_{backup_type}_{timestamp}.zip"
        zip_path = os.path.join(config.backup.backup_dir, zip_filename)

        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.write(json_path, json_filename)

        # JSON faylni o'chirish (faqat zip qoladi)
        os.remove(json_path)

        logger.info(f"Backup yaratildi: {zip_path}")
        return zip_path

    except Exception as e:
        logger.error(f"Backup yaratishda xato: {e}")
        return None


async def send_backup_to_admin(bot: Bot, backup_path: str, admin_id: Optional[int] = None):
    """Backup faylni admin ga yuborish"""
    target_id = admin_id or config.backup.send_to_id
    if not target_id:
        logger.warning("Backup yuborish uchun admin ID topilmadi")
        return False

    try:
        from aiogram.types import FSInputFile
        file_size = os.path.getsize(backup_path)
        size_mb = file_size / (1024 * 1024)

        document = FSInputFile(backup_path)
        await bot.send_document(
            chat_id=target_id,
            document=document,
            caption=f"🗄️ Backup\n📅 {datetime.utcnow().strftime('%d.%m.%Y %H:%M')}\n📊 {size_mb:.1f} MB",
        )
        return True
    except Exception as e:
        logger.error(f"Backup yuborishda xato: {e}")
        return False


async def restore_backup(backup_path: str) -> bool:
    """
    Backupdan ma'lumotlarni tiklash.
    DIQQAT: Bu mavjud ma'lumotlarni o'chirib, backup dagi ma'lumotlarni qo'yadi.
    """
    try:
        # ZIP dan JSON ni ochish
        with zipfile.ZipFile(backup_path, "r") as zf:
            json_filename = zf.namelist()[0]
            with zf.open(json_filename) as f:
                data = json.load(f)

        async with get_session() as session:
            # Mangalar
            if "mangas" in data:
                for item in data["mangas"]:
                    item = _parse_dates(item)
                    manga = Manga(**item)
                    await session.merge(manga)

            if "chapters" in data:
                for item in data["chapters"]:
                    item = _parse_dates(item)
                    chapter = Chapter(**item)
                    await session.merge(chapter)

            if "animes" in data:
                for item in data["animes"]:
                    item = _parse_dates(item)
                    anime = Anime(**item)
                    await session.merge(anime)

            if "episodes" in data:
                for item in data["episodes"]:
                    item = _parse_dates(item)
                    episode = Episode(**item)
                    await session.merge(episode)

            if "users" in data:
                for item in data["users"]:
                    item = _parse_dates(item)
                    user = User(**item)
                    await session.merge(user)

            if "settings" in data:
                for item in data["settings"]:
                    item = _parse_dates(item)
                    setting = BotSettings(**item)
                    await session.merge(setting)

            await session.commit()

        logger.info(f"Backup tiklandi: {backup_path}")
        return True

    except Exception as e:
        logger.error(f"Backup tiklashda xato: {e}")
        return False


def _parse_dates(item: dict) -> dict:
    """ISO format sanalarni datetime ga o'tkazish"""
    date_fields = [
        "created_at", "updated_at", "last_active", "premium_until",
        "available_at", "confirmed_at", "expires_at", "used_at", "added_at"
    ]
    for field in date_fields:
        if field in item and item[field] and isinstance(item[field], str):
            try:
                item[field] = datetime.fromisoformat(item[field])
            except (ValueError, TypeError):
                pass
    return item


def list_backups() -> list:
    """Mavjud backuplar ro'yxati"""
    if not os.path.exists(config.backup.backup_dir):
        return []

    backups = []
    for filename in sorted(os.listdir(config.backup.backup_dir), reverse=True):
        if filename.endswith(".zip"):
            path = os.path.join(config.backup.backup_dir, filename)
            size = os.path.getsize(path)
            mtime = datetime.fromtimestamp(os.path.getmtime(path))
            backups.append({
                "filename": filename,
                "path": path,
                "size": size,
                "created_at": mtime,
            })
    return backups


def cleanup_old_backups(keep_count: int = 10):
    """Eski backuplarni o'chirish, faqat oxirgi N tasini qoldirish"""
    backups = list_backups()
    if len(backups) <= keep_count:
        return

    for backup in backups[keep_count:]:
        try:
            os.remove(backup["path"])
            logger.info(f"Eski backup o'chirildi: {backup['filename']}")
        except Exception as e:
            logger.error(f"Backup o'chirishda xato: {e}")
