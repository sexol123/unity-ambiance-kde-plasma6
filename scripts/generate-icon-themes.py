#!/usr/bin/env python3
"""Generate project-owned FollowsColorScheme icon themes and Aurorae top-bar buttons.

Why this exists:
- Upstream Yaru / Yaru-dark icon themes omit ``FollowsColorScheme=true``, ship
  ~1,400 GNOME symbolic SVGs under ``Yaru/scalable/*`` hardcoded to ``fill="gray"``
  (``#808080``) without KDE's ``id="current-color-scheme"`` CSS hook, and lack
  22 px status battery icons and KDE ``battery-*-profile-*`` / ``battery-profile-*``
  icons. In Plasma 6 this caused:
  1. System tray Battery, Wi-Fi, and Audio Volume icons to render in dim ``#808080``
     gray on dark panels instead of crisp ``#EBEBEB`` monochrome.
  2. Both ends of the *Power & Battery* ``Power Profile`` slider (``powersave`` and
     ``performance``) and the tray battery icon to fall back via ``KIconLoader``
     prefix stripping to ``Yaru/scalable/devices/battery-symbolic.svg`` (an empty
     dim gray battery even at 100% charge).
  3. Popup headers (e.g. *Power & Battery* ``configure`` gear) to resolve to Yaru's
     full-color ``configure.png`` app circle instead of a monochrome gear.
- Upstream ``Yaru/scalable/actions/go-previous-symbolic.svg`` spans ``5x16``,
  appearing tall and stretched in Plasma 6 popup headers and Kirigami ``< Back``.
- Upstream ``Yaru`` omits ``folder-<color>`` and several KIO ``KNewFileMenu``
  category folders, causing Dolphin's *Create New Folder* dialog to show 20
  identical grey folders.
- ``com.github.antroids.application-title-bar`` on 24 px Unity top panels uses
  ``window-{close,minimize,maximize,restore}`` icons or an Aurorae button theme.

All SVGs emitted here are 100% original MIT vector artwork (compliant with ADR 0005)
and use pure QtSvg-safe primitives (no ``<mask>`` or ``<filter>``).
"""
from __future__ import annotations

import json
import math
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOKENS = json.loads((ROOT / "design" / "tokens" / "colors.json").read_text(encoding="utf-8"))

# Colored folders offered by KDE Dolphin / KIO KNewFileMenu & Folder Properties:
# (front_top, front_bottom, back_tab)
FOLDER_COLORS: dict[str, tuple[str, str, str]] = {
    "folder-red": ("#E25248", "#C43830", "#98241E"),
    "folder-orange": ("#F06A35", "#DD4814", "#A6320A"),
    "folder-yellow": ("#F2C138", "#D9A116", "#A67608"),
    "folder-green": ("#4EB862", "#339647", "#216B30"),
    "folder-teal": ("#29B3A3", "#128E80", "#0A6359"),
    "folder-cyan": ("#36B5D9", "#1B8FB3", "#106580"),
    "folder-blue": ("#4294E8", "#2272C7", "#154F91"),
    "folder-violet": ("#9364D9", "#7243BA", "#4F2B87"),
    "folder-purple": ("#8E4B9E", "#6E337D", "#4C1F57"),
    "folder-magenta": ("#D9529B", "#B8357C", "#852056"),
    "folder-pink": ("#EE74A8", "#CF5187", "#9C3460"),
    "folder-brown": ("#A87954", "#875C3B", "#613F25"),
    "folder-grey": ("#8E8B86", "#706D68", "#524F4B"),
    "folder-gray": ("#8E8B86", "#706D68", "#524F4B"),
    "folder-black": ("#4A4946", "#333230", "#1F1E1D"),
}

# Category folders missing in upstream Yaru (so KNewFileMenu's 2nd row is distinct):
FOLDER_EMBLEMS: dict[str, str] = {
    "folder-bookmark": '<path d="M 8 5 H 16 V 19 L 12 16 L 8 19 Z" fill="none" stroke="#FFFFFF" stroke-width="1.7" stroke-linejoin="round"/>',
    "folder-cloud": '<path d="M 7.5 16.5 H 16.5 A 3 3 0 0 0 17 10.6 A 4.2 4.2 0 0 0 9 9.5 A 3.3 3.3 0 0 0 7.5 16.5 Z" fill="none" stroke="#FFFFFF" stroke-width="1.65" stroke-linejoin="round"/>',
    "folder-development": '<path d="M 9.5 8.5 L 5.8 12 L 9.5 15.5 M 14.5 8.5 L 18.2 12 L 14.5 15.5 M 13 7.5 L 11 16.5" fill="none" stroke="#FFFFFF" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round"/>',
    "folder-favorites": '<path d="M 12 6.2 L 13.7 9.8 L 17.6 10.3 L 14.8 13.1 L 15.5 17 L 12 15.1 L 8.5 17 L 9.2 13.1 L 6.4 10.3 L 10.3 9.8 Z" fill="none" stroke="#FFFFFF" stroke-width="1.55" stroke-linejoin="round"/>',
    "folder-games": '<rect x="5.5" y="8.5" width="13" height="7.5" rx="3" fill="none" stroke="#FFFFFF" stroke-width="1.6"/><path d="M 9 10.5 V 14 M 7.25 12.25 H 10.75" stroke="#FFFFFF" stroke-width="1.5" stroke-linecap="round"/><circle cx="14.5" cy="11.3" r="0.9" fill="#FFFFFF"/><circle cx="16.1" cy="13.1" r="0.9" fill="#FFFFFF"/>',
    "folder-important": '<circle cx="12" cy="12" r="6.5" fill="none" stroke="#FFFFFF" stroke-width="1.65"/><path d="M 12 8.5 V 12.5" stroke="#FFFFFF" stroke-width="1.8" stroke-linecap="round"/><circle cx="12" cy="15.2" r="1" fill="#FFFFFF"/>',
    "folder-locked": '<rect x="7.5" y="11.5" width="9" height="6.5" rx="1.4" fill="none" stroke="#FFFFFF" stroke-width="1.6"/><path d="M 9.3 11.5 V 9.2 A 2.7 2.7 0 0 1 14.7 9.2 V 11.5" fill="none" stroke="#FFFFFF" stroke-width="1.6"/>',
    "folder-mail": '<rect x="6" y="7.5" width="12" height="9" rx="1.4" fill="none" stroke="#FFFFFF" stroke-width="1.6"/><path d="M 6.5 8.5 L 12 12.6 L 17.5 8.5" fill="none" stroke="#FFFFFF" stroke-width="1.55" stroke-linecap="round" stroke-linejoin="round"/>',
    "folder-network": '<circle cx="12" cy="12" r="6.4" fill="none" stroke="#FFFFFF" stroke-width="1.55"/><path d="M 5.8 12 H 18.2 M 12 5.8 C 14.2 8 14.2 16 12 18.2 M 12 5.8 C 9.8 8 9.8 16 12 18.2" fill="none" stroke="#FFFFFF" stroke-width="1.35"/>',
    "folder-print": '<path d="M 8.5 9 V 6 H 15.5 V 9 M 8.5 15 H 6.5 V 9.5 H 17.5 V 15 H 15.5" fill="none" stroke="#FFFFFF" stroke-width="1.55" stroke-linejoin="round"/><rect x="8.5" y="13" width="7" height="5" fill="none" stroke="#FFFFFF" stroke-width="1.55"/>',
    "folder-tar": '<rect x="7" y="6.5" width="10" height="11" rx="1.6" fill="none" stroke="#FFFFFF" stroke-width="1.6"/><path d="M 12 6.5 V 13.5 M 10.6 8.5 H 13.4 M 10.6 10.8 H 13.4" stroke="#FFFFFF" stroke-width="1.5" stroke-linecap="round"/><rect x="10.8" y="13.2" width="2.4" height="2.4" rx="0.5" fill="#FFFFFF"/>',
    "folder-temp": '<circle cx="12" cy="12" r="6.4" fill="none" stroke="#FFFFFF" stroke-width="1.6"/><path d="M 12 8.5 V 12.2 L 14.6 13.8" fill="none" stroke="#FFFFFF" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>',
}


def wrap_colorscheme_svg(
    size: int,
    body: str,
    default_fg: str,
    accent: str,
    viewbox: int = 22,
) -> str:
    """Wrap vector markup drawn in a ``viewbox x viewbox`` coordinate grid with KDE ColorScheme CSS."""
    neg = "#e05252" if default_fg.lower() != "#333333" else "#c62828"
    neu = "#f39c12" if default_fg.lower() != "#333333" else "#d68108"
    pos = "#3eb34f" if default_fg.lower() != "#333333" else "#288a37"
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 {viewbox} {viewbox}">
  <defs>
    <style type="text/css" id="current-color-scheme">
      .ColorScheme-Text {{ color:{default_fg}; }}
      .ColorScheme-Highlight {{ color:{accent.lower()}; }}
      .ColorScheme-NegativeText {{ color:{neg}; }}
      .ColorScheme-NeutralText {{ color:{neu}; }}
      .ColorScheme-PositiveText {{ color:{pos}; }}
    </style>
  </defs>
  {body}
</svg>
"""


def start_here_svg(accent: str) -> str:
    """Original 48x48 square Unity BFB launcher icon (MIT, Accent-Color aware)."""
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 48 48">
  <defs>
    <style type="text/css" id="current-color-scheme">
      .ColorScheme-Highlight {{ color:{accent.lower()}; }}
    </style>
    <linearGradient id="bfb-sheen" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0.18"/>
      <stop offset="50%" stop-color="#ffffff" stop-opacity="0.03"/>
      <stop offset="100%" stop-color="#000000" stop-opacity="0.15"/>
    </linearGradient>
  </defs>
  <rect x="2" y="2" width="44" height="44" rx="9" ry="9" class="ColorScheme-Highlight" fill="currentColor"/>
  <rect x="2" y="2" width="44" height="44" rx="9" ry="9" fill="url(#bfb-sheen)"/>
  <rect x="2.5" y="2.5" width="43" height="43" rx="8.5" ry="8.5" fill="none" stroke="#ffffff" stroke-opacity="0.26" stroke-width="1"/>
  <circle cx="24" cy="24" r="10.5" fill="none" stroke="#ffffff" stroke-width="2.6" stroke-opacity="0.96"/>
  <circle cx="24" cy="13.5" r="2.7" class="ColorScheme-Highlight" fill="currentColor" stroke="#ffffff" stroke-width="2.1"/>
  <circle cx="14.9" cy="29.25" r="2.7" class="ColorScheme-Highlight" fill="currentColor" stroke="#ffffff" stroke-width="2.1"/>
  <circle cx="33.1" cy="29.25" r="2.7" class="ColorScheme-Highlight" fill="currentColor" stroke="#ffffff" stroke-width="2.1"/>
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


def chevron_arrow_svg(size: int, direction: str, default_fg: str) -> str:
    """Pure filled 90-degree navigation chevron (zero strokes, no fill="none" bounding rect).

    GTK4 symbolic icon recoloring forces ``fill: <fg> !important`` onto every shape;
    pure filled geometry stays razor-sharp in GTK3, GTK4/libadwaita, and KDE Plasma 6.
    """
    s = size / 16.0
    # Canonical 16x16 right-pointing filled chevron (arm thickness ~1.48 px, height 7.2 px).
    right_pts = [
        (6.8,  4.4),
        (10.4, 8.0),
        (6.8,  11.6),
        (5.75, 10.55),
        (8.3,  8.0),
        (5.75, 5.45),
    ]
    if direction == "right":
        pts = right_pts
    elif direction == "left":
        pts = [(16.0 - x, y) for x, y in right_pts]
    elif direction == "down":
        pts = [(y, x) for x, y in right_pts]
    else:  # up
        pts = [(y, 16.0 - x) for x, y in right_pts]
    d = "M " + " L ".join(f"{round(x * s, 2):g} {round(y * s, 2):g}" for x, y in pts) + " Z"
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 {size} {size}">
  <defs>
    <style type="text/css" id="current-color-scheme">
      .ColorScheme-Text {{ color:{default_fg}; }}
    </style>
  </defs>
  <path d="{d}" class="ColorScheme-Text" fill="currentColor"/>
</svg>
"""


def window_control_symbolic_svg(size: int, kind: str, default_fg: str) -> str:
    """Pure filled monochrome glyph (zero strokes, no background circle) for GTK3/GTK4/Firefox CSD.

    GTK's symbolic icon loader injects ``fill: <fg> !important`` onto every path/rect in
    ``*-symbolic.svg``. Stroked ``fill="none"`` paths vanish (close X) or turn into solid
    blocks (maximize square), so every glyph here uses pure filled outline geometry.
    """
    s = size / 16.0
    c = size / 2.0

    def pt(x: float, y: float) -> str:
        return f"{round(x * s, 2):g} {round(y * s, 2):g}"

    if kind == "close":
        # 12-vertex filled X polygon (arm length 8.2, arm thickness 1.44 on 16x16 grid).
        u, v, w = 2.39, 3.41, 1.02
        pts = [
            (8.0 - u, 8.0 - v),
            (8.0,     8.0 - w),
            (8.0 + u, 8.0 - v),
            (8.0 + v, 8.0 - u),
            (8.0 + w, 8.0),
            (8.0 + v, 8.0 + u),
            (8.0 + u, 8.0 + v),
            (8.0,     8.0 + w),
            (8.0 - u, 8.0 + v),
            (8.0 - v, 8.0 + u),
            (8.0 - w, 8.0),
            (8.0 - v, 8.0 - u),
        ]
        d = "M " + " L ".join(pt(x, y) for x, y in pts) + " Z"
        body = f'<path d="{d}" class="ColorScheme-Text" fill="currentColor"/>'
    elif kind == "minimize":
        hw = round(3.4 * s, 2)
        bh = round(1.4 * s, 2)
        rx = round(0.35 * s, 2)
        body = (
            f'<rect x="{round(c - hw, 2)}" y="{round(c - bh / 2.0, 2)}" '
            f'width="{round(hw * 2.0, 2)}" height="{bh}" rx="{rx}" '
            f'class="ColorScheme-Text" fill="currentColor"/>'
        )
    elif kind == "maximize":
        # Hollow square compound path (outer CW, inner CCW + evenodd) so GTK's
        # symbolic ``fill: !important`` keeps the interior 100% hollow.
        o0, o1 = round(4.6 * s, 2), round(11.4 * s, 2)
        i0, i1 = round(5.95 * s, 2), round(10.05 * s, 2)
        d = (
            f"M {o0:g} {o0:g} H {o1:g} V {o1:g} H {o0:g} Z "
            f"M {i0:g} {i0:g} V {i1:g} H {i1:g} V {i0:g} Z"
        )
        body = f'<path d="{d}" fill-rule="evenodd" class="ColorScheme-Text" fill="currentColor"/>'
    else:  # restore
        # Overlapping hollow front square + back L-frame, pure filled compound path.
        f0, f1, fy0, fy1 = round(4.3 * s, 2), round(9.9 * s, 2), round(6.1 * s, 2), round(11.7 * s, 2)
        fi0, fi1, fiy0, fiy1 = round(5.55 * s, 2), round(8.65 * s, 2), round(7.35 * s, 2), round(10.45 * s, 2)
        b0, b1, bi0, bi1 = round(6.1 * s, 2), round(11.7 * s, 2), round(7.35 * s, 2), round(10.45 * s, 2)
        by0, by1, byi0, byi1 = round(4.3 * s, 2), round(9.9 * s, 2), round(5.55 * s, 2), round(8.65 * s, 2)
        d = (
            f"M {f0:g} {fy0:g} H {f1:g} V {fy1:g} H {f0:g} Z "
            f"M {fi0:g} {fiy0:g} V {fiy1:g} H {fi1:g} V {fiy0:g} Z "
            f"M {b0:g} {by0:g} H {b1:g} V {by1:g} H {f1:g} V {byi1:g} H {bi1:g} V {byi0:g} H {bi0:g} V {fy0:g} H {b0:g} Z"
        )
        body = f'<path d="{d}" fill-rule="evenodd" class="ColorScheme-Text" fill="currentColor"/>'
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 {size} {size}">
  <defs>
    <style type="text/css" id="current-color-scheme">
      .ColorScheme-Text {{ color:{default_fg}; }}
    </style>
  </defs>
  {body}
</svg>
"""


def window_control_icon_svg(size: int, kind: str, accent: str) -> str:
    """Crisp circular window control icon for panel titlebar applets."""
    c = size / 2.0
    r = round(min(8.5, size * 0.39), 2)
    if kind == "close":
        disc = f'<circle cx="{c}" cy="{c}" r="{r}" class="ColorScheme-Highlight" fill="currentColor"/>'
        gh = round(r * 0.34, 2)
        glyph = (
            f'<path d="M {c - gh} {c - gh} L {c + gh} {c + gh} M {c + gh} {c - gh} L {c - gh} {c + gh}" '
            f'fill="none" stroke="#FFFFFF" stroke-width="1.3" stroke-linecap="round"/>'
        )
    elif kind == "minimize":
        disc = f'<circle cx="{c}" cy="{c}" r="{r}" fill="#4A4944" fill-opacity="0.88"/>'
        hw = round(r * 0.40, 2)
        glyph = f'<rect x="{c - hw}" y="{c - 0.55}" width="{hw * 2}" height="1.2" fill="#F2F1EF"/>'
    elif kind == "maximize":
        disc = f'<circle cx="{c}" cy="{c}" r="{r}" fill="#4A4944" fill-opacity="0.88"/>'
        hs = round(r * 0.38, 2)
        glyph = f'<rect x="{c - hs}" y="{c - hs}" width="{hs * 2}" height="{hs * 2}" fill="none" stroke="#F2F1EF" stroke-width="1.15"/>'
    else:  # restore
        disc = f'<circle cx="{c}" cy="{c}" r="{r}" fill="#4A4944" fill-opacity="0.88"/>'
        hs = round(r * 0.30, 2)
        glyph = (
            f'<rect x="{c - hs - 0.8}" y="{c - hs + 0.8}" width="{hs * 2}" height="{hs * 2}" fill="none" stroke="#F2F1EF" stroke-width="1.1"/>'
            f'<path d="M {c - hs + 0.6} {c - hs - 0.8} H {c + hs + 1.0} V {c + hs - 0.4}" fill="none" stroke="#F2F1EF" stroke-width="1.1"/>'
        )
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 {size} {size}">
  <defs>
    <style type="text/css" id="current-color-scheme">
      .ColorScheme-Highlight {{ color:{accent.lower()}; }}
    </style>
  </defs>
  {disc}
  {glyph}
</svg>
"""


def battery_status_svg(
    size: int,
    level: int,
    charging: bool,
    profile: str | None,
    default_fg: str,
    accent: str,
    missing: bool = False,
) -> str:
    """Horizontal Ubuntu/Unity Ambiance monochrome battery icon with proportional charge fill."""
    if missing:
        body = (
            '<rect x="2.5" y="6" width="15.2" height="10" rx="2" fill="none" '
            'class="ColorScheme-Text" stroke="currentColor" stroke-width="1.45" stroke-dasharray="2.4 1.6" stroke-opacity="0.65"/>'
            '<rect x="18.1" y="8.8" width="1.5" height="4.4" rx="0.7" class="ColorScheme-Text" fill="currentColor" fill-opacity="0.65"/>'
            '<path d="M 8.9 9.3 C 8.9 8.3 11.3 8.2 11.3 9.5 C 11.3 10.4 10.1 10.6 10.1 11.6" '
            'fill="none" class="ColorScheme-NegativeText" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/>'
            '<circle cx="10.1" cy="13.5" r="0.8" class="ColorScheme-NegativeText" fill="currentColor"/>'
        )
        return wrap_colorscheme_svg(size, body, default_fg, accent)

    is_critical = (not charging) and level <= 10
    is_low = (not charging) and (10 < level <= 20)
    frame_cls = "ColorScheme-NegativeText" if is_critical else "ColorScheme-Text"
    bar_cls = (
        "ColorScheme-NegativeText"
        if is_critical
        else ("ColorScheme-NeutralText" if is_low else "ColorScheme-Text")
    )

    if charging:
        bx, by, bw, bh = 1.5, 6.2, 13.0, 9.6
        nub_x, nub_y, nub_w, nub_h = 14.8, 8.9, 1.3, 4.2
        pad = 1.65
    else:
        bx, by, bw, bh = 2.4, 6.0, 15.4, 10.0
        nub_x, nub_y, nub_w, nub_h = 18.1, 8.8, 1.5, 4.4
        pad = 1.75

    parts = [
        f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="2.0" fill="none" '
        f'class="{frame_cls}" stroke="currentColor" stroke-width="1.5"/>',
        f'<rect x="{nub_x}" y="{nub_y}" width="{nub_w}" height="{nub_h}" rx="0.7" '
        f'class="{frame_cls}" fill="currentColor"/>',
    ]

    max_bar_w = bw - 2.0 * pad
    bar_h = round(bh - 2.0 * pad, 2)
    if level > 0:
        fill_w = round(max(1.5, max_bar_w * min(100, level) / 100.0), 2)
        parts.append(
            f'<rect x="{round(bx + pad, 2)}" y="{round(by + pad, 2)}" width="{fill_w}" height="{bar_h}" '
            f'rx="0.9" class="{bar_cls}" fill="currentColor"/>'
        )
    elif not charging:
        cx = round(bx + bw / 2.0, 2)
        parts.append(
            f'<path d="M {cx} 8.4 V 11.4" class="ColorScheme-NegativeText" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>'
            f'<circle cx="{cx}" cy="13.4" r="0.8" class="ColorScheme-NegativeText" fill="currentColor"/>'
        )

    if charging:
        # Unobstructed crisp lightning bolt beside the battery capsule
        parts.append(
            '<path d="M 19.3 4.8 L 16.2 11.3 H 18.5 L 17.4 17.2 L 21.0 10.4 H 18.7 Z" '
            'class="ColorScheme-Text" fill="currentColor"/>'
        )

    if profile == "powersave":
        # Subtle eco leaf indicator pill at bottom-right
        px = 14.3 if charging else 17.5
        parts.append(
            f'<circle cx="{px}" cy="16.8" r="2.1" class="ColorScheme-PositiveText" fill="currentColor"/>'
        )
    elif profile == "performance":
        # Subtle performance accent badge at bottom-right
        px = 14.3 if charging else 17.5
        parts.append(
            f'<path d="M {px} 14.5 L {round(px + 2.2, 2)} 18.3 H {round(px - 2.2, 2)} Z" '
            'class="ColorScheme-Highlight" fill="currentColor"/>'
        )

    return wrap_colorscheme_svg(size, "".join(parts), default_fg, accent)


def power_profile_svg(size: int, kind: str, default_fg: str, accent: str) -> str:
    """Distinct monochrome icons for Power Save (leaf), Balanced (gauge), and Performance (boost gauge)."""
    if kind == "powersave":
        body = (
            '<path d="M 17.8 4.2 C 11.2 4.2 5.6 7.8 5.2 13.8 C 5.0 15.8 6.4 17.2 8.4 17.0 '
            'C 14.4 16.6 17.8 11.0 17.8 4.2 Z" fill="none" class="ColorScheme-Text" '
            'stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/>'
            '<path d="M 4.2 18.0 C 7.2 14.8 10.6 11.8 14.6 8.8" fill="none" '
            'class="ColorScheme-Text" stroke="currentColor" stroke-width="1.55" stroke-linecap="round"/>'
        )
    elif kind == "performance":
        body = (
            '<path d="M 4.4 16.2 A 7.8 7.8 0 1 1 17.6 16.2" fill="none" '
            'class="ColorScheme-Text" stroke="currentColor" stroke-width="1.65" stroke-linecap="round"/>'
            '<path d="M 11.0 13.2 L 15.8 8.2" fill="none" class="ColorScheme-Text" '
            'stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>'
            '<circle cx="11.0" cy="13.2" r="1.6" class="ColorScheme-Text" fill="currentColor"/>'
            '<path d="M 7.0 8.5 L 7.8 9.3 M 11.0 6.8 V 8.0 M 16.2 12.6 H 17.4" fill="none" '
            'class="ColorScheme-Text" stroke="currentColor" stroke-width="1.3" stroke-linecap="round"/>'
        )
    else:  # balanced / speedometer
        body = (
            '<path d="M 4.4 16.2 A 7.8 7.8 0 1 1 17.6 16.2" fill="none" '
            'class="ColorScheme-Text" stroke="currentColor" stroke-width="1.65" stroke-linecap="round"/>'
            '<path d="M 11.0 13.2 V 7.4" fill="none" class="ColorScheme-Text" '
            'stroke="currentColor" stroke-width="1.75" stroke-linecap="round"/>'
            '<circle cx="11.0" cy="13.2" r="1.6" class="ColorScheme-Text" fill="currentColor"/>'
        )
    return wrap_colorscheme_svg(size, body, default_fg, accent)


def audio_volume_svg(size: int, level: str, default_fg: str, accent: str) -> str:
    """Monochrome speaker icon with clean sound wave arcs."""
    cone = (
        '<path d="M 3.5 8.6 H 6.6 L 10.8 4.8 V 17.2 L 6.6 13.4 H 3.5 C 2.95 13.4 2.5 12.95 2.5 12.4 '
        'V 9.6 C 2.5 9.05 2.95 8.6 3.5 8.6 Z" class="ColorScheme-Text" fill="currentColor"/>'
    )
    arc1 = '<path d="M 13.3 8.6 A 3.4 3.4 0 0 1 13.3 13.4" fill="none" class="ColorScheme-Text" stroke="currentColor" stroke-width="1.55" stroke-linecap="round"/>'
    arc2 = '<path d="M 15.5 6.5 A 6.3 6.3 0 0 1 15.5 15.5" fill="none" class="ColorScheme-Text" stroke="currentColor" stroke-width="1.55" stroke-linecap="round"/>'
    arc3 = '<path d="M 17.7 4.5 A 9.1 9.1 0 0 1 17.7 17.5" fill="none" stroke="currentColor" stroke-width="1.55" stroke-linecap="round" class="{cls}"/>'
    if level == "muted":
        waves = (
            '<path d="M 14.0 8.8 L 18.4 13.2 M 18.4 8.8 L 14.0 13.2" fill="none" '
            'class="ColorScheme-NegativeText" stroke="currentColor" stroke-width="1.65" stroke-linecap="round"/>'
        )
    elif level == "low":
        waves = arc1
    elif level == "medium":
        waves = arc1 + arc2
    elif level == "warning":
        waves = arc1 + arc2 + arc3.format(cls="ColorScheme-NeutralText")
    elif level in ("overamplified", "danger"):
        waves = arc1 + arc2 + arc3.format(cls="ColorScheme-NegativeText")
    else:  # high
        waves = arc1 + arc2 + arc3.format(cls="ColorScheme-Text")
    return wrap_colorscheme_svg(size, cone + waves, default_fg, accent)


def microphone_svg(size: int, level: str, default_fg: str, accent: str) -> str:
    """Monochrome capsule microphone icon matching audio speaker stroke weights."""
    op = "0.45" if level == "muted" else ("0.78" if level == "low" else "1.0")
    body = (
        f'<rect x="8.2" y="3.2" width="5.6" height="9.4" rx="2.8" class="ColorScheme-Text" fill="currentColor" fill-opacity="{op}"/>'
        '<path d="M 5.6 10.2 A 5.4 5.4 0 0 0 16.4 10.2 M 11.0 15.6 V 18.6 M 8.0 18.6 H 14.0" '
        'fill="none" class="ColorScheme-Text" stroke="currentColor" stroke-width="1.55" stroke-linecap="round"/>'
    )
    if level == "muted":
        body += (
            '<path d="M 4.4 4.4 L 17.6 17.6" fill="none" class="ColorScheme-NegativeText" '
            'stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/>'
        )
    return wrap_colorscheme_svg(size, body, default_fg, accent)


def wifi_svg(
    size: int,
    bars: int,
    default_fg: str,
    accent: str,
    locked: bool = False,
    limited: bool = False,
    disconnected: bool = False,
    acquiring: bool = False,
) -> str:
    """Concentric Wi-Fi fan icon (unlit arcs at 0.26 opacity, active arcs at 1.0)."""
    # 4 signal tiers: dot (1), inner arc (2), middle arc (3), outer arc (4)
    op_dot = "1.0" if (bars >= 1 and not disconnected) else "0.26"
    op_a1 = "1.0" if (bars >= 2 and not disconnected) else "0.26"
    op_a2 = "1.0" if (bars >= 3 and not disconnected) else "0.26"
    op_a3 = "1.0" if (bars >= 4 and not disconnected) else "0.26"
    parts = [
        f'<path d="M 2.8 8.2 A 11.6 11.6 0 0 1 19.2 8.2" fill="none" class="ColorScheme-Text" stroke="currentColor" stroke-opacity="{op_a3}" stroke-width="1.65" stroke-linecap="round"/>',
        f'<path d="M 5.3 10.9 A 8.1 8.1 0 0 1 16.7 10.9" fill="none" class="ColorScheme-Text" stroke="currentColor" stroke-opacity="{op_a2}" stroke-width="1.65" stroke-linecap="round"/>',
        f'<path d="M 7.9 13.6 A 4.5 4.5 0 0 1 14.1 13.6" fill="none" class="ColorScheme-Text" stroke="currentColor" stroke-opacity="{op_a1}" stroke-width="1.65" stroke-linecap="round"/>',
        f'<circle cx="11.0" cy="16.6" r="1.45" class="ColorScheme-Text" fill="currentColor" fill-opacity="{op_dot}"/>',
    ]
    if disconnected:
        parts.append(
            '<path d="M 4.5 4.5 L 17.5 17.5" fill="none" class="ColorScheme-NegativeText" stroke="currentColor" stroke-width="1.65" stroke-linecap="round"/>'
        )
    elif acquiring:
        parts.append(
            '<circle cx="17.2" cy="16.2" r="0.9" class="ColorScheme-NeutralText" fill="currentColor"/>'
            '<circle cx="19.6" cy="16.2" r="0.9" class="ColorScheme-NeutralText" fill="currentColor"/>'
        )
    elif locked:
        parts.append(
            '<rect x="15.4" y="14.6" width="4.6" height="3.6" rx="0.8" class="ColorScheme-Text" fill="currentColor"/>'
            '<path d="M 16.3 14.6 V 13.3 A 1.4 1.4 0 0 1 19.1 13.3 V 14.6" fill="none" class="ColorScheme-Text" stroke="currentColor" stroke-width="1.2"/>'
        )
    elif limited:
        parts.append(
            '<path d="M 18.0 12.6 V 15.6" class="ColorScheme-NeutralText" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/>'
            '<circle cx="18.0" cy="17.6" r="0.85" class="ColorScheme-NeutralText" fill="currentColor"/>'
        )
    return wrap_colorscheme_svg(size, "".join(parts), default_fg, accent)


def wired_svg(
    size: int,
    state: str,
    default_fg: str,
    accent: str,
) -> str:
    """Clean Ethernet RJ45 / LAN topology monochrome icon."""
    op = "0.42" if state in ("disconnected", "unavailable") else "1.0"
    parts = [
        f'<g class="ColorScheme-Text" stroke="currentColor" fill="none" stroke-width="1.55" opacity="{op}">'
        '<rect x="7.8" y="3.2" width="6.4" height="4.6" rx="1.0"/>'
        '<rect x="3.0" y="14.2" width="5.8" height="4.4" rx="1.0"/>'
        '<rect x="13.2" y="14.2" width="5.8" height="4.4" rx="1.0"/>'
        '<path d="M 11.0 7.8 V 11.0 M 5.9 11.0 H 16.1 M 5.9 11.0 V 14.2 M 16.1 11.0 V 14.2" stroke-linecap="round"/>'
        '</g>'
    ]
    if state in ("disconnected", "unavailable"):
        parts.append(
            '<path d="M 15.2 4.2 L 18.8 7.8 M 18.8 4.2 L 15.2 7.8" fill="none" class="ColorScheme-NegativeText" stroke="currentColor" stroke-width="1.55" stroke-linecap="round"/>'
        )
    elif state == "limited":
        parts.append(
            '<path d="M 18.0 3.8 V 6.8" class="ColorScheme-NeutralText" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/>'
            '<circle cx="18.0" cy="8.7" r="0.85" class="ColorScheme-NeutralText" fill="currentColor"/>'
        )
    return wrap_colorscheme_svg(size, "".join(parts), default_fg, accent)


def bluetooth_svg(size: int, active: bool, default_fg: str, accent: str, locked: bool = False) -> str:
    """Crisp Bluetooth rune monochrome icon."""
    op = "1.0" if active else "0.42"
    parts = [
        f'<path d="M 6.8 6.8 L 15.0 14.8 L 11.0 18.6 V 3.4 L 15.0 7.2 L 6.8 15.2" '
        f'fill="none" class="ColorScheme-Text" stroke="currentColor" stroke-opacity="{op}" '
        'stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>'
    ]
    if not active:
        parts.append(
            '<path d="M 4.6 4.6 L 17.4 17.4" fill="none" class="ColorScheme-Text" stroke="currentColor" stroke-opacity="0.7" stroke-width="1.5" stroke-linecap="round"/>'
        )
    elif locked:
        parts.append(
            '<circle cx="16.8" cy="16.2" r="1.8" class="ColorScheme-Highlight" fill="currentColor"/>'
        )
    return wrap_colorscheme_svg(size, "".join(parts), default_fg, accent)


def misc_monochrome_svg(size: int, kind: str, default_fg: str, accent: str) -> str:
    """Monochrome action and status icons (gear, pin, brightness, bell, clipboard, search, media, power)."""
    if kind == "configure":
        # 8-tooth precision gear matching popup header monochrome icons
        teeth = []
        for i in range(8):
            ang = math.radians(i * 45.0)
            x0, y0 = round(11.0 + 5.7 * math.cos(ang), 2), round(11.0 + 5.7 * math.sin(ang), 2)
            x1, y1 = round(11.0 + 7.6 * math.cos(ang), 2), round(11.0 + 7.6 * math.sin(ang), 2)
            teeth.append(f"M {x0} {y0} L {x1} {y1}")
        body = (
            '<circle cx="11.0" cy="11.0" r="5.3" fill="none" class="ColorScheme-Text" stroke="currentColor" stroke-width="1.75"/>'
            '<circle cx="11.0" cy="11.0" r="2.1" fill="none" class="ColorScheme-Text" stroke="currentColor" stroke-width="1.45"/>'
            f'<path d="{" ".join(teeth)}" fill="none" class="ColorScheme-Text" stroke="currentColor" stroke-width="2.0" stroke-linecap="round"/>'
        )
    elif kind in ("pin", "unpin"):
        # Classic diagonal 45-degree pushpin silhouette (matching Plasma header icons).
        body = (
            '<path d="M 14.5 3.5 L 18.5 7.5 L 17.5 8.5 L 16.8 7.8 L 12.5 11.8 L 14.5 15.2 '
            'L 13.5 16.2 L 10.1 12.8 L 5.2 17.7 L 4.3 16.8 L 9.2 11.9 L 5.8 8.5 L 6.8 7.5 '
            'L 10.2 9.5 L 14.2 5.2 L 13.5 4.5 Z" class="ColorScheme-Text" fill="currentColor"/>'
        )
        if kind == "unpin":
            body += '<path d="M 4.5 4.5 L 17.5 17.5" fill="none" class="ColorScheme-NegativeText" stroke="currentColor" stroke-width="1.65" stroke-linecap="round"/>'
    elif kind in ("brightness-high", "brightness-low"):
        rays = []
        r_out = 8.0 if kind == "brightness-high" else 7.2
        for i in range(8):
            ang = math.radians(i * 45.0)
            x0, y0 = round(11.0 + 5.6 * math.cos(ang), 2), round(11.0 + 5.6 * math.sin(ang), 2)
            x1, y1 = round(11.0 + r_out * math.cos(ang), 2), round(11.0 + r_out * math.sin(ang), 2)
            rays.append(f"M {x0} {y0} L {x1} {y1}")
        body = (
            '<circle cx="11.0" cy="11.0" r="3.6" fill="none" class="ColorScheme-Text" stroke="currentColor" stroke-width="1.65"/>'
            f'<path d="{" ".join(rays)}" fill="none" class="ColorScheme-Text" stroke="currentColor" stroke-width="1.55" stroke-linecap="round"/>'
        )
    elif kind == "keyboard-brightness":
        body = (
            '<path d="M 6.0 15.5 H 16.0 M 11.0 7.0 V 9.2 M 5.8 9.2 L 7.4 10.8 M 16.2 9.2 L 14.6 10.8 '
            'M 3.8 13.2 H 5.8 M 16.2 13.2 H 18.2" fill="none" class="ColorScheme-Text" '
            'stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/>'
            '<path d="M 8.2 15.5 A 2.8 2.8 0 0 1 13.8 15.5" fill="none" class="ColorScheme-Text" stroke="currentColor" stroke-width="1.6"/>'
        )
    elif kind in ("bell", "bell-disabled", "bell-active"):
        body = (
            '<path d="M 11.0 3.8 A 4.6 4.6 0 0 1 15.6 8.4 V 13.0 L 17.4 15.0 H 4.6 L 6.4 13.0 V 8.4 A 4.6 4.6 0 0 1 11.0 3.8 Z" '
            'fill="none" class="ColorScheme-Text" stroke="currentColor" stroke-width="1.55" stroke-linejoin="round"/>'
            '<path d="M 9.3 15.4 A 1.8 1.8 0 0 0 12.7 15.4" fill="none" class="ColorScheme-Text" stroke="currentColor" stroke-width="1.55" stroke-linecap="round"/>'
        )
        if kind == "bell-disabled":
            body += '<path d="M 4.5 4.5 L 17.5 17.5" fill="none" class="ColorScheme-NegativeText" stroke="currentColor" stroke-width="1.65" stroke-linecap="round"/>'
        elif kind == "bell-active":
            body += '<circle cx="15.8" cy="5.6" r="2.0" class="ColorScheme-Highlight" fill="currentColor"/>'
    elif kind == "clipboard":
        body = (
            '<rect x="5.2" y="5.0" width="11.6" height="13.6" rx="1.8" fill="none" class="ColorScheme-Text" stroke="currentColor" stroke-width="1.55"/>'
            '<rect x="8.2" y="3.4" width="5.6" height="2.8" rx="1.1" class="ColorScheme-Text" fill="currentColor"/>'
            '<path d="M 8.0 9.6 H 14.0 M 8.0 12.6 H 14.0 M 8.0 15.4 H 11.8" fill="none" class="ColorScheme-Text" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/>'
        )
    elif kind == "search":
        # Full-bleed pure filled magnifying glass (~87% of 22x22 canvas) with zero
        # strokes so it looks proportional in Plasma SearchField (16px slot) and
        # renders cleanly under GTK4 symbolic fill recoloring.
        body = (
            '<path d="M 9.2 1.5 A 7.7 7.7 0 1 1 9.2 16.9 A 7.7 7.7 0 1 1 9.2 1.5 Z '
            'M 9.2 3.9 A 5.3 5.3 0 1 0 9.2 14.5 A 5.3 5.3 0 1 0 9.2 3.9 Z" '
            'fill-rule="evenodd" class="ColorScheme-Text" fill="currentColor"/>'
            '<path d="M 15.0 13.3 L 20.25 18.55 A 1.2 1.2 0 0 1 18.55 20.25 L 13.3 15.0 Z" '
            'class="ColorScheme-Text" fill="currentColor"/>'
        )
    elif kind == "refresh":
        body = (
            '<path d="M 16.8 11.0 A 5.8 5.8 0 1 1 15.2 6.9 M 16.8 4.4 V 7.6 H 13.6" fill="none" '
            'class="ColorScheme-Text" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round"/>'
        )
    elif kind == "add":
        body = (
            '<path d="M 10.0 4.0 H 12.0 V 10.0 H 18.0 V 12.0 H 12.0 V 18.0 H 10.0 V 12.0 H 4.0 V 10.0 H 10.0 Z" '
            'class="ColorScheme-Text" fill="currentColor"/>'
        )
    elif kind == "remove":
        body = '<rect x="4.0" y="10.0" width="14.0" height="2.0" rx="0.9" class="ColorScheme-Text" fill="currentColor"/>'
    elif kind == "clear":
        # Full-bleed circular badge with hollow X cutout (pure filled evenodd path).
        body = (
            '<path d="M 11.0 2.0 A 9.0 9.0 0 1 1 11.0 20.0 A 9.0 9.0 0 1 1 11.0 2.0 Z '
            'M 8.15 6.75 L 6.75 8.15 L 9.6 11.0 L 6.75 13.85 L 8.15 15.25 L 11.0 12.4 '
            'L 13.85 15.25 L 15.25 13.85 L 12.4 11.0 L 15.25 8.15 L 13.85 6.75 L 11.0 9.6 Z" '
            'fill-rule="evenodd" class="ColorScheme-Text" fill="currentColor"/>'
        )
    elif kind == "ac-adapter":
        body = (
            '<path d="M 8.2 4.0 V 8.2 M 13.8 4.0 V 8.2 M 6.2 8.2 H 15.8 V 11.4 A 4.8 4.8 0 0 1 6.2 11.4 Z M 11.0 16.2 V 18.8" '
            'fill="none" class="ColorScheme-Text" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>'
        )
    elif kind in ("suspend-inhibited", "suspend-uninhibited"):
        body = (
            '<rect x="5.6" y="10.2" width="10.8" height="7.8" rx="1.8" fill="none" class="ColorScheme-Text" stroke="currentColor" stroke-width="1.55"/>'
            '<path d="M 7.8 10.2 V 7.6 A 3.2 3.2 0 0 1 14.2 7.6 V 10.2" fill="none" class="ColorScheme-Text" stroke="currentColor" stroke-width="1.55"/>'
        )
        if kind == "suspend-inhibited":
            body += '<path d="M 4.4 4.4 L 17.6 17.6" fill="none" class="ColorScheme-NegativeText" stroke="currentColor" stroke-width="1.65" stroke-linecap="round"/>'
    elif kind == "media-play":
        body = '<path d="M 7.0 5.2 L 16.8 11.0 L 7.0 16.8 Z" class="ColorScheme-Text" fill="currentColor"/>'
    elif kind == "media-pause":
        body = '<rect x="6.4" y="5.2" width="3.2" height="11.6" rx="0.9" class="ColorScheme-Text" fill="currentColor"/><rect x="12.4" y="5.2" width="3.2" height="11.6" rx="0.9" class="ColorScheme-Text" fill="currentColor"/>'
    elif kind == "media-stop":
        body = '<rect x="5.8" y="5.8" width="10.4" height="10.4" rx="1.4" class="ColorScheme-Text" fill="currentColor"/>'
    elif kind == "media-prev":
        body = '<rect x="5.0" y="5.6" width="2.0" height="10.8" rx="0.8" class="ColorScheme-Text" fill="currentColor"/><path d="M 16.8 5.6 L 8.2 11.0 L 16.8 16.4 Z" class="ColorScheme-Text" fill="currentColor"/>'
    elif kind == "media-next":
        body = '<rect x="15.0" y="5.6" width="2.0" height="10.8" rx="0.8" class="ColorScheme-Text" fill="currentColor"/><path d="M 5.2 5.6 L 13.8 11.0 L 5.2 16.4 Z" class="ColorScheme-Text" fill="currentColor"/>'
    elif kind == "view-grid":
        if size <= 16:
            grid_path = (
                "M 2 2 H 7 V 7 H 2 Z M 3 3 V 6 H 6 V 3 Z "
                "M 9 2 H 14 V 7 H 9 Z M 10 3 V 6 H 13 V 3 Z "
                "M 2 9 H 7 V 14 H 2 Z M 3 10 V 13 H 6 V 10 Z "
                "M 9 9 H 14 V 14 H 9 Z M 10 10 V 13 H 13 V 10 Z"
            )
        elif size <= 22:
            grid_path = (
                "M 3 3 H 10 V 10 H 3 Z M 4 4 V 9 H 9 V 4 Z "
                "M 12 3 H 19 V 10 H 12 Z M 13 4 V 9 H 18 V 4 Z "
                "M 3 12 H 10 V 19 H 3 Z M 4 13 V 18 H 9 V 13 Z "
                "M 12 12 H 19 V 19 H 12 Z M 13 13 V 18 H 18 V 13 Z"
            )
        else:
            grid_path = (
                "M 3 3 H 11 V 11 H 3 Z M 4 4 V 10 H 10 V 4 Z "
                "M 13 3 H 21 V 11 H 13 Z M 14 4 V 10 H 20 V 4 Z "
                "M 3 13 H 11 V 21 H 3 Z M 4 14 V 20 H 10 V 14 Z "
                "M 13 13 H 21 V 21 H 13 Z M 14 14 V 20 H 20 V 14 Z"
            )
        body = f'<path class="ColorScheme-Text" fill="currentColor" fill-rule="evenodd" d="{grid_path}"/>'
        return wrap_colorscheme_svg(size, body, default_fg, accent, viewbox=size)
    elif kind == "view-list":
        body = (
            '<g class="ColorScheme-Text" stroke="currentColor" stroke-width="1.65" stroke-linecap="round">'
            '<path d="M 8.2 6.4 H 17.5 M 8.2 11.0 H 17.5 M 8.2 15.6 H 17.5"/>'
            '</g>'
            '<g class="ColorScheme-Text" fill="currentColor">'
            '<circle cx="4.9" cy="6.4" r="1.15"/><circle cx="4.9" cy="11.0" r="1.15"/><circle cx="4.9" cy="15.6" r="1.15"/>'
            '</g>'
        )
    else:  # view-split
        body = (
            '<rect x="3.5" y="4.5" width="15.0" height="13.0" rx="1.8" fill="none" class="ColorScheme-Text" stroke="currentColor" stroke-width="1.55"/>'
            '<path d="M 11.0 4.8 V 17.2" fill="none" class="ColorScheme-Text" stroke="currentColor" stroke-width="1.55"/>'
        )
    return wrap_colorscheme_svg(size, body, default_fg, accent)


def dialog_password_emblem_svg(accent: str) -> str:
    """High-contrast 48x48 security padlock emblem for authentication dialogs (Polkit)."""
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 48 48">
  <defs>
    <linearGradient id="lock-body" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#f7b733"/>
      <stop offset="100%" stop-color="{accent.lower()}"/>
    </linearGradient>
    <linearGradient id="shackle" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#b8b3ab"/>
      <stop offset="100%" stop-color="#7c7770"/>
    </linearGradient>
  </defs>
  <path d="M 15.5 21 V 14.5 A 8.5 8.5 0 0 1 32.5 14.5 V 21" fill="none" stroke="#4a4742" stroke-width="6.4" stroke-linecap="round"/>
  <path d="M 15.5 21 V 14.5 A 8.5 8.5 0 0 1 32.5 14.5 V 21" fill="none" stroke="url(#shackle)" stroke-width="4.0" stroke-linecap="round"/>
  <rect x="9.5" y="20.5" width="29" height="22" rx="4.5" fill="url(#lock-body)" stroke="#5c2810" stroke-opacity="0.65" stroke-width="1.2"/>
  <rect x="10.7" y="21.7" width="26.6" height="19.6" rx="3.4" fill="none" stroke="#ffffff" stroke-opacity="0.28" stroke-width="1"/>
  <circle cx="24" cy="29.5" r="3.2" fill="#3a190a"/>
  <path d="M 22.3 31.2 H 25.7 L 26.3 37.5 H 21.7 Z" fill="#3a190a"/>
</svg>
"""


def folder_svg(front_top: str, front_bot: str, back_tab: str, emblem_markup: str = "") -> str:
    """Original 64x64 two-tone Yaru-inspired rounded folder SVG (MIT)."""
    emblem_group = (
        f'\n  <g transform="translate(20,25)" opacity="0.92">{emblem_markup}</g>'
        if emblem_markup
        else ""
    )
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">
  <defs>
    <linearGradient id="front-grad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{front_top}"/>
      <stop offset="100%" stop-color="{front_bot}"/>
    </linearGradient>
  </defs>
  <path d="M 6 14 C 6 11.2 8.2 9 11 9 H 24.5 L 29.5 14 H 53 C 55.8 14 58 16.2 58 19 V 26 H 6 Z" fill="{back_tab}"/>
  <rect x="9" y="17" width="46" height="8" rx="2" fill="#FFFFFF" fill-opacity="0.78"/>
  <rect x="5" y="20" width="54" height="35" rx="5.5" fill="url(#front-grad)"/>
  <rect x="5.5" y="20.5" width="53" height="34" rx="5" fill="none" stroke="#FFFFFF" stroke-opacity="0.24" stroke-width="1"/>
  <rect x="5" y="20" width="54" height="35" rx="5.5" fill="none" stroke="#000000" stroke-opacity="0.22" stroke-width="1"/>{emblem_group}
</svg>
"""


def aurorae_button_svg(kind: str, modern_flat: bool, accent: str, close_accent: bool = True) -> str:
    """Generate a multi-state Aurorae button SVG (active/hover/pressed/toggled/inactive/deactivated)."""
    states = [
        ("active-center", 0, True, False, False, False),
        ("hover-center", 24, True, True, False, False),
        ("pressed-center", 48, True, False, True, False),
        ("toggled-center", 72, True, False, False, True),
        ("inactive-center", 96, False, False, False, False),
        ("hover-inactive-center", 120, False, True, False, False),
        ("pressed-inactive-center", 144, False, False, True, False),
        ("deactivated-center", 168, False, False, False, False),
        ("deactivated-inactive-center", 192, False, False, False, False),
    ]
    groups: list[str] = []
    for gid, ox, active, hovered, pressed, toggled in states:
        cx, cy, r = 11.0, 11.0, 8.0
        is_close = kind == "close"
        use_accent = is_close and close_accent and (active or hovered or pressed)
        if modern_flat:
            if use_accent:
                op = "0.86" if pressed else ("1.0" if active else "0.94")
                disc = f'<circle cx="{cx}" cy="{cy}" r="{r}" class="ColorScheme-Highlight" fill="currentColor" fill-opacity="{op}"/>'
                if hovered:
                    disc += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#FFFFFF" fill-opacity="0.12"/>'
                fg = "#FFFFFF"
            else:
                alpha = 0.22 if pressed else (0.16 if hovered else (0.09 if active else 0.06))
                disc = f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#FFFFFF" fill-opacity="{alpha}"/>'
                fg = "#F4F3F1" if (active or hovered) else "#BEB9B2"
        else:
            if use_accent:
                disc = (
                    f'<circle cx="{cx}" cy="{cy}" r="{r}" class="ColorScheme-Highlight" fill="currentColor" '
                    f'stroke="#12100F" stroke-opacity="0.48" stroke-width="0.9"/>'
                )
                if hovered:
                    disc += f'<circle cx="{cx}" cy="{cy}" r="{r - 0.5}" fill="#FFFFFF" fill-opacity="0.12"/>'
                elif pressed:
                    disc += f'<circle cx="{cx}" cy="{cy}" r="{r - 0.5}" fill="#000000" fill-opacity="0.16"/>'
                fg = "#FFFFFF"
            else:
                fill = "#32312E" if pressed else ("#58564F" if hovered else ("#484742" if active else "#43423D"))
                disc = f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="#121110" stroke-opacity="0.42" stroke-width="0.9"/>'
                fg = "#EBEAE7" if (active or hovered) else "#BFBBAE"

        if kind == "close":
            glyph = f'<path d="M 8.4 8.4 L 13.6 13.6 M 13.6 8.4 L 8.4 13.6" fill="none" stroke="{fg}" stroke-width="1.25" stroke-linecap="round"/>'
        elif kind == "minimize":
            y_bar = 10.5 if modern_flat else 11.4
            glyph = f'<rect x="7.5" y="{y_bar}" width="7" height="1.15" fill="{fg}"/>'
        elif kind == "maximize" and not (pressed or toggled):
            glyph = f'<rect x="7.8" y="7.8" width="6.4" height="6.4" fill="none" stroke="{fg}" stroke-width="1.1"/>'
        else:
            glyph = (
                f'<rect x="7.2" y="8.8" width="5.2" height="5.2" fill="none" stroke="{fg}" stroke-width="1.05"/>'
                f'<path d="M 9.0 7.2 H 14.6 V 12.8" fill="none" stroke="{fg}" stroke-width="1.05"/>'
            )

        groups.append(
            f'  <g id="{gid}" transform="translate({ox},0)">'
            f'<rect x="0" y="0" width="22" height="22" fill="#000000" fill-opacity="0"/>'
            f"{disc}{glyph}</g>"
        )

    body = "\n".join(groups)
    defs_block = (
        f"""  <defs>
    <style type="text/css" id="current-color-scheme">
      .ColorScheme-Highlight {{ color:{accent.lower()}; }}
    </style>
  </defs>\n"""
        if close_accent
        else ""
    )
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="214" height="22" viewBox="0 0 214 22">
{defs_block}{body}
</svg>
"""


def generate_aurorae_themes(accent: str) -> None:
    aurorae_root = ROOT / "aurorae"
    if aurorae_root.exists():
        shutil.rmtree(aurorae_root)
    for folder, title, modern_flat, close_accent in (
        ("UnityAmbiance", "Unity Ambiance", False, True),
        ("UnityAmbiance-Modern", "Unity Ambiance Modern", True, True),
        ("UnityAmbiance-Neutral", "Unity Ambiance Neutral", False, False),
        ("UnityAmbiance-Modern-Neutral", "Unity Ambiance Modern Neutral", True, False),
    ):
        out = aurorae_root / folder
        out.mkdir(parents=True, exist_ok=True)
        for kind in ("close", "minimize", "maximize", "restore"):
            (out / f"{kind}.svg").write_text(
                aurorae_button_svg(kind, modern_flat, accent, close_accent=close_accent),
                encoding="utf-8",
            )
        (out / f"{folder}rc").write_text(
            "[General]\n"
            "ButtonWidth=20\n"
            "ButtonHeight=20\n"
            "ButtonSpacing=4\n"
            "ExplicitButtonSpacer=4\n",
            encoding="utf-8",
        )
        (out / "metadata.json").write_text(
            json.dumps(
                {
                    "KPlugin": {
                        "Id": folder,
                        "Name": title,
                        "Description": f"{title} circular window control buttons for top-panel applets and Aurorae",
                        "License": "MIT",
                        "Version": (ROOT / "VERSION").read_text(encoding="utf-8").strip() if (ROOT / "VERSION").is_file() else "1.5.3",
                    }
                },
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
        print(f"generated aurorae/{folder}")


def index_theme(name: str, comment: str, inherits: str) -> str:
    dirs = [
        "actions/16",
        "actions/22",
        "actions/24",
        "actions/scalable",
        "status/16",
        "status/22",
        "status/24",
        "status/32",
        "status/48",
        "status/64",
        "status/scalable",
        "devices/16",
        "devices/22",
        "devices/24",
        "devices/scalable",
        "places/32",
        "places/48",
        "places/64",
        "places/scalable",
    ]
    sections = [
        f"""[Icon Theme]
Name={name}
Comment={comment}
FollowsColorScheme=true
Inherits={inherits}
Example=folder
Directories={",".join(dirs)}"""
    ]
    for sz in (16, 22, 24):
        sections.append(f"[actions/{sz}]\nSize={sz}\nContext=Actions\nType=Fixed")
    sections.append(
        "[actions/scalable]\nSize=22\nContext=Actions\nType=Scalable\nMinSize=16\nMaxSize=64"
    )
    for sz in (16, 22, 24, 32):
        sections.append(f"[status/{sz}]\nSize={sz}\nContext=Status\nType=Fixed")
    for sz in (48, 64):
        sections.append(
            f"[status/{sz}]\nSize={sz}\nContext=Status\nType=Scalable\nMinSize=32\nMaxSize=128"
        )
    sections.append(
        "[status/scalable]\nSize=22\nContext=Status\nType=Scalable\nMinSize=16\nMaxSize=64"
    )
    for sz in (16, 22, 24):
        sections.append(f"[devices/{sz}]\nSize={sz}\nContext=Devices\nType=Fixed")
    sections.append(
        "[devices/scalable]\nSize=22\nContext=Devices\nType=Scalable\nMinSize=16\nMaxSize=64"
    )
    for sz in (32, 48, 64):
        sections.append(
            f"[places/{sz}]\nSize={sz}\nContext=Places\nType=Scalable\nMinSize=16\nMaxSize=256"
        )
    sections.append(
        "[places/scalable]\nSize=64\nContext=Places\nType=Scalable\nMinSize=16\nMaxSize=256"
    )
    return "\n\n".join(sections) + "\n"


def write_many(out: Path, sub_dir: str, svg: str, names: tuple[str, ...] | list[str]) -> None:
    target_dir = out / sub_dir
    for name in names:
        (target_dir / f"{name}.svg").write_text(svg, encoding="utf-8")


def emit_status_and_device_icons(out: Path, default_fg: str, accent: str) -> None:
    """Populate status/ and devices/ with KDE ColorScheme-aware monochrome icons."""
    status_targets = (
        ("status/16", 16),
        ("status/22", 22),
        ("status/24", 24),
        ("status/32", 32),
        ("status/scalable", 22),
    )
    for sub_dir, sz in status_targets:
        # 1. Battery levels (0..100 step 10), charging, and power-profile badges
        for lvl in range(0, 101, 10):
            d3 = f"{lvl:03d}"
            d2 = f"{lvl:02d}" if lvl < 100 else "100"
            plain = battery_status_svg(sz, lvl, False, None, default_fg, accent)
            chg = battery_status_svg(sz, lvl, True, None, default_fg, accent)

            plain_names = [
                f"battery-{d3}",
                f"battery-{d3}-symbolic",
                f"battery-level-{lvl}",
                f"battery-level-{lvl}-symbolic",
            ]
            chg_names = [
                f"battery-{d3}-charging",
                f"battery-{d3}-charging-symbolic",
                f"battery-level-{lvl}-charging-symbolic",
                f"battery-level-{lvl}-plugged-in-symbolic",
            ]
            if d2 != d3:
                plain_names.extend([f"battery-{d2}", f"battery-{d2}-symbolic"])
                chg_names.extend([f"battery-{d2}-charging", f"battery-{d2}-charging-symbolic"])
            if lvl == 100:
                chg_names.append("battery-level-100-charged-symbolic")

            write_many(out, sub_dir, plain, plain_names)
            write_many(out, sub_dir, chg, chg_names)

            for prof in ("powersave", "balanced", "performance"):
                p_badge = None if prof == "balanced" else prof
                p_svg = battery_status_svg(sz, lvl, False, p_badge, default_fg, accent)
                c_svg = battery_status_svg(sz, lvl, True, p_badge, default_fg, accent)
                write_many(
                    out,
                    sub_dir,
                    p_svg,
                    (f"battery-{d3}-profile-{prof}", f"battery-{d3}-profile-{prof}-symbolic"),
                )
                write_many(
                    out,
                    sub_dir,
                    c_svg,
                    (
                        f"battery-{d3}-charging-profile-{prof}",
                        f"battery-{d3}-charging-profile-{prof}-symbolic",
                    ),
                )

        # Semantic battery aliases
        semantic_levels = (
            ("empty", 0),
            ("caution", 10),
            ("low", 20),
            ("good", 60),
            ("full", 100),
        )
        for sname, slvl in semantic_levels:
            write_many(
                out,
                sub_dir,
                battery_status_svg(sz, slvl, False, None, default_fg, accent),
                (f"battery-{sname}", f"battery-{sname}-symbolic"),
            )
            write_many(
                out,
                sub_dir,
                battery_status_svg(sz, slvl, True, None, default_fg, accent),
                (f"battery-{sname}-charging", f"battery-{sname}-charging-symbolic"),
            )
        full_chg = battery_status_svg(sz, 100, True, None, default_fg, accent)
        write_many(
            out,
            sub_dir,
            full_chg,
            (
                "battery-charged",
                "battery-charged-symbolic",
                "battery-full-charged",
                "battery-full-charged-symbolic",
                "battery-full-charging",
                "battery-full-charging-symbolic",
                "battery-ac",
                "battery-ac-symbolic",
            ),
        )
        write_many(
            out,
            sub_dir,
            battery_status_svg(sz, 0, False, None, default_fg, accent, missing=True),
            ("battery-missing", "battery-missing-symbolic", "battery-action-symbolic"),
        )
        write_many(
            out,
            sub_dir,
            battery_status_svg(sz, 80, False, None, default_fg, accent),
            ("battery", "battery-symbolic"),
        )

        # 2. Power profile standalone icons (slider left/right ticks & header)
        write_many(
            out,
            sub_dir,
            power_profile_svg(sz, "powersave", default_fg, accent),
            (
                "battery-profile-powersave",
                "battery-profile-powersave-symbolic",
                "power-profile-power-saver",
                "power-profile-power-saver-symbolic",
                "power-profile-power-saver-rtl-symbolic",
            ),
        )
        write_many(
            out,
            sub_dir,
            power_profile_svg(sz, "balanced", default_fg, accent),
            (
                "battery-profile-balanced",
                "battery-profile-balanced-symbolic",
                "power-profile-balanced",
                "power-profile-balanced-symbolic",
                "speedometer",
                "speedometer-symbolic",
            ),
        )
        write_many(
            out,
            sub_dir,
            power_profile_svg(sz, "performance", default_fg, accent),
            (
                "battery-profile-performance",
                "battery-profile-performance-symbolic",
                "power-profile-performance",
                "power-profile-performance-symbolic",
                "power-profile-performance-rtl-symbolic",
            ),
        )

        # 3. Audio volume & microphone
        for vkey, vnames in (
            ("muted", ("audio-volume-muted", "audio-volume-muted-symbolic", "audio-volume-muted-rtl-symbolic")),
            ("low", ("audio-volume-low", "audio-volume-low-symbolic", "audio-volume-low-rtl-symbolic")),
            ("medium", ("audio-volume-medium", "audio-volume-medium-symbolic", "audio-volume-medium-rtl-symbolic")),
            ("high", ("audio-volume-high", "audio-volume-high-symbolic", "audio-volume-high-rtl-symbolic")),
            ("warning", ("audio-volume-high-warning", "audio-volume-high-warning-symbolic")),
            (
                "overamplified",
                (
                    "audio-volume-overamplified",
                    "audio-volume-overamplified-symbolic",
                    "audio-volume-overamplified-rtl-symbolic",
                    "audio-volume-high-danger",
                    "audio-volume-high-danger-symbolic",
                ),
            ),
        ):
            write_many(out, sub_dir, audio_volume_svg(sz, vkey, default_fg, accent), vnames)

        for mkey in ("muted", "low", "medium", "high"):
            write_many(
                out,
                sub_dir,
                microphone_svg(sz, mkey, default_fg, accent),
                (
                    f"audio-input-microphone-{mkey}",
                    f"audio-input-microphone-{mkey}-symbolic",
                    f"microphone-sensitivity-{mkey}",
                    f"microphone-sensitivity-{mkey}-symbolic",
                ),
            )

        # 4. Wi-Fi & wired networking
        wifi_tiers = (
            (0, ("0", "00", "none")),
            (1, ("20", "25", "weak")),
            (2, ("40", "50", "ok")),
            (3, ("60", "75", "good")),
            (4, ("80", "100", "excellent")),
        )
        for bars, tokens in wifi_tiers:
            plain_w = wifi_svg(sz, bars, default_fg, accent)
            lock_w = wifi_svg(sz, bars, default_fg, accent, locked=True)
            lim_w = wifi_svg(sz, bars, default_fg, accent, limited=True)
            p_names: list[str] = []
            lk_names: list[str] = []
            lm_names: list[str] = []
            for tok in tokens:
                if tok.isalpha():
                    p_names.extend([f"network-wireless-signal-{tok}", f"network-wireless-signal-{tok}-symbolic"])
                    lk_names.extend(
                        [f"network-wireless-signal-{tok}-secure", f"network-wireless-signal-{tok}-secure-symbolic"]
                    )
                else:
                    p_names.extend(
                        [
                            f"network-wireless-{tok}",
                            f"network-wireless-{tok}-symbolic",
                            f"network-wireless-connected-{tok}",
                            f"network-wireless-connected-{tok}-symbolic",
                        ]
                    )
                    lk_names.extend(
                        [
                            f"network-wireless-{tok}-locked",
                            f"network-wireless-{tok}-locked-symbolic",
                            f"network-wireless-connected-{tok}-locked",
                        ]
                    )
                    lm_names.extend([f"network-wireless-{tok}-limited", f"network-wireless-{tok}-limited-symbolic"])
            write_many(out, sub_dir, plain_w, p_names)
            write_many(out, sub_dir, lock_w, lk_names)
            if lm_names:
                write_many(out, sub_dir, lim_w, lm_names)

        write_many(
            out,
            sub_dir,
            wifi_svg(sz, 4, default_fg, accent),
            (
                "network-wireless-connected",
                "network-wireless-connected-symbolic",
                "network-wireless-on",
                "network-wireless-available",
                "network-wireless-symbolic",
            ),
        )
        write_many(
            out,
            sub_dir,
            wifi_svg(sz, 0, default_fg, accent, disconnected=True),
            (
                "network-wireless-disconnected",
                "network-wireless-disconnected-symbolic",
                "network-wireless-offline",
                "network-wireless-offline-symbolic",
                "network-wireless-disabled",
                "network-wireless-disabled-symbolic",
                "network-wireless-off",
            ),
        )
        write_many(
            out,
            sub_dir,
            wifi_svg(sz, 2, default_fg, accent, acquiring=True),
            ("network-wireless-acquiring", "network-wireless-acquiring-symbolic"),
        )
        write_many(
            out,
            sub_dir,
            wifi_svg(sz, 3, default_fg, accent, limited=True),
            ("network-wireless-no-route", "network-wireless-no-route-symbolic"),
        )

        write_many(
            out,
            sub_dir,
            wired_svg(sz, "connected", default_fg, accent),
            (
                "network-wired",
                "network-wired-symbolic",
                "network-wired-activated",
                "network-wired-activated-symbolic",
                "network-wired-available",
                "network-wired-activated-locked",
            ),
        )
        write_many(
            out,
            sub_dir,
            wired_svg(sz, "disconnected", default_fg, accent),
            (
                "network-wired-disconnected",
                "network-wired-disconnected-symbolic",
                "network-wired-unavailable",
                "network-wired-unavailable-symbolic",
                "network-wired-offline-symbolic",
            ),
        )
        write_many(
            out,
            sub_dir,
            wired_svg(sz, "limited", default_fg, accent),
            ("network-wired-activated-limited", "network-wired-no-route-symbolic"),
        )

        # 5. Bluetooth, brightness, notifications, clipboard, AC & sleep inhibition
        write_many(
            out,
            sub_dir,
            bluetooth_svg(sz, True, default_fg, accent),
            (
                "bluetooth-active",
                "bluetooth-active-symbolic",
                "network-bluetooth",
                "network-bluetooth-symbolic",
                "network-bluetooth-activated",
                "network-bluetooth-activated-symbolic",
                "preferences-system-bluetooth-symbolic",
                "preferences-system-bluetooth-activated-symbolic",
            ),
        )
        write_many(
            out,
            sub_dir,
            bluetooth_svg(sz, True, default_fg, accent, locked=True),
            ("network-bluetooth-activated-locked", "network-bluetooth-activated-locked-symbolic"),
        )
        write_many(
            out,
            sub_dir,
            bluetooth_svg(sz, False, default_fg, accent),
            (
                "bluetooth-disabled",
                "bluetooth-disabled-symbolic",
                "bluetooth-disconnected",
                "bluetooth-disconnected-symbolic",
                "bluetooth-hardware-disabled-symbolic",
                "network-bluetooth-inactive",
                "network-bluetooth-inactive-symbolic",
                "preferences-system-bluetooth-inactive-symbolic",
            ),
        )

        write_many(
            out,
            sub_dir,
            misc_monochrome_svg(sz, "brightness-high", default_fg, accent),
            ("display-brightness", "display-brightness-symbolic"),
        )
        write_many(
            out,
            sub_dir,
            misc_monochrome_svg(sz, "keyboard-brightness", default_fg, accent),
            ("input-keyboard-brightness", "keyboard-brightness-symbolic"),
        )
        write_many(
            out,
            sub_dir,
            misc_monochrome_svg(sz, "bell", default_fg, accent),
            (
                "preferences-desktop-notification-bell",
                "preferences-desktop-notification-symbolic",
                "notification-inactive",
                "notification-inactive-symbolic",
                "notification-empty",
                "notifications",
                "notifications-symbolic",
            ),
        )
        write_many(
            out,
            sub_dir,
            misc_monochrome_svg(sz, "bell-active", default_fg, accent),
            ("notification-active", "notification-active-symbolic"),
        )
        write_many(
            out,
            sub_dir,
            misc_monochrome_svg(sz, "bell-disabled", default_fg, accent),
            (
                "notifications-disabled",
                "notifications-disabled-symbolic",
                "notification-disabled",
                "notification-disabled-symbolic",
            ),
        )
        write_many(
            out,
            sub_dir,
            misc_monochrome_svg(sz, "clipboard", default_fg, accent),
            ("klipper", "klipper-symbolic"),
        )
        write_many(
            out,
            sub_dir,
            misc_monochrome_svg(sz, "ac-adapter", default_fg, accent),
            ("ac-adapter", "ac-adapter-symbolic"),
        )
        write_many(
            out,
            sub_dir,
            misc_monochrome_svg(sz, "suspend-inhibited", default_fg, accent),
            ("system-suspend-inhibited", "system-suspend-inhibited-symbolic"),
        )
        write_many(
            out,
            sub_dir,
            misc_monochrome_svg(sz, "suspend-uninhibited", default_fg, accent),
            ("system-suspend-uninhibited", "system-suspend-uninhibited-symbolic"),
        )
        if sub_dir in ("status/16", "status/22", "status/24", "status/scalable"):
            write_many(
                out,
                sub_dir,
                misc_monochrome_svg(sz, "suspend-uninhibited", default_fg, accent),
                ("dialog-password-symbolic",),
            )

    lock_emblem = dialog_password_emblem_svg(accent)
    for lsub in ("status/32", "status/48", "status/64"):
        (out / f"{lsub}/dialog-password.svg").write_text(lock_emblem, encoding="utf-8")

    for dev_dir, sz in (("devices/16", 16), ("devices/22", 22), ("devices/24", 24), ("devices/scalable", 22)):
        write_many(
            out,
            dev_dir,
            battery_status_svg(sz, 80, False, None, default_fg, accent),
            ("battery", "battery-symbolic"),
        )
        write_many(
            out,
            dev_dir,
            bluetooth_svg(sz, True, default_fg, accent),
            ("network-bluetooth", "network-bluetooth-symbolic"),
        )
        write_many(
            out,
            dev_dir,
            misc_monochrome_svg(sz, "ac-adapter", default_fg, accent),
            ("ac-adapter", "ac-adapter-symbolic"),
        )


def main() -> None:
    icons_root = ROOT / "icons"
    specs = [
        (
            "UnityAmbiance",
            "Unity Ambiance",
            "Unity Ambiance icon theme (Yaru apps/places + KDE ColorScheme monochrome battery, tray & action icons)",
            "Yaru,breeze,Yaru-dark,breeze-dark,hicolor",
            "#333333",
            TOKENS["variants"]["light"]["colors"]["accent"],
        ),
        (
            "UnityAmbiance-Dark",
            "Unity Ambiance Dark",
            "Unity Ambiance Dark icon theme (Yaru-dark apps/places + KDE ColorScheme monochrome battery, tray & action icons)",
            "Yaru-dark,Yaru,breeze-dark,breeze,hicolor",
            "#ebebeb",
            TOKENS["variants"]["dark"]["colors"]["accent"],
        ),
    ]

    nav_map = {
        "left": (
            "go-previous",
            "go-previous-symbolic",
            "go-previous-rtl-symbolic",
            "pan-start-symbolic",
            "arrow-left",
            "draw-arrow-back",
        ),
        "right": (
            "go-next",
            "go-next-symbolic",
            "go-next-rtl-symbolic",
            "pan-end-symbolic",
            "arrow-right",
            "draw-arrow-forward",
        ),
        "up": ("go-up", "go-up-symbolic", "pan-up-symbolic", "arrow-up", "draw-arrow-up"),
        "down": ("go-down", "go-down-symbolic", "pan-down-symbolic", "arrow-down", "draw-arrow-down"),
    }

    for theme_id, display_name, comment, inherits, default_fg, accent in specs:
        out = icons_root / theme_id
        if out.exists():
            shutil.rmtree(out)
        for sub in (
            "actions/16",
            "actions/22",
            "actions/24",
            "actions/scalable",
            "status/16",
            "status/22",
            "status/24",
            "status/32",
            "status/48",
            "status/64",
            "status/scalable",
            "devices/16",
            "devices/22",
            "devices/24",
            "devices/scalable",
            "places/32",
            "places/48",
            "places/64",
            "places/scalable",
        ):
            (out / sub).mkdir(parents=True, exist_ok=True)
        (out / "index.theme").write_text(index_theme(display_name, comment, inherits), encoding="utf-8")

        bfb = start_here_svg(accent)
        for psub in ("places/48", "places/64", "places/scalable"):
            (out / f"{psub}/start-here.svg").write_text(bfb, encoding="utf-8")

        # Colored folders & missing KIO category folders
        for fname, (ft, fb, bt) in FOLDER_COLORS.items():
            svg = folder_svg(ft, fb, bt)
            for psub in ("places/32", "places/48", "places/64", "places/scalable"):
                (out / f"{psub}/{fname}.svg").write_text(svg, encoding="utf-8")
        for fname, emblem in FOLDER_EMBLEMS.items():
            svg = folder_svg("#8A857F", "#6D6964", "#DD4814", emblem)
            for psub in ("places/32", "places/48", "places/64", "places/scalable"):
                (out / f"{psub}/{fname}.svg").write_text(svg, encoding="utf-8")

        # Status & device monochrome icon suite
        emit_status_and_device_icons(out, default_fg, accent)

        # Action icons: popup headers, directional chevrons, window controls, power profiles & toolbars
        for sub_dir, sz in (("actions/16", 16), ("actions/22", 22), ("actions/24", 24), ("actions/scalable", 22)):
            menu_svg = open_menu_symbolic_svg(sz, default_fg)
            write_many(out, sub_dir, menu_svg, ("open-menu-symbolic", "application-menu", "application-menu-symbolic"))

            for direction, names in nav_map.items():
                chev = chevron_arrow_svg(sz, direction, default_fg)
                write_many(out, sub_dir, chev, names)

            for wkind in ("close", "minimize", "maximize", "restore"):
                wsvg = window_control_icon_svg(sz, wkind, accent)
                write_many(out, sub_dir, wsvg, (f"window-{wkind}",))
                wsym = window_control_symbolic_svg(sz, wkind, default_fg)
                write_many(out, sub_dir, wsym, (f"window-{wkind}-symbolic",))

            # Popup header gear, pin, brightness, notifications, power profiles & toolbar actions
            write_many(
                out,
                sub_dir,
                misc_monochrome_svg(sz, "configure", default_fg, accent),
                ("configure", "configure-symbolic", "settings-configure", "settings-configure-symbolic"),
            )
            write_many(
                out,
                sub_dir,
                misc_monochrome_svg(sz, "pin", default_fg, accent),
                ("window-pin", "window-pin-symbolic", "pin", "pin-symbolic", "view-pin-symbolic"),
            )
            write_many(
                out,
                sub_dir,
                misc_monochrome_svg(sz, "unpin", default_fg, accent),
                ("window-unpin", "window-unpin-symbolic"),
            )
            write_many(
                out,
                sub_dir,
                misc_monochrome_svg(sz, "brightness-high", default_fg, accent),
                ("brightness-high", "brightness-high-symbolic", "high-brightness", "high-brightness-symbolic"),
            )
            write_many(
                out,
                sub_dir,
                misc_monochrome_svg(sz, "brightness-low", default_fg, accent),
                ("brightness-low", "brightness-low-symbolic", "low-brightness", "low-brightness-symbolic"),
            )
            write_many(
                out,
                sub_dir,
                misc_monochrome_svg(sz, "bell", default_fg, accent),
                (
                    "notifications",
                    "notifications-symbolic",
                    "notification-inactive",
                    "notification-inactive-symbolic",
                    "notification-empty",
                ),
            )
            write_many(
                out,
                sub_dir,
                misc_monochrome_svg(sz, "bell-active", default_fg, accent),
                ("notification-active", "notification-active-symbolic"),
            )
            write_many(
                out,
                sub_dir,
                misc_monochrome_svg(sz, "bell-disabled", default_fg, accent),
                (
                    "notifications-disabled",
                    "notifications-disabled-symbolic",
                    "notification-disabled",
                    "notification-disabled-symbolic",
                ),
            )
            write_many(
                out,
                sub_dir,
                power_profile_svg(sz, "powersave", default_fg, accent),
                ("power-saving-symbolic", "battery-profile-powersave", "battery-profile-powersave-symbolic"),
            )
            write_many(
                out,
                sub_dir,
                power_profile_svg(sz, "balanced", default_fg, accent),
                ("speedometer", "speedometer-symbolic", "battery-profile-balanced", "battery-profile-balanced-symbolic"),
            )
            write_many(
                out,
                sub_dir,
                power_profile_svg(sz, "performance", default_fg, accent),
                ("battery-profile-performance", "battery-profile-performance-symbolic"),
            )
            write_many(
                out,
                sub_dir,
                misc_monochrome_svg(sz, "search", default_fg, accent),
                ("edit-find", "edit-find-symbolic", "search", "search-symbolic", "system-search-symbolic"),
            )
            write_many(
                out,
                sub_dir,
                misc_monochrome_svg(sz, "refresh", default_fg, accent),
                ("view-refresh", "view-refresh-symbolic"),
            )
            write_many(
                out,
                sub_dir,
                misc_monochrome_svg(sz, "add", default_fg, accent),
                ("list-add", "list-add-symbolic"),
            )
            write_many(
                out,
                sub_dir,
                misc_monochrome_svg(sz, "remove", default_fg, accent),
                ("list-remove", "list-remove-symbolic"),
            )
            write_many(
                out,
                sub_dir,
                misc_monochrome_svg(sz, "clear", default_fg, accent),
                ("edit-clear", "edit-clear-symbolic"),
            )
            write_many(
                out,
                sub_dir,
                misc_monochrome_svg(sz, "media-play", default_fg, accent),
                ("media-playback-start", "media-playback-start-symbolic"),
            )
            write_many(
                out,
                sub_dir,
                misc_monochrome_svg(sz, "media-pause", default_fg, accent),
                ("media-playback-pause", "media-playback-pause-symbolic"),
            )
            write_many(
                out,
                sub_dir,
                misc_monochrome_svg(sz, "media-stop", default_fg, accent),
                ("media-playback-stop", "media-playback-stop-symbolic"),
            )
            write_many(
                out,
                sub_dir,
                misc_monochrome_svg(sz, "media-prev", default_fg, accent),
                ("media-skip-backward", "media-skip-backward-symbolic"),
            )
            write_many(
                out,
                sub_dir,
                misc_monochrome_svg(sz, "media-next", default_fg, accent),
                ("media-skip-forward", "media-skip-forward-symbolic"),
            )
            write_many(
                out,
                sub_dir,
                misc_monochrome_svg(sz, "view-grid", default_fg, accent),
                ("view-list-icons", "view-grid-symbolic"),
            )
            write_many(
                out,
                sub_dir,
                misc_monochrome_svg(sz, "view-list", default_fg, accent),
                ("view-list-details", "view-list-symbolic"),
            )
            write_many(
                out,
                sub_dir,
                misc_monochrome_svg(sz, "view-split", default_fg, accent),
                ("view-split-left-right", "view-dual-symbolic"),
            )

        print(f"generated icons/{theme_id}")

    generate_aurorae_themes(TOKENS["variants"]["light"]["colors"]["accent"])


if __name__ == "__main__":
    main()
