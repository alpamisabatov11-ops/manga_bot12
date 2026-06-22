"""
start.py — /start, til tanlash, majburiy obuna tekshirish
"""

import logging
from aiogram import Router, F, Bot
from aiogram.filters import Command, CommandStart
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.filters import StateFilter

from database import UserDB, AdminDB
from keyboards.main_kb import get_main_keyboard, get_admin_main_keyboard, get_language_keyboard
from keyboards.inline_kb import get_language_inline_keyboard
from utils.helpers import send_or_edit

logger = logging.getLogger(__name__)
router = Router(name="start")


@router.message(CommandStart())
async def cmd_start(message: Message, db_user, t, lang: str, is_admin: bool, admin_level: str, state: FSMContext, is_new_user: bool = False):
    await state.clear()

    # Deep link parametrini tekshirish (manga_X, anime_X, ref_X)
    args = message.text.split(maxsplit=1)
    deep_param = args[1] if len(args) > 1 else None

    name = message.from_user.full_name

    # Birinchi marta kirgan foydalanuvchi — avval til tanlashni so'raymiz
    if is_new_user:
        # Deep link parametrini keyinroq ishlatish uchun state'da saqlaymiz
        if deep_param:
            await state.update_data(pending_deep_link=deep_param)
        await message.answer(t.CHOOSE_LANGUAGE, reply_markup=get_language_inline_keyboard())
        return

    kb = get_admin_main_keyboard(lang) if is_admin else get_main_keyboard(lang)

    await message.answer(
        t.WELCOME.format(name=name),
        reply_markup=kb,
    )

    # Deep link orqali kirgan bo'lsa — to'g'ridan-to'g'ri kontentga o'tish
    if deep_param:
        await handle_deep_link(message, deep_param, lang)


async def handle_deep_link(message: Message, param: str, lang: str):
    """Deep link orqali manga/anime ga o'tish: manga_257, anime_15, ref_xxxxx"""
    from database import MangaDB, AnimeDB
    from keyboards.inline_kb import get_manga_detail_keyboard, get_anime_detail_keyboard
    from utils.helpers import build_manga_caption, build_anime_caption

    if param.startswith("manga_"):
        try:
            manga_id = int(param.replace("manga_", ""))
            manga = await MangaDB.get(manga_id)
            if manga:
                caption = build_manga_caption(manga, lang=lang)
                kb = get_manga_detail_keyboard(manga_id, False, False, lang)
                if manga.cover_file_id:
                    await message.answer_photo(manga.cover_file_id, caption=caption, reply_markup=kb)
                else:
                    await message.answer(caption, reply_markup=kb)
        except ValueError:
            pass

    elif param.startswith("anime_"):
        try:
            anime_id = int(param.replace("anime_", ""))
            anime = await AnimeDB.get(anime_id)
            if anime:
                caption = build_anime_caption(anime, lang=lang)
                kb = get_anime_detail_keyboard(anime_id, False, False, lang)
                if anime.cover_file_id:
                    await message.answer_photo(anime.cover_file_id, caption=caption, reply_markup=kb)
                else:
                    await message.answer(caption, reply_markup=kb)
        except ValueError:
            pass


@router.message(Command("help"))
async def cmd_help(message: Message, t):
    await message.answer(t.HELP_TEXT)


@router.callback_query(F.data == "check_subscription")
async def check_subscription_callback(callback: CallbackQuery, db_user, t, lang: str, bot: Bot):
    """Obuna tekshirish tugmasi"""
    from config import config
    from database import SettingsDB

    required_channels = await SettingsDB.get("required_channels", "")
    channels = [ch.strip() for ch in required_channels.split(",") if ch.strip()] if required_channels else config.channel.required_channels

    if not channels:
        await callback.answer()
        await callback.message.delete()
        kb = get_main_keyboard(lang)
        await callback.message.answer(t.SUBSCRIPTION_SUCCESS, reply_markup=kb)
        return

    unsubscribed = []
    for channel in channels:
        try:
            member = await bot.get_chat_member(chat_id=channel, user_id=db_user.id)
            if member.status in ("left", "kicked", "restricted"):
                unsubscribed.append(channel)
        except Exception as e:
            logger.warning(f"Kanal tekshirishda xato {channel}: {e}")

    if unsubscribed:
        await callback.answer(t.SUBSCRIPTION_FAILED, show_alert=True)
        return

    await callback.answer()
    await callback.message.delete()
    kb = get_main_keyboard(lang)
    await callback.message.answer(t.SUBSCRIPTION_SUCCESS, reply_markup=kb)


# ==============================
# TIL TANLASH
# ==============================

@router.message(F.text.in_(["🌐 Til", "🌐 Язык"]))
async def language_menu(message: Message, t, lang: str):
    await message.answer(t.CHOOSE_LANGUAGE, reply_markup=get_language_inline_keyboard())


@router.callback_query(F.data == "profile:language")
async def language_from_profile(callback: CallbackQuery, t, lang: str):
    await callback.message.edit_text(t.CHOOSE_LANGUAGE, reply_markup=get_language_inline_keyboard())
    await callback.answer()


@router.message(F.text.in_(["🇺🇿 O'zbek", "🇷🇺 Русский"]))
async def set_language_text(message: Message, db_user):
    lang = "uz" if "O'zbek" in message.text else "ru"
    await UserDB.update_language(db_user.id, lang)

    from locales import uz, ru
    t = uz if lang == "uz" else ru

    admin_level = await AdminDB.get_level(db_user.id)
    kb = get_admin_main_keyboard(lang) if admin_level else get_main_keyboard(lang)

    await message.answer(t.LANGUAGE_CHANGED, reply_markup=kb)


@router.callback_query(F.data.startswith("lang:"))
async def set_language_callback(callback: CallbackQuery, db_user, state: FSMContext, is_new_user: bool = False):
    lang = callback.data.split(":")[1]
    await UserDB.update_language(db_user.id, lang)

    from locales import uz, ru
    t = uz if lang == "uz" else ru

    admin_level = await AdminDB.get_level(db_user.id)
    kb = get_admin_main_keyboard(lang) if admin_level else get_main_keyboard(lang)

    try:
        await callback.message.delete()
    except Exception:
        pass

    if is_new_user:
        # Birinchi marta til tanlagan foydalanuvchi — xush kelibsiz xabari
        name = callback.from_user.full_name
        await callback.message.answer(t.WELCOME.format(name=name), reply_markup=kb)
    else:
        await callback.message.answer(t.LANGUAGE_CHANGED, reply_markup=kb)

    # Agar oldin deep link orqali kirgan bo'lsa (manga_X, anime_X), endi ko'rsatamiz
    data = await state.get_data()
    pending_deep_link = data.get("pending_deep_link")
    if pending_deep_link:
        await state.clear()
        await handle_deep_link(callback.message, pending_deep_link, lang)

    await callback.answer()


# ==============================
# BOSH MENYU
# ==============================

@router.callback_query(F.data == "main_menu")
async def main_menu_callback(callback: CallbackQuery, t, lang: str, is_admin: bool):
    kb = get_admin_main_keyboard(lang) if is_admin else get_main_keyboard(lang)
    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer(t.MAIN_MENU, reply_markup=kb)
    await callback.answer()


@router.message(F.text.in_(["🏠 Bosh menyu", "🏠 Главное меню"]))
async def main_menu_text(message: Message, t, lang: str, is_admin: bool, state: FSMContext):
    await state.clear()
    kb = get_admin_main_keyboard(lang) if is_admin else get_main_keyboard(lang)
    await message.answer(t.MAIN_MENU, reply_markup=kb)


@router.callback_query(F.data == "noop")
async def noop_callback(callback: CallbackQuery):
    await callback.answer()


# ==============================
# FEEDBACK
# ==============================

@router.message(F.text.in_(["📩 Feedback / Aloqa", "📩 Обратная связь"]))
async def feedback_start(message: Message, t, state: FSMContext):
    from keyboards.main_kb import get_cancel_keyboard
    await message.answer(t.FEEDBACK_PROMPT, reply_markup=get_cancel_keyboard())
    await state.set_state("feedback:waiting")


@router.message(StateFilter("feedback:waiting"), F.text.in_(["❌ Bekor qilish", "❌ Отмена"]))
async def feedback_cancel(message: Message, t, lang: str, is_admin: bool, state: FSMContext):
    await state.clear()
    kb = get_admin_main_keyboard(lang) if is_admin else get_main_keyboard(lang)
    await message.answer(t.MAIN_MENU, reply_markup=kb)


@router.message(StateFilter("feedback:waiting"))
async def feedback_received(message: Message, db_user, t, lang: str, is_admin: bool, state: FSMContext, bot: Bot):
    from config import config

    await state.clear()
    kb = get_admin_main_keyboard(lang) if is_admin else get_main_keyboard(lang)
    await message.answer(t.FEEDBACK_SENT, reply_markup=kb)

    # Adminga yuborish
    try:
        admin_text = (
            f"📩 <b>Yangi Feedback</b>\n\n"
            f"👤 {db_user.full_name} (@{db_user.username or 'N/A'})\n"
            f"🆔 <code>{db_user.id}</code>\n\n"
            f"💬 {message.text}"
        )
        await bot.send_message(config.admin.president_id, admin_text, parse_mode="HTML")
    except Exception as e:
        logger.error(f"Feedback yuborishda xato: {e}")
