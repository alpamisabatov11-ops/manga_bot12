"""
referral.py — Referal tizimi handlerlari
"""

import logging
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery

from keyboards.inline_kb import get_referral_keyboard
from config import config

logger = logging.getLogger(__name__)
router = Router(name="referral")


@router.callback_query(F.data == "profile:referral")
async def referral_info_callback(callback: CallbackQuery, db_user, t, lang: str):
    bot_info = await callback.bot.get_me()
    link = f"https://t.me/{bot_info.username}?start=ref_{db_user.referral_code}"

    text = t.REFERRAL_INFO.format(
        link=link,
        count=db_user.referral_count,
        bonus_days=db_user.referral_count * config.referral.bonus_days,
        bonus=config.referral.bonus_days,
    )

    kb = get_referral_keyboard(link, lang)
    await callback.message.edit_text(text, reply_markup=kb)
    await callback.answer()


@router.message(F.text.in_(["/ref"]))
async def ref_command(message: Message, db_user, t, lang: str):
    bot_info = await message.bot.get_me()
    link = f"https://t.me/{bot_info.username}?start=ref_{db_user.referral_code}"

    text = t.REFERRAL_INFO.format(
        link=link,
        count=db_user.referral_count,
        bonus_days=db_user.referral_count * config.referral.bonus_days,
        bonus=config.referral.bonus_days,
    )

    kb = get_referral_keyboard(link, lang)
    await message.answer(text, reply_markup=kb)
