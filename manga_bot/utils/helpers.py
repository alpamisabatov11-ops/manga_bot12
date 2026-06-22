"""
helpers.py — Yordamchi funksiyalar
"""

import math
from datetime import datetime, timezone
from typing import Optional, List


def get_lang_module(lang: str):
    """Tilga mos modul qaytaradi"""
    if lang == "ru":
        from locales import ru
        return ru
    from locales import uz
    return uz


def format_date(dt: Optional[datetime], lang: str = "uz") -> str:
    """Sanani formatlash"""
    if not dt:
        return "—"
    return dt.strftime("%d.%m.%Y")


def format_datetime(dt: Optional[datetime], lang: str = "uz") -> str:
    """Sana va vaqtni formatlash"""
    if not dt:
        return "—"
    return dt.strftime("%d.%m.%Y %H:%M")


def format_relative_time(dt: Optional[datetime], lang: str = "uz") -> str:
    """Nisbiy vaqt: 'Bugun', 'Kecha', '3 kun oldin'"""
    if not dt:
        return "—"

    now = datetime.utcnow()
    diff = now - dt
    seconds = diff.total_seconds()

    if lang == "uz":
        if seconds < 60:
            return "Hozirgina"
        elif seconds < 3600:
            mins = int(seconds / 60)
            return f"{mins} daqiqa oldin"
        elif seconds < 86400:
            hours = int(seconds / 3600)
            return f"{hours} soat oldin"
        elif seconds < 86400 * 2:
            return "Kecha"
        elif seconds < 86400 * 7:
            days = int(seconds / 86400)
            return f"{days} kun oldin"
        else:
            return format_date(dt)
    else:
        if seconds < 60:
            return "Только что"
        elif seconds < 3600:
            mins = int(seconds / 60)
            return f"{mins} мин. назад"
        elif seconds < 86400:
            hours = int(seconds / 3600)
            return f"{hours} ч. назад"
        elif seconds < 86400 * 2:
            return "Вчера"
        elif seconds < 86400 * 7:
            days = int(seconds / 86400)
            return f"{days} дн. назад"
        else:
            return format_date(dt)


def total_pages(total: int, page_size: int) -> int:
    """Sahifalar sonini hisoblash"""
    return max(1, math.ceil(total / page_size))


def format_number(n: int) -> str:
    """Sonni formatlash: 12345 -> 12,345"""
    return f"{n:,}".replace(",", " ")


def rating_stars(rating: float) -> str:
    """Reytingni yulduzlar bilan ko'rsatish"""
    if rating <= 0:
        return "☆☆☆☆☆"
    full = int(rating)
    half = 1 if rating - full >= 0.5 else 0
    empty = 5 - full - half
    return "⭐" * full + "✨" * half + "☆" * empty


def get_status_label(status: str, lang: str = "uz") -> str:
    """Holat labelini olish"""
    from config import ContentStatus
    labels = ContentStatus.LABELS.get(lang, ContentStatus.LABELS["uz"])
    return labels.get(status, status)


def get_admin_level_label(level: str, lang: str = "uz") -> str:
    """Admin darajasi labelini olish"""
    from config import AdminLevel
    labels = AdminLevel.LABELS.get(lang, AdminLevel.LABELS["uz"])
    return labels.get(level, level)


def truncate_text(text: str, max_length: int = 100) -> str:
    """Matnni qisqartirish"""
    if not text:
        return "—"
    if len(text) <= max_length:
        return text
    return text[:max_length - 3] + "..."


def escape_html(text: str) -> str:
    """HTML maxsus belgilarni ekranlash"""
    return (
        text
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def format_genres(genres_str: Optional[str], lang: str = "uz") -> str:
    """Janrlar stringini formatlash"""
    if not genres_str:
        return "—"
    genres = [g.strip() for g in genres_str.split(",") if g.strip()]
    return ", ".join(genres) if genres else "—"


def format_premium_duration(days: int, lang: str = "uz") -> str:
    """Premium muddatini formatlash"""
    from config import PremiumDuration
    labels = PremiumDuration.LABELS.get(lang, PremiumDuration.LABELS["uz"])
    return labels.get(days, f"{days} kun" if lang == "uz" else f"{days} дней")


def days_until(dt: Optional[datetime]) -> int:
    """Sanagacha qolgan kunlar"""
    if not dt:
        return 0
    now = datetime.utcnow()
    diff = dt - now
    return max(0, diff.days)


def build_manga_caption(manga, chapter=None, lang: str = "uz") -> str:
    """Manga caption matni"""
    t = get_lang_module(lang)
    status = get_status_label(manga.status, lang)
    genres = format_genres(manga.genres, lang)
    desc = truncate_text(manga.description or "—", 200)
    rating_val = manga.rating or 0
    rating = f"{rating_val:.1f}" if rating_val > 0 else "—"

    caption = t.MANGA_DETAIL.format(
        title=escape_html(manga.title or "—"),
        cover="",
        description=desc,
        genres=genres,
        status=status,
        rating=rating,
        rating_count=manga.rating_count or 0,
        chapters_count=manga.chapters_count or 0,
        views=format_number(manga.views or 0),
        updated_at=format_relative_time(manga.updated_at, lang),
    )
    return caption


def build_anime_caption(anime, episode=None, lang: str = "uz") -> str:
    """Anime caption matni"""
    t = get_lang_module(lang)
    status = get_status_label(anime.status, lang)
    genres = format_genres(anime.genres, lang)
    desc = truncate_text(anime.description or "—", 200)
    rating_val = anime.rating or 0
    rating = f"{rating_val:.1f}" if rating_val > 0 else "—"

    caption = t.ANIME_DETAIL.format(
        title=escape_html(anime.title or "—"),
        cover="",
        description=desc,
        genres=genres,
        status=status,
        rating=rating,
        rating_count=anime.rating_count or 0,
        episodes_count=anime.episodes_count or 0,
        views=format_number(anime.views or 0),
        updated_at=format_relative_time(anime.updated_at, lang),
    )
    return caption


def split_list(lst: list, chunk_size: int) -> List[list]:
    """Ro'yxatni bo'laklarga ajratish"""
    return [lst[i:i + chunk_size] for i in range(0, len(lst), chunk_size)]


async def send_or_edit(message_or_query, text: str, reply_markup=None, **kwargs):
    """
    Message bo'lsa — yangi xabar yuboradi.
    CallbackQuery bo'lsa — mavjud xabarni tahrirlaydi.
    """
    from aiogram.types import Message, CallbackQuery

    if isinstance(message_or_query, Message):
        return await message_or_query.answer(text, reply_markup=reply_markup, **kwargs)
    elif isinstance(message_or_query, CallbackQuery):
        try:
            return await message_or_query.message.edit_text(
                text, reply_markup=reply_markup, **kwargs
            )
        except Exception:
            return await message_or_query.message.answer(
                text, reply_markup=reply_markup, **kwargs
            )
