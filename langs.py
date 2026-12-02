"""Foydalanuvchi va guruh tillarini saqlash."""

from __future__ import annotations

import json
from pathlib import Path

DEFAULT_LANG = "uz"
SUPPORTED = ("uz", "ru")
SETTINGS_PATH = Path(__file__).with_name("settings.json")

user_langs: dict[int, str] = {}
group_langs: dict[int, str] = {}


def _norm(value) -> str:
    value = str(value).lower()
    return value if value in SUPPORTED else DEFAULT_LANG


def _as_int(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def load_settings() -> None:
    user_langs.clear()
    group_langs.clear()
    if not SETTINGS_PATH.exists():
        return
    try:
        data = json.loads(SETTINGS_PATH.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return
    for raw, value in (data.get("users") or {}).items():
        key = _as_int(raw)
        if key is not None:
            user_langs[key] = _norm(value)
    for raw, value in (data.get("groups") or {}).items():
        key = _as_int(raw)
        if key is not None:
            group_langs[key] = _norm(value)


def save_settings() -> None:
    data = {
        "users": {str(key): value for key, value in user_langs.items()},
        "groups": {str(key): value for key, value in group_langs.items()},
    }
    tmp = SETTINGS_PATH.with_suffix(".json.tmp")
    try:
        tmp.write_text(
            json.dumps(data, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        tmp.replace(SETTINGS_PATH)
    except OSError:
        pass


def get_user_lang(user_id: int) -> str:
    return user_langs.get(int(user_id), DEFAULT_LANG)


def get_group_lang(chat_id: int) -> str:
    return group_langs.get(int(chat_id), DEFAULT_LANG)


def has_user_lang(user_id: int) -> bool:
    return int(user_id) in user_langs


def card_lang(user_id: int, chat_id: int) -> str:
    """Shaxsiy tanlov bo'lmasa, guruh tilini ishlatadi."""
    return user_langs.get(int(user_id)) or get_group_lang(chat_id)


def set_user_lang(user_id: int, lang: str) -> None:
    user_langs[int(user_id)] = _norm(lang)
    save_settings()


def set_group_lang(chat_id: int, lang: str) -> None:
    group_langs[int(chat_id)] = _norm(lang)
    save_settings()


def chat_lang(chat_type: str, chat_id: int, user_id: int) -> str:
    if chat_type == "private":
        return get_user_lang(user_id)
    return get_group_lang(chat_id)
