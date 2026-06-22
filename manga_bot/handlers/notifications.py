"""
notifications.py — Bildirishnomalar boshqaruvi
"""

import logging
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.filters import StateFilter

from database import NotificationDB
from keyboards.inline_kb import get_notifications_keyboard, get_notif_settings_keyboard, get_confirm_keyboard
from keyboards.main_kb import get_cancel_keyboard, get_main_keyboard, get_admin_main_keyboard
from config import config

logger = logging.getLogger(__name__)
router = Router(name="notifications")


@router.message(F.text.in_(["🔔 Bildirishnomalar", "🔔 Уведомления"]))
async def notifications_list_text(message: Message, db_user, t, lang: str):
    await show_notifications(message, db_user.id, 1, t, lang)


@router.callback_query(F.data.startswith("notifications:list:"))
async def notifications_list_callback(callback: CallbackQuery, db_user, t, lang: str):
    page = int(callback.data.split(":")[2])
    await show_notifications(callback, db_user.id, page, t, lang)
    await callback.answer()


async def show_notifications(event, user_id: int, page: int, t, lang: str):
    items, total = await NotificationDB.get_user_list(user_id, page=page)

    if total == 0:
        text = t.NOTIFICATIONS_EMPTY
        if isinstance(event, Message):
            await event.answer(text)
        else:
            try:
                await event.message.delete()
            except Exception:
                pass
            await event.message.answer(text)
        return

    # Har bir notification uchun haqiqiy manga/anime obyektini olish
    from database import MangaDB, AnimeDB
    items_with_content = []
    for notif in items:
        if notif.content_type == "manga":
            content = await MangaDB.get(notif.content_id)
        else:
            content = await AnimeDB.get(notif.content_id)
        if content:
            items_with_content.append((notif, content))

    total_pages = max(1, -(-total // config.page_size))
    text = t.NOTIFICATIONS_LIST.format(
        status=t.NOTIFICATIONS_STATUS_ON,
        total=total,
        page=page,
        total_pages=total_pages,
    )
    kb = get_notifications_keyboard(items_with_content, page, total, lang)

    if isinstance(event, Message):
        await event.answer(text, reply_markup=kb)
    else:
        try:
            await event.message.delete()
        except Exception:
            pass
        await event.message.answer(text, reply_markup=kb)


@router.callback_query(F.data == "notifications:settings")
async def notifications_settings_callback(callback: CallbackQuery, db_user, t, lang: str):
    text = t.NOTIF_SETTINGS.format(
        status=t.NOTIFICATIONS_STATUS_ON,
        time_setting="Darhol" if not getattr(db_user, "notif_hour", None) else f"{db_user.notif_hour}:00",
    )
    kb = get_notif_settings_keyboard(lang)
    await callback.message.edit_text(text, reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data == "notifications:toggle")
async def notifications_toggle_all(callback: CallbackQuery, db_user, t, lang: str):
    """Barcha bildirishnomalarni umumiy yoqish/o'chirish"""
    from database import get_session, Notification, update, select, func, and_

    async with get_session() as session:
        result = await session.execute(
            select(Notification).where(Notification.user_id == db_user.id).limit(1)
        )
        sample = result.scalar_one_or_none()
        new_status = not (sample.is_active if sample else True)

        await session.execute(
            update(Notification).where(Notification.user_id == db_user.id).values(is_active=new_status)
        )
        await session.commit()

    status_text = t.NOTIFICATIONS_STATUS_ON if new_status else t.NOTIFICATIONS_STATUS_OFF
    await callback.answer(f"🔔 {status_text}", show_alert=True)

    kb = get_notif_settings_keyboard(lang)
    try:
        await callback.message.edit_reply_markup(reply_markup=kb)
    except Exception:
        pass


@router.callback_query(F.data == "notifications:time:immediate")
async def notifications_time_immediate(callback: CallbackQuery, db_user, t, lang: str):
    """Bildirishnomalarni darhol kelishi rejimiga o'tkazish (notify_hour=None)"""
    from database import get_session, Notification, update

    async with get_session() as session:
        await session.execute(
            update(Notification).where(Notification.user_id == db_user.id).values(notify_hour=None)
        )
        await session.commit()

    text = "✅ Bildirishnomalar darhol keladi!" if lang == "uz" else "✅ Уведомления будут приходить сразу!"
    await callback.answer(text, show_alert=True)


@router.callback_query(F.data == "notifications:time:custom")
async def notifications_time_custom(callback: CallbackQuery, t, state: FSMContext):
    await state.set_state("notifications:waiting_hour")
    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer(t.NOTIF_SET_HOUR, reply_markup=get_cancel_keyboard())
    await callback.answer()


@router.message(StateFilter("notifications:waiting_hour"), F.text.in_(["❌ Bekor qilish", "❌ Отмена"]))
async def notif_hour_cancel(message: Message, t, lang: str, is_admin: bool, state: FSMContext):
    await state.clear()
    kb = get_admin_main_keyboard(lang) if is_admin else get_main_keyboard(lang)
    await message.answer(t.MAIN_MENU, reply_markup=kb)


@router.message(StateFilter("notifications:waiting_hour"))
async def notif_hour_set(message: Message, db_user, t, lang: str, is_admin: bool, state: FSMContext):
    if not message.text.isdigit() or not (0 <= int(message.text) <= 23):
        await message.answer(t.NOTIF_HOUR_INVALID)
        return

    hour = int(message.text)
    await state.clear()

    from database import get_session, BotSettings
    await _save_user_notif_hour(db_user.id, hour)

    kb = get_admin_main_keyboard(lang) if is_admin else get_main_keyboard(lang)
    await message.answer(t.NOTIF_HOUR_SET.format(hour=hour), reply_markup=kb)


async def _save_user_notif_hour(user_id: int, hour: int):
    """Foydalanuvchi bildirishnoma vaqtini saqlash (Notification jadvalidagi barcha yozuvlar uchun)"""
    from database import get_session, Notification, update
    async with get_session() as session:
        await session.execute(
            update(Notification).where(Notification.user_id == user_id).values(notify_hour=hour)
        )
        await session.commit()


@router.callback_query(F.data == "notifications:clear:confirm")
async def notifications_clear_confirm(callback: CallbackQuery, t):
    kb = get_confirm_keyboard("notifications:clear:do", "notifications:list:1")
    await callback.message.edit_text(t.NOTIFICATIONS_CLEAR_CONFIRM, reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data == "notifications:clear:do")
async def notifications_clear_do(callback: CallbackQuery, db_user, t):
    await NotificationDB.clear_all(db_user.id)
    await callback.message.edit_text(t.NOTIFICATIONS_CLEARED)
    await callback.answer()
