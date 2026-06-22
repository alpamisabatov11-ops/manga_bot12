"""
payments.py — To'lov tizimlari (Click, Payme, Telegram Stars)
"""

import hashlib
import logging
from typing import Optional

from config import config

logger = logging.getLogger(__name__)


def generate_click_link(amount: int, transaction_id: str) -> str:
    """
    Click to'lov havolasini yaratish.
    Click Checkout API uchun.
    """
    merchant_id = config.payment.click_merchant_id
    service_id = config.payment.click_service_id

    if not merchant_id or not service_id:
        return ""

    base_url = "https://my.click.uz/services/pay"
    params = (
        f"?service_id={service_id}"
        f"&merchant_id={merchant_id}"
        f"&amount={amount}"
        f"&transaction_param={transaction_id}"
    )
    return base_url + params


def generate_payme_link(amount: int, transaction_id: str) -> str:
    """
    Payme to'lov havolasini yaratish.
    Payme Checkout uchun base64 encoded params.
    """
    import base64

    merchant_id = config.payment.payme_merchant_id
    if not merchant_id:
        return ""

    # Payme summa tiyin (so'm * 100) da kutadi
    amount_tiyin = amount * 100

    params = f"m={merchant_id};ac.transaction_id={transaction_id};a={amount_tiyin}"
    encoded = base64.b64encode(params.encode()).decode()

    return f"https://checkout.paycom.uz/{encoded}"


def verify_click_signature(data: dict) -> bool:
    """
    Click webhook signature tekshirish.
    Click POST so'rovlarini tasdiqlash uchun.
    """
    secret_key = config.payment.click_secret_key
    if not secret_key:
        return False

    click_trans_id = data.get("click_trans_id", "")
    service_id = data.get("service_id", "")
    merchant_trans_id = data.get("merchant_trans_id", "")
    amount = data.get("amount", "")
    action = data.get("action", "")
    sign_time = data.get("sign_time", "")
    received_sign = data.get("sign_string", "")

    raw = f"{click_trans_id}{service_id}{secret_key}{merchant_trans_id}{amount}{action}{sign_time}"
    expected_sign = hashlib.md5(raw.encode()).hexdigest()

    return expected_sign == received_sign


def verify_payme_auth(auth_header: str) -> bool:
    """Payme Basic Auth tekshirish"""
    import base64

    if not auth_header or not auth_header.startswith("Basic "):
        return False

    try:
        encoded = auth_header[6:]
        decoded = base64.b64decode(encoded).decode()
        login, password = decoded.split(":", 1)
        return login == "Paycom" and password == config.payment.payme_secret_key
    except Exception:
        return False


async def calculate_stars_amount(duration_days: int) -> int:
    """Premium muddatiga mos Telegram Stars miqdorini DB dan yoki config dan olish"""
    from database import SettingsDB

    async def get_int(key, default):
        val = await SettingsDB.get(key, "")
        return int(val) if val and val.isdigit() else default

    mapping = {
        30: await get_int("premium_stars_1m", config.premium.stars_1_month),
        90: await get_int("premium_stars_3m", config.premium.stars_3_month),
        365: await get_int("premium_stars_1y", config.premium.stars_1_year),
    }
    return mapping.get(duration_days, config.premium.stars_1_month)


async def calculate_price(duration_days: int) -> int:
    """Premium muddatiga mos narxni DB dan yoki config dan olish (so'mda)"""
    from database import SettingsDB

    async def get_int(key, default):
        val = await SettingsDB.get(key, "")
        return int(val) if val and val.isdigit() else default

    mapping = {
        30: await get_int("premium_price_1m", config.premium.price_1_month),
        90: await get_int("premium_price_3m", config.premium.price_3_month),
        365: await get_int("premium_price_1y", config.premium.price_1_year),
    }
    return mapping.get(duration_days, config.premium.price_1_month)


def generate_transaction_comment(user_id: int) -> str:
    """To'lov uchun izoh matni yaratish"""
    return f"PREMIUM_{user_id}"
