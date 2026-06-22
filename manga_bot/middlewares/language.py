"""
language.py — Til middleware
Har bir so'rovda foydalanuvchi tilini tekshiradi va matnlarni tayyorlaydi
"""

from typing import Any, Awaitable, Callable, Dict

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject

from config import DEFAULT_LANGUAGE


class LanguageMiddleware(BaseMiddleware):
    """
    db_user dan tilni olib, locales modulini data ga qo'shadi.
    Handler da: t = data["t"] orqali matnlarga kirish mumkin.
    """

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        db_user = data.get("db_user")
        lang = DEFAULT_LANGUAGE

        if db_user:
            lang = db_user.language or DEFAULT_LANGUAGE

        # Tilga mos matnlar modulini yuklash
        if lang == "ru":
            from locales import ru as t
        else:
            from locales import uz as t

        data["t"] = t
        data["lang"] = lang

        return await handler(event, data)
