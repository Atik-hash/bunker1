"""BunkerUz kartalarini PNG rasm sifatida chizish."""

from __future__ import annotations

import io
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from data import CARD_FIELD_KEYS, CARD_LABELS, bunker_rows, tr

WIDTH = 1080
HEIGHT = 1500
MARGIN = 50

FONT_DIR = Path(__file__).resolve().parent / "fonts"
FONT_REGULAR = Path(r"C:\Windows\Fonts\arial.ttf")
FONT_BOLD = Path(r"C:\Windows\Fonts\arialbd.ttf")
FONT_REGULAR_FALLBACKS = [
    FONT_DIR / "DejaVuSans.ttf",
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
    Path(r"C:\Windows\Fonts\segoeui.ttf"),
    Path(r"C:\Windows\Fonts\calibri.ttf"),
]
FONT_BOLD_FALLBACKS = [
    FONT_DIR / "DejaVuSans-Bold.ttf",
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


def _gradient_background() -> Image.Image:
    image = Image.new("RGBA", (WIDTH, HEIGHT), "#080d1a")
    draw = ImageDraw.Draw(image)
    top = (10, 17, 38)
    bottom = (4, 7, 17)
    for y in range(HEIGHT):
        ratio = y / max(1, HEIGHT - 1)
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

    overlay = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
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


def render_card(
    card: dict,
    player_name: str,
    lang: str = "uz",
    title: str = "",
    round_no: int | None = None,
) -> io.BytesIO:
    """Kartani PNG sifatida qaytaradi (BytesIO)."""
    image = _gradient_background()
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

    y = 230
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
    footer_y = HEIGHT - 82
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
