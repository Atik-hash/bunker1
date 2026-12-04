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


def _draw_person(draw: ImageDraw.ImageDraw, card: dict, lang: str) -> None:
    """Kartaga qarab jins, nogironlik va kasbni aks ettiruvchi oddiy portret chizadi."""
    traits = _card_traits(card)
    cx = WIDTH // 2
    top = PORTRAIT_TOP
    bottom = PORTRAIT_BOTTOM
    ground = bottom - 40

    skin = (232, 186, 148, 255)
    hair = (58, 42, 38, 255)
    dark = (31, 44, 64, 255)
    steel = (168, 183, 205, 255)
    gold = (255, 209, 102, 255)

    role_colors = {
        "soldier": ((82, 104, 66, 255), (54, 72, 44, 255)),
        "gardener": ((96, 132, 78, 255), (62, 92, 52, 255)),
        "doctor": ((228, 238, 248, 255), (190, 205, 222, 255)),
        "chef": ((238, 240, 246, 255), (198, 206, 220, 255)),
        "builder": ((224, 166, 62, 255), (176, 122, 38, 255)),
        "firefighter": ((178, 62, 54, 255), (128, 40, 34, 255)),
        "police": ((58, 86, 142, 255), (38, 60, 104, 255)),
        "civil": ((88, 106, 146, 255), (58, 74, 108, 255)),
    }
    coat, sleeves = role_colors[traits["role"]]

    # Orqa fon: yumaloq yorug'lik va yer chizig'i.
    draw.ellipse((cx - 150, top + 20, cx + 150, bottom - 22), fill=(70, 190, 255, 18))
    draw.line((MARGIN + 30, ground, WIDTH - MARGIN - 30, ground), fill=(120, 140, 170, 110), width=3)

    # Soch va bosh.
    if traits["female"]:
        draw.ellipse((cx - 46, top + 32, cx + 46, top + 130), fill=hair)
        draw.rounded_rectangle((cx - 46, top + 78, cx - 26, top + 132), radius=9, fill=hair)
        draw.rounded_rectangle((cx + 26, top + 78, cx + 46, top + 132), radius=9, fill=hair)
    else:
        draw.rounded_rectangle((cx - 37, top + 30, cx + 37, top + 72), radius=14, fill=hair)
    draw.ellipse((cx - 33, top + 46, cx + 33, top + 112), fill=skin, outline=(173, 128, 96, 255), width=2)
    draw.ellipse((cx - 14, top + 72, cx - 9, top + 77), fill=dark)
    draw.ellipse((cx + 9, top + 72, cx + 14, top + 77), fill=dark)
    draw.line((cx - 9, top + 94, cx + 9, top + 94), fill=(150, 92, 82, 255), width=2)

    # Bo'yin va kiyim.
    draw.rectangle((cx - 11, top + 108, cx + 11, top + 130), fill=skin)
    shape = [
        (cx - 60, top + 126),
        (cx + 60, top + 126),
        (cx + 68 if not traits["female"] else cx + 52, top + 222),
        (cx - 68 if not traits["female"] else cx - 52, top + 222),
    ]
    draw.polygon(shape, fill=coat, outline=steel)

    # Qo'llar: yo'q bo'lsa faqat qisqa yeng, bor bo'lsa asbob ushlaydi.
    arm_end_left = top + 160 if traits["no_arm"] else top + 204
    draw.line((cx - 54, top + 142, cx - 84, arm_end_left), fill=sleeves, width=17)
    if not traits["no_arm"]:
        draw.ellipse((cx - 94, arm_end_left - 8, cx - 74, arm_end_left + 12), fill=skin)
    draw.line((cx + 54, top + 142, cx + 86, top + 204), fill=sleeves, width=17)
    draw.ellipse((cx + 76, top + 196, cx + 96, top + 216), fill=skin)

    # Oyoqlar yoki nogironlik belgisi.
    if traits["both_legs"]:
        draw.ellipse((cx - 74, top + 214, cx + 74, ground + 12), outline=steel, width=8)
        draw.rectangle((cx - 56, top + 208, cx + 56, top + 232), fill=dark)
    elif traits["no_leg"]:
        draw.line((cx + 28, top + 216, cx + 34, ground), fill=dark, width=19)
        # Hassa (qo'shimcha tayanch).
        draw.line((cx - 62, top + 156, cx - 62, ground), fill=(198, 156, 92, 255), width=7)
        draw.line((cx - 62, top + 174, cx - 34, top + 174), fill=(198, 156, 92, 255), width=7)
    else:
        draw.line((cx - 28, top + 216, cx - 34, ground), fill=dark, width=19)
        draw.line((cx + 28, top + 216, cx + 34, ground), fill=dark, width=19)
        draw.line((cx - 48, ground, cx - 22, ground), fill=(24, 32, 46, 255), width=8)
        draw.line((cx + 22, ground, cx + 48, ground), fill=(24, 32, 46, 255), width=8)

    # Kasbga xos belgilar.
    role = traits["role"]
    if role == "soldier":
        draw.rectangle((cx - 58, top + 128, cx - 24, top + 138), fill=gold)
        draw.rectangle((cx + 24, top + 128, cx + 58, top + 138), fill=gold)
        draw.line((cx + 30, top + 146, cx + 140, top + 196), fill=(40, 46, 52, 255), width=9)
        draw.polygon(
            [(cx + 122, top + 190), (cx + 152, top + 190), (cx + 142, top + 208)],
            fill=(92, 66, 42, 255),
        )
    elif role == "gardener":
        # Ketmon: qo'ldan yergacha dasta va keng tig'.
        draw.line((cx + 88, top + 206, cx + 148, ground - 6), fill=(154, 106, 60, 255), width=8)
        draw.line((cx + 128, ground - 6, cx + 172, ground - 6), fill=steel, width=10)
        draw.polygon(
            [(cx + 134, ground - 6), (cx + 150, ground - 20), (cx + 166, ground - 6)],
            fill=steel,
        )
    elif role == "doctor":
        draw.rectangle((cx - 8, top + 154, cx + 8, top + 190), fill=(220, 72, 72, 255))
        draw.rectangle((cx - 21, top + 167, cx + 21, top + 177), fill=(220, 72, 72, 255))
    elif role == "chef":
        draw.ellipse((cx - 40, top + 18, cx + 40, top + 60), fill=(248, 250, 255, 255))
        draw.rounded_rectangle((cx - 32, top + 44, cx + 32, top + 62), radius=8, fill=(248, 250, 255, 255))
    elif role in ("builder", "firefighter", "police"):
        helmet = (236, 176, 52, 255) if role == "builder" else (
            (198, 58, 50, 255) if role == "firefighter" else (38, 62, 112, 255)
        )
        draw.pieslice((cx - 40, top + 24, cx + 40, top + 92), 180, 360, fill=helmet)
        draw.line((cx - 46, top + 68, cx + 46, top + 68), fill=helmet, width=8)
        if role == "police":
            draw.rectangle((cx + 30, top + 142, cx + 44, top + 156), fill=gold)

    label = _portrait_labels(traits, lang)
    label_font = _fit_font(draw, label, WIDTH - 2 * MARGIN - 52, 23, 15, True)
    draw.text((MARGIN + 26, bottom - 38), label, font=label_font, fill=gold)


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
