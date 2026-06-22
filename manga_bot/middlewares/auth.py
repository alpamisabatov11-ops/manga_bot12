"""
auth.py — Foydalanuvchi autentifikatsiya va majburiy obuna middleware
"""

import logging
from typing import Any, Awaitable, Callable, Dict

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, Message, CallbackQuery

from config import config
from database import UserDB, AdminDB, SettingsDB

logger = logging.getLogger(__name__)


class AdminGuardMiddleware(BaseMiddleware):
    """
    Oxirgi himoya qatlami: agar callback_data "admin:" bilan boshlansa
    (yoki boshqa admin-only prefikslar), lekin foydalanuvchi admin bo'lmasa —
    handler chaqirilishidan oldin to'xtatadi.

    Bu har bir handler ichida alohida is_admin tekshirishni unutib qoldirish
    xavfini bartaraf etadi — har qanday holatda ham admin bo'lmagan foydalanuvchi
    admin funksiyalariga kira olmaydi.
    """

    ADMIN_PREFIXES = (
        "admin:", "settings:", "backup:", "broadcast:", "stats:",
        "logs:", "genre:", "status:", "premium_select:", "18plus_select:",
        "chapter:post:",
    )

    # Bu prefikslar admin: bilan boshlanmaydi, lekin faqat admin handlerlarida
    # ishlatiladi va foydalanuvchi tomonidan chaqirilmasligi kerak
    EXACT_USER_EXCEPTIONS = {
        # Foydalanuvchilar uchun ham ishlatiladigan umumiy callbacklar bu yerda yo'q,
        # chunki ular yuqoridagi prefikslar bilan boshlanmaydi
    }

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        if isinstance(event, CallbackQuery) and event.data:
            if event.data.startswith(self.ADMIN_PREFIXES):
                is_admin = data.get("is_admin", False)
                if not is_admin:
                    t = data.get("t")
                    text = t.ERROR_PERMISSION_DENIED if t else "⛔ Ruxsat yo'q!"
                    await event.answer(text, show_alert=True)
                    logger.warning(
                        f"⛔ Admin callback bloklandi: user_id={event.from_user.id}, "
                        f"data={event.data}"
                    )
                    return

        return await handler(event, data)


class AuthMiddleware(BaseMiddleware):
    """
    Har bir so'rovda:
    1. Foydalanuvchini DB ga saqlash yoki yangilash
    2. Bloklangan foydalanuvchilarni to'xtatish
    3. Majburiy obuna tekshirish (premium bo'lmaganlar uchun)
    4. Texnik ishlar rejimini tekshirish
    5. User ma'lumotlarini handler ga uzatish
    """

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:

        # Foydalanuvchi ma'lumotlarini olish
        user = None
        if isinstance(event, Message):
            user = event.from_user
        elif isinstance(event, CallbackQuery):
            user = event.from_user

        if not user:
            return await handler(event, data)

        user_id = user.id

        # President admin har doim o'tadi
        if user_id == config.admin.president_id:
            db_user, is_new = await UserDB.get_or_create(
                user_id=user_id,
                username=user.username,
                full_name=user.full_name,
            )
            data["db_user"] = db_user
            data["lang"] = db_user.language
            data["is_admin"] = True
            data["admin_level"] = "president"
            data["is_new_user"] = is_new
            return await handler(event, data)

        # DB dan foydalanuvchini olish
        db_user = await UserDB.get(user_id)

        # Yangi foydalanuvchi
        is_new_user = False
        if not db_user:
            # Referal tekshirish
            referred_by = None
            if isinstance(event, Message) and event.text and event.text.startswith("/start"):
                parts = event.text.split()
                if len(parts) > 1:
                    param = parts[1]
                    if param.startswith("ref_"):
                        ref_code = param[4:]
                        ref_user = await UserDB.get_by_referral_code(ref_code)
                        if ref_user and ref_user.id != user_id:
                            referred_by = ref_user.id

            db_user, is_new = await UserDB.get_or_create(
                user_id=user_id,
                username=user.username,
                full_name=user.full_name,
                referred_by=referred_by,
            )
            is_new_user = is_new
        else:
            # Mavjud foydalanuvchi — username/name yangilash
            db_user, _ = await UserDB.get_or_create(
                user_id=user_id,
                username=user.username,
                full_name=user.full_name,
            )

        # Bloklangan foydalanuvchi
        if db_user.is_blocked:
            from locales import uz, ru
            t = uz if db_user.language == "uz" else ru
            if isinstance(event, Message):
                await event.answer(t.BLOCKED)
            elif isinstance(event, CallbackQuery):
                await event.answer(t.BLOCKED, show_alert=True)
            return

        # Texnik ishlar rejimi (faqat adminlar o'tadi)
        maintenance = await SettingsDB.get("maintenance_mode", "false")
        if maintenance == "true":
            admin_level = await AdminDB.get_level(user_id)
            if not admin_level:
                from locales import uz, ru
                t = uz if db_user.language == "uz" else ru
                if isinstance(event, Message):
                    await event.answer(t.MAINTENANCE_USER_MSG)
                elif isinstance(event, CallbackQuery):
                    await event.answer("🔧 Texnik ishlar...", show_alert=True)
                return

        # Admin darajasini tekshirish
        admin_level = await AdminDB.get_level(user_id)

        # Ma'lumotlarni handler ga uzatish
        data["db_user"] = db_user
        data["lang"] = db_user.language
        data["is_admin"] = admin_level is not None
        data["admin_level"] = admin_level or "user"
        data["is_new_user"] = is_new_user

        return await handler(event, data)


class SubscriptionMiddleware(BaseMiddleware):
    """
    Majburiy obuna tekshirish.
    Premium foydalanuvchilar va adminlar o'tadi.
    /start va obuna tekshirish callbacklari ham o'tadi.
    """

    SKIP_CALLBACKS = {"check_subscription", "lang:", "noop"}
    SKIP_COMMANDS = {"/start", "/help"}

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        db_user = data.get("db_user")
        admin_level = data.get("admin_level", "user")

        if not db_user:
            return await handler(event, data)

        # Adminlar va premium foydalanuvchilar majburiy obunadan ozod
        if admin_level != "user" or db_user.is_premium:
            return await handler(event, data)

        # /start va /help komandalari o'tadi
        if isinstance(event, Message):
            if event.text and any(event.text.startswith(cmd) for cmd in self.SKIP_COMMANDS):
                return await handler(event, data)

        # Obuna tekshirish callback o'tadi
        if isinstance(event, CallbackQuery):
            if event.data and any(event.data.startswith(cb) for cb in self.SKIP_CALLBACKS):
                return await handler(event, data)

        # Kanallar sozlamalarini olish
        required_channels = await SettingsDB.get("required_channels", "")
        if not required_channels:
            # Sozlamada kanal yo'q — o'tadi
            return await handler(event, data)

        channels = [ch.strip() for ch in required_channels.split(",") if ch.strip()]
        if not channels:
            return await handler(event, data)

        # Obunani tekshirish
        bot = data.get("bot")
        if not bot:
            return await handler(event, data)

        unsubscribed = []
        for channel in channels:
            try:
                member = await bot.get_chat_member(chat_id=channel, user_id=db_user.id)
                if member.status in ("left", "kicked", "restricted"):
                    unsubscribed.append(channel)
            except Exception as e:
                logger.warning(f"Kanal tekshirishda xato {channel}: {e}")

        if not unsubscribed:
            # Barcha kanallarga obuna — o'tadi
            return await handler(event, data)

        # Obuna kerak — klaviatura ko'rsatish
        from locales import uz, ru
        t = uz if db_user.language == "uz" else ru
        from keyboards.inline_kb import get_subscription_keyboard

        # Kanal ma'lumotlarini yig'ish
        channel_list = []
        for channel in unsubscribed:
            try:
                chat = await bot.get_chat(channel)
                invite_link = chat.invite_link or f"https://t.me/{channel.lstrip('@')}"
                channel_list.append({"name": chat.title or channel, "url": invite_link})
            except Exception:
                channel_list.append({"name": channel, "url": f"https://t.me/{channel.lstrip('@')}"})

        kb = get_subscription_keyboard(channel_list, db_user.language)

        if isinstance(event, Message):
            await event.answer(t.SUBSCRIPTION_REQUIRED, reply_markup=kb)
        elif isinstance(event, CallbackQuery):
            await event.message.edit_text(t.SUBSCRIPTION_REQUIRED, reply_markup=kb)

        return
