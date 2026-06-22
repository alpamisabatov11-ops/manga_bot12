"""
premium.py — Premium sotib olish, to'lov, promo-kod handlerlari
"""

import logging
from datetime import datetime
from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.filters import StateFilter

from database import UserDB, PaymentDB, PromoCodeDB
from keyboards.inline_kb import (
    get_premium_keyboard, get_payment_keyboard, get_confirm_keyboard
)
from keyboards.main_kb import get_cancel_keyboard, get_main_keyboard, get_admin_main_keyboard
from utils.helpers import format_date, days_until, format_number
from utils.payments import (
    calculate_price, calculate_stars_amount, generate_transaction_comment
)
from config import config, PaymentMethod

logger = logging.getLogger(__name__)
router = Router(name="premium")


@router.message(F.text.in_(["💎 Premium"]))
async def premium_text(message: Message, db_user, t, lang: str):
    await show_premium_info(message, db_user, t, lang)


@router.callback_query(F.data == "premium:info")
async def premium_info_callback(callback: CallbackQuery, db_user, t, lang: str):
    await show_premium_info(callback, db_user, t, lang)
    await callback.answer()


async def show_premium_info(event, db_user, t, lang: str):
    from database import SettingsDB
    now = datetime.utcnow()

    # Narxlarni DB dan o'qish, yo'q bo'lsa config dan
    async def get_s(key, default):
        val = await SettingsDB.get(key, "")
        return int(val) if val and val.isdigit() else default

    early = await get_s("premium_early_hours", config.premium.early_access_hours)
    p1 = await get_s("premium_price_1m", config.premium.price_1_month)
    p3 = await get_s("premium_price_3m", config.premium.price_3_month)
    p12 = await get_s("premium_price_1y", config.premium.price_1_year)

    if db_user.is_premium and db_user.premium_until and db_user.premium_until > now:
        days_left = days_until(db_user.premium_until)
        text = t.PREMIUM_ACTIVE_INFO.format(
            start_date=format_date(db_user.created_at, lang),
            end_date=format_date(db_user.premium_until, lang),
            days=days_left,
            chapters=0,
            episodes=0,
        )
        kb = get_premium_keyboard(True, lang)
    else:
        text = t.PREMIUM_INFO.format(
            hours=early,
            price_1m=format_number(p1),
            price_3m=format_number(p3),
            price_1y=format_number(p12),
        )
        kb = get_premium_keyboard(False, lang)

    if isinstance(event, Message):
        await event.answer(text, reply_markup=kb)
    else:
        try:
            await event.message.delete()
        except Exception:
            pass
        await event.message.answer(text, reply_markup=kb)


@router.callback_query(F.data == "premium:select_duration")
async def premium_select_duration(callback: CallbackQuery, t, lang: str):
    text = t.PREMIUM_SELECT_DURATION
    kb = get_premium_keyboard(False, lang)
    await callback.message.edit_text(text, reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data.startswith("premium:select:"))
async def premium_select_payment(callback: CallbackQuery, t, lang: str):
    duration_days = int(callback.data.split(":")[2])
    amount = await calculate_price(duration_days)

    from config import PremiumDuration
    duration_label = PremiumDuration.LABELS.get(lang, PremiumDuration.LABELS["uz"]).get(duration_days, f"{duration_days} kun")

    text = t.PREMIUM_SELECT_PAYMENT.format(
        duration=duration_label,
        amount=format_number(amount),
    )
    kb = get_payment_keyboard(duration_days, lang)
    await callback.message.edit_text(text, reply_markup=kb)
    await callback.answer()


# ==============================
# TELEGRAM STARS
# ==============================

@router.callback_query(F.data.startswith("pay:stars:"))
async def pay_with_stars(callback: CallbackQuery, db_user, t, lang: str, bot: Bot):
    duration_days = int(callback.data.split(":")[2])
    stars = await calculate_stars_amount(duration_days)

    from aiogram.types import LabeledPrice

    from config import PremiumDuration
    duration_label = PremiumDuration.LABELS.get(lang, PremiumDuration.LABELS["uz"]).get(duration_days, f"{duration_days} kun")

    prices = [LabeledPrice(label=f"Premium {duration_label}", amount=stars)]

    try:
        await bot.send_invoice(
            chat_id=callback.from_user.id,
            title=f"💎 Premium — {duration_label}",
            description="Manga uz Premium obunasi",
            payload=f"premium_{duration_days}_{db_user.id}",
            currency="XTR",  # Telegram Stars
            prices=prices,
        )
    except Exception as e:
        logger.error(f"Stars invoice yuborishda xato: {e}")
        await callback.answer(t.ERROR_GENERAL, show_alert=True)
        return

    await callback.answer()


@router.pre_checkout_query()
async def pre_checkout_handler(pre_checkout_query):
    """To'lovdan oldingi tasdiqlash"""
    await pre_checkout_query.answer(ok=True)


@router.message(F.successful_payment)
async def successful_payment_handler(message: Message, db_user, t, lang: str, is_admin: bool):
    """Stars to'lovi muvaffaqiyatli bo'lganda"""
    payload = message.successful_payment.invoice_payload
    parts = payload.split("_")
    duration_days = int(parts[1])

    await UserDB.set_premium(db_user.id, duration_days)
    await PaymentDB.create(
        user_id=db_user.id,
        method=PaymentMethod.STARS,
        amount=await calculate_price(duration_days),
        duration_days=duration_days,
        stars_amount=message.successful_payment.total_amount,
    )

    updated_user = await UserDB.get(db_user.id)
    text = t.PREMIUM_ACTIVATED.format(
        start=format_date(datetime.utcnow(), lang),
        end=format_date(updated_user.premium_until, lang),
        hours=config.premium.early_access_hours,
    )

    kb = get_admin_main_keyboard(lang) if is_admin else get_main_keyboard(lang)
    await message.answer(text, reply_markup=kb)


# ==============================
# CLICK / PAYME (qo'lda chek tasdiqlash)
# ==============================

@router.callback_query(F.data.startswith("pay:click:"))
async def pay_with_click(callback: CallbackQuery, db_user, t, state: FSMContext):
    from database import SettingsDB
    duration_days = int(callback.data.split(":")[2])
    amount = await calculate_price(duration_days)

    card = await SettingsDB.get("payment_card_number", config.payment.click_account_number or "—")
    card_name = await SettingsDB.get("payment_card_name", "")

    await state.update_data(payment_method="click", payment_duration=duration_days, payment_amount=amount)
    await state.set_state("premium:waiting_receipt")

    text = t.CLICK_PAYMENT.format(
        amount=format_number(amount),
        number=card,
        user_id=db_user.id,
    )
    if card_name:
        text += f"\n👤 <b>{card_name}</b>"

    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer(text, reply_markup=get_cancel_keyboard(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data.startswith("pay:payme:"))
async def pay_with_payme(callback: CallbackQuery, db_user, t, state: FSMContext):
    from database import SettingsDB
    duration_days = int(callback.data.split(":")[2])
    amount = await calculate_price(duration_days)

    card = await SettingsDB.get("payment_card_number", config.payment.payme_account_number or "—")
    card_name = await SettingsDB.get("payment_card_name", "")

    await state.update_data(payment_method="payme", payment_duration=duration_days, payment_amount=amount)
    await state.set_state("premium:waiting_receipt")

    text = t.PAYME_PAYMENT.format(
        amount=format_number(amount),
        number=card,
        user_id=db_user.id,
    )
    if card_name:
        text += f"\n👤 <b>{card_name}</b>"

    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer(text, reply_markup=get_cancel_keyboard(), parse_mode="HTML")
    await callback.answer()


@router.message(StateFilter("premium:waiting_receipt"), F.text.in_(["❌ Bekor qilish", "❌ Отмена"]))
async def receipt_cancel(message: Message, t, lang: str, is_admin: bool, state: FSMContext):
    await state.clear()
    kb = get_admin_main_keyboard(lang) if is_admin else get_main_keyboard(lang)
    await message.answer(t.MAIN_MENU, reply_markup=kb)


@router.message(StateFilter("premium:waiting_receipt"), F.photo)
async def receipt_received(message: Message, db_user, t, lang: str, is_admin: bool, state: FSMContext, bot: Bot):
    data = await state.get_data()
    method = data.get("payment_method")
    duration_days = data.get("payment_duration")
    amount = data.get("payment_amount")

    await state.clear()

    receipt_file_id = message.photo[-1].file_id

    payment = await PaymentDB.create(
        user_id=db_user.id,
        method=method,
        amount=amount,
        duration_days=duration_days,
        receipt_file_id=receipt_file_id,
    )

    kb = get_admin_main_keyboard(lang) if is_admin else get_main_keyboard(lang)
    await message.answer(t.CLICK_RECEIPT_RECEIVED, reply_markup=kb)

    # Adminga yuborish
    try:
        from keyboards.inline_kb import get_payment_admin_keyboard

        admin_text = (
            f"💳 <b>Yangi to'lov!</b>\n\n"
            f"👤 Foydalanuvchi: {db_user.full_name}\n"
            f"🆔 ID: <code>{db_user.id}</code>\n"
            f"💰 Summa: {format_number(amount)} so'm\n"
            f"📦 Tarif: {duration_days} kun\n"
            f"💳 Usul: {method}"
        )
        admin_kb = get_payment_admin_keyboard(payment.id, lang)
        await bot.send_photo(
            chat_id=config.admin.president_id,
            photo=receipt_file_id,
            caption=admin_text,
            reply_markup=admin_kb,
            parse_mode="HTML",
        )
    except Exception as e:
        logger.error(f"To'lov adminga yuborishda xato: {e}")


@router.callback_query(F.data.startswith("admin:payment:confirm:"))
async def admin_confirm_payment(callback: CallbackQuery, db_user, t, is_admin: bool, bot: Bot):
    if not is_admin:
        await callback.answer(t.ERROR_PERMISSION_DENIED, show_alert=True)
        return

    payment_id = int(callback.data.split(":")[3])
    payment = await PaymentDB.confirm(payment_id, db_user.id)

    if not payment:
        await callback.answer("❌ To'lov topilmadi", show_alert=True)
        return

    if payment.status != "confirmed":
        await callback.answer("⚠️ To'lov allaqachon tasdiqlangan yoki rad etilgan!", show_alert=True)
        return

    await UserDB.set_premium(payment.user_id, payment.duration_days)

    user = await UserDB.get(payment.user_id)
    from locales import uz, ru
    user_t = uz if user.language == "uz" else ru

    text = user_t.PREMIUM_ACTIVATED.format(
        start=format_date(datetime.utcnow(), user.language),
        end=format_date(user.premium_until, user.language),
        hours=config.premium.early_access_hours,
    )

    try:
        await bot.send_message(chat_id=user.id, text=text, parse_mode="HTML")
    except Exception as e:
        logger.error(f"Foydalanuvchiga xabar yuborishda xato: {e}")

    await callback.message.edit_caption(caption=callback.message.caption + "\n\n✅ <b>TASDIQLANDI</b>", parse_mode="HTML")
    await callback.answer("✅ Tasdiqlandi!")


@router.callback_query(F.data.startswith("admin:payment:reject:"))
async def admin_reject_payment(callback: CallbackQuery, db_user, t, is_admin: bool, bot: Bot):
    if not is_admin:
        await callback.answer(t.ERROR_PERMISSION_DENIED, show_alert=True)
        return

    payment_id = int(callback.data.split(":")[3])
    payment = await PaymentDB.reject(payment_id, db_user.id)

    if not payment:
        await callback.answer("❌ To'lov topilmadi", show_alert=True)
        return

    user = await UserDB.get(payment.user_id)
    from locales import uz, ru
    user_t = uz if user.language == "uz" else ru

    try:
        await bot.send_message(chat_id=user.id, text=user_t.PREMIUM_REJECTED, parse_mode="HTML")
    except Exception as e:
        logger.error(f"Foydalanuvchiga xabar yuborishda xato: {e}")

    await callback.message.edit_caption(caption=callback.message.caption + "\n\n❌ <b>RAD ETILDI</b>", parse_mode="HTML")
    await callback.answer("❌ Rad etildi!")


# ==============================
# PROMO-KOD
# ==============================

@router.callback_query(F.data == "promo:enter")
async def promo_enter_start(callback: CallbackQuery, t, state: FSMContext):
    await state.set_state("promo:waiting")
    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer(t.PROMO_ENTER, reply_markup=get_cancel_keyboard())
    await callback.answer()


@router.message(StateFilter("promo:waiting"), F.text.in_(["❌ Bekor qilish", "❌ Отмена"]))
async def promo_cancel(message: Message, t, lang: str, is_admin: bool, state: FSMContext):
    await state.clear()
    kb = get_admin_main_keyboard(lang) if is_admin else get_main_keyboard(lang)
    await message.answer(t.MAIN_MENU, reply_markup=kb)


@router.message(StateFilter("promo:waiting"))
async def promo_check(message: Message, db_user, t, lang: str, is_admin: bool, state: FSMContext):
    code = message.text.strip()
    await state.clear()

    success, reason, duration_days = await PromoCodeDB.use(code, db_user.id)

    kb = get_admin_main_keyboard(lang) if is_admin else get_main_keyboard(lang)

    if not success:
        error_map = {
            "not_found": t.PROMO_NOT_FOUND,
            "expired": t.PROMO_EXPIRED,
            "limit_reached": t.PROMO_LIMIT,
            "already_used": t.PROMO_ALREADY_USED,
        }
        text = error_map.get(reason, t.PROMO_NOT_FOUND)
        await message.answer(text, reply_markup=kb)
        return

    await UserDB.set_premium(db_user.id, duration_days)
    updated_user = await UserDB.get(db_user.id)

    text = t.PROMO_SUCCESS.format(
        code=code.upper(),
        days=duration_days,
        end_date=format_date(updated_user.premium_until, lang),
    )
    await message.answer(text, reply_markup=kb)
