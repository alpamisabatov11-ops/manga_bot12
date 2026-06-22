"""
profile.py — Foydalanuvchi profili handlerlari
"""

import logging
from datetime import datetime
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery

from database import (
    UserDB, FavoriteDB, NotificationDB, HistoryDB, CommentDB,
    get_session, Rating, ReadHistory, select, func, and_
)
from keyboards.inline_kb import get_profile_keyboard, get_confirm_keyboard
from utils.helpers import format_date, days_until, format_number

logger = logging.getLogger(__name__)
router = Router(name="profile")


@router.message(F.text.in_(["👤 Profil", "👤 Профиль"]))
async def profile_text(message: Message, db_user, t, lang: str):
    await show_profile(message, db_user, t, lang)


@router.callback_query(F.data == "profile:main")
async def profile_callback(callback: CallbackQuery, db_user, t, lang: str):
    await show_profile(callback, db_user, t, lang)
    await callback.answer()


async def show_profile(event, db_user, t, lang: str):
    # Statistikalarni yig'ish
    async with get_session() as session:
        manga_count_q = await session.execute(
            select(func.count(ReadHistory.id)).where(
                and_(ReadHistory.user_id == db_user.id, ReadHistory.content_type == "manga")
            )
        )
        manga_count = manga_count_q.scalar() or 0

        anime_count_q = await session.execute(
            select(func.count(ReadHistory.id)).where(
                and_(ReadHistory.user_id == db_user.id, ReadHistory.content_type == "anime")
            )
        )
        anime_count = anime_count_q.scalar() or 0

        ratings_count_q = await session.execute(
            select(func.count(Rating.id)).where(Rating.user_id == db_user.id)
        )
        ratings_count = ratings_count_q.scalar() or 0

    _, favorites_count = await FavoriteDB.get_list(db_user.id, page=1)
    _, notifications_count = await NotificationDB.get_user_list(db_user.id, page=1)
    _, comments_count = 0, 0  # CommentDB da user bo'yicha sanash kerak bo'lsa qo'shiladi

    if db_user.is_premium and db_user.premium_until and db_user.premium_until > datetime.utcnow():
        days_left = days_until(db_user.premium_until)
        premium_status = t.PROFILE_PREMIUM_ACTIVE.format(
            date=format_date(db_user.premium_until, lang),
            days=days_left,
        )
    else:
        premium_status = t.PROFILE_PREMIUM_INACTIVE

    from config import LANGUAGES
    lang_label = LANGUAGES.get(db_user.language, "🇺🇿 O'zbek")

    text = t.PROFILE.format(
        name=db_user.full_name,
        user_id=db_user.id,
        created_at=format_date(db_user.created_at, lang),
        language=lang_label,
        premium_status=premium_status,
        manga_count=manga_count,
        anime_count=anime_count,
        chapters_read=manga_count,  # Taxminiy, real qiymat HistoryDB dan
        episodes_watched=anime_count,
        favorites=favorites_count,
        notifications=notifications_count,
        ratings=ratings_count,
        comments=comments_count,
        referrals=db_user.referral_count,
    )

    kb = get_profile_keyboard(lang)

    if isinstance(event, Message):
        await event.answer(text, reply_markup=kb)
    else:
        try:
            await event.message.delete()
        except Exception:
            pass
        await event.message.answer(text, reply_markup=kb)


@router.callback_query(F.data == "profile:settings")
async def profile_settings_callback(callback: CallbackQuery, t, lang: str):
    from keyboards.inline_kb import InlineKeyboardBuilder, InlineKeyboardButton

    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(
        text=t.BTN_HISTORY_CLEAR,
        callback_data="history:clear:confirm"
    ))
    builder.row(InlineKeyboardButton(
        text=t.BTN_FAV_CLEAR,
        callback_data="favorites:clear:confirm"
    ))
    builder.row(InlineKeyboardButton(
        text=t.BTN_PROFILE_DELETE,
        callback_data="profile:delete:confirm"
    ))
    builder.row(InlineKeyboardButton(text="🔙", callback_data="profile:main"))

    await callback.message.edit_text(t.PROFILE_SETTINGS, reply_markup=builder.as_markup())
    await callback.answer()


@router.callback_query(F.data == "profile:delete:confirm")
async def profile_delete_confirm(callback: CallbackQuery, t):
    kb = get_confirm_keyboard("profile:delete:do", "profile:main")
    await callback.message.edit_text(t.PROFILE_DELETE_CONFIRM, reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data == "profile:delete:do")
async def profile_delete_do(callback: CallbackQuery, db_user, t):
    await UserDB.delete(db_user.id)
    await callback.message.edit_text(t.PROFILE_DELETED)
    await callback.answer()
