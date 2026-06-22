"""
broadcast.py — Barcha/maqsadli foydalanuvchilarga xabar yuborish
"""

import logging
import asyncio
from datetime import datetime, timedelta
from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.filters import StateFilter
from aiogram.exceptions import TelegramAPIError

from database import UserDB, AdminDB
from keyboards.inline_kb import get_broadcast_keyboard, get_broadcast_confirm_keyboard
from keyboards.main_kb import get_cancel_keyboard, get_admin_main_keyboard

logger = logging.getLogger(__name__)
router = Router(name="admin_broadcast")


@router.callback_query(F.data == "admin:broadcast")
async def broadcast_menu(callback: CallbackQuery, t, lang: str, is_admin: bool):
    if not is_admin:
        await callback.answer(t.ERROR_PERMISSION_DENIED, show_alert=True)
        return

    all_ids = await UserDB.get_all_ids()
    premium_ids = await UserDB.get_premium_ids()

    from database import get_session, User, select, func
    async with get_session() as session:
        today_q = await session.execute(
            select(func.count(User.id)).where(
                User.created_at >= datetime.utcnow().replace(hour=0, minute=0, second=0)
            )
        )
        today_count = today_q.scalar() or 0

    text = t.BROADCAST_MENU
    kb = get_broadcast_keyboard(len(all_ids), len(premium_ids), today_count, lang)

    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer(text, reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data.startswith("broadcast:target:"))
async def broadcast_select_target(callback: CallbackQuery, t, state: FSMContext):
    target = callback.data.split(":")[2]  # all, premium, today, one

    if target == "one":
        await state.set_state("admin:broadcast_one_id")
        try:
            await callback.message.delete()
        except Exception:
            pass
        await callback.message.answer("🆔 Foydalanuvchi ID sini yozing:", reply_markup=get_cancel_keyboard())
        await callback.answer()
        return

    await state.update_data(broadcast_target=target)
    await state.set_state("admin:broadcast_text")

    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer(t.BROADCAST_WRITE, reply_markup=get_cancel_keyboard())
    await callback.answer()


@router.message(StateFilter("admin:broadcast_one_id"), F.text.in_(["❌ Bekor qilish", "❌ Отмена"]))
async def broadcast_one_cancel(message: Message, t, lang: str, state: FSMContext):
    await state.clear()
    await message.answer(t.MAIN_MENU, reply_markup=get_admin_main_keyboard(lang))


@router.message(StateFilter("admin:broadcast_one_id"))
async def broadcast_one_id(message: Message, t, lang: str, state: FSMContext):
    if not message.text.isdigit():
        await message.answer("❌ Faqat raqam (ID) kiriting!")
        return

    user_id = int(message.text)
    user = await UserDB.get(user_id)
    if not user:
        await message.answer(t.USER_NOT_FOUND)
        return

    await state.update_data(broadcast_target="one", broadcast_one_user_id=user_id)
    await state.set_state("admin:broadcast_text")
    await message.answer(t.BROADCAST_WRITE, reply_markup=get_cancel_keyboard())


@router.message(StateFilter("admin:broadcast_text"), F.text.in_(["❌ Bekor qilish", "❌ Отмена"]))
async def broadcast_text_cancel(message: Message, t, lang: str, state: FSMContext):
    await state.clear()
    await message.answer(t.MAIN_MENU, reply_markup=get_admin_main_keyboard(lang))


@router.message(StateFilter("admin:broadcast_text"))
async def broadcast_text_received(message: Message, t, lang: str, state: FSMContext):
    data = await state.get_data()
    target = data.get("broadcast_target")

    # Xabar tarkibini saqlash
    content = {
        "text": message.html_text if message.text else None,
        "caption": message.html_text if message.caption else None,
        "photo": message.photo[-1].file_id if message.photo else None,
        "video": message.video.file_id if message.video else None,
        "document": message.document.file_id if message.document else None,
    }
    await state.update_data(broadcast_content=content)

    # Maqsadli auditoriya sonini hisoblash
    if target == "all":
        ids = await UserDB.get_all_ids()
    elif target == "premium":
        ids = await UserDB.get_premium_ids()
    elif target == "today":
        from database import get_session, User, select
        async with get_session() as session:
            result = await session.execute(
                select(User.id).where(
                    User.created_at >= datetime.utcnow().replace(hour=0, minute=0, second=0)
                )
            )
            ids = [r[0] for r in result.fetchall()]
    else:  # one
        ids = [data.get("broadcast_one_user_id")]

    await state.update_data(broadcast_ids=ids)

    preview_text = content["text"] or content["caption"] or "[Media fayl]"
    text = t.BROADCAST_PREVIEW.format(text=preview_text, count=len(ids))
    kb = get_broadcast_confirm_keyboard(len(ids), lang)

    await state.set_state("admin:broadcast_confirm")
    await message.answer(text, reply_markup=kb)


@router.callback_query(F.data == "broadcast:edit", StateFilter("admin:broadcast_confirm"))
async def broadcast_edit(callback: CallbackQuery, t, state: FSMContext):
    await state.set_state("admin:broadcast_text")
    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer(t.BROADCAST_WRITE, reply_markup=get_cancel_keyboard())
    await callback.answer()


@router.callback_query(F.data == "broadcast:send", StateFilter("admin:broadcast_confirm"))
async def broadcast_send(callback: CallbackQuery, db_user, t, lang: str, state: FSMContext, bot: Bot, admin_level: str):
    data = await state.get_data()
    ids = data.get("broadcast_ids", [])
    content = data.get("broadcast_content", {})
    await state.clear()

    try:
        await callback.message.delete()
    except Exception:
        pass
    sending_msg = await callback.message.answer(t.BROADCAST_SENDING)
    await callback.answer()

    start_time = datetime.utcnow()
    success = 0
    failed = 0

    for user_id in ids:
        try:
            if content.get("photo"):
                await bot.send_photo(user_id, content["photo"], caption=content.get("caption"), parse_mode="HTML")
            elif content.get("video"):
                await bot.send_video(user_id, content["video"], caption=content.get("caption"), parse_mode="HTML")
            elif content.get("document"):
                await bot.send_document(user_id, content["document"], caption=content.get("caption"), parse_mode="HTML")
            elif content.get("text"):
                await bot.send_message(user_id, content["text"], parse_mode="HTML")
            success += 1
        except TelegramAPIError as e:
            if "blocked" in str(e).lower() or "deactivated" in str(e).lower() or "not found" in str(e).lower():
                await UserDB.block(user_id)
            failed += 1
        except Exception as e:
            logger.error(f"Broadcast xato user_id={user_id}: {e}")
            failed += 1

        # Telegram API rate limit (30 msg/sec) — sekinlashtirish
        await asyncio.sleep(0.04)

    elapsed = (datetime.utcnow() - start_time).total_seconds()
    elapsed_str = f"{int(elapsed // 60)} daqiqa {int(elapsed % 60)} soniya" if elapsed >= 60 else f"{int(elapsed)} soniya"

    await AdminDB.log_action(
        admin_id=db_user.id, admin_level=admin_level, action="broadcast",
        details=f"success={success}, failed={failed}",
    )

    text = t.BROADCAST_DONE.format(success=success, failed=failed, time=elapsed_str)
    try:
        await sending_msg.delete()
    except Exception:
        pass
    await sending_msg.answer(text, reply_markup=get_admin_main_keyboard(lang))
