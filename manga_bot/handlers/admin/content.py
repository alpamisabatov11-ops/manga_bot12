"""
content.py — Manga/Anime/Bob/Seriya qo'shish-o'chirish (admin)
Eng murakkab qism: fayl nomidan raqam aniqlash, ko'p fayl qabul qilish
"""

import logging
from datetime import datetime, timedelta
from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.filters import StateFilter

from database import MangaDB, ChapterDB, AnimeDB, EpisodeDB, AdminDB
from keyboards.inline_kb import (
    get_content_manage_keyboard, get_manga_manage_keyboard, get_anime_manage_keyboard,
    get_genres_keyboard, get_status_keyboard, get_chapter_confirm_keyboard,
    get_confirm_keyboard
)
from keyboards.main_kb import get_cancel_keyboard, get_skip_cancel_keyboard, get_admin_main_keyboard
from utils.file_parser import parse_files_batch, assign_numbers_sequentially, extract_number_from_filename
from utils.channel_post import send_manga_chapter_post, send_anime_episode_post
from config import config, ContentStatus, GENRES

logger = logging.getLogger(__name__)
router = Router(name="admin_content")


# ==============================
# KONTENT BOSHQARUVI MENYU
# ==============================

@router.callback_query(F.data == "admin:content")
async def content_menu(callback: CallbackQuery, t, lang: str, is_admin: bool):
    if not is_admin:
        await callback.answer(t.ERROR_PERMISSION_DENIED, show_alert=True)
        return
    kb = get_content_manage_keyboard(lang)
    await callback.message.edit_text("📚 Kontent boshqaruvi" if lang == "uz" else "📚 Управление контентом", reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data == "admin:manga")
async def manga_manage_menu(callback: CallbackQuery, t, lang: str, is_admin: bool):
    if not is_admin:
        await callback.answer(t.ERROR_PERMISSION_DENIED, show_alert=True)
        return
    kb = get_manga_manage_keyboard(lang)
    await callback.message.edit_text("📖 Manga boshqaruvi" if lang == "uz" else "📖 Управление мангой", reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data == "admin:anime")
async def anime_manage_menu(callback: CallbackQuery, t, lang: str, is_admin: bool):
    if not is_admin:
        await callback.answer(t.ERROR_PERMISSION_DENIED, show_alert=True)
        return
    kb = get_anime_manage_keyboard(lang)
    await callback.message.edit_text("🎌 Anime boshqaruvi" if lang == "uz" else "🎌 Управление аниме", reply_markup=kb)
    await callback.answer()


# ==============================
# MANGA TAHRIRLASH / O'CHIRISH (ro'yxat orqali)
# ==============================

@router.callback_query(F.data == "admin:manga:edit")
async def manga_edit_redirect(callback: CallbackQuery, t, lang: str, is_admin: bool):
    """Tahrirlash uchun avval ro'yxatdan mangani tanlash"""
    if not is_admin:
        await callback.answer(t.ERROR_PERMISSION_DENIED, show_alert=True)
        return
    await _show_manga_admin_list(callback, t, lang)
    await callback.answer()


@router.callback_query(F.data == "admin:manga:delete")
async def manga_delete_redirect(callback: CallbackQuery, t, lang: str, is_admin: bool):
    """O'chirish uchun ro'yxatdan tanlash"""
    if not is_admin:
        await callback.answer(t.ERROR_PERMISSION_DENIED, show_alert=True)
        return
    await _show_manga_admin_list(callback, t, lang)
    await callback.answer()


# ==============================
# ANIME RO'YXATI / TAHRIRLASH / O'CHIRISH
# ==============================

@router.callback_query(F.data == "admin:anime:list:1")
async def admin_anime_list(callback: CallbackQuery, t, lang: str, is_admin: bool):
    if not is_admin:
        await callback.answer(t.ERROR_PERMISSION_DENIED, show_alert=True)
        return
    await _show_anime_admin_list(callback, t, lang)
    await callback.answer()


async def _show_anime_admin_list(callback: CallbackQuery, t, lang: str):
    animes, total = await AnimeDB.get_list(page=1)

    from keyboards.inline_kb import InlineKeyboardBuilder, InlineKeyboardButton
    builder = InlineKeyboardBuilder()
    for a in animes:
        builder.row(InlineKeyboardButton(
            text=f"🎌 {a.title} ({a.episodes_count} seriya)",
            callback_data=f"admin:anime:detail:{a.id}"
        ))
    builder.row(InlineKeyboardButton(text="🔙", callback_data="admin:anime"))

    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer(f"📋 Jami: {total} ta anime", reply_markup=builder.as_markup())


@router.callback_query(F.data.startswith("admin:anime:detail:"))
async def admin_anime_detail(callback: CallbackQuery, t, lang: str):
    anime_id = int(callback.data.split(":")[3])
    anime = await AnimeDB.get(anime_id)
    if not anime:
        await callback.answer(t.ERROR_NOT_FOUND, show_alert=True)
        return

    from keyboards.inline_kb import InlineKeyboardBuilder, InlineKeyboardButton
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(
        text="🗑 O'chirish" if lang == "uz" else "🗑 Удалить",
        callback_data=f"admin:anime:delete_confirm:{anime_id}"
    ))
    builder.row(InlineKeyboardButton(text="🔙", callback_data="admin:anime:list:1"))

    text = f"🎌 <b>{anime.title}</b>\n🎬 {anime.episodes_count} seriya\n⭐ {anime.rating}/5"
    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer(text, reply_markup=builder.as_markup(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data.startswith("admin:anime:delete_confirm:"))
async def admin_anime_delete_confirm(callback: CallbackQuery, t):
    anime_id = int(callback.data.split(":")[3])
    kb = get_confirm_keyboard(f"admin:anime:delete_do:{anime_id}", f"admin:anime:detail:{anime_id}")
    await callback.message.edit_text("⚠️ Animeni butunlay o'chirishni tasdiqlaysizmi? Barcha seriyalar ham o'chadi!", reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data.startswith("admin:anime:delete_do:"))
async def admin_anime_delete_do(callback: CallbackQuery, t):
    anime_id = int(callback.data.split(":")[3])
    await AnimeDB.delete(anime_id)
    await callback.message.edit_text(t.ANIME_DELETED)
    await callback.answer()


@router.callback_query(F.data == "admin:anime:edit")
async def anime_edit_redirect(callback: CallbackQuery, t, lang: str, is_admin: bool):
    if not is_admin:
        await callback.answer(t.ERROR_PERMISSION_DENIED, show_alert=True)
        return
    await _show_anime_admin_list(callback, t, lang)
    await callback.answer()


@router.callback_query(F.data == "admin:anime:delete")
async def anime_delete_redirect(callback: CallbackQuery, t, lang: str, is_admin: bool):
    if not is_admin:
        await callback.answer(t.ERROR_PERMISSION_DENIED, show_alert=True)
        return
    await _show_anime_admin_list(callback, t, lang)
    await callback.answer()


# ==============================
# SERIYA QO'SHISH (anime uchun, bob qo'shishga o'xshash)
# ==============================

@router.callback_query(F.data == "admin:episode:add")
async def add_episode_select_anime(callback: CallbackQuery, t, lang: str, is_admin: bool, state: FSMContext):
    if not is_admin:
        await callback.answer(t.ERROR_PERMISSION_DENIED, show_alert=True)
        return

    animes, total = await AnimeDB.get_list(page=1)
    if not animes:
        await callback.answer("❌ Hech qanday anime yo'q!", show_alert=True)
        return

    from keyboards.inline_kb import InlineKeyboardBuilder, InlineKeyboardButton
    builder = InlineKeyboardBuilder()
    for a in animes:
        builder.row(InlineKeyboardButton(text=f"🎌 {a.title}", callback_data=f"admin:episode:select_anime:{a.id}"))
    builder.row(InlineKeyboardButton(text="🔙", callback_data="admin:anime"))

    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer(
        "🎬 Qaysi animega seriya qo'shmoqchisiz?" if lang == "uz" else "🎬 К какому аниме добавить серию?",
        reply_markup=builder.as_markup()
    )
    await callback.answer()


@router.callback_query(F.data.startswith("admin:episode:select_anime:"))
async def add_episode_files_prompt(callback: CallbackQuery, t, state: FSMContext):
    anime_id = int(callback.data.split(":")[3])
    anime = await AnimeDB.get(anime_id)
    if not anime:
        await callback.answer(t.ERROR_NOT_FOUND, show_alert=True)
        return

    await state.set_state("admin:add_episode:files")
    await state.update_data(episode_anime_id=anime_id, episode_files=[])

    text = f"🎬 <b>{anime.title}</b> — Seriya qo'shish\n\nVideo fayllarni yuboring:\n(bir vaqtda {config.max_files_upload} tagacha)\n\n⚠️ Fayl nomida raqam bo'lsa bot o'zi aniqlaydi."
    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer(text, reply_markup=get_cancel_keyboard(), parse_mode="HTML")
    await callback.answer()


@router.message(StateFilter("admin:add_episode:files"), F.text.in_(["❌ Bekor qilish", "❌ Отмена"]))
async def add_episode_cancel(message: Message, t, lang: str, state: FSMContext):
    await state.clear()
    await message.answer(t.MAIN_MENU, reply_markup=get_admin_main_keyboard(lang))


@router.message(StateFilter("admin:add_episode:files"), F.video)
async def collect_episode_file(message: Message, t, state: FSMContext):
    data = await state.get_data()
    files = data.get("episode_files", [])

    if len(files) >= config.max_files_upload:
        await message.answer(f"⚠️ Maksimal {config.max_files_upload} ta fayl!")
        return

    files.append({
        "filename": message.video.file_name or f"video_{len(files)+1}.mp4",
        "file_id": message.video.file_id,
        "file_size": message.video.file_size,
    })
    await state.update_data(episode_files=files)

    from aiogram.utils.keyboard import ReplyKeyboardBuilder
    from aiogram.types import KeyboardButton

    builder = ReplyKeyboardBuilder()
    builder.row(KeyboardButton(text="✅ Tugatish"))
    builder.row(KeyboardButton(text="❌ Bekor qilish"))

    await message.answer(
        f"🎬 {len(files)} ta fayl qabul qilindi.\n\nDavom ettiring yoki \"✅ Tugatish\" bosing.",
        reply_markup=builder.as_markup(resize_keyboard=True)
    )


@router.message(StateFilter("admin:add_episode:files"), F.text.in_(["✅ Tugatish", "✅ Готово"]))
async def finish_episode_upload(message: Message, db_user, t, lang: str, state: FSMContext, bot: Bot, admin_level: str):
    data = await state.get_data()
    files = data.get("episode_files", [])
    anime_id = data.get("episode_anime_id")

    if not files:
        await message.answer("❌ Hech qanday fayl yuklanmadi!")
        return

    anime = await AnimeDB.get(anime_id)
    if not anime:
        await state.clear()
        await message.answer(t.ERROR_NOT_FOUND, reply_markup=get_admin_main_keyboard(lang))
        return

    parsed = parse_files_batch(files)
    auto_files = parsed["auto"]
    manual_files = parsed["manual"]

    # Avtomatik raqamlarni saqlash, conflikt bo'lmasa
    saved_episodes = []
    for f in auto_files:
        exists = await EpisodeDB.number_exists(anime_id, f["number"])
        if not exists:
            episode = await EpisodeDB.create(
                anime_id=anime_id, number=f["number"], file_id=f["file_id"],
                file_size=f.get("file_size"), added_by=db_user.id,
            )
            saved_episodes.append(episode)

    # Raqamsiz fayllar uchun ketma-ket raqam (oxirgi raqamdan keyin)
    if manual_files:
        max_num = await EpisodeDB.get_max_number(anime_id)
        for i, f in enumerate(manual_files):
            number = max_num + i + 1
            episode = await EpisodeDB.create(
                anime_id=anime_id, number=number, file_id=f["file_id"],
                file_size=f.get("file_size"), added_by=db_user.id,
            )
            saved_episodes.append(episode)

    await state.clear()
    await AdminDB.log_action(
        admin_id=db_user.id, admin_level=admin_level, action="add_episodes",
        details=f"{anime.title}: {len(saved_episodes)} seriya", target_id=anime_id,
    )

    text = f"✅ {len(saved_episodes)} ta seriya saqlandi!\n\n🎌 {anime.title}"
    await message.answer(text, reply_markup=get_admin_main_keyboard(lang))

    # Kanal post
    if saved_episodes:
        latest = max(saved_episodes, key=lambda e: e.number)
        await send_anime_episode_post(bot, anime, latest, lang)


# ==============================
# MANGA QO'SHISH
# ==============================

@router.callback_query(F.data == "admin:manga:add")
async def add_manga_start(callback: CallbackQuery, t, is_admin: bool, state: FSMContext):
    if not is_admin:
        await callback.answer(t.ERROR_PERMISSION_DENIED, show_alert=True)
        return

    await state.set_state("admin:add_manga:title")
    await state.update_data(content_kind="manga")
    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer(t.ADD_MANGA_TITLE, reply_markup=get_cancel_keyboard())
    await callback.answer()


@router.callback_query(F.data == "admin:anime:add")
async def add_anime_start(callback: CallbackQuery, t, is_admin: bool, state: FSMContext):
    if not is_admin:
        await callback.answer(t.ERROR_PERMISSION_DENIED, show_alert=True)
        return

    await state.set_state("admin:add_manga:title")
    await state.update_data(content_kind="anime")
    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer(t.ADD_MANGA_TITLE, reply_markup=get_cancel_keyboard())
    await callback.answer()


@router.message(StateFilter("admin:add_manga:title"), F.text.in_(["❌ Bekor qilish", "❌ Отмена"]))
async def add_content_cancel(message: Message, t, lang: str, is_admin: bool, state: FSMContext):
    await state.clear()
    await message.answer(t.MAIN_MENU, reply_markup=get_admin_main_keyboard(lang))


@router.message(StateFilter("admin:add_manga:title"))
async def add_content_title(message: Message, t, state: FSMContext):
    await state.update_data(title=message.text.strip())
    await state.set_state("admin:add_manga:cover")
    await message.answer(t.ADD_MANGA_COVER, reply_markup=get_skip_cancel_keyboard())


@router.message(StateFilter("admin:add_manga:cover"), F.text.in_(["⏭ O'tkazib yuborish", "⏭ Пропустить"]))
async def add_content_cover_skip(message: Message, t, state: FSMContext):
    await state.update_data(cover_file_id=None)
    await state.set_state("admin:add_manga:desc")
    await message.answer(t.ADD_MANGA_DESC, reply_markup=get_skip_cancel_keyboard())


@router.message(StateFilter("admin:add_manga:cover"), F.text.in_(["❌ Bekor qilish", "❌ Отмена"]))
async def add_content_cover_cancel(message: Message, t, lang: str, state: FSMContext):
    await state.clear()
    await message.answer(t.MAIN_MENU, reply_markup=get_admin_main_keyboard(lang))


@router.message(StateFilter("admin:add_manga:cover"), F.photo)
async def add_content_cover(message: Message, t, state: FSMContext):
    cover_file_id = message.photo[-1].file_id
    await state.update_data(cover_file_id=cover_file_id)
    await state.set_state("admin:add_manga:desc")
    await message.answer(t.ADD_MANGA_DESC, reply_markup=get_skip_cancel_keyboard())


@router.message(StateFilter("admin:add_manga:desc"), F.text.in_(["⏭ O'tkazib yuborish", "⏭ Пропустить"]))
async def add_content_desc_skip(message: Message, t, state: FSMContext):
    await state.update_data(description=None)
    await state.set_state("admin:add_manga:genres")
    await state.update_data(selected_genres=[])
    kb = get_genres_keyboard([])
    await message.answer(t.ADD_MANGA_GENRES, reply_markup=kb)


@router.message(StateFilter("admin:add_manga:desc"), F.text.in_(["❌ Bekor qilish", "❌ Отмена"]))
async def add_content_desc_cancel(message: Message, t, lang: str, state: FSMContext):
    await state.clear()
    await message.answer(t.MAIN_MENU, reply_markup=get_admin_main_keyboard(lang))


@router.message(StateFilter("admin:add_manga:desc"))
async def add_content_desc(message: Message, t, state: FSMContext):
    await state.update_data(description=message.text.strip())
    await state.set_state("admin:add_manga:genres")
    await state.update_data(selected_genres=[])
    kb = get_genres_keyboard([])
    await message.answer(t.ADD_MANGA_GENRES, reply_markup=kb)


@router.callback_query(F.data.startswith("genre:toggle:"), StateFilter("admin:add_manga:genres"))
async def toggle_genre(callback: CallbackQuery, state: FSMContext):
    genre = callback.data.split("genre:toggle:")[1]
    data = await state.get_data()
    selected = data.get("selected_genres", [])

    if genre in selected:
        selected.remove(genre)
    else:
        selected.append(genre)

    await state.update_data(selected_genres=selected)
    kb = get_genres_keyboard(selected)
    try:
        await callback.message.edit_reply_markup(reply_markup=kb)
    except Exception:
        pass
    await callback.answer()


@router.callback_query(F.data == "genre:confirm", StateFilter("admin:add_manga:genres"))
async def confirm_genres(callback: CallbackQuery, t, state: FSMContext):
    await state.set_state("admin:add_manga:status")
    kb = get_status_keyboard()
    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer(t.ADD_MANGA_STATUS, reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data.startswith("status:"), StateFilter("admin:add_manga:status"))
async def select_status(callback: CallbackQuery, t, state: FSMContext):
    status = callback.data.split(":")[1]
    await state.update_data(status=status)
    await state.set_state("admin:add_manga:premium")

    from keyboards.inline_kb import InlineKeyboardBuilder, InlineKeyboardButton
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text=t.BTN_PREMIUM_YES, callback_data="premium_select:yes"),
        InlineKeyboardButton(text=t.BTN_PREMIUM_NO, callback_data="premium_select:no"),
    )

    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer(t.ADD_MANGA_PREMIUM, reply_markup=builder.as_markup())
    await callback.answer()


@router.callback_query(F.data.startswith("premium_select:"), StateFilter("admin:add_manga:premium"))
async def select_premium(callback: CallbackQuery, t, state: FSMContext):
    is_premium = callback.data.split(":")[1] == "yes"
    await state.update_data(is_premium=is_premium)
    await state.set_state("admin:add_manga:18plus")

    from keyboards.inline_kb import InlineKeyboardBuilder, InlineKeyboardButton
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text=t.BTN_18PLUS_YES, callback_data="18plus_select:yes"),
        InlineKeyboardButton(text=t.BTN_18PLUS_NO, callback_data="18plus_select:no"),
    )

    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer(t.ADD_MANGA_18PLUS, reply_markup=builder.as_markup())
    await callback.answer()


@router.callback_query(F.data.startswith("18plus_select:"), StateFilter("admin:add_manga:18plus"))
async def select_18plus(callback: CallbackQuery, t, state: FSMContext):
    is_18plus = callback.data.split(":")[1] == "yes"
    await state.update_data(is_18plus=is_18plus)
    await state.set_state("admin:add_manga:confirm")

    data = await state.get_data()
    genres_str = ", ".join(data.get("selected_genres", [])) or "—"

    text = t.ADD_MANGA_CONFIRM.format(
        title=data.get("title"),
        cover="✅" if data.get("cover_file_id") else "❌",
        description=data.get("description") or "—",
        genres=genres_str,
        status=data.get("status"),
        is_premium="✅" if data.get("is_premium") else "❌",
        is_18plus="✅" if is_18plus else "❌",
    )

    kb = get_confirm_keyboard("admin:content:save", "admin:content:cancel")
    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer(text, reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data == "admin:content:cancel")
async def add_content_cancel_callback(callback: CallbackQuery, t, lang: str, state: FSMContext):
    await state.clear()
    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer(t.MAIN_MENU, reply_markup=get_admin_main_keyboard(lang))
    await callback.answer()


@router.callback_query(F.data == "admin:content:save", StateFilter("admin:add_manga:confirm"))
async def save_content(callback: CallbackQuery, db_user, t, lang: str, state: FSMContext, admin_level: str):
    data = await state.get_data()
    kind = data.get("content_kind", "manga")
    genres_str = ",".join(data.get("selected_genres", []))

    if kind == "manga":
        item = await MangaDB.create(
            title=data.get("title"),
            description=data.get("description"),
            cover_file_id=data.get("cover_file_id"),
            genres=genres_str,
            status=data.get("status", ContentStatus.ONGOING),
            is_premium=data.get("is_premium", False),
            is_18plus=data.get("is_18plus", False),
            added_by=db_user.id,
        )
        text = t.MANGA_ADDED.format(title=item.title)
    else:
        item = await AnimeDB.create(
            title=data.get("title"),
            description=data.get("description"),
            cover_file_id=data.get("cover_file_id"),
            genres=genres_str,
            status=data.get("status", ContentStatus.ONGOING),
            is_premium=data.get("is_premium", False),
            is_18plus=data.get("is_18plus", False),
            added_by=db_user.id,
        )
        text = t.ANIME_ADDED

    await AdminDB.log_action(
        admin_id=db_user.id,
        admin_level=admin_level,
        action=f"add_{kind}",
        details=item.title,
        target_id=item.id,
    )

    await state.clear()
    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer(text, reply_markup=get_admin_main_keyboard(lang))
    await callback.answer()


# ==============================
# BOB QO'SHISH (eng murakkab qism)
# ==============================

@router.callback_query(F.data == "admin:chapter:add")
async def add_chapter_select_manga(callback: CallbackQuery, t, is_admin: bool, state: FSMContext):
    if not is_admin:
        await callback.answer(t.ERROR_PERMISSION_DENIED, show_alert=True)
        return

    mangas, total = await MangaDB.get_all_for_admin(page=1)
    if not mangas:
        await callback.answer("❌ Hech qanday manga yo'q!", show_alert=True)
        return

    from keyboards.inline_kb import InlineKeyboardBuilder, InlineKeyboardButton
    builder = InlineKeyboardBuilder()
    for m in mangas:
        builder.row(InlineKeyboardButton(text=f"📖 {m.title}", callback_data=f"admin:chapter:select_manga:{m.id}"))
    builder.row(InlineKeyboardButton(text="🔙", callback_data="admin:manga"))

    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer(t.SELECT_MANGA_FOR_CHAPTER, reply_markup=builder.as_markup())
    await callback.answer()


@router.callback_query(F.data.startswith("admin:chapter:select_manga:"))
async def add_chapter_files_prompt(callback: CallbackQuery, t, state: FSMContext):
    manga_id = int(callback.data.split(":")[3])
    manga = await MangaDB.get(manga_id)
    if not manga:
        await callback.answer(t.ERROR_NOT_FOUND, show_alert=True)
        return

    await state.set_state("admin:add_chapter:files")
    await state.update_data(chapter_manga_id=manga_id, chapter_files=[])

    text = t.ADD_CHAPTER_FILES.format(title=manga.title, max=config.max_files_upload)
    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer(text, reply_markup=get_cancel_keyboard())
    await callback.answer()


@router.message(StateFilter("admin:add_chapter:files"), F.text.in_(["❌ Bekor qilish", "❌ Отмена"]))
async def add_chapter_cancel(message: Message, t, lang: str, state: FSMContext):
    await state.clear()
    await message.answer(t.MAIN_MENU, reply_markup=get_admin_main_keyboard(lang))


@router.message(StateFilter("admin:add_chapter:files"), F.document)
async def collect_chapter_file(message: Message, t, state: FSMContext):
    """Har bir kelgan faylni to'playmiz. Telegram albatta har birini alohida yuboradi."""
    data = await state.get_data()
    files = data.get("chapter_files", [])

    if len(files) >= config.max_files_upload:
        await message.answer(f"⚠️ Maksimal {config.max_files_upload} ta fayl! Qolganlarini \"✅ Tugatish\" bosib saqlang.")
        return

    files.append({
        "filename": message.document.file_name or "unknown.pdf",
        "file_id": message.document.file_id,
        "file_size": message.document.file_size,
    })

    await state.update_data(chapter_files=files)

    from aiogram.utils.keyboard import ReplyKeyboardBuilder
    from aiogram.types import KeyboardButton

    builder = ReplyKeyboardBuilder()
    builder.row(KeyboardButton(text="✅ Tugatish"))
    builder.row(KeyboardButton(text="❌ Bekor qilish"))

    count_text = f"📄 {len(files)} ta fayl qabul qilindi.\n\nDavom ettiring yoki \"✅ Tugatish\" bosing."
    await message.answer(count_text, reply_markup=builder.as_markup(resize_keyboard=True))


@router.message(StateFilter("admin:add_chapter:files"), F.text.in_(["✅ Tugatish", "✅ Готово"]))
async def finish_chapter_upload(message: Message, t, state: FSMContext):
    data = await state.get_data()
    files = data.get("chapter_files", [])
    manga_id = data.get("chapter_manga_id")

    if not files:
        await message.answer("❌ Hech qanday fayl yuklanmadi!")
        return

    parsed = parse_files_batch(files)
    auto_files = parsed["auto"]
    manual_files = parsed["manual"]

    # Mavjud bob raqamlarini tekshirish
    confirmed_chapters = []
    conflicts = []
    for f in auto_files:
        exists = await ChapterDB.number_exists(manga_id, f["number"])
        if exists:
            conflicts.append(f)
        else:
            confirmed_chapters.append(f)

    await state.update_data(
        confirmed_chapters=confirmed_chapters,
        manual_files=manual_files,
        conflicts=conflicts,
        manual_index=0,
    )

    if manual_files:
        # Birinchi manual faylni so'rash
        await state.set_state("admin:add_chapter:manual_number")
        first = manual_files[0]
        text = t.CHAPTER_ASK_NUMBER.format(filename=first["filename"])
        await message.answer(text, reply_markup=get_cancel_keyboard())
        return

    if conflicts:
        await state.set_state("admin:add_chapter:conflict")
        first = conflicts[0]
        await state.update_data(conflict_index=0)
        text = t.CHAPTER_NUMBER_EXISTS.format(number=first["number"])
        await message.answer(text, reply_markup=get_cancel_keyboard())
        return

    # Hammasi avtomatik aniqlandi va konflikt yo'q — tasdiqlashga o'tish
    await show_chapters_confirmation(message, state, t)


@router.message(StateFilter("admin:add_chapter:manual_number"), F.text.in_(["❌ Bekor qilish", "❌ Отмена"]))
async def manual_number_cancel(message: Message, t, lang: str, state: FSMContext):
    await state.clear()
    await message.answer(t.MAIN_MENU, reply_markup=get_admin_main_keyboard(lang))


@router.message(StateFilter("admin:add_chapter:manual_number"))
async def manual_number_received(message: Message, t, state: FSMContext):
    if not message.text.isdigit():
        await message.answer("❌ Faqat son kiriting!")
        return

    number = int(message.text)
    data = await state.get_data()
    manual_files = data.get("manual_files", [])
    manual_index = data.get("manual_index", 0)
    confirmed_chapters = data.get("confirmed_chapters", [])
    manga_id = data.get("chapter_manga_id")

    exists = await ChapterDB.number_exists(manga_id, number)
    if exists:
        await message.answer(t.CHAPTER_NUMBER_EXISTS.format(number=number))
        return

    current_file = manual_files[manual_index]
    confirmed_chapters.append({**current_file, "number": number})

    manual_index += 1
    await state.update_data(confirmed_chapters=confirmed_chapters, manual_index=manual_index)

    if manual_index < len(manual_files):
        next_file = manual_files[manual_index]
        text = t.CHAPTER_ASK_NUMBER.format(filename=next_file["filename"])
        await message.answer(text)
        return

    # Manual fayllar tugadi, conflictlarni tekshirish
    conflicts = data.get("conflicts", [])
    if conflicts:
        await state.set_state("admin:add_chapter:conflict")
        await state.update_data(conflict_index=0)
        first = conflicts[0]
        text = t.CHAPTER_NUMBER_EXISTS.format(number=first["number"])
        await message.answer(text)
        return

    await show_chapters_confirmation(message, state, t)


@router.message(StateFilter("admin:add_chapter:conflict"))
async def conflict_number_received(message: Message, t, state: FSMContext):
    if not message.text.isdigit():
        await message.answer("❌ Faqat son kiriting!")
        return

    number = int(message.text)
    data = await state.get_data()
    conflicts = data.get("conflicts", [])
    conflict_index = data.get("conflict_index", 0)
    confirmed_chapters = data.get("confirmed_chapters", [])
    manga_id = data.get("chapter_manga_id")

    exists = await ChapterDB.number_exists(manga_id, number)
    if exists:
        await message.answer(t.CHAPTER_NUMBER_EXISTS.format(number=number))
        return

    current_file = conflicts[conflict_index]
    confirmed_chapters.append({**current_file, "number": number})

    conflict_index += 1
    await state.update_data(confirmed_chapters=confirmed_chapters, conflict_index=conflict_index)

    if conflict_index < len(conflicts):
        next_conflict = conflicts[conflict_index]
        text = t.CHAPTER_NUMBER_EXISTS.format(number=next_conflict["number"])
        await message.answer(text)
        return

    await show_chapters_confirmation(message, state, t)


async def show_chapters_confirmation(message: Message, state: FSMContext, t):
    data = await state.get_data()
    confirmed = data.get("confirmed_chapters", [])
    confirmed.sort(key=lambda x: x["number"])

    chapter_list = "\n".join([f"📄 {c['number']}-bob ✅" for c in confirmed])

    text = t.CHAPTERS_CONFIRM.format(chapter_list=chapter_list)
    kb = get_chapter_confirm_keyboard()
    await state.set_state("admin:add_chapter:final_confirm")

    from aiogram.types import ReplyKeyboardRemove
    await message.answer(text, reply_markup=ReplyKeyboardRemove())
    await message.answer("👇", reply_markup=kb)


@router.callback_query(F.data == "admin:chapter:cancel")
async def chapter_final_cancel(callback: CallbackQuery, t, lang: str, state: FSMContext):
    await state.clear()
    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer(t.MAIN_MENU, reply_markup=get_admin_main_keyboard(lang))
    await callback.answer()


@router.callback_query(F.data.startswith("chapter:post:"), StateFilter("admin:add_chapter:final_confirm"))
async def finalize_chapters(callback: CallbackQuery, db_user, t, lang: str, state: FSMContext, bot: Bot, admin_level: str):
    post_choice = callback.data.split(":")[2]  # now, no

    data = await state.get_data()
    confirmed = data.get("confirmed_chapters", [])
    manga_id = data.get("chapter_manga_id")

    manga = await MangaDB.get(manga_id)
    if not manga:
        await callback.answer(t.ERROR_NOT_FOUND, show_alert=True)
        await state.clear()
        return

    saved_chapters = []
    for c in confirmed:
        chapter = await ChapterDB.create(
            manga_id=manga_id,
            number=c["number"],
            file_id=c["file_id"],
            file_size=c.get("file_size"),
            added_by=db_user.id,
        )
        saved_chapters.append(chapter)

    await AdminDB.log_action(
        admin_id=db_user.id,
        admin_level=admin_level,
        action="add_chapters",
        details=f"{manga.title}: {len(saved_chapters)} bob",
        target_id=manga_id,
    )

    await state.clear()

    text = t.CHAPTERS_SAVED.format(count=len(saved_chapters), manga_title=manga.title)
    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer(text, reply_markup=get_admin_main_keyboard(lang))
    await callback.answer()

    # Kanal postlarini yuborish (eng yangi bob uchun, oxirgisi)
    if post_choice == "now" and saved_chapters:
        latest_chapter = max(saved_chapters, key=lambda c: c.number)
        await send_manga_chapter_post(bot, manga, latest_chapter, lang)


# ==============================
# BOB/MANGA O'CHIRISH
# ==============================

@router.callback_query(F.data.startswith("admin:chapter:delete:"))
async def admin_delete_chapter_confirm(callback: CallbackQuery, t, is_admin: bool):
    if not is_admin:
        await callback.answer(t.ERROR_PERMISSION_DENIED, show_alert=True)
        return

    chapter_id = int(callback.data.split(":")[3])
    kb = get_confirm_keyboard(f"admin:chapter:delete_confirm:{chapter_id}", "noop")
    await callback.message.answer("⚠️ Ushbu bobni o'chirishni tasdiqlaysizmi?", reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data.startswith("admin:chapter:delete_confirm:"))
async def admin_delete_chapter_do(callback: CallbackQuery, t):
    chapter_id = int(callback.data.split(":")[3])
    await ChapterDB.delete(chapter_id)
    await callback.message.edit_text(t.CHAPTER_DELETED)
    await callback.answer()


@router.callback_query(F.data.startswith("admin:episode:delete:"))
async def admin_delete_episode_confirm(callback: CallbackQuery, t, is_admin: bool):
    if not is_admin:
        await callback.answer(t.ERROR_PERMISSION_DENIED, show_alert=True)
        return

    episode_id = int(callback.data.split(":")[3])
    kb = get_confirm_keyboard(f"admin:episode:delete_confirm:{episode_id}", "noop")
    await callback.message.answer("⚠️ Ushbu seriyani o'chirishni tasdiqlaysizmi?", reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data.startswith("admin:episode:delete_confirm:"))
async def admin_delete_episode_do(callback: CallbackQuery, t):
    episode_id = int(callback.data.split(":")[3])
    await EpisodeDB.delete(episode_id)
    await callback.message.edit_text(t.EPISODE_DELETED)
    await callback.answer()


@router.callback_query(F.data == "admin:manga:list:1")
async def admin_manga_list(callback: CallbackQuery, t, lang: str, is_admin: bool):
    if not is_admin:
        await callback.answer(t.ERROR_PERMISSION_DENIED, show_alert=True)
        return
    await _show_manga_admin_list(callback, t, lang)
    await callback.answer()


async def _show_manga_admin_list(callback: CallbackQuery, t, lang: str):
    mangas, total = await MangaDB.get_all_for_admin(page=1)

    from keyboards.inline_kb import InlineKeyboardBuilder, InlineKeyboardButton
    builder = InlineKeyboardBuilder()
    for m in mangas:
        builder.row(InlineKeyboardButton(
            text=f"📖 {m.title} ({m.chapters_count} bob)",
            callback_data=f"admin:manga:detail:{m.id}"
        ))
    builder.row(InlineKeyboardButton(text="🔙", callback_data="admin:manga"))

    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer(f"📋 Jami: {total} ta manga", reply_markup=builder.as_markup())


@router.callback_query(F.data.startswith("admin:manga:detail:"))
async def admin_manga_detail(callback: CallbackQuery, t, lang: str):
    manga_id = int(callback.data.split(":")[3])
    manga = await MangaDB.get(manga_id)
    if not manga:
        await callback.answer(t.ERROR_NOT_FOUND, show_alert=True)
        return

    from keyboards.inline_kb import InlineKeyboardBuilder, InlineKeyboardButton
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(
        text="🗑 O'chirish" if lang == "uz" else "🗑 Удалить",
        callback_data=f"admin:manga:delete_confirm:{manga_id}"
    ))
    builder.row(InlineKeyboardButton(text="🔙", callback_data="admin:manga:list:1"))

    text = f"📖 <b>{manga.title}</b>\n📚 {manga.chapters_count} bob\n⭐ {manga.rating}/5"
    await callback.message.edit_text(text, reply_markup=builder.as_markup(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data.startswith("admin:manga:delete_confirm:"))
async def admin_manga_delete_confirm(callback: CallbackQuery, t):
    manga_id = int(callback.data.split(":")[3])
    kb = get_confirm_keyboard(f"admin:manga:delete_do:{manga_id}", f"admin:manga:detail:{manga_id}")
    await callback.message.edit_text("⚠️ Mangani butunlay o'chirishni tasdiqlaysizmi? Barcha boblar ham o'chadi!", reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data.startswith("admin:manga:delete_do:"))
async def admin_manga_delete_do(callback: CallbackQuery, t):
    manga_id = int(callback.data.split(":")[3])
    await MangaDB.delete(manga_id)
    await callback.message.edit_text(t.MANGA_DELETED)
    await callback.answer()
