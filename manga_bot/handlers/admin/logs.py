"""
logs.py — Tizim loglarini ko'rish (admin)
"""

import logging
from datetime import datetime
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery

from database import AdminDB, UserDB, get_session, SystemLog, select, desc, func
from keyboards.inline_kb import get_logs_keyboard
from utils.helpers import format_datetime
from config import config

logger = logging.getLogger(__name__)
router = Router(name="admin_logs")


@router.callback_query(F.data == "admin:logs")
async def logs_menu(callback: CallbackQuery, t, lang: str, admin_level: str):
    if admin_level not in ("president", "head"):
        await callback.answer(t.ERROR_PERMISSION_DENIED, show_alert=True)
        return

    kb = get_logs_keyboard(lang)
    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer(t.LOGS_MENU, reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data.startswith("logs:admin:"))
async def show_admin_logs(callback: CallbackQuery, t, lang: str, admin_level: str):
    if admin_level not in ("president", "head"):
        await callback.answer(t.ERROR_PERMISSION_DENIED, show_alert=True)
        return

    page = int(callback.data.split(":")[2])
    logs, total = await AdminDB.get_logs(page=page, limit=10)

    if not logs:
        await callback.answer("📭 Loglar topilmadi" if lang == "uz" else "📭 Логи не найдены", show_alert=True)
        return

    lines = [f"📋 <b>Admin loglari — {total} ta</b>\n"]
    for log in logs:
        user = await UserDB.get(log.admin_id)
        name = user.full_name if user else str(log.admin_id)
        time_str = format_datetime(log.created_at, lang)
        action_text = log.action
        if log.details:
            action_text += f": {log.details}"
        lines.append(f"🕐 {time_str}\n👤 {name}\n📝 {action_text}\n")

    text = "\n".join(lines)

    from keyboards.inline_kb import InlineKeyboardBuilder, InlineKeyboardButton
    builder = InlineKeyboardBuilder()

    import math
    total_pages = max(1, math.ceil(total / 10))
    nav = []
    if page > 1:
        nav.append(InlineKeyboardButton(text="◀️", callback_data=f"logs:admin:{page-1}"))
    nav.append(InlineKeyboardButton(text=f"{page}/{total_pages}", callback_data="noop"))
    if page < total_pages:
        nav.append(InlineKeyboardButton(text="▶️", callback_data=f"logs:admin:{page+1}"))
    if nav:
        builder.row(*nav)

    builder.row(InlineKeyboardButton(text="🔙", callback_data="admin:logs"))

    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer(text[:4000], reply_markup=builder.as_markup(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data.startswith("logs:errors:"))
async def show_error_logs(callback: CallbackQuery, t, lang: str, admin_level: str):
    if admin_level not in ("president", "head"):
        await callback.answer(t.ERROR_PERMISSION_DENIED, show_alert=True)
        return

    page = int(callback.data.split(":")[2])

    async with get_session() as session:
        count_q = await session.execute(
            select(func.count(SystemLog.id)).where(SystemLog.level == "ERROR")
        )
        total = count_q.scalar() or 0

        result = await session.execute(
            select(SystemLog)
            .where(SystemLog.level == "ERROR")
            .order_by(desc(SystemLog.created_at))
            .offset((page - 1) * 10)
            .limit(10)
        )
        logs = result.scalars().all()

    if not logs:
        await callback.answer("📭 Xato loglari yo'q" if lang == "uz" else "📭 Логов ошибок нет", show_alert=True)
        return

    lines = [f"❌ <b>Xatolar logi — {total} ta</b>\n"]
    for log in logs:
        time_str = format_datetime(log.created_at, lang)
        user_part = f" | user_id={log.user_id}" if log.user_id else ""
        lines.append(f"🕐 {time_str}{user_part}\n💬 {log.message[:150]}\n")

    text = "\n".join(lines)

    from keyboards.inline_kb import InlineKeyboardBuilder, InlineKeyboardButton
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="🔙", callback_data="admin:logs"))

    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer(text[:4000], reply_markup=builder.as_markup(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data.startswith("logs:security:"))
async def show_security_logs(callback: CallbackQuery, t, lang: str, admin_level: str):
    if admin_level not in ("president", "head"):
        await callback.answer(t.ERROR_PERMISSION_DENIED, show_alert=True)
        return

    """Bloklangan/warn olgan foydalanuvchilar"""
    from database import User, and_, or_

    async with get_session() as session:
        result = await session.execute(
            select(User).where(or_(User.is_blocked == True, User.warns > 0))
            .order_by(desc(User.last_active))
            .limit(20)
        )
        users = result.scalars().all()

    if not users:
        await callback.answer("📭 Xavfsizlik hodisalari yo'q" if lang == "uz" else "📭 Нет событий безопасности", show_alert=True)
        return

    lines = ["🚨 <b>Xavfsizlik hodisalari:</b>\n"]
    for user in users:
        status = "🚫 Bloklangan" if user.is_blocked else f"⚠️ {user.warns} warn"
        lines.append(f"👤 {user.full_name} (<code>{user.id}</code>) — {status}")

    text = "\n".join(lines)

    from keyboards.inline_kb import InlineKeyboardBuilder, InlineKeyboardButton
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="🔙", callback_data="admin:logs"))

    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer(text[:4000], reply_markup=builder.as_markup(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data.startswith("logs:premium:"))
async def show_premium_logs(callback: CallbackQuery, t, lang: str, admin_level: str):
    if admin_level not in ("president", "head"):
        await callback.answer(t.ERROR_PERMISSION_DENIED, show_alert=True)
        return

    from database import Payment

    async with get_session() as session:
        result = await session.execute(
            select(Payment)
            .where(Payment.status == "confirmed")
            .order_by(desc(Payment.confirmed_at))
            .limit(15)
        )
        payments = result.scalars().all()

    if not payments:
        await callback.answer("📭 Premium loglar yo'q" if lang == "uz" else "📭 Логов нет", show_alert=True)
        return

    lines = ["💎 <b>Premium to'lovlar:</b>\n"]
    for p in payments:
        user = await UserDB.get(p.user_id)
        name = user.full_name if user else str(p.user_id)
        time_str = format_datetime(p.confirmed_at, lang)
        lines.append(f"👤 {name} | {p.amount} so'm | {p.method} | {time_str}")

    text = "\n".join(lines)

    from keyboards.inline_kb import InlineKeyboardBuilder, InlineKeyboardButton
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="🔙", callback_data="admin:logs"))

    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer(text[:4000], reply_markup=builder.as_markup(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data == "logs:export")
async def export_logs(callback: CallbackQuery, t, lang: str, admin_level: str):
    if admin_level not in ("president", "head"):
        await callback.answer(t.ERROR_PERMISSION_DENIED, show_alert=True)
        return

    await callback.answer("⏳ Eksport qilinmoqda..." if lang == "uz" else "⏳ Экспортируется...")

    try:
        import io
        import json

        async with get_session() as session:
            result = await session.execute(
                select(SystemLog).order_by(desc(SystemLog.created_at)).limit(500)
            )
            logs = result.scalars().all()

        data = [
            {
                "level": log.level,
                "message": log.message,
                "user_id": log.user_id,
                "created_at": log.created_at.isoformat(),
            }
            for log in logs
        ]

        buffer = io.BytesIO(json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8"))

        from aiogram.types import BufferedInputFile
        file = BufferedInputFile(buffer.read(), filename=f"logs_{datetime.utcnow().strftime('%d%m%Y')}.json")
        await callback.message.answer_document(file)

    except Exception as e:
        logger.error(f"Loglarni eksport qilishda xato: {e}")
        await callback.message.answer("❌ Eksport qilishda xato yuz berdi")
