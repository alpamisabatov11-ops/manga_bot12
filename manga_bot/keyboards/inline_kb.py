"""
inline_kb.py — Barcha inline tugmalar
"""

import math
from typing import Optional, List
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

from config import config


# ==============================
# OBUNA TEKSHIRISH
# ==============================

def get_subscription_keyboard(channels: list, lang: str = "uz") -> InlineKeyboardMarkup:
    """Majburiy obuna tugmalari"""
    builder = InlineKeyboardBuilder()

    for i, channel in enumerate(channels):
        name = channel.get("name", f"Kanal {i+1}")
        url = channel.get("url", "")
        builder.row(InlineKeyboardButton(text=f"📢 {name}", url=url))

    check_text = "✅ Tekshirish" if lang == "uz" else "✅ Проверить"
    builder.row(InlineKeyboardButton(
        text=check_text,
        callback_data="check_subscription"
    ))
    return builder.as_markup()


# ==============================
# SAHIFALASH (PAGINATION)
# ==============================

def get_pagination_keyboard(
    current_page: int,
    total: int,
    page_size: int,
    callback_prefix: str,
    extra_buttons: Optional[List[InlineKeyboardButton]] = None,
    lang: str = "uz"
) -> InlineKeyboardMarkup:
    """Universal sahifalash tugmalari"""
    total_pages = max(1, math.ceil(total / page_size))
    builder = InlineKeyboardBuilder()

    nav_buttons = []
    if current_page > 1:
        prev = "◀️ Oldingi" if lang == "uz" else "◀️ Назад"
        nav_buttons.append(InlineKeyboardButton(
            text=prev,
            callback_data=f"{callback_prefix}:{current_page - 1}"
        ))

    nav_buttons.append(InlineKeyboardButton(
        text=f"{current_page}/{total_pages}",
        callback_data="noop"
    ))

    if current_page < total_pages:
        nav_buttons.append(InlineKeyboardButton(
            text="▶️",
            callback_data=f"{callback_prefix}:{current_page + 1}"
        ))

    if nav_buttons:
        builder.row(*nav_buttons)

    if extra_buttons:
        for btn in extra_buttons:
            builder.row(btn)

    back_text = "🏠 Bosh menyu" if lang == "uz" else "🏠 Главное меню"
    builder.row(InlineKeyboardButton(text=back_text, callback_data="main_menu"))

    return builder.as_markup()


# ==============================
# TIL TANLASH
# ==============================

def get_language_inline_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="🇺🇿 O'zbek", callback_data="lang:uz"),
        InlineKeyboardButton(text="🇷🇺 Русский", callback_data="lang:ru"),
    )
    return builder.as_markup()


# ==============================
# MANGA
# ==============================

def get_manga_list_keyboard(
    mangas: list,
    current_page: int,
    total: int,
    callback_prefix: str = "manga",
    lang: str = "uz"
) -> InlineKeyboardMarkup:
    """Manga ro'yxati tugmalari"""
    builder = InlineKeyboardBuilder()

    for manga in mangas:
        status_icon = "🟢" if manga.status == "ongoing" else "✅"
        builder.row(InlineKeyboardButton(
            text=f"📖 {manga.title} {status_icon}",
            callback_data=f"{callback_prefix}:detail:{manga.id}:1"
        ))

    # Pagination
    total_pages = max(1, math.ceil(total / config.page_size))
    nav = []
    if current_page > 1:
        nav.append(InlineKeyboardButton(text="◀️", callback_data=f"{callback_prefix}:list:{current_page-1}"))
    nav.append(InlineKeyboardButton(text=f"{current_page}/{total_pages}", callback_data="noop"))
    if current_page < total_pages:
        nav.append(InlineKeyboardButton(text="▶️", callback_data=f"{callback_prefix}:list:{current_page+1}"))
    if nav:
        builder.row(*nav)

    back_text = "🏠 Bosh menyu" if lang == "uz" else "🏠 Главное меню"
    builder.row(InlineKeyboardButton(text=back_text, callback_data="main_menu"))
    return builder.as_markup()


def get_manga_detail_keyboard(
    manga_id: int,
    is_favorite: bool,
    is_watching: bool,
    lang: str = "uz"
) -> InlineKeyboardMarkup:
    """Manga detail tugmalari"""
    from locales import uz, ru
    t = uz if lang == "uz" else ru

    builder = InlineKeyboardBuilder()

    builder.row(InlineKeyboardButton(
        text=t.BTN_MANGA_CHAPTERS,
        callback_data=f"manga:chapters:{manga_id}:1"
    ))

    fav_text = t.BTN_MANGA_UNFAVORITE if is_favorite else t.BTN_MANGA_FAVORITE
    watch_text = t.BTN_MANGA_UNWATCH if is_watching else t.BTN_MANGA_WATCH

    builder.row(
        InlineKeyboardButton(text=fav_text, callback_data=f"manga:favorite:{manga_id}"),
        InlineKeyboardButton(text=watch_text, callback_data=f"manga:watch:{manga_id}"),
    )
    builder.row(InlineKeyboardButton(
        text=t.BTN_MANGA_RATE,
        callback_data=f"rate:manga:{manga_id}"
    ))

    back_text = t.BTN_BACK
    builder.row(
        InlineKeyboardButton(text=back_text, callback_data="manga:list:1"),
        InlineKeyboardButton(text="🏠", callback_data="main_menu"),
    )
    return builder.as_markup()


def get_chapters_keyboard(
    manga_id: int,
    chapters: list,
    current_page: int,
    total: int,
    lang: str = "uz"
) -> InlineKeyboardMarkup:
    """Boblar ro'yxati tugmalari"""
    builder = InlineKeyboardBuilder()

    for ch in chapters:
        premium_icon = "💎 " if ch.is_premium else ""
        builder.row(InlineKeyboardButton(
            text=f"📄 {premium_icon}{ch.number}-bob",
            callback_data=f"chapter:read:{ch.id}"
        ))

    total_pages = max(1, math.ceil(total / config.page_size))
    nav = []
    if current_page > 1:
        nav.append(InlineKeyboardButton(text="◀️", callback_data=f"manga:chapters:{manga_id}:{current_page-1}"))
    nav.append(InlineKeyboardButton(text=f"{current_page}/{total_pages}", callback_data="noop"))
    if current_page < total_pages:
        nav.append(InlineKeyboardButton(text="▶️", callback_data=f"manga:chapters:{manga_id}:{current_page+1}"))
    if nav:
        builder.row(*nav)

    back_text = "🔙 Orqaga" if lang == "uz" else "🔙 Назад"
    builder.row(
        InlineKeyboardButton(text=back_text, callback_data=f"manga:detail:{manga_id}:1"),
        InlineKeyboardButton(text="🏠", callback_data="main_menu"),
    )
    return builder.as_markup()


def get_chapter_read_keyboard(
    chapter_id: int,
    manga_id: int,
    likes: int,
    comments_count: int,
    is_liked: bool,
    has_prev: bool,
    has_next: bool,
    is_admin: bool = False,
    lang: str = "uz"
) -> InlineKeyboardMarkup:
    """Bob o'qish tugmalari"""
    from locales import uz, ru
    t = uz if lang == "uz" else ru

    builder = InlineKeyboardBuilder()

    # Like va sharh (eng tepada)
    like_text = t.BTN_CHAPTER_LIKED.format(likes=likes) if is_liked else t.BTN_CHAPTER_LIKE.format(likes=likes)
    builder.row(
        InlineKeyboardButton(text=like_text, callback_data=f"chapter:like:{chapter_id}"),
        InlineKeyboardButton(text=t.BTN_CHAPTER_COMMENT, callback_data=f"comment:write:chapter:{chapter_id}"),
    )
    builder.row(InlineKeyboardButton(
        text=t.BTN_CHAPTER_COMMENTS.format(count=comments_count),
        callback_data=f"comment:list:chapter:{chapter_id}:1"
    ))

    # Reyting
    builder.row(InlineKeyboardButton(
        text="⭐ Baholash" if lang == "uz" else "⭐ Оценить",
        callback_data=f"rate:manga_chapter:{chapter_id}"
    ))

    # Admin tugmasi
    if is_admin:
        builder.row(InlineKeyboardButton(
            text=t.BTN_CHAPTER_DELETE,
            callback_data=f"admin:chapter:delete:{chapter_id}"
        ))

    # Oldingi / Keyingi (matn ustida)
    nav = []
    if has_prev:
        nav.append(InlineKeyboardButton(
            text=t.BTN_CHAPTER_PREV,
            callback_data=f"chapter:prev:{chapter_id}"
        ))
    if has_next:
        nav.append(InlineKeyboardButton(
            text=t.BTN_CHAPTER_NEXT,
            callback_data=f"chapter:next:{chapter_id}"
        ))
    if nav:
        builder.row(*nav)

    builder.row(
        InlineKeyboardButton(text="🔙", callback_data=f"manga:chapters:{manga_id}:1"),
        InlineKeyboardButton(text="🏠", callback_data="main_menu"),
    )
    return builder.as_markup()


def get_chapter_start_keyboard(
    manga_id: int,
    last_chapter_number: Optional[int],
    lang: str = "uz"
) -> InlineKeyboardMarkup:
    """Bob boshlash tanlash tugmalari"""
    from locales import uz, ru
    t = uz if lang == "uz" else ru

    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(
        text=t.BTN_FROM_BEGINNING,
        callback_data=f"manga:read_from:{manga_id}:1"
    ))

    if last_chapter_number:
        builder.row(InlineKeyboardButton(
            text=t.BTN_FROM_LAST.format(number=last_chapter_number),
            callback_data=f"manga:read_from:{manga_id}:{last_chapter_number}"
        ))

    builder.row(InlineKeyboardButton(
        text=t.BTN_SELECT_NUMBER,
        callback_data=f"manga:select_chapter:{manga_id}"
    ))
    builder.row(InlineKeyboardButton(text="🔙", callback_data=f"manga:detail:{manga_id}:1"))
    return builder.as_markup()


# ==============================
# ANIME
# ==============================

def get_anime_list_keyboard(
    animes: list,
    current_page: int,
    total: int,
    lang: str = "uz"
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    for anime in animes:
        status_icon = "🟢" if anime.status == "ongoing" else "✅"
        builder.row(InlineKeyboardButton(
            text=f"🎌 {anime.title} {status_icon}",
            callback_data=f"anime:detail:{anime.id}:1"
        ))

    total_pages = max(1, math.ceil(total / config.page_size))
    nav = []
    if current_page > 1:
        nav.append(InlineKeyboardButton(text="◀️", callback_data=f"anime:list:{current_page-1}"))
    nav.append(InlineKeyboardButton(text=f"{current_page}/{total_pages}", callback_data="noop"))
    if current_page < total_pages:
        nav.append(InlineKeyboardButton(text="▶️", callback_data=f"anime:list:{current_page+1}"))
    if nav:
        builder.row(*nav)

    back_text = "🏠 Bosh menyu" if lang == "uz" else "🏠 Главное меню"
    builder.row(InlineKeyboardButton(text=back_text, callback_data="main_menu"))
    return builder.as_markup()


def get_anime_detail_keyboard(
    anime_id: int,
    is_favorite: bool,
    is_watching: bool,
    lang: str = "uz"
) -> InlineKeyboardMarkup:
    from locales import uz, ru
    t = uz if lang == "uz" else ru

    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(
        text=t.BTN_ANIME_EPISODES,
        callback_data=f"anime:episodes:{anime_id}:1"
    ))

    fav_text = t.BTN_ANIME_UNFAVORITE if is_favorite else t.BTN_ANIME_FAVORITE
    watch_text = t.BTN_ANIME_UNWATCH if is_watching else t.BTN_ANIME_WATCH

    builder.row(
        InlineKeyboardButton(text=fav_text, callback_data=f"anime:favorite:{anime_id}"),
        InlineKeyboardButton(text=watch_text, callback_data=f"anime:watch:{anime_id}"),
    )
    builder.row(InlineKeyboardButton(
        text=t.BTN_ANIME_RATE,
        callback_data=f"rate:anime:{anime_id}"
    ))
    builder.row(
        InlineKeyboardButton(text=t.BTN_BACK, callback_data="anime:list:1"),
        InlineKeyboardButton(text="🏠", callback_data="main_menu"),
    )
    return builder.as_markup()


def get_episodes_keyboard(
    anime_id: int,
    episodes: list,
    current_page: int,
    total: int,
    lang: str = "uz"
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    for ep in episodes:
        premium_icon = "💎 " if ep.is_premium else ""
        builder.row(InlineKeyboardButton(
            text=f"🎬 {premium_icon}{ep.number}-seriya",
            callback_data=f"episode:watch:{ep.id}"
        ))

    total_pages = max(1, math.ceil(total / config.page_size))
    nav = []
    if current_page > 1:
        nav.append(InlineKeyboardButton(text="◀️", callback_data=f"anime:episodes:{anime_id}:{current_page-1}"))
    nav.append(InlineKeyboardButton(text=f"{current_page}/{total_pages}", callback_data="noop"))
    if current_page < total_pages:
        nav.append(InlineKeyboardButton(text="▶️", callback_data=f"anime:episodes:{anime_id}:{current_page+1}"))
    if nav:
        builder.row(*nav)

    back_text = "🔙 Orqaga" if lang == "uz" else "🔙 Назад"
    builder.row(
        InlineKeyboardButton(text=back_text, callback_data=f"anime:detail:{anime_id}:1"),
        InlineKeyboardButton(text="🏠", callback_data="main_menu"),
    )
    return builder.as_markup()


def get_episode_watch_keyboard(
    episode_id: int,
    anime_id: int,
    likes: int,
    comments_count: int,
    is_liked: bool,
    has_prev: bool,
    has_next: bool,
    is_admin: bool = False,
    lang: str = "uz"
) -> InlineKeyboardMarkup:
    from locales import uz, ru
    t = uz if lang == "uz" else ru

    builder = InlineKeyboardBuilder()

    # Like va sharh (eng tepada)
    like_text = t.BTN_EPISODE_LIKED.format(likes=likes) if is_liked else t.BTN_EPISODE_LIKE.format(likes=likes)
    builder.row(
        InlineKeyboardButton(text=like_text, callback_data=f"episode:like:{episode_id}"),
        InlineKeyboardButton(text=t.BTN_EPISODE_COMMENT, callback_data=f"comment:write:episode:{episode_id}"),
    )
    builder.row(InlineKeyboardButton(
        text=t.BTN_EPISODE_COMMENTS.format(count=comments_count),
        callback_data=f"comment:list:episode:{episode_id}:1"
    ))
    builder.row(InlineKeyboardButton(
        text="⭐ Baholash" if lang == "uz" else "⭐ Оценить",
        callback_data=f"rate:anime_episode:{episode_id}"
    ))

    if is_admin:
        builder.row(InlineKeyboardButton(
            text=t.BTN_EPISODE_DELETE,
            callback_data=f"admin:episode:delete:{episode_id}"
        ))

    # Oldingi / Keyingi (matn ustida)
    nav = []
    if has_prev:
        nav.append(InlineKeyboardButton(
            text=t.BTN_EPISODE_PREV,
            callback_data=f"episode:prev:{episode_id}"
        ))
    if has_next:
        nav.append(InlineKeyboardButton(
            text=t.BTN_EPISODE_NEXT,
            callback_data=f"episode:next:{episode_id}"
        ))
    if nav:
        builder.row(*nav)

    builder.row(
        InlineKeyboardButton(text="🔙", callback_data=f"anime:episodes:{anime_id}:1"),
        InlineKeyboardButton(text="🏠", callback_data="main_menu"),
    )
    return builder.as_markup()


# ==============================
# TOP
# ==============================

def get_top_choose_keyboard(lang: str = "uz") -> InlineKeyboardMarkup:
    from locales import uz, ru
    t = uz if lang == "uz" else ru

    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text=t.BTN_TOP_MANGA, callback_data="top:manga:all:1"),
        InlineKeyboardButton(text=t.BTN_TOP_ANIME, callback_data="top:anime:all:1"),
    )
    builder.row(InlineKeyboardButton(text="🏠", callback_data="main_menu"))
    return builder.as_markup()


def get_top_keyboard(
    items: list,
    content_type: str,
    period: str,
    current_page: int,
    total: int,
    lang: str = "uz"
) -> InlineKeyboardMarkup:
    from locales import uz, ru
    t = uz if lang == "uz" else ru

    builder = InlineKeyboardBuilder()

    medals = ["🥇", "🥈", "🥉"]
    for i, item in enumerate(items):
        rank = (current_page - 1) * config.page_size + i + 1
        medal = medals[i] if (current_page == 1 and i < 3) else f"{rank}."
        icon = "📖" if content_type == "manga" else "🎌"
        cb = f"manga:detail:{item.id}:1" if content_type == "manga" else f"anime:detail:{item.id}:1"
        builder.row(InlineKeyboardButton(
            text=f"{medal} {icon} {item.title} ⭐{item.rating}",
            callback_data=cb
        ))

    # Davr filtri
    periods = [
        (t.BTN_PERIOD_TODAY, "today"),
        (t.BTN_PERIOD_WEEK, "week"),
        (t.BTN_PERIOD_MONTH, "month"),
        (t.BTN_PERIOD_ALL, "all"),
    ]
    period_buttons = []
    for label, p in periods:
        text = f"• {label} •" if p == period else label
        period_buttons.append(InlineKeyboardButton(
            text=text,
            callback_data=f"top:{content_type}:{p}:1"
        ))
    builder.row(*period_buttons)

    # Pagination
    total_pages = max(1, math.ceil(total / config.page_size))
    nav = []
    if current_page > 1:
        nav.append(InlineKeyboardButton(text="◀️", callback_data=f"top:{content_type}:{period}:{current_page-1}"))
    nav.append(InlineKeyboardButton(text=f"{current_page}/{total_pages}", callback_data="noop"))
    if current_page < total_pages:
        nav.append(InlineKeyboardButton(text="▶️", callback_data=f"top:{content_type}:{period}:{current_page+1}"))
    if nav:
        builder.row(*nav)

    builder.row(
        InlineKeyboardButton(text="🔙", callback_data="top:choose"),
        InlineKeyboardButton(text="🏠", callback_data="main_menu"),
    )
    return builder.as_markup()


# ==============================
# ONGOING
# ==============================

def get_ongoing_choose_keyboard(lang: str = "uz") -> InlineKeyboardMarkup:
    from locales import uz, ru
    t = uz if lang == "uz" else ru

    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text=t.BTN_ONGOING_MANGA, callback_data="ongoing:manga:1"),
        InlineKeyboardButton(text=t.BTN_ONGOING_ANIME, callback_data="ongoing:anime:1"),
    )
    builder.row(InlineKeyboardButton(text="🏠", callback_data="main_menu"))
    return builder.as_markup()


def get_ongoing_keyboard(
    items: list,
    content_type: str,
    current_page: int,
    total: int,
    lang: str = "uz"
) -> InlineKeyboardMarkup:
    from locales import uz, ru
    t = uz if lang == "uz" else ru

    builder = InlineKeyboardBuilder()

    for item in items:
        icon = "📖" if content_type == "manga" else "🎌"
        count_text = f"{item.chapters_count} bob" if content_type == "manga" else f"{item.episodes_count} seriya"
        cb = f"manga:detail:{item.id}:1" if content_type == "manga" else f"anime:detail:{item.id}:1"
        builder.row(InlineKeyboardButton(
            text=f"{icon} {item.title} ({count_text})",
            callback_data=cb
        ))

    total_pages = max(1, math.ceil(total / config.page_size))
    nav = []
    if current_page > 1:
        nav.append(InlineKeyboardButton(text="◀️", callback_data=f"ongoing:{content_type}:{current_page-1}"))
    nav.append(InlineKeyboardButton(text=f"{current_page}/{total_pages}", callback_data="noop"))
    if current_page < total_pages:
        nav.append(InlineKeyboardButton(text="▶️", callback_data=f"ongoing:{content_type}:{current_page+1}"))
    if nav:
        builder.row(*nav)

    builder.row(InlineKeyboardButton(
        text=t.BTN_WATCH_ALL,
        callback_data=f"ongoing:watch_all:{content_type}"
    ))
    builder.row(
        InlineKeyboardButton(text="🔙", callback_data="ongoing:choose"),
        InlineKeyboardButton(text="🏠", callback_data="main_menu"),
    )
    return builder.as_markup()


# ==============================
# DAVOM ETTIRISH
# ==============================

def get_continue_keyboard(
    history_items: list,
    current_page: int,
    total: int,
    lang: str = "uz"
) -> InlineKeyboardMarkup:
    from locales import uz, ru
    t = uz if lang == "uz" else ru

    builder = InlineKeyboardBuilder()

    for item in history_items:
        icon = "📖" if item.content_type == "manga" else "🎌"
        item_type = "bob" if item.content_type == "manga" else "seriya"
        if lang == "ru":
            item_type = "гл." if item.content_type == "manga" else "сер."
        builder.row(InlineKeyboardButton(
            text=f"{icon} {item.content_title} ({item.last_item_number}-{item_type})",
            callback_data=f"continue:select:{item.content_type}:{item.content_id}"
        ))

    total_pages = max(1, math.ceil(total / config.page_size))
    nav = []
    if current_page > 1:
        nav.append(InlineKeyboardButton(text="◀️", callback_data=f"continue:list:{current_page-1}"))
    nav.append(InlineKeyboardButton(text=f"{current_page}/{total_pages}", callback_data="noop"))
    if current_page < total_pages:
        nav.append(InlineKeyboardButton(text="▶️", callback_data=f"continue:list:{current_page+1}"))
    if nav:
        builder.row(*nav)

    clear_text = t.BTN_HISTORY_CLEAR
    builder.row(InlineKeyboardButton(text=clear_text, callback_data="history:clear:confirm"))
    builder.row(InlineKeyboardButton(text="🏠", callback_data="main_menu"))
    return builder.as_markup()


def get_continue_detail_keyboard(
    content_type: str,
    content_id: int,
    last_number: int,
    lang: str = "uz"
) -> InlineKeyboardMarkup:
    from locales import uz, ru
    t = uz if lang == "uz" else ru

    item_type = "bob" if content_type == "manga" else "seriya"
    if lang == "ru":
        item_type = "глава" if content_type == "manga" else "серия"

    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(
        text=t.BTN_CONTINUE_FROM_LAST.format(number=last_number, item_type=item_type),
        callback_data=f"continue:go:{content_type}:{content_id}:{last_number}"
    ))
    list_cb = f"manga:chapters:{content_id}:1" if content_type == "manga" else f"anime:episodes:{content_id}:1"
    builder.row(InlineKeyboardButton(
        text=t.BTN_CONTINUE_LIST,
        callback_data=list_cb
    ))
    builder.row(
        InlineKeyboardButton(text="🔙", callback_data="continue:list:1"),
        InlineKeyboardButton(text="🏠", callback_data="main_menu"),
    )
    return builder.as_markup()


# ==============================
# TASODIFIY
# ==============================

def get_random_choose_keyboard(lang: str = "uz") -> InlineKeyboardMarkup:
    from locales import uz, ru
    t = uz if lang == "uz" else ru

    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text=t.BTN_RANDOM_MANGA, callback_data="random:manga"),
        InlineKeyboardButton(text=t.BTN_RANDOM_ANIME, callback_data="random:anime"),
    )
    builder.row(InlineKeyboardButton(text="🏠", callback_data="main_menu"))
    return builder.as_markup()


def get_random_result_keyboard(
    content_type: str,
    content_id: int,
    lang: str = "uz"
) -> InlineKeyboardMarkup:
    from locales import uz, ru
    t = uz if lang == "uz" else ru

    builder = InlineKeyboardBuilder()

    start_text = t.BTN_MANGA_START_READ if content_type == "manga" else t.BTN_ANIME_START_WATCH
    start_cb = f"manga:chapters:{content_id}:1" if content_type == "manga" else f"anime:episodes:{content_id}:1"

    builder.row(InlineKeyboardButton(text=start_text, callback_data=start_cb))
    builder.row(
        InlineKeyboardButton(
            text=t.BTN_MANGA_FAVORITE if content_type == "manga" else t.BTN_ANIME_FAVORITE,
            callback_data=f"{content_type}:favorite:{content_id}"
        ),
        InlineKeyboardButton(
            text=t.BTN_MANGA_WATCH if content_type == "manga" else t.BTN_ANIME_WATCH,
            callback_data=f"{content_type}:watch:{content_id}"
        ),
    )
    builder.row(InlineKeyboardButton(
        text=t.BTN_RANDOM_AGAIN,
        callback_data=f"random:{content_type}"
    ))
    builder.row(InlineKeyboardButton(text="🏠", callback_data="main_menu"))
    return builder.as_markup()


# ==============================
# IZLASH
# ==============================

def get_search_results_keyboard(
    manga_results: list,
    anime_results: list,
    lang: str = "uz"
) -> InlineKeyboardMarkup:
    from locales import uz, ru
    t = uz if lang == "uz" else ru

    builder = InlineKeyboardBuilder()

    for manga in manga_results:
        builder.row(InlineKeyboardButton(
            text=f"📖 {manga.title}",
            callback_data=f"manga:detail:{manga.id}:1"
        ))

    for anime in anime_results:
        builder.row(InlineKeyboardButton(
            text=f"🎌 {anime.title}",
            callback_data=f"anime:detail:{anime.id}:1"
        ))

    builder.row(InlineKeyboardButton(
        text=t.BTN_SEARCH_AGAIN,
        callback_data="search:again"
    ))
    builder.row(InlineKeyboardButton(text="🏠", callback_data="main_menu"))
    return builder.as_markup()


# ==============================
# SEVIMLILAR
# ==============================

def get_favorites_keyboard(
    favorites_with_content: list,
    current_page: int,
    total: int,
    filter_type: str = "all",
    lang: str = "uz"
) -> InlineKeyboardMarkup:
    from locales import uz, ru
    t = uz if lang == "uz" else ru

    builder = InlineKeyboardBuilder()

    # Filter
    filters = [
        (t.BTN_FAV_ALL, "all"),
        (t.BTN_FAV_MANGA, "manga"),
        (t.BTN_FAV_ANIME, "anime"),
    ]
    filter_buttons = []
    for label, ft in filters:
        text = f"• {label} •" if ft == filter_type else label
        filter_buttons.append(InlineKeyboardButton(
            text=text,
            callback_data=f"favorites:list:{ft}:1"
        ))
    builder.row(*filter_buttons)

    for fav, content in favorites_with_content:
        icon = "📖" if fav.content_type == "manga" else "🎌"
        cb = f"{fav.content_type}:detail:{fav.content_id}:1"
        builder.row(InlineKeyboardButton(
            text=f"{icon} {content.title}",
            callback_data=cb
        ))

    total_pages = max(1, math.ceil(total / config.page_size))
    nav = []
    if current_page > 1:
        nav.append(InlineKeyboardButton(text="◀️", callback_data=f"favorites:list:{filter_type}:{current_page-1}"))
    nav.append(InlineKeyboardButton(text=f"{current_page}/{total_pages}", callback_data="noop"))
    if current_page < total_pages:
        nav.append(InlineKeyboardButton(text="▶️", callback_data=f"favorites:list:{filter_type}:{current_page+1}"))
    if nav:
        builder.row(*nav)

    builder.row(InlineKeyboardButton(
        text=t.BTN_FAV_CLEAR,
        callback_data="favorites:clear:confirm"
    ))
    builder.row(InlineKeyboardButton(text="🏠", callback_data="main_menu"))
    return builder.as_markup()


# ==============================
# BILDIRISHNOMALAR
# ==============================

def get_notifications_keyboard(
    notifications_with_content: list,
    current_page: int,
    total: int,
    lang: str = "uz"
) -> InlineKeyboardMarkup:
    from locales import uz, ru
    t = uz if lang == "uz" else ru

    builder = InlineKeyboardBuilder()

    for notif, content in notifications_with_content:
        icon = "📖" if notif.content_type == "manga" else "🎌"
        cb = f"{notif.content_type}:detail:{notif.content_id}:1"
        watch_icon = "🔔" if notif.is_active else "🔕"
        builder.row(InlineKeyboardButton(
            text=f"{watch_icon} {icon} {content.title}",
            callback_data=cb
        ))

    total_pages = max(1, math.ceil(total / config.page_size))
    nav = []
    if current_page > 1:
        nav.append(InlineKeyboardButton(text="◀️", callback_data=f"notifications:list:{current_page-1}"))
    nav.append(InlineKeyboardButton(text=f"{current_page}/{total_pages}", callback_data="noop"))
    if current_page < total_pages:
        nav.append(InlineKeyboardButton(text="▶️", callback_data=f"notifications:list:{current_page+1}"))
    if nav:
        builder.row(*nav)

    builder.row(
        InlineKeyboardButton(text=t.BTN_NOTIF_SETTINGS, callback_data="notifications:settings"),
        InlineKeyboardButton(text=t.BTN_NOTIF_CLEAR, callback_data="notifications:clear:confirm"),
    )
    builder.row(InlineKeyboardButton(text="🏠", callback_data="main_menu"))
    return builder.as_markup()


def get_notif_settings_keyboard(lang: str = "uz") -> InlineKeyboardMarkup:
    from locales import uz, ru
    t = uz if lang == "uz" else ru

    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(
        text=t.BTN_NOTIF_TOGGLE,
        callback_data="notifications:toggle"
    ))
    builder.row(
        InlineKeyboardButton(text=t.BTN_NOTIF_IMMEDIATE, callback_data="notifications:time:immediate"),
        InlineKeyboardButton(text=t.BTN_NOTIF_CUSTOM, callback_data="notifications:time:custom"),
    )
    builder.row(
        InlineKeyboardButton(text="🔙", callback_data="notifications:list:1"),
        InlineKeyboardButton(text="🏠", callback_data="main_menu"),
    )
    return builder.as_markup()


# ==============================
# PROFIL
# ==============================

def get_profile_keyboard(lang: str = "uz") -> InlineKeyboardMarkup:
    from locales import uz, ru
    t = uz if lang == "uz" else ru

    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(
        text=t.BTN_PROFILE_REFERRAL,
        callback_data="profile:referral"
    ))
    builder.row(
        InlineKeyboardButton(text=t.BTN_PROFILE_SETTINGS, callback_data="profile:settings"),
        InlineKeyboardButton(text=t.BTN_PROFILE_LANGUAGE, callback_data="profile:language"),
    )
    builder.row(InlineKeyboardButton(
        text=t.BTN_PROFILE_GET_PREMIUM,
        callback_data="premium:info"
    ))
    builder.row(InlineKeyboardButton(
        text=t.BTN_PROFILE_DELETE,
        callback_data="profile:delete:confirm"
    ))
    builder.row(InlineKeyboardButton(text="🏠", callback_data="main_menu"))
    return builder.as_markup()


def get_referral_keyboard(link: str, lang: str = "uz") -> InlineKeyboardMarkup:
    from locales import uz, ru
    t = uz if lang == "uz" else ru

    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(
        text=t.BTN_REFERRAL_SHARE,
        switch_inline_query=link
    ))
    builder.row(InlineKeyboardButton(
        text="🔙", callback_data="profile:main"
    ))
    return builder.as_markup()


# ==============================
# PREMIUM
# ==============================

def get_premium_keyboard(is_premium: bool, lang: str = "uz") -> InlineKeyboardMarkup:
    from locales import uz, ru
    t = uz if lang == "uz" else ru

    builder = InlineKeyboardBuilder()

    if is_premium:
        builder.row(InlineKeyboardButton(
            text=t.BTN_PREMIUM_EXTEND,
            callback_data="premium:select_duration"
        ))
    else:
        builder.row(InlineKeyboardButton(
            text=t.BTN_PREMIUM_1M.format(price=config.premium.price_1_month),
            callback_data="premium:select:30"
        ))
        builder.row(InlineKeyboardButton(
            text=t.BTN_PREMIUM_3M.format(price=config.premium.price_3_month),
            callback_data="premium:select:90"
        ))
        builder.row(InlineKeyboardButton(
            text=t.BTN_PREMIUM_1Y.format(price=config.premium.price_1_year),
            callback_data="premium:select:365"
        ))
        builder.row(InlineKeyboardButton(
            text=t.BTN_PROMO_CODE,
            callback_data="promo:enter"
        ))

    builder.row(InlineKeyboardButton(text="🏠", callback_data="main_menu"))
    return builder.as_markup()


def get_payment_keyboard(duration_days: int, lang: str = "uz") -> InlineKeyboardMarkup:
    from locales import uz, ru
    t = uz if lang == "uz" else ru

    stars_map = {30: config.premium.stars_1_month, 90: config.premium.stars_3_month, 365: config.premium.stars_1_year}
    stars = stars_map.get(duration_days, config.premium.stars_1_month)

    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(
        text=t.BTN_PAY_STARS.format(stars=stars),
        callback_data=f"pay:stars:{duration_days}"
    ))
    builder.row(
        InlineKeyboardButton(text=t.BTN_PAY_CLICK, callback_data=f"pay:click:{duration_days}"),
        InlineKeyboardButton(text=t.BTN_PAY_PAYME, callback_data=f"pay:payme:{duration_days}"),
    )
    builder.row(
        InlineKeyboardButton(text="🔙", callback_data="premium:info"),
        InlineKeyboardButton(text="🏠", callback_data="main_menu"),
    )
    return builder.as_markup()


# ==============================
# REYTING
# ==============================

def get_rating_keyboard(content_type: str, content_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="⭐", callback_data=f"rating:{content_type}:{content_id}:1"),
        InlineKeyboardButton(text="⭐⭐", callback_data=f"rating:{content_type}:{content_id}:2"),
        InlineKeyboardButton(text="⭐⭐⭐", callback_data=f"rating:{content_type}:{content_id}:3"),
        InlineKeyboardButton(text="⭐⭐⭐⭐", callback_data=f"rating:{content_type}:{content_id}:4"),
        InlineKeyboardButton(text="⭐⭐⭐⭐⭐", callback_data=f"rating:{content_type}:{content_id}:5"),
    )
    builder.row(InlineKeyboardButton(text="❌", callback_data="rating:cancel"))
    return builder.as_markup()


# ==============================
# SHARHLAR
# ==============================

def get_comments_keyboard(
    comments: list,
    content_type: str,
    content_id: int,
    current_page: int,
    total: int,
    is_admin: bool = False,
    lang: str = "uz"
) -> InlineKeyboardMarkup:
    from locales import uz, ru
    t = uz if lang == "uz" else ru

    builder = InlineKeyboardBuilder()

    for comment in comments:
        if comment.is_spoiler:
            text = t.COMMENT_SPOILER
        else:
            text = comment.text[:40] + "..." if len(comment.text) > 40 else comment.text

        builder.row(InlineKeyboardButton(
            text=text,
            callback_data=f"comment:view:{comment.id}"
        ))

    total_pages = max(1, math.ceil(total / config.page_size))
    nav = []
    if current_page > 1:
        nav.append(InlineKeyboardButton(
            text="◀️",
            callback_data=f"comment:list:{content_type}:{content_id}:{current_page-1}"
        ))
    nav.append(InlineKeyboardButton(text=f"{current_page}/{total_pages}", callback_data="noop"))
    if current_page < total_pages:
        nav.append(InlineKeyboardButton(
            text="▶️",
            callback_data=f"comment:list:{content_type}:{content_id}:{current_page+1}"
        ))
    if nav:
        builder.row(*nav)

    builder.row(InlineKeyboardButton(
        text=t.BTN_CHAPTER_COMMENT if content_type == "chapter" else t.BTN_EPISODE_COMMENT,
        callback_data=f"comment:write:{content_type}:{content_id}"
    ))
    builder.row(InlineKeyboardButton(text="🔙", callback_data=f"chapter:read:{content_id}" if content_type == "chapter" else f"episode:watch:{content_id}"))
    return builder.as_markup()


def get_comment_view_keyboard(
    comment_id: int,
    likes: int,
    dislikes: int,
    is_own: bool,
    is_admin: bool,
    lang: str = "uz"
) -> InlineKeyboardMarkup:
    from locales import uz, ru
    t = uz if lang == "uz" else ru

    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text=t.BTN_COMMENT_LIKE.format(count=likes),
            callback_data=f"comment:like:{comment_id}"
        ),
        InlineKeyboardButton(
            text=t.BTN_COMMENT_DISLIKE.format(count=dislikes),
            callback_data=f"comment:dislike:{comment_id}"
        ),
        InlineKeyboardButton(
            text=t.BTN_COMMENT_REPORT,
            callback_data=f"comment:report:{comment_id}"
        ),
    )

    if is_own or is_admin:
        builder.row(InlineKeyboardButton(
            text=t.BTN_COMMENT_DELETE,
            callback_data=f"comment:delete:{comment_id}"
        ))

    builder.row(InlineKeyboardButton(text="🔙", callback_data="noop"))
    return builder.as_markup()


# ==============================
# ADMIN PANEL
# ==============================

def get_admin_panel_keyboard(level: str, lang: str = "uz") -> InlineKeyboardMarkup:
    from locales import uz, ru
    t = uz if lang == "uz" else ru

    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(
        text=t.BTN_ADMIN_CONTENT,
        callback_data="admin:content"
    ))
    builder.row(
        InlineKeyboardButton(text=t.BTN_ADMIN_USERS, callback_data="admin:users"),
        InlineKeyboardButton(text=t.BTN_ADMIN_PREMIUM, callback_data="admin:premium"),
    )
    builder.row(
        InlineKeyboardButton(text=t.BTN_ADMIN_BROADCAST, callback_data="admin:broadcast"),
        InlineKeyboardButton(text=t.BTN_ADMIN_STATS, callback_data="admin:stats"),
    )
    builder.row(
        InlineKeyboardButton(text=t.BTN_ADMIN_CHANNELS, callback_data="admin:channels"),
        InlineKeyboardButton(text=t.BTN_ADMIN_SETTINGS, callback_data="admin:settings"),
    )

    if level in ("president", "head"):
        builder.row(
            InlineKeyboardButton(text=t.BTN_ADMIN_BACKUP, callback_data="admin:backup"),
            InlineKeyboardButton(text=t.BTN_ADMIN_LOGS, callback_data="admin:logs"),
        )

    if level == "president":
        builder.row(InlineKeyboardButton(
            text=t.BTN_ADMIN_ADMINS,
            callback_data="admin:admins"
        ))

    builder.row(InlineKeyboardButton(text="🏠", callback_data="main_menu"))
    return builder.as_markup()


def get_content_manage_keyboard(lang: str = "uz") -> InlineKeyboardMarkup:
    from locales import uz, ru
    t = uz if lang == "uz" else ru

    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text=t.BTN_ADMIN_MANGA, callback_data="admin:manga"),
        InlineKeyboardButton(text=t.BTN_ADMIN_ANIME, callback_data="admin:anime"),
    )
    builder.row(InlineKeyboardButton(text="🔙", callback_data="admin:panel"))
    return builder.as_markup()


def get_manga_manage_keyboard(lang: str = "uz") -> InlineKeyboardMarkup:
    from locales import uz, ru
    t = uz if lang == "uz" else ru

    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text=t.BTN_ADD_MANGA, callback_data="admin:manga:add"))
    builder.row(
        InlineKeyboardButton(text=t.BTN_ADD_CHAPTER, callback_data="admin:chapter:add"),
        InlineKeyboardButton(text=t.BTN_DELETE_CHAPTER, callback_data="admin:chapter:delete"),
    )
    builder.row(
        InlineKeyboardButton(text=t.BTN_EDIT_MANGA, callback_data="admin:manga:edit"),
        InlineKeyboardButton(text=t.BTN_DELETE_MANGA, callback_data="admin:manga:delete"),
    )
    builder.row(InlineKeyboardButton(text=t.BTN_ALL_MANGA_LIST, callback_data="admin:manga:list:1"))
    builder.row(InlineKeyboardButton(text="🔙", callback_data="admin:content"))
    return builder.as_markup()


def get_anime_manage_keyboard(lang: str = "uz") -> InlineKeyboardMarkup:
    from locales import uz, ru
    t = uz if lang == "uz" else ru

    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text=t.BTN_ADD_ANIME, callback_data="admin:anime:add"))
    builder.row(
        InlineKeyboardButton(text=t.BTN_ADD_EPISODE, callback_data="admin:episode:add"),
        InlineKeyboardButton(text=t.BTN_DELETE_EPISODE, callback_data="admin:episode:delete"),
    )
    builder.row(
        InlineKeyboardButton(text="📝 Anime tahrirlash" if lang == "uz" else "📝 Редактировать", callback_data="admin:anime:edit"),
        InlineKeyboardButton(text=t.BTN_DELETE_ANIME, callback_data="admin:anime:delete"),
    )
    builder.row(InlineKeyboardButton(text=t.BTN_ALL_ANIME_LIST, callback_data="admin:anime:list:1"))
    builder.row(InlineKeyboardButton(text="🔙", callback_data="admin:content"))
    return builder.as_markup()


def get_genres_keyboard(selected: list = None, lang: str = "uz") -> InlineKeyboardMarkup:
    """Janr tanlash tugmalari (ko'p tanlash mumkin)"""
    from config import GENRES
    selected = selected or []

    builder = InlineKeyboardBuilder()
    for genre in GENRES:
        is_selected = genre in selected
        text = f"✅ {genre}" if is_selected else genre
        builder.row(InlineKeyboardButton(
            text=text,
            callback_data=f"genre:toggle:{genre}"
        ))

    confirm_text = "✅ Tasdiqlash" if lang == "uz" else "✅ Подтвердить"
    builder.row(InlineKeyboardButton(text=confirm_text, callback_data="genre:confirm"))
    return builder.as_markup()


def get_status_keyboard(lang: str = "uz") -> InlineKeyboardMarkup:
    """Holat tanlash"""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="🟢 Ongoing", callback_data="status:ongoing"),
        InlineKeyboardButton(text="✅ Tugagan", callback_data="status:completed"),
    )
    builder.row(InlineKeyboardButton(text="📝 Draft", callback_data="status:draft"))
    return builder.as_markup()


def get_chapter_confirm_keyboard(lang: str = "uz") -> InlineKeyboardMarkup:
    """Bob qo'shish tasdiqlash"""
    from locales import uz, ru
    t = uz if lang == "uz" else ru

    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text=t.BTN_POST_NOW, callback_data="chapter:post:now"),
        InlineKeyboardButton(text=t.BTN_POST_NO, callback_data="chapter:post:no"),
    )
    builder.row(InlineKeyboardButton(text=t.BTN_CANCEL, callback_data="admin:chapter:cancel"))
    return builder.as_markup()


def get_admin_user_keyboard(user_id: int, is_blocked: bool, is_premium: bool, lang: str = "uz") -> InlineKeyboardMarkup:
    """Admin foydalanuvchi tugmalari"""
    from locales import uz, ru
    t = uz if lang == "uz" else ru

    builder = InlineKeyboardBuilder()

    if is_premium:
        builder.row(InlineKeyboardButton(
            text=t.BTN_REMOVE_PREMIUM,
            callback_data=f"admin:user:remove_premium:{user_id}"
        ))
    else:
        builder.row(InlineKeyboardButton(
            text=t.BTN_GIVE_PREMIUM,
            callback_data=f"admin:user:give_premium:{user_id}"
        ))

    builder.row(
        InlineKeyboardButton(text=t.BTN_WARN_USER, callback_data=f"admin:user:warn:{user_id}"),
        InlineKeyboardButton(
            text=t.BTN_UNBLOCK_USER if is_blocked else t.BTN_BLOCK_USER,
            callback_data=f"admin:user:{'unblock' if is_blocked else 'block'}:{user_id}"
        ),
    )
    builder.row(InlineKeyboardButton(
        text=t.BTN_MESSAGE_USER,
        callback_data=f"admin:user:message:{user_id}"
    ))
    builder.row(InlineKeyboardButton(text="🔙", callback_data="admin:users"))
    return builder.as_markup()


def get_premium_duration_keyboard(lang: str = "uz") -> InlineKeyboardMarkup:
    """Premium berish muddati tanlash"""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="30 kun", callback_data="admin:give_premium:30"),
        InlineKeyboardButton(text="90 kun", callback_data="admin:give_premium:90"),
        InlineKeyboardButton(text="365 kun", callback_data="admin:give_premium:365"),
    )
    builder.row(InlineKeyboardButton(
        text="🔢 O'zim belgilash" if lang == "uz" else "🔢 Указать вручную",
        callback_data="admin:give_premium:custom"
    ))
    builder.row(InlineKeyboardButton(text="🔙", callback_data="admin:users"))
    return builder.as_markup()


def get_broadcast_keyboard(
    total_all: int,
    total_premium: int,
    total_today: int,
    lang: str = "uz"
) -> InlineKeyboardMarkup:
    from locales import uz, ru
    t = uz if lang == "uz" else ru

    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(
        text=t.BTN_BROADCAST_ALL.format(count=total_all),
        callback_data="broadcast:target:all"
    ))
    builder.row(InlineKeyboardButton(
        text=t.BTN_BROADCAST_PREMIUM.format(count=total_premium),
        callback_data="broadcast:target:premium"
    ))
    builder.row(InlineKeyboardButton(
        text=t.BTN_BROADCAST_TODAY.format(count=total_today),
        callback_data="broadcast:target:today"
    ))
    builder.row(InlineKeyboardButton(
        text=t.BTN_BROADCAST_ONE,
        callback_data="broadcast:target:one"
    ))
    builder.row(InlineKeyboardButton(text="🔙", callback_data="admin:panel"))
    return builder.as_markup()


def get_broadcast_confirm_keyboard(count: int, lang: str = "uz") -> InlineKeyboardMarkup:
    from locales import uz, ru
    t = uz if lang == "uz" else ru

    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text=t.BTN_BROADCAST_SEND,
            callback_data="broadcast:send"
        ),
        InlineKeyboardButton(
            text=t.BTN_BROADCAST_EDIT,
            callback_data="broadcast:edit"
        ),
    )
    builder.row(InlineKeyboardButton(text=t.BTN_CANCEL, callback_data="admin:panel"))
    return builder.as_markup()


def get_stats_period_keyboard(lang: str = "uz") -> InlineKeyboardMarkup:
    from locales import uz, ru
    t = uz if lang == "uz" else ru

    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text=t.BTN_STATS_TODAY, callback_data="stats:today"),
        InlineKeyboardButton(text=t.BTN_STATS_WEEK, callback_data="stats:week"),
    )
    builder.row(
        InlineKeyboardButton(text=t.BTN_STATS_MONTH, callback_data="stats:month"),
        InlineKeyboardButton(text=t.BTN_STATS_ALL, callback_data="stats:all"),
    )
    builder.row(InlineKeyboardButton(text="🔙", callback_data="admin:panel"))
    return builder.as_markup()


def get_backup_keyboard(lang: str = "uz") -> InlineKeyboardMarkup:
    from locales import uz, ru
    t = uz if lang == "uz" else ru

    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text=t.BTN_BACKUP_MANUAL, callback_data="backup:manual"))
    builder.row(
        InlineKeyboardButton(text=t.BTN_BACKUP_HISTORY, callback_data="backup:history"),
        InlineKeyboardButton(text=t.BTN_BACKUP_RESTORE, callback_data="backup:restore:confirm"),
    )
    builder.row(InlineKeyboardButton(text=t.BTN_BACKUP_SETTINGS, callback_data="backup:settings"))
    builder.row(InlineKeyboardButton(text="🔙", callback_data="admin:panel"))
    return builder.as_markup()


def get_backup_type_keyboard(lang: str = "uz") -> InlineKeyboardMarkup:
    from locales import uz, ru
    t = uz if lang == "uz" else ru

    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text=t.BTN_BACKUP_FULL, callback_data="backup:type:full"))
    builder.row(
        InlineKeyboardButton(text=t.BTN_BACKUP_CONTENT, callback_data="backup:type:content"),
        InlineKeyboardButton(text=t.BTN_BACKUP_USERS, callback_data="backup:type:users"),
    )
    builder.row(InlineKeyboardButton(text=t.BTN_BACKUP_SETTINGS_ONLY, callback_data="backup:type:settings"))
    builder.row(InlineKeyboardButton(text="🔙", callback_data="admin:backup"))
    return builder.as_markup()


def get_admins_keyboard(lang: str = "uz") -> InlineKeyboardMarkup:
    from locales import uz, ru
    t = uz if lang == "uz" else ru

    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text=t.BTN_ADD_HEAD_ADMIN, callback_data="admin:admins:add:head"),
        InlineKeyboardButton(text=t.BTN_ADD_WORKER_ADMIN, callback_data="admin:admins:add:worker"),
    )
    builder.row(
        InlineKeyboardButton(text=t.BTN_ADMIN_LIST, callback_data="admin:admins:list"),
        InlineKeyboardButton(text=t.BTN_REMOVE_ADMIN, callback_data="admin:admins:remove"),
    )
    builder.row(InlineKeyboardButton(
        text=t.BTN_CHANGE_HEAD_ADMIN,
        callback_data="admin:admins:change_head"
    ))
    builder.row(InlineKeyboardButton(text="🔙", callback_data="admin:panel"))
    return builder.as_markup()


def get_logs_keyboard(lang: str = "uz") -> InlineKeyboardMarkup:
    from locales import uz, ru
    t = uz if lang == "uz" else ru

    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text=t.BTN_LOGS_ADMIN, callback_data="logs:admin:1"),
        InlineKeyboardButton(text=t.BTN_LOGS_SECURITY, callback_data="logs:security:1"),
    )
    builder.row(
        InlineKeyboardButton(text=t.BTN_LOGS_PREMIUM, callback_data="logs:premium:1"),
        InlineKeyboardButton(text=t.BTN_LOGS_ERRORS, callback_data="logs:errors:1"),
    )
    builder.row(InlineKeyboardButton(text=t.BTN_LOGS_EXPORT, callback_data="logs:export"))
    builder.row(InlineKeyboardButton(text="🔙", callback_data="admin:panel"))
    return builder.as_markup()


def get_payment_admin_keyboard(payment_id: int, lang: str = "uz") -> InlineKeyboardMarkup:
    """Admin to'lovni tasdiqlash/rad etish"""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="✅ Tasdiqlash" if lang == "uz" else "✅ Подтвердить",
            callback_data=f"admin:payment:confirm:{payment_id}"
        ),
        InlineKeyboardButton(
            text="❌ Rad etish" if lang == "uz" else "❌ Отклонить",
            callback_data=f"admin:payment:reject:{payment_id}"
        ),
    )
    return builder.as_markup()


def get_confirm_keyboard(
    confirm_cb: str,
    cancel_cb: str,
    lang: str = "uz"
) -> InlineKeyboardMarkup:
    """Universal tasdiqlash tugmalari"""
    yes_text = "✅ Ha, tasdiqlash" if lang == "uz" else "✅ Да, подтвердить"
    no_text = "❌ Yo'q, bekor qilish" if lang == "uz" else "❌ Нет, отмена"

    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text=yes_text, callback_data=confirm_cb),
        InlineKeyboardButton(text=no_text, callback_data=cancel_cb),
    )
    return builder.as_markup()


def get_channel_post_keyboard(
    content_type: str,
    content_id: int,
    bot_username: str,
    lang: str = "uz"
) -> InlineKeyboardMarkup:
    """Kanal post tugmalari"""
    from locales import uz, ru
    t = uz if lang == "uz" else ru

    read_text = t.BTN_CHANNEL_READ if content_type == "manga" else t.BTN_CHANNEL_WATCH
    deep_link = f"https://t.me/{bot_username}?start={content_type}_{content_id}"

    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text=read_text, url=deep_link),
        InlineKeyboardButton(text=t.BTN_CHANNEL_BOT, url=f"https://t.me/{bot_username}"),
    )
    return builder.as_markup()


def get_head_admin_change_confirm_keyboard(
    new_user_id: int,
    lang: str = "uz"
) -> InlineKeyboardMarkup:
    """Bosh adminni almashtirish tasdiqlash — president adminga yuboriladi"""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="✅ Ha, almashtir" if lang == "uz" else "✅ Да, заменить",
            callback_data=f"admin:admins:confirm_change:{new_user_id}"
        ),
        InlineKeyboardButton(
            text="❌ Yo'q" if lang == "uz" else "❌ Нет",
            callback_data="admin:admins:cancel_change"
        ),
    )
    return builder.as_markup()


def noop_keyboard() -> InlineKeyboardMarkup:
    """Bo'sh inline keyboard (hech narsa qilmaydigan)"""
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="​", callback_data="noop"))
    return builder.as_markup()
