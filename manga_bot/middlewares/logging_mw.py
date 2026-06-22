"""
logging_mw.py — Loglash middleware
Xatolar va muhim hodisalarni DB ga yozadi
"""

import logging
import traceback
from typing import Any, Awaitable, Callable, Dict

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, Message, CallbackQuery

logger = logging.getLogger(__name__)


class LoggingMiddleware(BaseMiddleware):
    """
    Har bir so'rovni loglaydi.
    Xato bo'lsa — DB ga yozadi va foydalanuvchiga xabar beradi.
    """

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        user = None
        action = "unknown"

        if isinstance(event, Message):
            user = event.from_user
            action = f"message: {event.text[:50] if event.text else event.content_type}"
        elif isinstance(event, CallbackQuery):
            user = event.from_user
            action = f"callback: {event.data}"

        try:
            result = await handler(event, data)
            return result

        except Exception as e:
            user_id = user.id if user else None
            error_text = traceback.format_exc()

            logger.error(
                f"Xato | user_id={user_id} | action={action}\n{error_text}"
            )

            # DB ga yozish
            try:
                from database import SystemLog, get_session
                async with get_session() as session:
                    log = SystemLog(
                        level="ERROR",
                        message=f"{action}: {str(e)[:500]}",
                        user_id=user_id,
                    )
                    session.add(log)
                    await session.commit()
            except Exception as db_err:
                logger.error(f"Log DB ga yozishda xato: {db_err}")

            # Foydalanuvchiga xabar berish
            lang = data.get("lang", "uz")
            error_msg = (
                "❌ Xatolik yuz berdi. Iltimos qayta urinib ko'ring."
                if lang == "uz"
                else "❌ Произошла ошибка. Попробуйте ещё раз."
            )

            try:
                if isinstance(event, Message):
                    await event.answer(error_msg)
                elif isinstance(event, CallbackQuery):
                    await event.answer(error_msg, show_alert=True)
            except Exception:
                pass
