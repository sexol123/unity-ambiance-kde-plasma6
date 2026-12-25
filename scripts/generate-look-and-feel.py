#!/usr/bin/env python3
"""Generate the two installable Plasma Global Themes (Look and Feel packages)."""
from __future__ import annotations

import json
import shutil
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
TOKENS = json.loads((ROOT / "design" / "tokens" / "colors.json").read_text(encoding="utf-8"))
TYPOGRAPHY = json.loads((ROOT / "design" / "tokens" / "typography.json").read_text(encoding="utf-8"))


def write_defaults(path: Path, variant: str, *, edition: str, plasma_theme_id: str, splash_id: str) -> None:
    meta = TOKENS["variants"][variant]
    is_light = variant == "light"
    widget_style = "kvantum" if is_light else "kvantum-dark"
    icon_theme = "UnityAmbiance" if is_light else "UnityAmbiance-Dark"
    button_style = "ButtonUnityClassic" if edition == "classic" else "ButtonModernFlat"
    contents = f"""[kdeglobals][KDE]
widgetStyle={widget_style}

[kdeglobals][General]
ColorScheme={meta['schemeName']}
TitlebarIsAccentColored=false
font={TYPOGRAPHY['kdeKeys']['font']}
fixed={TYPOGRAPHY['kdeKeys']['fixed']}
smallestReadableFont={TYPOGRAPHY['kdeKeys']['smallestReadableFont']}
toolBarFont={TYPOGRAPHY['kdeKeys']['toolBarFont']}
menuFont={TYPOGRAPHY['kdeKeys']['menuFont']}
activeFont={TYPOGRAPHY['kdeKeys']['activeFont']}
taskbarFont={TYPOGRAPHY['kdeKeys']['taskbarFont']}

[kdeglobals][Icons]
Theme={icon_theme}

[plasmarc][Theme]
name={plasma_theme_id}

[Wallpaper]
Image={meta['kvantumThemeId']}

[kcminputrc][Mouse]
cursorTheme=Yaru

[kwinrc][org.kde.kdecoration2]
library=org.ambiance.unity.decoration
theme=Unity Ambiance

[kdecoration_unityambiancerc][Windeco]
UnityButtonStyle={button_style}

[ksplashrc][KSplash]
Theme={splash_id}
"""
    path.write_text(contents, encoding="utf-8")


def decorate_classic_preview(preview_path: Path) -> None:
    """Overlay the Classic Backlit aubergine dock & 2x2 Expo tile on preview.png."""
    with Image.open(preview_path) as base:
        img = base.convert("RGBA")
    w, h = img.size
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    dock_w = max(34, round(w * 0.072))
    top_h = max(14, round(h * 0.048))
    d.rectangle([0, top_h, dock_w, h], fill=(38, 20, 36, 232))
    d.line([(dock_w, top_h), (dock_w, h)], fill=(255, 255, 255, 55), width=1)
    pad = max(4, round(dock_w * 0.14))
    span = dock_w - pad * 2
    tile_colors = [
        ((221, 72, 20, 235), False),
        ((255, 255, 255, 34), False),
        ((221, 72, 20, 145), True),
        ((255, 255, 255, 34), False),
        ((68, 36, 63, 235), False),
    ]
    y = top_h + pad + 2
    for idx, (fill_rgba, is_active) in enumerate(tile_colors):
        if y + span > h - pad:
            break
        d.rounded_rectangle([pad, y, pad + span, y + span], radius=5, fill=fill_rgba, outline=(255, 255, 255, 95), width=1)
        if idx == 4:
            # 2x2 Workspace Switcher mini grid
            gpad = 4
            half = (span - gpad * 2 - 2) // 2
            for r in range(2):
                for c in range(2):
                    qx = pad + gpad + c * (half + 2)
                    qy = y + gpad + r * (half + 2)
                    qc = (221, 72, 20, 240) if (r == 0 and c == 0) else (92, 62, 86, 210)
                    d.rectangle([qx, qy, qx + half, qy + half], fill=qc)
        if is_active:
            mid = y + span // 2
            d.polygon([(dock_w, mid - 4), (dock_w - 4, mid), (dock_w, mid + 4)], fill=(255, 255, 255, 240))
        y += span + pad
    out = Image.alpha_composite(img, overlay).convert("RGB")
    out.save(preview_path, format="PNG")


def main() -> None:
    packages = [
        ("light", "flat", "org.ambiance.unity.desktop", "UnityAmbiance6", "Unity Ambiance"),
        ("dark", "flat", "org.ambiance.unitydark.desktop", "UnityAmbiance6-Dark", "Unity Ambiance Dark"),
        ("light", "classic", "org.ambiance.unityclassic.desktop", "UnityAmbiance6-Classic", "Unity Ambiance Classic"),
        ("dark", "classic", "org.ambiance.unityclassicdark.desktop", "UnityAmbiance6-Classic-Dark", "Unity Ambiance Classic Dark"),
    ]
    for variant, edition, theme_id, plasma_theme_id, display_name in packages:
        meta = TOKENS["variants"][variant]
        out = ROOT / "look-and-feel" / theme_id
        if out.exists():
            shutil.rmtree(out)
        (out / "contents" / "colorschemes").mkdir(parents=True)
        (out / "contents" / "layouts").mkdir(parents=True)
        (out / "contents" / "splash" / "images").mkdir(parents=True)
        (out / "contents" / "previews").mkdir(parents=True)
        (out / "contents" / "wallpapers").mkdir(parents=True)

        is_light = variant == "light"
        if edition == "classic":
            desc = (
                "Unity Ambiance Classic (Backlit) for KDE Plasma 6 — "
                + ("Light apps with classic 3D backlit Launcher tiles and aubergine smoky panels." if is_light else "Dark surfaces with classic 3D backlit Launcher tiles and aubergine smoky panels.")
            )
        else:
            desc = (
                "Unity Ambiance for KDE Plasma 6 — Light. Ubuntu font, ColorScheme-aware UnityAmbiance icons, graphite panel, dynamic Accent Color and original aubergine artwork."
                if is_light
                else "Unity Ambiance for KDE Plasma 6 — Dark. Unity Ambiance dark surfaces, Ubuntu font, ColorScheme-aware UnityAmbiance-Dark icons and dynamic Accent Color."
            )
        metadata = {
            "KPackageStructure": "Plasma/LookAndFeel",
            "KPlugin": {
                "Authors": [{"Name": "Unity Ambiance for KDE Plasma 6 contributors"}],
                "Category": "Global Themes",
                "Description": desc,
                "Id": theme_id,
                "License": "MIT",
                "Name": display_name,
                "Version": (ROOT / "VERSION").read_text(encoding="utf-8").strip() if (ROOT / "VERSION").is_file() else "1.5.1",
            },
            "X-Plasma-APIVersion": "2",
        }
        (out / "metadata.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
        write_defaults(out / "contents" / "defaults", variant, edition=edition, plasma_theme_id=plasma_theme_id, splash_id=theme_id)
        (out / "contents" / "layoutdefaults").write_text(
            "[kwinrc][org.kde.kdecoration2]\nButtonsOnLeft=XIAN\nButtonsOnRight=\n",
            encoding="utf-8",
        )
        # KLookAndFeelManager::colorSchemeFile strips hyphens when probing
        # color-schemes/ and falls back to package.filePath("colors") -> contents/colors.
        shutil.copy2(ROOT / "colors" / f"{meta['schemeName']}.colors", out / "contents" / "colors")
        shutil.copy2(ROOT / "colors" / f"{meta['schemeName']}.colors", out / "contents" / "colorschemes" / f"{meta['schemeName']}.colors")
        shutil.copy2(ROOT / "splash" / meta["kvantumThemeId"] / "Splash.qml", out / "contents" / "splash" / "Splash.qml")
        shutil.copy2(ROOT / "splash" / meta["kvantumThemeId"] / "images" / "logo.svg", out / "contents" / "splash" / "images" / "logo.svg")
        shutil.copy2(ROOT / "splash" / meta["kvantumThemeId"] / "images" / "busywidget.svg", out / "contents" / "splash" / "images" / "busywidget.svg")
        shutil.copy2(ROOT / "splash" / meta["kvantumThemeId"] / "images" / "splash-1920x1080.png", out / "contents" / "splash" / "images" / "splash-background.png")
        for src_name, dst_name in (
            ("preview.png", "preview.png"),
            ("lockscreen.png", "lockscreen.png"),
            ("preview-fullscreen.jpg", "fullscreenpreview.jpg"),
            ("splash.png", "splash.png"),
        ):
            shutil.copy2(ROOT / "splash" / meta["kvantumThemeId"] / src_name, out / "contents" / "previews" / dst_name)
        if edition == "classic":
            decorate_classic_preview(out / "contents" / "previews" / "preview.png")
        # When the user explicitly checks "Desktop and window layout" in System
        # Settings -> Global Theme, apply the authentic two-panel Unity Classic
        # layout (64 px left Launcher dock + 24 px top bar with Application Title
        # Bar maximized controls, Global Menu, System Tray and Digital Clock).
        aurorae_btn = "UnityAmbiance" if edition == "classic" else "UnityAmbiance-Modern"
        unity_layout_js = (ROOT / "layouts" / "unity-classic" / "contents" / "layout.js").read_text(encoding="utf-8")
        unity_layout_js = unity_layout_js.replace("UnityAmbiance-Modern", aurorae_btn)
        unity_layout_js += (
            "\nvar desktopsArray = desktopsForActivity(currentActivity());\n"
            "for (var j = 0; j < desktopsArray.length; j++) {\n"
            "    desktopsArray[j].wallpaperPlugin = \"org.kde.image\";\n"
            "}\n"
        )
        (out / "contents" / "layouts" / "org.kde.plasma.desktop-layout.js").write_text(unity_layout_js, encoding="utf-8")
        (out / "contents" / "layouts" / "README.md").write_text(
            "Global Theme reset-layout script (applied only when 'Desktop and window layout'\n"
            "is checked in System Settings -> Global Theme): two-panel Unity Classic layout\n"
            "(64 px left Launcher dock + 24 px top panel). Ambiance Modern remains available\n"
            "via `install.sh --layout ambiance-modern` or Plasma's Add Panel -> Layout Templates.\n",
            encoding="utf-8",
        )
        # Copy wallpaper KPackage into the global theme.
        src_wp = ROOT / "wallpapers" / meta["kvantumThemeId"]
        dst_wp = out / "contents" / "wallpapers" / meta["kvantumThemeId"]
        shutil.copytree(src_wp, dst_wp)
        print(f"generated look-and-feel/{theme_id}")


if __name__ == "__main__":
    main()
