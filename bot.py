"""BunkerUz — Telegram'dagi omon qolish o'yini (aiogram 3)."""

from __future__ import annotations

import asyncio
import html
import os
import random
import secrets
import time
from collections import Counter

from aiogram import BaseMiddleware, Bot, Dispatcher, F
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ChatMemberStatus, ParseMode
from aiogram.exceptions import TelegramBadRequest, TelegramForbiddenError
from aiogram.filters import Command
from aiogram.types import (
    BufferedInputFile,
    CallbackQuery,
    FSInputFile,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)
from aiogram.utils.token import TokenValidationError

import langs
from card_image import render_bunker_image, render_card
from data import (
    CARD_FIELD_KEYS,
    CARD_LABELS,
    DISASTERS,
    build_deck,
    bunker_rows,
    card_key,
    make_bunker,
    make_card,
    tr,
)
from texts import t
from voice import make_intro_voice

TOKEN = os.getenv("BOT_TOKEN", "")
if not TOKEN:
    try:
        import config

        TOKEN = getattr(config, "TOKEN", "") or getattr(config, "token", "")
    except ImportError:  # serverda config.py bo'lmasa — BOT_TOKEN env ishlatiladi
        TOKEN = ""

MIN_PLAYERS = 2
REVEALS_PER_ROUND = 1

bot: Bot | None = None
dp = Dispatcher()
games: dict[int, dict] = {}
chat_locks: dict[int, asyncio.Lock] = {}
BOT_USERNAME: str | None = None


def game_lock(chat_id: int) -> asyncio.Lock:
    """Bir guruhdagi ovoz berish amallarini ketma-ket bajarish uchun qulf."""
    lock = chat_locks.get(chat_id)
    if lock is None:
        lock = asyncio.Lock()
        chat_locks[chat_id] = lock
    return lock


# ---------------------------------------------------------------- YORDAMCHI

def esc(value) -> str:
    return html.escape(str(value), quote=False)


def names_html(names: list[str]) -> str:
    return "\n".join(f"• {esc(name)}" for name in names)


def alive_ids(game: dict) -> list[int]:
    return [uid for uid in game["players"] if uid not in game["eliminated"]]


def alive_names(game: dict) -> list[str]:
    return [game["players"][uid] for uid in alive_ids(game)]


def user_lang(uid: int) -> str:
    return langs.get_user_lang(uid)


def group_lang(chat_id: int) -> str:
    return langs.get_group_lang(chat_id)


def callback_lang(call: CallbackQuery) -> str:
    if call.message:
        if call.message.chat.type == "private":
            return user_lang(call.from_user.id)
        return group_lang(call.message.chat.id)
    return "uz"


async def notify_host_change(chat_id: int, game: dict, uid: int) -> None:
    """Boshqaruvchi almashganda guruhga xabar beradi."""
    name = esc(game["players"].get(uid, str(uid)))
    try:
        await bot.send_message(chat_id, t(group_lang(chat_id), "host_changed", name=name))
    except (TelegramBadRequest, TelegramForbiddenError):
        pass


async def can_control(chat_id: int, game: dict, uid: int) -> bool:
    """Boshqaruv yaratuvchida, lekin u ketgan/chiqib qolgan bo'lsa tirik o'yinchi oladi."""
    creator = game.get("creator")
    if creator is None or creator == uid:
        return True

    # Guruhda umuman ishtirok etmagan odam boshqara olmaydi.
    if uid not in game["players"]:
        return False

    alive = alive_ids(game)
    # O'yin boshlangan bo'lsa, faqat tirik o'yinchi boshqaruvni oladi.
    if game.get("started") and not game.get("finished") and uid not in alive:
        return False

    # Yaratuvchi o'yinda yo'q/chiqarilgan yoki guruhni tark etgan bo'lsa — topshiramiz.
    creator_missing = (
        creator not in game["players"]
        or creator in game.get("eliminated", {})
        or (alive and creator not in alive)
    )
    if not creator_missing:
        getter = getattr(bot, "get_chat_member", None)
        if getter is not None:
            try:
                member = await getter(chat_id, creator)
                creator_missing = member.status in (
                    ChatMemberStatus.LEFT,
                    ChatMemberStatus.KICKED,
                )
            except (TelegramBadRequest, TelegramForbiddenError):
                # Statusni tekshirib bo'lmadi (masalan, bot admin emas) —
                # tirik o'yinchiga tiklash imkonini beramiz.
                creator_missing = True

    if creator_missing:
        game["creator"] = uid
        await notify_host_change(chat_id, game, uid)
        return True

    # Yaratuvchi guruhda ko'rinsa ham, o'yin qotib qolmasligi uchun:
    # istalgan tirik o'yinchi (yoki lobbydagi ishtirokchi) boshqaruvni olishi mumkin.
    game["creator"] = uid
    await notify_host_change(chat_id, game, uid)
    return True


def bot_url(start_payload: str | None = None) -> str:
    if not BOT_USERNAME:
        return "https://t.me"
    url = f"https://t.me/{BOT_USERNAME}"
    if start_payload:
        url += f"?start={start_payload}"
    return url


def open_bot_button(lang: str, chat_id: int | None = None) -> InlineKeyboardButton:
    """Guruhdan botga o'tish: kartani ko'rsatish uchun guruh ID'sini uzatadi."""
    payload = f"card_{chat_id}" if chat_id is not None else None
    return InlineKeyboardButton(text=t(lang, "open_bot_button"), url=bot_url(payload))


def new_game_state(chat_id: int, title: str | None, creator: int | None = None) -> dict:
    return {
        "players": {},
        "eliminated": {},
        "cards": {},
        "creator": creator,
        "started": False,
        "finished": False,
        "starting": False,
        "vote_lock": False,
        "disaster": None,
        "bunker": None,
        "places": 0,
        "round": 1,
        "revealed": set(),
        "reveal_counts": {},
        "voting": None,
        "token": secrets.token_hex(4),
        "title": title or f"guruh {chat_id}",
        "chat_id": chat_id,
    }


def lobby_text(game: dict, lang: str) -> str:
    names = names_html(list(game["players"].values())) or t(lang, "no_players")
    return t(
        lang,
        "lobby",
        title=esc(game["title"]),
        count=len(game["players"]),
        names=names,
        min_players=MIN_PLAYERS,
    )


def join_keyboard(chat_id: int, game: dict, lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=t(lang, "join_button"),
                    callback_data=f"join:{chat_id}:{game['token']}",
                )
            ],
            [open_bot_button(lang, chat_id)],
        ]
    )


def vote_start_button(chat_id: int, game: dict, lang: str) -> InlineKeyboardButton:
    return InlineKeyboardButton(
        text=t(lang, "vote_start_button"),
        callback_data=f"sv:{chat_id}:{game['token']}:{game['round']}",
    )


def action_keyboard(chat_id: int, game: dict, lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [vote_start_button(chat_id, game, lang)],
            [open_bot_button(lang, chat_id)],
        ]
    )


def lang_keyboard(scope: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🇺🇿 O'zbekcha", callback_data=f"lang:{scope}:uz"),
                InlineKeyboardButton(text="🇷🇺 Русский", callback_data=f"lang:{scope}:ru"),
            ]
        ]
    )


def card_full_text(card: dict, lang: str) -> str:
    lines = []
    for key in CARD_FIELD_KEYS:
        label = tr(CARD_LABELS[key], lang)
        value = tr(card.get(key, "—"), lang)
        lines.append(
            t(
                lang,
                "card_field",
                label=esc(label),
                value=esc(value),
                mark="",
            )
        )
    return "\n".join(lines)


def card_text(game: dict, uid: int, lang: str) -> str:
    card = game["cards"][uid]
    revealed = game.get("revealed", set())
    lines = []
    for key in CARD_FIELD_KEYS:
        label = tr(CARD_LABELS[key], lang)
        value = tr(card.get(key, "—"), lang)
        mark = t(lang, "card_revealed_mark") if (uid, key) in revealed else ""
        lines.append(
            t(
                lang,
                "card_field",
                label=esc(label),
                value=esc(value),
                mark=mark,
            )
        )
    return t(
        lang,
        "card_title",
        title=esc(game["title"]),
        round=game.get("round", 1),
        fields="\n".join(lines),
    )


def card_keyboard(chat_id: int, game: dict, uid: int, lang: str) -> InlineKeyboardMarkup | None:
    rows = []
    for index, key in enumerate(CARD_FIELD_KEYS):
        if (uid, key) in game.get("revealed", set()):
            continue
        label = tr(CARD_LABELS[key], lang)
        rows.append(
            [
                InlineKeyboardButton(
                    text=t(lang, "reveal_button", label=label),
                    callback_data=f"rv:{chat_id}:{game['token']}:{index}",
                )
            ]
        )
    if not rows:
        return None
    rows.append(
        [
            InlineKeyboardButton(
                text=t(lang, "reveal_random_button"),
                callback_data=f"rvr:{chat_id}:{game['token']}",
            )
        ]
    )
    return InlineKeyboardMarkup(inline_keyboard=rows)


def bunker_html(game: dict, lang: str) -> str:
    rows = bunker_rows(game["bunker"], lang)
    return "\n".join(
        t(lang, "bunker_row", label=esc(label), value=esc(value))
        for label, value in rows
    )


def story_text(game: dict, lang: str) -> str:
    players = names_html(list(game["players"].values())) or t(lang, "no_players")
    return t(
        lang,
        "story",
        disaster_title=esc(tr(game["disaster"]["title"], lang)),
        disaster_story=esc(tr(game["disaster"]["story"], lang)),
        bunker_name=esc(tr(game["bunker"]["name"], lang)),
        bunker_desc=esc(tr(game["bunker"]["desc"], lang)),
        bunker_rows=bunker_html(game, lang),
        places=game["places"],
        players=players,
    )


def round_text(game: dict, lang: str) -> str:
    names = names_html(alive_names(game)) or t(lang, "no_players")
    return t(lang, "round_started", round=game["round"], names=names)


def voting_text(game: dict, voting: dict, lang: str) -> str:
    candidates = "\n".join(
        f"• {esc(game['players'][uid])}" for uid in voting["candidates"]
    )
    mode = t(lang, "vote_mode_runoff" if voting["runoff"] else "vote_mode_normal")
    return t(
        lang,
        "vote_text",
        mode=mode,
        round=game["round"],
        candidates=candidates,
        voted=len(voting["votes"]),
        skipped=len(voting.get("skips", ())),
        total=len(alive_ids(game)),
    )


def voting_keyboard(chat_id: int, game: dict, voting: dict, lang: str) -> InlineKeyboardMarkup:
    rows = [
        [
            InlineKeyboardButton(
                text=t(lang, "vote_candidate", name=game["players"][uid]),
                callback_data=f"vote:{chat_id}:{voting['token']}:{uid}",
            )
        ]
        for uid in voting["candidates"]
    ]
    rows.append(
        [
            InlineKeyboardButton(
                text=t(lang, "vote_skip_button"),
                callback_data=f"voteskip:{chat_id}:{voting['token']}",
            )
        ]
    )
    rows.append(
        [
            InlineKeyboardButton(
                text=t(lang, "vote_finish_button"),
                callback_data=f"voteend:{chat_id}:{voting['token']}",
            )
        ]
    )
    return InlineKeyboardMarkup(inline_keyboard=rows)


async def card_image_file(
    card: dict,
    name: str,
    lang: str,
    title: str,
    round_no: int | None,
    filename: str,
) -> BufferedInputFile:
    stream = await asyncio.to_thread(
        render_card,
        card,
        name,
        lang,
        title,
        round_no,
    )
    return BufferedInputFile(stream.getvalue(), filename=filename)


async def send_bunker_photo(chat_id: int, game: dict) -> None:
    """Guruhga falokat va bunker haqidagi rasmli ma'lumotni yuboradi."""
    lang = group_lang(chat_id)
    stream = await asyncio.to_thread(
        render_bunker_image,
        game["bunker"],
        game["disaster"],
        lang,
        game["places"],
        len(game["players"]),
    )
    image = BufferedInputFile(stream.getvalue(), filename="bunker_info.png")
    await bot.send_photo(
        chat_id,
        image,
        caption=t(
            lang,
            "bunker_photo_caption",
            name=esc(tr(game["bunker"]["name"], lang)),
            disaster=esc(tr(game["disaster"]["title"], lang)),
        ),
    )


async def send_card_private(chat_id: int, game: dict, uid: int, lang: str | None = None) -> None:
    lang = lang or user_lang(uid)
    name = game["players"][uid]
    image = await card_image_file(
        game["cards"][uid],
        name,
        lang,
        game["title"],
        game.get("round", 1),
        f"bunker_card_{uid}.png",
    )
    await bot.send_photo(
        chat_id,
        image,
        caption=t(lang, "card_image_caption", name=esc(name)),
    )
    keyboard = card_keyboard(game.get("chat_id") or chat_id, game, uid, lang)
    text = card_text(game, uid, lang)
    if keyboard is not None:
        text += "\n\n" + t(lang, "choose_reveal")
    await bot.send_message(chat_id, text, reply_markup=keyboard)


async def send_full_card(
    chat_id: int,
    game: dict,
    uid: int,
    lang: str,
    caption_key: str = "card_full_caption",
) -> None:
    name = game["players"][uid]
    image = await card_image_file(
        game["cards"][uid],
        name,
        lang,
        game["title"],
        game.get("round", 1),
        f"bunker_full_{uid}.png",
    )
    await bot.send_photo(
        chat_id,
        image,
        caption=t(lang, caption_key, name=esc(name)),
    )
    await bot.send_message(chat_id, card_full_text(game["cards"][uid], lang))


def edit_kwargs(**kwargs) -> dict:
    return {"parse_mode": ParseMode.HTML, **kwargs}


# ---------------------------------------------------------------- START / TIL

async def open_card_from_deeplink(message: Message, chat_id: int, lang: str) -> None:
    """«Botga o'tish» tugmasi bosilganda kartani va ochish tugmalarini yuboradi."""
    uid = message.from_user.id
    game = games.get(chat_id)
    if not game or uid not in game["players"] or not game["started"]:
        await message.answer(t(lang, "card_not_yours"))
        return

    lang = langs.card_lang(uid, chat_id)
    title = esc(game["title"])

    if uid in game["eliminated"]:
        await message.answer(t(lang, "card_eliminated", title=title))
        await send_full_card(uid, game, uid, lang)
        return

    if game["finished"]:
        await message.answer(t(lang, "card_game_finished", title=title))
        await send_full_card(uid, game, uid, lang)
        return

    try:
        await send_card_private(uid, game, uid, lang)
    except (TelegramForbiddenError, TelegramBadRequest):
        await message.answer(t(lang, "card_send_failed"))


@dp.message(Command("start"))
async def cmd_start(message: Message) -> None:
    lang = (
        user_lang(message.from_user.id)
        if message.chat.type == "private"
        else group_lang(message.chat.id)
    )
    if message.chat.type == "private":
        parts = (message.text or "").split(maxsplit=1)
        payload = parts[1].strip() if len(parts) > 1 else ""
        if payload.startswith("card_"):
            try:
                chat_id = int(payload[len("card_") :])
            except ValueError:
                chat_id = None
            if chat_id is not None:
                await open_card_from_deeplink(message, chat_id, lang)
                return
        await message.answer(t(lang, "start_private"))
    else:
        await message.answer(t(lang, "start_group"))


@dp.message(Command("lang", "language"))
async def cmd_lang(message: Message) -> None:
    if message.chat.type == "private":
        lang = user_lang(message.from_user.id)
        await message.answer(
            t(lang, "lang_prompt_private"),
            reply_markup=lang_keyboard("u"),
        )
    else:
        lang = group_lang(message.chat.id)
        await message.answer(
            t(lang, "lang_prompt_group"),
            reply_markup=lang_keyboard("g"),
        )


@dp.callback_query(F.data.startswith("lang:"))
async def cb_lang(call: CallbackQuery) -> None:
    parts = call.data.split(":")
    if len(parts) != 3 or parts[2] not in langs.SUPPORTED:
        await call.answer(t(group_lang(call.message.chat.id), "invalid_button"), show_alert=True)
        return

    scope, lang = parts[1], parts[2]
    chat = call.message.chat

    if scope == "u":
        if chat.type != "private":
            await call.answer(
                t(group_lang(chat.id), "lang_private_only"),
                show_alert=True,
            )
            return
        langs.set_user_lang(call.from_user.id, lang)
        await call.answer(t(lang, "lang_set_user"))
        try:
            await call.message.edit_text(
                t(lang, "lang_set_user") + "\n\n🌐 <code>/lang</code>",
                **edit_kwargs(),
            )
        except TelegramBadRequest:
            pass
        return

    if scope == "g":
        if chat.type == "private":
            await call.answer(
                t(user_lang(call.from_user.id), "lang_group_only"),
                show_alert=True,
            )
            return
        langs.set_group_lang(chat.id, lang)
        await call.answer(t(lang, "lang_set_group"))
        try:
            await call.message.edit_text(
                t(lang, "lang_set_group") + "\n\n🌐 <code>/lang</code>",
                **edit_kwargs(),
            )
        except TelegramBadRequest:
            pass
        return

    await call.answer(t(group_lang(chat.id), "invalid_button"), show_alert=True)


@dp.message(Command("rules", "help"))
async def cmd_rules(message: Message) -> None:
    lang = (
        user_lang(message.from_user.id)
        if message.chat.type == "private"
        else group_lang(message.chat.id)
    )
    await message.answer(t(lang, "rules"))


# ---------------------------------------------------------------- LOBBY

@dp.message(Command("newgame"))
async def cmd_newgame(message: Message) -> None:
    if message.chat.type == "private":
        await message.answer(t(user_lang(message.from_user.id), "private_only"))
        return

    lang = group_lang(message.chat.id)
    existing = games.get(message.chat.id)
    if existing and not existing["finished"]:
        # Yaratuvchi chiqib qolgan bo'lsa, eski o'yin o'z-o'zidan yopiladi.
        if not await can_control(message.chat.id, existing, message.from_user.id):
            await message.answer(t(lang, "only_creator"))
            return
        if existing["started"]:
            existing["started"] = False
            existing["finished"] = True
            existing["voting"] = None
            await message.answer(t(lang, "old_game_closed"))

    game = new_game_state(message.chat.id, message.chat.title, message.from_user.id)
    games[message.chat.id] = game
    await message.answer(
        lobby_text(game, lang),
        reply_markup=join_keyboard(message.chat.id, game, lang),
    )


@dp.callback_query(F.data.startswith("join:"))
async def cb_join(call: CallbackQuery) -> None:
    parts = call.data.split(":")
    if len(parts) != 3:
        await call.answer(t(group_lang(call.message.chat.id), "invalid_button"), show_alert=True)
        return
    try:
        chat_id = int(parts[1])
    except ValueError:
        await call.answer(t(group_lang(call.message.chat.id), "invalid_button"), show_alert=True)
        return

    game = games.get(chat_id)
    lang = group_lang(chat_id)
    if not game or game["token"] != parts[2]:
        await call.answer(t(lang, "game_not_found"), show_alert=True)
        return
    if game["started"] or game["finished"]:
        await call.answer(t(lang, "join_closed"), show_alert=True)
        return
    if call.from_user.id in game["players"]:
        await call.answer(t(lang, "already_joined"))
        return

    game["players"][call.from_user.id] = call.from_user.full_name
    try:
        if call.message:
            await call.message.edit_text(
                lobby_text(game, lang),
                reply_markup=join_keyboard(chat_id, game, lang),
                **edit_kwargs(),
            )
    except TelegramBadRequest:
        pass
    await call.answer(t(lang, "join_ok"))


@dp.message(Command("startgame"))
async def cmd_startgame(message: Message) -> None:
    if message.chat.type == "private":
        await message.answer(t(user_lang(message.from_user.id), "private_only"))
        return

    chat_id = message.chat.id
    lang = group_lang(chat_id)
    game = games.get(chat_id)
    if not game:
        await message.answer(t(lang, "no_game"))
        return
    if not await can_control(chat_id, game, message.from_user.id):
        await message.answer(t(lang, "only_creator"))
        return
    if game["finished"]:
        await message.answer(t(lang, "game_finished_short"))
        return
    if game["started"]:
        await message.answer(t(lang, "game_started_already"))
        return
    if game.get("starting"):
        await message.answer(t(lang, "starting_wait"))
        return
    if len(game["players"]) < MIN_PLAYERS:
        await message.answer(
            t(lang, "not_enough_players", min_players=MIN_PLAYERS, count=len(game["players"]))
        )
        return

    game["starting"] = True
    try:
        game["token"] = secrets.token_hex(4)
        game["round"] = 1
        game["revealed"] = set()
        game["reveal_counts"] = {}
        count = len(game["players"])
        deck = build_deck(max(120, count + 20))
        if len(deck) < count:
            seen = {card_key(card) for card in deck}
            attempts = 0
            while len(deck) < count and attempts < count * 100:
                candidate = make_card()
                key_value = card_key(candidate)
                attempts += 1
                if key_value in seen:
                    continue
                seen.add(key_value)
                deck.append(candidate)
        if len(deck) < count:
            game["cards"] = {}
            await message.answer(t(lang, "deck_error"))
            return
        random.shuffle(deck)
        game["cards"] = {uid: deck[index] for index, uid in enumerate(game["players"])}

        failed = []
        for uid, name in game["players"].items():
            try:
                await send_card_private(
                    uid,
                    game,
                    uid,
                    langs.card_lang(uid, chat_id),
                )
            except (TelegramForbiddenError, TelegramBadRequest):
                failed.append(name)
            except Exception as exc:
                print(f"Karta yuborish xatosi ({name}): {exc}")
                failed.append(name)

        if failed:
            game["cards"] = {}
            await message.answer(
                t(
                    lang,
                    "cards_failed",
                    names=names_html(failed),
                    bot_url=bot_url(),
                )
            )
            return

        game.update(
            {
                "started": True,
                "finished": False,
                "disaster": random.choice(DISASTERS),
                "bunker": make_bunker(),
                "places": max(1, count // 2),
            }
        )

        await message.answer(
            t(lang, "cards_sent_private"),
        )

        try:
            await send_bunker_photo(chat_id, game)
        except Exception as exc:
            print(f"Bunker rasmi xatosi: {exc}")

        await message.answer(
            story_text(game, lang),
            reply_markup=action_keyboard(chat_id, game, lang),
        )

        # Ovoz tayyorlanishi o'yinni bloklamasin: hikoya darhol yuboriladi,
        # audio esa tayyor bo'lishi bilan keladi.
        asyncio.create_task(
            send_intro_voice(
                chat_id,
                game["disaster"],
                game["bunker"],
                game["places"],
                count,
                lang,
            )
        )
    finally:
        game["starting"] = False


async def send_intro_voice(
    chat_id: int,
    disaster: dict,
    bunker: dict,
    places: int,
    count: int,
    lang: str,
) -> None:
    try:
        voice_path = await make_intro_voice(
            disaster,
            bunker,
            places,
            count,
            lang,
        )
        if not voice_path:
            return
        await bot.send_voice(
            chat_id,
            FSInputFile(voice_path),
            caption=t(lang, "voice_caption"),
        )
    except (TelegramBadRequest, TelegramForbiddenError) as exc:
        print(f"Ovoz yuborish xatosi: {exc}")
    except Exception as exc:
        print(f"Ovoz tayyorlash xatosi: {exc}")


# ---------------------------------------------------------------- KARTA

@dp.message(Command("mycard", "reveal"))
async def cmd_mycard(message: Message) -> None:
    if message.chat.type != "private":
        await message.answer(t(group_lang(message.chat.id), "group_only_mycard"))
        return

    uid = message.from_user.id
    found = False

    for chat_id, game in list(games.items()):
        if uid not in game["players"]:
            continue
        if not game["started"] and not game["finished"]:
            continue
        found = True
        lang = langs.card_lang(uid, chat_id)

        if uid in game["eliminated"]:
            await bot.send_message(
                uid,
                t(lang, "card_eliminated", title=esc(game["title"])),
            )
            await send_full_card(uid, game, uid, lang)
            continue

        if game["finished"]:
            await bot.send_message(
                uid,
                t(lang, "card_game_finished", title=esc(game["title"])),
            )
            await send_full_card(uid, game, uid, lang)
            continue

        try:
            await send_card_private(uid, game, uid, lang)
        except (TelegramForbiddenError, TelegramBadRequest):
            await message.answer(t(lang, "card_send_failed"))

    if not found:
        await message.answer(t(user_lang(uid), "card_not_yours"))


async def perform_reveal(call: CallbackQuery, chat_id: int, game: dict, key: str) -> None:
    uid = call.from_user.id
    glang = group_lang(chat_id)
    ulang = langs.card_lang(uid, chat_id)

    if not game["started"] or game["finished"]:
        await call.answer(t(ulang, "game_not_active"), show_alert=True)
        return
    if uid not in game["players"] or uid not in game["cards"]:
        await call.answer(t(ulang, "not_in_game"), show_alert=True)
        return
    if uid in game["eliminated"]:
        await call.answer(t(ulang, "eliminated_no_action"), show_alert=True)
        return
    if game.get("voting"):
        await call.answer(t(ulang, "voting_active_alert"), show_alert=True)
        return
    if (uid, key) in game["revealed"]:
        await call.answer(t(ulang, "reveal_already"), show_alert=True)
        return
    if game["reveal_counts"].get(uid, 0) >= REVEALS_PER_ROUND:
        await call.answer(
            t(ulang, "reveal_limit", limit=REVEALS_PER_ROUND),
            show_alert=True,
        )
        return

    value = tr(game["cards"][uid].get(key, "—"), glang)
    label = tr(CARD_LABELS[key], glang)
    game["revealed"].add((uid, key))
    game["reveal_counts"][uid] = game["reveal_counts"].get(uid, 0) + 1

    await bot.send_message(
        chat_id,
        t(
            glang,
            "reveal_group",
            name=esc(game["players"][uid]),
            round=game["round"],
            label=esc(label),
            value=esc(value),
        ),
    )

    try:
        if call.message:
            await call.message.edit_text(
                card_text(game, uid, ulang),
                reply_markup=card_keyboard(chat_id, game, uid, ulang),
                **edit_kwargs(),
            )
    except TelegramBadRequest:
        pass

    await call.answer(t(ulang, "reveal_ok"))


@dp.callback_query(F.data.startswith("rv:"))
async def cb_reveal(call: CallbackQuery) -> None:
    parts = call.data.split(":")
    lang = callback_lang(call)
    if len(parts) != 4:
        await call.answer(t(lang, "invalid_button"), show_alert=True)
        return
    try:
        chat_id = int(parts[1])
        index = int(parts[3])
        key = CARD_FIELD_KEYS[index]
    except (ValueError, IndexError):
        await call.answer(t(lang, "invalid_button"), show_alert=True)
        return

    lang = langs.card_lang(call.from_user.id, chat_id)
    game = games.get(chat_id)
    if not game or game["token"] != parts[2]:
        await call.answer(t(lang, "stale_button"), show_alert=True)
        return
    await perform_reveal(call, chat_id, game, key)


@dp.callback_query(F.data.startswith("rvr:"))
async def cb_random_reveal(call: CallbackQuery) -> None:
    parts = call.data.split(":")
    lang = callback_lang(call)
    if len(parts) != 3:
        await call.answer(t(lang, "invalid_button"), show_alert=True)
        return
    try:
        chat_id = int(parts[1])
    except ValueError:
        await call.answer(t(lang, "invalid_button"), show_alert=True)
        return

    lang = langs.card_lang(call.from_user.id, chat_id)
    game = games.get(chat_id)
    if not game or game["token"] != parts[2]:
        await call.answer(t(lang, "stale_button"), show_alert=True)
        return

    uid = call.from_user.id
    if (
        not game["started"]
        or game["finished"]
        or uid not in game["players"]
        or uid in game["eliminated"]
        or game.get("voting")
        or game["reveal_counts"].get(uid, 0) >= REVEALS_PER_ROUND
    ):
        await call.answer(t(lang, "reveal_unavailable"), show_alert=True)
        return

    available = [
        key for key in CARD_FIELD_KEYS if (uid, key) not in game["revealed"]
    ]
    if not available:
        await call.answer(t(lang, "reveal_all_done"), show_alert=True)
        return
    await perform_reveal(call, chat_id, game, random.choice(available))


# ---------------------------------------------------------------- OVOZ BERISH

async def start_voting(
    chat_id: int,
    candidates: list[int],
    runoff: bool = False,
    edit_message_id: int | None = None,
    initiator: int | None = None,
) -> None:
    game = games[chat_id]
    lang = group_lang(chat_id)
    voting = {
        "votes": {},
        "skips": set(),
        "candidates": list(candidates),
        "runoff": runoff,
        "token": secrets.token_hex(3),
        "message_id": None,
        "finalizing": False,
        "initiator": initiator,
    }
    game["voting"] = voting
    text = voting_text(game, voting, lang)
    keyboard = voting_keyboard(chat_id, game, voting, lang)

    if edit_message_id:
        try:
            await bot.edit_message_text(
                text,
                chat_id=chat_id,
                message_id=edit_message_id,
                reply_markup=keyboard,
                **edit_kwargs(),
            )
            voting["message_id"] = edit_message_id
            return
        except TelegramBadRequest:
            pass

    sent = await bot.send_message(chat_id, text, reply_markup=keyboard)
    voting["message_id"] = sent.message_id


async def refresh_voting(chat_id: int, game: dict, voting: dict) -> None:
    try:
        await bot.edit_message_text(
            voting_text(game, voting, group_lang(chat_id)),
            chat_id=chat_id,
            message_id=voting["message_id"],
            reply_markup=voting_keyboard(chat_id, game, voting, group_lang(chat_id)),
            **edit_kwargs(),
        )
    except TelegramBadRequest:
        pass


async def finish_game(chat_id: int, game: dict) -> None:
    game["finished"] = True
    game["voting"] = None
    lang = group_lang(chat_id)
    names = names_html(alive_names(game)) or t(lang, "no_players")
    await bot.send_message(
        chat_id,
        t(
            lang,
            "finished",
            names=names,
            places=game["places"],
            round=game["round"],
        ),
    )


async def show_voting_result(chat_id: int, voting: dict, text: str) -> None:
    """Ovoz berish xabarini natija matni bilan almashtiradi."""
    try:
        await bot.edit_message_text(
            text,
            chat_id=chat_id,
            message_id=voting["message_id"],
            reply_markup=None,
            **edit_kwargs(),
        )
    except TelegramBadRequest:
        await bot.send_message(chat_id, text)


async def advance_round(
    chat_id: int,
    game: dict,
    voting: dict,
    notice_text: str,
    show_notice: bool = True,
) -> None:
    """Hech kim chiqarilmaydi: natija e'lon qilinib, keyingi raund boshlanadi."""
    lang = group_lang(chat_id)
    game["voting"] = None
    if show_notice:
        await show_voting_result(chat_id, voting, notice_text)

    alive = alive_ids(game)
    if len(alive) <= game["places"]:
        await finish_game(chat_id, game)
        return

    game["round"] += 1
    game["reveal_counts"] = {}
    await bot.send_message(
        chat_id,
        round_text(game, lang),
        reply_markup=action_keyboard(chat_id, game, lang),
    )
    for uid in alive:
        try:
            await bot.send_message(
                uid,
                t(
                    langs.card_lang(uid, chat_id),
                    "round_private",
                    title=esc(game["title"]),
                    round=game["round"],
                ),
            )
        except (TelegramForbiddenError, TelegramBadRequest):
            pass


async def finalize_voting(chat_id: int) -> None:
    game = games.get(chat_id)
    if not game or not game.get("voting"):
        return
    voting = game["voting"]
    if voting["finalizing"] or not voting["votes"]:
        return
    voting["finalizing"] = True
    lang = group_lang(chat_id)

    counts = Counter(voting["votes"].values())
    max_votes = max(counts.values())
    top = [uid for uid in voting["candidates"] if counts.get(uid, 0) == max_votes]
    skipped = len(voting.get("skips", ()))
    result_lines = [
        t(
            lang,
            "vote_result_line",
            name=esc(game["players"][uid]),
            count=counts.get(uid, 0),
        )
        for uid in voting["candidates"]
    ]
    if skipped:
        result_lines.append(t(lang, "vote_skip_result_line", count=skipped))
    results = "\n".join(result_lines)

    tied = ", ".join(esc(game["players"][uid]) for uid in top)
    candidate_tie = len(top) > 1
    # Ovoz olganlar bilan skip bosilganlar teng bo'lsa ham chiqarish mumkin emas.
    skip_tie = skipped > 0 and skipped >= max_votes

    if not voting["runoff"] and (candidate_tie or skip_tie):
        if skip_tie and not candidate_tie:
            tie_text = t(
                lang,
                "vote_tie_skip",
                tied=tied,
                results=results,
                skipped=skipped,
                top_votes=max_votes,
            )
            revote_candidates = list(voting["candidates"])
        else:
            tie_text = t(lang, "vote_tie", tied=tied, results=results)
            revote_candidates = top
        await show_voting_result(chat_id, voting, tie_text)
        await start_voting(
            chat_id,
            revote_candidates,
            runoff=True,
            initiator=voting.get("initiator"),
        )
        return

    if candidate_tie or skip_tie:
        # Ikkinchi marta ham tenglik: hech kim chiqarilmaydi, navbatdagi raund.
        await advance_round(chat_id, game, voting, t(lang, "vote_tie_again", results=results))
        return

    loser = top[0]
    tie_note = ""

    game["voting"] = None
    loser_name = game["players"][loser]
    game["eliminated"][loser] = loser_name

    result_text = t(
        lang,
        "eliminated",
        name=esc(loser_name),
        results=results,
        tie_note=tie_note,
    )
    await show_voting_result(chat_id, voting, result_text)

    try:
        await send_full_card(
            loser,
            game,
            loser,
            langs.card_lang(loser, chat_id),
        )
    except (TelegramBadRequest, TelegramForbiddenError) as exc:
        print(f"Chiqarilgan karta yuborish xatosi: {exc}")

    await advance_round(chat_id, game, voting, result_text, show_notice=False)


async def advance_after_skip(chat_id: int, game: dict, voting: dict) -> None:
    """Hamma ovoz berishni o'tkazib yuborsa: hech kim chiqmaydi, yangi raund boshlanadi."""
    await advance_round(
        chat_id,
        game,
        voting,
        t(group_lang(chat_id), "vote_skipped"),
    )


async def begin_vote(chat_id: int, uid: int) -> bool:
    game = games.get(chat_id)
    lang = group_lang(chat_id)
    if not game or not game["started"] or game["finished"]:
        return False
    if game.get("voting"):
        return False
    if game.get("vote_lock"):
        return False
    if uid not in game["players"] or uid in game["eliminated"]:
        return False

    alive = alive_ids(game)
    if len(alive) <= game["places"]:
        await finish_game(chat_id, game)
        return True

    game["vote_lock"] = True
    try:
        await start_voting(chat_id, alive, initiator=uid)
    finally:
        game["vote_lock"] = False
    return True


@dp.callback_query(F.data.startswith("sv:"))
async def cb_start_vote(call: CallbackQuery) -> None:
    parts = call.data.split(":")
    lang = group_lang(call.message.chat.id) if call.message else "uz"
    if len(parts) != 4:
        await call.answer(t(lang, "invalid_button"), show_alert=True)
        return
    try:
        chat_id = int(parts[1])
        round_no = int(parts[3])
    except ValueError:
        await call.answer(t(lang, "invalid_button"), show_alert=True)
        return

    async with game_lock(chat_id):
        game = games.get(chat_id)
        lang = group_lang(chat_id)
        if not game or game["token"] != parts[2]:
            await call.answer(t(lang, "stale_button"), show_alert=True)
            return
        if not game["started"] or game["finished"]:
            await call.answer(t(lang, "game_not_active"), show_alert=True)
            return
        if not await can_control(chat_id, game, call.from_user.id):
            await call.answer(t(lang, "only_creator"), show_alert=True)
            return
        if game["round"] != round_no:
            await call.answer(t(lang, "stale_button"), show_alert=True)
            return
        if game.get("voting"):
            await call.answer(t(lang, "vote_already"), show_alert=True)
            return
        if game.get("vote_lock"):
            await call.answer(t(lang, "vote_lock_wait"), show_alert=True)
            return
        if call.from_user.id not in game["players"] or call.from_user.id in game["eliminated"]:
            await call.answer(t(lang, "vote_only_alive"), show_alert=True)
            return

        started = await begin_vote(chat_id, call.from_user.id)
        if not started:
            await call.answer(t(lang, "game_not_active"), show_alert=True)
            return
        await call.answer(t(lang, "vote_started_alert"))


@dp.message(Command("vote"))
async def cmd_vote(message: Message) -> None:
    if message.chat.type == "private":
        await message.answer(t(user_lang(message.from_user.id), "private_only"))
        return

    chat_id = message.chat.id
    lang = group_lang(chat_id)
    game = games.get(chat_id)
    if not game or not game["started"] or game["finished"]:
        await message.answer(t(lang, "game_not_active"))
        return
    if not await can_control(chat_id, game, message.from_user.id):
        await message.answer(t(lang, "only_creator"))
        return
    if game.get("voting"):
        await message.answer(t(lang, "vote_already"))
        return
    if game.get("vote_lock"):
        await message.answer(t(lang, "vote_lock_wait"))
        return
    if message.from_user.id not in game["players"] or message.from_user.id in game["eliminated"]:
        await message.answer(t(lang, "vote_only_alive"))
        return

    await begin_vote(chat_id, message.from_user.id)


@dp.callback_query(F.data.startswith("vote:"))
async def cb_vote(call: CallbackQuery) -> None:
    parts = call.data.split(":")
    lang = group_lang(call.message.chat.id) if call.message else "uz"
    if len(parts) != 4:
        await call.answer(t(lang, "invalid_button"), show_alert=True)
        return
    try:
        chat_id = int(parts[1])
        target = int(parts[3])
    except ValueError:
        await call.answer(t(lang, "invalid_button"), show_alert=True)
        return

    # Bir vaqtda bosilgan tugmalar navbat bilan qayta ishlanadi.
    async with game_lock(chat_id):
        game = games.get(chat_id)
        lang = group_lang(chat_id)
        if not game or game["finished"]:
            await call.answer(t(lang, "game_not_active"), show_alert=True)
            return
        voting = game.get("voting")
        if not voting or voting["token"] != parts[2]:
            await call.answer(t(lang, "vote_expired"), show_alert=True)
            return
        if voting["finalizing"]:
            await call.answer(t(lang, "vote_finalizing"), show_alert=True)
            return

        uid = call.from_user.id
        if uid not in game["players"] or uid in game["eliminated"]:
            await call.answer(t(lang, "vote_only_alive"), show_alert=True)
            return
        if target not in voting["candidates"]:
            await call.answer(t(lang, "vote_not_candidate"), show_alert=True)
            return

        voting["votes"][uid] = target
        voting.setdefault("skips", set()).discard(uid)
        await call.answer(t(lang, "vote_accepted"))
        await refresh_voting(chat_id, game, voting)

        total = len(alive_ids(game))
        if len(voting["votes"]) + len(voting["skips"]) >= total:
            if voting["votes"]:
                await finalize_voting(chat_id)
            else:
                await advance_after_skip(chat_id, game, voting)


@dp.callback_query(F.data.startswith("voteend:"))
async def cb_voteend(call: CallbackQuery) -> None:
    parts = call.data.split(":")
    lang = group_lang(call.message.chat.id) if call.message else "uz"
    if len(parts) != 3:
        await call.answer(t(lang, "invalid_button"), show_alert=True)
        return
    try:
        chat_id = int(parts[1])
    except ValueError:
        await call.answer(t(lang, "invalid_button"), show_alert=True)
        return

    async with game_lock(chat_id):
        game = games.get(chat_id)
        lang = group_lang(chat_id)
        if not game or game["finished"]:
            await call.answer(t(lang, "game_not_active"), show_alert=True)
            return
        if not await can_control(chat_id, game, call.from_user.id):
            await call.answer(t(lang, "only_creator"), show_alert=True)
            return
        voting = game.get("voting")
        if not voting or voting["token"] != parts[2]:
            await call.answer(t(lang, "vote_expired"), show_alert=True)
            return
        if voting["finalizing"]:
            await call.answer(t(lang, "vote_finalizing"), show_alert=True)
            return
        if call.from_user.id not in game["players"] or call.from_user.id in game["eliminated"]:
            await call.answer(t(lang, "vote_only_alive_end"), show_alert=True)
            return
        if not voting["votes"]:
            await call.answer(t(lang, "vote_no_votes"), show_alert=True)
            return

        await call.answer(t(lang, "vote_finalizing"))
        await finalize_voting(chat_id)


@dp.callback_query(F.data.startswith("voteskip:"))
async def cb_voteskip(call: CallbackQuery) -> None:
    parts = call.data.split(":")
    lang = group_lang(call.message.chat.id) if call.message else "uz"
    if len(parts) != 3:
        await call.answer(t(lang, "invalid_button"), show_alert=True)
        return
    try:
        chat_id = int(parts[1])
    except ValueError:
        await call.answer(t(lang, "invalid_button"), show_alert=True)
        return

    async with game_lock(chat_id):
        game = games.get(chat_id)
        lang = group_lang(chat_id)
        if not game or game["finished"]:
            await call.answer(t(lang, "game_not_active"), show_alert=True)
            return
        voting = game.get("voting")
        if not voting or voting["token"] != parts[2]:
            await call.answer(t(lang, "vote_expired"), show_alert=True)
            return
        if voting["finalizing"]:
            await call.answer(t(lang, "vote_finalizing"), show_alert=True)
            return
        if call.from_user.id not in game["players"] or call.from_user.id in game["eliminated"]:
            await call.answer(t(lang, "vote_only_alive"), show_alert=True)
            return

        uid = call.from_user.id
        voting.setdefault("skips", set())
        if uid in voting["skips"]:
            await call.answer(t(lang, "vote_skip_already"))
            return

        voting["skips"].add(uid)
        voting["votes"].pop(uid, None)

        total = len(alive_ids(game))
        if len(voting["votes"]) + len(voting["skips"]) >= total:
            await call.answer(t(lang, "vote_skip_alert"))
            if voting["votes"]:
                await finalize_voting(chat_id)
            else:
                await advance_after_skip(chat_id, game, voting)
            return

        await refresh_voting(chat_id, game, voting)
        await call.answer(t(lang, "vote_skip_wait"))


# ---------------------------------------------------------------- STATUS / END

@dp.message(Command("status"))
async def cmd_status(message: Message) -> None:
    if message.chat.type == "private":
        await message.answer(t(user_lang(message.from_user.id), "private_only"))
        return

    chat_id = message.chat.id
    lang = group_lang(chat_id)
    game = games.get(chat_id)
    if not game:
        await message.answer(t(lang, "no_game_end"))
        return

    if not game["started"] and not game["finished"]:
        names = names_html(list(game["players"].values())) or t(lang, "no_players")
        await message.answer(
            t(lang, "status_lobby", count=len(game["players"]), names=names)
        )
        return

    alive = alive_names(game)
    text = t(
        lang,
        "status_game",
        round=game["round"],
        places=game["places"],
        alive_count=len(alive),
        names=names_html(alive) or t(lang, "no_players"),
    )
    if game["eliminated"]:
        text += t(
            lang,
            "status_eliminated",
            names=names_html(list(game["eliminated"].values())),
        )
    if game.get("voting"):
        text += t(lang, "status_voting")
    if game["finished"]:
        text += t(lang, "status_finished")

    await message.answer(text)


@dp.message(Command("endgame"))
async def cmd_endgame(message: Message) -> None:
    if message.chat.type == "private":
        await message.answer(t(user_lang(message.from_user.id), "private_only"))
        return

    lang = group_lang(message.chat.id)
    game = games.get(message.chat.id)
    if not game:
        await message.answer(t(lang, "no_game_end"))
        return
    if not await can_control(message.chat.id, game, message.from_user.id):
        await message.answer(t(lang, "only_creator"))
        return

    game["started"] = False
    game["finished"] = True
    game["voting"] = None
    await message.answer(t(lang, "endgame"))


# ---------------------------------------------------------------- ISHGA TUSHIRISH

async def main() -> None:
    global bot, BOT_USERNAME

    if not TOKEN or TOKEN.startswith("SHU_YERGA") or TOKEN == "TOKEN":
        print("❌ Token topilmadi. config.py ichida token o'zgaruvchisiga tokenni qo'ying.")
        return

    langs.load_settings()

    try:
        bot = Bot(
            token=TOKEN,
            default=DefaultBotProperties(parse_mode=ParseMode.HTML),
        )
    except TokenValidationError:
        print("❌ Token formati noto'g'ri. BotFather bergan tokenni tekshiring.")
        return

    try:
        me = await bot.get_me()
        BOT_USERNAME = me.username
        print(f"✅ BunkerUz ishga tushdi: @{BOT_USERNAME}")
        await dp.start_polling(bot)
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
