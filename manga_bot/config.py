import os
from dataclasses import dataclass, field
from typing import List
from dotenv import load_dotenv

load_dotenv()


@dataclass
class BotConfig:
    token: str = os.getenv("BOT_TOKEN", "")
    parse_mode: str = "HTML"


@dataclass
class DatabaseConfig:
    url: str = os.getenv("DATABASE_URL", "")
    pool_size: int = 10
    max_overflow: int = 20
    pool_timeout: int = 30
    pool_recycle: int = 1800


@dataclass
class AdminConfig:
    # President admin ID - kod ichida qattiq yozilgan, hech kim o'zgartira olmaydi
    president_id: int = int(os.getenv("PRESIDENT_ADMIN_ID", "0"))


@dataclass
class PremiumConfig:
    price_1_month: int = int(os.getenv("PREMIUM_PRICE_1M", "15000"))
    price_3_month: int = int(os.getenv("PREMIUM_PRICE_3M", "40000"))
    price_1_year: int = int(os.getenv("PREMIUM_PRICE_1Y", "140000"))
    stars_1_month: int = int(os.getenv("PREMIUM_STARS_1M", "150"))
    stars_3_month: int = int(os.getenv("PREMIUM_STARS_3M", "400"))
    stars_1_year: int = int(os.getenv("PREMIUM_STARS_1Y", "1400"))
    early_access_hours: int = int(os.getenv("PREMIUM_EARLY_HOURS", "24"))
    trial_days: int = int(os.getenv("PREMIUM_TRIAL_DAYS", "3"))
    reminder_days: List[int] = field(default_factory=lambda: [3, 1])


@dataclass
class ChannelConfig:
    post_channel_id: str = os.getenv("POST_CHANNEL_ID", "")
    required_channels: List[str] = field(
        default_factory=lambda: [
            ch.strip()
            for ch in os.getenv("REQUIRED_CHANNELS", "").split(",")
            if ch.strip()
        ]
    )


@dataclass
class PaymentConfig:
    click_merchant_id: str = os.getenv("CLICK_MERCHANT_ID", "")
    click_service_id: str = os.getenv("CLICK_SERVICE_ID", "")
    click_secret_key: str = os.getenv("CLICK_SECRET_KEY", "")
    click_account_number: str = os.getenv("CLICK_ACCOUNT_NUMBER", "")
    payme_merchant_id: str = os.getenv("PAYME_MERCHANT_ID", "")
    payme_secret_key: str = os.getenv("PAYME_SECRET_KEY", "")
    payme_account_number: str = os.getenv("PAYME_ACCOUNT_NUMBER", "")


@dataclass
class WebhookConfig:
    base_url: str = os.getenv("WEBHOOK_BASE_URL", "")
    path: str = os.getenv("WEBHOOK_PATH", "/webhook")
    host: str = os.getenv("WEBHOOK_HOST", "0.0.0.0")
    port: int = int(os.getenv("PORT", "8000"))

    @property
    def url(self) -> str:
        return f"{self.base_url}{self.path}"


@dataclass
class BackupConfig:
    auto_backup_hour: int = int(os.getenv("BACKUP_HOUR", "3"))
    auto_backup_minute: int = int(os.getenv("BACKUP_MINUTE", "0"))
    backup_dir: str = os.getenv("BACKUP_DIR", "backups")
    send_to_id: int = int(os.getenv("PRESIDENT_ADMIN_ID", "0"))


@dataclass
class ReferralConfig:
    bonus_days: int = int(os.getenv("REFERRAL_BONUS_DAYS", "3"))
    max_referrals: int = int(os.getenv("MAX_REFERRALS", "100"))


@dataclass
class AntifloodConfig:
    rate_limit: int = int(os.getenv("RATE_LIMIT", "30"))
    ban_time: int = int(os.getenv("FLOOD_BAN_TIME", "60"))


@dataclass
class CacheConfig:
    manga_list_ttl: int = 300
    anime_list_ttl: int = 300
    top_list_ttl: int = 600
    user_ttl: int = 60
    settings_ttl: int = 3600


@dataclass
class Config:
    bot: BotConfig = field(default_factory=BotConfig)
    db: DatabaseConfig = field(default_factory=DatabaseConfig)
    admin: AdminConfig = field(default_factory=AdminConfig)
    premium: PremiumConfig = field(default_factory=PremiumConfig)
    channel: ChannelConfig = field(default_factory=ChannelConfig)
    payment: PaymentConfig = field(default_factory=PaymentConfig)
    webhook: WebhookConfig = field(default_factory=WebhookConfig)
    backup: BackupConfig = field(default_factory=BackupConfig)
    referral: ReferralConfig = field(default_factory=ReferralConfig)
    antiflood: AntifloodConfig = field(default_factory=AntifloodConfig)
    cache: CacheConfig = field(default_factory=CacheConfig)
    page_size: int = 10
    max_history: int = 20
    min_search_length: int = 2
    min_comment_length: int = 5
    max_comment_length: int = 500
    max_warns: int = 3
    max_files_upload: int = 40


config = Config()

LANGUAGES = {
    "uz": "🇺🇿 O'zbek",
    "ru": "🇷🇺 Русский",
}

DEFAULT_LANGUAGE = "uz"


class ContentStatus:
    ONGOING = "ongoing"
    COMPLETED = "completed"
    DRAFT = "draft"
    LABELS = {
        "uz": {
            "ongoing": "🟢 Ongoing",
            "completed": "✅ Tugagan",
            "draft": "📝 Draft",
        },
        "ru": {
            "ongoing": "🟢 Онгоинг",
            "completed": "✅ Завершён",
            "draft": "📝 Черновик",
        }
    }


GENRES = [
    "⚔️ Jangi", "🏃 Sarguzasht", "💕 Romantika",
    "😂 Komediya", "🔮 Fantastika", "😱 Triller",
    "🎭 Drama", "🔞 18+", "🤺 Martial Arts",
    "🧙 Sehr", "🤖 Sci-Fi", "🏫 Maktab",
    "👻 Dahshat", "🕵️ Detektiv", "⚽ Sport",
]


class AdminLevel:
    PRESIDENT = "president"
    HEAD = "head"
    WORKER = "worker"
    LABELS = {
        "uz": {
            "president": "👑 President Admin",
            "head": "🔑 Bosh Admin",
            "worker": "🔧 Ishchi Admin",
        },
        "ru": {
            "president": "👑 Президент Админ",
            "head": "🔑 Главный Админ",
            "worker": "🔧 Рабочий Админ",
        }
    }


class PremiumDuration:
    ONE_MONTH = 30
    THREE_MONTHS = 90
    ONE_YEAR = 365
    LABELS = {
        "uz": {30: "1️⃣ 1 oy", 90: "3️⃣ 3 oy", 365: "1️⃣2️⃣ 1 yil"},
        "ru": {30: "1️⃣ 1 месяц", 90: "3️⃣ 3 месяца", 365: "1️⃣2️⃣ 1 год"}
    }


class PaymentMethod:
    STARS = "stars"
    CLICK = "click"
    PAYME = "payme"
    MANUAL = "manual"
    LABELS = {
        "uz": {
            "stars": "⭐ Telegram Stars",
            "click": "💳 Click",
            "payme": "💳 Payme",
            "manual": "👤 Admin orqali",
        },
        "ru": {
            "stars": "⭐ Telegram Stars",
            "click": "💳 Click",
            "payme": "💳 Payme",
            "manual": "👤 Через админа",
        }
    }
