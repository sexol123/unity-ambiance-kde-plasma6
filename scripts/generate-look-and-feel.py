#!/usr/bin/env python3
"""Generate the two installable Plasma Global Themes (Look and Feel packages)."""
from __future__ import annotations

import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOKENS = json.loads((ROOT / "design" / "tokens" / "colors.json").read_text(encoding="utf-8"))
TYPOGRAPHY = json.loads((ROOT / "design" / "tokens" / "typography.json").read_text(encoding="utf-8"))


def write_defaults(path: Path, variant: str) -> None:
    meta = TOKENS["variants"][variant]
    is_light = variant == "light"
    widget_style = "kvantum" if is_light else "kvantum-dark"
    icon_theme = "UnityAmbiance" if is_light else "UnityAmbiance-Dark"
    contents = f"""[kdeglobals][KDE]
widgetStyle={widget_style}

[kdeglobals][General]
ColorScheme={meta['schemeName']}
AccentColor=221,72,20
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
name={meta['plasmaThemeId']}

[Wallpaper]
Image={meta['kvantumThemeId']}

[kcminputrc][Mouse]
cursorTheme=Yaru

[kwinrc][org.kde.kdecoration2]
library=org.ambiance.unity.decoration
theme=Unity Ambiance

[ksplashrc][KSplash]
Theme={meta['globalThemeId']}
"""
    path.write_text(contents, encoding="utf-8")


def main() -> None:
    for variant, meta in TOKENS["variants"].items():
        theme_id = meta["globalThemeId"]
        out = ROOT / "look-and-feel" / theme_id
        if out.exists():
            shutil.rmtree(out)
        (out / "contents" / "colorschemes").mkdir(parents=True)
        (out / "contents" / "layouts").mkdir(parents=True)
        (out / "contents" / "splash" / "images").mkdir(parents=True)
        (out / "contents" / "previews").mkdir(parents=True)
        (out / "contents" / "wallpapers").mkdir(parents=True)

        is_light = variant == "light"
        metadata = {
            "KPackageStructure": "Plasma/LookAndFeel",
            "KPlugin": {
                "Authors": [{"Name": "Unity Ambiance for KDE Plasma 6 contributors"}],
                "Category": "Global Themes",
                "Description": (
                    "Unity Ambiance for KDE Plasma 6 — Light. Ubuntu font, ColorScheme-aware UnityAmbiance icons, graphite panel, Ubuntu orange accents and original aubergine artwork."
                    if is_light
                    else "Unity Ambiance for KDE Plasma 6 — Dark. Unity Ambiance dark surfaces, Ubuntu font, ColorScheme-aware UnityAmbiance-Dark icons and Ubuntu orange accents."
                ),
                "Id": theme_id,
                "License": "MIT",
                "Name": "Unity Ambiance" if is_light else "Unity Ambiance Dark",
                "Version": "1.0.0",
            },
            "X-Plasma-APIVersion": "2",
        }
        (out / "metadata.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
        write_defaults(out / "contents" / "defaults", variant)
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
        # Default reset-layout script uses Ambiance Modern. Unity Classic is an
        # explicit layout template and is never selected implicitly.
        shutil.copy2(ROOT / "layouts" / "ambiance-modern" / "contents" / "layout.js", out / "contents" / "layouts" / "org.kde.plasma.desktop-layout.js")
        (out / "contents" / "layouts" / "README.md").write_text(
            "Default reset-layout script: Ambiance Modern. Unity Classic is installed as an explicit\n"
            "layout template (`org.ambiance.unity.classic`) and applied only with `install.sh --layout unity-classic`.\n",
            encoding="utf-8",
        )
        # Copy wallpaper KPackage into the global theme.
        src_wp = ROOT / "wallpapers" / meta["kvantumThemeId"]
        dst_wp = out / "contents" / "wallpapers" / meta["kvantumThemeId"]
        shutil.copytree(src_wp, dst_wp)
        print(f"generated look-and-feel/{theme_id}")


if __name__ == "__main__":
    main()
