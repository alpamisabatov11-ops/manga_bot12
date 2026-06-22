"""
users.py — Foydalanuvchilar boshqaruvi (admin)
Qidiruv, premium berish/olish, warn, blok, xabar yuborish
"""

import logging
from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.filters import StateFilter

from database import UserDB, AdminDB
from keyboards.inline_kb import (
    get_admin_user_keyboard, get_premium_duration_keyboard, get_confirm_keyboard
)
from keyboards.main_kb import get_cancel_keyboard, get_admin_main_keyboard
from utils.helpers import format_date, format_number
from config import config, AdminLevel

logger = logging.getLogger(__name__)
router = Router(name="admin_users")


@router.callback_query(F.data == "admin:premium")
async def premium_management_menu(callback: CallbackQuery, t, lang: str, is_admin: bool):
    """💎 Premium boshqaruvi — asosiy admin panel menyusi"""
    if not is_admin:
        await callback.answer(t.ERROR_PERMISSION_DENIED, show_alert=True)
        return

    premium_ids = await UserDB.get_premium_ids()
    stats = await UserDB.get_stats()

    text = (
        f"💎 <b>Premium boshqaruvi</b>\n\n"
        f"Hozirgi premium foydalanuvchilar: <b>{len(premium_ids)}</b> ta"
    )

    from keyboards.inline_kb import InlineKeyboardBuilder, InlineKeyboardButton
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(
        text="➕ Premium berish" if lang == "uz" else "➕ Выдать Premium",
        callback_data="admin:users:search"
    ))
    builder.row(InlineKeyboardButton(
        text=t.BTN_PREMIUM_USERS,
        callback_data="admin:users:premium:1"
    ))
    builder.row(InlineKeyboardButton(
        text="🎁 Promo-kod yaratish" if lang == "uz" else "🎁 Создать промокод",
        callback_data="admin:promo:create"
    ))
    builder.row(InlineKeyboardButton(text="🔙", callback_data="admin:panel"))

    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer(text, reply_markup=builder.as_markup(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data == "admin:promo:create")
async def promo_create_start(callback: CallbackQuery, t, state: FSMContext):
    await state.set_state("admin:promo_code")
    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer(
        "🎁 Promo-kod nomini yozing:\n(masalan: MANGA2026)",
        reply_markup=get_cancel_keyboard()
    )
    await callback.answer()


@router.message(StateFilter("admin:promo_code"), F.text.in_(["❌ Bekor qilish", "❌ Отмена"]))
async def promo_create_cancel(message: Message, t, lang: str, state: FSMContext):
    await state.clear()
    await message.answer(t.MAIN_MENU, reply_markup=get_admin_main_keyboard(lang))


@router.message(StateFilter("admin:promo_code"))
async def promo_create_code(message: Message, t, state: FSMContext):
    code = message.text.strip().upper()
    await state.update_data(promo_code=code)
    await state.set_state("admin:promo_days")
    await message.answer("📅 Necha kunlik premium berasiz? (son kiriting):")


@router.message(StateFilter("admin:promo_days"))
async def promo_create_days(message: Message, db_user, t, lang: str, state: FSMContext):
    if not message.text.isdigit():
        await message.answer("❌ Faqat son kiriting!")
        return

    days = int(message.text)
    data = await state.get_data()
    code = data.get("promo_code")
    await state.clear()

    from database import PromoCodeDB
    promo = await PromoCodeDB.create(
        code=code,
        duration_days=days,
        max_uses=1,
        created_by=db_user.id,
    )

    text = (
        f"✅ Promo-kod yaratildi!\n\n"
        f"🎁 Kod: <code>{promo.code}</code>\n"
        f"⏳ Premium: {days} kun\n"
        f"🔢 Ishlatish: 1 marta"
    )
    await message.answer(text, reply_markup=get_admin_main_keyboard(lang), parse_mode="HTML")


@router.callback_query(F.data == "admin:users")
async def users_menu(callback: CallbackQuery, t, lang: str, is_admin: bool):
    if not is_admin:
        await callback.answer(t.ERROR_PERMISSION_DENIED, show_alert=True)
        return

    stats = await UserDB.get_stats()
    text = t.USERS_MENU.format(
        total=format_number(stats["total"]),
        premium=format_number(stats["premium"]),
        blocked=format_number(stats["blocked"]),
    )

    from keyboards.inline_kb import InlineKeyboardBuilder, InlineKeyboardButton
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text=t.BTN_SEARCH_USER, callback_data="admin:users:search"))
    builder.row(
        InlineKeyboardButton(text=t.BTN_PREMIUM_USERS, callback_data="admin:users:premium:1"),
        InlineKeyboardButton(text=t.BTN_BLOCKED_USERS, callback_data="admin:users:blocked:1"),
    )
    builder.row(InlineKeyboardButton(text=t.BTN_NEW_TODAY, callback_data="admin:users:today:1"))
    builder.row(InlineKeyboardButton(text="🔙", callback_data="admin:panel"))

    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer(text, reply_markup=builder.as_markup())
    await callback.answer()


@router.callback_query(F.data == "admin:users:search")
async def search_user_start(callback: CallbackQuery, t, state: FSMContext):
    await state.set_state("admin:search_user")
    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer(t.SEARCH_USER_PROMPT, reply_markup=get_cancel_keyboard())
    await callback.answer()


@router.message(StateFilter("admin:search_user"), F.text.in_(["❌ Bekor qilish", "❌ Отмена"]))
async def search_user_cancel(message: Message, t, lang: str, state: FSMContext):
    await state.clear()
    await message.answer(t.MAIN_MENU, reply_markup=get_admin_main_keyboard(lang))


@router.message(StateFilter("admin:search_user"))
async def search_user_query(message: Message, t, lang: str, state: FSMContext):
    query = message.text.strip()
    await state.clear()

    # Avval to'g'ridan-to'g'ri ID bo'yicha tekshirish
    user = None
    if query.isdigit():
        user = await UserDB.get(int(query))

    if not user:
        results = await UserDB.search(query, limit=5)
        if not results:
            await message.answer(t.USER_NOT_FOUND, reply_markup=get_admin_main_keyboard(lang))
            return
        user = results[0]

    await show_user_detail(message, user, t, lang)


async def show_user_detail(event, user, t, lang: str):
    from database import ReadHistory, get_session, select, func, and_

    async with get_session() as session:
        manga_q = await session.execute(
            select(func.count(ReadHistory.id)).where(
                and_(ReadHistory.user_id == user.id, ReadHistory.content_type == "manga")
            )
        )
        manga_count = manga_q.scalar() or 0

        anime_q = await session.execute(
            select(func.count(ReadHistory.id)).where(
                and_(ReadHistory.user_id == user.id, ReadHistory.content_type == "anime")
            )
        )
        anime_count = anime_q.scalar() or 0

    from config import LANGUAGES
    lang_label = LANGUAGES.get(user.language, "🇺🇿 O'zbek")

    premium_text = "❌"
    if user.is_premium and user.premium_until:
        premium_text = f"✅ ({format_date(user.premium_until, lang)} gacha)"

    text = t.USER_DETAIL.format(
        name=user.full_name,
        user_id=user.id,
        username=f"@{user.username}" if user.username else "N/A",
        created=format_date(user.created_at, lang),
        language=lang_label,
        premium=premium_text,
        warns=user.warns,
        max_warns=config.max_warns,
        blocked="✅" if user.is_blocked else "❌",
        manga_count=manga_count,
        anime_count=anime_count,
        comments=0,
    )

    kb = get_admin_user_keyboard(user.id, user.is_blocked, user.is_premium, lang)

    if isinstance(event, Message):
        await event.answer(text, reply_markup=kb)
    else:
        await event.message.answer(text, reply_markup=kb)


@router.callback_query(F.data.startswith("admin:user:give_premium:"))
async def give_premium_start(callback: CallbackQuery, t, lang: str, state: FSMContext):
    user_id = int(callback.data.split(":")[3])
    user = await UserDB.get(user_id)
    if not user:
        await callback.answer(t.USER_NOT_FOUND, show_alert=True)
        return

    await state.update_data(premium_target_user_id=user_id)

    text = t.GIVE_PREMIUM_SELECT.format(name=user.full_name)
    kb = get_premium_duration_keyboard(lang)
    await callback.message.edit_text(text, reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data.startswith("admin:give_premium:"))
async def give_premium_duration(callback: CallbackQuery, db_user, t, lang: str, state: FSMContext, admin_level: str):
    parts = callback.data.split(":")
    duration_param = parts[2]

    # Kim uchun premium berilayotgani — oldingi xabardan user_id ni olish kerak
    # State orqali saqlaymiz
    data = await state.get_data()
    target_user_id = data.get("premium_target_user_id")

    if not target_user_id:
        # Callback orqali user_id state ga saqlanmagan bo'lsa, xabar matnidan/state dan olish kerak
        # Bu yerda oddiy yechim: avvalgi bosqichda saqlangan bo'lishi kerak
        await callback.answer(t.ERROR_GENERAL, show_alert=True)
        return

    if duration_param == "custom":
        await state.set_state("admin:custom_premium_days")
        await callback.message.edit_text(t.ENTER_PREMIUM_DAYS)
        await callback.answer()
        return

    days = int(duration_param)
    user = await UserDB.get(target_user_id)
    await UserDB.set_premium(target_user_id, days)
    await state.clear()

    await AdminDB.log_action(
        admin_id=db_user.id,
        admin_level=admin_level,
        action="give_premium",
        details=f"{days} kun",
        target_id=target_user_id,
    )

    text = t.PREMIUM_GIVEN.format(name=user.full_name if user else target_user_id, days=days)
    await callback.message.edit_text(text)
    await callback.answer()

    # Foydalanuvchiga xabar
    try:
        from locales import uz, ru
        user_t = uz if user.language == "uz" else ru
        from datetime import datetime
        activated_text = user_t.PREMIUM_ACTIVATED.format(
            start=format_date(datetime.utcnow(), user.language),
            end=format_date(user.premium_until, user.language),
            hours=config.premium.early_access_hours,
        )
        await callback.bot.send_message(target_user_id, activated_text, parse_mode="HTML")
    except Exception as e:
        logger.error(f"Premium xabar yuborishda xato: {e}")



@router.message(StateFilter("admin:custom_premium_days"))
async def custom_premium_days(message: Message, db_user, t, lang: str, state: FSMContext, admin_level: str):
    if not message.text.isdigit():
        await message.answer("❌ Faqat son kiriting!")
        return

    days = int(message.text)
    data = await state.get_data()
    target_user_id = data.get("premium_target_user_id")
    await state.clear()

    if not target_user_id:
        await message.answer(t.ERROR_GENERAL, reply_markup=get_admin_main_keyboard(lang))
        return

    user = await UserDB.get(target_user_id)
    await UserDB.set_premium(target_user_id, days)

    await AdminDB.log_action(
        admin_id=db_user.id, admin_level=admin_level, action="give_premium",
        details=f"{days} kun (custom)", target_id=target_user_id,
    )

    text = t.PREMIUM_GIVEN.format(name=user.full_name if user else target_user_id, days=days)
    await message.answer(text, reply_markup=get_admin_main_keyboard(lang))


@router.callback_query(F.data.startswith("admin:user:remove_premium:"))
async def remove_premium(callback: CallbackQuery, db_user, t, admin_level: str):
    user_id = int(callback.data.split(":")[3])
    user = await UserDB.get(user_id)
    await UserDB.remove_premium(user_id)

    await AdminDB.log_action(
        admin_id=db_user.id, admin_level=admin_level, action="remove_premium", target_id=user_id,
    )

    text = t.PREMIUM_REMOVED.format(name=user.full_name if user else user_id)
    await callback.message.edit_text(text)
    await callback.answer()


@router.callback_query(F.data.startswith("admin:user:warn:"))
async def warn_user(callback: CallbackQuery, db_user, t, lang: str, admin_level: str, bot: Bot):
    user_id = int(callback.data.split(":")[3])
    warns = await UserDB.add_warn(user_id)

    await AdminDB.log_action(
        admin_id=db_user.id, admin_level=admin_level, action="warn", target_id=user_id,
    )

    text = t.USER_WARNED.format(warns=warns, max=config.max_warns)
    await callback.answer(text, show_alert=True)

    user = await UserDB.get(user_id)
    if user:
        kb = get_admin_user_keyboard(user_id, user.is_blocked, user.is_premium, lang)
        try:
            await callback.message.edit_reply_markup(reply_markup=kb)
        except Exception:
            pass

        # Foydalanuvchiga xabar berish
        try:
            from locales import uz, ru
            user_t = uz if user.language == "uz" else ru
            if user.is_blocked:
                warn_msg = (
                    f"🚫 Siz {config.max_warns} marta ogohlantirilganingiz uchun bloklandingiz.\n\n"
                    f"Murojaat uchun: @MangaAdmin_username"
                    if user.language == "uz" else
                    f"🚫 Вы заблокированы после {config.max_warns} предупреждений.\n\n"
                    f"По вопросам: @MangaAdmin_username"
                )
            else:
                warn_msg = (
                    f"⚠️ Sizga ogohlantirish berildi! ({warns}/{config.max_warns})\n\n"
                    f"Qoidabuzarlik davom etsa, siz bloklanishingiz mumkin."
                    if user.language == "uz" else
                    f"⚠️ Вам выдано предупреждение! ({warns}/{config.max_warns})\n\n"
                    f"При повторном нарушении вы будете заблокированы."
                )
            await bot.send_message(user_id, warn_msg)
        except Exception as e:
            logger.error(f"Warn xabarini yuborishda xato: {e}")


@router.callback_query(F.data.startswith("admin:user:block:"))
async def block_user(callback: CallbackQuery, db_user, t, lang: str, admin_level: str):
    user_id = int(callback.data.split(":")[3])
    await UserDB.block(user_id)

    await AdminDB.log_action(
        admin_id=db_user.id, admin_level=admin_level, action="block", target_id=user_id,
    )

    await callback.answer(t.USER_BLOCKED, show_alert=True)

    user = await UserDB.get(user_id)
    kb = get_admin_user_keyboard(user_id, True, user.is_premium if user else False, lang)
    try:
        await callback.message.edit_reply_markup(reply_markup=kb)
    except Exception:
        pass


@router.callback_query(F.data.startswith("admin:user:unblock:"))
async def unblock_user(callback: CallbackQuery, db_user, t, lang: str, admin_level: str):
    user_id = int(callback.data.split(":")[3])
    await UserDB.unblock(user_id)

    await AdminDB.log_action(
        admin_id=db_user.id, admin_level=admin_level, action="unblock", target_id=user_id,
    )

    await callback.answer(t.USER_UNBLOCKED, show_alert=True)

    user = await UserDB.get(user_id)
    kb = get_admin_user_keyboard(user_id, False, user.is_premium if user else False, lang)
    try:
        await callback.message.edit_reply_markup(reply_markup=kb)
    except Exception:
        pass


@router.callback_query(F.data.startswith("admin:user:message:"))
async def message_user_start(callback: CallbackQuery, t, state: FSMContext):
    user_id = int(callback.data.split(":")[3])
    await state.update_data(message_target_user_id=user_id)
    await state.set_state("admin:message_user_text")

    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer("✉️ Xabar matnini yozing:", reply_markup=get_cancel_keyboard())
    await callback.answer()


@router.message(StateFilter("admin:message_user_text"), F.text.in_(["❌ Bekor qilish", "❌ Отмена"]))
async def message_user_cancel(message: Message, t, lang: str, state: FSMContext):
    await state.clear()
    await message.answer(t.MAIN_MENU, reply_markup=get_admin_main_keyboard(lang))


@router.message(StateFilter("admin:message_user_text"))
async def message_user_send(message: Message, t, lang: str, state: FSMContext, bot: Bot):
    data = await state.get_data()
    target_user_id = data.get("message_target_user_id")
    await state.clear()

    if not target_user_id:
        await message.answer(t.ERROR_GENERAL, reply_markup=get_admin_main_keyboard(lang))
        return

    try:
        await bot.send_message(
            target_user_id,
            f"📩 <b>Admin xabari:</b>\n\n{message.text}",
            parse_mode="HTML",
        )
        await message.answer("✅ Xabar yuborildi!", reply_markup=get_admin_main_keyboard(lang))
    except Exception as e:
        logger.error(f"Foydalanuvchiga xabar yuborishda xato: {e}")
        await message.answer("❌ Xabar yuborilmadi (foydalanuvchi botni bloklagan)", reply_markup=get_admin_main_keyboard(lang))


# Ro'yxat ko'rinishlari (premium/blocked/today)
@router.callback_query(F.data.startswith("admin:users:premium:"))
async def premium_users_list(callback: CallbackQuery, t, lang: str):
    page = int(callback.data.split(":")[3])
    ids = await UserDB.get_premium_ids()

    from keyboards.inline_kb import InlineKeyboardBuilder, InlineKeyboardButton
    builder = InlineKeyboardBuilder()

    page_size = config.page_size
    start = (page - 1) * page_size
    page_ids = ids[start:start + page_size]

    for uid in page_ids:
        user = await UserDB.get(uid)
        if user:
            builder.row(InlineKeyboardButton(
                text=f"💎 {user.full_name}",
                callback_data=f"admin:users:detail:{uid}"
            ))

    builder.row(InlineKeyboardButton(text="🔙", callback_data="admin:users"))

    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer(f"💎 Premium foydalanuvchilar: {len(ids)} ta", reply_markup=builder.as_markup())
    await callback.answer()


@router.callback_query(F.data.startswith("admin:users:detail:"))
async def users_detail_from_list(callback: CallbackQuery, t, lang: str):
    user_id = int(callback.data.split(":")[3])
    user = await UserDB.get(user_id)
    if not user:
        await callback.answer(t.USER_NOT_FOUND, show_alert=True)
        return

    try:
        await callback.message.delete()
    except Exception:
        pass
    await show_user_detail(callback, user, t, lang)
    await callback.answer()
