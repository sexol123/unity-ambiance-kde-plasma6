#!/usr/bin/env python3
"""Generate project-owned FollowsColorScheme icon wrapper themes.

Why this exists:
- Upstream Yaru / Yaru-dark icon themes omit ``FollowsColorScheme=true`` and do
  not inherit KDE's ``breeze`` / ``breeze-dark`` action icons. As a result,
  KDE's ``KIconLoader`` disables dynamic ``current-color-scheme`` SVG stylesheet
  injection, causing fallback Breeze icons (``application-menu``, ``window-pin``,
  ``go-previous``, ``tab-new``, ``view-split-left-right``, tray icons) to render
  in hardcoded ``#232629`` black on dark Plasma panels, popups, and dark Qt apps.
- Debian/PikaOS ``Yaru/48x48/places/start-here.png`` is a narrow 32x48 banner
  rather than a square 48x48 Unity BFB launcher tile.

These wrapper themes contain ONLY original MIT SVG artwork (``start-here`` and
``open-menu-symbolic``) plus ``index.theme`` metadata with
``FollowsColorScheme=true`` inheriting ``Yaru-dark,Yaru,breeze*``. No third-party
icons are copied (compliant with ADR 0005).
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOKENS = json.loads((ROOT / "design" / "tokens" / "colors.json").read_text(encoding="utf-8"))


def start_here_svg(accent: str, accent_hi: str) -> str:
    """Original 48x48 square Unity BFB launcher icon (MIT)."""
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 48 48">
  <defs>
    <linearGradient id="bfb-bg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{accent_hi}"/>
      <stop offset="100%" stop-color="{accent}"/>
    </linearGradient>
  </defs>
  <rect x="2" y="2" width="44" height="44" rx="9" ry="9" fill="url(#bfb-bg)"/>
  <rect x="2.5" y="2.5" width="43" height="43" rx="8.5" ry="8.5" fill="none" stroke="#ffffff" stroke-opacity="0.24" stroke-width="1"/>
  <circle cx="24" cy="24" r="10.5" fill="none" stroke="#ffffff" stroke-width="2.6" stroke-opacity="0.95"/>
  <circle cx="24" cy="13.5" r="2.7" fill="{accent}" stroke="#ffffff" stroke-width="2.1"/>
  <circle cx="14.9" cy="29.25" r="2.7" fill="{accent}" stroke="#ffffff" stroke-width="2.1"/>
  <circle cx="33.1" cy="29.25" r="2.7" fill="{accent}" stroke="#ffffff" stroke-width="2.1"/>
</svg>
"""


def open_menu_symbolic_svg(size: int, default_fg: str) -> str:
    """Original KDE-compatible ColorScheme-Text hamburger icon (MIT)."""
    if size <= 16:
        bars = (
            '<rect x="2" y="3" width="12" height="1.6" rx="0.8"/>'
            '<rect x="2" y="7.2" width="12" height="1.6" rx="0.8"/>'
            '<rect x="2" y="11.4" width="12" height="1.6" rx="0.8"/>'
        )
    elif size <= 22:
        bars = (
            '<rect x="3" y="5" width="16" height="1.8" rx="0.9"/>'
            '<rect x="3" y="10.1" width="16" height="1.8" rx="0.9"/>'
            '<rect x="3" y="15.2" width="16" height="1.8" rx="0.9"/>'
        )
    else:
        bars = (
            '<rect x="3" y="5.5" width="18" height="1.8" rx="0.9"/>'
            '<rect x="3" y="11.1" width="18" height="1.8" rx="0.9"/>'
            '<rect x="3" y="16.7" width="18" height="1.8" rx="0.9"/>'
        )
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 {size} {size}">
  <defs>
    <style type="text/css" id="current-color-scheme">
      .ColorScheme-Text {{ color:{default_fg}; }}
    </style>
  </defs>
  <g class="ColorScheme-Text" fill="currentColor">{bars}</g>
</svg>
"""


def index_theme(name: str, comment: str, inherits: str) -> str:
    return f"""[Icon Theme]
Name={name}
Comment={comment}
FollowsColorScheme=true
Inherits={inherits}
Example=folder
Directories=actions/16,actions/22,actions/24,places/48,places/scalable

[actions/16]
Size=16
Context=Actions
Type=Fixed

[actions/22]
Size=22
Context=Actions
Type=Fixed

[actions/24]
Size=24
Context=Actions
Type=Fixed

[places/48]
Size=48
Context=Places
Type=Scalable
MinSize=16
MaxSize=256

[places/scalable]
Size=48
Context=Places
Type=Scalable
MinSize=16
MaxSize=256
"""


def main() -> None:
    icons_root = ROOT / "icons"
    specs = [
        (
            "UnityAmbiance",
            "Unity Ambiance",
            "Unity Ambiance icon wrapper (Yaru + Breeze ColorScheme recoloring for dark Unity panels)",
            "Yaru-dark,Yaru,breeze,Humanity,hicolor",
            "#333333",
            TOKENS["variants"]["light"]["colors"]["accent"],
            TOKENS["variants"]["light"]["colors"]["accentHover"],
        ),
        (
            "UnityAmbiance-Dark",
            "Unity Ambiance Dark",
            "Unity Ambiance Dark icon wrapper (Yaru-dark + Breeze Dark ColorScheme recoloring)",
            "Yaru-dark,Yaru,breeze-dark,breeze,Humanity,hicolor",
            "#ebebeb",
            TOKENS["variants"]["dark"]["colors"]["accent"],
            TOKENS["variants"]["dark"]["colors"]["accentHover"],
        ),
    ]
    for theme_id, display_name, comment, inherits, default_fg, accent, accent_hi in specs:
        out = icons_root / theme_id
        if out.exists():
            shutil.rmtree(out)
        for sub in ("actions/16", "actions/22", "actions/24", "places/48", "places/scalable"):
            (out / sub).mkdir(parents=True, exist_ok=True)
        (out / "index.theme").write_text(index_theme(display_name, comment, inherits), encoding="utf-8")
        bfb = start_here_svg(accent, accent_hi)
        (out / "places/48/start-here.svg").write_text(bfb, encoding="utf-8")
        (out / "places/scalable/start-here.svg").write_text(bfb, encoding="utf-8")
        for sz in (16, 22, 24):
            menu_svg = open_menu_symbolic_svg(sz, default_fg)
            (out / f"actions/{sz}/open-menu-symbolic.svg").write_text(menu_svg, encoding="utf-8")
            (out / f"actions/{sz}/application-menu.svg").write_text(menu_svg, encoding="utf-8")
        print(f"generated icons/{theme_id}")


if __name__ == "__main__":
    main()
