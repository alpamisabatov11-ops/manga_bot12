"""
uz.py — O'zbek tili matнlari
Barcha bot xabarlari shu yerda
"""

# ==============================
# START / UMUMIY
# ==============================

WELCOME = """👋 Xush kelibsiz, <b>{name}</b>!

📚 Bu yerda siz eng sara <b>manga</b> va <b>animelarni</b> o'zbek tilida o'qishingiz va ko'rishingiz mumkin.

Quyidagi tugmalardan birini tanlang 👇"""

WELCOME_BACK = """👋 Xush kelibsiz, <b>{name}</b>!

Quyidagi tugmalardan birini tanlang 👇"""

CHOOSE_LANGUAGE = """🌐 Tilni tanlang / Выберите язык:"""

LANGUAGE_CHANGED = """✅ Til o'zgartirildi!

Endi bot siz bilan <b>O'zbek</b> tilida muloqot qiladi 🇺🇿"""

BLOCKED = """⛔ Siz botdan bloklangansiz.

Murojaat uchun: @MangaAdmin_username"""

# ==============================
# MAJBURIY OBUNA
# ==============================

SUBSCRIPTION_REQUIRED = """📢 Botdan foydalanish uchun quyidagi kanallarga obuna bo'ling:"""

SUBSCRIPTION_CHECK = """⏳ Tekshirilmoqda..."""

SUBSCRIPTION_SUCCESS = """✅ Rahmat! Barcha kanallarga obuna bo'ldingiz.

Botga xush kelibsiz! 🎉"""

SUBSCRIPTION_FAILED = """❌ Siz hali barcha kanallarga obuna bo'lmagansiz.

Iltimos, barcha kanallarga obuna bo'lib, qayta tekshiring."""

# ==============================
# ASOSIY MENYU
# ==============================

MAIN_MENU = """🏠 Asosiy menyu

Nima qilmoqchisiz?"""

BTN_MANGA = "📚 Mangalar"
BTN_ANIME = "🎌 Animalar"
BTN_TOP = "🔥 TOP"
BTN_ONGOING = "⏳ Ongoing"
BTN_CONTINUE = "🔄 Davom ettirish"
BTN_SEARCH = "🔍 Izlash"
BTN_FAVORITES = "❤️ Sevimlilar"
BTN_HISTORY = "📖 Tarix"
BTN_NOTIFICATIONS = "🔔 Bildirishnomalar"
BTN_PROFILE = "👤 Profil"
BTN_LANGUAGE = "🌐 Til"
BTN_PREMIUM = "💎 Premium"
BTN_BACK = "🔙 Orqaga"
BTN_MAIN_MENU = "🏠 Bosh menyu"
BTN_CANCEL = "❌ Bekor qilish"
BTN_CONFIRM = "✅ Tasdiqlash"
BTN_YES = "✅ Ha"
BTN_NO = "❌ Yo'q"
BTN_PREV = "◀️ Oldingi"
BTN_NEXT = "Keyingi ▶️"
BTN_CLOSE = "🚫 Yopish"

# ==============================
# MANGA
# ==============================

MANGA_LIST = """📚 <b>Barcha Mangalar</b> ({total} ta)

Sahifa: {page}/{total_pages}"""

MANGA_LIST_EMPTY = """📚 Hozircha manga yo'q.

Tez orada qo'shiladi! 🔜"""

MANGA_DETAIL = """📖 <b>{title}</b>

{cover}
📝 <b>Tavsif:</b> {description}
🎭 <b>Janr:</b> {genres}
📊 <b>Holat:</b> {status}
⭐ <b>Reyting:</b> {rating}/5 ({rating_count} ta baho)
📚 <b>Boblar:</b> {chapters_count} ta
👁 <b>Ko'rishlar:</b> {views}
🕐 <b>Yangilangan:</b> {updated_at}"""

MANGA_CHAPTERS = """📑 <b>{title}</b> — Boblar ro'yxati

Jami: {total} ta bob
Sahifa: {page}/{total_pages}"""

MANGA_CHAPTERS_EMPTY = """📄 Bu mangada hali bob yo'q."""

BTN_MANGA_CHAPTERS = "📑 Boblarni ko'rish"
BTN_MANGA_FAVORITE = "❤️ Sevimliga qo'shish"
BTN_MANGA_UNFAVORITE = "💔 Sevimlilardan olish"
BTN_MANGA_WATCH = "🔔 Kuzatish"
BTN_MANGA_UNWATCH = "🔕 Kuzatishni bekor qilish"
BTN_MANGA_RATE = "⭐ Baholash"
BTN_MANGA_START_READ = "📖 O'qishni boshlash"
BTN_MANGA_START_FROM = "▶️ {number}-bobdan davom ettirish"

MANGA_FAVORITE_ADDED = "❤️ Sevimliga qo'shildi!"
MANGA_FAVORITE_REMOVED = "💔 Sevimlilardan olib tashlandi!"
MANGA_WATCH_ADDED = "🔔 Kuzatishga qo'shildi! Yangi bob chiqganda xabar olasiz."
MANGA_WATCH_REMOVED = "🔕 Kuzatish bekor qilindi."

# Bob
CHAPTER_DETAIL = """📖 <b>{manga_title}</b>
📄 <b>{number}-bob</b>{title_part}

📥 Bob yuklanmoqda..."""

CHAPTER_SENT = """📖 <b>{manga_title}</b>
📄 <b>{number}-bob</b>

❤️ <b>{likes}</b>     ⭐ Baholash"""

BTN_CHAPTER_PREV = "◀️ Oldingi bob"
BTN_CHAPTER_NEXT = "Keyingi bob ▶️"
BTN_CHAPTER_LIKE = "❤️ {likes}"
BTN_CHAPTER_LIKED = "❤️ {likes} ✓"
BTN_CHAPTER_COMMENT = "✍️ Sharh yozish"
BTN_CHAPTER_COMMENTS = "💬 Sharhlar ({count})"
BTN_CHAPTER_DELETE = "🗑 Ushbu bobni o'chirish"

NO_PREV_CHAPTER = "⚠️ Bu birinchi bob!"
NO_NEXT_CHAPTER = "⚠️ Bu oxirgi bob! Yangi bob tez orada chiqadi 🔜"

# Bob tanlash
SELECT_START_CHAPTER = """📖 <b>{title}</b>

Qayerdan boshlaysiz?"""

BTN_FROM_BEGINNING = "▶️ Boshidan (1-bob)"
BTN_FROM_LAST = "🔄 Oxirgi bobdan ({number}-bob)"
BTN_SELECT_NUMBER = "🔢 Bob raqami tanlash"

ENTER_CHAPTER_NUMBER = """🔢 Bob raqamini yozing:
(1 dan {max} gacha)"""

CHAPTER_NUMBER_INVALID = """❌ Noto'g'ri raqam! 
1 dan {max} gacha son kiriting."""

# ==============================
# ANIME
# ==============================

ANIME_LIST = """🎌 <b>Barcha Animalar</b> ({total} ta)

Sahifa: {page}/{total_pages}"""

ANIME_LIST_EMPTY = """🎌 Hozircha anime yo'q.

Tez orada qo'shiladi! 🔜"""

ANIME_DETAIL = """🎌 <b>{title}</b>

{cover}
📝 <b>Tavsif:</b> {description}
🎭 <b>Janr:</b> {genres}
📊 <b>Holat:</b> {status}
⭐ <b>Reyting:</b> {rating}/5 ({rating_count} ta baho)
🎬 <b>Seriyalar:</b> {episodes_count} ta
👁 <b>Ko'rishlar:</b> {views}
🕐 <b>Yangilangan:</b> {updated_at}"""

ANIME_EPISODES = """🎬 <b>{title}</b> — Seriyalar ro'yxati

Jami: {total} ta seriya
Sahifa: {page}/{total_pages}"""

ANIME_EPISODES_EMPTY = """🎬 Bu animeda hali seriya yo'q."""

BTN_ANIME_EPISODES = "🎬 Seriyalarni ko'rish"
BTN_ANIME_FAVORITE = "❤️ Sevimliga qo'shish"
BTN_ANIME_UNFAVORITE = "💔 Sevimlilardan olish"
BTN_ANIME_WATCH = "🔔 Kuzatish"
BTN_ANIME_UNWATCH = "🔕 Kuzatishni bekor qilish"
BTN_ANIME_RATE = "⭐ Baholash"
BTN_ANIME_START_WATCH = "🎬 Ko'rishni boshlash"

EPISODE_DETAIL = """🎌 <b>{anime_title}</b>
🎬 <b>{number}-seriya</b>{title_part}

📥 Seriya yuklanmoqda..."""

EPISODE_SENT = """🎌 <b>{anime_title}</b>
🎬 <b>{number}-seriya</b>

❤️ <b>{likes}</b>     ⭐ Baholash"""

BTN_EPISODE_PREV = "◀️ Oldingi seriya"
BTN_EPISODE_NEXT = "Keyingi seriya ▶️"
BTN_EPISODE_LIKE = "❤️ {likes}"
BTN_EPISODE_LIKED = "❤️ {likes} ✓"
BTN_EPISODE_COMMENT = "✍️ Sharh yozish"
BTN_EPISODE_COMMENTS = "💬 Sharhlar ({count})"
BTN_EPISODE_DELETE = "🗑 Ushbu seriyani o'chirish"

NO_PREV_EPISODE = "⚠️ Bu birinchi seriya!"
NO_NEXT_EPISODE = "⚠️ Bu oxirgi seriya! Yangi seriya tez orada chiqadi 🔜"

ANIME_FAVORITE_ADDED = "❤️ Sevimliga qo'shildi!"
ANIME_FAVORITE_REMOVED = "💔 Sevimlilardan olib tashlandi!"
ANIME_WATCH_ADDED = "🔔 Kuzatishga qo'shildi! Yangi seriya chiqganda xabar olasiz."
ANIME_WATCH_REMOVED = "🔕 Kuzatish bekor qilindi."

# ==============================
# TOP
# ==============================

TOP_CHOOSE = """🔥 <b>TOP</b>

Nima bo'yicha ko'rmoqchisiz?"""

BTN_TOP_MANGA = "📚 TOP Mangalar"
BTN_TOP_ANIME = "🎌 TOP Animalar"

TOP_MANGA = """🔥 <b>TOP Mangalar</b>

Davr: {period}
Sahifa: {page}/{total_pages}"""

TOP_ANIME = """🔥 <b>TOP Animalar</b>

Davr: {period}
Sahifa: {page}/{total_pages}"""

TOP_EMPTY = """😔 Hozircha reyting ma'lumoti yo'q."""

BTN_PERIOD_TODAY = "🗓 Bugun"
BTN_PERIOD_WEEK = "📅 Bu hafta"
BTN_PERIOD_MONTH = "🗓 Bu oy"
BTN_PERIOD_ALL = "🗃 Hammavaqt"

PERIOD_TODAY = "Bugun"
PERIOD_WEEK = "Bu hafta"
PERIOD_MONTH = "Bu oy"
PERIOD_ALL = "Hammavaqt"

# ==============================
# ONGOING
# ==============================

ONGOING_CHOOSE = """⏳ <b>Ongoing</b>

Nima ko'rmoqchisiz?"""

BTN_ONGOING_MANGA = "📚 Ongoing Mangalar"
BTN_ONGOING_ANIME = "🎌 Ongoing Animalar"

ONGOING_MANGA = """⏳ <b>Davom etayotgan Mangalar</b> ({total} ta)

Sahifa: {page}/{total_pages}"""

ONGOING_ANIME = """⏳ <b>Davom etayotgan Animalar</b> ({total} ta)

Sahifa: {page}/{total_pages}"""

ONGOING_EMPTY = """😔 Hozircha ongoing kontent yo'q."""

BTN_WATCH_ALL = "🔔 Hammasini kuzatish"
WATCH_ALL_SUCCESS = "🔔 Barcha ongoing manga/animelarga kuzatish qo'shildi!"

# ==============================
# DAVOM ETTIRISH
# ==============================

CONTINUE_LIST = """🔄 <b>Oxirgi o'qishlaringiz</b>

Sahifa: {page}/{total_pages}"""

CONTINUE_EMPTY = """📭 Siz hali hech narsa o'qimagansiz.

Biror manga yoki anime tanlang va o'qishni boshlang!"""

CONTINUE_ITEM = """🔄 <b>{title}</b>
📄 Oxirgi: {item_type} {number}
🕐 {updated_at}"""

CONTINUE_DETAIL = """🔄 <b>Davom ettirish</b>

📖 <b>{title}</b>
Oxirgi o'qigan: {item_number}-{item_type}"""

BTN_CONTINUE_FROM_LAST = "▶️ {number}-{item_type}dan davom ettirish"
BTN_CONTINUE_LIST = "📑 Ro'yxatga o'tish"

HISTORY_CLEAR_CONFIRM = """⚠️ <b>Diqqat!</b>

Barcha o'qish tarixi o'chib ketadi.
Rostdan ham tozalamoqchimisiz?"""

HISTORY_CLEARED = "🗑 O'qish tarixi tozalandi!"

BTN_HISTORY_CLEAR = "🗑 Tarixni tozalash"

# ==============================
# TASODIFIY
# ==============================

RANDOM_CHOOSE = """🎲 <b>Tasodifiy</b>

Nima tanlaylik?"""

BTN_RANDOM_MANGA = "📚 Tasodifiy Manga"
BTN_RANDOM_ANIME = "🎌 Tasodifiy Anime"
BTN_RANDOM_AGAIN = "🎲 Boshqa tasodifiy"

RANDOM_MANGA = """🎲 <b>Tasodifiy tanlov!</b>"""
RANDOM_ANIME = """🎲 <b>Tasodifiy tanlov!</b>"""
RANDOM_EMPTY = "😔 Hozircha kontent yo'q."

# ==============================
# IZLASH
# ==============================

SEARCH_PROMPT = """🔍 <b>Qidiruv</b>

Manga yoki anime nomini yozing:
(kamida {min_length} ta harf)"""

SEARCH_RESULTS = """🔍 <b>"{query}" bo'yicha natijalar</b> ({total} ta):"""

SEARCH_MANGA_SECTION = "\n📚 <b>Mangalar:</b>"
SEARCH_ANIME_SECTION = "\n🎌 <b>Animalar:</b>"

SEARCH_EMPTY = """😔 <b>"{query}"</b> bo'yicha hech narsa topilmadi.

Boshqa nom bilan qidirib ko'ring."""

BTN_SEARCH_AGAIN = "🔍 Qayta qidirish"

SEARCH_TOO_SHORT = """❌ Kamida {min_length} ta harf kiriting!"""

# ==============================
# SEVIMLILAR
# ==============================

FAVORITES_LIST = """❤️ <b>Sevimlilarim</b> ({total} ta)

Sahifa: {page}/{total_pages}"""

FAVORITES_EMPTY = """❤️ <b>Sevimlilarim</b>

😔 Siz hali hech narsa sevimliga qo'shmagansiz.

Manga yoki anime sahifasida ❤️ tugmasini bosing!"""

BTN_FAV_ALL = "🔀 Hammasi"
BTN_FAV_MANGA = "📚 Mangalar"
BTN_FAV_ANIME = "🎌 Animalar"
BTN_FAV_CLEAR = "🗑 Hammasini o'chirish"

FAVORITES_CLEAR_CONFIRM = """⚠️ <b>Diqqat!</b>

Barcha sevimlilar o'chib ketadi.
Rostdan ham tozalamoqchimisiz?"""

FAVORITES_CLEARED = "🗑 Barcha sevimlilar o'chirildi!"

FAVORITE_ITEM = """{icon} <b>{title}</b>
⭐ {rating} | {item_type} {count} ta | {status}
{watch_status}"""

# ==============================
# BILDIRISHNOMALAR
# ==============================

NOTIFICATIONS_LIST = """🔔 <b>Bildirishnomalarim</b>

Holat: {status}
Kuzatayotganlar: {total} ta

Sahifa: {page}/{total_pages}"""

NOTIFICATIONS_EMPTY = """🔔 <b>Bildirishnomalar</b>

😔 Siz hali hech narsani kuzatmayapsiz.

Manga yoki anime sahifasida 🔔 tugmasini bosing!"""

NOTIFICATIONS_STATUS_ON = "✅ Yoqiq"
NOTIFICATIONS_STATUS_OFF = "🔕 O'chiq"

BTN_NOTIF_SETTINGS = "⚙️ Sozlamalar"
BTN_NOTIF_CLEAR = "🔕 Hammasini o'chirish"
BTN_NOTIF_TOGGLE = "🔔 Yoqish/O'chirish"

NOTIFICATIONS_CLEAR_CONFIRM = """⚠️ <b>Diqqat!</b>

Barcha kuzatishlar o'chib ketadi.
Rostdan ham tozalamoqchimisiz?"""

NOTIFICATIONS_CLEARED = "🔕 Barcha kuzatishlar o'chirildi!"

NOTIF_SETTINGS = """⚙️ <b>Bildirishnoma sozlamalari</b>

1. Holat: {status}
2. Vaqt: {time_setting}"""

BTN_NOTIF_IMMEDIATE = "🕐 Darhol xabar ber"
BTN_NOTIF_DAILY = "🕐 Kuniga 1 marta ({hour}:00)"
BTN_NOTIF_CUSTOM = "🕐 O'zim belgilash"

NOTIF_SET_HOUR = """🕐 Bildirishnoma vaqtini belgilang:

Soatni yozing (0-23):
Masalan: 20 (kechki 20:00 da)"""

NOTIF_HOUR_INVALID = "❌ Noto'g'ri soat! 0 dan 23 gacha son kiriting."
NOTIF_HOUR_SET = "✅ Bildirishnomalar har kuni soat {hour}:00 da keladi!"

# Yangi kontent bildirishnomasi
NEW_CHAPTER_NOTIFY = """🔔 <b>Yangi bob chiqdi!</b>

📖 <b>{manga_title}</b>
📄 {number}-bob yangi chiqdi!

{premium_text}"""

NEW_EPISODE_NOTIFY = """🔔 <b>Yangi seriya chiqdi!</b>

🎌 <b>{anime_title}</b>
🎬 {number}-seriya yangi chiqdi!

{premium_text}"""

NOTIFY_PREMIUM_TEXT = "💎 <b>Premium:</b> Hoziroq o'qing!"
NOTIFY_NORMAL_TEXT = "⏰ <b>Oddiy:</b> {hours} soatdan keyin ochiladi"

BTN_NOTIFY_READ = "▶️ O'qish"
BTN_NOTIFY_UNWATCH = "🔕 Kuzatishni bekor qilish"

# Premium eslatma
PREMIUM_EXPIRY_REMINDER = """⚠️ <b>Premium muddati tugayapti!</b>

💎 Premiumingiz <b>{days} kun</b> ichida tugaydi.
📅 Tugash sanasi: <b>{date}</b>

Uzaytirish uchun /premium"""

PREMIUM_EXPIRED_NOTIFY = """😔 <b>Premium muddati tugadi!</b>

💎 Premiumingiz muddati tugadi.

Davom ettirish uchun /premium"""

# ==============================
# PROFIL
# ==============================

PROFILE = """👤 <b>Mening profilim</b>

👤 <b>Ism:</b> {name}
🆔 <b>ID:</b> <code>{user_id}</code>
📅 <b>Ro'yxatdan o'tgan:</b> {created_at}
🌐 <b>Til:</b> {language}

💎 <b>Premium holati:</b>
{premium_status}

📊 <b>Statistikam:</b>
📖 O'qilgan mangalar: <b>{manga_count}</b> ta
🎌 Ko'rilgan animalar: <b>{anime_count}</b> ta
📄 O'qilgan boblar: <b>{chapters_read}</b> ta
🎬 Ko'rilgan seriyalar: <b>{episodes_watched}</b> ta
❤️ Sevimlilar: <b>{favorites}</b> ta
🔔 Kuzatishlar: <b>{notifications}</b> ta
⭐ Berilgan baholar: <b>{ratings}</b> ta
💬 Yozilgan sharhlar: <b>{comments}</b> ta
🎁 Taklif qilinganlar: <b>{referrals}</b> ta"""

PROFILE_PREMIUM_ACTIVE = """✅ <b>Premium faol</b>
📅 Tugash: <b>{date}</b> ({days} kun qoldi)"""

PROFILE_PREMIUM_INACTIVE = """❌ Premium yo'q"""

BTN_PROFILE_REFERRAL = "🎁 Referal havolam"
BTN_PROFILE_SETTINGS = "⚙️ Sozlamalar"
BTN_PROFILE_LANGUAGE = "🌐 Til o'zgartirish"
BTN_PROFILE_GET_PREMIUM = "💎 Premium olish"
BTN_PROFILE_DELETE = "🚫 Akkauntni o'chirish"

PROFILE_SETTINGS = """⚙️ <b>Sozlamalar</b>"""

PROFILE_DELETE_CONFIRM = """⚠️ <b>Diqqat!</b>

Akkauntingiz o'chirilsa:
❌ Barcha sevimlilar o'chadi
❌ O'qish tarixi o'chadi
❌ Premium o'chadi
❌ Kuzatishlar o'chadi

Rostdan ham o'chirmoqchimisiz?"""

PROFILE_DELETED = "✅ Akkauntingiz o'chirildi. Xayr! 👋"

# Referal
REFERRAL_INFO = """🎁 <b>Referal tizimi</b>

Sizning havolangiz:
<code>{link}</code>

📊 <b>Statistika:</b>
👥 Taklif qilganlar: <b>{count}</b> ta
🎁 Olingan bonus: <b>{bonus_days}</b> kun premium

<b>Qanday ishlaydi:</b>
1. Havolani do'stingizga yuboring
2. Do'stingiz botga kiradi
3. Ikkalangiz <b>{bonus}</b> kunlik premium olasiz!"""

BTN_REFERRAL_SHARE = "📤 Ulashish"
BTN_REFERRAL_COPY = "📋 Nusxa olish"
REFERRAL_COPIED = "✅ Havola nusxa olindi!"

# ==============================
# PREMIUM
# ==============================

PREMIUM_INFO = """💎 <b>Premium</b>

✨ <b>Premiumning afzalliklari:</b>

✅ Majburiy obunasiz kirish
✅ Yangi manga/anime {hours} soat oldin
✅ Eksklyuziv kontent
✅ Reklama yo'q
✅ Bildirishnoma birinchi keladi

💰 <b>Narxlar:</b>

1️⃣ 1 oy — <b>{price_1m}</b> so'm
3️⃣ 3 oy — <b>{price_3m}</b> so'm <i>(tejaysiz!)</i>
1️⃣2️⃣ 1 yil — <b>{price_1y}</b> so'm <i>(eng foydali!)</i>"""

PREMIUM_ACTIVE_INFO = """💎 <b>Premium holatingiz</b>

✅ <b>Premium faol</b>

📅 Boshlanish: <b>{start_date}</b>
📅 Tugash: <b>{end_date}</b>
⏳ <b>{days}</b> kun qoldi

📊 <b>Premium statistika:</b>
📖 Premium sifatida o'qilgan: <b>{chapters}</b> bob
🎌 Premium sifatida ko'rilgan: <b>{episodes}</b> seriya"""

BTN_PREMIUM_1M = "1️⃣ 1 oy — {price} so'm"
BTN_PREMIUM_3M = "3️⃣ 3 oy — {price} so'm"
BTN_PREMIUM_1Y = "1️⃣2️⃣ 1 yil — {price} so'm"
BTN_PREMIUM_EXTEND = "🔄 Uzaytirish"
BTN_PROMO_CODE = "🎁 Promo-kod bormi?"

PREMIUM_SELECT_DURATION = """💎 <b>Premium</b>

Muddatni tanlang:"""

PREMIUM_SELECT_PAYMENT = """💎 <b>Premium — {duration}</b>

💰 Summa: <b>{amount}</b> so'm

To'lov usulini tanlang:"""

BTN_PAY_STARS = "⭐ Telegram Stars ({stars} ⭐)"
BTN_PAY_CLICK = "💳 Click"
BTN_PAY_PAYME = "💳 Payme"

# Click to'lov
CLICK_PAYMENT = """💳 <b>Click orqali to'lov</b>

💰 Summa: <b>{amount}</b> so'm

Quyidagi raqamga o'tkazing:
📱 <b>Click:</b> <code>{number}</code>
💬 <b>Izoh:</b> <code>PREMIUM_{user_id}</code>

To'lov qilgach chekni yuboring 👇"""

CLICK_RECEIPT_RECEIVED = """✅ Chekingiz qabul qilindi!

⏳ Admin tekshirmoqda...
(odatda 5-30 daqiqa)

Tasdiqlangach sizga xabar beriladi."""

# Payme to'lov
PAYME_PAYMENT = """💳 <b>Payme orqali to'lov</b>

💰 Summa: <b>{amount}</b> so'm

Quyidagi raqamga o'tkazing:
📱 <b>Payme:</b> <code>{number}</code>
💬 <b>Izoh:</b> <code>PREMIUM_{user_id}</code>

To'lov qilgach chekni yuboring 👇"""

# Premium faollashtirildi
PREMIUM_ACTIVATED = """🎉 <b>Tabriklaymiz!</b>

💎 Premium faollashtirildi!

📅 Boshlanish: <b>{start}</b>
📅 Tugash: <b>{end}</b>

✅ Endi siz:
— Majburiy obunasiz kirasiz
— Yangi kontent {hours} soat oldin ko'rasiz
— Eksklyuziv kontentga kirasiz"""

PREMIUM_REJECTED = """❌ <b>To'lov rad etildi.</b>

Murojaat uchun: @MangaAdmin_username"""

# Promo-kod
PROMO_ENTER = """🎁 Promo-kodingizni yozing:"""

PROMO_SUCCESS = """🎉 <b>Promo-kod qabul qilindi!</b>

🎁 <b>{code}</b> — <b>{days}</b> kunlik bepul premium!

✅ Faollashtirildi!
📅 Tugash: <b>{end_date}</b>"""

PROMO_NOT_FOUND = "❌ Promo-kod noto'g'ri!"
PROMO_EXPIRED = "❌ Promo-kod muddati tugagan!"
PROMO_LIMIT = "❌ Promo-kod limiti tugagan!"
PROMO_ALREADY_USED = "❌ Siz bu promo-kodni allaqachon ishlatgansiz!"

# ==============================
# REYTING
# ==============================

RATE_TITLE = """⭐ <b>{title}</b> ga baho bering:"""

RATE_SUCCESS = "✅ Bahoyingiz saqlandi! ⭐ {score}/5"
RATE_UPDATE = "✅ Bahoyingiz yangilandi! ⭐ {score}/5"

BTN_STAR_1 = "⭐"
BTN_STAR_2 = "⭐⭐"
BTN_STAR_3 = "⭐⭐⭐"
BTN_STAR_4 = "⭐⭐⭐⭐"
BTN_STAR_5 = "⭐⭐⭐⭐⭐"

# ==============================
# SHARHLAR
# ==============================

COMMENT_WRITE = """✍️ <b>Sharh yozish</b>

Sharhingizni yozing:
(min {min} — max {max} belgi)

⚠️ Spoiler bo'lsa <code>[SPOILER]</code> deb belgilang"""

COMMENT_TOO_SHORT = "❌ Sharh juda qisqa! Kamida {min} belgi yozing."
COMMENT_TOO_LONG = "❌ Sharh juda uzun! Ko'pi bilan {max} belgi yozing."
COMMENT_SUCCESS = "✅ Sharhingiz qo'shildi!"

COMMENTS_LIST = """💬 <b>Sharhlar</b> ({total} ta)

Sahifa: {page}/{total_pages}"""

COMMENTS_EMPTY = "💬 Hozircha sharh yo'q. Birinchi sharh qoldiring!"

COMMENT_ITEM = """👤 <b>{name}</b>
💬 {text}
👍 {likes}   👎 {dislikes}"""

COMMENT_SPOILER = "🔴 [SPOILER — Ko'rish uchun bosing]"

BTN_COMMENT_LIKE = "👍 {count}"
BTN_COMMENT_DISLIKE = "👎 {count}"
BTN_COMMENT_REPORT = "🚩 Shikoyat"
BTN_COMMENT_DELETE = "🗑 O'chirish"
BTN_IS_SPOILER = "🔴 Spoiler belgilash"
BTN_NOT_SPOILER = "✅ Spoiler emas"

# ==============================
# FEEDBACK
# ==============================

FEEDBACK_PROMPT = """📩 <b>Feedback / Aloqa</b>

✍️ Taklif yoki shikoyatingizni yozing:"""

FEEDBACK_SENT = """✅ Xabaringiz adminga yuborildi!

Tez orada javob berishadi."""

# ==============================
# XATOLAR
# ==============================

ERROR_GENERAL = "❌ Xatolik yuz berdi. Iltimos qayta urinib ko'ring."
ERROR_NOT_FOUND = "❌ Ma'lumot topilmadi."
ERROR_PREMIUM_REQUIRED = """💎 Bu kontent faqat <b>Premium</b> foydalanuvchilar uchun!

Premium olish uchun /premium"""
ERROR_FLOOD = "⏳ Iltimos, biroz kuting..."
ERROR_FILE_TOO_LARGE = "❌ Fayl juda katta!"
ERROR_INVALID_INPUT = "❌ Noto'g'ri ma'lumot kiritildi."
ERROR_ALREADY_EXISTS = "❌ Bu allaqachon mavjud!"
ERROR_PERMISSION_DENIED = "⛔ Sizda bu amalni bajarish huquqi yo'q!"

CONTENT_NOT_AVAILABLE_YET = """⏰ Bu kontent hali ochilmagan.

💎 Premium foydalanuvchilar {hours} soat oldin ko'rishi mumkin.

Premium olish: /premium"""

# ==============================
# ADMIN PANEL
# ==============================

ADMIN_WELCOME = """👑 <b>Xush kelibsiz, {level}!</b>

👤 {name}
📅 {date} | 🕐 {time}

📊 <b>Tezkor statistika:</b>
👥 Foydalanuvchilar: <b>{total_users}</b>
💎 Premium: <b>{premium_users}</b>
📖 Mangalar: <b>{manga_count}</b>
🎌 Animalar: <b>{anime_count}</b>
🆕 Bugun: +<b>{today_users}</b> user"""

# Admin menyular
BTN_ADMIN_CONTENT = "📚 Kontent boshqaruvi"
BTN_ADMIN_USERS = "👥 Foydalanuvchilar"
BTN_ADMIN_PREMIUM = "💎 Premium boshqaruvi"
BTN_ADMIN_CHANNELS = "📢 Kanal sozlamalari"
BTN_ADMIN_BROADCAST = "📣 Xabar yuborish"
BTN_ADMIN_STATS = "📊 Statistika"
BTN_ADMIN_SETTINGS = "⚙️ Bot sozlamalari"
BTN_ADMIN_BACKUP = "🗄️ Backup"
BTN_ADMIN_ADMINS = "👑 Adminlar"
BTN_ADMIN_LOGS = "📋 Loglar"

# Kontent boshqaruvi
BTN_ADMIN_MANGA = "📖 Manga boshqaruvi"
BTN_ADMIN_ANIME = "🎌 Anime boshqaruvi"
BTN_ADD_MANGA = "➕ Yangi manga qo'shish"
BTN_EDIT_MANGA = "📝 Manga tahrirlash"
BTN_DELETE_MANGA = "🗑 Manga o'chirish"
BTN_ADD_CHAPTER = "📄 Bob qo'shish"
BTN_EDIT_CHAPTER = "📝 Bobni tahrirlash"
BTN_DELETE_CHAPTER = "🗑 Bobni o'chirish"
BTN_ALL_MANGA_LIST = "📋 Barcha mangalar"
BTN_ADD_ANIME = "➕ Yangi anime qo'shish"
BTN_ADD_EPISODE = "🎬 Seriya qo'shish"
BTN_DELETE_ANIME = "🗑 Anime o'chirish"
BTN_DELETE_EPISODE = "🗑 Seriyani o'chirish"
BTN_ALL_ANIME_LIST = "📋 Barcha animalar"

# Manga qo'shish
ADD_MANGA_TITLE = "📝 Manga nomini yozing:"
ADD_MANGA_COVER = "🖼 Muqova rasmini yuboring:\n(yoki o'tkazib yuborish)"
BTN_SKIP = "⏭ O'tkazib yuborish"
ADD_MANGA_DESC = "📝 Tavsif yozing:\n(yoki o'tkazib yuborish)"
ADD_MANGA_GENRES = "🎭 Janrlarni tanlang:\n(bir nechta tanlash mumkin)"
ADD_MANGA_STATUS = "📊 Holati:"
ADD_MANGA_PREMIUM = "💎 Premium kontentmi?"
BTN_PREMIUM_YES = "✅ Ha, premium"
BTN_PREMIUM_NO = "❌ Yo'q, bepul"
BTN_18PLUS_YES = "🔞 Ha, 18+"
BTN_18PLUS_NO = "✅ Yo'q"
BTN_SETTINGS_18PLUS = "🔞 18+ Sozlamalari"
ADD_MANGA_18PLUS = "🔞 18+ kontentmi?"

ADD_MANGA_CONFIRM = """✅ <b>Manga ma'lumotlari:</b>

📖 Nom: <b>{title}</b>
🖼 Muqova: {cover}
📝 Tavsif: {description}
🎭 Janr: {genres}
📊 Holat: {status}
💎 Premium: {is_premium}
🔞 18+: {is_18plus}

Saqlanamizmi?"""

MANGA_ADDED = """✅ Manga muvaffaqiyatli qo'shildi!

📖 <b>{title}</b>
📄 Boblar: 0 ta"""

MANGA_DELETED = "🗑 Manga o'chirildi!"
CHAPTER_DELETED = "🗑 Bob o'chirildi!"
ANIME_ADDED = "✅ Anime muvaffaqiyatli qo'shildi!"
ANIME_DELETED = "🗑 Anime o'chirildi!"
EPISODE_DELETED = "🗑 Seriya o'chirildi!"

# Bob qo'shish
SELECT_MANGA_FOR_CHAPTER = """📄 <b>Bob qo'shish</b>

Qaysi mangaga bob qo'shmoqchisiz?"""

ADD_CHAPTER_FILES = """📄 <b>{title}</b> — Bob qo'shish

PDF fayllarni yuboring:
(bir vaqtda {max} tagacha)

⚠️ Fayl nomida raqam bo'lsa bot o'zi aniqlaydi.
Raqam bo'lmasa bot so'raydi."""

CHAPTER_FILES_RECEIVED = """📄 <b>{count}</b> ta fayl qabul qilindi!

✅ <b>Avtomatik aniqlandi:</b>
{auto_list}

{manual_section}"""

CHAPTER_MANUAL_SECTION = """❓ <b>Raqam aniqlanmadi:</b>
{manual_list}"""

CHAPTER_ASK_NUMBER = """📄 <b>{filename}</b>

Bu fayl nechanchi bob?
Raqamini yozing:"""

CHAPTER_NUMBER_EXISTS = """⚠️ {number}-bob allaqachon mavjud!

Boshqa raqam kiriting yoki o'tkazib yuboring:"""

BTN_REPLACE = "🔄 Almashtirish"
BTN_SKIP_FILE = "⏭ O'tkazib yuborish"

CHAPTERS_CONFIRM = """✅ <b>Barcha boblar tasdiqlandi:</b>

{chapter_list}

📢 Kanallarga post yuborilsinmi?"""

BTN_POST_NOW = "✅ Ha, hozir yuborish"
BTN_POST_LATER = "⏰ Kechiktirib yuborish"
BTN_POST_NO = "❌ Yubormaslik"

CHAPTERS_SAVED = """✅ <b>{count}</b> ta bob saqlandi!

📖 {manga_title}"""

# Foydalanuvchilar
USERS_MENU = """👥 <b>Foydalanuvchilar boshqaruvi</b>

Jami: <b>{total}</b>
Premium: <b>{premium}</b>
Bloklangan: <b>{blocked}</b>"""

BTN_SEARCH_USER = "🔍 Foydalanuvchi qidirish"
BTN_ALL_USERS = "📋 Barcha foydalanuvchilar"
BTN_BLOCKED_USERS = "🚫 Bloklangan"
BTN_WARNED_USERS = "⚠️ Ogohlantirilganlar"
BTN_PREMIUM_USERS = "💎 Premium foydalanuvchilar"
BTN_NEW_TODAY = "🆕 Bugun qo'shilganlar"

SEARCH_USER_PROMPT = """🔍 Foydalanuvchi ID, username yoki ismi yozing:"""

USER_DETAIL = """👤 <b>Foydalanuvchi ma'lumotlari</b>

👤 Ism: <b>{name}</b>
🆔 ID: <code>{user_id}</code>
📱 Username: {username}
📅 Ro'yxat: <b>{created}</b>
🌐 Til: {language}
💎 Premium: {premium}
⚠️ Warnlar: <b>{warns}/{max_warns}</b>
🚫 Bloklangan: {blocked}

📊 <b>Statistika:</b>
📖 O'qilgan: {manga_count} manga
🎌 Ko'rilgan: {anime_count} anime
💬 Sharhlar: {comments} ta"""

BTN_GIVE_PREMIUM = "💎 Premium berish"
BTN_REMOVE_PREMIUM = "❌ Premium olish"
BTN_WARN_USER = "⚠️ Warn berish"
BTN_BLOCK_USER = "🚫 Bloklash"
BTN_UNBLOCK_USER = "✅ Blokdan chiqarish"
BTN_MESSAGE_USER = "✉️ Xabar yuborish"
BTN_MAKE_ADMIN = "👑 Admin qilish"

USER_WARNED = "⚠️ Foydalanuvchiga warn berildi! ({warns}/{max})"
USER_BLOCKED = "🚫 Foydalanuvchi bloklandi!"
USER_UNBLOCKED = "✅ Foydalanuvchi blokdan chiqarildi!"
USER_NOT_FOUND = "❌ Foydalanuvchi topilmadi!"

# Premium berish
GIVE_PREMIUM_SELECT = """💎 <b>Premium berish</b>

👤 {name}

Muddatni tanlang:"""

BTN_MANUAL_DAYS = "🔢 O'zim belgilash"
ENTER_PREMIUM_DAYS = "Necha kunlik premium? (son kiriting):"
PREMIUM_GIVEN = "✅ {name} ga {days} kunlik premium berildi!"
PREMIUM_REMOVED = "✅ {name} dan premium olindi!"

# Broadcast
BROADCAST_MENU = """📣 <b>Xabar yuborish</b>

Kimga yuborish?"""

BTN_BROADCAST_ALL = "👥 Barcha foydalanuvchilar ({count})"
BTN_BROADCAST_PREMIUM = "💎 Faqat premium ({count})"
BTN_BROADCAST_TODAY = "🆕 Bugun qo'shilganlar ({count})"
BTN_BROADCAST_ONE = "👤 Bitta foydalanuvchi"

BROADCAST_WRITE = """📣 Xabar matnini yozing:
(Rasm, video yoki matn yuborish mumkin)"""

BROADCAST_PREVIEW = """✅ <b>Xabar ko'rinishi:</b>

{text}

📤 {count} ta foydalanuvchiga yuboriladi"""

BTN_BROADCAST_SEND = "📤 Yuborish"
BTN_BROADCAST_EDIT = "✏️ Tahrirlash"

BROADCAST_SENDING = "📤 Xabar yuborilmoqda..."

BROADCAST_DONE = """✅ <b>Xabar yuborildi!</b>

✅ Yuborildi: <b>{success}</b>
❌ Xato (bloklagan): <b>{failed}</b>
⏱ Vaqt: <b>{time}</b>"""

# Statistika
STATS_PERIOD = """📊 <b>Statistika</b>

Davr tanlang:"""

BTN_STATS_TODAY = "📆 Bugun"
BTN_STATS_WEEK = "📅 Bu hafta"
BTN_STATS_MONTH = "🗓 Bu oy"
BTN_STATS_ALL = "📊 Umumiy"

STATS_REPORT = """📊 <b>Statistika — {period}</b>

👥 <b>Foydalanuvchilar:</b>
🆕 Yangi: +<b>{new_users}</b>
👥 Jami: <b>{total_users}</b>
🚫 Bloklagan: <b>{blocked}</b>
💎 Premium: <b>{premium}</b>

📖 <b>Kontent:</b>
👁 O'qishlar: <b>{reads}</b>
🎬 Ko'rishlar: <b>{watches}</b>
❤️ Likelar: <b>{likes}</b>
💬 Sharhlar: <b>{comments}</b>
⭐ Baholar: <b>{ratings}</b>

💰 <b>Daromad:</b>
⭐ Stars: <b>{stars}</b> ⭐
💳 Click: <b>{click}</b> so'm
💳 Payme: <b>{payme}</b> so'm
💰 Jami: ~<b>{total_income}</b> so'm"""

BTN_EXPORT_EXCEL = "📥 Excel yuklash"

# Backup
BACKUP_MENU = """🗄️ <b>Backup boshqaruvi</b>

Oxirgi backup:
📅 {last_date}
✅ {last_status}"""

BTN_BACKUP_MANUAL = "💾 Qo'lda backup olish"
BTN_BACKUP_HISTORY = "📋 Backup tarixi"
BTN_BACKUP_RESTORE = "♻️ Backupdan tiklash"
BTN_BACKUP_SETTINGS = "⚙️ Backup sozlamalari"

BACKUP_SELECT_TYPE = """💾 <b>Backup turi tanlang:</b>"""

BTN_BACKUP_FULL = "📦 To'liq backup (hammasi)"
BTN_BACKUP_CONTENT = "📖 Faqat manga/anime"
BTN_BACKUP_USERS = "👥 Faqat foydalanuvchilar"
BTN_BACKUP_SETTINGS_ONLY = "⚙️ Faqat sozlamalar"

BACKUP_IN_PROGRESS = "⏳ Backup olinmoqda...\n(bu biroz vaqt olishi mumkin)"

BACKUP_SUCCESS = """✅ <b>Backup muvaffaqiyatli olindi!</b>

📦 {filename}
📊 Hajm: {size}
📅 Sana: {date}"""

BACKUP_FAILED = "❌ Backup olishda xatolik yuz berdi!"

RESTORE_CONFIRM = """⚠️ <b>Diqqat!</b>

Backupdan tiklash joriy ma'lumotlarni o'chirib yuboradi!
Rostdan ham tiklamoqchimisiz?"""

RESTORE_SUCCESS = "✅ Ma'lumotlar backupdan tiklandi!"
RESTORE_FAILED = "❌ Tiklashda xatolik yuz berdi!"

# Adminlar boshqaruvi
ADMINS_MENU = """👑 <b>Adminlar boshqaruvi</b>

👑 President Admin: Siz
🔑 Bosh Adminlar: <b>{head_count}</b> ta
🔧 Ishchi Adminlar: <b>{worker_count}</b> ta"""

BTN_ADD_HEAD_ADMIN = "➕ Bosh Admin qo'shish"
BTN_ADD_WORKER_ADMIN = "➕ Ishchi Admin qo'shish"
BTN_ADMIN_LIST = "📋 Adminlar ro'yxati"
BTN_REMOVE_ADMIN = "🗑 Admin o'chirish"
BTN_CHANGE_HEAD_ADMIN = "🔄 Bosh Adminni almashtirish"

ADD_ADMIN_ID = """Yangi adminning Telegram ID sini yozing:"""

ADMIN_ADDED = "✅ {name} adminlar ro'yxatiga qo'shildi! ({level})"
ADMIN_REMOVED = "✅ Admin o'chirildi!"
ADMIN_NOT_FOUND = "❌ Bu ID da foydalanuvchi topilmadi!"

CHANGE_HEAD_WARNING = """⚠️ <b>DIQQAT!</b>

Bu juda muhim amal!
Bosh adminni almashtirmoqchimisiz?

Yangi bosh adminning Telegram ID sini yozing:"""

CHANGE_HEAD_CONFIRM = """⚠️ <b>OXIRGI OGOHLANTIRISH!</b>

Yangi Bosh Admin:
👤 <b>{name}</b>
🆔 <code>{user_id}</code>

Tasdiqlaysizmi?
Bu amalni qaytarib bo'lmaydi!"""

HEAD_ADMIN_CHANGED = """⚠️ <b>Bosh admin almashtirildi!</b>

Eski: {old_name} (<code>{old_id}</code>)
Yangi: {new_name} (<code>{new_id}</code>)

📅 {date}"""

HEAD_ADMIN_CHANGE_REQUEST = """⚠️ <b>Bosh admin almashtirish so'rovi!</b>

👤 {requester} bosh adminni almashtirmoqchi.

Yangi admin: {new_name} (<code>{new_id}</code>)

Tasdiqlaysizmi?"""

# Bot sozlamalari
BOT_SETTINGS_MENU = """⚙️ <b>Bot sozlamalari</b>"""

BTN_SETTINGS_GENERAL = "🤖 Umumiy sozlamalar"
BTN_SETTINGS_PREMIUM = "💎 Premium sozlamalari"
BTN_SETTINGS_CHANNELS = "📢 Kanal sozlamalari"
BTN_SETTINGS_NOTIF = "🔔 Bildirishnoma sozlamalari"
BTN_SETTINGS_REFERRAL = "🎁 Referal sozlamalari"
BTN_SETTINGS_COMMENTS = "💬 Sharh sozlamalari"
BTN_SETTINGS_SEARCH = "🔍 Qidiruv sozlamalari"
BTN_SETTINGS_STATS = "📊 Statistika sozlamalari"
BTN_SETTINGS_SECURITY = "🛡 Xavfsizlik sozlamalari"
BTN_SETTINGS_LANGUAGE = "🌐 Til sozlamalari"
BTN_SETTINGS_18PLUS = "🔞 18+ sozlamalari"
BTN_SETTINGS_MAINTENANCE = "🔧 Texnik ishlar rejimi"

MAINTENANCE_ON = """🔧 <b>Texnik ishlar rejimi yoqildi!</b>

Foydalanuvchilarga xabar yuborilsinmi?"""

MAINTENANCE_OFF = "✅ Texnik ishlar rejimi o'chirildi!"

MAINTENANCE_USER_MSG = """🔧 <b>Texnik ishlar olib borilmoqda</b>

Bot vaqtincha ishlamaydi.
Tez orada qayta ishga tushadi!"""

# Loglar
LOGS_MENU = """📋 <b>Tizim loglari</b>"""

BTN_LOGS_ADMIN = "👑 Admin harakatlari"
BTN_LOGS_USERS = "👥 Foydalanuvchi harakatlari"
BTN_LOGS_PREMIUM = "💎 Premium harakatlari"
BTN_LOGS_SECURITY = "🚨 Xavfsizlik hodisalari"
BTN_LOGS_ERRORS = "❌ Xatolar logi"
BTN_LOGS_EXPORT = "📥 Export"

# ==============================
# KANAL POST
# ==============================

CHANNEL_POST_MANGA = """📖 <b>Yangi bob chiqdi!</b>

🎌 <b>{title}</b>
📄 <b>{number}-bob</b>

📊 Holat: {status}
📚 Jami boblar: {total}

💎 Premium: Hoziroq o'qing!
⏰ Oddiy: {hours} soatdan keyin"""

CHANNEL_POST_ANIME = """🎌 <b>Yangi seriya chiqdi!</b>

🎌 <b>{title}</b>
🎬 <b>{number}-seriya</b>

📊 Holat: {status}
🎬 Jami seriyalar: {total}

💎 Premium: Hoziroq ko'ring!
⏰ Oddiy: {hours} soatdan keyin"""

BTN_CHANNEL_READ = "📖 O'qish"
BTN_CHANNEL_WATCH = "🎬 Ko'rish"
BTN_CHANNEL_BOT = "🤖 Botga o'tish"

# ==============================
# COMMANDS TAVSIFI
# ==============================

COMMAND_START = "Botni ishga tushirish"
COMMAND_HELP = "Yordam va qo'llanma"
COMMAND_SEARCH = "Manga yoki anime qidirish"
COMMAND_CONTINUE = "Oxirgi o'qishdan davom ettirish"
COMMAND_FAVORITES = "Sevimlilar ro'yxati"
COMMAND_HISTORY = "O'qish tarixi"
COMMAND_PROFILE = "Mening profilim"
COMMAND_PREMIUM = "Premium haqida ma'lumot"
COMMAND_LANGUAGE = "Tilni o'zgartirish"
COMMAND_TOP = "TOP manga va animalar"
COMMAND_RANDOM = "Tasodifiy manga yoki anime"
COMMAND_NEW = "Yangi qo'shilgan kontent"
COMMAND_ONGOING = "Davom etayotgan kontent"
COMMAND_GENRES = "Janrlar bo'yicha filtrlash"
COMMAND_REF = "Referal havolam"
COMMAND_SETTINGS = "Sozlamalar"
COMMAND_ADMIN = "Admin panel"
COMMAND_STATS = "Statistika"
COMMAND_BROADCAST = "Xabar yuborish"
COMMAND_BACKUP = "Backup olish"
COMMAND_LOGS = "Loglarni ko'rish"

# ==============================
# YORDAM
# ==============================

HELP_TEXT = """📚 <b>Manga uz Bot — Qo'llanma</b>

<b>Asosiy komandalar:</b>
/start — Botni ishga tushirish
/search — Qidiruv
/top — TOP kontent
/continue — Davom ettirish
/favorites — Sevimlilar
/history — Tarix
/profile — Profil
/premium — Premium
/language — Til
/random — Tasodifiy

<b>Savol va takliflar uchun:</b>
@MangaAdmin_username"""
