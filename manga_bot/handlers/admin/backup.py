"""
backup.py — Backup boshqaruvi (admin handler)
"""

import logging
import os
from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery, FSInputFile

from database import AdminDB
from keyboards.inline_kb import get_backup_keyboard, get_backup_type_keyboard, get_confirm_keyboard
from utils.backup import create_backup, send_backup_to_admin, list_backups, restore_backup
from utils.file_parser import format_file_size
from utils.helpers import format_datetime

logger = logging.getLogger(__name__)
router = Router(name="admin_backup")


@router.callback_query(F.data == "admin:backup")
async def backup_menu(callback: CallbackQuery, t, lang: str, is_admin: bool, admin_level: str):
    if admin_level not in ("president", "head"):
        await callback.answer(t.ERROR_PERMISSION_DENIED, show_alert=True)
        return

    backups = list_backups()
    if backups:
        last = backups[0]
        last_date = format_datetime(last["created_at"], lang)
        last_status = "✅ Muvaffaqiyatli" if lang == "uz" else "✅ Успешно"
    else:
        last_date = "—"
        last_status = "Hech qachon" if lang == "uz" else "Никогда"

    text = t.BACKUP_MENU.format(last_date=last_date, last_status=last_status)
    kb = get_backup_keyboard(lang)

    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer(text, reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data == "backup:manual")
async def backup_manual_select_type(callback: CallbackQuery, t, lang: str, admin_level: str):
    if admin_level not in ("president", "head"):
        await callback.answer(t.ERROR_PERMISSION_DENIED, show_alert=True)
        return

    kb = get_backup_type_keyboard(lang)
    await callback.message.edit_text(t.BACKUP_SELECT_TYPE, reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data.startswith("backup:type:"))
async def backup_create(callback: CallbackQuery, db_user, t, lang: str, bot: Bot, admin_level: str):
    backup_type = callback.data.split(":")[2]

    await callback.message.edit_text(t.BACKUP_IN_PROGRESS)
    await callback.answer()

    backup_path = await create_backup(backup_type)

    if not backup_path:
        await callback.message.edit_text(t.BACKUP_FAILED)
        return

    file_size = os.path.getsize(backup_path)
    filename = os.path.basename(backup_path)

    text = t.BACKUP_SUCCESS.format(
        filename=filename,
        size=format_file_size(file_size),
        date=format_datetime(__import__("datetime").datetime.utcnow(), lang),
    )

    await callback.message.edit_text(text)

    # Faylni yuborish
    try:
        document = FSInputFile(backup_path)
        await callback.message.answer_document(document)
    except Exception as e:
        logger.error(f"Backup faylni yuborishda xato: {e}")

    await AdminDB.log_action(
        admin_id=db_user.id, admin_level=admin_level, action="manual_backup", details=backup_type,
    )


@router.callback_query(F.data == "backup:history")
async def backup_history(callback: CallbackQuery, t, lang: str, admin_level: str):
    if admin_level not in ("president", "head"):
        await callback.answer(t.ERROR_PERMISSION_DENIED, show_alert=True)
        return

    backups = list_backups()

    if not backups:
        await callback.answer("📭 Hech qanday backup topilmadi" if lang == "uz" else "📭 Бэкапы не найдены", show_alert=True)
        return

    text_lines = ["📋 <b>Backup tarixi:</b>\n"]
    for b in backups[:10]:
        text_lines.append(
            f"📦 {b['filename']}\n"
            f"📊 {format_file_size(b['size'])} | 📅 {format_datetime(b['created_at'], lang)}\n"
        )

    text = "\n".join(text_lines)

    from keyboards.inline_kb import InlineKeyboardBuilder, InlineKeyboardButton
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="🔙", callback_data="admin:backup"))

    await callback.message.edit_text(text, reply_markup=builder.as_markup(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data == "backup:restore:confirm")
async def backup_restore_confirm(callback: CallbackQuery, t, admin_level: str):
    if admin_level != "president":
        await callback.answer("⛔ Faqat President Admin tiklashi mumkin!", show_alert=True)
        return

    backups = list_backups()
    if not backups:
        await callback.answer("📭 Hech qanday backup topilmadi", show_alert=True)
        return

    from keyboards.inline_kb import InlineKeyboardBuilder, InlineKeyboardButton
    builder = InlineKeyboardBuilder()
    for b in backups[:10]:
        builder.row(InlineKeyboardButton(
            text=f"📦 {b['filename']}",
            callback_data=f"backup:restore:select:{b['filename']}"
        ))
    builder.row(InlineKeyboardButton(text="🔙", callback_data="admin:backup"))

    await callback.message.edit_text(t.RESTORE_CONFIRM, reply_markup=builder.as_markup())
    await callback.answer()


@router.callback_query(F.data.startswith("backup:restore:select:"))
async def backup_restore_select(callback: CallbackQuery, t, admin_level: str):
    if admin_level != "president":
        await callback.answer("⛔ Faqat President Admin tiklashi mumkin!", show_alert=True)
        return

    filename = callback.data.split("backup:restore:select:")[1]
    kb = get_confirm_keyboard(f"backup:restore:do:{filename}", "admin:backup")
    await callback.message.edit_text(f"⚠️ {filename} dan tiklashni tasdiqlaysizmi?", reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data.startswith("backup:restore:do:"))
async def backup_restore_do(callback: CallbackQuery, db_user, t, admin_level: str):
    if admin_level != "president":
        await callback.answer("⛔ Faqat President Admin tiklashi mumkin!", show_alert=True)
        return

    filename = callback.data.split("backup:restore:do:")[1]
    from config import config

    backup_path = os.path.join(config.backup.backup_dir, filename)

    if not os.path.exists(backup_path):
        await callback.message.edit_text("❌ Backup fayl topilmadi!")
        return

    await callback.message.edit_text("⏳ Tiklanmoqda...")

    success = await restore_backup(backup_path)

    if success:
        await AdminDB.log_action(
            admin_id=db_user.id, admin_level="president", action="restore_backup", details=filename,
        )
        await callback.message.edit_text(t.RESTORE_SUCCESS)
    else:
        await callback.message.edit_text(t.RESTORE_FAILED)

    await callback.answer()


@router.callback_query(F.data == "backup:settings")
async def backup_settings(callback: CallbackQuery, t, lang: str, admin_level: str):
    if admin_level not in ("president", "head"):
        await callback.answer(t.ERROR_PERMISSION_DENIED, show_alert=True)
        return

    from config import config

    text = (
        f"⚙️ <b>Backup sozlamalari</b>\n\n"
        f"🕐 Avtomatik backup vaqti: {config.backup.auto_backup_hour:02d}:{config.backup.auto_backup_minute:02d}\n"
        f"📁 Saqlash joyi: {config.backup.backup_dir}\n"
        f"👤 Yuborish: President Admin ga"
    )

    from keyboards.inline_kb import InlineKeyboardBuilder, InlineKeyboardButton
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="🔙", callback_data="admin:backup"))

    await callback.message.edit_text(text, reply_markup=builder.as_markup(), parse_mode="HTML")
    await callback.answer()
