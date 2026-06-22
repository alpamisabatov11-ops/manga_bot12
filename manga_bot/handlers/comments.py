"""
comments.py — Sharhlar yozish, ko'rish, like/dislike, spoiler
"""

import logging
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.filters import StateFilter

from database import CommentDB, ChapterDB, EpisodeDB, AdminDB
from keyboards.inline_kb import get_comments_keyboard, get_comment_view_keyboard
from keyboards.main_kb import get_cancel_keyboard, get_main_keyboard, get_admin_main_keyboard
from config import config

logger = logging.getLogger(__name__)
router = Router(name="comments")


@router.callback_query(F.data.startswith("comment:write:"))
async def comment_write_start(callback: CallbackQuery, t, state: FSMContext):
    parts = callback.data.split(":")
    content_type = parts[2]  # chapter yoki episode
    content_id = int(parts[3])

    await state.update_data(comment_content_type=content_type, comment_content_id=content_id)
    await state.set_state("comment:waiting_text")

    text = t.COMMENT_WRITE.format(min=config.min_comment_length, max=config.max_comment_length)
    await callback.message.answer(text, reply_markup=get_cancel_keyboard())
    await callback.answer()


@router.message(StateFilter("comment:waiting_text"), F.text.in_(["❌ Bekor qilish", "❌ Отмена"]))
async def comment_cancel(message: Message, t, lang: str, is_admin: bool, state: FSMContext):
    await state.clear()
    kb = get_admin_main_keyboard(lang) if is_admin else get_main_keyboard(lang)
    await message.answer(t.MAIN_MENU, reply_markup=kb)


@router.message(StateFilter("comment:waiting_text"))
async def comment_text_received(message: Message, db_user, t, lang: str, is_admin: bool, state: FSMContext):
    data = await state.get_data()
    content_type = data.get("comment_content_type")
    content_id = data.get("comment_content_id")

    text = message.text.strip()

    if len(text) < config.min_comment_length:
        await message.answer(t.COMMENT_TOO_SHORT.format(min=config.min_comment_length))
        return

    if len(text) > config.max_comment_length:
        await message.answer(t.COMMENT_TOO_LONG.format(max=config.max_comment_length))
        return

    is_spoiler = "[SPOILER]" in text.upper()
    clean_text = text.replace("[SPOILER]", "").replace("[spoiler]", "").strip() if is_spoiler else text

    await CommentDB.create(
        user_id=db_user.id,
        content_type=content_type,
        content_id=content_id,
        text=clean_text if is_spoiler else text,
        is_spoiler=is_spoiler,
    )

    await state.clear()
    kb = get_admin_main_keyboard(lang) if is_admin else get_main_keyboard(lang)
    await message.answer(t.COMMENT_SUCCESS, reply_markup=kb)


@router.callback_query(F.data.startswith("comment:list:"))
async def comment_list_callback(callback: CallbackQuery, db_user, t, lang: str, is_admin: bool):
    parts = callback.data.split(":")
    content_type = parts[2]
    content_id = int(parts[3])
    page = int(parts[4])

    comments, total = await CommentDB.get_list(content_type, content_id, page=page)

    if total == 0:
        await callback.answer(t.COMMENTS_EMPTY, show_alert=True)
        return

    total_pages = max(1, -(-total // config.page_size))
    text = t.COMMENTS_LIST.format(total=total, page=page, total_pages=total_pages)
    kb = get_comments_keyboard(comments, content_type, content_id, page, total, is_admin, lang)

    await callback.message.answer(text, reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data.startswith("comment:view:"))
async def comment_view_callback(callback: CallbackQuery, db_user, t, lang: str, is_admin: bool):
    comment_id = int(callback.data.split(":")[2])

    from database import get_session, Comment, select
    async with get_session() as session:
        result = await session.execute(select(Comment).where(Comment.id == comment_id))
        comment = result.scalar_one_or_none()

    if not comment:
        await callback.answer(t.ERROR_NOT_FOUND, show_alert=True)
        return

    is_own = comment.user_id == db_user.id

    text = t.COMMENT_ITEM.format(
        name="Foydalanuvchi",  # Anonim ko'rsatish, xohlasa user.full_name qo'shiladi
        text=comment.text,
        likes=comment.likes,
        dislikes=comment.dislikes,
    )

    kb = get_comment_view_keyboard(comment.id, comment.likes, comment.dislikes, is_own, is_admin, lang)
    await callback.message.answer(text, reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data.startswith("comment:like:"))
async def comment_like_callback(callback: CallbackQuery, db_user, t, lang: str, is_admin: bool):
    comment_id = int(callback.data.split(":")[2])
    is_active, likes, dislikes = await CommentDB.toggle_like(comment_id, db_user.id, liked=True)
    await callback.answer("👍" if is_active else "↩️")
    await _refresh_comment_keyboard(callback, comment_id, db_user, likes, dislikes, is_admin, lang)


@router.callback_query(F.data.startswith("comment:dislike:"))
async def comment_dislike_callback(callback: CallbackQuery, db_user, t, lang: str, is_admin: bool):
    comment_id = int(callback.data.split(":")[2])
    is_active, likes, dislikes = await CommentDB.toggle_like(comment_id, db_user.id, liked=False)
    await callback.answer("👎" if is_active else "↩️")
    await _refresh_comment_keyboard(callback, comment_id, db_user, likes, dislikes, is_admin, lang)


async def _refresh_comment_keyboard(callback, comment_id, db_user, likes, dislikes, is_admin, lang):
    try:
        from database import get_session, Comment, select
        async with get_session() as session:
            result = await session.execute(select(Comment).where(Comment.id == comment_id))
            comment = result.scalar_one_or_none()

        is_own = comment.user_id == db_user.id if comment else False

        from keyboards.inline_kb import get_comment_view_keyboard
        kb = get_comment_view_keyboard(comment_id, likes, dislikes, is_own, is_admin, lang)
        await callback.message.edit_reply_markup(reply_markup=kb)
    except Exception:
        pass


@router.callback_query(F.data.startswith("comment:report:"))
async def comment_report_callback(callback: CallbackQuery, t, bot):
    comment_id = int(callback.data.split(":")[2])
    from config import config as cfg

    try:
        await bot.send_message(
            cfg.admin.president_id,
            f"🚩 <b>Sharh haqida shikoyat!</b>\n\nComment ID: <code>{comment_id}</code>",
            parse_mode="HTML",
        )
    except Exception as e:
        logger.error(f"Shikoyat yuborishda xato: {e}")

    await callback.answer("🚩 Shikoyat yuborildi!", show_alert=True)


@router.callback_query(F.data.startswith("comment:delete:"))
async def comment_delete_callback(callback: CallbackQuery, db_user, t, is_admin: bool):
    comment_id = int(callback.data.split(":")[2])

    from database import get_session, Comment, select
    async with get_session() as session:
        result = await session.execute(select(Comment).where(Comment.id == comment_id))
        comment = result.scalar_one_or_none()

    if not comment:
        await callback.answer(t.ERROR_NOT_FOUND, show_alert=True)
        return

    is_own = comment.user_id == db_user.id
    if not is_own and not is_admin:
        await callback.answer(t.ERROR_PERMISSION_DENIED, show_alert=True)
        return

    await CommentDB.delete(comment_id)
    await callback.message.edit_text("🗑 Sharh o'chirildi!")
    await callback.answer()
