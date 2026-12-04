"""BunkerUz kartalarini PNG rasm sifatida chizish."""

from __future__ import annotations

import io
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from data import CARD_FIELD_KEYS, CARD_LABELS, bunker_rows, tr

WIDTH = 1080
HEIGHT = 1500
CARD_HEIGHT = 1840
MARGIN = 50
PORTRAIT_TOP = 224
PORTRAIT_BOTTOM = 520
FIELDS_TOP = 548

BASE_DIR = Path(__file__).resolve().parent
FONT_DIR = BASE_DIR / "fonts"
FONT_REGULAR = Path(r"C:\Windows\Fonts\arial.ttf")
FONT_BOLD = Path(r"C:\Windows\Fonts\arialbd.ttf")
FONT_REGULAR_FALLBACKS = [
    FONT_DIR / "DejaVuSans.ttf",
    BASE_DIR / "DejaVuSans.ttf",
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
    Path(r"C:\Windows\Fonts\segoeui.ttf"),
    Path(r"C:\Windows\Fonts\calibri.ttf"),
]
FONT_BOLD_FALLBACKS = [
    FONT_DIR / "DejaVuSans-Bold.ttf",
    BASE_DIR / "DejaVuSans-Bold.ttf",
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
    Path(r"C:\Windows\Fonts\segoeuib.ttf"),
    Path(r"C:\Windows\Fonts\calibrib.ttf"),
]


def _font_path(bold: bool) -> str:
    path = FONT_BOLD if bold else FONT_REGULAR
    if path.exists():
        return str(path)
    fallbacks = FONT_BOLD_FALLBACKS if bold else FONT_REGULAR_FALLBACKS
    for fallback in fallbacks:
        if fallback.exists():
            return str(fallback)
    return str(path)


@lru_cache(maxsize=128)
def _font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    try:
        return ImageFont.truetype(_font_path(bold), size)
    except OSError:
        return ImageFont.load_default()


def _gradient_background(height: int = HEIGHT) -> Image.Image:
    image = Image.new("RGBA", (WIDTH, height), "#080d1a")
    draw = ImageDraw.Draw(image)
    top = (10, 17, 38)
    bottom = (4, 7, 17)
    for y in range(height):
        ratio = y / max(1, height - 1)
        color = tuple(int(top[i] + (bottom[i] - top[i]) * ratio) for i in range(3))
        draw.line([(0, y), (WIDTH, y)], fill=color + (255,))

    # Mayda yulduzlar / dekorativ nuqtalar.
    dots = [
        (120, 90, 3), (930, 70, 2), (870, 190, 3), (190, 210, 2),
        (990, 320, 2), (60, 420, 2), (1020, 610, 3), (70, 780, 3),
        (1010, 980, 2), (80, 1170, 2), (960, 1310, 3), (180, 1400, 2),
    ]
    for x, y, r in dots:
        draw.ellipse((x - r, y - r, x + r, y + r), fill=(255, 209, 102, 90))

    overlay = Image.new("RGBA", (WIDTH, height), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    od.ellipse((-220, -260, 470, 430), fill=(255, 184, 77, 22))
    od.ellipse((760, 1180, 1320, 1720), fill=(70, 190, 255, 22))
    image = Image.alpha_composite(image, overlay)
    return image


def _fit_font(
    draw: ImageDraw.ImageDraw,
    text: str,
    max_width: int,
    start: int,
    minimum: int,
    bold: bool = False,
) -> ImageFont.FreeTypeFont:
    for size in range(start, minimum - 1, -1):
        font = _font(size, bold)
        if draw.textlength(text, font=font) <= max_width:
            return font
    return _font(minimum, bold)


def _wrap_lines(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.FreeTypeFont,
    max_width: int,
) -> list[str]:
    words = text.split()
    if not words:
        return ["—"]
    lines: list[str] = []
    current = words[0]
    for word in words[1:]:
        candidate = f"{current} {word}"
        if draw.textlength(candidate, font=font) <= max_width:
            current = candidate
        else:
            lines.append(current)
            current = word
    lines.append(current)
    return lines


def _both_languages(value) -> str:
    """Kartaning ikki tilidagi matnini birlashtirib, kalit so'zlarni topish uchun ishlatadi."""
    return f"{tr(value, 'uz')} {tr(value, 'ru')}".lower()


def _card_traits(card: dict) -> dict:
    gender = _both_languages(card.get("age_gender", ""))
    health = _both_languages(card.get("health", ""))
    profession = _both_languages(card.get("profession", ""))

    female = "ayol" in gender or "женщин" in gender
    no_leg = any(
        word in health
        for word in (
            "oyog'i yo'q", "oyog’i yo'q", "nogiron", "shol",
            "ноги нет", "хром", "травма ноги",
        )
    )
    no_arm = any(
        word in health
        for word in (
            "qo'li yo'q", "qo’li yo'q", "qoli yo'q", "руки нет", "травма руки",
        )
    )
    both_legs = "ikkala oyog'i" in health or "обеих ног" in health

    if "askar" in profession or "воен" in profession:
        role = "soldier"
    elif "bog'bon" in profession or "bog’bon" in profession or "садовник" in profession:
        role = "gardener"
    elif any(word in profession for word in ("shifokor", "hamshira", "врач", "медсестра")):
        role = "doctor"
    elif any(word in profession for word in ("oshpaz", "novvoy", "кондитер", "повар", "пекарь")):
        role = "chef"
    elif any(word in profession for word in ("quruvchi", "me'mor", "строитель", "архитектор")):
        role = "builder"
    elif any(word in profession for word in ("o't o'chiruvchi", "пожарный")):
        role = "firefighter"
    elif any(word in profession for word in ("politsiyachi", "qo'riqchi", "полицейский", "охранник")):
        role = "police"
    else:
        role = "civil"

    return {
        "female": female,
        "no_leg": no_leg,
        "no_arm": no_arm,
        "both_legs": both_legs,
        "role": role,
    }


def _portrait_labels(traits: dict, lang: str) -> str:
    if lang == "ru":
        parts = ["ЖЕНЩИНА" if traits["female"] else "МУЖЧИНА"]
        roles = {
            "soldier": "ВОЕННЫЙ", "gardener": "САДОВНИК", "doctor": "ВРАЧ",
            "chef": "ПОВАР", "builder": "СТРОИТЕЛЬ", "firefighter": "ПОЖАРНЫЙ",
            "police": "ПОЛИЦЕЙСКИЙ", "civil": "ГРАЖДАНСКИЙ",
        }
        parts.append(roles[traits["role"]])
        if traits["no_leg"]:
            parts.append("ОБЕ БЕЗ НОГ" if traits["both_legs"] else "БЕЗ НОГИ")
        if traits["no_arm"]:
            parts.append("БЕЗ РУКИ")
    else:
        parts = ["AYOL" if traits["female"] else "ERKAK"]
        roles = {
            "soldier": "ASKAR", "gardener": "BOG'BON", "doctor": "SHIFOKOR",
            "chef": "OSHPAZ", "builder": "QURUVCHI", "firefighter": "O'T O'CHIRUVCHI",
            "police": "POLITSIYACHI", "civil": "FUQARO",
        }
        parts.append(roles[traits["role"]])
        if traits["no_leg"]:
            parts.append("IKKALA OYOG'I YO'Q" if traits["both_legs"] else "BITTA OYOG'I YO'Q")
        if traits["no_arm"]:
            parts.append("BITTA QOLI YO'Q")
    return "  •  ".join(parts)


def _blend(c1: tuple, c2: tuple, t: float) -> tuple:
    return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(4))


def _draw_person(draw: ImageDraw.ImageDraw, card: dict, lang: str) -> None:
    """Kartaga qarab jins, nogironlik va kasbni aks ettiruvchi portret chizadi."""
    traits = _card_traits(card)
    cx = WIDTH // 2
    top = PORTRAIT_TOP
    bottom = PORTRAIT_BOTTOM
    ground = bottom - 34

    skin = (236, 194, 156, 255)
    skin_shadow = (206, 156, 120, 255)
    hair = (54, 40, 34, 255) if not traits["female"] else (74, 46, 38, 255)
    dark = (28, 38, 56, 255)
    steel = (176, 190, 210, 255)
    gold = (255, 209, 102, 255)
    shadow = (10, 14, 24, 90)

    role_colors = {
        "soldier": ((88, 112, 72, 255), (56, 76, 48, 255), (72, 94, 60, 255)),
        "gardener": ((112, 150, 86, 255), (70, 104, 58, 255), (88, 122, 68, 255)),
        "doctor": ((236, 242, 248, 255), (196, 214, 232, 255), (220, 232, 244, 255)),
        "chef": ((244, 246, 250, 255), (204, 212, 224, 255), (226, 232, 240, 255)),
        "builder": ((232, 174, 62, 255), (176, 122, 40, 255), (206, 150, 52, 255)),
        "firefighter": ((188, 66, 56, 255), (128, 42, 36, 255), (160, 54, 46, 255)),
        "police": ((62, 92, 150, 255), (40, 62, 108, 255), (52, 78, 130, 255)),
        "civil": ((96, 116, 156, 255), (62, 80, 118, 255), (80, 100, 138, 255)),
    }
    coat, coat_dark, sleeves = role_colors[traits["role"]]

    # Fon yorug'ligi va soyalar.
    draw.ellipse((cx - 170, top + 8, cx + 170, bottom - 8), fill=(92, 170, 255, 16))
    draw.ellipse((cx - 120, top + 18, cx + 120, bottom - 36), fill=(255, 214, 140, 12))
    draw.ellipse((cx - 95, ground - 8, cx + 95, ground + 18), fill=shadow)
    draw.line((MARGIN + 30, ground, WIDTH - MARGIN - 30, ground), fill=(120, 140, 170, 120), width=3)

    # Soch (orqa qatlam).
    if traits["female"]:
        draw.ellipse((cx - 52, top + 24, cx + 52, top + 136), fill=hair)
        draw.rounded_rectangle((cx - 56, top + 74, cx - 24, top + 150), radius=14, fill=hair)
        draw.rounded_rectangle((cx + 24, top + 74, cx + 56, top + 150), radius=14, fill=hair)
    else:
        draw.ellipse((cx - 40, top + 28, cx + 40, top + 78), fill=hair)

    # Bo'yin.
    draw.rounded_rectangle((cx - 16, top + 104, cx + 16, top + 136), radius=8, fill=skin_shadow)
    draw.rounded_rectangle((cx - 14, top + 102, cx + 14, top + 132), radius=8, fill=skin)

    # Yuz.
    draw.ellipse((cx - 38, top + 40, cx + 38, top + 116), fill=skin, outline=(176, 132, 104, 255), width=2)
    draw.arc((cx - 30, top + 48, cx + 30, top + 108), 20, 160, fill=(255, 236, 220, 120), width=2)
    # Qoshlar, ko'zlar, burun, lab.
    draw.line((cx - 22, top + 70, cx - 10, top + 66), fill=(86, 62, 52, 255), width=3)
    draw.line((cx + 10, top + 66, cx + 22, top + 70), fill=(86, 62, 52, 255), width=3)
    for ex in (-14, 14):
        draw.ellipse((cx + ex - 5, top + 74, cx + ex + 5, top + 82), fill=(252, 252, 252, 255))
        draw.ellipse((cx + ex - 2, top + 76, cx + ex + 2, top + 80), fill=(48, 70, 92, 255))
    draw.line((cx, top + 78, cx - 3, top + 92), fill=(178, 132, 108, 255), width=2)
    draw.arc((cx - 10, top + 90, cx + 10, top + 104), 20, 160, fill=(156, 86, 82, 255), width=2)
    if traits["female"]:
        draw.arc((cx - 11, top + 94, cx + 11, top + 104), 200, 340, fill=(196, 96, 112, 255), width=2)

    # Kiyim tanasi.
    shoulder = 66
    waist = 54 if traits["female"] else 72
    hip = 58 if traits["female"] else 68
    body_top = top + 128
    body_bottom = top + 228
    torso = [
        (cx - shoulder, body_top),
        (cx + shoulder, body_top),
        (cx + waist, body_top + 38),
        (cx + hip, body_bottom),
        (cx - hip, body_bottom),
        (cx - waist, body_top + 38),
    ]
    draw.polygon(torso, fill=coat, outline=steel)
    # Yaka/soyalar.
    draw.polygon([(cx, body_top + 8), (cx - 18, body_top), (cx + 18, body_top)], fill=coat_dark)
    draw.line((cx, body_top + 10, cx, body_bottom - 8), fill=(255, 255, 255, 28), width=2)
    draw.line((cx - waist + 8, body_top + 42, cx - hip + 8, body_bottom), fill=(0, 0, 0, 28), width=2)

    # Qo'llar.
    def draw_arm(side: int, missing: bool) -> None:
        # side: -1 left, +1 right
        sx = cx + side * 56
        sy = body_top + 14
        ex = cx + side * (88 if not missing else 72)
        ey = body_top + (88 if not missing else 34)
        mx = cx + side * 74
        my = body_top + 44
        draw.line((sx, sy, mx, my), fill=sleeves, width=20)
        draw.line((mx, my, ex, ey), fill=sleeves, width=18)
        draw.ellipse((sx - 10, sy - 10, sx + 10, sy + 10), fill=coat_dark)
        if missing:
            # Yeng uchi yopiq.
            draw.ellipse((ex - 12, ey - 10, ex + 12, ey + 12), fill=coat_dark, outline=steel)
            draw.line((ex - 8, ey + 2, ex + 8, ey + 2), fill=(0, 0, 0, 35), width=2)
        else:
            draw.ellipse((ex - 11, ey - 8, ex + 11, ey + 14), fill=skin)

    draw_arm(-1, traits["no_arm"])
    draw_arm(+1, False)

    # Oyoqlar / protez / nogironlik.
    pants = (52, 62, 82, 255)
    shoe = (34, 40, 54, 255)
    leg_top = body_bottom
    if traits["both_legs"]:
        # Nogironlar aravachasi (soddalashtirilgan, realistik belgilar bilan).
        draw.rounded_rectangle((cx - 62, leg_top - 6, cx + 62, leg_top + 24), radius=10, fill=(72, 86, 108, 255), outline=steel)
        draw.line((cx - 72, leg_top + 10, cx - 72, ground), fill=steel, width=6)
        draw.line((cx + 72, leg_top + 10, cx + 72, ground), fill=steel, width=6)
        draw.ellipse((cx - 96, ground - 34, cx - 36, ground + 26), outline=steel, width=7)
        draw.ellipse((cx + 36, ground - 34, cx + 96, ground + 26), outline=steel, width=7)
        draw.ellipse((cx - 76, ground - 14, cx - 56, ground + 6), outline=(120, 140, 170, 255), width=3)
        draw.ellipse((cx + 56, ground - 14, cx + 76, ground + 6), outline=(120, 140, 170, 255), width=3)
    elif traits["no_leg"]:
        # Bitta oyoq + hassa.
        draw.line((cx + 24, leg_top, cx + 30, ground - 10), fill=pants, width=22)
        draw.rounded_rectangle((cx + 16, ground - 12, cx + 58, ground + 4), radius=6, fill=shoe)
        draw.line((cx - 68, top + 150, cx - 50, ground + 2), fill=(176, 132, 78, 255), width=8)
        draw.line((cx - 54, ground + 2, cx - 78, ground + 2), fill=(120, 92, 60, 255), width=6)
        draw.line((cx - 54, ground + 2, cx - 40, ground + 2), fill=(120, 92, 60, 255), width=6)
        draw.rounded_rectangle((cx - 80, top + 176, cx - 34, top + 186), radius=4, fill=(130, 98, 66, 255))
        # Bo'sh oyoq joyi aniq ko'rinsin.
        draw.text((cx - 132, ground - 34), "Ø" , font=_font(28, True), fill=(255, 120, 120, 210))
    else:
        for side in (-1, 1):
            x = cx + side * 24
            x2 = cx + side * 30
            draw.line((x, leg_top, x2, ground - 10), fill=pants, width=22)
            draw.rounded_rectangle((x2 - 26 if side == -1 else x2 - 2, ground - 12, x2 + 2 if side == -1 else x2 + 26, ground + 4), radius=6, fill=shoe)

    # Kasbga xos kiyim/jihoz.
    role = traits["role"]
    if role == "soldier":
        draw.rounded_rectangle((cx - 44, top + 20, cx + 44, top + 48), radius=6, fill=(74, 92, 58, 255), outline=(120, 140, 100, 255))
        draw.rectangle((cx - 6, top + 26, cx + 6, top + 44), fill=(96, 118, 76, 255))
        draw.rectangle((cx - 66, body_top + 18, cx - 22, body_top + 30), fill=gold)
        draw.rectangle((cx + 22, body_top + 18, cx + 66, body_top + 30), fill=gold)
        # qurol (ko'rgazmali)
        draw.line((cx + 92, body_top + 34, cx + 168, body_top + 92), fill=(52, 58, 66, 255), width=10)
        draw.rounded_rectangle((cx + 132, body_top + 78, cx + 170, body_top + 100), radius=4, fill=(92, 70, 52, 255))
    elif role == "gardener":
        draw.pieslice((cx - 58, top + 10, cx + 58, top + 92), 180, 360, fill=(186, 146, 86, 255), outline=(130, 96, 54, 255))
        draw.rectangle((cx - 72, top + 52, cx + 72, top + 64), fill=(170, 126, 72, 255))
        # ketmon
        draw.line((cx + 92, top + 206, cx + 150, ground - 8), fill=(146, 98, 56, 255), width=9)
        draw.polygon([(cx + 132, ground - 10), (cx + 174, ground - 10), (cx + 160, ground + 18), (cx + 124, ground + 8)], fill=steel)
    elif role == "doctor":
        draw.rectangle((cx - 10, body_top + 34, cx + 10, body_top + 78), fill=(220, 72, 72, 255))
        draw.rectangle((cx - 28, body_top + 52, cx + 28, body_top + 62), fill=(220, 72, 72, 255))
        draw.line((cx + 86, body_top + 96, cx + 132, body_top + 142), fill=(180, 190, 204, 255), width=5)
        draw.ellipse((cx + 126, body_top + 136, cx + 150, body_top + 160), outline=(180, 190, 204, 255), width=4)
    elif role == "chef":
        draw.ellipse((cx - 44, top + 8, cx + 44, top + 54), fill=(248, 250, 255, 255), outline=(210, 220, 232, 255))
        draw.rounded_rectangle((cx - 34, top + 42, cx + 34, top + 64), radius=8, fill=(248, 250, 255, 255), outline=(210, 220, 232, 255))
        draw.rounded_rectangle((cx + 102, body_top + 118, cx + 150, body_top + 146), radius=6, fill=(170, 180, 196, 255))
    elif role in ("builder", "firefighter", "police"):
        helmet = (236, 176, 52, 255) if role == "builder" else (
            (198, 58, 50, 255) if role == "firefighter" else (44, 68, 120, 255)
        )
        draw.pieslice((cx - 44, top + 18, cx + 44, top + 96), 180, 360, fill=helmet, outline=(240, 240, 245, 180))
        draw.rectangle((cx - 54, top + 60, cx + 54, top + 72), fill=helmet)
        if role == "builder":
            draw.rounded_rectangle((cx + 110, body_top + 110, cx + 156, body_top + 140), radius=5, fill=(120, 128, 140, 255))
        if role == "police":
            draw.ellipse((cx - 8, body_top + 36, cx + 8, body_top + 52), fill=gold)
        if role == "firefighter":
            draw.line((cx - 66, body_top + 56, cx + 66, body_top + 56), fill=(255, 220, 120, 255), width=4)

    # Nogironlik belgisi (qo'l yo'q bo'lsa) aniq ko'rsatkich.
    if traits["no_arm"]:
        draw.text((WIDTH - MARGIN - 78, body_top + 120), "Ø" , font=_font(28, True), fill=(255, 120, 120, 210))

    label = _portrait_labels(traits, lang)
    label_font = _fit_font(draw, label, WIDTH - 2 * MARGIN - 52, 23, 15, True)
    draw.rounded_rectangle((MARGIN + 18, bottom - 46, WIDTH - MARGIN - 18, bottom - 12), radius=10, fill=(16, 24, 44, 190), outline=(70, 92, 130, 160))
    draw.text((MARGIN + 28, bottom - 40), label, font=label_font, fill=gold)


def render_card(
    card: dict,
    player_name: str,
    lang: str = "uz",
    title: str = "",
    round_no: int | None = None,
) -> io.BytesIO:
    """Kartani PNG sifatida qaytaradi (BytesIO)."""
    image = _gradient_background(CARD_HEIGHT)
    draw = ImageDraw.Draw(image)

    gold = (255, 209, 102, 255)
    cyan = (86, 214, 255, 255)
    white = (245, 248, 255, 255)
    muted = (148, 162, 190, 255)
    panel = (20, 30, 54, 235)
    panel_border = (64, 86, 128, 170)

    # Yuqori chiziq va sarlavha.
    draw.rectangle((0, 0, WIDTH, 8), fill=gold)
    draw.text((MARGIN, 34), "BUNKER UZ", font=_font(38, True), fill=gold)
    draw.text(
        (WIDTH - MARGIN, 44),
        "MAXFIY KARTA" if lang != "ru" else "СЕКРЕТНАЯ КАРТА",
        font=_font(23, True),
        fill=muted,
        anchor="ra",
    )

    name_font = _fit_font(draw, player_name, WIDTH - 2 * MARGIN, 46, 30, True)
    draw.text((MARGIN, 95), player_name, font=name_font, fill=white)

    meta_parts = []
    if title:
        meta_parts.append(title)
    if round_no:
        meta_parts.append(("Raund " if lang != "ru" else "Раунд ") + str(round_no))
    meta = "  •  ".join(meta_parts)
    if meta:
        meta_font = _fit_font(draw, meta, WIDTH - 2 * MARGIN, 24, 18)
        draw.text((MARGIN, 158), meta, font=meta_font, fill=muted)

    draw.line((MARGIN, 205, WIDTH - MARGIN, 205), fill=(255, 255, 255, 35), width=2)

    # Karta egasining portreti: jins, sog'liq va kasb kartaga mos chiziladi.
    draw.rounded_rectangle(
        (MARGIN, PORTRAIT_TOP, WIDTH - MARGIN, PORTRAIT_BOTTOM),
        radius=22,
        fill=(11, 18, 34, 225),
        outline=(64, 86, 128, 170),
        width=2,
    )
    draw.text(
        (MARGIN + 26, PORTRAIT_TOP + 12),
        "KARTA EGASI" if lang != "ru" else "ВЛАДЕЛЕЦ КАРТЫ",
        font=_font(19, True),
        fill=gold,
    )
    _draw_person(draw, card, lang)

    y = FIELDS_TOP
    row_height = 113
    inner_width = WIDTH - 2 * MARGIN - 56
    for key in CARD_FIELD_KEYS:
        value = tr(card.get(key, "—"), lang)
        label = tr(CARD_LABELS.get(key, key), lang)

        draw.rounded_rectangle(
            (MARGIN, y, WIDTH - MARGIN, y + row_height - 9),
            radius=18,
            fill=panel,
            outline=panel_border,
            width=1,
        )
        draw.rounded_rectangle(
            (MARGIN, y + 14, MARGIN + 5, y + row_height - 23),
            radius=3,
            fill=cyan,
        )

        label_font = _font(20, True)
        draw.text((MARGIN + 26, y + 14), label.upper(), font=label_font, fill=gold)

        value_font = _fit_font(draw, value, inner_width, 31, 20)
        lines = _wrap_lines(draw, value, value_font, inner_width)
        if len(lines) > 2:
            # Juda uzun matn: shriftni yana kichraytiramiz.
            value_font = _font(20)
            lines = _wrap_lines(draw, value, value_font, inner_width)[:2]
        for index, line in enumerate(lines[:2]):
            draw.text(
                (MARGIN + 26, y + 42 + index * 27),
                line,
                font=value_font,
                fill=white,
            )
        y += row_height

    # Pastki qism.
    footer_y = CARD_HEIGHT - 82
    draw.line(
        (MARGIN, footer_y - 14, WIDTH - MARGIN, footer_y - 14),
        fill=(255, 255, 255, 35),
        width=2,
    )
    draw.text(
        (MARGIN, footer_y + 4),
        "OMON QOLISH O'YINI" if lang != "ru" else "ИГРА НА ВЫЖИВАНИЕ",
        font=_font(20, True),
        fill=muted,
    )
    draw.text(
        (WIDTH - MARGIN, footer_y + 4),
        "MAXFIY  •  СЕКРЕТНО",
        font=_font(20, True),
        fill=muted,
        anchor="ra",
    )
    draw.text(
        (WIDTH // 2, footer_y + 36),
        "◆  BUNKER UZ  ◆",
        font=_font(18, True),
        fill=(255, 209, 102, 190),
        anchor="ma",
    )

    output = io.BytesIO()
    image.convert("RGB").save(output, format="PNG", optimize=True)
    output.seek(0)
    return output

def render_bunker_image(
    bunker: dict,
    disaster: dict,
    lang: str = "uz",
    places: int = 0,
    players: int = 0,
) -> io.BytesIO:
    """Bunker va falokat haqidagi rasmli infografika."""
    image = _gradient_background()
    draw = ImageDraw.Draw(image)

    gold = (255, 209, 102, 255)
    cyan = (86, 214, 255, 255)
    white = (245, 248, 255, 255)
    muted = (148, 162, 190, 255)
    panel = (20, 30, 54, 238)
    panel_border = (64, 86, 128, 175)
    danger = (255, 112, 100, 255)

    draw.rectangle((0, 0, WIDTH, 8), fill=gold)
    draw.text((MARGIN, 34), "BUNKER UZ", font=_font(38, True), fill=gold)
    draw.text(
        (WIDTH - MARGIN, 44),
        "BUNKER HAQIDA" if lang != "ru" else "О БУНКЕРЕ",
        font=_font(23, True),
        fill=muted,
        anchor="ra",
    )

    disaster_title = tr(disaster["title"], lang)
    disaster_line = ("FALOKAT: " if lang != "ru" else "КАТАСТРОФА: ") + disaster_title
    disaster_font = _fit_font(draw, disaster_line, WIDTH - 2 * MARGIN, 27, 18, True)
    draw.text((MARGIN, 92), disaster_line, font=disaster_font, fill=danger)

    name = tr(bunker["name"], lang)
    name_font = _fit_font(draw, name, WIDTH - 2 * MARGIN, 48, 28, True)
    name_lines = _wrap_lines(draw, name, name_font, WIDTH - 2 * MARGIN)
    if len(name_lines) > 1:
        name_font = _font(34, True)
        name_lines = _wrap_lines(draw, name, name_font, WIDTH - 2 * MARGIN)[:2]
    for index, line in enumerate(name_lines[:2]):
        draw.text((MARGIN, 132 + index * (name_font.size + 4)), line, font=name_font, fill=white)

    desc = tr(bunker["desc"], lang)
    desc_font = _fit_font(draw, desc, WIDTH - 2 * MARGIN, 24, 17)
    desc_lines = _wrap_lines(draw, desc, desc_font, WIDTH - 2 * MARGIN)
    if len(desc_lines) > 2:
        desc_font = _font(18)
        desc_lines = _wrap_lines(draw, desc, desc_font, WIDTH - 2 * MARGIN)[:2]
    for index, line in enumerate(desc_lines[:2]):
        draw.text((MARGIN, 238 + index * 26), line, font=desc_font, fill=muted)

    # Bunker illyustratsiyasi.
    panel_top = 300
    panel_bottom = 555
    draw.rounded_rectangle(
        (MARGIN, panel_top, WIDTH - MARGIN, panel_bottom),
        radius=24,
        fill=(11, 18, 34, 220),
        outline=panel_border,
        width=2,
    )

    # Osmon chizig'i va yer.
    draw.line((MARGIN + 24, 500, WIDTH - MARGIN - 24, 500), fill=(48, 62, 88, 255), width=3)
    draw.ellipse((760, 322, 800, 362), fill=(255, 209, 102, 70))
    draw.ellipse((770, 332, 790, 352), fill=(255, 236, 170, 210))

    # Bunker tanasi.
    body = (255, 385, 825, 500)
    draw.rounded_rectangle((230, 343, 850, 383), radius=10, fill=(54, 64, 82, 255), outline=(105, 121, 150, 255), width=2)
    draw.rounded_rectangle(body, radius=12, fill=(53, 64, 80, 255), outline=(120, 139, 170, 255), width=3)
    draw.rectangle((250, 402, 810, 420), fill=(37, 46, 62, 255))
    draw.text((315, 452), "BUNKER", font=_font(24, True), fill=(210, 220, 238, 230))

    # Eshik.
    draw.rounded_rectangle((500, 432, 585, 500), radius=6, fill=(26, 34, 47, 255), outline=(140, 154, 180, 255), width=2)
    draw.ellipse((519, 461, 531, 473), fill=gold)
    draw.line((542, 444, 542, 488), fill=(95, 110, 135, 255), width=3)

    # Deraza va shamollatish.
    for x in (300, 680):
        draw.rounded_rectangle((x, 432, x + 54, 454), radius=4, fill=(34, 45, 61, 255), outline=(105, 121, 150, 255), width=2)
        for offset in (10, 26, 42):
            draw.line((x + offset, 436, x + offset, 450), fill=(86, 214, 255, 120), width=2)
    for x in (370, 625):
        draw.rectangle((x, 358, x + 18, 374), fill=(39, 48, 64, 255), outline=(120, 139, 170, 255))

    # Ogohlantiruvchi chiziqlar.
    for x in range(245, 805, 34):
        draw.polygon(
            [(x, 479), (x + 12, 479), (x + 24, 500), (x + 12, 500)],
            fill=(255, 209, 102, 210) if (x // 34) % 2 else (25, 30, 40, 255),
        )

    # Antenna.
    draw.line((790, 350, 842, 300), fill=(145, 160, 185, 255), width=3)
    draw.ellipse((836, 294, 848, 306), fill=danger)

    places_label = "JOYLAR" if lang != "ru" else "МЕСТ"
    players_label = "O'YINCHILAR" if lang != "ru" else "ИГРОКОВ"
    draw.text((MARGIN + 24, 520), f"{places_label}: {places}", font=_font(21, True), fill=gold)
    draw.text((WIDTH - MARGIN - 24, 520), f"{players_label}: {players}", font=_font(21, True), fill=cyan, anchor="ra")

    # Bunker xususiyatlari.
    rows = bunker_rows(bunker, lang)
    y = 580
    row_height = 90
    inner_width = WIDTH - 2 * MARGIN - 52
    for label, value in rows:
        draw.rounded_rectangle(
            (MARGIN, y, WIDTH - MARGIN, y + row_height - 8),
            radius=14,
            fill=panel,
            outline=panel_border,
            width=1,
        )
        draw.rounded_rectangle((MARGIN, y + 10, MARGIN + 5, y + row_height - 18), radius=3, fill=cyan)
        draw.text((MARGIN + 22, y + 8), label.upper(), font=_font(17, True), fill=gold)

        value_font = _fit_font(draw, value, inner_width, 25, 17)
        lines = _wrap_lines(draw, value, value_font, inner_width)
        if len(lines) > 2:
            value_font = _font(17)
            lines = _wrap_lines(draw, value, value_font, inner_width)[:2]
        for index, line in enumerate(lines[:2]):
            draw.text((MARGIN + 22, y + 33 + index * 22), line, font=value_font, fill=white)
        y += row_height

    footer_y = HEIGHT - 62
    draw.line((MARGIN, footer_y - 16, WIDTH - MARGIN, footer_y - 16), fill=(255, 255, 255, 35), width=2)
    draw.text(
        (MARGIN, footer_y),
        "OMON QOLISH O'YINI" if lang != "ru" else "ИГРА НА ВЫЖИВАНИЕ",
        font=_font(18, True),
        fill=muted,
    )
    draw.text(
        (WIDTH - MARGIN, footer_y),
        "◆ BUNKER UZ ◆",
        font=_font(18, True),
        fill=(255, 209, 102, 190),
        anchor="ra",
    )

    output = io.BytesIO()
    image.convert("RGB").save(output, format="PNG", optimize=True)
    output.seek(0)
    return output
