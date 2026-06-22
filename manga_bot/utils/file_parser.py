"""
file_parser.py — Fayl nomidan bob/seriya raqamini aniqlash
"""

import re
from typing import Optional


def extract_number_from_filename(filename: str) -> Optional[int]:
    """
    Fayl nomidan raqam topadi.
    
    Misollar:
    "Ko'k Zindon 257.pdf"     -> 257
    "257 Ko'k Zindon.pdf"     -> 257
    "manga_ch_257.pdf"        -> 257
    "Ko'k Zindon ch257.pdf"   -> 257
    "Episode 158.mp4"         -> 158
    "Naruto_158_UZ.mp4"       -> 158
    "manga.pdf"               -> None
    """
    if not filename:
        return None

    # Kengaytmani olib tashlash
    name = filename.rsplit(".", 1)[0]

    # Maxsus pattern lar (ch, bob, episode, серия, глава)
    patterns = [
        r'(?:ch|chapter|bob|episode|ep|серия|глава|qism|part)[\s._-]*(\d+)',
        r'(\d+)[\s._-]*(?:ch|chapter|bob|episode|ep|серия|глава|qism|part)',
        r'(?<!\d)(\d{1,4})(?!\d)',  # 1-4 raqamli son (boshida/oxirida raqam bo'lmagan)
    ]

    for pattern in patterns:
        matches = re.findall(pattern, name, re.IGNORECASE)
        if matches:
            # Eng oxirgi raqamni olish (odatda raqam oxirida bo'ladi)
            try:
                number = int(matches[-1])
                if 1 <= number <= 9999:  # Mantiqiy chegaralar
                    return number
            except (ValueError, IndexError):
                continue

    return None


def sort_files_by_number(files: list) -> list:
    """
    Fayllar ro'yxatini raqam bo'yicha saralaydi.
    Raqamsiz fayllar oxiriga o'tadi.
    
    files: [{"filename": "...", "file_id": "..."}, ...]
    """
    def sort_key(f):
        num = extract_number_from_filename(f.get("filename", ""))
        return (0 if num else 1, num or 0, f.get("filename", ""))

    return sorted(files, key=sort_key)


def parse_files_batch(files: list) -> dict:
    """
    Fayllar to'plamini tahlil qiladi.
    
    Qaytaradi:
    {
        "auto": [{"filename": "...", "file_id": "...", "number": 257}, ...],
        "manual": [{"filename": "...", "file_id": "..."}, ...],
    }
    """
    auto = []
    manual = []

    for f in files:
        filename = f.get("filename", "")
        number = extract_number_from_filename(filename)

        if number is not None:
            auto.append({**f, "number": number})
        else:
            manual.append(f)

    # Auto ro'yxatni raqam bo'yicha saralash
    auto.sort(key=lambda x: x["number"])

    return {"auto": auto, "manual": manual}


def assign_numbers_sequentially(files: list, start_number: int) -> list:
    """
    Raqamsiz fayllar uchun ketma-ket raqam berish.
    
    files: [{"filename": "...", "file_id": "..."}, ...]
    start_number: boshlang'ich raqam
    
    Qaytaradi: [{"filename": "...", "file_id": "...", "number": N}, ...]
    """
    result = []
    for i, f in enumerate(files):
        result.append({**f, "number": start_number + i})
    return result


def format_file_size(size_bytes: Optional[int]) -> str:
    """Fayl hajmini o'qilishi qulay formatga o'tkazish"""
    if not size_bytes:
        return "N/A"
    
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    elif size_bytes < 1024 * 1024 * 1024:
        return f"{size_bytes / (1024 * 1024):.1f} MB"
    else:
        return f"{size_bytes / (1024 * 1024 * 1024):.1f} GB"
