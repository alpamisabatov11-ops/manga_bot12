"""
main_kb.py — Asosiy menyu tugmalari
"""

from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from aiogram.utils.keyboard import ReplyKeyboardBuilder


def get_main_keyboard(lang: str = "uz") -> ReplyKeyboardMarkup:
    """Asosiy menyu klaviaturasi"""
    from locales import uz, ru
    t = uz if lang == "uz" else ru

    builder = ReplyKeyboardBuilder()
    builder.row(
        KeyboardButton(text=t.BTN_MANGA),
        KeyboardButton(text=t.BTN_ANIME),
    )
    builder.row(
        KeyboardButton(text=t.BTN_TOP),
        KeyboardButton(text=t.BTN_ONGOING),
    )
    builder.row(
        KeyboardButton(text="🎲 Tasodifiy" if lang == "uz" else "🎲 Случайное"),
        KeyboardButton(text=t.BTN_CONTINUE),
    )
    builder.row(
        KeyboardButton(text=t.BTN_SEARCH),
        KeyboardButton(text=t.BTN_FAVORITES),
    )
    builder.row(
        KeyboardButton(text=t.BTN_HISTORY),
        KeyboardButton(text=t.BTN_NOTIFICATIONS),
    )
    builder.row(
        KeyboardButton(text=t.BTN_PROFILE),
        KeyboardButton(text=t.BTN_LANGUAGE),
    )
    builder.row(
        KeyboardButton(text=t.BTN_PREMIUM),
    )

    return builder.as_markup(resize_keyboard=True)


def get_admin_main_keyboard(lang: str = "uz") -> ReplyKeyboardMarkup:
    """Admin uchun asosiy menyu (Admin Panel tugmasi bilan)"""
    from locales import uz, ru
    t = uz if lang == "uz" else ru

    builder = ReplyKeyboardBuilder()
    builder.row(
        KeyboardButton(text=t.BTN_MANGA),
        KeyboardButton(text=t.BTN_ANIME),
    )
    builder.row(
        KeyboardButton(text=t.BTN_TOP),
        KeyboardButton(text=t.BTN_ONGOING),
    )
    builder.row(
        KeyboardButton(text="🎲 Tasodifiy" if lang == "uz" else "🎲 Случайное"),
        KeyboardButton(text=t.BTN_CONTINUE),
    )
    builder.row(
        KeyboardButton(text=t.BTN_SEARCH),
        KeyboardButton(text=t.BTN_FAVORITES),
    )
    builder.row(
        KeyboardButton(text=t.BTN_HISTORY),
        KeyboardButton(text=t.BTN_NOTIFICATIONS),
    )
    builder.row(
        KeyboardButton(text=t.BTN_PROFILE),
        KeyboardButton(text=t.BTN_LANGUAGE),
    )
    builder.row(
        KeyboardButton(text=t.BTN_PREMIUM),
    )
    builder.row(
        KeyboardButton(text="👑 Admin Panel" if lang == "uz" else "👑 Админ Панель"),
    )

    return builder.as_markup(resize_keyboard=True)


def get_cancel_keyboard(lang: str = "uz") -> ReplyKeyboardMarkup:
    """Bekor qilish tugmasi"""
    from locales import uz, ru
    t = uz if lang == "uz" else ru

    builder = ReplyKeyboardBuilder()
    builder.row(KeyboardButton(text=t.BTN_CANCEL))
    return builder.as_markup(resize_keyboard=True)


def get_skip_cancel_keyboard(lang: str = "uz") -> ReplyKeyboardMarkup:
    """O'tkazib yuborish va bekor qilish"""
    from locales import uz, ru
    t = uz if lang == "uz" else ru

    builder = ReplyKeyboardBuilder()
    builder.row(
        KeyboardButton(text=t.BTN_SKIP),
        KeyboardButton(text=t.BTN_CANCEL),
    )
    return builder.as_markup(resize_keyboard=True)


def get_yes_no_keyboard(lang: str = "uz") -> ReplyKeyboardMarkup:
    """Ha / Yo'q tugmalari"""
    from locales import uz, ru
    t = uz if lang == "uz" else ru

    builder = ReplyKeyboardBuilder()
    builder.row(
        KeyboardButton(text=t.BTN_YES),
        KeyboardButton(text=t.BTN_NO),
    )
    return builder.as_markup(resize_keyboard=True)


def get_language_keyboard() -> ReplyKeyboardMarkup:
    """Til tanlash klaviaturasi"""
    builder = ReplyKeyboardBuilder()
    builder.row(
        KeyboardButton(text="🇺🇿 O'zbek"),
        KeyboardButton(text="🇷🇺 Русский"),
    )
    return builder.as_markup(resize_keyboard=True)
