"""
manga.py — Manga bilan bog'liq barcha handlerlar
"""

import logging
from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.filters import StateFilter

from database import (
    MangaDB, ChapterDB, FavoriteDB, NotificationDB, HistoryDB, UserDB
)
from keyboards.inline_kb import (
    get_manga_list_keyboard, get_manga_detail_keyboard, get_chapters_keyboard,
    get_chapter_read_keyboard, get_chapter_start_keyboard, get_rating_keyboard,
    get_confirm_keyboard
)
from utils.helpers import build_manga_caption, get_status_label, format_number, send_or_edit

logger = logging.getLogger(__name__)
router = Router(name="manga")


# ==============================
# MANGA RO'YXATI
# ==============================

@router.message(F.text.in_(["📚 Mangalar", "📚 Манга"]))
async def manga_list_text(message: Message, t, lang: str):
    await show_manga_list(message, 1, t, lang)


@router.callback_query(F.data.startswith("manga:list:"))
async def manga_list_callback(callback: CallbackQuery, t, lang: str):
    page = int(callback.data.split(":")[2])
    await show_manga_list(callback, page, t, lang)
    await callback.answer()


async def show_manga_list(event, page: int, t, lang: str):
    mangas, total = await MangaDB.get_list(page=page)

    if not mangas:
        text = t.MANGA_LIST_EMPTY
        await send_or_edit(event, text)
        return

    from config import config
    total_pages = max(1, -(-total // config.page_size))
    text = t.MANGA_LIST.format(total=total, page=page, total_pages=total_pages)
    kb = get_manga_list_keyboard(mangas, page, total, "manga", lang)

    await send_or_edit(event, text, reply_markup=kb)


# ==============================
# MANGA DETAIL
# ==============================

@router.callback_query(F.data.startswith("manga:detail:"))
async def manga_detail_callback(callback: CallbackQuery, db_user, t, lang: str):
    parts = callback.data.split(":")
    manga_id = int(parts[2])

    manga = await MangaDB.get(manga_id)
    if not manga:
        await callback.answer(t.ERROR_NOT_FOUND, show_alert=True)
        return

    await MangaDB.increment_views(manga_id)

    is_favorite = await FavoriteDB.is_favorite(db_user.id, "manga", manga_id)
    is_watching = await NotificationDB.is_watching(db_user.id, "manga", manga_id)

    caption = build_manga_caption(manga, lang=lang)
    kb = get_manga_detail_keyboard(manga_id, is_favorite, is_watching, lang)

    try:
        await callback.message.delete()
    except Exception:
        pass

    if manga.cover_file_id:
        await callback.message.answer_photo(
            manga.cover_file_id, caption=caption,
            reply_markup=kb, parse_mode="HTML"
        )
    else:
        await callback.message.answer(caption, reply_markup=kb, parse_mode="HTML")

    await callback.answer()


@router.callback_query(F.data.startswith("manga:favorite:"))
async def manga_toggle_favorite(callback: CallbackQuery, db_user, t, lang: str):
    manga_id = int(callback.data.split(":")[2])
    added = await FavoriteDB.toggle(db_user.id, "manga", manga_id)

    text = t.MANGA_FAVORITE_ADDED if added else t.MANGA_FAVORITE_REMOVED
    await callback.answer(text, show_alert=False)

    # Tugmani yangilash
    is_favorite = added
    is_watching = await NotificationDB.is_watching(db_user.id, "manga", manga_id)
    kb = get_manga_detail_keyboard(manga_id, is_favorite, is_watching, lang)
    try:
        await callback.message.edit_reply_markup(reply_markup=kb)
    except Exception:
        pass


@router.callback_query(F.data.startswith("manga:watch:"))
async def manga_toggle_watch(callback: CallbackQuery, db_user, t, lang: str):
    manga_id = int(callback.data.split(":")[2])
    added = await NotificationDB.toggle(db_user.id, "manga", manga_id)

    text = t.MANGA_WATCH_ADDED if added else t.MANGA_WATCH_REMOVED
    await callback.answer(text, show_alert=True)

    is_favorite = await FavoriteDB.is_favorite(db_user.id, "manga", manga_id)
    is_watching = added
    kb = get_manga_detail_keyboard(manga_id, is_favorite, is_watching, lang)
    try:
        await callback.message.edit_reply_markup(reply_markup=kb)
    except Exception:
        pass


# ==============================
# BOBLAR RO'YXATI
# ==============================

@router.callback_query(F.data.startswith("manga:chapters:"))
async def manga_chapters_callback(callback: CallbackQuery, db_user, t, lang: str):
    parts = callback.data.split(":")
    manga_id = int(parts[2])
    page = int(parts[3])

    manga = await MangaDB.get(manga_id)
    if not manga:
        await callback.answer(t.ERROR_NOT_FOUND, show_alert=True)
        return

    chapters, total = await ChapterDB.get_list(manga_id, page=page, user_is_premium=db_user.is_premium)

    if not chapters and page == 1:
        text = t.MANGA_CHAPTERS_EMPTY
        await callback.message.edit_caption(caption=text) if callback.message.caption else await callback.message.edit_text(text)
        await callback.answer()
        return

    from config import config
    total_pages = max(1, -(-total // config.page_size))
    text = t.MANGA_CHAPTERS.format(title=manga.title, total=total, page=page, total_pages=total_pages)
    kb = get_chapters_keyboard(manga_id, chapters, page, total, lang)

    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer(text, reply_markup=kb)
    await callback.answer()


# ==============================
# BOB O'QISH
# ==============================

@router.callback_query(F.data.startswith("chapter:read:"))
async def chapter_read_callback(callback: CallbackQuery, db_user, t, lang: str, is_admin: bool):
    chapter_id = int(callback.data.split(":")[2])
    await send_chapter(callback, chapter_id, db_user, t, lang, is_admin)
    await callback.answer()


@router.callback_query(F.data.startswith("chapter:prev:"))
async def chapter_prev_callback(callback: CallbackQuery, db_user, t, lang: str, is_admin: bool):
    chapter_id = int(callback.data.split(":")[2])
    chapter = await ChapterDB.get(chapter_id)
    if not chapter:
        await callback.answer(t.ERROR_NOT_FOUND, show_alert=True)
        return

    prev_ch, _ = await ChapterDB.get_prev_next(chapter.manga_id, chapter.number, db_user.is_premium)
    if not prev_ch:
        await callback.answer(t.NO_PREV_CHAPTER, show_alert=True)
        return

    await send_chapter(callback, prev_ch.id, db_user, t, lang, is_admin, edit=True)
    await callback.answer()


@router.callback_query(F.data.startswith("chapter:next:"))
async def chapter_next_callback(callback: CallbackQuery, db_user, t, lang: str, is_admin: bool):
    chapter_id = int(callback.data.split(":")[2])
    chapter = await ChapterDB.get(chapter_id)
    if not chapter:
        await callback.answer(t.ERROR_NOT_FOUND, show_alert=True)
        return

    _, next_ch = await ChapterDB.get_prev_next(chapter.manga_id, chapter.number, db_user.is_premium)
    if not next_ch:
        await callback.answer(t.NO_NEXT_CHAPTER, show_alert=True)
        return

    await send_chapter(callback, next_ch.id, db_user, t, lang, is_admin, edit=True)
    await callback.answer()


async def send_chapter(event, chapter_id: int, db_user, t, lang: str, is_admin: bool, edit: bool = False):
    """Bobni yuborish (PDF fayl + tugmalar)"""
    from datetime import datetime
    from config import config

    chapter = await ChapterDB.get(chapter_id)
    if not chapter:
        return

    manga = await MangaDB.get(chapter.manga_id)
    if not manga:
        return

    # Premium tekshirish
    now = datetime.utcnow()
    if chapter.is_premium and not db_user.is_premium:
        await event.answer(t.ERROR_PREMIUM_REQUIRED, show_alert=True) if isinstance(event, CallbackQuery) else await event.answer(t.ERROR_PREMIUM_REQUIRED)
        return

    if not db_user.is_premium and chapter.available_at > now:
        hours = config.premium.early_access_hours
        text = t.CONTENT_NOT_AVAILABLE_YET.format(hours=hours)
        if isinstance(event, CallbackQuery):
            await event.answer(text, show_alert=True)
        else:
            await event.answer(text)
        return

    await ChapterDB.increment_views(chapter_id)

    # Tarixni yangilash
    await HistoryDB.update(
        user_id=db_user.id,
        content_type="manga",
        content_id=manga.id,
        content_title=manga.title,
        last_item_number=chapter.number,
        last_item_id=chapter.id,
    )

    # Like holatini tekshirish
    from database import get_session, Like, select, and_
    async with get_session() as session:
        result = await session.execute(
            select(Like).where(
                and_(Like.user_id == db_user.id, Like.content_type == "chapter", Like.content_id == chapter_id)
            )
        )
        is_liked = result.scalar_one_or_none() is not None

    from database import CommentDB
    _, comments_count = await CommentDB.get_list("chapter", chapter_id, page=1)

    prev_ch, next_ch = await ChapterDB.get_prev_next(manga.id, chapter.number, db_user.is_premium)

    kb = get_chapter_read_keyboard(
        chapter_id=chapter_id,
        manga_id=manga.id,
        likes=chapter.likes,
        comments_count=comments_count,
        is_liked=is_liked,
        has_prev=prev_ch is not None,
        has_next=next_ch is not None,
        is_admin=is_admin,
        lang=lang,
    )

    title_part = f" — {chapter.title}" if chapter.title else ""
    caption = t.CHAPTER_SENT.format(manga_title=manga.title, number=chapter.number, likes=chapter.likes) + title_part

    chat_id = event.from_user.id if isinstance(event, CallbackQuery) else event.chat.id

    # Avval eski xabarni o'chirish (agar callback)
    if isinstance(event, CallbackQuery) and edit:
        try:
            await event.message.delete()
        except Exception:
            pass

    # Avval tugmalar bilan matn yuborish
    await callback_or_message_bot(event).send_message(
        chat_id=chat_id,
        text=caption,
        reply_markup=kb,
        parse_mode="HTML",
    )

    # Keyin PDF faylni captionsiz yuborish (eng pastda)
    await callback_or_message_bot(event).send_document(
        chat_id=chat_id,
        document=chapter.file_id,
    )


def callback_or_message_bot(event):
    if isinstance(event, CallbackQuery):
        return event.bot
    return event.bot


@router.callback_query(F.data.startswith("chapter:like:"))
async def chapter_like_callback(callback: CallbackQuery, db_user, t, lang: str):
    chapter_id = int(callback.data.split(":")[2])
    liked, total = await ChapterDB.toggle_like(chapter_id, db_user.id)

    chapter = await ChapterDB.get(chapter_id)
    manga = await MangaDB.get(chapter.manga_id)
    from database import CommentDB
    _, comments_count = await CommentDB.get_list("chapter", chapter_id, page=1)
    prev_ch, next_ch = await ChapterDB.get_prev_next(manga.id, chapter.number, db_user.is_premium)

    kb = get_chapter_read_keyboard(
        chapter_id=chapter_id, manga_id=manga.id, likes=total, comments_count=comments_count,
        is_liked=liked, has_prev=prev_ch is not None, has_next=next_ch is not None, lang=lang,
    )

    try:
        await callback.message.edit_reply_markup(reply_markup=kb)
    except Exception:
        pass
    await callback.answer("❤️" if liked else "💔")


# ==============================
# BOB BOSHLASH (Tasodifiy/Davom)
# ==============================

@router.callback_query(F.data.startswith("manga:read_from:"))
async def manga_read_from_callback(callback: CallbackQuery, db_user, t, lang: str, is_admin: bool):
    parts = callback.data.split(":")
    manga_id = int(parts[2])
    number = int(parts[3])

    chapter = await ChapterDB.get_by_number(manga_id, number)
    if not chapter:
        await callback.answer(t.ERROR_NOT_FOUND, show_alert=True)
        return

    await send_chapter(callback, chapter.id, db_user, t, lang, is_admin)
    await callback.answer()


@router.callback_query(F.data.startswith("manga:select_chapter:"))
async def manga_select_chapter_start(callback: CallbackQuery, t, state: FSMContext):
    manga_id = int(callback.data.split(":")[2])
    max_num = await ChapterDB.get_max_number(manga_id)

    await state.update_data(select_chapter_manga_id=manga_id, select_chapter_max=max_num)
    await state.set_state("manga:select_chapter_number")

    text = t.ENTER_CHAPTER_NUMBER.format(max=max_num)
    await callback.message.edit_text(text)
    await callback.answer()


@router.message(StateFilter("manga:select_chapter_number"))
async def manga_select_chapter_number(message: Message, db_user, t, lang: str, is_admin: bool, state: FSMContext):
    data = await state.get_data()
    manga_id = data.get("select_chapter_manga_id")
    max_num = data.get("select_chapter_max", 0)

    if not message.text.isdigit():
        await message.answer(t.CHAPTER_NUMBER_INVALID.format(max=max_num))
        return

    number = int(message.text)
    if number < 1 or number > max_num:
        await message.answer(t.CHAPTER_NUMBER_INVALID.format(max=max_num))
        return

    await state.clear()
    chapter = await ChapterDB.get_by_number(manga_id, number)
    if not chapter:
        await message.answer(t.ERROR_NOT_FOUND)
        return

    await send_chapter(message, chapter.id, db_user, t, lang, is_admin)


# ==============================
# REYTING
# ==============================

@router.callback_query(F.data.startswith("rate:manga_chapter:"))
async def rate_manga_chapter_start(callback: CallbackQuery, t):
    """Bob ichidan mangaga baho berish (chapter_id orqali manga_id topiladi)"""
    chapter_id = int(callback.data.split(":")[2])
    chapter = await ChapterDB.get(chapter_id)
    if not chapter:
        await callback.answer(t.ERROR_NOT_FOUND, show_alert=True)
        return

    manga = await MangaDB.get(chapter.manga_id)
    if not manga:
        await callback.answer(t.ERROR_NOT_FOUND, show_alert=True)
        return

    text = t.RATE_TITLE.format(title=manga.title)
    kb = get_rating_keyboard("manga", manga.id)
    await callback.message.answer(text, reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data.startswith("rate:manga:"))
async def rate_manga_start(callback: CallbackQuery, t):
    manga_id = int(callback.data.split(":")[2])
    manga = await MangaDB.get(manga_id)
    if not manga:
        await callback.answer(t.ERROR_NOT_FOUND, show_alert=True)
        return

    text = t.RATE_TITLE.format(title=manga.title)
    kb = get_rating_keyboard("manga", manga_id)
    await callback.message.answer(text, reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data.startswith("rating:manga:"))
async def rating_manga_submit(callback: CallbackQuery, db_user, t):
    parts = callback.data.split(":")
    manga_id = int(parts[2])
    score = int(parts[3])

    await MangaDB.add_rating(manga_id, db_user.id, score)

    text = t.RATE_SUCCESS.format(score=score)
    await callback.message.edit_text(text)
    await callback.answer()


@router.callback_query(F.data == "rating:cancel")
async def rating_cancel(callback: CallbackQuery):
    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.answer()
