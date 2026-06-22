"""
random_content.py — Tasodifiy manga/anime handlerlari
"""

import logging
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery

from database import MangaDB, AnimeDB, FavoriteDB, NotificationDB
from keyboards.inline_kb import get_random_choose_keyboard, get_random_result_keyboard
from utils.helpers import build_manga_caption, build_anime_caption

logger = logging.getLogger(__name__)
router = Router(name="random_content")


@router.message(F.text.in_(["🎲 Tasodifiy", "🎲 Случайное"]))
async def random_main_text(message: Message, t, lang: str):
    kb = get_random_choose_keyboard(lang)
    await message.answer(t.RANDOM_CHOOSE, reply_markup=kb)


@router.message(F.text.in_(["🎲 Tasodifiy Manga", "🎲 Tasodifiy Anime"]))
async def random_legacy_text(message: Message, t, lang: str):
    """Eski versiyadagi to'g'ridan-to'g'ri tugmalar uchun (agar mavjud bo'lsa)"""
    content_type = "manga" if "Manga" in message.text else "anime"
    await show_random(message, content_type, t, lang)


@router.callback_query(F.data == "random:choose")
async def random_choose_callback(callback: CallbackQuery, t, lang: str):
    kb = get_random_choose_keyboard(lang)
    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer(t.RANDOM_CHOOSE, reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data == "random:manga")
async def random_manga_callback(callback: CallbackQuery, t, lang: str):
    await show_random(callback, "manga", t, lang)
    await callback.answer()


@router.callback_query(F.data == "random:anime")
async def random_anime_callback(callback: CallbackQuery, t, lang: str):
    await show_random(callback, "anime", t, lang)
    await callback.answer()


async def show_random(event, content_type: str, t, lang: str):
    if content_type == "manga":
        item = await MangaDB.get_random()
    else:
        item = await AnimeDB.get_random()

    if not item:
        text = t.RANDOM_EMPTY
        if isinstance(event, Message):
            await event.answer(text)
        else:
            await event.message.answer(text)
        return

    if content_type == "manga":
        caption = t.RANDOM_MANGA + "\n\n" + build_manga_caption(item, lang=lang)
    else:
        caption = t.RANDOM_ANIME + "\n\n" + build_anime_caption(item, lang=lang)

    kb = get_random_result_keyboard(content_type, item.id, lang)

    if isinstance(event, CallbackQuery):
        try:
            await event.message.delete()
        except Exception:
            pass
        target = event.message
    else:
        target = event

    if item.cover_file_id:
        await target.answer_photo(item.cover_file_id, caption=caption, reply_markup=kb)
    else:
        await target.answer(caption, reply_markup=kb)
