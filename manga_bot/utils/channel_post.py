"""
channel_post.py — Kanal ga avtomatik chiroyli post yuborish
"""

import logging
from typing import Optional

from aiogram import Bot
from aiogram.exceptions import TelegramAPIError

from config import config
from database import NotificationDB, UserDB
from utils.helpers import get_status_label, format_number

logger = logging.getLogger(__name__)


async def _get_post_channel_id() -> str:
    """DB dan yoki config dan post kanal ID ni olish"""
    try:
        from database import SettingsDB
        db_channel = await SettingsDB.get("post_channel_id", "")
        if db_channel:
            return db_channel
    except Exception:
        pass
    return config.channel.post_channel_id or ""


async def send_manga_chapter_post(
    bot: Bot,
    manga,
    chapter,
    lang: str = "uz",
) -> bool:
    """
    Yangi manga bobi uchun kanal ga post yuborish.
    Barcha kuzatuvchilarga ham bildirishnoma yuborish.
    """
    channel_id = await _get_post_channel_id()
    if not channel_id:
        logger.warning("POST_CHANNEL_ID sozlanmagan (na DB da, na .env da)")
        return False

    try:
        from locales import uz, ru
        t = uz if lang == "uz" else ru
        from keyboards.inline_kb import get_channel_post_keyboard

        bot_info = await bot.get_me()
        status = get_status_label(manga.status, lang)
        hours = config.premium.early_access_hours

        caption = t.CHANNEL_POST_MANGA.format(
            title=manga.title,
            number=chapter.number,
            status=status,
            total=manga.chapters_count,
            hours=hours,
        )

        kb = get_channel_post_keyboard(
            content_type="manga",
            content_id=manga.id,
            bot_username=bot_info.username,
            lang=lang,
        )

        # Muqova rasmi bilan yoki rasmsiz
        if manga.cover_file_id:
            await bot.send_photo(
                chat_id=channel_id,
                photo=manga.cover_file_id,
                caption=caption,
                reply_markup=kb,
                parse_mode="HTML",
            )
        else:
            await bot.send_message(
                chat_id=channel_id,
                text=caption,
                reply_markup=kb,
                parse_mode="HTML",
            )

        logger.info(f"Kanal post yuborildi: manga={manga.title}, chapter={chapter.number}")

        # Kuzatuvchilarga bildirishnoma yuborish
        await notify_watchers_manga(bot, manga, chapter, lang)

        return True

    except TelegramAPIError as e:
        logger.error(f"Kanal post yuborishda xato: {e}")
        return False


async def send_anime_episode_post(
    bot: Bot,
    anime,
    episode,
    lang: str = "uz",
) -> bool:
    """
    Yangi anime seriyasi uchun kanal ga post yuborish.
    """
    channel_id = await _get_post_channel_id()
    if not channel_id:
        logger.warning("POST_CHANNEL_ID sozlanmagan (na DB da, na .env da)")
        return False

    try:
        from locales import uz, ru
        t = uz if lang == "uz" else ru
        from keyboards.inline_kb import get_channel_post_keyboard

        bot_info = await bot.get_me()
        status = get_status_label(anime.status, lang)
        hours = config.premium.early_access_hours

        caption = t.CHANNEL_POST_ANIME.format(
            title=anime.title,
            number=episode.number,
            status=status,
            total=anime.episodes_count,
            hours=hours,
        )

        kb = get_channel_post_keyboard(
            content_type="anime",
            content_id=anime.id,
            bot_username=bot_info.username,
            lang=lang,
        )

        if anime.cover_file_id:
            await bot.send_photo(
                chat_id=channel_id,
                photo=anime.cover_file_id,
                caption=caption,
                reply_markup=kb,
                parse_mode="HTML",
            )
        else:
            await bot.send_message(
                chat_id=channel_id,
                text=caption,
                reply_markup=kb,
                parse_mode="HTML",
            )

        logger.info(f"Kanal post yuborildi: anime={anime.title}, episode={episode.number}")

        # Kuzatuvchilarga bildirishnoma yuborish
        await notify_watchers_anime(bot, anime, episode, lang)

        return True

    except TelegramAPIError as e:
        logger.error(f"Kanal post yuborishda xato: {e}")
        return False


async def notify_watchers_manga(bot: Bot, manga, chapter, lang: str = "uz"):
    """Manga kuzatuvchilariga bildirishnoma yuborish"""
    watcher_ids = await NotificationDB.get_watchers("manga", manga.id)
    if not watcher_ids:
        return

    hours = config.premium.early_access_hours
    success = 0
    failed = 0

    for user_id in watcher_ids:
        try:
            user = await UserDB.get(user_id)
            if not user or user.is_blocked:
                continue

            user_lang = user.language
            from locales import uz, ru
            t = uz if user_lang == "uz" else ru

            if user.is_premium:
                premium_text = t.NOTIFY_PREMIUM_TEXT
            else:
                premium_text = t.NOTIFY_NORMAL_TEXT.format(hours=hours)

            text = t.NEW_CHAPTER_NOTIFY.format(
                manga_title=manga.title,
                number=chapter.number,
                premium_text=premium_text,
            )

            from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
            from aiogram.utils.keyboard import InlineKeyboardBuilder

            builder = InlineKeyboardBuilder()
            builder.row(
                InlineKeyboardButton(
                    text=t.BTN_NOTIFY_READ,
                    callback_data=f"chapter:read:{chapter.id}"
                ),
                InlineKeyboardButton(
                    text=t.BTN_NOTIFY_UNWATCH,
                    callback_data=f"manga:watch:{manga.id}"
                ),
            )

            await bot.send_message(
                chat_id=user_id,
                text=text,
                reply_markup=builder.as_markup(),
                parse_mode="HTML",
            )
            success += 1

        except TelegramAPIError as e:
            if "blocked" in str(e).lower() or "deactivated" in str(e).lower():
                await UserDB.block(user_id)
            failed += 1
        except Exception as e:
            logger.error(f"Bildirishnoma yuborishda xato user_id={user_id}: {e}")
            failed += 1

    logger.info(f"Manga bildirishnoma: success={success}, failed={failed}")


async def notify_watchers_anime(bot: Bot, anime, episode, lang: str = "uz"):
    """Anime kuzatuvchilariga bildirishnoma yuborish"""
    watcher_ids = await NotificationDB.get_watchers("anime", anime.id)
    if not watcher_ids:
        return

    hours = config.premium.early_access_hours
    success = 0
    failed = 0

    for user_id in watcher_ids:
        try:
            user = await UserDB.get(user_id)
            if not user or user.is_blocked:
                continue

            user_lang = user.language
            from locales import uz, ru
            t = uz if user_lang == "uz" else ru

            if user.is_premium:
                premium_text = t.NOTIFY_PREMIUM_TEXT
            else:
                premium_text = t.NOTIFY_NORMAL_TEXT.format(hours=hours)

            text = t.NEW_EPISODE_NOTIFY.format(
                anime_title=anime.title,
                number=episode.number,
                premium_text=premium_text,
            )

            from aiogram.types import InlineKeyboardButton
            from aiogram.utils.keyboard import InlineKeyboardBuilder

            builder = InlineKeyboardBuilder()
            builder.row(
                InlineKeyboardButton(
                    text=t.BTN_NOTIFY_READ,
                    callback_data=f"episode:watch:{episode.id}"
                ),
                InlineKeyboardButton(
                    text=t.BTN_NOTIFY_UNWATCH,
                    callback_data=f"anime:watch:{anime.id}"
                ),
            )

            await bot.send_message(
                chat_id=user_id,
                text=text,
                reply_markup=builder.as_markup(),
                parse_mode="HTML",
            )
            success += 1

        except TelegramAPIError as e:
            if "blocked" in str(e).lower() or "deactivated" in str(e).lower():
                await UserDB.block(user_id)
            failed += 1
        except Exception as e:
            logger.error(f"Bildirishnoma yuborishda xato user_id={user_id}: {e}")
            failed += 1

    logger.info(f"Anime bildirishnoma: success={success}, failed={failed}")


async def notify_premium_expiry(bot: Bot):
    """
    Premium muddati tugayotgan foydalanuvchilarga eslatma yuborish.
    Scheduler tomonidan chaqiriladi.
    """
    from database import get_session, User, select, and_
    from datetime import timedelta
    from datetime import datetime

    now = datetime.utcnow()
    reminder_days = config.premium.reminder_days

    for days in reminder_days:
        target_date_start = now + timedelta(days=days)
        target_date_end = target_date_start + timedelta(hours=1)

        async with get_session() as session:
            result = await session.execute(
                select(User).where(
                    and_(
                        User.is_premium == True,
                        User.premium_until >= target_date_start,
                        User.premium_until < target_date_end,
                        User.is_blocked == False,
                    )
                )
            )
            users = result.scalars().all()

        for user in users:
            try:
                from locales import uz, ru
                t = uz if user.language == "uz" else ru

                text = t.PREMIUM_EXPIRY_REMINDER.format(
                    days=days,
                    date=user.premium_until.strftime("%d.%m.%Y"),
                )
                await bot.send_message(
                    chat_id=user.id,
                    text=text,
                    parse_mode="HTML",
                )
            except Exception as e:
                logger.error(f"Premium eslatma yuborishda xato user_id={user.id}: {e}")
