"""
settings.py — Bot sozlamalari (admin)
Hamma sozlamalar DB da saqlanadi, Render kerak emas.
"""

import logging
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.filters import StateFilter

from database import SettingsDB, AdminDB
from keyboards.main_kb import get_cancel_keyboard, get_admin_main_keyboard
from config import config

logger = logging.getLogger(__name__)
router = Router(name="admin_settings")


# ==============================
# YORDAMCHI FUNKSIYA
# ==============================

async def get_setting(key: str, default: str) -> str:
    val = await SettingsDB.get(key, "")
    return val if val else default


# ==============================
# ASOSIY SOZLAMALAR MENYUSI
# ==============================

@router.callback_query(F.data == "admin:settings")
async def settings_menu(callback: CallbackQuery, t, lang: str, is_admin: bool):
    if not is_admin:
        await callback.answer(t.ERROR_PERMISSION_DENIED, show_alert=True)
        return

    from keyboards.inline_kb import InlineKeyboardBuilder, InlineKeyboardButton
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(
        text="💎 Premium narxlari" if lang == "uz" else "💎 Цены Premium",
        callback_data="settings:premium"
    ))
    builder.row(InlineKeyboardButton(
        text="💳 Karta raqami" if lang == "uz" else "💳 Номер карты",
        callback_data="settings:card"
    ))
    builder.row(InlineKeyboardButton(
        text="📢 Kanal sozlamalari" if lang == "uz" else "📢 Настройки канала",
        callback_data="settings:channels"
    ))
    builder.row(InlineKeyboardButton(
        text="🎁 Referal sozlamalari" if lang == "uz" else "🎁 Настройки реферала",
        callback_data="settings:referral"
    ))
    builder.row(InlineKeyboardButton(
        text="🛡 Anti-flood" if lang == "uz" else "🛡 Анти-флуд",
        callback_data="settings:antiflood"
    ))
    builder.row(InlineKeyboardButton(
        text="🔧 Texnik ishlar" if lang == "uz" else "🔧 Тех. работы",
        callback_data="settings:maintenance"
    ))
    builder.row(InlineKeyboardButton(text="🔙", callback_data="admin:panel"))

    try:
        await callback.message.edit_text(
            "⚙️ <b>Bot sozlamalari</b>" if lang == "uz" else "⚙️ <b>Настройки бота</b>",
            reply_markup=builder.as_markup(),
            parse_mode="HTML"
        )
    except Exception:
        await callback.message.answer(
            "⚙️ <b>Bot sozlamalari</b>" if lang == "uz" else "⚙️ <b>Настройки бота</b>",
            reply_markup=builder.as_markup(),
            parse_mode="HTML"
        )
    await callback.answer()


# ==============================
# PREMIUM NARXLARI
# ==============================

@router.callback_query(F.data == "settings:premium")
async def premium_settings(callback: CallbackQuery, lang: str):
    p1 = await get_setting("premium_price_1m", str(config.premium.price_1_month))
    p3 = await get_setting("premium_price_3m", str(config.premium.price_3_month))
    p12 = await get_setting("premium_price_1y", str(config.premium.price_1_year))
    s1 = await get_setting("premium_stars_1m", str(config.premium.stars_1_month))
    s3 = await get_setting("premium_stars_3m", str(config.premium.stars_3_month))
    s12 = await get_setting("premium_stars_1y", str(config.premium.stars_1_year))
    early = await get_setting("premium_early_hours", str(config.premium.early_access_hours))
    trial = await get_setting("premium_trial_days", str(config.premium.trial_days))

    text = (
        f"💎 <b>Premium sozlamalari</b>\n\n"
        f"💰 1 oy: <b>{p1} so'm</b> | ⭐ {s1} Stars\n"
        f"💰 3 oy: <b>{p3} so'm</b> | ⭐ {s3} Stars\n"
        f"💰 1 yil: <b>{p12} so'm</b> | ⭐ {s12} Stars\n\n"
        f"⏰ Erta kirish: <b>{early} soat</b>\n"
        f"🎁 Trial: <b>{trial} kun</b>"
    ) if lang == "uz" else (
        f"💎 <b>Настройки Premium</b>\n\n"
        f"💰 1 месяц: <b>{p1} сум</b> | ⭐ {s1} Stars\n"
        f"💰 3 месяца: <b>{p3} сум</b> | ⭐ {s3} Stars\n"
        f"💰 1 год: <b>{p12} сум</b> | ⭐ {s12} Stars\n\n"
        f"⏰ Ранний доступ: <b>{early} ч</b>\n"
        f"🎁 Пробный: <b>{trial} дн</b>"
    )

    from keyboards.inline_kb import InlineKeyboardBuilder, InlineKeyboardButton
    builder = InlineKeyboardBuilder()
    items = [
        ("💰 1 oy narxi" if lang == "uz" else "💰 Цена 1 мес", "settings:premium:price_1m"),
        ("💰 3 oy narxi" if lang == "uz" else "💰 Цена 3 мес", "settings:premium:price_3m"),
        ("💰 1 yil narxi" if lang == "uz" else "💰 Цена 1 год", "settings:premium:price_1y"),
        ("⭐ 1 oy Stars" , "settings:premium:stars_1m"),
        ("⭐ 3 oy Stars" , "settings:premium:stars_3m"),
        ("⭐ 1 yil Stars", "settings:premium:stars_1y"),
        ("⏰ Erta kirish soati" if lang == "uz" else "⏰ Ранний доступ", "settings:premium:early_hours"),
        ("🎁 Trial kunlar" if lang == "uz" else "🎁 Пробный период", "settings:premium:trial_days"),
    ]
    for label, cb in items:
        builder.row(InlineKeyboardButton(text=label, callback_data=cb))
    builder.row(InlineKeyboardButton(text="🔙", callback_data="admin:settings"))

    await callback.message.edit_text(text, reply_markup=builder.as_markup(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data.startswith("settings:premium:"))
async def premium_setting_edit(callback: CallbackQuery, state: FSMContext, lang: str):
    field = callback.data.split(":")[2]

    labels = {
        "price_1m": ("1 oy narxi (so'm)", "Цена за 1 месяц (сум)"),
        "price_3m": ("3 oy narxi (so'm)", "Цена за 3 месяца (сум)"),
        "price_1y": ("1 yil narxi (so'm)", "Цена за 1 год (сум)"),
        "stars_1m": ("1 oy uchun Stars soni", "Stars за 1 месяц"),
        "stars_3m": ("3 oy uchun Stars soni", "Stars за 3 месяца"),
        "stars_1y": ("1 yil uchun Stars soni", "Stars за 1 год"),
        "early_hours": ("Erta kirish soati (masalan: 24)", "Часов раннего доступа (напр: 24)"),
        "trial_days": ("Trial kunlar soni (masalan: 3)", "Дней пробного периода (напр: 3)"),
    }

    label = labels.get(field, ("Yangi qiymat", "Новое значение"))
    text = f"✏️ {label[0] if lang == 'uz' else label[1]} yozing:" if lang == "uz" else f"✏️ Введите {label[1]}:"

    await state.set_state(f"settings:premium:{field}")
    await state.update_data(field=f"premium_{field}")
    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer(text, reply_markup=get_cancel_keyboard())
    await callback.answer()


@router.message(StateFilter(
    "settings:premium:price_1m", "settings:premium:price_3m", "settings:premium:price_1y",
    "settings:premium:stars_1m", "settings:premium:stars_3m", "settings:premium:stars_1y",
    "settings:premium:early_hours", "settings:premium:trial_days"
), F.text.in_(["❌ Bekor qilish", "❌ Отмена"]))
async def premium_setting_cancel(message: Message, t, lang: str, state: FSMContext):
    await state.clear()
    await message.answer(t.MAIN_MENU, reply_markup=get_admin_main_keyboard(lang))


@router.message(StateFilter(
    "settings:premium:price_1m", "settings:premium:price_3m", "settings:premium:price_1y",
    "settings:premium:stars_1m", "settings:premium:stars_3m", "settings:premium:stars_1y",
    "settings:premium:early_hours", "settings:premium:trial_days"
))
async def premium_setting_save(message: Message, db_user, t, lang: str, state: FSMContext, admin_level: str):
    value = message.text.strip()
    if not value.isdigit():
        await message.answer("❌ Faqat raqam kiriting!" if lang == "uz" else "❌ Введите только число!")
        return

    data = await state.get_data()
    key = data.get("field", "")
    await SettingsDB.set(key, value, db_user.id)
    await state.clear()

    await AdminDB.log_action(admin_id=db_user.id, admin_level=admin_level, action=f"update_{key}", details=value)
    await message.answer(
        f"✅ Yangilandi: <b>{value}</b>" if lang == "uz" else f"✅ Обновлено: <b>{value}</b>",
        reply_markup=get_admin_main_keyboard(lang),
        parse_mode="HTML"
    )


# ==============================
# KARTA RAQAMI
# ==============================

@router.callback_query(F.data == "settings:card")
async def card_settings(callback: CallbackQuery, lang: str):
    card = await get_setting("payment_card_number", "Sozlanmagan")
    card_name = await get_setting("payment_card_name", "")

    text = (
        f"💳 <b>To'lov karta sozlamalari</b>\n\n"
        f"Karta raqami: <code>{card}</code>\n"
        f"Karta egasi: <b>{card_name or '—'}</b>\n\n"
        f"<i>Foydalanuvchilar premium uchun to'lov qilganda shu karta ko'rsatiladi</i>"
    ) if lang == "uz" else (
        f"💳 <b>Настройки карты оплаты</b>\n\n"
        f"Номер карты: <code>{card}</code>\n"
        f"Владелец: <b>{card_name or '—'}</b>\n\n"
        f"<i>Эта карта показывается пользователям при оплате Premium</i>"
    )

    from keyboards.inline_kb import InlineKeyboardBuilder, InlineKeyboardButton
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(
        text="✏️ Karta raqamini o'zgartirish" if lang == "uz" else "✏️ Изменить номер карты",
        callback_data="settings:card:number"
    ))
    builder.row(InlineKeyboardButton(
        text="✏️ Karta egasini o'zgartirish" if lang == "uz" else "✏️ Изменить имя владельца",
        callback_data="settings:card:name"
    ))
    builder.row(InlineKeyboardButton(text="🔙", callback_data="admin:settings"))

    await callback.message.edit_text(text, reply_markup=builder.as_markup(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data.in_(["settings:card:number", "settings:card:name"]))
async def card_edit_start(callback: CallbackQuery, state: FSMContext, lang: str):
    field = callback.data.split(":")[2]
    if field == "number":
        text = "💳 Yangi karta raqamini yozing:\nMasalan: <code>8600 1234 5678 9012</code>" if lang == "uz" else "💳 Введите новый номер карты:\nНапр: <code>8600 1234 5678 9012</code>"
        await state.set_state("settings:card:number")
    else:
        text = "👤 Karta egasining ismini yozing:" if lang == "uz" else "👤 Введите имя владельца карты:"
        await state.set_state("settings:card:name")

    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer(text, reply_markup=get_cancel_keyboard(), parse_mode="HTML")
    await callback.answer()


@router.message(StateFilter("settings:card:number", "settings:card:name"),
                F.text.in_(["❌ Bekor qilish", "❌ Отмена"]))
async def card_edit_cancel(message: Message, t, lang: str, state: FSMContext):
    await state.clear()
    await message.answer(t.MAIN_MENU, reply_markup=get_admin_main_keyboard(lang))


@router.message(StateFilter("settings:card:number", "settings:card:name"))
async def card_edit_save(message: Message, db_user, t, lang: str, state: FSMContext, admin_level: str):
    current_state = await state.get_state()
    value = message.text.strip()

    if "number" in current_state:
        key = "payment_card_number"
    else:
        key = "payment_card_name"

    await SettingsDB.set(key, value, db_user.id)
    await state.clear()
    await AdminDB.log_action(admin_id=db_user.id, admin_level=admin_level, action=f"update_{key}", details=value)
    await message.answer(
        f"✅ Yangilandi!" if lang == "uz" else f"✅ Обновлено!",
        reply_markup=get_admin_main_keyboard(lang)
    )


# ==============================
# KANAL SOZLAMALARI
# ==============================

@router.callback_query(F.data.in_(["settings:channels", "admin:channels"]))
async def channels_settings(callback: CallbackQuery, lang: str):
    post_channel = await get_setting("post_channel_id", "Sozlanmagan")
    req_channels = await get_setting("required_channels", "Hech qaysi")

    text = (
        f"📢 <b>Kanal sozlamalari</b>\n\n"
        f"📌 Post kanalі: <code>{post_channel}</code>\n"
        f"🔒 Majburiy obuna: <code>{req_channels}</code>"
    ) if lang == "uz" else (
        f"📢 <b>Настройки каналов</b>\n\n"
        f"📌 Канал постов: <code>{post_channel}</code>\n"
        f"🔒 Обязательная подписка: <code>{req_channels}</code>"
    )

    from keyboards.inline_kb import InlineKeyboardBuilder, InlineKeyboardButton
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(
        text="📌 Post kanalini o'zgartirish" if lang == "uz" else "📌 Изменить канал постов",
        callback_data="settings:post_channel:edit"
    ))
    builder.row(InlineKeyboardButton(
        text="✏️ Obuna kanallarini o'zgartirish" if lang == "uz" else "✏️ Изменить каналы подписки",
        callback_data="settings:channels:edit"
    ))
    builder.row(InlineKeyboardButton(
        text="🗑 Obuna kanallarini tozalash" if lang == "uz" else "🗑 Очистить каналы подписки",
        callback_data="settings:channels:clear"
    ))
    builder.row(InlineKeyboardButton(text="🔙", callback_data="admin:settings"))

    try:
        await callback.message.edit_text(text, reply_markup=builder.as_markup(), parse_mode="HTML")
    except Exception:
        await callback.message.answer(text, reply_markup=builder.as_markup(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data == "settings:post_channel:edit")
async def post_channel_edit_start(callback: CallbackQuery, state: FSMContext, lang: str):
    await state.set_state("settings:waiting_post_channel")
    try:
        await callback.message.delete()
    except Exception:
        pass
    text = (
        "📌 Post kanalining ID sini yozing:\nMasalan: <code>-1001234567890</code>\n\n"
        "Kanal ID ni bilish uchun @userinfobot ga forward qiling."
    ) if lang == "uz" else (
        "📌 Введите ID канала:\nНапр: <code>-1001234567890</code>\n\n"
        "Чтобы узнать ID, перешлите сообщение в @userinfobot."
    )
    await callback.message.answer(text, reply_markup=get_cancel_keyboard(), parse_mode="HTML")
    await callback.answer()


@router.message(StateFilter("settings:waiting_post_channel"), F.text.in_(["❌ Bekor qilish", "❌ Отмена"]))
async def post_channel_cancel(message: Message, t, lang: str, state: FSMContext):
    await state.clear()
    await message.answer(t.MAIN_MENU, reply_markup=get_admin_main_keyboard(lang))


@router.message(StateFilter("settings:waiting_post_channel"))
async def post_channel_save(message: Message, db_user, t, lang: str, state: FSMContext, admin_level: str):
    channel_id = message.text.strip()
    if not (channel_id.startswith("@") or (channel_id.startswith("-100") and channel_id[4:].isdigit())):
        await message.answer(
            "❌ Noto'g'ri format! Masalan: <code>-1001234567890</code>" if lang == "uz"
            else "❌ Неверный формат! Напр: <code>-1001234567890</code>",
            parse_mode="HTML"
        )
        return
    await SettingsDB.set("post_channel_id", channel_id, db_user.id)
    await state.clear()
    await AdminDB.log_action(admin_id=db_user.id, admin_level=admin_level, action="update_post_channel", details=channel_id)
    await message.answer(
        f"✅ Post kanali yangilandi: <code>{channel_id}</code>" if lang == "uz"
        else f"✅ Канал постов обновлён: <code>{channel_id}</code>",
        reply_markup=get_admin_main_keyboard(lang), parse_mode="HTML"
    )


@router.callback_query(F.data == "settings:channels:edit")
async def channels_edit_start(callback: CallbackQuery, state: FSMContext, lang: str):
    await state.set_state("settings:waiting_channels")
    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer(
        "📢 Kanallarni yozing (vergul bilan):\nMasalan: @kanal1,@kanal2" if lang == "uz"
        else "📢 Введите каналы (через запятую):\nНапр: @channel1,@channel2",
        reply_markup=get_cancel_keyboard()
    )
    await callback.answer()


@router.message(StateFilter("settings:waiting_channels"), F.text.in_(["❌ Bekor qilish", "❌ Отмена"]))
async def channels_edit_cancel(message: Message, t, lang: str, state: FSMContext):
    await state.clear()
    await message.answer(t.MAIN_MENU, reply_markup=get_admin_main_keyboard(lang))


@router.message(StateFilter("settings:waiting_channels"))
async def channels_edit_save(message: Message, db_user, t, lang: str, state: FSMContext, admin_level: str):
    channels = message.text.strip()
    await SettingsDB.set("required_channels", channels, db_user.id)
    await state.clear()
    await AdminDB.log_action(admin_id=db_user.id, admin_level=admin_level, action="update_channels", details=channels)
    await message.answer("✅ Kanallar yangilandi!" if lang == "uz" else "✅ Каналы обновлены!", reply_markup=get_admin_main_keyboard(lang))


@router.callback_query(F.data == "settings:channels:clear")
async def channels_clear(callback: CallbackQuery, db_user, lang: str):
    await SettingsDB.set("required_channels", "", db_user.id)
    await callback.answer("✅ Kanallar tozalandi!" if lang == "uz" else "✅ Каналы очищены!", show_alert=True)


# ==============================
# REFERAL SOZLAMALARI
# ==============================

@router.callback_query(F.data == "settings:referral")
async def referral_settings(callback: CallbackQuery, lang: str):
    bonus = await get_setting("referral_bonus_days", str(config.referral.bonus_days))
    max_ref = await get_setting("referral_max", str(config.referral.max_referrals))

    text = (
        f"🎁 <b>Referal sozlamalari</b>\n\n"
        f"Bonus kunlar: <b>{bonus} kun</b>\n"
        f"Maksimal referal: <b>{max_ref} ta</b>"
    ) if lang == "uz" else (
        f"🎁 <b>Настройки реферала</b>\n\n"
        f"Бонусных дней: <b>{bonus}</b>\n"
        f"Макс. рефералов: <b>{max_ref}</b>"
    )

    from keyboards.inline_kb import InlineKeyboardBuilder, InlineKeyboardButton
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(
        text="🎁 Bonus kunlarni o'zgartirish" if lang == "uz" else "🎁 Изменить бонусные дни",
        callback_data="settings:referral:bonus"
    ))
    builder.row(InlineKeyboardButton(
        text="🔢 Maks. referal sonini o'zgartirish" if lang == "uz" else "🔢 Изменить макс. рефералов",
        callback_data="settings:referral:max"
    ))
    builder.row(InlineKeyboardButton(text="🔙", callback_data="admin:settings"))
    await callback.message.edit_text(text, reply_markup=builder.as_markup(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data.in_(["settings:referral:bonus", "settings:referral:max"]))
async def referral_edit_start(callback: CallbackQuery, state: FSMContext, lang: str):
    field = callback.data.split(":")[2]
    if field == "bonus":
        text = "🎁 Bonus kunlar sonini yozing (masalan: 3):" if lang == "uz" else "🎁 Введите кол-во бонусных дней (напр: 3):"
        await state.set_state("settings:referral:bonus")
        await state.update_data(field="referral_bonus_days")
    else:
        text = "🔢 Maksimal referal sonini yozing (masalan: 100):" if lang == "uz" else "🔢 Введите макс. кол-во рефералов (напр: 100):"
        await state.set_state("settings:referral:max")
        await state.update_data(field="referral_max")
    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer(text, reply_markup=get_cancel_keyboard())
    await callback.answer()


@router.message(StateFilter("settings:referral:bonus", "settings:referral:max"),
                F.text.in_(["❌ Bekor qilish", "❌ Отмена"]))
async def referral_edit_cancel(message: Message, t, lang: str, state: FSMContext):
    await state.clear()
    await message.answer(t.MAIN_MENU, reply_markup=get_admin_main_keyboard(lang))


@router.message(StateFilter("settings:referral:bonus", "settings:referral:max"))
async def referral_edit_save(message: Message, db_user, t, lang: str, state: FSMContext, admin_level: str):
    value = message.text.strip()
    if not value.isdigit():
        await message.answer("❌ Faqat raqam kiriting!" if lang == "uz" else "❌ Введите только число!")
        return
    data = await state.get_data()
    key = data.get("field", "")
    await SettingsDB.set(key, value, db_user.id)
    await state.clear()
    await AdminDB.log_action(admin_id=db_user.id, admin_level=admin_level, action=f"update_{key}", details=value)
    await message.answer("✅ Yangilandi!" if lang == "uz" else "✅ Обновлено!", reply_markup=get_admin_main_keyboard(lang))


# ==============================
# ANTI-FLOOD SOZLAMALARI
# ==============================

@router.callback_query(F.data == "settings:antiflood")
async def antiflood_settings(callback: CallbackQuery, lang: str):
    rate = await get_setting("antiflood_rate_limit", str(config.antiflood.rate_limit))
    ban = await get_setting("antiflood_ban_time", str(config.antiflood.ban_time))

    text = (
        f"🛡 <b>Anti-flood sozlamalari</b>\n\n"
        f"So'rovlar chegarasi: <b>{rate}/daqiqa</b>\n"
        f"Ban muddati: <b>{ban} soniya</b>"
    ) if lang == "uz" else (
        f"🛡 <b>Настройки Anti-flood</b>\n\n"
        f"Лимит запросов: <b>{rate}/мин</b>\n"
        f"Время бана: <b>{ban} сек</b>"
    )

    from keyboards.inline_kb import InlineKeyboardBuilder, InlineKeyboardButton
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(
        text="🔢 So'rovlar chegarasini o'zgartirish" if lang == "uz" else "🔢 Изменить лимит запросов",
        callback_data="settings:antiflood:rate"
    ))
    builder.row(InlineKeyboardButton(
        text="⏱ Ban muddatini o'zgartirish" if lang == "uz" else "⏱ Изменить время бана",
        callback_data="settings:antiflood:ban"
    ))
    builder.row(InlineKeyboardButton(text="🔙", callback_data="admin:settings"))
    await callback.message.edit_text(text, reply_markup=builder.as_markup(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data.in_(["settings:antiflood:rate", "settings:antiflood:ban"]))
async def antiflood_edit_start(callback: CallbackQuery, state: FSMContext, lang: str):
    field = callback.data.split(":")[2]
    if field == "rate":
        text = "🔢 Daqiqadagi so'rovlar chegarasini yozing (masalan: 30):" if lang == "uz" else "🔢 Введите лимит запросов в минуту (напр: 30):"
        await state.set_state("settings:antiflood:rate")
        await state.update_data(field="antiflood_rate_limit")
    else:
        text = "⏱ Ban muddatini soniyada yozing (masalan: 60):" if lang == "uz" else "⏱ Введите время бана в секундах (напр: 60):"
        await state.set_state("settings:antiflood:ban")
        await state.update_data(field="antiflood_ban_time")
    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer(text, reply_markup=get_cancel_keyboard())
    await callback.answer()


@router.message(StateFilter("settings:antiflood:rate", "settings:antiflood:ban"),
                F.text.in_(["❌ Bekor qilish", "❌ Отмена"]))
async def antiflood_edit_cancel(message: Message, t, lang: str, state: FSMContext):
    await state.clear()
    await message.answer(t.MAIN_MENU, reply_markup=get_admin_main_keyboard(lang))


@router.message(StateFilter("settings:antiflood:rate", "settings:antiflood:ban"))
async def antiflood_edit_save(message: Message, db_user, t, lang: str, state: FSMContext, admin_level: str):
    value = message.text.strip()
    if not value.isdigit():
        await message.answer("❌ Faqat raqam kiriting!" if lang == "uz" else "❌ Введите только число!")
        return
    data = await state.get_data()
    key = data.get("field", "")
    await SettingsDB.set(key, value, db_user.id)
    await state.clear()
    await AdminDB.log_action(admin_id=db_user.id, admin_level=admin_level, action=f"update_{key}", details=value)
    await message.answer("✅ Yangilandi!" if lang == "uz" else "✅ Обновлено!", reply_markup=get_admin_main_keyboard(lang))


# ==============================
# TEXNIK ISHLAR REJIMI
# ==============================

@router.callback_query(F.data == "settings:maintenance")
async def maintenance_toggle(callback: CallbackQuery, db_user, t, lang: str, admin_level: str):
    if admin_level != "president":
        await callback.answer("⛔ Faqat President Admin sozlay oladi!" if lang == "uz" else "⛔ Только President Admin!", show_alert=True)
        return

    current = await SettingsDB.get("maintenance_mode", "false")
    new_status = "false" if current == "true" else "true"
    await SettingsDB.set("maintenance_mode", new_status, db_user.id)
    await AdminDB.log_action(admin_id=db_user.id, admin_level="president", action="toggle_maintenance", details=new_status)

    status_text = ("🔧 Yoqildi" if new_status == "true" else "✅ O'chirildi") if lang == "uz" else ("🔧 Включено" if new_status == "true" else "✅ Выключено")
    await callback.answer(f"Texnik ishlar: {status_text}", show_alert=True)
