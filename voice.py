"""O'yin boshidagi qisqa ovozli kirish (Edge TTS)."""

from __future__ import annotations

import asyncio
import hashlib
import subprocess
import sys
import tempfile
from pathlib import Path

from data import bunker_rows, tr

try:
    import edge_tts
except ImportError:  # pragma: no cover
    edge_tts = None

try:
    from gtts import gTTS
except ImportError:  # pragma: no cover
    gTTS = None

VOICES = {
    "uz": ("uz-UZ-SardorNeural", "uz-UZ-MadinaNeural"),
    "ru": ("ru-RU-SvetlanaNeural", "ru-RU-DmitryNeural"),
}
PROJECT_DIR = Path(__file__).resolve().parent
CREATE_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)
GTTS_LANGS = {"ru": "ru"}
GTTS_CODE = (
    "from gtts import gTTS; import sys; "
    "gTTS(text=sys.argv[1], lang=sys.argv[2], timeout=15).save(sys.argv[3])"
)
CACHE_DIR = Path(tempfile.gettempdir()) / "bunkeruz_voice"
CACHE_DIR.mkdir(parents=True, exist_ok=True)


def intro_text(disaster: dict, bunker: dict, places: int, players: int, lang: str) -> str:
    title = tr(disaster["title"], lang)
    story = tr(disaster["story"], lang)
    name = tr(bunker["name"], lang)
    desc = tr(bunker["desc"], lang)
    details = "; ".join(
        f"{label}: {value}" for label, value in bunker_rows(bunker, lang)
    )

    if lang == "ru":
        return (
            f"Внимание! В мире произошла катастрофа: {title}. {story} "
            f"Вы находитесь в бункере: {name}. {desc} "
            f"Информация о бункере: {details}. "
            f"В бункере {places} мест, а игроков {players}. "
            f"Помните: мест меньше, чем людей. Начинайте обсуждение и сами решайте, когда голосовать. Удачи!"
        )
    return (
        f"Diqqat! Dunyoda falokat yuz berdi: {title}. {story} "
        f"Siz {name} bunkeridasiz. {desc} "
        f"Bunker haqida ma'lumot: {details}. "
        f"Bunkerda {places} ta joy, o'yinchilar soni {players} ta. "
        f"Esda tuting: joy odamdan kam. Muhokamani boshlang va qachon ovoz berishni o'zingiz hal qiling. Omad!"
    )


def short_intro_text(disaster: dict, bunker: dict, places: int, players: int, lang: str) -> str:
    title = tr(disaster["title"], lang)
    name = tr(bunker["name"], lang)
    if lang == "ru":
        return (
            f"Внимание! Катастрофа: {title}. Вы в бункере: {name}. "
            f"Мест: {places}, игроков: {players}. Начинайте обсуждение!"
        )
    return (
        f"Diqqat! Falokat: {title}. Siz {name} bunkeridasiz. "
        f"Joylar: {places}, o'yinchilar: {players}. Muhokamani boshlang!"
    )


async def make_intro_voice(
    disaster: dict,
    bunker: dict,
    places: int,
    players: int,
    lang: str = "uz",
) -> Path | None:
    """MP3 fayl qaytaradi. Xatolik bo'lsa None."""
    if edge_tts is None and gTTS is None:
        return None

    text = intro_text(disaster, bunker, places, players, lang)
    digest = hashlib.sha1(f"{lang}:{text}".encode("utf-8")).hexdigest()
    path = CACHE_DIR / f"intro_v2_{digest}.mp3"
    if path.exists() and path.stat().st_size > 1000:
        return path

    voices = VOICES.get(lang, VOICES["uz"])
    short_text = short_intro_text(disaster, bunker, places, players, lang)

    # 1) To'liq hikoya: avval Edge TTS.
    if await _try_edge_voice(text, voices, path):
        return path

    # 2) To'liq hikoya uchun Google TTS zaxirasi (rus tili).
    if await _try_gtts(text, lang, path):
        return path

    # 3) Edge TTS bilan qisqa variant.
    if await _try_edge_voice(short_text, voices, path):
        print("⚠️ To'liq ovoz chiqmadi, qisqa variant yuborildi.")
        return path

    # 4) Qisqa variant ham Google TTS orqali.
    if await _try_gtts(short_text, lang, path):
        print("⚠️ To'liq ovoz chiqmadi, qisqa variant yuborildi.")
        return path

    return None


async def _try_edge_voice(text: str, voices: tuple[str, ...], path: Path) -> bool:
    if edge_tts is None:
        return False
    for voice in voices:
        try:
            path.unlink(missing_ok=True)
        except OSError:
            pass
        args = [
            sys.executable,
            "-m",
            "edge_tts",
            "--voice",
            voice,
            "--text",
            text,
            "--write-media",
            str(path),
        ]
        ok = await _run_process(args, timeout=25, label=f"Edge TTS ({voice})")
        if ok and path.exists() and path.stat().st_size > 1000:
            return True
        try:
            path.unlink(missing_ok=True)
        except OSError:
            pass
    return False


async def _try_gtts(text: str, lang: str, path: Path) -> bool:
    if gTTS is None or lang not in GTTS_LANGS:
        return False
    try:
        path.unlink(missing_ok=True)
    except OSError:
        pass
    args = [
        sys.executable,
        "-c",
        GTTS_CODE,
        text,
        GTTS_LANGS[lang],
        str(path),
    ]
    ok = await _run_process(args, timeout=30, label="Google TTS")
    if ok and path.exists() and path.stat().st_size > 1000:
        print("⚠️ Edge TTS ishlamadi, Google TTS ishlatildi.")
        return True
    try:
        path.unlink(missing_ok=True)
    except OSError:
        pass
    return False


async def _run_process(args: list[str], timeout: float, label: str) -> bool:
    """Og'ir/uzilishi mumkin bo'lgan TTS jarayonini qat'iy taym-aut bilan ishga tushiradi."""
    try:
        process = await asyncio.create_subprocess_exec(
            *args,
            cwd=str(PROJECT_DIR),
            stdout=asyncio.subprocess.DEVNULL,
            stderr=asyncio.subprocess.DEVNULL,
            creationflags=CREATE_NO_WINDOW,
        )
    except Exception as exc:
        print(f"⚠️ {label} jarayonini ishga tushirib bo'lmadi: {exc}")
        return False

    try:
        await asyncio.wait_for(process.wait(), timeout=timeout)
    except asyncio.TimeoutError:
        print(f"⚠️ {label} {timeout:.0f}s ichida javob bermadi, to'xtatildi.")
        try:
            process.kill()
        except ProcessLookupError:
            pass
        try:
            await asyncio.wait_for(process.wait(), timeout=5)
        except Exception:
            pass
        return False
    except Exception as exc:
        print(f"⚠️ {label} xatosi: {exc}")
        return False

    return process.returncode == 0
