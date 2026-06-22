"""
favorites.py — Sevimlilar handlerlari
"""

import logging
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery

from database import FavoriteDB, MangaDB, AnimeDB, NotificationDB
from keyboards.inline_kb import get_favorites_keyboard, get_confirm_keyboard
from utils.helpers import get_status_label
from config import config

logger = logging.getLogger(__name__)
router = Router(name="favorites")


@router.message(F.text.in_(["❤️ Sevimlilar", "❤️ Избранное"]))
async def favorites_list_text(message: Message, db_user, t, lang: str):
    await show_favorites(message, db_user.id, "all", 1, t, lang)


@router.callback_query(F.data.startswith("favorites:list:"))
async def favorites_list_callback(callback: CallbackQuery, db_user, t, lang: str):
    parts = callback.data.split(":")
    filter_type = parts[2]
    page = int(parts[3])
    await show_favorites(callback, db_user.id, filter_type, page, t, lang)
    await callback.answer()


async def show_favorites(event, user_id: int, filter_type: str, page: int, t, lang: str):
    content_type = None if filter_type == "all" else filter_type
    favorites, total = await FavoriteDB.get_list(user_id, content_type, page=page)

    if total == 0:
        text = t.FAVORITES_EMPTY
        if isinstance(event, Message):
            await event.answer(text)
        else:
            try:
                await event.message.delete()
            except Exception:
                pass
            await event.message.answer(text)
        return

    # Har bir sevimli uchun haqiqiy manga/anime obyektini olish (nomini ko'rsatish uchun)
    favorites_with_content = []
    for fav in favorites:
        if fav.content_type == "manga":
            content = await MangaDB.get(fav.content_id)
        else:
            content = await AnimeDB.get(fav.content_id)
        if content:
            favorites_with_content.append((fav, content))

    total_pages = max(1, -(-total // config.page_size))
    text = t.FAVORITES_LIST.format(total=total, page=page, total_pages=total_pages)
    kb = get_favorites_keyboard(favorites_with_content, page, total, filter_type, lang)

    if isinstance(event, Message):
        await event.answer(text, reply_markup=kb)
    else:
        try:
            await event.message.delete()
        except Exception:
            pass
        await event.message.answer(text, reply_markup=kb)


@router.callback_query(F.data == "favorites:clear:confirm")
async def favorites_clear_confirm(callback: CallbackQuery, t):
    kb = get_confirm_keyboard("favorites:clear:do", "favorites:list:all:1")
    await callback.message.edit_text(t.FAVORITES_CLEAR_CONFIRM, reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data == "favorites:clear:do")
async def favorites_clear_do(callback: CallbackQuery, db_user, t, lang: str):
    await FavoriteDB.clear_all(db_user.id)
    await callback.message.edit_text(t.FAVORITES_CLEARED)
    await callback.answer()
