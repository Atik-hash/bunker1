"""BunkerUz uchun webhook server (Render / Koyeb kabi bepul hostinglar).

Bu fayl botni polling o'rniga webhook rejimida ishga tushiradi:
Telegram yangilanishlarni HTTPS orqali shu serverga yuboradi, server esa
darhol 200 javob qaytarib, update'ni fonda qayta ishlaydi.

Ishga tushirish:
    python server.py

Kerakli environment o'zgaruvchilari:
    BOT_TOKEN       — Telegram bot tokeni (config.py emas!)
    PUBLIC_URL      — tashqi manzil, masalan https://bunkeruz.onrender.com
                      (Render'da RENDER_EXTERNAL_URL avtomatik beriladi)
    WEBHOOK_SECRET  — ixtiyoriy, webhook xavfsizligi uchun maxfiy so'z
    PORT            — server porti (Render avtomatik beradi)
"""

from __future__ import annotations

import os
import secrets

from aiogram import Bot
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.webhook.aiohttp_server import SimpleRequestHandler, setup_application
from aiohttp import web

import bot as game_bot
import langs

WEBHOOK_PATH = "/webhook"
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET") or secrets.token_urlsafe(32)
PORT = int(os.getenv("PORT", "8080"))


def public_url() -> str:
    """Render beradigan manzilni yoki qo'lda kiritilgan PUBLIC_URL'ni qaytaradi."""
    raw = os.getenv("PUBLIC_URL") or os.getenv("RENDER_EXTERNAL_URL") or ""
    return raw.rstrip("/")


async def on_startup(bot: Bot) -> None:
    me = await bot.get_me()
    game_bot.BOT_USERNAME = me.username

    base = public_url()
    if not base:
        raise RuntimeError(
            "PUBLIC_URL yoki RENDER_EXTERNAL_URL o'rnatilmagan. "
            "Webhook manzilini bilmasdan bot ishlamaydi."
        )

    await bot.set_webhook(
        f"{base}{WEBHOOK_PATH}",
        secret_token=WEBHOOK_SECRET,
        drop_pending_updates=True,
    )
    print(f"✅ Webhook o'rnatildi: {base}{WEBHOOK_PATH}")


async def health(request: web.Request) -> web.Response:
    return web.Response(text="BunkerUz bot ishlayapti")


def create_app() -> web.Application:
    if not game_bot.TOKEN:
        raise RuntimeError(
            "BOT_TOKEN topilmadi. Hosting sozlamalarida BOT_TOKEN environment "
            "o'zgaruvchisini qo'shing."
        )

    game_bot.bot = Bot(
        token=game_bot.TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    langs.load_settings()

    game_bot.dp.startup.register(on_startup)

    app = web.Application()
    app.router.add_get("/", health)
    app.router.add_get("/health", health)

    SimpleRequestHandler(
        dispatcher=game_bot.dp,
        bot=game_bot.bot,
        secret_token=WEBHOOK_SECRET,
        handle_in_background=True,
    ).register(app, path=WEBHOOK_PATH)

    setup_application(app, game_bot.dp, bot=game_bot.bot)
    return app


if __name__ == "__main__":
    web.run_app(create_app(), host="0.0.0.0", port=PORT)
