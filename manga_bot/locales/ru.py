"""
ru.py — Русский язык
Все тексты бота на русском
"""

# ==============================
# START / ОБЩЕЕ
# ==============================

WELCOME = """👋 Добро пожаловать, <b>{name}</b>!

📚 Здесь вы можете читать лучшие <b>мангу</b> и смотреть <b>аниме</b> на узбекском языке.

Выберите один из пунктов меню 👇"""

WELCOME_BACK = """👋 С возвращением, <b>{name}</b>!

Выберите один из пунктов меню 👇"""

CHOOSE_LANGUAGE = """🌐 Tilni tanlang / Выберите язык:"""

LANGUAGE_CHANGED = """✅ Язык изменён!

Теперь бот общается с вами на <b>Русском</b> языке 🇷🇺"""

BLOCKED = """⛔ Вы заблокированы.

По вопросам: @MangaAdmin_username"""

# ==============================
# ОБЯЗАТЕЛЬНАЯ ПОДПИСКА
# ==============================

SUBSCRIPTION_REQUIRED = """📢 Для использования бота подпишитесь на каналы:"""

SUBSCRIPTION_CHECK = """⏳ Проверяется..."""

SUBSCRIPTION_SUCCESS = """✅ Спасибо! Вы подписались на все каналы.

Добро пожаловать в бот! 🎉"""

SUBSCRIPTION_FAILED = """❌ Вы ещё не подписались на все каналы.

Пожалуйста, подпишитесь и проверьте снова."""

# ==============================
# ГЛАВНОЕ МЕНЮ
# ==============================

MAIN_MENU = """🏠 Главное меню

Что хотите сделать?"""

BTN_MANGA = "📚 Манга"
BTN_ANIME = "🎌 Аниме"
BTN_TOP = "🔥 ТОП"
BTN_ONGOING = "⏳ Онгоинг"
BTN_CONTINUE = "🔄 Продолжить"
BTN_SEARCH = "🔍 Поиск"
BTN_FAVORITES = "❤️ Избранное"
BTN_HISTORY = "📖 История"
BTN_NOTIFICATIONS = "🔔 Уведомления"
BTN_PROFILE = "👤 Профиль"
BTN_LANGUAGE = "🌐 Язык"
BTN_PREMIUM = "💎 Premium"
BTN_BACK = "🔙 Назад"
BTN_MAIN_MENU = "🏠 Главное меню"
BTN_CANCEL = "❌ Отмена"
BTN_CONFIRM = "✅ Подтвердить"
BTN_YES = "✅ Да"
BTN_NO = "❌ Нет"
BTN_PREV = "◀️ Пред."
BTN_NEXT = "След. ▶️"
BTN_CLOSE = "🚫 Закрыть"

# ==============================
# МАНГА
# ==============================

MANGA_LIST = """📚 <b>Вся Манга</b> ({total} шт.)

Страница: {page}/{total_pages}"""

MANGA_LIST_EMPTY = """📚 Пока манги нет.

Скоро добавим! 🔜"""

MANGA_DETAIL = """📖 <b>{title}</b>

{cover}
📝 <b>Описание:</b> {description}
🎭 <b>Жанр:</b> {genres}
📊 <b>Статус:</b> {status}
⭐ <b>Рейтинг:</b> {rating}/5 ({rating_count} оценок)
📚 <b>Глав:</b> {chapters_count}
👁 <b>Просмотров:</b> {views}
🕐 <b>Обновлено:</b> {updated_at}"""

MANGA_CHAPTERS = """📑 <b>{title}</b> — Список глав

Всего: {total} глав
Страница: {page}/{total_pages}"""

MANGA_CHAPTERS_EMPTY = """📄 У этой манги пока нет глав."""

BTN_MANGA_CHAPTERS = "📑 Смотреть главы"
BTN_MANGA_FAVORITE = "❤️ В избранное"
BTN_MANGA_UNFAVORITE = "💔 Убрать из избранного"
BTN_MANGA_WATCH = "🔔 Отслеживать"
BTN_MANGA_UNWATCH = "🔕 Отписаться"
BTN_MANGA_RATE = "⭐ Оценить"
BTN_MANGA_START_READ = "📖 Начать читать"
BTN_MANGA_START_FROM = "▶️ Продолжить с {number} главы"

MANGA_FAVORITE_ADDED = "❤️ Добавлено в избранное!"
MANGA_FAVORITE_REMOVED = "💔 Убрано из избранного!"
MANGA_WATCH_ADDED = "🔔 Добавлено в отслеживаемые! Вы получите уведомление о новой главе."
MANGA_WATCH_REMOVED = "🔕 Отслеживание отменено."

# Глава
CHAPTER_DETAIL = """📖 <b>{manga_title}</b>
📄 <b>Глава {number}</b>{title_part}

📥 Загружается..."""

CHAPTER_SENT = """📖 <b>{manga_title}</b>
📄 <b>Глава {number}</b>

❤️ <b>{likes}</b>     ⭐ Оценить"""

BTN_CHAPTER_PREV = "◀️ Пред. глава"
BTN_CHAPTER_NEXT = "След. глава ▶️"
BTN_CHAPTER_LIKE = "❤️ {likes}"
BTN_CHAPTER_LIKED = "❤️ {likes} ✓"
BTN_CHAPTER_COMMENT = "✍️ Написать отзыв"
BTN_CHAPTER_COMMENTS = "💬 Отзывы ({count})"
BTN_CHAPTER_DELETE = "🗑 Удалить эту главу"

NO_PREV_CHAPTER = "⚠️ Это первая глава!"
NO_NEXT_CHAPTER = "⚠️ Это последняя глава! Новая глава скоро выйдет 🔜"

SELECT_START_CHAPTER = """📖 <b>{title}</b>

С чего начнём?"""

BTN_FROM_BEGINNING = "▶️ С начала (Глава 1)"
BTN_FROM_LAST = "🔄 С последней (Глава {number})"
BTN_SELECT_NUMBER = "🔢 Выбрать номер главы"

ENTER_CHAPTER_NUMBER = """🔢 Введите номер главы:
(от 1 до {max})"""

CHAPTER_NUMBER_INVALID = """❌ Неверный номер!
Введите число от 1 до {max}."""

# ==============================
# АНИМЕ
# ==============================

ANIME_LIST = """🎌 <b>Всё Аниме</b> ({total} шт.)

Страница: {page}/{total_pages}"""

ANIME_LIST_EMPTY = """🎌 Пока аниме нет.

Скоро добавим! 🔜"""

ANIME_DETAIL = """🎌 <b>{title}</b>

{cover}
📝 <b>Описание:</b> {description}
🎭 <b>Жанр:</b> {genres}
📊 <b>Статус:</b> {status}
⭐ <b>Рейтинг:</b> {rating}/5 ({rating_count} оценок)
🎬 <b>Серий:</b> {episodes_count}
👁 <b>Просмотров:</b> {views}
🕐 <b>Обновлено:</b> {updated_at}"""

ANIME_EPISODES = """🎬 <b>{title}</b> — Список серий

Всего: {total} серий
Страница: {page}/{total_pages}"""

ANIME_EPISODES_EMPTY = """🎬 У этого аниме пока нет серий."""

BTN_ANIME_EPISODES = "🎬 Смотреть серии"
BTN_ANIME_FAVORITE = "❤️ В избранное"
BTN_ANIME_UNFAVORITE = "💔 Убрать из избранного"
BTN_ANIME_WATCH = "🔔 Отслеживать"
BTN_ANIME_UNWATCH = "🔕 Отписаться"
BTN_ANIME_RATE = "⭐ Оценить"
BTN_ANIME_START_WATCH = "🎬 Начать смотреть"

EPISODE_DETAIL = """🎌 <b>{anime_title}</b>
🎬 <b>Серия {number}</b>{title_part}

📥 Загружается..."""

EPISODE_SENT = """🎌 <b>{anime_title}</b>
🎬 <b>Серия {number}</b>

❤️ <b>{likes}</b>     ⭐ Оценить"""

BTN_EPISODE_PREV = "◀️ Пред. серия"
BTN_EPISODE_NEXT = "След. серия ▶️"
BTN_EPISODE_LIKE = "❤️ {likes}"
BTN_EPISODE_LIKED = "❤️ {likes} ✓"
BTN_EPISODE_COMMENT = "✍️ Написать отзыв"
BTN_EPISODE_COMMENTS = "💬 Отзывы ({count})"
BTN_EPISODE_DELETE = "🗑 Удалить эту серию"

NO_PREV_EPISODE = "⚠️ Это первая серия!"
NO_NEXT_EPISODE = "⚠️ Это последняя серия! Новая серия скоро выйдет 🔜"

ANIME_FAVORITE_ADDED = "❤️ Добавлено в избранное!"
ANIME_FAVORITE_REMOVED = "💔 Убрано из избранного!"
ANIME_WATCH_ADDED = "🔔 Добавлено в отслеживаемые! Вы получите уведомление о новой серии."
ANIME_WATCH_REMOVED = "🔕 Отслеживание отменено."

# ==============================
# ТОП
# ==============================

TOP_CHOOSE = """🔥 <b>ТОП</b>

Что хотите посмотреть?"""

BTN_TOP_MANGA = "📚 ТОП Манга"
BTN_TOP_ANIME = "🎌 ТОП Аниме"

TOP_MANGA = """🔥 <b>ТОП Манга</b>

Период: {period}
Страница: {page}/{total_pages}"""

TOP_ANIME = """🔥 <b>ТОП Аниме</b>

Период: {period}
Страница: {page}/{total_pages}"""

TOP_EMPTY = """😔 Пока нет данных рейтинга."""

BTN_PERIOD_TODAY = "🗓 Сегодня"
BTN_PERIOD_WEEK = "📅 Эта неделя"
BTN_PERIOD_MONTH = "🗓 Этот месяц"
BTN_PERIOD_ALL = "🗃 Всё время"

PERIOD_TODAY = "Сегодня"
PERIOD_WEEK = "Эта неделя"
PERIOD_MONTH = "Этот месяц"
PERIOD_ALL = "Всё время"

# ==============================
# ОНГОИНГ
# ==============================

ONGOING_CHOOSE = """⏳ <b>Онгоинг</b>

Что хотите посмотреть?"""

BTN_ONGOING_MANGA = "📚 Онгоинг Манга"
BTN_ONGOING_ANIME = "🎌 Онгоинг Аниме"

ONGOING_MANGA = """⏳ <b>Продолжающаяся Манга</b> ({total} шт.)

Страница: {page}/{total_pages}"""

ONGOING_ANIME = """⏳ <b>Продолжающееся Аниме</b> ({total} шт.)

Страница: {page}/{total_pages}"""

ONGOING_EMPTY = """😔 Пока нет онгоинг контента."""

BTN_WATCH_ALL = "🔔 Отслеживать всё"
WATCH_ALL_SUCCESS = "🔔 Добавлено отслеживание всей онгоинг манги/аниме!"

# ==============================
# ПРОДОЛЖИТЬ
# ==============================

CONTINUE_LIST = """🔄 <b>Последние просмотры</b>

Страница: {page}/{total_pages}"""

CONTINUE_EMPTY = """📭 Вы ещё ничего не читали.

Выберите мангу или аниме и начните читать!"""

CONTINUE_ITEM = """🔄 <b>{title}</b>
📄 Последнее: {item_type} {number}
🕐 {updated_at}"""

CONTINUE_DETAIL = """🔄 <b>Продолжить</b>

📖 <b>{title}</b>
Последнее: {item_number} {item_type}"""

BTN_CONTINUE_FROM_LAST = "▶️ Продолжить с {number} {item_type}"
BTN_CONTINUE_LIST = "📑 Перейти к списку"

HISTORY_CLEAR_CONFIRM = """⚠️ <b>Внимание!</b>

Вся история просмотров будет удалена.
Вы уверены?"""

HISTORY_CLEARED = "🗑 История просмотров очищена!"
BTN_HISTORY_CLEAR = "🗑 Очистить историю"

# ==============================
# СЛУЧАЙНОЕ
# ==============================

RANDOM_CHOOSE = """🎲 <b>Случайное</b>

Что выбрать?"""

BTN_RANDOM_MANGA = "📚 Случайная манга"
BTN_RANDOM_ANIME = "🎌 Случайное аниме"
BTN_RANDOM_AGAIN = "🎲 Другое случайное"

RANDOM_MANGA = """🎲 <b>Случайный выбор!</b>"""
RANDOM_ANIME = """🎲 <b>Случайный выбор!</b>"""
RANDOM_EMPTY = "😔 Пока контента нет."

# ==============================
# ПОИСК
# ==============================

SEARCH_PROMPT = """🔍 <b>Поиск</b>

Введите название манги или аниме:
(минимум {min_length} символа)"""

SEARCH_RESULTS = """🔍 <b>Результаты по "{query}"</b> ({total} шт.):"""

SEARCH_MANGA_SECTION = "\n📚 <b>Манга:</b>"
SEARCH_ANIME_SECTION = "\n🎌 <b>Аниме:</b>"

SEARCH_EMPTY = """😔 По запросу <b>"{query}"</b> ничего не найдено.

Попробуйте другое название."""

BTN_SEARCH_AGAIN = "🔍 Искать снова"
SEARCH_TOO_SHORT = """❌ Введите минимум {min_length} символа!"""

# ==============================
# ИЗБРАННОЕ
# ==============================

FAVORITES_LIST = """❤️ <b>Моё избранное</b> ({total} шт.)

Страница: {page}/{total_pages}"""

FAVORITES_EMPTY = """❤️ <b>Моё избранное</b>

😔 Вы ещё ничего не добавили в избранное.

Нажмите ❤️ на странице манги или аниме!"""

BTN_FAV_ALL = "🔀 Всё"
BTN_FAV_MANGA = "📚 Манга"
BTN_FAV_ANIME = "🎌 Аниме"
BTN_FAV_CLEAR = "🗑 Очистить всё"

FAVORITES_CLEAR_CONFIRM = """⚠️ <b>Внимание!</b>

Всё избранное будет удалено.
Вы уверены?"""

FAVORITES_CLEARED = "🗑 Избранное очищено!"

FAVORITE_ITEM = """{icon} <b>{title}</b>
⭐ {rating} | {item_type} {count} шт. | {status}
{watch_status}"""

# ==============================
# УВЕДОМЛЕНИЯ
# ==============================

NOTIFICATIONS_LIST = """🔔 <b>Мои уведомления</b>

Статус: {status}
Отслеживаемых: {total} шт.

Страница: {page}/{total_pages}"""

NOTIFICATIONS_EMPTY = """🔔 <b>Уведомления</b>

😔 Вы пока ничего не отслеживаете.

Нажмите 🔔 на странице манги или аниме!"""

NOTIFICATIONS_STATUS_ON = "✅ Включены"
NOTIFICATIONS_STATUS_OFF = "🔕 Выключены"

BTN_NOTIF_SETTINGS = "⚙️ Настройки"
BTN_NOTIF_CLEAR = "🔕 Отключить все"
BTN_NOTIF_TOGGLE = "🔔 Вкл/Выкл"

NOTIFICATIONS_CLEAR_CONFIRM = """⚠️ <b>Внимание!</b>

Все отслеживания будут удалены.
Вы уверены?"""

NOTIFICATIONS_CLEARED = "🔕 Все уведомления отключены!"

NOTIF_SETTINGS = """⚙️ <b>Настройки уведомлений</b>

1. Статус: {status}
2. Время: {time_setting}"""

BTN_NOTIF_IMMEDIATE = "🕐 Сразу"
BTN_NOTIF_DAILY = "🕐 Раз в день ({hour}:00)"
BTN_NOTIF_CUSTOM = "🕐 Своё время"

NOTIF_SET_HOUR = """🕐 Укажите время уведомлений:

Введите час (0-23):
Например: 20 (в 20:00)"""

NOTIF_HOUR_INVALID = "❌ Неверный час! Введите число от 0 до 23."
NOTIF_HOUR_SET = "✅ Уведомления будут приходить каждый день в {hour}:00!"

NEW_CHAPTER_NOTIFY = """🔔 <b>Новая глава вышла!</b>

📖 <b>{manga_title}</b>
📄 Вышла глава {number}!

{premium_text}"""

NEW_EPISODE_NOTIFY = """🔔 <b>Новая серия вышла!</b>

🎌 <b>{anime_title}</b>
🎬 Вышла серия {number}!

{premium_text}"""

NOTIFY_PREMIUM_TEXT = "💎 <b>Premium:</b> Читайте прямо сейчас!"
NOTIFY_NORMAL_TEXT = "⏰ <b>Обычный:</b> Откроется через {hours} часов"

BTN_NOTIFY_READ = "▶️ Читать"
BTN_NOTIFY_UNWATCH = "🔕 Отписаться"

PREMIUM_EXPIRY_REMINDER = """⚠️ <b>Premium заканчивается!</b>

💎 Ваш Premium истекает через <b>{days} дн.</b>
📅 Дата окончания: <b>{date}</b>

Продлить: /premium"""

PREMIUM_EXPIRED_NOTIFY = """😔 <b>Premium истёк!</b>

💎 Срок вашего Premium закончился.

Продлить: /premium"""

# ==============================
# ПРОФИЛЬ
# ==============================

PROFILE = """👤 <b>Мой профиль</b>

👤 <b>Имя:</b> {name}
🆔 <b>ID:</b> <code>{user_id}</code>
📅 <b>Зарегистрирован:</b> {created_at}
🌐 <b>Язык:</b> {language}

💎 <b>Статус Premium:</b>
{premium_status}

📊 <b>Моя статистика:</b>
📖 Прочитано манги: <b>{manga_count}</b>
🎌 Просмотрено аниме: <b>{anime_count}</b>
📄 Прочитано глав: <b>{chapters_read}</b>
🎬 Просмотрено серий: <b>{episodes_watched}</b>
❤️ Избранное: <b>{favorites}</b>
🔔 Отслеживаемых: <b>{notifications}</b>
⭐ Оценок поставлено: <b>{ratings}</b>
💬 Отзывов написано: <b>{comments}</b>
🎁 Приглашено друзей: <b>{referrals}</b>"""

PROFILE_PREMIUM_ACTIVE = """✅ <b>Premium активен</b>
📅 До: <b>{date}</b> (осталось {days} дн.)"""

PROFILE_PREMIUM_INACTIVE = """❌ Premium отсутствует"""

BTN_PROFILE_REFERRAL = "🎁 Моя реферальная ссылка"
BTN_PROFILE_SETTINGS = "⚙️ Настройки"
BTN_PROFILE_LANGUAGE = "🌐 Сменить язык"
BTN_PROFILE_GET_PREMIUM = "💎 Получить Premium"
BTN_PROFILE_DELETE = "🚫 Удалить аккаунт"

PROFILE_DELETE_CONFIRM = """⚠️ <b>Внимание!</b>

При удалении аккаунта:
❌ Удалится избранное
❌ Удалится история
❌ Удалится Premium
❌ Удалятся уведомления

Вы уверены?"""

PROFILE_DELETED = "✅ Ваш аккаунт удалён. До свидания! 👋"

REFERRAL_INFO = """🎁 <b>Реферальная система</b>

Ваша ссылка:
<code>{link}</code>

📊 <b>Статистика:</b>
👥 Приглашено: <b>{count}</b>
🎁 Получено бонусов: <b>{bonus_days}</b> дней Premium

<b>Как это работает:</b>
1. Отправьте ссылку другу
2. Друг заходит в бот
3. Оба получают <b>{bonus}</b> дней Premium!"""

BTN_REFERRAL_SHARE = "📤 Поделиться"
BTN_REFERRAL_COPY = "📋 Скопировать"
REFERRAL_COPIED = "✅ Ссылка скопирована!"

# ==============================
# PREMIUM
# ==============================

PREMIUM_INFO = """💎 <b>Premium</b>

✨ <b>Преимущества Premium:</b>

✅ Без обязательных подписок
✅ Новый контент на {hours} часов раньше
✅ Эксклюзивный контент
✅ Без рекламы
✅ Уведомления первым

💰 <b>Цены:</b>

1️⃣ 1 месяц — <b>{price_1m}</b> сум
3️⃣ 3 месяца — <b>{price_3m}</b> сум <i>(выгодно!)</i>
1️⃣2️⃣ 1 год — <b>{price_1y}</b> сум <i>(самый выгодный!)</i>"""

PREMIUM_ACTIVE_INFO = """💎 <b>Ваш Premium</b>

✅ <b>Premium активен</b>

📅 Начало: <b>{start_date}</b>
📅 Конец: <b>{end_date}</b>
⏳ Осталось: <b>{days}</b> дней

📊 <b>Статистика Premium:</b>
📖 Прочитано глав: <b>{chapters}</b>
🎌 Просмотрено серий: <b>{episodes}</b>"""

BTN_PREMIUM_1M = "1️⃣ 1 мес. — {price} сум"
BTN_PREMIUM_3M = "3️⃣ 3 мес. — {price} сум"
BTN_PREMIUM_1Y = "1️⃣2️⃣ 1 год — {price} сум"
BTN_PREMIUM_EXTEND = "🔄 Продлить"
BTN_PROMO_CODE = "🎁 Есть промокод?"

PREMIUM_SELECT_DURATION = """💎 <b>Premium</b>

Выберите срок:"""

PREMIUM_SELECT_PAYMENT = """💎 <b>Premium — {duration}</b>

💰 Сумма: <b>{amount}</b> сум

Выберите способ оплаты:"""

BTN_PAY_STARS = "⭐ Telegram Stars ({stars} ⭐)"
BTN_PAY_CLICK = "💳 Click"
BTN_PAY_PAYME = "💳 Payme"

CLICK_PAYMENT = """💳 <b>Оплата через Click</b>

💰 Сумма: <b>{amount}</b> сум

Переведите на номер:
📱 <b>Click:</b> <code>{number}</code>
💬 <b>Комментарий:</b> <code>PREMIUM_{user_id}</code>

После оплаты отправьте чек 👇"""

CLICK_RECEIPT_RECEIVED = """✅ Ваш чек получен!

⏳ Администратор проверяет...
(обычно 5-30 минут)

После подтверждения вам придёт сообщение."""

PAYME_PAYMENT = """💳 <b>Оплата через Payme</b>

💰 Сумма: <b>{amount}</b> сум

Переведите на номер:
📱 <b>Payme:</b> <code>{number}</code>
💬 <b>Комментарий:</b> <code>PREMIUM_{user_id}</code>

После оплаты отправьте чек 👇"""

PREMIUM_ACTIVATED = """🎉 <b>Поздравляем!</b>

💎 Premium активирован!

📅 Начало: <b>{start}</b>
📅 Конец: <b>{end}</b>

✅ Теперь вы можете:
— Входить без обязательных подписок
— Смотреть новый контент на {hours} ч. раньше
— Получать доступ к эксклюзивному контенту"""

PREMIUM_REJECTED = """❌ <b>Оплата отклонена.</b>

По вопросам: @MangaAdmin_username"""

PROMO_ENTER = """🎁 Введите промокод:"""

PROMO_SUCCESS = """🎉 <b>Промокод принят!</b>

🎁 <b>{code}</b> — <b>{days}</b> дней Premium бесплатно!

✅ Активировано!
📅 До: <b>{end_date}</b>"""

PROMO_NOT_FOUND = "❌ Промокод не найден!"
PROMO_EXPIRED = "❌ Срок действия промокода истёк!"
PROMO_LIMIT = "❌ Лимит использования промокода исчерпан!"
PROMO_ALREADY_USED = "❌ Вы уже использовали этот промокод!"

# ==============================
# РЕЙТИНГ
# ==============================

RATE_TITLE = """⭐ Оцените <b>{title}</b>:"""

RATE_SUCCESS = "✅ Ваша оценка сохранена! ⭐ {score}/5"
RATE_UPDATE = "✅ Ваша оценка обновлена! ⭐ {score}/5"

BTN_STAR_1 = "⭐"
BTN_STAR_2 = "⭐⭐"
BTN_STAR_3 = "⭐⭐⭐"
BTN_STAR_4 = "⭐⭐⭐⭐"
BTN_STAR_5 = "⭐⭐⭐⭐⭐"

# ==============================
# КОММЕНТАРИИ
# ==============================

COMMENT_WRITE = """✍️ <b>Написать отзыв</b>

Напишите ваш отзыв:
(мин {min} — макс {max} символов)

⚠️ Если спойлер, напишите <code>[SPOILER]</code>"""

COMMENT_TOO_SHORT = "❌ Отзыв слишком короткий! Напишите минимум {min} символов."
COMMENT_TOO_LONG = "❌ Отзыв слишком длинный! Максимум {max} символов."
COMMENT_SUCCESS = "✅ Ваш отзыв добавлен!"

COMMENTS_LIST = """💬 <b>Отзывы</b> ({total} шт.)

Страница: {page}/{total_pages}"""

COMMENTS_EMPTY = "💬 Пока отзывов нет. Оставьте первый!"

COMMENT_ITEM = """👤 <b>{name}</b>
💬 {text}
👍 {likes}   👎 {dislikes}"""

COMMENT_SPOILER = "🔴 [СПОЙЛЕР — Нажмите чтобы увидеть]"

BTN_COMMENT_LIKE = "👍 {count}"
BTN_COMMENT_DISLIKE = "👎 {count}"
BTN_COMMENT_REPORT = "🚩 Пожаловаться"
BTN_COMMENT_DELETE = "🗑 Удалить"
BTN_IS_SPOILER = "🔴 Отметить спойлером"
BTN_NOT_SPOILER = "✅ Не спойлер"

# ==============================
# ОБРАТНАЯ СВЯЗЬ
# ==============================

FEEDBACK_PROMPT = """📩 <b>Обратная связь</b>

✍️ Напишите предложение или жалобу:"""

FEEDBACK_SENT = """✅ Ваше сообщение отправлено администратору!

Скоро ответят."""

# ==============================
# ОШИБКИ
# ==============================

ERROR_GENERAL = "❌ Произошла ошибка. Попробуйте ещё раз."
ERROR_NOT_FOUND = "❌ Данные не найдены."
ERROR_PREMIUM_REQUIRED = """💎 Этот контент только для <b>Premium</b> пользователей!

Получить Premium: /premium"""
ERROR_FLOOD = "⏳ Пожалуйста, подождите..."
ERROR_FILE_TOO_LARGE = "❌ Файл слишком большой!"
ERROR_INVALID_INPUT = "❌ Введены неверные данные."
ERROR_ALREADY_EXISTS = "❌ Уже существует!"
ERROR_PERMISSION_DENIED = "⛔ У вас нет прав на это действие!"

CONTENT_NOT_AVAILABLE_YET = """⏰ Этот контент ещё не открыт.

💎 Premium пользователи могут смотреть на {hours} ч. раньше.

Получить Premium: /premium"""

# ==============================
# ADMIN PANEL (русский — для справки)
# ==============================

ADMIN_WELCOME = """👑 <b>Добро пожаловать, {level}!</b>

👤 {name}
📅 {date} | 🕐 {time}

📊 <b>Быстрая статистика:</b>
👥 Пользователей: <b>{total_users}</b>
💎 Premium: <b>{premium_users}</b>
📖 Манги: <b>{manga_count}</b>
🎌 Аниме: <b>{anime_count}</b>
🆕 Сегодня: +<b>{today_users}</b>"""

BTN_ADMIN_CONTENT = "📚 Управление контентом"
BTN_ADMIN_USERS = "👥 Пользователи"
BTN_ADMIN_PREMIUM = "💎 Управление Premium"
BTN_ADMIN_CHANNELS = "📢 Настройки каналов"
BTN_ADMIN_BROADCAST = "📣 Рассылка"
BTN_ADMIN_STATS = "📊 Статистика"
BTN_ADMIN_SETTINGS = "⚙️ Настройки бота"
BTN_ADMIN_BACKUP = "🗄️ Бэкап"
BTN_ADMIN_ADMINS = "👑 Администраторы"
BTN_ADMIN_LOGS = "📋 Логи"

BROADCAST_DONE = """✅ <b>Рассылка завершена!</b>

✅ Доставлено: <b>{success}</b>
❌ Ошибок (заблокировали): <b>{failed}</b>
⏱ Время: <b>{time}</b>"""

BACKUP_SUCCESS = """✅ <b>Бэкап успешно создан!</b>

📦 {filename}
📊 Размер: {size}
📅 Дата: {date}"""

# ==============================
# КАНАЛ ПОСТ
# ==============================

CHANNEL_POST_MANGA = """📖 <b>Новая глава вышла!</b>

📖 <b>{title}</b>
📄 <b>Глава {number}</b>

📊 Статус: {status}
📚 Всего глав: {total}

💎 Premium: Читайте прямо сейчас!
⏰ Обычный: через {hours} часов"""

CHANNEL_POST_ANIME = """🎌 <b>Новая серия вышла!</b>

🎌 <b>{title}</b>
🎬 <b>Серия {number}</b>

📊 Статус: {status}
🎬 Всего серий: {total}

💎 Premium: Смотрите прямо сейчас!
⏰ Обычный: через {hours} часов"""

BTN_CHANNEL_READ = "📖 Читать"
BTN_CHANNEL_WATCH = "🎬 Смотреть"
BTN_CHANNEL_BOT = "🤖 Перейти в бот"

# ==============================
# КОМАНДЫ
# ==============================

COMMAND_START = "Запустить бота"
COMMAND_HELP = "Помощь и руководство"
COMMAND_SEARCH = "Поиск манги или аниме"
COMMAND_CONTINUE = "Продолжить с последнего"
COMMAND_FAVORITES = "Список избранного"
COMMAND_HISTORY = "История просмотров"
COMMAND_PROFILE = "Мой профиль"
COMMAND_PREMIUM = "Информация о Premium"
COMMAND_LANGUAGE = "Сменить язык"
COMMAND_TOP = "ТОП манги и аниме"
COMMAND_RANDOM = "Случайная манга или аниме"
COMMAND_NEW = "Новый контент"
COMMAND_ONGOING = "Продолжающийся контент"
COMMAND_GENRES = "Фильтр по жанрам"
COMMAND_REF = "Моя реферальная ссылка"
COMMAND_SETTINGS = "Настройки"
COMMAND_ADMIN = "Панель администратора"
COMMAND_STATS = "Статистика"
COMMAND_BROADCAST = "Рассылка"
COMMAND_BACKUP = "Создать бэкап"
COMMAND_LOGS = "Просмотр логов"

HELP_TEXT = """📚 <b>Manga uz Bot — Руководство</b>

<b>Основные команды:</b>
/start — Запустить бота
/search — Поиск
/top — ТОП контент
/continue — Продолжить
/favorites — Избранное
/history — История
/profile — Профиль
/premium — Premium
/language — Язык
/random — Случайное

<b>Вопросы и предложения:</b>
@MangaAdmin_username"""


# ==============================
# ADMIN ADDITIONAL TEXTS (qo'shimcha - to'liqlik uchun)
# ==============================

ADD_ADMIN_ID = "Введите Telegram ID нового администратора:"
ADD_CHAPTER_FILES = "📄 <b>{title}</b> — Добавление глав\n\nОтправьте PDF файлы:\n(до {max} за раз)\n\n⚠️ Если в названии файла есть номер, бот определит его автоматически.\nЕсли номера нет, бот спросит."
ADD_MANGA_18PLUS = "🔞 Контент 18+?"
ADD_MANGA_CONFIRM = "✅ <b>Информация о манге:</b>\n\n📖 Название: <b>{title}</b>\n🖼 Обложка: {cover}\n📝 Описание: {description}\n🎭 Жанр: {genres}\n📊 Статус: {status}\n💎 Premium: {is_premium}\n🔞 18+: {is_18plus}\n\nСохранить?"
ADD_MANGA_COVER = "🖼 Отправьте обложку:\n(или пропустите)"
ADD_MANGA_DESC = "📝 Напишите описание:\n(или пропустите)"
ADD_MANGA_GENRES = "🎭 Выберите жанры:\n(можно несколько)"
ADD_MANGA_PREMIUM = "💎 Premium контент?"
ADD_MANGA_STATUS = "📊 Статус:"
ADD_MANGA_TITLE = "📝 Введите название манги:"
ADMINS_MENU = "👑 <b>Управление администраторами</b>\n\n👑 President Admin: Вы\n🔑 Главных админов: <b>{head_count}</b>\n🔧 Рабочих админов: <b>{worker_count}</b>"
ADMIN_ADDED = "✅ {name} добавлен в администраторы! ({level})"
ADMIN_NOT_FOUND = "❌ Пользователь с этим ID не найден!"
ADMIN_REMOVED = "✅ Администратор удалён!"
ANIME_ADDED = "✅ Аниме успешно добавлено!"
ANIME_DELETED = "🗑 Аниме удалено!"
BACKUP_FAILED = "❌ Ошибка при создании бэкапа!"
BACKUP_IN_PROGRESS = "⏳ Создаётся бэкап...\n(это может занять время)"
BACKUP_MENU = "🗄️ <b>Управление бэкапами</b>\n\nПоследний бэкап:\n📅 {last_date}\n✅ {last_status}"
BACKUP_SELECT_TYPE = "💾 <b>Выберите тип бэкапа:</b>"
BOT_SETTINGS_MENU = "⚙️ <b>Настройки бота</b>"
BROADCAST_MENU = "📣 <b>Рассылка</b>\n\nКому отправить?"
BROADCAST_PREVIEW = "✅ <b>Предпросмотр сообщения:</b>\n\n{text}\n\n📤 Будет отправлено {count} пользователям"
BROADCAST_SENDING = "📤 Отправка сообщения..."
BROADCAST_WRITE = "📣 Напишите текст сообщения:\n(можно фото, видео или текст)"
BTN_18PLUS_NO = "✅ Нет"
BTN_18PLUS_YES = "🔞 Да, 18+"
BTN_ADD_ANIME = "➕ Добавить аниме"
BTN_ADD_CHAPTER = "📄 Добавить главу"
BTN_ADD_EPISODE = "🎬 Добавить серию"
BTN_ADD_HEAD_ADMIN = "➕ Добавить Главного админа"
BTN_ADD_MANGA = "➕ Добавить мангу"
BTN_ADD_WORKER_ADMIN = "➕ Добавить Рабочего админа"
BTN_ADMIN_ANIME = "🎌 Управление аниме"
BTN_ADMIN_LIST = "📋 Список администраторов"
BTN_ADMIN_MANGA = "📖 Управление мангой"
BTN_ALL_ANIME_LIST = "📋 Всё аниме"
BTN_ALL_MANGA_LIST = "📋 Вся манга"
BTN_ALL_USERS = "📋 Все пользователи"
BTN_BACKUP_CONTENT = "📖 Только манга/аниме"
BTN_BACKUP_FULL = "📦 Полный бэкап (всё)"
BTN_BACKUP_HISTORY = "📋 История бэкапов"
BTN_BACKUP_MANUAL = "💾 Создать бэкап вручную"
BTN_BACKUP_RESTORE = "♻️ Восстановить из бэкапа"
BTN_BACKUP_SETTINGS = "⚙️ Настройки бэкапа"
BTN_BACKUP_SETTINGS_ONLY = "⚙️ Только настройки"
BTN_BACKUP_USERS = "👥 Только пользователи"
BTN_BLOCKED_USERS = "🚫 Заблокированные"
BTN_BLOCK_USER = "🚫 Заблокировать"
BTN_BROADCAST_ALL = "👥 Все пользователи ({count})"
BTN_BROADCAST_EDIT = "✏️ Редактировать"
BTN_BROADCAST_ONE = "👤 Один пользователь"
BTN_BROADCAST_PREMIUM = "💎 Только Premium ({count})"
BTN_BROADCAST_SEND = "📤 Отправить"
BTN_BROADCAST_TODAY = "🆕 Сегодня зарегистрированные ({count})"
BTN_CHANGE_HEAD_ADMIN = "🔄 Сменить Главного админа"
BTN_DELETE_ANIME = "🗑 Удалить аниме"
BTN_DELETE_CHAPTER = "🗑 Удалить главу"
BTN_DELETE_EPISODE = "🗑 Удалить серию"
BTN_DELETE_MANGA = "🗑 Удалить мангу"
BTN_EDIT_CHAPTER = "📝 Редактировать главу"
BTN_EDIT_MANGA = "📝 Редактировать мангу"
BTN_EXPORT_EXCEL = "📥 Скачать Excel"
BTN_GIVE_PREMIUM = "💎 Выдать Premium"
BTN_LOGS_ADMIN = "👑 Действия админов"
BTN_LOGS_ERRORS = "❌ Лог ошибок"
BTN_LOGS_EXPORT = "📥 Экспорт"
BTN_LOGS_PREMIUM = "💎 Действия Premium"
BTN_LOGS_SECURITY = "🚨 События безопасности"
BTN_LOGS_USERS = "👥 Действия пользователей"
BTN_MAKE_ADMIN = "👑 Сделать админом"
BTN_MANUAL_DAYS = "🔢 Указать вручную"
BTN_MESSAGE_USER = "✉️ Отправить сообщение"
BTN_NEW_TODAY = "🆕 Сегодня зарегистрированные"
BTN_POST_LATER = "⏰ Отправить позже"
BTN_POST_NO = "❌ Не отправлять"
BTN_POST_NOW = "✅ Да, отправить сейчас"
BTN_PREMIUM_NO = "❌ Нет, бесплатно"
BTN_PREMIUM_USERS = "💎 Premium пользователи"
BTN_PREMIUM_YES = "✅ Да, premium"
BTN_REMOVE_ADMIN = "🗑 Удалить админа"
BTN_REMOVE_PREMIUM = "❌ Убрать Premium"
BTN_REPLACE = "🔄 Заменить"
BTN_SEARCH_USER = "🔍 Найти пользователя"
BTN_SETTINGS_18PLUS = "🔞 Настройки 18+"
BTN_SETTINGS_CHANNELS = "📢 Настройки каналов"
BTN_SETTINGS_COMMENTS = "💬 Настройки отзывов"
BTN_SETTINGS_GENERAL = "🤖 Общие настройки"
BTN_SETTINGS_LANGUAGE = "🌐 Настройки языка"
BTN_SETTINGS_MAINTENANCE = "🔧 Технические работы"
BTN_SETTINGS_NOTIF = "🔔 Настройки уведомлений"
BTN_SETTINGS_PREMIUM = "💎 Настройки Premium"
BTN_SETTINGS_REFERRAL = "🎁 Настройки рефералов"
BTN_SETTINGS_SEARCH = "🔍 Настройки поиска"
BTN_SETTINGS_SECURITY = "🛡 Настройки безопасности"
BTN_SETTINGS_STATS = "📊 Настройки статистики"
BTN_SKIP = "⏭ Пропустить"
BTN_SKIP_FILE = "⏭ Пропустить"
BTN_STATS_ALL = "📊 Всего"
BTN_STATS_MONTH = "🗓 Этот месяц"
BTN_STATS_TODAY = "📆 Сегодня"
BTN_STATS_WEEK = "📅 Эта неделя"
BTN_UNBLOCK_USER = "✅ Разблокировать"
BTN_WARNED_USERS = "⚠️ Предупреждённые"
BTN_WARN_USER = "⚠️ Выдать предупреждение"
CHANGE_HEAD_CONFIRM = "⚠️ <b>ПОСЛЕДНЕЕ ПРЕДУПРЕЖДЕНИЕ!</b>\n\nНовый Главный админ:\n👤 <b>{name}</b>\n🆔 <code>{user_id}</code>\n\nПодтверждаете?\nЭто действие нельзя отменить!"
CHANGE_HEAD_WARNING = "⚠️ <b>ВНИМАНИЕ!</b>\n\nЭто очень важное действие!\nХотите сменить Главного админа?\n\nВведите Telegram ID нового Главного админа:"
CHAPTERS_CONFIRM = "✅ <b>Все главы подтверждены:</b>\n\n{chapter_list}\n\n📢 Отправить пост в каналы?"
CHAPTERS_SAVED = "✅ <b>{count}</b> глав сохранено!\n\n📖 {manga_title}"
CHAPTER_ASK_NUMBER = "📄 <b>{filename}</b>\n\nКакой это номер главы?\nВведите номер:"
CHAPTER_DELETED = "🗑 Глава удалена!"
CHAPTER_FILES_RECEIVED = "📄 <b>{count}</b> файлов получено!\n\n✅ <b>Определено автоматически:</b>\n{auto_list}\n\n{manual_section}"
CHAPTER_MANUAL_SECTION = "❓ <b>Номер не определён:</b>\n{manual_list}"
CHAPTER_NUMBER_EXISTS = "⚠️ Глава {number} уже существует!\n\nВведите другой номер или пропустите:"
ENTER_PREMIUM_DAYS = "На сколько дней Premium? (введите число):"
EPISODE_DELETED = "🗑 Серия удалена!"
GIVE_PREMIUM_SELECT = "💎 <b>Выдача Premium</b>\n\n👤 {name}\n\nВыберите срок:"
HEAD_ADMIN_CHANGED = "⚠️ <b>Главный админ изменён!</b>\n\nСтарый: {old_name} (<code>{old_id}</code>)\nНовый: {new_name} (<code>{new_id}</code>)\n\n📅 {date}"
HEAD_ADMIN_CHANGE_REQUEST = "⚠️ <b>Запрос на смену Главного админа!</b>\n\n👤 {requester} хочет сменить Главного админа.\n\nНовый админ: {new_name} (<code>{new_id}</code>)\n\nПодтверждаете?"
LOGS_MENU = "📋 <b>Системные логи</b>"
MAINTENANCE_OFF = "✅ Технические работы выключены!"
MAINTENANCE_ON = "🔧 <b>Технические работы включены!</b>\n\nОтправить уведомление пользователям?"
MAINTENANCE_USER_MSG = "🔧 <b>Ведутся технические работы</b>\n\nБот временно не работает.\nСкоро снова заработает!"
MANGA_ADDED = "✅ Манга успешно добавлена!\n\n📖 <b>{title}</b>\n📄 Глав: 0"
MANGA_DELETED = "🗑 Манга удалена!"
PREMIUM_GIVEN = "✅ {name} получил Premium на {days} дней!"
PREMIUM_REMOVED = "✅ У {name} убран Premium!"
PROFILE_SETTINGS = "⚙️ <b>Настройки</b>"
RESTORE_CONFIRM = "⚠️ <b>Внимание!</b>\n\nВосстановление из бэкапа удалит текущие данные!\nВы уверены?"
RESTORE_FAILED = "❌ Ошибка при восстановлении!"
RESTORE_SUCCESS = "✅ Данные восстановлены из бэкапа!"
SEARCH_USER_PROMPT = "🔍 Введите ID, username или имя пользователя:"
SELECT_MANGA_FOR_CHAPTER = "📄 <b>Добавление главы</b>\n\nК какой манге добавить главу?"
STATS_PERIOD = "📊 <b>Статистика</b>\n\nВыберите период:"
STATS_REPORT = "📊 <b>Статистика — {period}</b>\n\n👥 <b>Пользователи:</b>\n🆕 Новых: +<b>{new_users}</b>\n👥 Всего: <b>{total_users}</b>\n🚫 Заблокировано: <b>{blocked}</b>\n💎 Premium: <b>{premium}</b>\n\n📖 <b>Контент:</b>\n👁 Прочтений: <b>{reads}</b>\n🎬 Просмотров: <b>{watches}</b>\n❤️ Лайков: <b>{likes}</b>\n💬 Отзывов: <b>{comments}</b>\n⭐ Оценок: <b>{ratings}</b>\n\n💰 <b>Доход:</b>\n⭐ Stars: <b>{stars}</b> ⭐\n💳 Click: <b>{click}</b> сум\n💳 Payme: <b>{payme}</b> сум\n💰 Всего: ~<b>{total_income}</b> сум"
USERS_MENU = "👥 <b>Управление пользователями</b>\n\nВсего: <b>{total}</b>\nPremium: <b>{premium}</b>\nЗаблокировано: <b>{blocked}</b>"
USER_BLOCKED = "🚫 Пользователь заблокирован!"
USER_DETAIL = "👤 <b>Информация о пользователе</b>\n\n👤 Имя: <b>{name}</b>\n🆔 ID: <code>{user_id}</code>\n📱 Username: {username}\n📅 Регистрация: <b>{created}</b>\n🌐 Язык: {language}\n💎 Premium: {premium}\n⚠️ Предупреждения: <b>{warns}/{max_warns}</b>\n🚫 Заблокирован: {blocked}\n\n📊 <b>Статистика:</b>\n📖 Прочитано: {manga_count} манги\n🎌 Просмотрено: {anime_count} аниме\n💬 Отзывы: {comments}"
USER_NOT_FOUND = "❌ Пользователь не найден!"
USER_UNBLOCKED = "✅ Пользователь разблокирован!"
USER_WARNED = "⚠️ Пользователю выдано предупреждение! ({warns}/{max})"
