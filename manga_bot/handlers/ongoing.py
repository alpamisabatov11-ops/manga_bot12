"""
ongoing.py — Ongoing (davom etayotgan) manga/anime handlerlari
"""

import logging
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery

from database import MangaDB, AnimeDB, NotificationDB
from keyboards.inline_kb import get_ongoing_choose_keyboard, get_ongoing_keyboard
from config import config, ContentStatus

logger = logging.getLogger(__name__)
router = Router(name="ongoing")


@router.message(F.text.in_(["⏳ Ongoing", "⏳ Онгоинг"]))
async def ongoing_choose_text(message: Message, t, lang: str):
    kb = get_ongoing_choose_keyboard(lang)
    await message.answer(t.ONGOING_CHOOSE, reply_markup=kb)


@router.callback_query(F.data == "ongoing:choose")
async def ongoing_choose_callback(callback: CallbackQuery, t, lang: str):
    kb = get_ongoing_choose_keyboard(lang)
    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer(t.ONGOING_CHOOSE, reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data.startswith("ongoing:manga:"))
async def ongoing_manga_callback(callback: CallbackQuery, t, lang: str):
    page = int(callback.data.split(":")[2])
    await show_ongoing(callback, "manga", page, t, lang)
    await callback.answer()


@router.callback_query(F.data.startswith("ongoing:anime:"))
async def ongoing_anime_callback(callback: CallbackQuery, t, lang: str):
    page = int(callback.data.split(":")[2])
    await show_ongoing(callback, "anime", page, t, lang)
    await callback.answer()


async def show_ongoing(event, content_type: str, page: int, t, lang: str):
    if content_type == "manga":
        items, total = await MangaDB.get_list(status=ContentStatus.ONGOING, page=page)
    else:
        items, total = await AnimeDB.get_list(status=ContentStatus.ONGOING, page=page)

    if total == 0:
        text = t.ONGOING_EMPTY
        try:
            await event.message.delete()
        except Exception:
            pass
        await event.message.answer(text)
        return

    total_pages = max(1, -(-total // config.page_size))
    template = t.ONGOING_MANGA if content_type == "manga" else t.ONGOING_ANIME
    text = template.format(total=total, page=page, total_pages=total_pages)

    kb = get_ongoing_keyboard(items, content_type, page, total, lang)

    try:
        await event.message.delete()
    except Exception:
        pass
    await event.message.answer(text, reply_markup=kb)


@router.callback_query(F.data.startswith("ongoing:watch_all:"))
async def ongoing_watch_all_callback(callback: CallbackQuery, db_user, t, lang: str):
    content_type = callback.data.split(":")[2]

    if content_type == "manga":
        items, _ = await MangaDB.get_list(status=ContentStatus.ONGOING, page=1, page_size=1000)
    else:
        items, _ = await AnimeDB.get_list(status=ContentStatus.ONGOING, page=1, page_size=1000)

    for item in items:
        is_watching = await NotificationDB.is_watching(db_user.id, content_type, item.id)
        if not is_watching:
            await NotificationDB.toggle(db_user.id, content_type, item.id)

    await callback.answer(t.WATCH_ALL_SUCCESS, show_alert=True)
