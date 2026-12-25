#!/usr/bin/env python3
"""Generate original raster assets: wallpapers, splash backgrounds and previews.

All artwork is procedurally drawn from the shared Unity Ambiance palette.
Requires Pillow (PIL). Supports 1920x1080, 2560x1440 and 3840x2160.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONT_REGULAR = "/usr/share/fonts/truetype/ubuntu/Ubuntu-R.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/ubuntu/Ubuntu-B.ttf"
FONT_FALLBACK_REGULAR = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
FONT_FALLBACK_BOLD = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
DIMENSIONS = json.loads((ROOT / "design" / "tokens" / "dimensions.json").read_text(encoding="utf-8"))
TYPOGRAPHY = json.loads((ROOT / "design" / "tokens" / "typography.json").read_text(encoding="utf-8"))
SIZES = [(1920, 1080), (2560, 1440), (3840, 2160)]
ORANGE = (221, 72, 20)
ORANGE_LIGHT = (240, 119, 70)
ORANGE_DARK = (194, 60, 14)


def lerp(a: tuple[int, int, int], b: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))  # type: ignore[return-value]


def vertical_gradient(size: tuple[int, int], top: tuple[int, int, int], bottom: tuple[int, int, int]) -> Image.Image:
    w, h = size
    img = Image.new("RGB", size, top)
    draw = ImageDraw.Draw(img)
    for y in range(h):
        draw.line([(0, y), (w, y)], fill=lerp(top, bottom, y / max(1, h - 1)))
    return img


def draw_wallpaper(size: tuple[int, int], variant: str) -> Image.Image:
    w, h = size
    if variant == "light":
        top = (58, 35, 53)      # aubergine
        bottom = (29, 34, 39)   # graphite
        glow = (85, 45, 66)
    else:
        top = (38, 26, 42)
        bottom = (20, 22, 26)
        glow = (60, 34, 52)
    # Diagonal-ish gradient: vertical base, then a soft aubergine glow overlay band.
    img = vertical_gradient(size, top, bottom)
    overlay = Image.new("RGB", size, glow)
    mask = Image.new("L", size, 0)
    md = ImageDraw.Draw(mask)
    for y in range(h):
        t = y / max(1, h - 1)
        # Glow strongest near 38% height and right side.
        value = int(60 * math.exp(-((t - 0.38) ** 2) / 0.06))
        md.line([(0, y), (w, y)], fill=value)
    img = Image.composite(overlay, img, mask)

    # Geometry layer with alpha.
    layer = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    s = min(w, h) / 1080.0

    # Large translucent orange arc (original Unity-inspired halo, not a logo).
    cx, cy = int(w * 0.77), int(h * 0.46)
    radius = int(310 * s)
    d.ellipse(
        [cx - radius, cy - radius, cx + radius, cy + radius],
        outline=(*ORANGE, 210),
        width=max(2, int(10 * s)),
    )
    d.arc(
        [cx - radius - 34 * s, cy - radius - 34 * s, cx + radius + 34 * s, cy + radius + 34 * s],
        start=205,
        end=330,
        fill=(*ORANGE_LIGHT, 170),
        width=max(2, int(3 * s)),
    )
    # Cut a graphite wedge through the halo for the Ambiance fold motif.
    wedge = [
        (cx - int(140 * s), cy - radius),
        (cx + int(120 * s), cy - radius),
        (cx + int(30 * s), cy + radius),
        (cx - int(230 * s), cy + radius),
    ]
    d.polygon(wedge, fill=(20, 22, 26, 70))

    # Diagonal orange beams entering from the lower-right corner.
    for i, (off, alpha, width) in enumerate([(0, 235, 9), (42, 150, 3), (74, 95, 2)]):
        x0 = int(w * 0.55 + off * s)
        y1 = int(h * 0.99)
        d.line([(x0, y1), (w, int(h * 0.52 + off * s))], fill=(*(ORANGE if i == 0 else ORANGE_LIGHT), alpha), width=max(1, int(width * s)))
    # Lower-left subtle geometric triangles.
    d.polygon(
        [(0, int(h * 0.80)), (int(w * 0.20), h), (0, h)],
        fill=(*ORANGE_DARK, 95),
    )
    d.polygon(
        [(0, int(h * 0.70)), (int(w * 0.13), h), (0, h)],
        fill=(60, 35, 53, 90),
    )
    # Fine dot grid for texture.
    dot_col = (214, 210, 201, 60)
    step = int(46 * s)
    for gy in range(int(h * 0.10), int(h * 0.34), step):
        for gx in range(int(w * 0.07), int(w * 0.40), step):
            r = max(1, int(1.4 * s))
            d.ellipse([gx - r, gy - r, gx + r, gy + r], fill=dot_col)
    # Thin baseline rule.
    d.line([(int(w * 0.06), int(h * 0.86)), (int(w * 0.30), int(h * 0.86))], fill=(*ORANGE, 190), width=max(1, int(2 * s)))
    img = Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB")
    return img


def draw_splash(size: tuple[int, int], variant: str) -> Image.Image:
    w, h = size
    if variant == "light":
        a, b = (47, 27, 47), (29, 32, 37)
    else:
        a, b = (31, 23, 38), (17, 19, 23)
    img = vertical_gradient(size, a, b)
    layer = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    s = min(w, h) / 1080.0
    cx, cy = int(w * 0.5), int(h * 0.46)
    # Subtle concentric halo behind the mark.
    for r, alpha, width in [(int(190 * s), 65, 2), (int(250 * s), 40, 2), (int(330 * s), 22, 2)]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(*ORANGE_LIGHT, alpha), width=max(1, int(width * s)))
    d.arc(
        [cx - int(250 * s), cy - int(250 * s), cx + int(250 * s), cy + int(250 * s)],
        start=300, end=30, fill=(*ORANGE, 230), width=max(2, int(6 * s)),
    )
    # Horizon line and corner geometry.
    d.line([(int(w * 0.40), int(h * 0.72)), (int(w * 0.60), int(h * 0.72))], fill=(*ORANGE, 170), width=max(1, int(2 * s)))
    d.polygon([(0, h), (int(w * 0.18), h), (0, int(h * 0.82))], fill=(*ORANGE_DARK, 70))
    img = Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB")
    return img


def load_font(path: str, size: int) -> ImageFont.FreeTypeFont:
    candidates = [path]
    if path.endswith("Ubuntu-R.ttf"):
        candidates.append(FONT_FALLBACK_REGULAR)
    elif path.endswith("Ubuntu-B.ttf"):
        candidates.append(FONT_FALLBACK_BOLD)
    for candidate in candidates:
        try:
            return ImageFont.truetype(candidate, size)
        except OSError:
            continue
    return ImageFont.load_default()


def draw_mockup(size: tuple[int, int], variant: str) -> Image.Image:
    """A simple desktop mockup for global-theme previews."""
    w, h = size
    base = draw_wallpaper(size, variant)
    overlay = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    s = w / 1920.0
    if variant == "light":
        win_bg, view_bg, text, secondary, border = (242, 241, 240), (255, 255, 255), (51, 51, 51), (103, 99, 94), (190, 185, 179)
        panel, dock, header = (60, 59, 55), (44, 43, 41), (60, 59, 55)
        title = (255, 255, 255)
    else:
        win_bg, view_bg, text, secondary, border = (65, 64, 59), (46, 45, 42), (235, 235, 235), (201, 197, 188), (90, 88, 82)
        panel, dock, header = (44, 43, 41), (29, 34, 39), (44, 43, 41)
        title = (255, 255, 255)
    # Top panel and left dock (token geometry: 24 px top panel, 64 px dock, 48 px icons).
    ph = int(DIMENSIONS["panel"]["topHeight"] * s)
    d.rectangle([0, 0, w, ph], fill=panel)
    d.line([(0, ph - max(1, int(1 * s))), (w, ph - max(1, int(1 * s)))], fill=(29, 34, 39), width=max(1, int(1 * s)))
    dw = int(DIMENSIONS["panel"]["dockWidth"] * s)
    d.rectangle([0, ph, dw, h], fill=dock)
    d.line([(dw - max(1, int(1 * s)), ph), (dw - max(1, int(1 * s)), h)], fill=(29, 34, 39), width=max(1, int(1 * s)))
    # Panel items: global menu text, centered clock and system tray area.
    f = load_font(FONT_REGULAR, max(8, int(12 * s)))
    panel_text_y = int((DIMENSIONS["panel"]["topHeight"] - 14) / 2 * s) + int(1 * s)
    d.text((int(14 * s), panel_text_y), "Activities", font=f, fill=title)
    d.text((int(96 * s), panel_text_y), "File   Edit   View   Help", font=f, fill=title)
    d.text((w // 2 - int(22 * s), panel_text_y), "12:30", font=f, fill=title)
    for i in range(3):
        ix = w - int((34 + i * 18) * s)
        d.ellipse([ix, int(7 * s), ix + int(8 * s), int(15 * s)], fill=(214, 210, 201))
    # Dock icons: 48 px icon tiles centred in the 64 px dock, orange active marker.
    colors = [(221, 72, 20), (240, 119, 70), (214, 210, 201), (126, 167, 210), (235, 235, 235), (149, 165, 166)]
    icon_sz = int(DIMENSIONS["panel"]["dockIconSize"] * s)
    step = int(60 * s)
    dock_x = int((DIMENSIONS["panel"]["dockWidth"] - DIMENSIONS["panel"]["dockIconSize"]) / 2 * s)
    for i, col in enumerate(colors):
        x = dock_x
        y = ph + int(16 * s) + i * step
        d.rounded_rectangle([x, y, x + icon_sz, y + icon_sz], radius=int(10 * s), fill=col)
        if i == 0:
            d.rectangle([int(4 * s), y + int(6 * s), int(8 * s), y + icon_sz - int(6 * s)], fill=ORANGE_LIGHT)
    # Window.
    wx, wy = int(w * 0.20), int(h * 0.16)
    ww, wh = int(w * 0.62), int(h * 0.65)
    d.rounded_rectangle([wx, wy, wx + ww, wy + wh], radius=int(6 * s), fill=win_bg, outline=border, width=max(1, int(1 * s)))
    th = int(30 * s)
    d.rounded_rectangle([wx, wy, wx + ww, wy + th + int(8 * s)], radius=int(6 * s), fill=header)
    d.rectangle([wx, wy + th - int(8 * s), wx + ww, wy + th], fill=header)
    # Unity Ambiance titlebar: left-side circular close button (orange), then
    # minimize and maximize glyphs, and a centred caption.
    cy = wy + th // 2
    cx = wx + int(18 * s)
    d.ellipse([cx - int(11 * s), cy - int(11 * s), cx + int(11 * s), cy + int(11 * s)], fill=ORANGE)
    d.line([(cx - int(4 * s), cy - int(4 * s)), (cx + int(4 * s), cy + int(4 * s))], fill=(255, 255, 255), width=max(1, int(2 * s)))
    d.line([(cx - int(4 * s), cy + int(4 * s)), (cx + int(4 * s), cy - int(4 * s))], fill=(255, 255, 255), width=max(1, int(2 * s)))
    for j, kind in enumerate(("minimize", "maximize")):
        bx = wx + int((42 + j * 28) * s)
        d.ellipse([bx - int(10 * s), cy - int(10 * s), bx + int(10 * s), cy + int(10 * s)], fill=(90, 88, 82), outline=(122, 119, 112))
        if kind == "minimize":
            d.rectangle([bx - int(4 * s), cy + int(1 * s), bx + int(4 * s), cy + int(3 * s)], fill=(235, 235, 235))
        else:
            d.rectangle([bx - int(4 * s), cy - int(4 * s), bx + int(4 * s), cy + int(4 * s)], outline=(235, 235, 235), width=max(1, int(1 * s)))
    title_f = load_font(FONT_BOLD, max(8, int(12 * s)))
    title_text = "Unity Ambiance"
    tw = d.textlength(title_text, font=title_f)
    d.text((wx + (ww - tw) / 2, wy + (th - int(15 * s)) / 2), title_text, font=title_f, fill=title)
    # Sidebar + content.
    sb = int(ww * 0.26)
    d.rectangle([wx, wy + th, wx + sb, wy + wh], fill=view_bg)
    d.line([(wx + sb, wy + th), (wx + sb, wy + wh)], fill=border, width=max(1, int(1 * s)))
    content_x = wx + sb + int(24 * s)
    body = load_font(FONT_REGULAR, max(8, int(13 * s)))
    small = load_font(FONT_REGULAR, max(7, int(10 * s)))
    d.text((content_x, wy + th + int(22 * s)), "Design system preview", font=title_f, fill=text)
    d.text((content_x, wy + th + int(48 * s)), "Aubergine surfaces, graphite panels, Ubuntu orange accents.", font=small, fill=secondary)
    # Sidebar items.
    for i, label in enumerate(["Overview", "Colours", "Typography", "Components", "Settings"]):
        iy = wy + th + int(22 * s) + i * int(30 * s)
        if i == 1:
            d.rounded_rectangle([wx + int(8 * s), iy - int(4 * s), wx + sb - int(8 * s), iy + int(20 * s)], radius=int(3 * s), fill=ORANGE_DARK)
            col = (255, 255, 255)
        else:
            col = text
        d.text((wx + int(18 * s), iy), label, font=body, fill=col)
    # Cards / rows in content.
    for i in range(4):
        ry = wy + th + int(86 * s) + i * int(58 * s)
        d.rounded_rectangle([content_x, ry, wx + ww - int(28 * s), ry + int(44 * s)], radius=int(3 * s), fill=win_bg, outline=border)
        d.ellipse([content_x + int(14 * s), ry + int(13 * s), content_x + int(32 * s), ry + int(31 * s)], fill=ORANGE if i == 0 else ORANGE_LIGHT)
        d.text((content_x + int(46 * s), ry + int(6 * s)), ["Receipt recognised", "Manual expense saved", "Payer set to Me", "Backup exported"][i], font=body, fill=text)
        d.text((content_x + int(46 * s), ry + int(24 * s)), ["Amount and date confirmed", "25.40 EUR · 17 Dec", "Audit event recorded", "JSON archive"][i], font=small, fill=secondary)
    # Primary button.
    bx, by = wx + ww - int(160 * s), wy + wh - int(50 * s)
    d.rounded_rectangle([bx, by, bx + int(130 * s), by + int(32 * s)], radius=int(3 * s), fill=ORANGE)
    d.text((bx + int(24 * s), by + int(7 * s)), "Add expense", font=body, fill=(255, 255, 255))
    img = Image.alpha_composite(base.convert("RGBA"), overlay).convert("RGB")
    return img


def write_wallpaper_package(root: Path, theme_id: str, variant: str) -> None:
    pkg = root / "wallpapers" / theme_id
    (pkg / "contents" / "images").mkdir(parents=True, exist_ok=True)
    for size in SIZES:
        img = draw_wallpaper(size, variant)
        img.save(pkg / "contents" / "images" / f"{size[0]}x{size[1]}.png", optimize=True)
    meta = {
        "KPackageStructure": "Plasma/Wallpaper",
        "KPlugin": {
            "Authors": [{"Name": "Unity Ambiance for KDE Plasma 6 contributors"}],
            "Id": theme_id,
            "License": "MIT",
            "Name": "Unity Ambiance" if variant == "light" else "Unity Ambiance Dark",
            "Description": "Original aubergine gradient with Ubuntu orange geometry.",
            "Version": (ROOT / "VERSION").read_text(encoding="utf-8").strip() if (ROOT / "VERSION").is_file() else "1.5.0",
        },
    }
    (pkg / "metadata.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    for variant, theme_id in (("light", "UnityAmbiance"), ("dark", "UnityAmbiance-Dark")):
        write_wallpaper_package(ROOT, theme_id, variant)
        splash_pkg = ROOT / "splash" / theme_id
        (splash_pkg / "images").mkdir(parents=True, exist_ok=True)
        for size in SIZES:
            img = draw_splash(size, variant)
            img.save(splash_pkg / "images" / f"splash-{size[0]}x{size[1]}.png", optimize=True)
        preview = draw_mockup((1920, 1080), variant)
        # Previews for checking/global themes live in each splash dir as well.
        preview.save(splash_pkg / "preview-fullscreen.jpg", quality=90)
        preview.resize((600, 337), Image.Resampling.LANCZOS).save(splash_pkg / "preview.png")
        preview.resize((600, 337), Image.Resampling.LANCZOS).save(splash_pkg / "lockscreen.png")
        splash_preview = draw_splash((1920, 1080), variant).resize((300, 169), Image.Resampling.LANCZOS)
        splash_preview.save(splash_pkg / "splash.png")
        splash_preview.save(splash_pkg / "preview-splash.png")
        print(f"generated wallpapers/{theme_id} and splash/{theme_id}")


if __name__ == "__main__":
    main()
