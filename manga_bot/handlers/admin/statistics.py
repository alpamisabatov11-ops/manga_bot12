"""
statistics.py — Statistika hisobotlari (admin)
"""

import logging
from datetime import datetime, timedelta
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery

from database import (
    UserDB, PaymentDB, get_session, User, Manga, Anime, Chapter, Episode,
    Comment, Rating, Like, select, func, and_
)
from keyboards.inline_kb import get_stats_period_keyboard
from utils.helpers import format_number

logger = logging.getLogger(__name__)
router = Router(name="admin_statistics")

PERIOD_DAYS = {"today": 1, "week": 7, "month": 30, "all": None}
PERIOD_LABELS = {
    "uz": {"today": "Bugun", "week": "Bu hafta", "month": "Bu oy", "all": "Umumiy"},
    "ru": {"today": "Сегодня", "week": "Эта неделя", "month": "Этот месяц", "all": "Всего"},
}


@router.callback_query(F.data == "admin:stats")
async def stats_menu(callback: CallbackQuery, t, lang: str, is_admin: bool):
    if not is_admin:
        await callback.answer(t.ERROR_PERMISSION_DENIED, show_alert=True)
        return

    kb = get_stats_period_keyboard(lang)
    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer(t.STATS_PERIOD, reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data.startswith("stats:"))
async def show_stats(callback: CallbackQuery, t, lang: str, is_admin: bool):
    if not is_admin:
        await callback.answer(t.ERROR_PERMISSION_DENIED, show_alert=True)
        return

    period = callback.data.split(":")[1]
    days = PERIOD_DAYS.get(period)
    period_label = PERIOD_LABELS.get(lang, PERIOD_LABELS["uz"]).get(period, period)

    since = datetime.utcnow() - timedelta(days=days) if days else None

    async with get_session() as session:
        # Foydalanuvchilar
        user_stats = await UserDB.get_stats()

        new_users_q = select(func.count(User.id))
        if since:
            new_users_q = new_users_q.where(User.created_at >= since)
        new_users = (await session.execute(new_users_q)).scalar() or 0

        # Kontent statistikasi
        reads_q = select(func.sum(Chapter.views))
        if since:
            reads_q = reads_q.where(Chapter.created_at >= since)
        reads = (await session.execute(reads_q)).scalar() or 0

        watches_q = select(func.sum(Episode.views))
        if since:
            watches_q = watches_q.where(Episode.created_at >= since)
        watches = (await session.execute(watches_q)).scalar() or 0

        likes_q = select(func.count(Like.id))
        if since:
            likes_q = likes_q.where(Like.created_at >= since)
        likes = (await session.execute(likes_q)).scalar() or 0

        comments_q = select(func.count(Comment.id))
        if since:
            comments_q = comments_q.where(Comment.created_at >= since)
        comments = (await session.execute(comments_q)).scalar() or 0

        ratings_q = select(func.count(Rating.id))
        if since:
            ratings_q = ratings_q.where(Rating.created_at >= since)
        ratings = (await session.execute(ratings_q)).scalar() or 0

    # Daromad
    payment_stats = await PaymentDB.get_stats()
    income = payment_stats["monthly"] if period == "month" else payment_stats["total"]

    from database import Payment
    async with get_session() as session:
        stars_q = select(func.sum(Payment.stars_amount)).where(
            and_(Payment.status == "confirmed", Payment.method == "stars")
        )
        if since:
            stars_q = stars_q.where(Payment.confirmed_at >= since)
        stars_total = (await session.execute(stars_q)).scalar() or 0

        click_q = select(func.sum(Payment.amount)).where(
            and_(Payment.status == "confirmed", Payment.method == "click")
        )
        if since:
            click_q = click_q.where(Payment.confirmed_at >= since)
        click_total = (await session.execute(click_q)).scalar() or 0

        payme_q = select(func.sum(Payment.amount)).where(
            and_(Payment.status == "confirmed", Payment.method == "payme")
        )
        if since:
            payme_q = payme_q.where(Payment.confirmed_at >= since)
        payme_total = (await session.execute(payme_q)).scalar() or 0

    total_income = click_total + payme_total

    text = t.STATS_REPORT.format(
        period=period_label,
        new_users=format_number(new_users),
        total_users=format_number(user_stats["total"]),
        blocked=format_number(user_stats["blocked"]),
        premium=format_number(user_stats["premium"]),
        reads=format_number(reads),
        watches=format_number(watches),
        likes=format_number(likes),
        comments=format_number(comments),
        ratings=format_number(ratings),
        stars=format_number(stars_total),
        click=format_number(click_total),
        payme=format_number(payme_total),
        total_income=format_number(total_income),
    )

    from keyboards.inline_kb import InlineKeyboardBuilder, InlineKeyboardButton
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text=t.BTN_EXPORT_EXCEL, callback_data=f"stats:export:{period}"))
    builder.row(InlineKeyboardButton(text="🔙", callback_data="admin:stats"))

    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer(text, reply_markup=builder.as_markup())
    await callback.answer()


@router.callback_query(F.data.startswith("stats:export:"))
async def export_stats_excel(callback: CallbackQuery, t, lang: str):
    """Statistikani Excel formatda eksport qilish"""
    await callback.answer("⏳ Excel tayyorlanmoqda...")

    try:
        import openpyxl
        from openpyxl.styles import Font, PatternFill
        import io

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Statistika"

        headers = ["Ko'rsatkich", "Qiymat"]
        ws.append(headers)
        for cell in ws[1]:
            cell.font = Font(bold=True)
            cell.fill = PatternFill(start_color="DDDDDD", fill_type="solid")

        stats = await UserDB.get_stats()
        rows = [
            ("Jami foydalanuvchilar", stats["total"]),
            ("Premium foydalanuvchilar", stats["premium"]),
            ("Bloklangan", stats["blocked"]),
            ("Bugun qo'shilgan", stats["today"]),
        ]
        for row in rows:
            ws.append(row)

        buffer = io.BytesIO()
        wb.save(buffer)
        buffer.seek(0)

        from aiogram.types import BufferedInputFile
        file = BufferedInputFile(buffer.read(), filename=f"statistika_{datetime.utcnow().strftime('%d%m%Y')}.xlsx")
        await callback.message.answer_document(file)

    except ImportError:
        await callback.message.answer("❌ Excel kutubxonasi o'rnatilmagan (openpyxl)")
    except Exception as e:
        logger.error(f"Excel export xatosi: {e}")
        await callback.message.answer("❌ Excel yaratishda xato yuz berdi")
