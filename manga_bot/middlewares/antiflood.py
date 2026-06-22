"""
antiflood.py — Spam himoya middleware
"""

import logging
from typing import Any, Awaitable, Callable, Dict
from collections import defaultdict
from datetime import datetime, timedelta

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, Message, CallbackQuery

from config import config

logger = logging.getLogger(__name__)


class AntiFloodMiddleware(BaseMiddleware):
    """
    Har bir foydalanuvchi uchun so'rovlar sonini hisoblaydi.
    Limit oshsa — ban_time soniya kutishini talab qiladi.
    """

    def __init__(self):
        # {user_id: [timestamp1, timestamp2, ...]}
        self._requests: Dict[int, list] = defaultdict(list)
        # {user_id: ban_until}
        self._banned: Dict[int, datetime] = {}

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        user = None
        if isinstance(event, Message):
            user = event.from_user
        elif isinstance(event, CallbackQuery):
            user = event.from_user

        if not user:
            return await handler(event, data)

        user_id = user.id

        # President admin va bosh adminlar flooddan ozod
        admin_level = data.get("admin_level", "user")
        if admin_level in ("president", "head"):
            return await handler(event, data)

        now = datetime.utcnow()

        # Ban tekshirish
        if user_id in self._banned:
            ban_until = self._banned[user_id]
            if now < ban_until:
                remaining = int((ban_until - now).total_seconds())
                lang = data.get("lang", "uz")
                text = f"⏳ {remaining} soniya kuting..." if lang == "uz" else f"⏳ Подождите {remaining} секунд..."
                if isinstance(event, Message):
                    await event.answer(text)
                elif isinstance(event, CallbackQuery):
                    await event.answer(text, show_alert=True)
                return
            else:
                del self._banned[user_id]

        # So'rovlar sonini hisoblash (oxirgi 1 daqiqa ichida)
        window_start = now - timedelta(seconds=60)
        self._requests[user_id] = [
            ts for ts in self._requests[user_id] if ts > window_start
        ]
        self._requests[user_id].append(now)

        request_count = len(self._requests[user_id])

        if request_count > config.antiflood.rate_limit:
            # Ban
            ban_until = now + timedelta(seconds=config.antiflood.ban_time)
            self._banned[user_id] = ban_until
            self._requests[user_id] = []

            lang = data.get("lang", "uz")
            text = (
                f"⚠️ Juda ko'p so'rov! {config.antiflood.ban_time} soniya kuting."
                if lang == "uz"
                else f"⚠️ Слишком много запросов! Подождите {config.antiflood.ban_time} секунд."
            )
            if isinstance(event, Message):
                await event.answer(text)
            elif isinstance(event, CallbackQuery):
                await event.answer(text, show_alert=True)

            logger.warning(f"Flood ban: user_id={user_id}, requests={request_count}")
            return

        return await handler(event, data)

    def cleanup(self):
        """Eski ma'lumotlarni tozalash (scheduler orqali chaqiriladi)"""
        now = datetime.utcnow()
        window_start = now - timedelta(seconds=60)

        # Eski so'rovlarni o'chirish
        for user_id in list(self._requests.keys()):
            self._requests[user_id] = [
                ts for ts in self._requests[user_id] if ts > window_start
            ]
            if not self._requests[user_id]:
                del self._requests[user_id]

        # Muddati tugagan banlarni o'chirish
        for user_id in list(self._banned.keys()):
            if self._banned[user_id] < now:
                del self._banned[user_id]
