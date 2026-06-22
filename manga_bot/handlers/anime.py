"""
anime.py — Anime bilan bog'liq barcha handlerlar
"""

import logging
from datetime import datetime
from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from database import (
    AnimeDB, EpisodeDB, FavoriteDB, NotificationDB, HistoryDB, CommentDB,
    get_session, Like, select, and_
)
from keyboards.inline_kb import (
    get_anime_list_keyboard, get_anime_detail_keyboard, get_episodes_keyboard,
    get_episode_watch_keyboard, get_rating_keyboard
)
from utils.helpers import build_anime_caption, send_or_edit
from config import config

logger = logging.getLogger(__name__)
router = Router(name="anime")


# ==============================
# ANIME RO'YXATI
# ==============================

@router.message(F.text.in_(["🎌 Animalar", "🎌 Аниме"]))
async def anime_list_text(message: Message, t, lang: str):
    await show_anime_list(message, 1, t, lang)


@router.callback_query(F.data.startswith("anime:list:"))
async def anime_list_callback(callback: CallbackQuery, t, lang: str):
    page = int(callback.data.split(":")[2])
    await show_anime_list(callback, page, t, lang)
    await callback.answer()


async def show_anime_list(event, page: int, t, lang: str):
    animes, total = await AnimeDB.get_list(page=page)

    if not animes:
        await send_or_edit(event, t.ANIME_LIST_EMPTY)
        return

    total_pages = max(1, -(-total // config.page_size))
    text = t.ANIME_LIST.format(total=total, page=page, total_pages=total_pages)
    kb = get_anime_list_keyboard(animes, page, total, lang)

    await send_or_edit(event, text, reply_markup=kb)


# ==============================
# ANIME DETAIL
# ==============================

@router.callback_query(F.data.startswith("anime:detail:"))
async def anime_detail_callback(callback: CallbackQuery, db_user, t, lang: str):
    parts = callback.data.split(":")
    anime_id = int(parts[2])

    anime = await AnimeDB.get(anime_id)
    if not anime:
        await callback.answer(t.ERROR_NOT_FOUND, show_alert=True)
        return

    await AnimeDB.increment_views(anime_id)

    is_favorite = await FavoriteDB.is_favorite(db_user.id, "anime", anime_id)
    is_watching = await NotificationDB.is_watching(db_user.id, "anime", anime_id)

    caption = build_anime_caption(anime, lang=lang)
    kb = get_anime_detail_keyboard(anime_id, is_favorite, is_watching, lang)

    try:
        await callback.message.delete()
    except Exception:
        pass

    if anime.cover_file_id:
        await callback.message.answer_photo(
            anime.cover_file_id, caption=caption,
            reply_markup=kb, parse_mode="HTML"
        )
    else:
        await callback.message.answer(caption, reply_markup=kb, parse_mode="HTML")

    await callback.answer()


@router.callback_query(F.data.startswith("anime:favorite:"))
async def anime_toggle_favorite(callback: CallbackQuery, db_user, t, lang: str):
    anime_id = int(callback.data.split(":")[2])
    added = await FavoriteDB.toggle(db_user.id, "anime", anime_id)

    text = t.ANIME_FAVORITE_ADDED if added else t.ANIME_FAVORITE_REMOVED
    await callback.answer(text, show_alert=False)

    is_favorite = added
    is_watching = await NotificationDB.is_watching(db_user.id, "anime", anime_id)
    kb = get_anime_detail_keyboard(anime_id, is_favorite, is_watching, lang)
    try:
        await callback.message.edit_reply_markup(reply_markup=kb)
    except Exception:
        pass


@router.callback_query(F.data.startswith("anime:watch:"))
async def anime_toggle_watch(callback: CallbackQuery, db_user, t, lang: str):
    anime_id = int(callback.data.split(":")[2])
    added = await NotificationDB.toggle(db_user.id, "anime", anime_id)

    text = t.ANIME_WATCH_ADDED if added else t.ANIME_WATCH_REMOVED
    await callback.answer(text, show_alert=True)

    is_favorite = await FavoriteDB.is_favorite(db_user.id, "anime", anime_id)
    is_watching = added
    kb = get_anime_detail_keyboard(anime_id, is_favorite, is_watching, lang)
    try:
        await callback.message.edit_reply_markup(reply_markup=kb)
    except Exception:
        pass


# ==============================
# SERIYALAR RO'YXATI
# ==============================

@router.callback_query(F.data.startswith("anime:episodes:"))
async def anime_episodes_callback(callback: CallbackQuery, db_user, t, lang: str):
    parts = callback.data.split(":")
    anime_id = int(parts[2])
    page = int(parts[3])

    anime = await AnimeDB.get(anime_id)
    if not anime:
        await callback.answer(t.ERROR_NOT_FOUND, show_alert=True)
        return

    episodes, total = await EpisodeDB.get_list(anime_id, page=page, user_is_premium=db_user.is_premium)

    if not episodes and page == 1:
        text = t.ANIME_EPISODES_EMPTY
        try:
            await callback.message.delete()
        except Exception:
            pass
        await callback.message.answer(text)
        await callback.answer()
        return

    total_pages = max(1, -(-total // config.page_size))
    text = t.ANIME_EPISODES.format(title=anime.title, total=total, page=page, total_pages=total_pages)
    kb = get_episodes_keyboard(anime_id, episodes, page, total, lang)

    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer(text, reply_markup=kb)
    await callback.answer()


# ==============================
# SERIYA KO'RISH
# ==============================

@router.callback_query(F.data.startswith("episode:watch:"))
async def episode_watch_callback(callback: CallbackQuery, db_user, t, lang: str, is_admin: bool):
    episode_id = int(callback.data.split(":")[2])
    await send_episode(callback, episode_id, db_user, t, lang, is_admin)
    await callback.answer()


@router.callback_query(F.data.startswith("episode:prev:"))
async def episode_prev_callback(callback: CallbackQuery, db_user, t, lang: str, is_admin: bool):
    episode_id = int(callback.data.split(":")[2])
    episode = await EpisodeDB.get(episode_id)
    if not episode:
        await callback.answer(t.ERROR_NOT_FOUND, show_alert=True)
        return

    prev_ep, _ = await EpisodeDB.get_prev_next(episode.anime_id, episode.number, db_user.is_premium)
    if not prev_ep:
        await callback.answer(t.NO_PREV_EPISODE, show_alert=True)
        return

    await send_episode(callback, prev_ep.id, db_user, t, lang, is_admin, edit=True)
    await callback.answer()


@router.callback_query(F.data.startswith("episode:next:"))
async def episode_next_callback(callback: CallbackQuery, db_user, t, lang: str, is_admin: bool):
    episode_id = int(callback.data.split(":")[2])
    episode = await EpisodeDB.get(episode_id)
    if not episode:
        await callback.answer(t.ERROR_NOT_FOUND, show_alert=True)
        return

    _, next_ep = await EpisodeDB.get_prev_next(episode.anime_id, episode.number, db_user.is_premium)
    if not next_ep:
        await callback.answer(t.NO_NEXT_EPISODE, show_alert=True)
        return

    await send_episode(callback, next_ep.id, db_user, t, lang, is_admin, edit=True)
    await callback.answer()


async def send_episode(event, episode_id: int, db_user, t, lang: str, is_admin: bool, edit: bool = False):
    """Seriyani yuborish (video fayl + tugmalar)"""
    episode = await EpisodeDB.get(episode_id)
    if not episode:
        return

    anime = await AnimeDB.get(episode.anime_id)
    if not anime:
        return

    now = datetime.utcnow()
    if episode.is_premium and not db_user.is_premium:
        if isinstance(event, CallbackQuery):
            await event.answer(t.ERROR_PREMIUM_REQUIRED, show_alert=True)
        else:
            await event.answer(t.ERROR_PREMIUM_REQUIRED)
        return

    if not db_user.is_premium and episode.available_at > now:
        hours = config.premium.early_access_hours
        text = t.CONTENT_NOT_AVAILABLE_YET.format(hours=hours)
        if isinstance(event, CallbackQuery):
            await event.answer(text, show_alert=True)
        else:
            await event.answer(text)
        return

    await EpisodeDB.increment_views(episode_id)

    await HistoryDB.update(
        user_id=db_user.id,
        content_type="anime",
        content_id=anime.id,
        content_title=anime.title,
        last_item_number=episode.number,
        last_item_id=episode.id,
    )

    async with get_session() as session:
        result = await session.execute(
            select(Like).where(
                and_(Like.user_id == db_user.id, Like.content_type == "episode", Like.content_id == episode_id)
            )
        )
        is_liked = result.scalar_one_or_none() is not None

    _, comments_count = await CommentDB.get_list("episode", episode_id, page=1)
    prev_ep, next_ep = await EpisodeDB.get_prev_next(anime.id, episode.number, db_user.is_premium)

    kb = get_episode_watch_keyboard(
        episode_id=episode_id,
        anime_id=anime.id,
        likes=episode.likes,
        comments_count=comments_count,
        is_liked=is_liked,
        has_prev=prev_ep is not None,
        has_next=next_ep is not None,
        is_admin=is_admin,
        lang=lang,
    )

    title_part = f" — {episode.title}" if episode.title else ""
    caption = t.EPISODE_SENT.format(anime_title=anime.title, number=episode.number, likes=episode.likes) + title_part

    chat_id = event.from_user.id if isinstance(event, CallbackQuery) else event.chat.id
    bot = event.bot

    if isinstance(event, CallbackQuery) and edit:
        try:
            await event.message.delete()
        except Exception:
            pass

    # Avval tugmalar bilan matn yuborish
    await bot.send_message(
        chat_id=chat_id,
        text=caption,
        reply_markup=kb,
        parse_mode="HTML",
    )

    # Keyin video faylni captionsiz yuborish (eng pastda)
    await bot.send_video(
        chat_id=chat_id,
        video=episode.file_id,
        supports_streaming=True,
    )


@router.callback_query(F.data.startswith("episode:like:"))
async def episode_like_callback(callback: CallbackQuery, db_user, t, lang: str):
    episode_id = int(callback.data.split(":")[2])
    liked, total = await EpisodeDB.toggle_like(episode_id, db_user.id)

    episode = await EpisodeDB.get(episode_id)
    anime = await AnimeDB.get(episode.anime_id)
    _, comments_count = await CommentDB.get_list("episode", episode_id, page=1)
    prev_ep, next_ep = await EpisodeDB.get_prev_next(anime.id, episode.number, db_user.is_premium)

    kb = get_episode_watch_keyboard(
        episode_id=episode_id, anime_id=anime.id, likes=total, comments_count=comments_count,
        is_liked=liked, has_prev=prev_ep is not None, has_next=next_ep is not None, lang=lang,
    )

    try:
        await callback.message.edit_reply_markup(reply_markup=kb)
    except Exception:
        pass
    await callback.answer("❤️" if liked else "💔")


# ==============================
# REYTING
# ==============================

@router.callback_query(F.data.startswith("rate:anime_episode:"))
async def rate_anime_episode_start(callback: CallbackQuery, t):
    """Seriya ichidan animega baho berish (episode_id orqali anime_id topiladi)"""
    episode_id = int(callback.data.split(":")[2])
    episode = await EpisodeDB.get(episode_id)
    if not episode:
        await callback.answer(t.ERROR_NOT_FOUND, show_alert=True)
        return

    anime = await AnimeDB.get(episode.anime_id)
    if not anime:
        await callback.answer(t.ERROR_NOT_FOUND, show_alert=True)
        return

    text = t.RATE_TITLE.format(title=anime.title)
    kb = get_rating_keyboard("anime", anime.id)
    await callback.message.answer(text, reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data.startswith("rate:anime:"))
async def rate_anime_start(callback: CallbackQuery, t):
    anime_id = int(callback.data.split(":")[2])
    anime = await AnimeDB.get(anime_id)
    if not anime:
        await callback.answer(t.ERROR_NOT_FOUND, show_alert=True)
        return

    text = t.RATE_TITLE.format(title=anime.title)
    kb = get_rating_keyboard("anime", anime_id)
    await callback.message.answer(text, reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data.startswith("rating:anime:"))
async def rating_anime_submit(callback: CallbackQuery, db_user, t):
    parts = callback.data.split(":")
    anime_id = int(parts[2])
    score = int(parts[3])

    await AnimeDB.add_rating(anime_id, db_user.id, score)

    text = t.RATE_SUCCESS.format(score=score)
    await callback.message.edit_text(text)
    await callback.answer()
