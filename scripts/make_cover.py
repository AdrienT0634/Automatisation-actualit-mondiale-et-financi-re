#!/usr/bin/env python3
"""Génère la pochette carrée 1400x1400 (docs/cover.png) conforme à YouTube Music / RSS Podcasts."""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


def load_font(candidates: list[str], size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def make_cover(output_path: Path) -> None:
    size = 1400
    img = Image.new("RGB", (size, size), "#0B132B")
    draw = ImageDraw.Draw(img)

    # Subtle vertical editorial gradient
    for y in range(size):
        ratio = y / size
        r = int(11 + ratio * 12)
        g = int(19 + ratio * 24)
        b = int(43 + ratio * 38)
        draw.line([(0, y), (size, y)], fill=(r, g, b))

    # Accent bands & decorative stock curve
    draw.rectangle([90, 110, 290, 124], fill="#E0A458")
    draw.rounded_rectangle([90, 160, 440, 228], radius=34, fill="#1C2541", outline="#3A506B", width=2)

    # Stylized rising market wave on the bottom
    wave_points = [
        (0, 1180),
        (180, 1130),
        (340, 1160),
        (520, 1040),
        (700, 1075),
        (880, 950),
        (1060, 990),
        (1240, 860),
        (1400, 890),
        (1400, 1400),
        (0, 1400),
    ]
    draw.polygon(wave_points, fill="#162447")
    draw.line(wave_points[:-2], fill="#5BC0BE", width=8)

    # Audio waveform bars (top right)
    bar_heights = [38, 72, 110, 62, 130, 95, 50, 115, 78, 42]
    start_x = 960
    for i, h in enumerate(bar_heights):
        x0 = start_x + i * 34
        y0 = 194 - h // 2
        draw.rounded_rectangle([x0, y0, x0 + 18, y0 + h], radius=9, fill="#E0A458" if i % 2 == 0 else "#5BC0BE")

    sans_bold = [
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ]
    sans_reg = [
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    serif_bold = [
        "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    ]

    f_badge = load_font(sans_bold, 30)
    f_title = load_font(serif_bold, 132)
    f_sub = load_font(sans_reg, 46)
    f_pill = load_font(sans_bold, 32)
    f_footer = load_font(sans_reg, 34)

    draw.text((125, 177), "ÉDITION QUOTIDIENNE", font=f_badge, fill="#E0A458")
    draw.text((90, 320), "La Matinale", font=f_title, fill="#FFFFFF")
    draw.text((90, 470), "Éco & Monde", font=f_title, fill="#5BC0BE")

    draw.text(
        (94, 665),
        "8 minutes pour comprendre l'essentiel\nde la veille : France, Monde & Bourse.",
        font=f_sub,
        fill="#CBD5E1",
        spacing=16,
    )

    pills = ["MONDE", "FRANCE", "BOURSE & TENDANCES", "INDICATEURS"]
    px = 94
    py = 860
    for label in pills:
        bbox = draw.textbbox((0, 0), label, font=f_pill)
        tw = bbox[2] - bbox[0]
        pw = tw + 52
        if px + pw > 1310:
            px = 94
            py += 86
        draw.rounded_rectangle([px, py, px + pw, py + 64], radius=32, fill="#1C2541", outline="#5BC0BE", width=2)
        draw.text((px + 26, py + 14), label, font=f_pill, fill="#FFFFFF")
        px += pw + 20

    draw.text((94, 1275), "Podcast en français  •  Briefing du matin", font=f_footer, fill="#94A3B8")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(output_path, format="PNG", optimize=True)
    print(f"Pochette générée : {output_path} ({size}x{size})")


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    make_cover(root / "docs" / "cover.png")
