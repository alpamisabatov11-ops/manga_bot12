"""
database.py — PostgreSQL bilan ishlash
SQLAlchemy async + asyncpg
"""

import logging
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any

from sqlalchemy import (
    Column, Integer, BigInteger, String, Text, Boolean,
    DateTime, Float, ForeignKey, Enum, UniqueConstraint,
    Index, select, update, delete, func, and_, or_, desc, asc
)
from sqlalchemy.ext.asyncio import (
    AsyncSession, AsyncEngine,
    create_async_engine, async_sessionmaker
)
from sqlalchemy.orm import DeclarativeBase, relationship, selectinload
from sqlalchemy.dialects.postgresql import ARRAY

from config import config, AdminLevel, ContentStatus, PaymentMethod

logger = logging.getLogger(__name__)

# ==============================
# ENGINE VA SESSION
# ==============================

engine: Optional[AsyncEngine] = None
async_session: Optional[async_sessionmaker] = None


async def init_db():
    """Ma'lumotlar bazasini ishga tushirish"""
    global engine, async_session

    engine = create_async_engine(
        config.db.url,
        pool_size=config.db.pool_size,
        max_overflow=config.db.max_overflow,
        pool_timeout=config.db.pool_timeout,
        pool_recycle=config.db.pool_recycle,
        echo=False,  # True qilsangiz SQL loglar chiqadi
        future=True,
    )

    async_session = async_sessionmaker(
        engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autoflush=False,
        autocommit=False,
    )

    # Barcha jadvallarni yaratish
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    logger.info("✅ Database ulandi va jadvallar yaratildi")


async def close_db():
    """Ma'lumotlar bazasini yopish"""
    global engine
    if engine:
        await engine.dispose()
        logger.info("✅ Database ulanishi yopildi")


def get_session() -> AsyncSession:
    """Session olish"""
    return async_session()


# ==============================
# BASE MODEL
# ==============================

class Base(DeclarativeBase):
    pass


# ==============================
# JADVALLAR (MODELS)
# ==============================

class User(Base):
    """Foydalanuvchilar jadvali"""
    __tablename__ = "users"

    id = Column(BigInteger, primary_key=True)  # Telegram ID
    username = Column(String(64), nullable=True)
    full_name = Column(String(256), nullable=False)
    language = Column(String(2), default="uz", nullable=False)
    is_blocked = Column(Boolean, default=False)
    is_premium = Column(Boolean, default=False)
    premium_until = Column(DateTime, nullable=True)
    warns = Column(Integer, default=0)
    referral_code = Column(String(32), unique=True, nullable=True)
    referred_by = Column(BigInteger, ForeignKey("users.id"), nullable=True)
    referral_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_active = Column(DateTime, default=datetime.utcnow)

    # Relationships
    history = relationship("ReadHistory", back_populates="user", cascade="all, delete-orphan")
    favorites = relationship("Favorite", back_populates="user", cascade="all, delete-orphan")
    comments = relationship("Comment", back_populates="user", cascade="all, delete-orphan")
    notifications = relationship("Notification", back_populates="user", cascade="all, delete-orphan")
    payments = relationship("Payment", back_populates="user", cascade="all, delete-orphan")

    __table_args__ = (
        Index("idx_users_is_premium", "is_premium"),
        Index("idx_users_created_at", "created_at"),
    )


class Admin(Base):
    """Adminlar jadvali"""
    __tablename__ = "admins"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, ForeignKey("users.id"), unique=True, nullable=False)
    level = Column(String(16), default=AdminLevel.WORKER, nullable=False)
    added_by = Column(BigInteger, nullable=True)
    added_at = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)


class Manga(Base):
    """Mangalar jadvali"""
    __tablename__ = "mangas"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(256), nullable=False)
    description = Column(Text, nullable=True)
    cover_file_id = Column(String(256), nullable=True)  # Telegram file_id
    genres = Column(Text, nullable=True)  # JSON string
    status = Column(String(16), default=ContentStatus.ONGOING)
    is_premium = Column(Boolean, default=False)
    is_18plus = Column(Boolean, default=False)
    views = Column(Integer, default=0)
    rating_sum = Column(Float, default=0.0)
    rating_count = Column(Integer, default=0)
    likes = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    added_by = Column(BigInteger, nullable=True)

    # Relationships
    chapters = relationship("Chapter", back_populates="manga", cascade="all, delete-orphan", order_by="Chapter.number")

    @property
    def rating(self) -> float:
        if self.rating_count == 0:
            return 0.0
        return round(self.rating_sum / self.rating_count, 1)

    @property
    def chapters_count(self) -> int:
        try:
            return len(self.chapters) if self.chapters else 0
        except Exception:
            return 0

    __table_args__ = (
        Index("idx_mangas_status", "status"),
        Index("idx_mangas_views", "views"),
        Index("idx_mangas_created_at", "created_at"),
    )


class Chapter(Base):
    """Manga boblari jadvali"""
    __tablename__ = "chapters"

    id = Column(Integer, primary_key=True, autoincrement=True)
    manga_id = Column(Integer, ForeignKey("mangas.id"), nullable=False)
    number = Column(Integer, nullable=False)  # Bob raqami
    title = Column(String(256), nullable=True)  # Ixtiyoriy nom
    file_id = Column(String(256), nullable=False)  # Telegram file_id
    file_size = Column(Integer, nullable=True)  # Bayt
    views = Column(Integer, default=0)
    likes = Column(Integer, default=0)
    is_premium = Column(Boolean, default=False)
    # Oddiy userlarga ko'rinish vaqti (premium early access uchun)
    available_at = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)
    added_by = Column(BigInteger, nullable=True)

    # Relationships
    manga = relationship("Manga", back_populates="chapters")
    comments = relationship("Comment", back_populates="chapter", cascade="all, delete-orphan")

    __table_args__ = (
        UniqueConstraint("manga_id", "number", name="uq_chapter_manga_number"),
        Index("idx_chapters_manga_id", "manga_id"),
        Index("idx_chapters_number", "number"),
    )


class Anime(Base):
    """Animalar jadvali"""
    __tablename__ = "animes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(256), nullable=False)
    description = Column(Text, nullable=True)
    cover_file_id = Column(String(256), nullable=True)
    genres = Column(Text, nullable=True)
    status = Column(String(16), default=ContentStatus.ONGOING)
    is_premium = Column(Boolean, default=False)
    is_18plus = Column(Boolean, default=False)
    views = Column(Integer, default=0)
    rating_sum = Column(Float, default=0.0)
    rating_count = Column(Integer, default=0)
    likes = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    added_by = Column(BigInteger, nullable=True)

    # Relationships
    episodes = relationship("Episode", back_populates="anime", cascade="all, delete-orphan", order_by="Episode.number")

    @property
    def rating(self) -> float:
        if self.rating_count == 0:
            return 0.0
        return round(self.rating_sum / self.rating_count, 1)

    @property
    def episodes_count(self) -> int:
        try:
            return len(self.episodes) if self.episodes else 0
        except Exception:
            return 0

    __table_args__ = (
        Index("idx_animes_status", "status"),
        Index("idx_animes_views", "views"),
    )


class Episode(Base):
    """Anime seriyalari jadvali"""
    __tablename__ = "episodes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    anime_id = Column(Integer, ForeignKey("animes.id"), nullable=False)
    number = Column(Integer, nullable=False)
    title = Column(String(256), nullable=True)
    file_id = Column(String(256), nullable=False)
    file_size = Column(Integer, nullable=True)
    views = Column(Integer, default=0)
    likes = Column(Integer, default=0)
    is_premium = Column(Boolean, default=False)
    available_at = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)
    added_by = Column(BigInteger, nullable=True)

    # Relationships
    anime = relationship("Anime", back_populates="episodes")
    comments = relationship("Comment", back_populates="episode", cascade="all, delete-orphan")

    __table_args__ = (
        UniqueConstraint("anime_id", "number", name="uq_episode_anime_number"),
        Index("idx_episodes_anime_id", "anime_id"),
    )


class Favorite(Base):
    """Sevimlilar jadvali"""
    __tablename__ = "favorites"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, ForeignKey("users.id"), nullable=False)
    content_type = Column(String(8), nullable=False)  # "manga" yoki "anime"
    content_id = Column(Integer, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="favorites")

    __table_args__ = (
        UniqueConstraint("user_id", "content_type", "content_id", name="uq_favorite"),
        Index("idx_favorites_user_id", "user_id"),
    )


class ReadHistory(Base):
    """O'qish/ko'rish tarixi jadvali"""
    __tablename__ = "read_history"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, ForeignKey("users.id"), nullable=False)
    content_type = Column(String(8), nullable=False)  # "manga" yoki "anime"
    content_id = Column(Integer, nullable=False)
    content_title = Column(String(256), nullable=False)
    last_item_number = Column(Integer, nullable=False)  # Bob/seriya raqami
    last_item_id = Column(Integer, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="history")

    __table_args__ = (
        UniqueConstraint("user_id", "content_type", "content_id", name="uq_history"),
        Index("idx_history_user_id", "user_id"),
        Index("idx_history_updated_at", "updated_at"),
    )


class Notification(Base):
    """Kuzatish/bildirishnoma jadvali"""
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, ForeignKey("users.id"), nullable=False)
    content_type = Column(String(8), nullable=False)
    content_id = Column(Integer, nullable=False)
    is_active = Column(Boolean, default=True)
    notify_hour = Column(Integer, nullable=True)  # Soat (0-23), None = darhol
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="notifications")

    __table_args__ = (
        UniqueConstraint("user_id", "content_type", "content_id", name="uq_notification"),
        Index("idx_notifications_user_id", "user_id"),
    )


class Comment(Base):
    """Sharhlar jadvali"""
    __tablename__ = "comments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, ForeignKey("users.id"), nullable=False)
    content_type = Column(String(8), nullable=False)  # "chapter" yoki "episode"
    chapter_id = Column(Integer, ForeignKey("chapters.id"), nullable=True)
    episode_id = Column(Integer, ForeignKey("episodes.id"), nullable=True)
    text = Column(Text, nullable=False)
    is_spoiler = Column(Boolean, default=False)
    likes = Column(Integer, default=0)
    dislikes = Column(Integer, default=0)
    is_approved = Column(Boolean, default=True)  # Moderatsiya
    is_deleted = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="comments")
    chapter = relationship("Chapter", back_populates="comments")
    episode = relationship("Episode", back_populates="comments")

    __table_args__ = (
        Index("idx_comments_chapter_id", "chapter_id"),
        Index("idx_comments_episode_id", "episode_id"),
    )


class Rating(Base):
    """Reyting jadvali (foydalanuvchi bahosi)"""
    __tablename__ = "ratings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, ForeignKey("users.id"), nullable=False)
    content_type = Column(String(8), nullable=False)  # "manga" yoki "anime"
    content_id = Column(Integer, nullable=False)
    score = Column(Integer, nullable=False)  # 1-5
    created_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        UniqueConstraint("user_id", "content_type", "content_id", name="uq_rating"),
    )


class Like(Base):
    """Like jadvali (bob/seriya uchun)"""
    __tablename__ = "likes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, ForeignKey("users.id"), nullable=False)
    content_type = Column(String(16), nullable=False)  # "chapter" yoki "episode"
    content_id = Column(Integer, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        UniqueConstraint("user_id", "content_type", "content_id", name="uq_like"),
    )


class Payment(Base):
    """To'lovlar jadvali"""
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, ForeignKey("users.id"), nullable=False)
    method = Column(String(16), nullable=False)  # stars, click, payme, manual
    amount = Column(Integer, nullable=False)  # So'mda
    stars_amount = Column(Integer, nullable=True)  # Stars miqdori
    duration_days = Column(Integer, nullable=False)  # Premium kunlar
    status = Column(String(16), default="pending")  # pending, confirmed, rejected
    receipt_file_id = Column(String(256), nullable=True)  # Chek rasmi
    confirmed_by = Column(BigInteger, nullable=True)  # Admin ID
    created_at = Column(DateTime, default=datetime.utcnow)
    confirmed_at = Column(DateTime, nullable=True)

    # Relationships
    user = relationship("User", back_populates="payments")

    __table_args__ = (
        Index("idx_payments_user_id", "user_id"),
        Index("idx_payments_status", "status"),
    )


class PromoCode(Base):
    """Promo-kodlar jadvali"""
    __tablename__ = "promo_codes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(32), unique=True, nullable=False)
    duration_days = Column(Integer, nullable=False)
    max_uses = Column(Integer, nullable=True)  # None = cheksiz
    used_count = Column(Integer, default=0)
    expires_at = Column(DateTime, nullable=True)
    is_active = Column(Boolean, default=True)
    created_by = Column(BigInteger, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        Index("idx_promo_codes_code", "code"),
    )


class PromoCodeUsage(Base):
    """Promo-kod ishlatish tarixi"""
    __tablename__ = "promo_code_usages"

    id = Column(Integer, primary_key=True, autoincrement=True)
    promo_code_id = Column(Integer, ForeignKey("promo_codes.id"), nullable=False)
    user_id = Column(BigInteger, ForeignKey("users.id"), nullable=False)
    used_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        UniqueConstraint("promo_code_id", "user_id", name="uq_promo_usage"),
    )


class BotSettings(Base):
    """Bot sozlamalari jadvali (key-value)"""
    __tablename__ = "bot_settings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    key = Column(String(64), unique=True, nullable=False)
    value = Column(Text, nullable=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    updated_by = Column(BigInteger, nullable=True)


class AdminLog(Base):
    """Admin harakatlari loglari"""
    __tablename__ = "admin_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    admin_id = Column(BigInteger, nullable=False)
    admin_level = Column(String(16), nullable=False)
    action = Column(String(64), nullable=False)
    details = Column(Text, nullable=True)
    target_id = Column(BigInteger, nullable=True)  # Target user/content ID
    created_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        Index("idx_admin_logs_admin_id", "admin_id"),
        Index("idx_admin_logs_created_at", "created_at"),
    )


class SystemLog(Base):
    """Tizim xatolari loglari"""
    __tablename__ = "system_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    level = Column(String(16), nullable=False)  # ERROR, WARNING, INFO
    message = Column(Text, nullable=False)
    user_id = Column(BigInteger, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        Index("idx_system_logs_level", "level"),
        Index("idx_system_logs_created_at", "created_at"),
    )


# ==============================
# DATABASE OPERATIONS (CRUD)
# ==============================

class UserDB:
    """Foydalanuvchilar bilan ishlash"""

    @staticmethod
    async def get_or_create(
        user_id: int,
        username: Optional[str],
        full_name: str,
        referred_by: Optional[int] = None
    ) -> tuple[User, bool]:
        """Foydalanuvchini olish yoki yaratish. (user, is_new) qaytaradi"""
        async with get_session() as session:
            # Mavjudligini tekshirish
            result = await session.execute(
                select(User).where(User.id == user_id)
            )
            user = result.scalar_one_or_none()

            if user:
                # Mavjud bo'lsa — username va last_active yangilanadi
                user.username = username
                user.full_name = full_name
                user.last_active = datetime.utcnow()
                await session.commit()
                return user, False

            # Yangi foydalanuvchi
            import secrets
            referral_code = secrets.token_urlsafe(8)

            user = User(
                id=user_id,
                username=username,
                full_name=full_name,
                referral_code=referral_code,
                referred_by=referred_by,
            )
            session.add(user)

            # Referal bergan odamga bonus
            if referred_by:
                await session.execute(
                    update(User)
                    .where(User.id == referred_by)
                    .values(
                        referral_count=User.referral_count + 1
                    )
                )
                # Referal bonus premium qo'shish
                referrer = await session.execute(
                    select(User).where(User.id == referred_by)
                )
                referrer = referrer.scalar_one_or_none()
                if referrer:
                    bonus_days = config.referral.bonus_days
                    now = datetime.utcnow()
                    if referrer.is_premium and referrer.premium_until and referrer.premium_until > now:
                        new_until = referrer.premium_until + timedelta(days=bonus_days)
                    else:
                        new_until = now + timedelta(days=bonus_days)
                    await session.execute(
                        update(User)
                        .where(User.id == referred_by)
                        .values(is_premium=True, premium_until=new_until)
                    )

            await session.commit()
            await session.refresh(user)
            return user, True

    @staticmethod
    async def get(user_id: int) -> Optional[User]:
        async with get_session() as session:
            result = await session.execute(
                select(User).where(User.id == user_id)
            )
            return result.scalar_one_or_none()

    @staticmethod
    async def update_language(user_id: int, language: str):
        async with get_session() as session:
            await session.execute(
                update(User).where(User.id == user_id).values(language=language)
            )
            await session.commit()

    @staticmethod
    async def set_premium(user_id: int, days: int):
        """Premium berish yoki uzaytirish"""
        async with get_session() as session:
            user = await session.execute(select(User).where(User.id == user_id))
            user = user.scalar_one_or_none()
            if not user:
                return
            now = datetime.utcnow()
            if user.is_premium and user.premium_until and user.premium_until > now:
                new_until = user.premium_until + timedelta(days=days)
            else:
                new_until = now + timedelta(days=days)
            await session.execute(
                update(User).where(User.id == user_id).values(
                    is_premium=True,
                    premium_until=new_until
                )
            )
            await session.commit()

    @staticmethod
    async def remove_premium(user_id: int):
        async with get_session() as session:
            await session.execute(
                update(User).where(User.id == user_id).values(
                    is_premium=False, premium_until=None
                )
            )
            await session.commit()

    @staticmethod
    async def check_premium_expiry():
        """Muddati tugagan premiumlarni o'chirish (scheduler uchun)"""
        async with get_session() as session:
            now = datetime.utcnow()
            await session.execute(
                update(User)
                .where(and_(User.is_premium == True, User.premium_until < now))
                .values(is_premium=False)
            )
            await session.commit()

    @staticmethod
    async def add_warn(user_id: int) -> int:
        """Warn berish, yangi warn sonini qaytaradi"""
        async with get_session() as session:
            result = await session.execute(
                select(User.warns).where(User.id == user_id)
            )
            warns = (result.scalar_one_or_none() or 0) + 1
            await session.execute(
                update(User).where(User.id == user_id).values(warns=warns)
            )
            # 3 warn = avtomatik blok
            if warns >= config.max_warns:
                await session.execute(
                    update(User).where(User.id == user_id).values(is_blocked=True)
                )
            await session.commit()
            return warns

    @staticmethod
    async def block(user_id: int):
        async with get_session() as session:
            await session.execute(
                update(User).where(User.id == user_id).values(is_blocked=True)
            )
            await session.commit()

    @staticmethod
    async def unblock(user_id: int):
        async with get_session() as session:
            await session.execute(
                update(User).where(User.id == user_id).values(is_blocked=False, warns=0)
            )
            await session.commit()

    @staticmethod
    async def get_all_ids(only_active: bool = True) -> List[int]:
        """Broadcast uchun barcha user ID larni olish"""
        async with get_session() as session:
            q = select(User.id)
            if only_active:
                q = q.where(User.is_blocked == False)
            result = await session.execute(q)
            return [row[0] for row in result.fetchall()]

    @staticmethod
    async def get_premium_ids() -> List[int]:
        async with get_session() as session:
            result = await session.execute(
                select(User.id).where(
                    and_(User.is_premium == True, User.is_blocked == False)
                )
            )
            return [row[0] for row in result.fetchall()]

    @staticmethod
    async def get_stats() -> Dict[str, int]:
        async with get_session() as session:
            total = await session.execute(select(func.count(User.id)))
            premium = await session.execute(
                select(func.count(User.id)).where(User.is_premium == True)
            )
            blocked = await session.execute(
                select(func.count(User.id)).where(User.is_blocked == True)
            )
            today = await session.execute(
                select(func.count(User.id)).where(
                    User.created_at >= datetime.utcnow().replace(hour=0, minute=0, second=0)
                )
            )
            return {
                "total": total.scalar(),
                "premium": premium.scalar(),
                "blocked": blocked.scalar(),
                "today": today.scalar(),
            }

    @staticmethod
    async def get_by_referral_code(code: str) -> Optional[User]:
        async with get_session() as session:
            result = await session.execute(
                select(User).where(User.referral_code == code)
            )
            return result.scalar_one_or_none()

    @staticmethod
    async def delete(user_id: int):
        async with get_session() as session:
            await session.execute(delete(User).where(User.id == user_id))
            await session.commit()

    @staticmethod
    async def search(query: str, limit: int = 20) -> List[User]:
        async with get_session() as session:
            result = await session.execute(
                select(User).where(
                    or_(
                        User.full_name.ilike(f"%{query}%"),
                        User.username.ilike(f"%{query}%"),
                        User.id == int(query) if query.isdigit() else False
                    )
                ).limit(limit)
            )
            return result.scalars().all()


class MangaDB:
    """Mangalar bilan ishlash"""

    @staticmethod
    async def create(
        title: str,
        description: Optional[str] = None,
        cover_file_id: Optional[str] = None,
        genres: Optional[str] = None,
        status: str = ContentStatus.ONGOING,
        is_premium: bool = False,
        is_18plus: bool = False,
        added_by: Optional[int] = None,
    ) -> Manga:
        async with get_session() as session:
            manga = Manga(
                title=title,
                description=description,
                cover_file_id=cover_file_id,
                genres=genres,
                status=status,
                is_premium=is_premium,
                is_18plus=is_18plus,
                added_by=added_by,
            )
            session.add(manga)
            await session.commit()
            await session.refresh(manga)
            return manga

    @staticmethod
    async def get(manga_id: int) -> Optional[Manga]:
        async with get_session() as session:
            result = await session.execute(
                select(Manga)
                .options(selectinload(Manga.chapters))
                .where(Manga.id == manga_id)
            )
            return result.scalar_one_or_none()

    @staticmethod
    async def get_list(
        status: Optional[str] = None,
        page: int = 1,
        page_size: int = None,
        is_premium: Optional[bool] = None,
    ) -> tuple[List[Manga], int]:
        """(mangalar, jami_son) qaytaradi"""
        ps = page_size or config.page_size
        async with get_session() as session:
            q = select(Manga).where(Manga.status != ContentStatus.DRAFT)
            if status:
                q = q.where(Manga.status == status)
            if is_premium is not None:
                q = q.where(Manga.is_premium == is_premium)

            # Jami son
            count_result = await session.execute(
                select(func.count()).select_from(q.subquery())
            )
            total = count_result.scalar()

            # Sahifalash
            q = q.order_by(desc(Manga.updated_at)).offset((page - 1) * ps).limit(ps)
            result = await session.execute(q)
            return result.scalars().all(), total

    @staticmethod
    async def get_top(
        content_type: str = "manga",
        period: str = "all",
        page: int = 1,
    ) -> tuple[List[Manga], int]:
        """TOP mangalar — reyting + views bo'yicha"""
        ps = config.page_size
        async with get_session() as session:
            q = select(Manga).where(
                and_(
                    Manga.status != ContentStatus.DRAFT,
                    Manga.rating_count > 0
                )
            )
            if period == "today":
                q = q.where(Manga.updated_at >= datetime.utcnow().replace(hour=0, minute=0, second=0))
            elif period == "week":
                q = q.where(Manga.updated_at >= datetime.utcnow() - timedelta(days=7))
            elif period == "month":
                q = q.where(Manga.updated_at >= datetime.utcnow() - timedelta(days=30))

            count_result = await session.execute(
                select(func.count()).select_from(q.subquery())
            )
            total = count_result.scalar()

            q = q.order_by(
                desc(Manga.rating_sum / Manga.rating_count),
                desc(Manga.views)
            ).offset((page - 1) * ps).limit(ps)

            result = await session.execute(q)
            return result.scalars().all(), total

    @staticmethod
    async def search(query: str, page: int = 1) -> tuple[List[Manga], int]:
        ps = config.page_size
        async with get_session() as session:
            q = select(Manga).where(
                and_(
                    Manga.title.ilike(f"%{query}%"),
                    Manga.status != ContentStatus.DRAFT
                )
            )
            count_result = await session.execute(
                select(func.count()).select_from(q.subquery())
            )
            total = count_result.scalar()
            q = q.offset((page - 1) * ps).limit(ps)
            result = await session.execute(q)
            return result.scalars().all(), total

    @staticmethod
    async def get_random() -> Optional[Manga]:
        async with get_session() as session:
            result = await session.execute(
                select(Manga)
                .where(Manga.status != ContentStatus.DRAFT)
                .order_by(func.random())
                .limit(1)
            )
            return result.scalar_one_or_none()

    @staticmethod
    async def increment_views(manga_id: int):
        async with get_session() as session:
            await session.execute(
                update(Manga).where(Manga.id == manga_id).values(views=Manga.views + 1)
            )
            await session.commit()

    @staticmethod
    async def add_rating(manga_id: int, user_id: int, score: int):
        async with get_session() as session:
            # Avval mavjud reytingni tekshirish
            existing = await session.execute(
                select(Rating).where(
                    and_(
                        Rating.user_id == user_id,
                        Rating.content_type == "manga",
                        Rating.content_id == manga_id
                    )
                )
            )
            existing = existing.scalar_one_or_none()

            if existing:
                old_score = existing.score
                existing.score = score
                # Mangani yangilash
                await session.execute(
                    update(Manga).where(Manga.id == manga_id).values(
                        rating_sum=Manga.rating_sum - old_score + score
                    )
                )
            else:
                session.add(Rating(
                    user_id=user_id,
                    content_type="manga",
                    content_id=manga_id,
                    score=score
                ))
                await session.execute(
                    update(Manga).where(Manga.id == manga_id).values(
                        rating_sum=Manga.rating_sum + score,
                        rating_count=Manga.rating_count + 1
                    )
                )
            await session.commit()

    @staticmethod
    async def update(manga_id: int, **kwargs):
        async with get_session() as session:
            await session.execute(
                update(Manga).where(Manga.id == manga_id).values(**kwargs)
            )
            await session.commit()

    @staticmethod
    async def delete(manga_id: int):
        async with get_session() as session:
            await session.execute(delete(Manga).where(Manga.id == manga_id))
            await session.commit()

    @staticmethod
    async def get_all_for_admin(page: int = 1) -> tuple[List[Manga], int]:
        ps = config.page_size
        async with get_session() as session:
            count_result = await session.execute(select(func.count(Manga.id)))
            total = count_result.scalar()
            result = await session.execute(
                select(Manga)
                .order_by(desc(Manga.created_at))
                .offset((page - 1) * ps).limit(ps)
            )
            return result.scalars().all(), total


class ChapterDB:
    """Manga boblari bilan ishlash"""

    @staticmethod
    async def create(
        manga_id: int,
        number: int,
        file_id: str,
        file_size: Optional[int] = None,
        title: Optional[str] = None,
        is_premium: bool = False,
        available_at: Optional[datetime] = None,
        added_by: Optional[int] = None,
    ) -> Chapter:
        async with get_session() as session:
            chapter = Chapter(
                manga_id=manga_id,
                number=number,
                file_id=file_id,
                file_size=file_size,
                title=title,
                is_premium=is_premium,
                available_at=available_at or datetime.utcnow(),
                added_by=added_by,
            )
            session.add(chapter)
            # Manganing updated_at ni yangilash
            await session.execute(
                update(Manga).where(Manga.id == manga_id).values(
                    updated_at=datetime.utcnow()
                )
            )
            await session.commit()
            await session.refresh(chapter)
            return chapter

    @staticmethod
    async def get(chapter_id: int) -> Optional[Chapter]:
        async with get_session() as session:
            result = await session.execute(
                select(Chapter).where(Chapter.id == chapter_id)
            )
            return result.scalar_one_or_none()

    @staticmethod
    async def get_by_number(manga_id: int, number: int) -> Optional[Chapter]:
        async with get_session() as session:
            result = await session.execute(
                select(Chapter).where(
                    and_(Chapter.manga_id == manga_id, Chapter.number == number)
                )
            )
            return result.scalar_one_or_none()

    @staticmethod
    async def get_list(
        manga_id: int,
        page: int = 1,
        user_is_premium: bool = False
    ) -> tuple[List[Chapter], int]:
        ps = config.page_size
        async with get_session() as session:
            now = datetime.utcnow()
            q = select(Chapter).where(Chapter.manga_id == manga_id)
            if not user_is_premium:
                q = q.where(
                    and_(Chapter.is_premium == False, Chapter.available_at <= now)
                )
            count_result = await session.execute(
                select(func.count()).select_from(q.subquery())
            )
            total = count_result.scalar()
            q = q.order_by(asc(Chapter.number)).offset((page - 1) * ps).limit(ps)
            result = await session.execute(q)
            return result.scalars().all(), total

    @staticmethod
    async def get_max_number(manga_id: int) -> int:
        async with get_session() as session:
            result = await session.execute(
                select(func.max(Chapter.number)).where(Chapter.manga_id == manga_id)
            )
            return result.scalar() or 0

    @staticmethod
    async def get_prev_next(
        manga_id: int, number: int, user_is_premium: bool = False
    ) -> tuple[Optional[Chapter], Optional[Chapter]]:
        """Oldingi va keyingi bobni qaytaradi"""
        async with get_session() as session:
            now = datetime.utcnow()

            # Oldingi
            prev_q = select(Chapter).where(
                and_(Chapter.manga_id == manga_id, Chapter.number < number)
            )
            if not user_is_premium:
                prev_q = prev_q.where(
                    and_(Chapter.is_premium == False, Chapter.available_at <= now)
                )
            prev_q = prev_q.order_by(desc(Chapter.number)).limit(1)
            prev_result = await session.execute(prev_q)
            prev = prev_result.scalar_one_or_none()

            # Keyingi
            next_q = select(Chapter).where(
                and_(Chapter.manga_id == manga_id, Chapter.number > number)
            )
            if not user_is_premium:
                next_q = next_q.where(
                    and_(Chapter.is_premium == False, Chapter.available_at <= now)
                )
            next_q = next_q.order_by(asc(Chapter.number)).limit(1)
            next_result = await session.execute(next_q)
            next_ch = next_result.scalar_one_or_none()

            return prev, next_ch

    @staticmethod
    async def increment_views(chapter_id: int):
        async with get_session() as session:
            await session.execute(
                update(Chapter).where(Chapter.id == chapter_id).values(views=Chapter.views + 1)
            )
            await session.commit()

    @staticmethod
    async def toggle_like(chapter_id: int, user_id: int) -> tuple[bool, int]:
        """Like bosish/bekor qilish. (liked, total_likes) qaytaradi"""
        async with get_session() as session:
            existing = await session.execute(
                select(Like).where(
                    and_(
                        Like.user_id == user_id,
                        Like.content_type == "chapter",
                        Like.content_id == chapter_id
                    )
                )
            )
            existing = existing.scalar_one_or_none()

            if existing:
                await session.execute(
                    delete(Like).where(Like.id == existing.id)
                )
                await session.execute(
                    update(Chapter).where(Chapter.id == chapter_id).values(
                        likes=Chapter.likes - 1
                    )
                )
                liked = False
            else:
                session.add(Like(
                    user_id=user_id,
                    content_type="chapter",
                    content_id=chapter_id
                ))
                await session.execute(
                    update(Chapter).where(Chapter.id == chapter_id).values(
                        likes=Chapter.likes + 1
                    )
                )
                liked = True

            await session.commit()

            result = await session.execute(
                select(Chapter.likes).where(Chapter.id == chapter_id)
            )
            total = result.scalar() or 0
            return liked, total

    @staticmethod
    async def delete(chapter_id: int):
        async with get_session() as session:
            await session.execute(delete(Chapter).where(Chapter.id == chapter_id))
            await session.commit()

    @staticmethod
    async def number_exists(manga_id: int, number: int) -> bool:
        async with get_session() as session:
            result = await session.execute(
                select(Chapter.id).where(
                    and_(Chapter.manga_id == manga_id, Chapter.number == number)
                )
            )
            return result.scalar_one_or_none() is not None


class AnimeDB:
    """Animalar bilan ishlash — MangaDB ga o'xshash"""

    @staticmethod
    async def create(
        title: str,
        description: Optional[str] = None,
        cover_file_id: Optional[str] = None,
        genres: Optional[str] = None,
        status: str = ContentStatus.ONGOING,
        is_premium: bool = False,
        is_18plus: bool = False,
        added_by: Optional[int] = None,
    ) -> Anime:
        async with get_session() as session:
            anime = Anime(
                title=title,
                description=description,
                cover_file_id=cover_file_id,
                genres=genres,
                status=status,
                is_premium=is_premium,
                is_18plus=is_18plus,
                added_by=added_by,
            )
            session.add(anime)
            await session.commit()
            await session.refresh(anime)
            return anime

    @staticmethod
    async def get(anime_id: int) -> Optional[Anime]:
        async with get_session() as session:
            result = await session.execute(
                select(Anime)
                .options(selectinload(Anime.episodes))
                .where(Anime.id == anime_id)
            )
            return result.scalar_one_or_none()

    @staticmethod
    async def get_list(
        status: Optional[str] = None,
        page: int = 1,
        page_size: Optional[int] = None,
    ) -> tuple[List[Anime], int]:
        ps = page_size or config.page_size
        async with get_session() as session:
            q = select(Anime).where(Anime.status != ContentStatus.DRAFT)
            if status:
                q = q.where(Anime.status == status)
            count_result = await session.execute(
                select(func.count()).select_from(q.subquery())
            )
            total = count_result.scalar()
            q = q.order_by(desc(Anime.updated_at)).offset((page - 1) * ps).limit(ps)
            result = await session.execute(q)
            return result.scalars().all(), total

    @staticmethod
    async def get_top(period: str = "all", page: int = 1) -> tuple[List[Anime], int]:
        ps = config.page_size
        async with get_session() as session:
            q = select(Anime).where(
                and_(
                    Anime.status != ContentStatus.DRAFT,
                    Anime.rating_count > 0
                )
            )
            if period == "today":
                q = q.where(Anime.updated_at >= datetime.utcnow().replace(hour=0, minute=0, second=0))
            elif period == "week":
                q = q.where(Anime.updated_at >= datetime.utcnow() - timedelta(days=7))
            elif period == "month":
                q = q.where(Anime.updated_at >= datetime.utcnow() - timedelta(days=30))

            count_result = await session.execute(
                select(func.count()).select_from(q.subquery())
            )
            total = count_result.scalar()
            q = q.order_by(
                desc(Anime.rating_sum / Anime.rating_count),
                desc(Anime.views)
            ).offset((page - 1) * ps).limit(ps)
            result = await session.execute(q)
            return result.scalars().all(), total

    @staticmethod
    async def search(query: str, page: int = 1) -> tuple[List[Anime], int]:
        ps = config.page_size
        async with get_session() as session:
            q = select(Anime).where(
                and_(
                    Anime.title.ilike(f"%{query}%"),
                    Anime.status != ContentStatus.DRAFT
                )
            )
            count_result = await session.execute(
                select(func.count()).select_from(q.subquery())
            )
            total = count_result.scalar()
            q = q.offset((page - 1) * ps).limit(ps)
            result = await session.execute(q)
            return result.scalars().all(), total

    @staticmethod
    async def get_random() -> Optional[Anime]:
        async with get_session() as session:
            result = await session.execute(
                select(Anime)
                .where(Anime.status != ContentStatus.DRAFT)
                .order_by(func.random())
                .limit(1)
            )
            return result.scalar_one_or_none()

    @staticmethod
    async def increment_views(anime_id: int):
        async with get_session() as session:
            await session.execute(
                update(Anime).where(Anime.id == anime_id).values(views=Anime.views + 1)
            )
            await session.commit()

    @staticmethod
    async def add_rating(anime_id: int, user_id: int, score: int):
        async with get_session() as session:
            existing = await session.execute(
                select(Rating).where(
                    and_(
                        Rating.user_id == user_id,
                        Rating.content_type == "anime",
                        Rating.content_id == anime_id
                    )
                )
            )
            existing = existing.scalar_one_or_none()
            if existing:
                old_score = existing.score
                existing.score = score
                await session.execute(
                    update(Anime).where(Anime.id == anime_id).values(
                        rating_sum=Anime.rating_sum - old_score + score
                    )
                )
            else:
                session.add(Rating(
                    user_id=user_id,
                    content_type="anime",
                    content_id=anime_id,
                    score=score
                ))
                await session.execute(
                    update(Anime).where(Anime.id == anime_id).values(
                        rating_sum=Anime.rating_sum + score,
                        rating_count=Anime.rating_count + 1
                    )
                )
            await session.commit()

    @staticmethod
    async def update(anime_id: int, **kwargs):
        async with get_session() as session:
            await session.execute(
                update(Anime).where(Anime.id == anime_id).values(**kwargs)
            )
            await session.commit()

    @staticmethod
    async def delete(anime_id: int):
        async with get_session() as session:
            await session.execute(delete(Anime).where(Anime.id == anime_id))
            await session.commit()


class EpisodeDB:
    """Anime seriyalari bilan ishlash — ChapterDB ga o'xshash"""

    @staticmethod
    async def create(
        anime_id: int,
        number: int,
        file_id: str,
        file_size: Optional[int] = None,
        title: Optional[str] = None,
        is_premium: bool = False,
        available_at: Optional[datetime] = None,
        added_by: Optional[int] = None,
    ) -> Episode:
        async with get_session() as session:
            episode = Episode(
                anime_id=anime_id,
                number=number,
                file_id=file_id,
                file_size=file_size,
                title=title,
                is_premium=is_premium,
                available_at=available_at or datetime.utcnow(),
                added_by=added_by,
            )
            session.add(episode)
            await session.execute(
                update(Anime).where(Anime.id == anime_id).values(
                    updated_at=datetime.utcnow()
                )
            )
            await session.commit()
            await session.refresh(episode)
            return episode

    @staticmethod
    async def get(episode_id: int) -> Optional[Episode]:
        async with get_session() as session:
            result = await session.execute(
                select(Episode).where(Episode.id == episode_id)
            )
            return result.scalar_one_or_none()

    @staticmethod
    async def get_by_number(anime_id: int, number: int) -> Optional[Episode]:
        async with get_session() as session:
            result = await session.execute(
                select(Episode).where(
                    and_(Episode.anime_id == anime_id, Episode.number == number)
                )
            )
            return result.scalar_one_or_none()

    @staticmethod
    async def get_list(
        anime_id: int,
        page: int = 1,
        user_is_premium: bool = False
    ) -> tuple[List[Episode], int]:
        ps = config.page_size
        async with get_session() as session:
            now = datetime.utcnow()
            q = select(Episode).where(Episode.anime_id == anime_id)
            if not user_is_premium:
                q = q.where(
                    and_(Episode.is_premium == False, Episode.available_at <= now)
                )
            count_result = await session.execute(
                select(func.count()).select_from(q.subquery())
            )
            total = count_result.scalar()
            q = q.order_by(asc(Episode.number)).offset((page - 1) * ps).limit(ps)
            result = await session.execute(q)
            return result.scalars().all(), total

    @staticmethod
    async def get_max_number(anime_id: int) -> int:
        async with get_session() as session:
            result = await session.execute(
                select(func.max(Episode.number)).where(Episode.anime_id == anime_id)
            )
            return result.scalar() or 0

    @staticmethod
    async def get_prev_next(
        anime_id: int, number: int, user_is_premium: bool = False
    ) -> tuple[Optional[Episode], Optional[Episode]]:
        async with get_session() as session:
            now = datetime.utcnow()
            prev_q = select(Episode).where(
                and_(Episode.anime_id == anime_id, Episode.number < number)
            )
            if not user_is_premium:
                prev_q = prev_q.where(
                    and_(Episode.is_premium == False, Episode.available_at <= now)
                )
            prev_q = prev_q.order_by(desc(Episode.number)).limit(1)
            prev_result = await session.execute(prev_q)
            prev = prev_result.scalar_one_or_none()

            next_q = select(Episode).where(
                and_(Episode.anime_id == anime_id, Episode.number > number)
            )
            if not user_is_premium:
                next_q = next_q.where(
                    and_(Episode.is_premium == False, Episode.available_at <= now)
                )
            next_q = next_q.order_by(asc(Episode.number)).limit(1)
            next_result = await session.execute(next_q)
            next_ep = next_result.scalar_one_or_none()

            return prev, next_ep

    @staticmethod
    async def increment_views(episode_id: int):
        async with get_session() as session:
            await session.execute(
                update(Episode).where(Episode.id == episode_id).values(views=Episode.views + 1)
            )
            await session.commit()

    @staticmethod
    async def toggle_like(episode_id: int, user_id: int) -> tuple[bool, int]:
        async with get_session() as session:
            existing = await session.execute(
                select(Like).where(
                    and_(
                        Like.user_id == user_id,
                        Like.content_type == "episode",
                        Like.content_id == episode_id
                    )
                )
            )
            existing = existing.scalar_one_or_none()
            if existing:
                await session.execute(delete(Like).where(Like.id == existing.id))
                await session.execute(
                    update(Episode).where(Episode.id == episode_id).values(
                        likes=Episode.likes - 1
                    )
                )
                liked = False
            else:
                session.add(Like(
                    user_id=user_id,
                    content_type="episode",
                    content_id=episode_id
                ))
                await session.execute(
                    update(Episode).where(Episode.id == episode_id).values(
                        likes=Episode.likes + 1
                    )
                )
                liked = True
            await session.commit()
            result = await session.execute(
                select(Episode.likes).where(Episode.id == episode_id)
            )
            total = result.scalar() or 0
            return liked, total

    @staticmethod
    async def delete(episode_id: int):
        async with get_session() as session:
            await session.execute(delete(Episode).where(Episode.id == episode_id))
            await session.commit()

    @staticmethod
    async def number_exists(anime_id: int, number: int) -> bool:
        async with get_session() as session:
            result = await session.execute(
                select(Episode.id).where(
                    and_(Episode.anime_id == anime_id, Episode.number == number)
                )
            )
            return result.scalar_one_or_none() is not None


class FavoriteDB:
    """Sevimlilar bilan ishlash"""

    @staticmethod
    async def toggle(user_id: int, content_type: str, content_id: int) -> bool:
        """(added) qaytaradi"""
        async with get_session() as session:
            existing = await session.execute(
                select(Favorite).where(
                    and_(
                        Favorite.user_id == user_id,
                        Favorite.content_type == content_type,
                        Favorite.content_id == content_id
                    )
                )
            )
            existing = existing.scalar_one_or_none()
            if existing:
                await session.execute(delete(Favorite).where(Favorite.id == existing.id))
                await session.commit()
                return False
            else:
                session.add(Favorite(
                    user_id=user_id,
                    content_type=content_type,
                    content_id=content_id
                ))
                await session.commit()
                return True

    @staticmethod
    async def is_favorite(user_id: int, content_type: str, content_id: int) -> bool:
        async with get_session() as session:
            result = await session.execute(
                select(Favorite.id).where(
                    and_(
                        Favorite.user_id == user_id,
                        Favorite.content_type == content_type,
                        Favorite.content_id == content_id
                    )
                )
            )
            return result.scalar_one_or_none() is not None

    @staticmethod
    async def get_list(
        user_id: int,
        content_type: Optional[str] = None,
        page: int = 1
    ) -> tuple[List[Favorite], int]:
        ps = config.page_size
        async with get_session() as session:
            q = select(Favorite).where(Favorite.user_id == user_id)
            if content_type:
                q = q.where(Favorite.content_type == content_type)
            count_result = await session.execute(
                select(func.count()).select_from(q.subquery())
            )
            total = count_result.scalar()
            q = q.order_by(desc(Favorite.created_at)).offset((page - 1) * ps).limit(ps)
            result = await session.execute(q)
            return result.scalars().all(), total

    @staticmethod
    async def clear_all(user_id: int):
        async with get_session() as session:
            await session.execute(
                delete(Favorite).where(Favorite.user_id == user_id)
            )
            await session.commit()


class HistoryDB:
    """O'qish tarixi bilan ishlash"""

    @staticmethod
    async def update(
        user_id: int,
        content_type: str,
        content_id: int,
        content_title: str,
        last_item_number: int,
        last_item_id: int,
    ):
        async with get_session() as session:
            existing = await session.execute(
                select(ReadHistory).where(
                    and_(
                        ReadHistory.user_id == user_id,
                        ReadHistory.content_type == content_type,
                        ReadHistory.content_id == content_id
                    )
                )
            )
            existing = existing.scalar_one_or_none()

            if existing:
                existing.last_item_number = last_item_number
                existing.last_item_id = last_item_id
                existing.updated_at = datetime.utcnow()
            else:
                # Maksimal tarix sonini tekshirish
                count_result = await session.execute(
                    select(func.count(ReadHistory.id)).where(ReadHistory.user_id == user_id)
                )
                count = count_result.scalar()

                if count >= config.max_history:
                    # Eng eskisini o'chirish
                    oldest = await session.execute(
                        select(ReadHistory)
                        .where(ReadHistory.user_id == user_id)
                        .order_by(asc(ReadHistory.updated_at))
                        .limit(1)
                    )
                    oldest = oldest.scalar_one_or_none()
                    if oldest:
                        await session.execute(
                            delete(ReadHistory).where(ReadHistory.id == oldest.id)
                        )

                session.add(ReadHistory(
                    user_id=user_id,
                    content_type=content_type,
                    content_id=content_id,
                    content_title=content_title,
                    last_item_number=last_item_number,
                    last_item_id=last_item_id,
                ))

            await session.commit()

    @staticmethod
    async def get_list(user_id: int, page: int = 1) -> tuple[List[ReadHistory], int]:
        ps = config.page_size
        async with get_session() as session:
            q = select(ReadHistory).where(ReadHistory.user_id == user_id)
            count_result = await session.execute(
                select(func.count()).select_from(q.subquery())
            )
            total = count_result.scalar()
            q = q.order_by(desc(ReadHistory.updated_at)).offset((page - 1) * ps).limit(ps)
            result = await session.execute(q)
            return result.scalars().all(), total

    @staticmethod
    async def clear(user_id: int):
        async with get_session() as session:
            await session.execute(
                delete(ReadHistory).where(ReadHistory.user_id == user_id)
            )
            await session.commit()

    @staticmethod
    async def get_last(user_id: int, content_type: str, content_id: int) -> Optional[ReadHistory]:
        async with get_session() as session:
            result = await session.execute(
                select(ReadHistory).where(
                    and_(
                        ReadHistory.user_id == user_id,
                        ReadHistory.content_type == content_type,
                        ReadHistory.content_id == content_id
                    )
                )
            )
            return result.scalar_one_or_none()


class NotificationDB:
    """Bildirishnomalar bilan ishlash"""

    @staticmethod
    async def toggle(user_id: int, content_type: str, content_id: int) -> bool:
        """(added) qaytaradi"""
        async with get_session() as session:
            existing = await session.execute(
                select(Notification).where(
                    and_(
                        Notification.user_id == user_id,
                        Notification.content_type == content_type,
                        Notification.content_id == content_id
                    )
                )
            )
            existing = existing.scalar_one_or_none()
            if existing:
                await session.execute(
                    delete(Notification).where(Notification.id == existing.id)
                )
                await session.commit()
                return False
            else:
                session.add(Notification(
                    user_id=user_id,
                    content_type=content_type,
                    content_id=content_id,
                ))
                await session.commit()
                return True

    @staticmethod
    async def is_watching(user_id: int, content_type: str, content_id: int) -> bool:
        async with get_session() as session:
            result = await session.execute(
                select(Notification.id).where(
                    and_(
                        Notification.user_id == user_id,
                        Notification.content_type == content_type,
                        Notification.content_id == content_id,
                        Notification.is_active == True
                    )
                )
            )
            return result.scalar_one_or_none() is not None

    @staticmethod
    async def get_watchers(content_type: str, content_id: int) -> List[int]:
        """Kontent kuzatuvchilarining user ID larini qaytaradi"""
        async with get_session() as session:
            result = await session.execute(
                select(Notification.user_id).where(
                    and_(
                        Notification.content_type == content_type,
                        Notification.content_id == content_id,
                        Notification.is_active == True
                    )
                )
            )
            return [row[0] for row in result.fetchall()]

    @staticmethod
    async def get_user_list(user_id: int, page: int = 1) -> tuple[List[Notification], int]:
        ps = config.page_size
        async with get_session() as session:
            q = select(Notification).where(
                and_(Notification.user_id == user_id, Notification.is_active == True)
            )
            count_result = await session.execute(
                select(func.count()).select_from(q.subquery())
            )
            total = count_result.scalar()
            q = q.offset((page - 1) * ps).limit(ps)
            result = await session.execute(q)
            return result.scalars().all(), total

    @staticmethod
    async def clear_all(user_id: int):
        async with get_session() as session:
            await session.execute(
                delete(Notification).where(Notification.user_id == user_id)
            )
            await session.commit()


class CommentDB:
    """Sharhlar bilan ishlash"""

    @staticmethod
    async def create(
        user_id: int,
        content_type: str,
        content_id: int,
        text: str,
        is_spoiler: bool = False,
    ) -> Comment:
        async with get_session() as session:
            comment = Comment(
                user_id=user_id,
                content_type=content_type,
                chapter_id=content_id if content_type == "chapter" else None,
                episode_id=content_id if content_type == "episode" else None,
                text=text,
                is_spoiler=is_spoiler,
            )
            session.add(comment)
            await session.commit()
            await session.refresh(comment)
            return comment

    @staticmethod
    async def get_list(
        content_type: str,
        content_id: int,
        page: int = 1,
    ) -> tuple[List[Comment], int]:
        ps = config.page_size
        async with get_session() as session:
            if content_type == "chapter":
                q = select(Comment).where(
                    and_(
                        Comment.chapter_id == content_id,
                        Comment.is_deleted == False,
                        Comment.is_approved == True,
                    )
                )
            else:
                q = select(Comment).where(
                    and_(
                        Comment.episode_id == content_id,
                        Comment.is_deleted == False,
                        Comment.is_approved == True,
                    )
                )
            count_result = await session.execute(
                select(func.count()).select_from(q.subquery())
            )
            total = count_result.scalar()
            q = q.order_by(desc(Comment.created_at)).offset((page - 1) * ps).limit(ps)
            result = await session.execute(q)
            return result.scalars().all(), total

    @staticmethod
    async def delete(comment_id: int):
        async with get_session() as session:
            await session.execute(
                update(Comment).where(Comment.id == comment_id).values(is_deleted=True)
            )
            await session.commit()

    @staticmethod
    async def toggle_like(comment_id: int, user_id: int, liked: bool) -> tuple[bool, int, int]:
        """
        Sharhga like/dislike bosish.
        Bir foydalanuvchi bir sharhga faqat bitta reaksiya qoldira oladi
        (like va dislike bir-birini almashtiradi, qayta bosilsa bekor bo'ladi).

        Qaytaradi: (is_active, likes_count, dislikes_count)
        """
        reaction_type = "comment_like" if liked else "comment_dislike"
        opposite_type = "comment_dislike" if liked else "comment_like"

        async with get_session() as session:
            # Foydalanuvchining mavjud reaksiyasini tekshirish (like yoki dislike)
            existing_same = await session.execute(
                select(Like).where(
                    and_(
                        Like.user_id == user_id,
                        Like.content_type == reaction_type,
                        Like.content_id == comment_id,
                    )
                )
            )
            existing_same = existing_same.scalar_one_or_none()

            existing_opposite = await session.execute(
                select(Like).where(
                    and_(
                        Like.user_id == user_id,
                        Like.content_type == opposite_type,
                        Like.content_id == comment_id,
                    )
                )
            )
            existing_opposite = existing_opposite.scalar_one_or_none()

            is_active = False

            if existing_same:
                # Xuddi shu reaksiya bosilgan — bekor qilish (toggle off)
                await session.execute(delete(Like).where(Like.id == existing_same.id))
                field = "likes" if liked else "dislikes"
                await session.execute(
                    update(Comment).where(Comment.id == comment_id).values(
                        **{field: getattr(Comment, field) - 1}
                    )
                )
            else:
                # Yangi reaksiya qo'shish
                session.add(Like(user_id=user_id, content_type=reaction_type, content_id=comment_id))
                field = "likes" if liked else "dislikes"
                await session.execute(
                    update(Comment).where(Comment.id == comment_id).values(
                        **{field: getattr(Comment, field) + 1}
                    )
                )
                is_active = True

                # Agar qarama-qarshi reaksiya bo'lsa, uni olib tashlash
                if existing_opposite:
                    await session.execute(delete(Like).where(Like.id == existing_opposite.id))
                    opposite_field = "dislikes" if liked else "likes"
                    await session.execute(
                        update(Comment).where(Comment.id == comment_id).values(
                            **{opposite_field: getattr(Comment, opposite_field) - 1}
                        )
                    )

            await session.commit()

            result = await session.execute(
                select(Comment.likes, Comment.dislikes).where(Comment.id == comment_id)
            )
            row = result.first()
            likes_count = row[0] if row else 0
            dislikes_count = row[1] if row else 0

            return is_active, likes_count, dislikes_count


class AdminDB:
    """Adminlar bilan ishlash"""

    @staticmethod
    async def add(user_id: int, level: str, added_by: int) -> Admin:
        async with get_session() as session:
            # Mavjudligini tekshirish
            existing = await session.execute(
                select(Admin).where(Admin.user_id == user_id)
            )
            existing = existing.scalar_one_or_none()
            if existing:
                existing.level = level
                existing.is_active = True
                await session.commit()
                return existing

            admin = Admin(user_id=user_id, level=level, added_by=added_by)
            session.add(admin)
            await session.commit()
            await session.refresh(admin)
            return admin

    @staticmethod
    async def remove(user_id: int):
        async with get_session() as session:
            await session.execute(
                update(Admin).where(Admin.user_id == user_id).values(is_active=False)
            )
            await session.commit()

    @staticmethod
    async def get_level(user_id: int) -> Optional[str]:
        async with get_session() as session:
            result = await session.execute(
                select(Admin.level).where(
                    and_(Admin.user_id == user_id, Admin.is_active == True)
                )
            )
            return result.scalar_one_or_none()

    @staticmethod
    async def get_all(level: Optional[str] = None) -> List[Admin]:
        async with get_session() as session:
            q = select(Admin).where(Admin.is_active == True)
            if level:
                q = q.where(Admin.level == level)
            result = await session.execute(q)
            return result.scalars().all()

    @staticmethod
    async def is_admin(user_id: int) -> bool:
        level = await AdminDB.get_level(user_id)
        return level is not None

    @staticmethod
    async def log_action(
        admin_id: int,
        admin_level: str,
        action: str,
        details: Optional[str] = None,
        target_id: Optional[int] = None
    ):
        async with get_session() as session:
            log = AdminLog(
                admin_id=admin_id,
                admin_level=admin_level,
                action=action,
                details=details,
                target_id=target_id,
            )
            session.add(log)
            await session.commit()

    @staticmethod
    async def get_logs(page: int = 1, limit: int = 20) -> tuple[List[AdminLog], int]:
        async with get_session() as session:
            count_result = await session.execute(select(func.count(AdminLog.id)))
            total = count_result.scalar()
            result = await session.execute(
                select(AdminLog)
                .order_by(desc(AdminLog.created_at))
                .offset((page - 1) * limit)
                .limit(limit)
            )
            return result.scalars().all(), total


class PaymentDB:
    """To'lovlar bilan ishlash"""

    @staticmethod
    async def create(
        user_id: int,
        method: str,
        amount: int,
        duration_days: int,
        stars_amount: Optional[int] = None,
        receipt_file_id: Optional[str] = None,
    ) -> Payment:
        async with get_session() as session:
            payment = Payment(
                user_id=user_id,
                method=method,
                amount=amount,
                duration_days=duration_days,
                stars_amount=stars_amount,
                receipt_file_id=receipt_file_id,
            )
            session.add(payment)
            await session.commit()
            await session.refresh(payment)
            return payment

    @staticmethod
    async def confirm(payment_id: int, admin_id: int) -> Optional[Payment]:
        async with get_session() as session:
            result = await session.execute(
                select(Payment).where(Payment.id == payment_id)
            )
            payment = result.scalar_one_or_none()
            if payment and payment.status == "pending":
                payment.status = "confirmed"
                payment.confirmed_by = admin_id
                payment.confirmed_at = datetime.utcnow()
                await session.commit()
            return payment

    @staticmethod
    async def reject(payment_id: int, admin_id: int) -> Optional[Payment]:
        async with get_session() as session:
            result = await session.execute(
                select(Payment).where(Payment.id == payment_id)
            )
            payment = result.scalar_one_or_none()
            if payment:
                payment.status = "rejected"
                payment.confirmed_by = admin_id
                payment.confirmed_at = datetime.utcnow()
                await session.commit()
            return payment

    @staticmethod
    async def get_pending() -> List[Payment]:
        async with get_session() as session:
            result = await session.execute(
                select(Payment).where(Payment.status == "pending")
                .order_by(asc(Payment.created_at))
            )
            return result.scalars().all()

    @staticmethod
    async def get_stats() -> Dict[str, Any]:
        async with get_session() as session:
            total_revenue = await session.execute(
                select(func.sum(Payment.amount)).where(Payment.status == "confirmed")
            )
            monthly_revenue = await session.execute(
                select(func.sum(Payment.amount)).where(
                    and_(
                        Payment.status == "confirmed",
                        Payment.confirmed_at >= datetime.utcnow() - timedelta(days=30)
                    )
                )
            )
            return {
                "total": total_revenue.scalar() or 0,
                "monthly": monthly_revenue.scalar() or 0,
            }


class PromoCodeDB:
    """Promo-kodlar bilan ishlash"""

    @staticmethod
    async def create(
        code: str,
        duration_days: int,
        max_uses: Optional[int] = None,
        expires_at: Optional[datetime] = None,
        created_by: Optional[int] = None,
    ) -> PromoCode:
        async with get_session() as session:
            promo = PromoCode(
                code=code.upper(),
                duration_days=duration_days,
                max_uses=max_uses,
                expires_at=expires_at,
                created_by=created_by,
            )
            session.add(promo)
            await session.commit()
            await session.refresh(promo)
            return promo

    @staticmethod
    async def use(code: str, user_id: int) -> tuple[bool, str, Optional[int]]:
        """
        Kodni ishlatish.
        (success, message, duration_days) qaytaradi
        """
        async with get_session() as session:
            promo = await session.execute(
                select(PromoCode).where(
                    and_(
                        PromoCode.code == code.upper(),
                        PromoCode.is_active == True
                    )
                )
            )
            promo = promo.scalar_one_or_none()

            if not promo:
                return False, "not_found", None

            # Muddati tekshirish
            if promo.expires_at and promo.expires_at < datetime.utcnow():
                return False, "expired", None

            # Limit tekshirish
            if promo.max_uses and promo.used_count >= promo.max_uses:
                return False, "limit_reached", None

            # Foydalanuvchi avval ishlatganmi?
            existing = await session.execute(
                select(PromoCodeUsage).where(
                    and_(
                        PromoCodeUsage.promo_code_id == promo.id,
                        PromoCodeUsage.user_id == user_id
                    )
                )
            )
            if existing.scalar_one_or_none():
                return False, "already_used", None

            # Ishlatish
            session.add(PromoCodeUsage(promo_code_id=promo.id, user_id=user_id))
            await session.execute(
                update(PromoCode).where(PromoCode.id == promo.id).values(
                    used_count=PromoCode.used_count + 1
                )
            )
            await session.commit()
            return True, "success", promo.duration_days

    @staticmethod
    async def get_list(page: int = 1) -> tuple[List[PromoCode], int]:
        ps = config.page_size
        async with get_session() as session:
            count_result = await session.execute(select(func.count(PromoCode.id)))
            total = count_result.scalar()
            result = await session.execute(
                select(PromoCode)
                .order_by(desc(PromoCode.created_at))
                .offset((page - 1) * ps).limit(ps)
            )
            return result.scalars().all(), total

    @staticmethod
    async def delete(promo_id: int):
        async with get_session() as session:
            await session.execute(
                update(PromoCode).where(PromoCode.id == promo_id).values(is_active=False)
            )
            await session.commit()


class SettingsDB:
    """Bot sozlamalari bilan ishlash (key-value)"""

    @staticmethod
    async def get(key: str, default: Any = None) -> Any:
        async with get_session() as session:
            result = await session.execute(
                select(BotSettings.value).where(BotSettings.key == key)
            )
            value = result.scalar_one_or_none()
            return value if value is not None else default

    @staticmethod
    async def set(key: str, value: str, updated_by: Optional[int] = None):
        async with get_session() as session:
            existing = await session.execute(
                select(BotSettings).where(BotSettings.key == key)
            )
            existing = existing.scalar_one_or_none()
            if existing:
                existing.value = value
                existing.updated_by = updated_by
                existing.updated_at = datetime.utcnow()
            else:
                session.add(BotSettings(key=key, value=value, updated_by=updated_by))
            await session.commit()

    @staticmethod
    async def get_all() -> Dict[str, str]:
        async with get_session() as session:
            result = await session.execute(select(BotSettings))
            return {row.key: row.value for row in result.scalars().all()}

    @staticmethod
    async def delete(key: str):
        async with get_session() as session:
            await session.execute(delete(BotSettings).where(BotSettings.key == key))
            await session.commit()
