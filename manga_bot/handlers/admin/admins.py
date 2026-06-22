"""
admins.py — Adminlar boshqaruvi
President Admin: Bosh admin qo'shish/o'chirish/almashtirish, Ishchi admin qo'shish
Bosh Admin: faqat Ishchi admin qo'shish/o'chirish
"""

import logging
from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.filters import StateFilter

from database import AdminDB, UserDB
from keyboards.inline_kb import get_admins_keyboard, get_head_admin_change_confirm_keyboard
from keyboards.main_kb import get_cancel_keyboard, get_admin_main_keyboard
from config import config, AdminLevel

logger = logging.getLogger(__name__)
router = Router(name="admin_admins")


@router.callback_query(F.data == "admin:admins")
async def admins_menu(callback: CallbackQuery, t, lang: str, admin_level: str):
    if admin_level != "president":
        await callback.answer(t.ERROR_PERMISSION_DENIED, show_alert=True)
        return

    head_admins = await AdminDB.get_all(AdminLevel.HEAD)
    worker_admins = await AdminDB.get_all(AdminLevel.WORKER)

    text = t.ADMINS_MENU.format(
        head_count=len(head_admins),
        worker_count=len(worker_admins),
    )
    kb = get_admins_keyboard(lang)

    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer(text, reply_markup=kb)
    await callback.answer()


# ==============================
# ADMIN QO'SHISH
# ==============================

@router.callback_query(F.data.startswith("admin:admins:add:"))
async def add_admin_start(callback: CallbackQuery, t, admin_level: str, state: FSMContext):
    if admin_level != "president":
        await callback.answer(t.ERROR_PERMISSION_DENIED, show_alert=True)
        return

    level = callback.data.split(":")[3]  # head yoki worker
    await state.update_data(new_admin_level=level)
    await state.set_state("admin:add_admin_id")

    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer(t.ADD_ADMIN_ID, reply_markup=get_cancel_keyboard())
    await callback.answer()


@router.message(StateFilter("admin:add_admin_id"), F.text.in_(["❌ Bekor qilish", "❌ Отмена"]))
async def add_admin_cancel(message: Message, t, lang: str, state: FSMContext):
    await state.clear()
    await message.answer(t.MAIN_MENU, reply_markup=get_admin_main_keyboard(lang))


@router.message(StateFilter("admin:add_admin_id"))
async def add_admin_id_received(message: Message, db_user, t, lang: str, state: FSMContext):
    if not message.text.isdigit():
        await message.answer("❌ Faqat raqam (Telegram ID) kiriting!")
        return

    new_admin_id = int(message.text)
    data = await state.get_data()
    level = data.get("new_admin_level")
    await state.clear()

    user = await UserDB.get(new_admin_id)
    if not user:
        await message.answer(t.ADMIN_NOT_FOUND, reply_markup=get_admin_main_keyboard(lang))
        return

    await AdminDB.add(new_admin_id, level, db_user.id)

    await AdminDB.log_action(
        admin_id=db_user.id, admin_level="president", action="add_admin",
        details=f"level={level}", target_id=new_admin_id,
    )

    from utils.helpers import get_admin_level_label
    level_label = get_admin_level_label(level, lang)

    text = t.ADMIN_ADDED.format(name=user.full_name, level=level_label)
    await message.answer(text, reply_markup=get_admin_main_keyboard(lang))

    # Yangi adminga xabar
    try:
        from locales import uz, ru
        user_t = uz if user.language == "uz" else ru
        await message.bot.send_message(
            new_admin_id,
            f"🎉 Siz endi <b>{level_label}</b> bo'ldingiz!\n\n/admin buyrug'i orqali panelga kirishingiz mumkin.",
            parse_mode="HTML",
        )
    except Exception as e:
        logger.error(f"Yangi adminga xabar yuborishda xato: {e}")


# ==============================
# ADMINLAR RO'YXATI
# ==============================

@router.callback_query(F.data == "admin:admins:list")
async def admins_list(callback: CallbackQuery, t, lang: str):
    head_admins = await AdminDB.get_all(AdminLevel.HEAD)
    worker_admins = await AdminDB.get_all(AdminLevel.WORKER)

    lines = ["👑 <b>Adminlar ro'yxati:</b>\n"]
    lines.append(f"👑 President: <code>{config.admin.president_id}</code>\n")

    if head_admins:
        lines.append("🔑 <b>Bosh Adminlar:</b>")
        for admin in head_admins:
            user = await UserDB.get(admin.user_id)
            name = user.full_name if user else "N/A"
            lines.append(f"• {name} (<code>{admin.user_id}</code>)")
        lines.append("")

    if worker_admins:
        lines.append("🔧 <b>Ishchi Adminlar:</b>")
        for admin in worker_admins:
            user = await UserDB.get(admin.user_id)
            name = user.full_name if user else "N/A"
            lines.append(f"• {name} (<code>{admin.user_id}</code>)")

    text = "\n".join(lines)

    from keyboards.inline_kb import InlineKeyboardBuilder, InlineKeyboardButton
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="🔙", callback_data="admin:admins"))

    await callback.message.edit_text(text, reply_markup=builder.as_markup(), parse_mode="HTML")
    await callback.answer()


# ==============================
# ADMIN O'CHIRISH
# ==============================

@router.callback_query(F.data == "admin:admins:remove")
async def remove_admin_start(callback: CallbackQuery, t, state: FSMContext):
    await state.set_state("admin:remove_admin_id")
    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer("🆔 O'chiriladigan admin ID sini yozing:", reply_markup=get_cancel_keyboard())
    await callback.answer()


@router.message(StateFilter("admin:remove_admin_id"), F.text.in_(["❌ Bekor qilish", "❌ Отмена"]))
async def remove_admin_cancel(message: Message, t, lang: str, state: FSMContext):
    await state.clear()
    await message.answer(t.MAIN_MENU, reply_markup=get_admin_main_keyboard(lang))


@router.message(StateFilter("admin:remove_admin_id"))
async def remove_admin_id_received(message: Message, db_user, t, lang: str, state: FSMContext, admin_level: str):
    if not message.text.isdigit():
        await message.answer("❌ Faqat raqam kiriting!")
        return

    target_id = int(message.text)
    await state.clear()

    if target_id == config.admin.president_id:
        await message.answer("⛔ President Adminni o'chirish mumkin emas!", reply_markup=get_admin_main_keyboard(lang))
        return

    level = await AdminDB.get_level(target_id)
    if not level:
        await message.answer(t.ADMIN_NOT_FOUND, reply_markup=get_admin_main_keyboard(lang))
        return

    await AdminDB.remove(target_id)

    await AdminDB.log_action(
        admin_id=db_user.id, admin_level=admin_level, action="remove_admin", target_id=target_id,
    )

    await message.answer(t.ADMIN_REMOVED, reply_markup=get_admin_main_keyboard(lang))


# ==============================
# BOSH ADMINNI ALMASHTIRISH (eng muhim, xavfsiz funksiya)
# ==============================

@router.callback_query(F.data == "admin:admins:change_head")
async def change_head_admin_start(callback: CallbackQuery, t, admin_level: str, state: FSMContext):
    if admin_level != "president":
        await callback.answer("⛔ Faqat President Admin bu amalni bajara oladi!", show_alert=True)
        return

    await state.set_state("admin:change_head_id")
    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer(t.CHANGE_HEAD_WARNING, reply_markup=get_cancel_keyboard())
    await callback.answer()


@router.message(StateFilter("admin:change_head_id"), F.text.in_(["❌ Bekor qilish", "❌ Отмена"]))
async def change_head_cancel(message: Message, t, lang: str, state: FSMContext):
    await state.clear()
    await message.answer(t.MAIN_MENU, reply_markup=get_admin_main_keyboard(lang))


@router.message(StateFilter("admin:change_head_id"))
async def change_head_id_received(message: Message, db_user, t, lang: str, state: FSMContext):
    if not message.text.isdigit():
        await message.answer("❌ Faqat raqam (Telegram ID) kiriting!")
        return

    new_user_id = int(message.text)
    await state.clear()

    if new_user_id == config.admin.president_id:
        await message.answer("⛔ President Admin allaqachon eng yuqori darajada!", reply_markup=get_admin_main_keyboard(lang))
        return

    user = await UserDB.get(new_user_id)
    if not user:
        await message.answer(t.ADMIN_NOT_FOUND, reply_markup=get_admin_main_keyboard(lang))
        return

    text = t.CHANGE_HEAD_CONFIRM.format(name=user.full_name, user_id=new_user_id)
    kb = get_head_admin_change_confirm_keyboard(new_user_id, lang)
    await message.answer(text, reply_markup=kb)


@router.callback_query(F.data.startswith("admin:admins:confirm_change:"))
async def change_head_confirm(callback: CallbackQuery, db_user, t, lang: str, bot: Bot):
    new_user_id = int(callback.data.split(":")[3])

    user = await UserDB.get(new_user_id)
    if not user:
        await callback.answer(t.ADMIN_NOT_FOUND, show_alert=True)
        return

    # Yangi bosh admin qilish
    await AdminDB.add(new_user_id, AdminLevel.HEAD, db_user.id)

    await AdminDB.log_action(
        admin_id=db_user.id, admin_level="president", action="change_head_admin",
        details=f"new_head={new_user_id}", target_id=new_user_id,
    )

    from datetime import datetime
    text = t.HEAD_ADMIN_CHANGED.format(
        old_name=db_user.full_name,
        old_id=db_user.id,
        new_name=user.full_name,
        new_id=new_user_id,
        date=datetime.utcnow().strftime("%d.%m.%Y %H:%M"),
    )

    await callback.message.edit_text(text)
    await callback.answer()

    # Yangi bosh adminga xabar
    try:
        from locales import uz, ru
        user_t = uz if user.language == "uz" else ru
        await bot.send_message(
            new_user_id,
            "🎉 Siz endi <b>🔑 Bosh Admin</b> bo'ldingiz!\n\n/admin buyrug'i orqali panelga kirishingiz mumkin.",
            parse_mode="HTML",
        )
    except Exception as e:
        logger.error(f"Yangi bosh adminga xabar yuborishda xato: {e}")


@router.callback_query(F.data == "admin:admins:cancel_change")
async def change_head_cancel_callback(callback: CallbackQuery, t, lang: str):
    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer(t.MAIN_MENU, reply_markup=get_admin_main_keyboard(lang))
    await callback.answer()
