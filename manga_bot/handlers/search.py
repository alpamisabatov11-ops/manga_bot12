"""
search.py — Qidiruv handlerlari
"""

import logging
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.filters import StateFilter

from database import MangaDB, AnimeDB
from keyboards.inline_kb import get_search_results_keyboard
from keyboards.main_kb import get_cancel_keyboard
from config import config

logger = logging.getLogger(__name__)
router = Router(name="search")


@router.message(F.text.in_(["🔍 Izlash", "🔍 Поиск"]))
async def search_start(message: Message, t, state: FSMContext):
    await state.set_state("search:waiting")
    text = t.SEARCH_PROMPT.format(min_length=config.min_search_length)
    await message.answer(text, reply_markup=get_cancel_keyboard())


@router.callback_query(F.data == "search:again")
async def search_again_callback(callback: CallbackQuery, t, state: FSMContext):
    await state.set_state("search:waiting")
    text = t.SEARCH_PROMPT.format(min_length=config.min_search_length)
    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer(text, reply_markup=get_cancel_keyboard())
    await callback.answer()


@router.message(StateFilter("search:waiting"), F.text.in_(["❌ Bekor qilish", "❌ Отмена"]))
async def search_cancel(message: Message, t, lang: str, is_admin: bool, state: FSMContext):
    from keyboards.main_kb import get_main_keyboard, get_admin_main_keyboard
    await state.clear()
    kb = get_admin_main_keyboard(lang) if is_admin else get_main_keyboard(lang)
    await message.answer(t.MAIN_MENU, reply_markup=kb)


@router.message(StateFilter("search:waiting"))
async def search_query(message: Message, t, lang: str, is_admin: bool, state: FSMContext):
    from keyboards.main_kb import get_main_keyboard, get_admin_main_keyboard

    query = message.text.strip()

    if len(query) < config.min_search_length:
        await message.answer(t.SEARCH_TOO_SHORT.format(min_length=config.min_search_length))
        return

    await state.clear()
    main_kb = get_admin_main_keyboard(lang) if is_admin else get_main_keyboard(lang)

    manga_results, manga_total = await MangaDB.search(query, page=1)
    anime_results, anime_total = await AnimeDB.search(query, page=1)

    total = manga_total + anime_total

    if total == 0:
        text = t.SEARCH_EMPTY.format(query=query)
        await message.answer(text, reply_markup=main_kb)
        return

    text = t.SEARCH_RESULTS.format(query=query, total=total)
    kb = get_search_results_keyboard(manga_results, anime_results, lang)

    await message.answer(text, reply_markup=kb)


@router.inline_query()
async def inline_search(inline_query):
    """Inline qidiruv: @botname so'rov"""
    from aiogram.types import InlineQueryResultArticle, InputTextMessageContent

    query = inline_query.query.strip()
    if len(query) < config.min_search_length:
        await inline_query.answer([], cache_time=10)
        return

    manga_results, _ = await MangaDB.search(query, page=1)
    anime_results, _ = await AnimeDB.search(query, page=1)

    results = []
    for manga in manga_results[:10]:
        results.append(
            InlineQueryResultArticle(
                id=f"manga_{manga.id}",
                title=f"📖 {manga.title}",
                description=f"⭐{manga.rating} | {manga.chapters_count}-bob | {manga.status}",
                input_message_content=InputTextMessageContent(
                    message_text=f"📖 <b>{manga.title}</b>\n\nKo'rish: /start manga_{manga.id}",
                    parse_mode="HTML",
                ),
            )
        )

    for anime in anime_results[:10]:
        results.append(
            InlineQueryResultArticle(
                id=f"anime_{anime.id}",
                title=f"🎌 {anime.title}",
                description=f"⭐{anime.rating} | {anime.episodes_count}-seriya | {anime.status}",
                input_message_content=InputTextMessageContent(
                    message_text=f"🎌 <b>{anime.title}</b>\n\nKo'rish: /start anime_{anime.id}",
                    parse_mode="HTML",
                ),
            )
        )

    await inline_query.answer(results[:50], cache_time=30)
