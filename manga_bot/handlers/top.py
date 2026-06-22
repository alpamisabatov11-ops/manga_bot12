"""
top.py — TOP manga/anime handlerlari
"""

import logging
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery

from database import MangaDB, AnimeDB
from keyboards.inline_kb import get_top_choose_keyboard, get_top_keyboard
from config import config

logger = logging.getLogger(__name__)
router = Router(name="top")

PERIOD_LABELS = {
    "uz": {"today": "Bugun", "week": "Bu hafta", "month": "Bu oy", "all": "Hammavaqt"},
    "ru": {"today": "Сегодня", "week": "Эта неделя", "month": "Этот месяц", "all": "Всё время"},
}


@router.message(F.text.in_(["🔥 TOP", "🔥 ТОП"]))
async def top_choose_text(message: Message, t, lang: str):
    kb = get_top_choose_keyboard(lang)
    await message.answer(t.TOP_CHOOSE, reply_markup=kb)


@router.callback_query(F.data == "top:choose")
async def top_choose_callback(callback: CallbackQuery, t, lang: str):
    kb = get_top_choose_keyboard(lang)
    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer(t.TOP_CHOOSE, reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data.startswith("top:manga:"))
async def top_manga_callback(callback: CallbackQuery, t, lang: str):
    parts = callback.data.split(":")
    period = parts[2]
    page = int(parts[3])
    await show_top(callback, "manga", period, page, t, lang)
    await callback.answer()


@router.callback_query(F.data.startswith("top:anime:"))
async def top_anime_callback(callback: CallbackQuery, t, lang: str):
    parts = callback.data.split(":")
    period = parts[2]
    page = int(parts[3])
    await show_top(callback, "anime", period, page, t, lang)
    await callback.answer()


async def show_top(event, content_type: str, period: str, page: int, t, lang: str):
    if content_type == "manga":
        items, total = await MangaDB.get_top(period=period, page=page)
    else:
        items, total = await AnimeDB.get_top(period=period, page=page)

    period_label = PERIOD_LABELS.get(lang, PERIOD_LABELS["uz"]).get(period, period)

    if total == 0:
        text = t.TOP_EMPTY
        try:
            await event.message.delete()
        except Exception:
            pass
        await event.message.answer(text)
        return

    total_pages = max(1, -(-total // config.page_size))
    template = t.TOP_MANGA if content_type == "manga" else t.TOP_ANIME
    text = template.format(period=period_label, page=page, total_pages=total_pages)

    kb = get_top_keyboard(items, content_type, period, page, total, lang)

    try:
        await event.message.delete()
    except Exception:
        pass
    await event.message.answer(text, reply_markup=kb)
