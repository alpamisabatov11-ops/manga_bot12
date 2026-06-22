"""
history.py — O'qish/ko'rish tarixi va "Davom ettirish" handlerlari
"""

import logging
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery

from database import HistoryDB, MangaDB, AnimeDB, ChapterDB, EpisodeDB
from keyboards.inline_kb import get_continue_keyboard, get_continue_detail_keyboard, get_confirm_keyboard
from config import config

logger = logging.getLogger(__name__)
router = Router(name="history")


@router.message(F.text.in_(["🔄 Davom ettirish", "🔄 Продолжить"]))
async def continue_list_text(message: Message, db_user, t, lang: str):
    await show_continue_list(message, db_user.id, 1, t, lang)


@router.message(F.text.in_(["📖 Tarix", "📖 История"]))
async def history_list_text(message: Message, db_user, t, lang: str):
    await show_continue_list(message, db_user.id, 1, t, lang)


@router.callback_query(F.data.startswith("continue:list:"))
async def continue_list_callback(callback: CallbackQuery, db_user, t, lang: str):
    page = int(callback.data.split(":")[2])
    await show_continue_list(callback, db_user.id, page, t, lang)
    await callback.answer()


async def show_continue_list(event, user_id: int, page: int, t, lang: str):
    items, total = await HistoryDB.get_list(user_id, page=page)

    if total == 0:
        text = t.CONTINUE_EMPTY
        if isinstance(event, Message):
            await event.answer(text)
        else:
            try:
                await event.message.delete()
            except Exception:
                pass
            await event.message.answer(text)
        return

    total_pages = max(1, -(-total // config.page_size))
    text = t.CONTINUE_LIST.format(page=page, total_pages=total_pages)
    kb = get_continue_keyboard(items, page, total, lang)

    if isinstance(event, Message):
        await event.answer(text, reply_markup=kb)
    else:
        try:
            await event.message.delete()
        except Exception:
            pass
        await event.message.answer(text, reply_markup=kb)


@router.callback_query(F.data.startswith("continue:select:"))
async def continue_select_callback(callback: CallbackQuery, db_user, t, lang: str):
    parts = callback.data.split(":")
    content_type = parts[2]
    content_id = int(parts[3])

    history_item = await HistoryDB.get_last(db_user.id, content_type, content_id)
    if not history_item:
        await callback.answer(t.ERROR_NOT_FOUND, show_alert=True)
        return

    if content_type == "manga":
        content = await MangaDB.get(content_id)
    else:
        content = await AnimeDB.get(content_id)

    if not content:
        await callback.answer(t.ERROR_NOT_FOUND, show_alert=True)
        return

    text = t.CONTINUE_DETAIL.format(
        title=content.title,
        item_number=history_item.last_item_number,
        item_type="bob" if content_type == "manga" else "seriya",
    )
    kb = get_continue_detail_keyboard(content_type, content_id, history_item.last_item_number, lang)

    await callback.message.edit_text(text, reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data.startswith("continue:go:"))
async def continue_go_callback(callback: CallbackQuery, db_user, t, lang: str, is_admin: bool):
    parts = callback.data.split(":")
    content_type = parts[2]
    content_id = int(parts[3])
    number = int(parts[4])

    try:
        await callback.message.delete()
    except Exception:
        pass

    if content_type == "manga":
        from handlers.manga import send_chapter
        chapter = await ChapterDB.get_by_number(content_id, number)
        if chapter:
            await send_chapter(callback, chapter.id, db_user, t, lang, is_admin)
    else:
        from handlers.anime import send_episode
        episode = await EpisodeDB.get_by_number(content_id, number)
        if episode:
            await send_episode(callback, episode.id, db_user, t, lang, is_admin)

    await callback.answer()


@router.callback_query(F.data == "history:clear:confirm")
async def history_clear_confirm(callback: CallbackQuery, t):
    kb = get_confirm_keyboard("history:clear:do", "continue:list:1")
    await callback.message.edit_text(t.HISTORY_CLEAR_CONFIRM, reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data == "history:clear:do")
async def history_clear_do(callback: CallbackQuery, db_user, t):
    await HistoryDB.clear(db_user.id)
    await callback.message.edit_text(t.HISTORY_CLEARED)
    await callback.answer()
