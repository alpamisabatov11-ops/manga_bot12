"""
panel.py — Admin panel asosiy sahifasi
"""

import logging
from datetime import datetime
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from database import UserDB, MangaDB, AnimeDB, AdminDB
from keyboards.inline_kb import get_admin_panel_keyboard
from keyboards.main_kb import get_admin_main_keyboard
from utils.helpers import get_admin_level_label, format_number

logger = logging.getLogger(__name__)
router = Router(name="admin_panel")


def admin_required(handler):
    """Decorator — faqat adminlar uchun"""
    async def wrapper(event, *args, **kwargs):
        is_admin = kwargs.get("is_admin", False)
        if not is_admin:
            t = kwargs.get("t")
            if isinstance(event, Message):
                await event.answer(t.ERROR_PERMISSION_DENIED if t else "⛔ Ruxsat yo'q")
            else:
                await event.answer(t.ERROR_PERMISSION_DENIED if t else "⛔ Ruxsat yo'q", show_alert=True)
            return
        return await handler(event, *args, **kwargs)
    return wrapper


@router.message(F.text.in_(["👑 Admin Panel", "👑 Админ Панель"]))
async def admin_panel_text(message: Message, db_user, t, lang: str, is_admin: bool, admin_level: str, state: FSMContext):
    if not is_admin:
        await message.answer(t.ERROR_PERMISSION_DENIED)
        return

    await state.clear()
    await show_admin_panel(message, db_user, t, lang, admin_level)


@router.callback_query(F.data == "admin:panel")
async def admin_panel_callback(callback: CallbackQuery, db_user, t, lang: str, is_admin: bool, admin_level: str, state: FSMContext):
    if not is_admin:
        await callback.answer(t.ERROR_PERMISSION_DENIED, show_alert=True)
        return

    await state.clear()
    await show_admin_panel(callback, db_user, t, lang, admin_level)
    await callback.answer()


async def show_admin_panel(event, db_user, t, lang: str, admin_level: str):
    stats = await UserDB.get_stats()
    manga_list, manga_total = await MangaDB.get_list(page=1)
    anime_list, anime_total = await AnimeDB.get_list(page=1)

    level_label = get_admin_level_label(admin_level, lang)

    text = t.ADMIN_WELCOME.format(
        level=level_label,
        name=db_user.full_name,
        date=datetime.utcnow().strftime("%d.%m.%Y"),
        time=datetime.utcnow().strftime("%H:%M"),
        total_users=format_number(stats["total"]),
        premium_users=format_number(stats["premium"]),
        manga_count=manga_total,
        anime_count=anime_total,
        today_users=stats["today"],
    )

    kb = get_admin_panel_keyboard(admin_level, lang)

    if isinstance(event, Message):
        await event.answer(text, reply_markup=kb)
    else:
        try:
            await event.message.delete()
        except Exception:
            pass
        await event.message.answer(text, reply_markup=kb)
