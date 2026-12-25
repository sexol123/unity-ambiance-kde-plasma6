#!/usr/bin/env python3
"""Optional System Tray Icon Optical Padding & Style Tweak for Unity Ambiance (KDE Plasma 6).

Two opt-in, 100% user-local, fully reversible modes:

1. ``padding`` (default, recommended):
   Preserves the **original icons and colours** from the user's installed icon
   themes (Yaru-dark, Yaru, breeze-dark, breeze, hicolor, pixmaps), and
   normalises only their **inner optical margins** so oversized full-bleed
   third-party/status tray icons (e.g. Steam ``steam_tray_mono.svg``,
   ``supergfxctl-plasmoid-*``, NVIDIA, Remmina, Discord, OBS, Spotify,
   Flameshot, KeePassXC, qBittorrent, etc.) share the exact same clean margin
   (default 3 px on a 22x22 slot -> 16x16 optical box) as native KDE Plasma
   symbolic tray icons — without touching 48/64 px dock or launcher icons.

   - Original SVGs: preserves vector paths, colours, and ``ColorScheme-Text``
     rules intact; expands/re-centres ``viewBox`` only when visible ink exceeds
     the target optical box.
   - Original PNGs: auto-trims transparent borders via Pillow and fits the
     original artwork cleanly into the target optical box at 16/22/24/32 px.
   - Automatically scans oversized ``hicolor/scalable/status`` and ``Yaru``
     panel SVGs plus live D-Bus ``StatusNotifierWatcher`` tray icon names
     (when running outside sandbox).

2. ``monochrome`` (optional):
   Replaces supported third-party tray icons with crisp ``ColorScheme-Text``
   monochrome symbolic SVGs sized to the same optical box.

Note: Apps that transmit raw RGBA ``IconPixmap`` bitmaps directly over D-Bus
instead of an ``IconName`` (some Electron/Wine apps) bypass icon themes and
cannot be reshaped via theme files.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

STATE_FILENAME = "tray-icons-state.json"
FIXED_TRAY_SIZES = ("16", "22", "24", "32")
THEME_FOLDERS = ("UnityAmbiance", "UnityAmbiance-Dark")
BREEZE_THEME_FOLDERS = ("breeze", "breeze-dark")
DEFAULT_MODE = "padding"
DEFAULT_PADDING_PX = 3  # 3 px margin on 22x22 canvas -> 16x16 optical box (72.7%)
MIN_PADDING_PX = 0
MAX_PADDING_PX = 5

SVG_NS = "http://www.w3.org/2000/svg"
XLINK_NS = "http://www.w3.org/1999/xlink"
ET.register_namespace("", SVG_NS)
ET.register_namespace("xlink", XLINK_NS)

CMD_RE = re.compile(r"([MmZzLlHhVvCcSsQqTtAa])|([-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?)")
NUM_RE = re.compile(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")

# Curated third-party & status tray icon names checked in padding mode.
CURATED_TRAY_ICONS: tuple[str, ...] = (
    # Steam
    "steam_tray_mono",
    "steam_tray_mono_notif",
    "steam-tray",
    "steam-panel",
    "steam-indicator",
    "steam",
    # NVIDIA / hybrid GPU / supergfxctl
    "nvidia-settings",
    "nvidia",
    "nvidia-icon",
    "nvidia-tray",
    "optimus-indicator-nvidia",
    "optimus-tray-nvidia",
    "optimus-tray-intel",
    "prime-nvidia",
    "prime-hybrid",
    "prime-intel",
    "prime-indicator",
    "supergfxctl-plasmoid-dgpu-active",
    "supergfxctl-plasmoid-dgpu-off",
    "supergfxctl-plasmoid-dgpu-suspended",
    "supergfxctl-plasmoid-gpu-hybrid",
    "supergfxctl-plasmoid-gpu-hybrid-active",
    "supergfxctl-plasmoid-gpu-integrated",
    "supergfxctl-plasmoid-gpu-integrated-active",
    "supergfxctl-plasmoid-gpu-dedicated",
    "supergfxctl-plasmoid-gpu-dedicated-active",
    "supergfxctl-plasmoid-gpu-vfio",
    "supergfxctl-plasmoid-gpu-vfio-active",
    "supergfxctl-plasmoid-gpu-compute",
    "supergfxctl-plasmoid-gpu-compute-active",
    "supergfxctl-plasmoid-gpu-egpu",
    "supergfxctl-plasmoid-gpu-egpu-active",
    # Remote desktop / communication / gaming / utilities
    "org.remmina.Remmina-status",
    "discord-tray",
    "discord-tray-unread",
    "discord-tray-muted",
    "discord-tray-deafened",
    "discord",
    "vesktop-tray",
    "vesktop",
    "obs-tray",
    "obs-tray-active",
    "com.obsproject.Studio",
    "spotify-indicator",
    "spotify-tray",
    "spotify-client",
    "flameshot-tray",
    "flameshot-monochrome",
    "flameshot",
    "keepassxc-tray",
    "keepassxc-unlocked",
    "keepassxc-locked",
    "keepassxc-monochrome-light",
    "keepassxc-monochrome-dark",
    "qbittorrent-tray",
    "qbittorrent-tray-dark",
    "qbittorrent-tray-light",
    "transmission-tray-icon",
    "dropboxstatus-idle",
    "dropboxstatus-busy",
    "dropboxstatus-busy2",
    "dropboxstatus-logo",
    "Nextcloud_ok",
    "Nextcloud_sync",
    "syncthing-tray",
    "syncthing-default",
    "vlc-panel",
    "vlc",
    "slack-tray",
    "thunderbird-tray",
    "zoom-tray",
    "openrgb",
    "corectrl",
    "coolercontrol",
    "bitwarden",
    "signal-desktop",
    "element-desktop",
    "telegram",
    "telegram-panel",
    "telegram-desktop",
    "org.telegram.desktop",
    "antigravity",
)


# ---------------------------------------------------------------------------
# Optional monochrome symbolic SVG catalog (used only when mode == "monochrome")
# ---------------------------------------------------------------------------


def _svg_wrap(body: str, *, fg: str, accent: str = "#DD4814", padding_px: int = DEFAULT_PADDING_PX) -> str:
    # Base glyphs are authored for ~16x16 optical box (3 px pad) on 22x22.
    # Scale around center (11,11); padding=0 fills nearly the full 22x22 canvas
    # (clamped to 20.5 px so strokes never clip at the viewport edge).
    target_inner = max(12.0, min(20.5, 22.0 - 2.0 * padding_px))
    scale = target_inner / 16.0
    if abs(scale - 1.0) > 0.01:
        tx = 11.0 * (1.0 - scale)
        wrapped = f'<g transform="translate({tx:.2f} {tx:.2f}) scale({scale:.4f})">{body}</g>'
    else:
        wrapped = body
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<svg xmlns="http://www.w3.org/2000/svg" width="22" height="22" viewBox="0 0 22 22">\n'
        '  <defs>\n'
        '    <style id="current-color-scheme" type="text/css">\n'
        f'      .ColorScheme-Text {{ color:{fg}; }}\n'
        f'      .ColorScheme-Highlight {{ color:{accent}; }}\n'
        '    </style>\n'
        '  </defs>\n'
        f'  {wrapped}\n'
        '</svg>\n'
    )


def _notif_dot() -> str:
    return '<circle cx="17.2" cy="17.2" r="2.3" class="ColorScheme-Highlight" fill="currentColor"/>'


def _steam_body(*, notif: bool = False) -> str:
    core = (
        '<g class="ColorScheme-Text" fill="currentColor">'
        '<path fill-rule="evenodd" d="M 11 3.8 A 7.2 7.2 0 1 1 4.1 13.1 L 7.4 14.5 '
        'A 2.2 2.2 0 1 0 10.6 13.7 L 12.8 10.8 A 2.6 2.6 0 1 0 13.5 5.8 '
        'A 2.6 2.6 0 0 0 11.0 8.9 L 8.9 11.7 A 2.2 2.2 0 0 0 7.7 12.0 L 3.9 10.4 '
        'A 7.2 7.2 0 0 1 11 3.8 Z '
        'M 13.5 7.0 A 1.4 1.4 0 1 1 13.5 9.8 A 1.4 1.4 0 1 1 13.5 7.0 Z '
        'M 8.7 13.1 A 1.1 1.1 0 1 1 8.7 15.3 A 1.1 1.1 0 1 1 8.7 13.1 Z"/>'
        '</g>'
    )
    return core + (_notif_dot() if notif else "")


def _nvidia_body() -> str:
    return (
        '<g class="ColorScheme-Text" fill="none" stroke="currentColor" stroke-width="1.5" '
        'stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M 3.5 11.2 C 5.6 7.4 8.2 6.0 11.2 6.0 C 14.4 6.0 16.8 7.6 18.5 11.0 '
        'C 16.7 14.4 14.3 16.0 11.2 16.0 C 8.3 16.0 5.9 14.5 4.2 11.8"/>'
        '<path d="M 7.0 11.0 C 8.1 9.1 9.6 8.3 11.3 8.3 C 13.1 8.3 14.5 9.3 15.4 11.0 '
        'C 14.4 12.8 13.0 13.7 11.3 13.7 C 9.9 13.7 8.9 12.9 8.4 11.5"/>'
        '<circle cx="11.3" cy="11.0" r="1.2" fill="currentColor" stroke="none"/>'
        '</g>'
    )


def _discord_body(*, notif: bool = False, muted: bool = False) -> str:
    core = (
        '<g class="ColorScheme-Text" fill="currentColor">'
        '<path fill-rule="evenodd" d="M 7.2 5.6 C 6.0 6.0 5.0 6.7 4.4 7.6 '
        'C 3.6 9.8 3.5 12.2 4.1 14.5 C 5.1 15.4 6.3 16.0 7.6 16.3 L 8.4 15.0 '
        'C 9.2 15.2 10.1 15.3 11.0 15.3 C 11.9 15.3 12.8 15.2 13.6 15.0 L 14.4 16.3 '
        'C 15.7 16.0 16.9 15.4 17.9 14.5 C 18.5 12.2 18.4 9.8 17.6 7.6 '
        'C 17.0 6.7 16.0 6.0 14.8 5.6 L 14.2 6.8 C 13.2 6.5 12.1 6.4 11.0 6.4 '
        'C 9.9 6.4 8.8 6.5 7.8 6.8 Z '
        'M 8.5 10.2 A 1.25 1.25 0 1 1 8.5 12.7 A 1.25 1.25 0 1 1 8.5 10.2 Z '
        'M 13.5 10.2 A 1.25 1.25 0 1 1 13.5 12.7 A 1.25 1.25 0 1 1 13.5 10.2 Z"/>'
        '</g>'
    )
    if muted:
        core += '<path d="M 4.5 17.5 L 17.5 4.5" fill="none" class="ColorScheme-Text" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/>'
    if notif:
        core += _notif_dot()
    return core


def _obs_body(*, active: bool = False) -> str:
    core = (
        '<g class="ColorScheme-Text" fill="none" stroke="currentColor" stroke-width="1.6">'
        '<circle cx="11" cy="11" r="6.6"/>'
        '<circle cx="11" cy="7.9" r="2.1" fill="currentColor" stroke="none"/>'
        '<circle cx="8.3" cy="12.6" r="2.1" fill="currentColor" stroke="none"/>'
        '<circle cx="13.7" cy="12.6" r="2.1" fill="currentColor" stroke="none"/>'
        '</g>'
    )
    return core + (_notif_dot() if active else "")


def _spotify_body() -> str:
    return (
        '<g class="ColorScheme-Text" fill="none" stroke="currentColor" stroke-linecap="round">'
        '<circle cx="11" cy="11" r="6.8" stroke-width="1.45"/>'
        '<path d="M 7.1 9.0 C 9.7 8.2 12.8 8.4 15.1 9.6" stroke-width="1.4"/>'
        '<path d="M 7.7 11.4 C 9.9 10.8 12.4 11.0 14.3 12.0" stroke-width="1.3"/>'
        '<path d="M 8.4 13.7 C 10.1 13.3 12.0 13.4 13.5 14.2" stroke-width="1.2"/>'
        '</g>'
    )


def _flameshot_body() -> str:
    return (
        '<g class="ColorScheme-Text" fill="currentColor">'
        '<path d="M 11.3 4.0 C 12.5 6.8 10.3 8.1 10.8 10.1 C 11.9 9.1 12.7 7.8 12.9 6.6 '
        'C 15.2 8.2 16.4 10.6 15.8 13.3 C 15.3 15.8 13.3 17.6 10.8 17.6 '
        'C 7.9 17.6 5.8 15.3 6.2 12.3 C 6.5 9.6 8.8 7.7 11.3 4.0 Z"/>'
        '</g>'
    )


def _keepassxc_body(*, locked: bool = False) -> str:
    core = (
        '<g class="ColorScheme-Text" fill="none" stroke="currentColor" stroke-width="1.5" '
        'stroke-linecap="round" stroke-linejoin="round">'
        '<circle cx="11" cy="8.2" r="3.4"/>'
        '<path d="M 11 11.6 V 17.6 M 11 14.4 H 13.6 M 11 16.6 H 13.0"/>'
        '</g>'
    )
    if locked:
        core += '<circle cx="16.8" cy="16.8" r="2.1" class="ColorScheme-Text" fill="currentColor"/>'
    return core


def _qbittorrent_body() -> str:
    return (
        '<g class="ColorScheme-Text" fill="none" stroke="currentColor" stroke-width="1.5" '
        'stroke-linecap="round" stroke-linejoin="round">'
        '<circle cx="8.0" cy="11.0" r="2.7"/>'
        '<path d="M 10.7 8.4 V 16.8"/>'
        '<circle cx="14.2" cy="11.0" r="2.7"/>'
        '<path d="M 11.5 5.2 V 13.6"/>'
        '</g>'
    )


def _transmission_body() -> str:
    return (
        '<g class="ColorScheme-Text" fill="none" stroke="currentColor" stroke-width="1.5" '
        'stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M 7.0 5.0 H 15.0 M 11.0 5.0 V 14.5"/>'
        '<path d="M 8.2 12.0 L 11.0 15.0 L 13.8 12.0"/>'
        '<path d="M 5.5 16.8 H 16.5"/>'
        '</g>'
    )


def _cloud_sync_body(*, active: bool = False) -> str:
    core = (
        '<g class="ColorScheme-Text" fill="none" stroke="currentColor" stroke-width="1.5" '
        'stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M 6.5 15.2 H 15.6 A 2.6 2.6 0 0 0 15.8 10.1 A 4.0 4.0 0 0 0 8.1 8.8 '
        'A 3.1 3.1 0 0 0 6.5 15.2 Z"/>'
        '</g>'
    )
    return core + (_notif_dot() if active else "")


def _syncthing_body() -> str:
    return (
        '<g class="ColorScheme-Text" fill="none" stroke="currentColor" stroke-width="1.4">'
        '<circle cx="11" cy="11" r="6.6"/>'
        '<path d="M 6.4 13.0 L 11.3 11.3 L 15.0 7.6 M 11.3 11.3 L 14.8 14.0"/>'
        '<circle cx="6.4" cy="13.0" r="1.3" fill="currentColor" stroke="none"/>'
        '<circle cx="11.3" cy="11.3" r="1.4" fill="currentColor" stroke="none"/>'
        '<circle cx="15.0" cy="7.6" r="1.3" fill="currentColor" stroke="none"/>'
        '<circle cx="14.8" cy="14.0" r="1.3" fill="currentColor" stroke="none"/>'
        '</g>'
    )


def _vlc_body() -> str:
    return (
        '<g class="ColorScheme-Text" fill="none" stroke="currentColor" stroke-width="1.45" '
        'stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M 9.6 5.0 H 12.4 L 15.2 15.2 H 6.8 Z"/>'
        '<path d="M 8.6 9.0 H 13.4 M 7.7 12.2 H 14.3 M 5.2 16.8 H 16.8"/>'
        '</g>'
    )


def _slack_body() -> str:
    return (
        '<g class="ColorScheme-Text" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round">'
        '<path d="M 8.6 5.2 V 16.8 M 13.4 5.2 V 16.8 M 5.2 8.6 H 16.8 M 5.2 13.4 H 16.8"/>'
        '</g>'
    )


def _mail_body() -> str:
    return (
        '<g class="ColorScheme-Text" fill="none" stroke="currentColor" stroke-width="1.5" '
        'stroke-linecap="round" stroke-linejoin="round">'
        '<rect x="4.0" y="6.2" width="14.0" height="9.6" rx="1.6"/>'
        '<path d="M 4.6 7.0 L 11.0 11.8 L 17.4 7.0"/>'
        '</g>'
    )


def _telegram_body() -> str:
    return (
        '<g class="ColorScheme-Text" fill="none" stroke="currentColor" stroke-width="1.5" '
        'stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M 17.5 4.8 L 3.8 10.2 L 8.6 12.1 L 14.8 7.5 L 10.2 13.0 L 14.6 16.4 Z"/>'
        '</g>'
    )


def _video_cam_body() -> str:
    return (
        '<g class="ColorScheme-Text" fill="none" stroke="currentColor" stroke-width="1.5" '
        'stroke-linecap="round" stroke-linejoin="round">'
        '<rect x="4.0" y="7.2" width="9.6" height="7.6" rx="1.6"/>'
        '<path d="M 13.6 9.8 L 17.8 7.6 V 14.4 L 13.6 12.2 Z"/>'
        '</g>'
    )


def _is_light_color_hex(hex_str: str) -> bool:
    s = hex_str.lstrip("#")
    if len(s) == 3:
        s = "".join(c * 2 for c in s)
    if len(s) != 6:
        return False
    try:
        r = int(s[0:2], 16) / 255.0
        g = int(s[2:4], 16) / 255.0
        b = int(s[4:6], 16) / 255.0
    except ValueError:
        return False
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    sat = max(r, g, b) - min(r, g, b)
    return lum >= 0.72 and sat <= 0.18


def adapt_svg_for_light_panel(svg_text: str, *, fg: str = "#232629") -> str:
    """Recolour monochrome white/light hardcoded SVG ink to dark ink for light panels."""
    if "ColorScheme-Text" in svg_text:
        return svg_text
    hex_matches = re.findall(r"#[0-9a-fA-F]{3}(?:[0-9a-fA-F]{3})?\b", svg_text)
    if hex_matches and all(_is_light_color_hex(h) for h in hex_matches):
        updated = re.sub(r"#[0-9a-fA-F]{3}(?:[0-9a-fA-F]{3})?\b", fg, svg_text)
        updated = re.sub(r'(fill|stroke)\s*:\s*white\b', rf'\1:{fg}', updated, flags=re.IGNORECASE)
        updated = re.sub(r'(fill|stroke)="white"', rf'\1="{fg}"', updated, flags=re.IGNORECASE)
        return updated
    if re.search(r'(?:fill|stroke)\s*[:=]\s*["\']?white\b', svg_text, flags=re.IGNORECASE) and not hex_matches:
        updated = re.sub(r'(fill|stroke)\s*:\s*white\b', rf'\1:{fg}', svg_text, flags=re.IGNORECASE)
        return re.sub(r'(fill|stroke)="white"', rf'\1="{fg}"', updated, flags=re.IGNORECASE)
    return svg_text


TRAY_ICON_CATALOG: dict[str, str] = {
    "steam_tray_mono": _steam_body(notif=False),
    "steam_tray_mono_notif": _steam_body(notif=True),
    "steam-tray": _steam_body(notif=False),
    "steam-panel": _steam_body(notif=False),
    "steam-indicator": _steam_body(notif=False),
    "nvidia-settings": _nvidia_body(),
    "nvidia": _nvidia_body(),
    "nvidia-icon": _nvidia_body(),
    "nvidia-tray": _nvidia_body(),
    "optimus-indicator-nvidia": _nvidia_body(),
    "prime-nvidia": _nvidia_body(),
    "prime-indicator": _nvidia_body(),
    "discord-tray": _discord_body(),
    "discord-tray-unread": _discord_body(notif=True),
    "discord-tray-muted": _discord_body(muted=True),
    "discord-tray-deafened": _discord_body(muted=True),
    "vesktop-tray": _discord_body(),
    "obs-tray": _obs_body(active=False),
    "obs-tray-active": _obs_body(active=True),
    "spotify-indicator": _spotify_body(),
    "spotify-tray": _spotify_body(),
    "flameshot-tray": _flameshot_body(),
    "flameshot-monochrome": _flameshot_body(),
    "keepassxc-tray": _keepassxc_body(locked=False),
    "keepassxc-unlocked": _keepassxc_body(locked=False),
    "keepassxc-locked": _keepassxc_body(locked=True),
    "keepassxc-monochrome-light": _keepassxc_body(locked=False),
    "keepassxc-monochrome-dark": _keepassxc_body(locked=False),
    "qbittorrent-tray": _qbittorrent_body(),
    "qbittorrent-tray-dark": _qbittorrent_body(),
    "qbittorrent-tray-light": _qbittorrent_body(),
    "transmission-tray-icon": _transmission_body(),
    "dropboxstatus-idle": _cloud_sync_body(active=False),
    "dropboxstatus-busy": _cloud_sync_body(active=True),
    "Nextcloud_ok": _cloud_sync_body(active=False),
    "Nextcloud_sync": _cloud_sync_body(active=True),
    "syncthing-tray": _syncthing_body(),
    "syncthing-default": _syncthing_body(),
    "vlc-panel": _vlc_body(),
    "slack-tray": _slack_body(),
    "thunderbird-tray": _mail_body(),
    "zoom-tray": _video_cam_body(),
    "telegram": _telegram_body(),
    "telegram-panel": _telegram_body(),
    "telegram-desktop": _telegram_body(),
    "org.telegram.desktop": _telegram_body(),
}


# ---------------------------------------------------------------------------
# Optical padding normaliser (preserves original SVG & PNG artwork/colours)
# ---------------------------------------------------------------------------


def _parse_float(raw: str | None, default: float = 0.0) -> float:
    if not raw:
        return default
    m = NUM_RE.search(raw)
    return float(m.group(0)) if m else default


def _path_bbox(d: str) -> tuple[float, float, float, float] | None:
    tokens = [m.group(1) or m.group(2) for m in CMD_RE.finditer(d)]
    i = 0
    cmd = ""
    cx = cy = sx = sy = 0.0
    xs: list[float] = []
    ys: list[float] = []

    def add(x: float, y: float) -> None:
        xs.append(x)
        ys.append(y)

    n = len(tokens)
    while i < n:
        t = tokens[i]
        if t.isalpha():
            cmd = t
            i += 1
            if cmd in ("Z", "z"):
                cx, cy = sx, sy
            continue
        if cmd in ("M", "L", "T"):
            if i + 1 >= n:
                break
            cx, cy = float(tokens[i]), float(tokens[i + 1])
            i += 2
            if cmd == "M":
                sx, sy = cx, cy
                cmd = "L"
            add(cx, cy)
        elif cmd in ("m", "l", "t"):
            if i + 1 >= n:
                break
            cx += float(tokens[i])
            cy += float(tokens[i + 1])
            i += 2
            if cmd == "m":
                sx, sy = cx, cy
                cmd = "l"
            add(cx, cy)
        elif cmd == "H":
            cx = float(tokens[i])
            i += 1
            add(cx, cy)
        elif cmd == "h":
            cx += float(tokens[i])
            i += 1
            add(cx, cy)
        elif cmd == "V":
            cy = float(tokens[i])
            i += 1
            add(cx, cy)
        elif cmd == "v":
            cy += float(tokens[i])
            i += 1
            add(cx, cy)
        elif cmd == "C":
            if i + 5 >= n:
                break
            vals = [float(tokens[i + k]) for k in range(6)]
            i += 6
            add(vals[0], vals[1])
            add(vals[2], vals[3])
            cx, cy = vals[4], vals[5]
            add(cx, cy)
        elif cmd == "c":
            if i + 5 >= n:
                break
            vals = [float(tokens[i + k]) for k in range(6)]
            i += 6
            add(cx + vals[0], cy + vals[1])
            add(cx + vals[2], cy + vals[3])
            cx += vals[4]
            cy += vals[5]
            add(cx, cy)
        elif cmd in ("S", "Q"):
            if i + 3 >= n:
                break
            vals = [float(tokens[i + k]) for k in range(4)]
            i += 4
            add(vals[0], vals[1])
            cx, cy = vals[2], vals[3]
            add(cx, cy)
        elif cmd in ("s", "q"):
            if i + 3 >= n:
                break
            vals = [float(tokens[i + k]) for k in range(4)]
            i += 4
            add(cx + vals[0], cy + vals[1])
            cx += vals[2]
            cy += vals[3]
            add(cx, cy)
        elif cmd == "A":
            if i + 6 >= n:
                break
            x, y = float(tokens[i + 5]), float(tokens[i + 6])
            i += 7
            add(cx, cy)
            cx, cy = x, y
            add(cx, cy)
        elif cmd == "a":
            if i + 6 >= n:
                break
            x, y = float(tokens[i + 5]), float(tokens[i + 6])
            i += 7
            add(cx, cy)
            cx += x
            cy += y
            add(cx, cy)
        else:
            i += 1

    if not xs:
        return None
    return (min(xs), min(ys), max(xs), max(ys))


def _svg_viewbox(root: ET.Element) -> tuple[float, float, float, float]:
    vb = root.attrib.get("viewBox")
    if vb:
        parts = [float(v) for v in re.split(r"[\s,]+", vb.strip()) if v]
        if len(parts) == 4 and parts[2] > 0 and parts[3] > 0:
            return (parts[0], parts[1], parts[2], parts[3])
    w = _parse_float(root.attrib.get("width"), 22.0)
    h = _parse_float(root.attrib.get("height"), w or 22.0)
    return (0.0, 0.0, w if w > 0 else 22.0, h if h > 0 else 22.0)


def _is_invisible_el(el: ET.Element) -> bool:
    if el.attrib.get("opacity") in ("0", "0.0"):
        return True
    style = el.attrib.get("style", "")
    if "opacity:0" in style.replace(" ", "") and "fill-opacity:0." not in style.replace(" ", ""):
        return True
    if el.attrib.get("fill") == "none" and el.attrib.get("stroke") in (None, "", "none"):
        return True
    return False


def _measure_svg_ink(root: ET.Element, vb: tuple[float, float, float, float]) -> tuple[float, float, float, float] | None:
    """Estimate visible ink bbox in viewBox coords. Returns None if complex transforms are used."""
    vx, vy, vw, vh = vb
    has_transform = any("transform" in el.attrib for el in root.iter() if el is not root)
    if has_transform:
        # Conservative fallback: treat full viewBox as ink if it's non-22x22, else skip.
        return None

    bbs: list[tuple[float, float, float, float]] = []
    for el in root.iter():
        tag = el.tag.split("}")[-1]
        if tag in ("defs", "clipPath", "mask", "metadata", "title", "desc"):
            continue
        if _is_invisible_el(el):
            continue
        if tag == "path" and "d" in el.attrib:
            b = _path_bbox(el.attrib["d"])
            if b:
                bbs.append(b)
        elif tag == "rect":
            x = _parse_float(el.attrib.get("x"), 0.0)
            y = _parse_float(el.attrib.get("y"), 0.0)
            w = _parse_float(el.attrib.get("width"), 0.0)
            h = _parse_float(el.attrib.get("height"), 0.0)
            if w > 0 and h > 0:
                bbs.append((x, y, x + w, y + h))
        elif tag == "circle":
            cx = _parse_float(el.attrib.get("cx"), 0.0)
            cy = _parse_float(el.attrib.get("cy"), 0.0)
            r = _parse_float(el.attrib.get("r"), 0.0)
            if r > 0:
                bbs.append((cx - r, cy - r, cx + r, cy + r))
        elif tag == "ellipse":
            cx = _parse_float(el.attrib.get("cx"), 0.0)
            cy = _parse_float(el.attrib.get("cy"), 0.0)
            rx = _parse_float(el.attrib.get("rx"), 0.0)
            ry = _parse_float(el.attrib.get("ry"), 0.0)
            if rx > 0 and ry > 0:
                bbs.append((cx - rx, cy - ry, cx + rx, cy + ry))
        elif tag in ("polygon", "polyline") and "points" in el.attrib:
            nums = [float(v) for v in NUM_RE.findall(el.attrib["points"])]
            if len(nums) >= 4:
                xs = nums[0::2]
                ys = nums[1::2]
                bbs.append((min(xs), min(ys), max(xs), max(ys)))
        elif tag == "line":
            x1, y1 = _parse_float(el.attrib.get("x1")), _parse_float(el.attrib.get("y1"))
            x2, y2 = _parse_float(el.attrib.get("x2")), _parse_float(el.attrib.get("y2"))
            bbs.append((min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2)))

    if not bbs:
        return None
    x0 = max(vx, min(b[0] for b in bbs))
    y0 = max(vy, min(b[1] for b in bbs))
    x1 = min(vx + vw, max(b[2] for b in bbs))
    y1 = min(vy + vh, max(b[3] for b in bbs))
    if x1 <= x0 or y1 <= y0:
        return None
    return (x0, y0, x1, y1)


def normalize_svg_padding(svg_text: str, *, padding_px: int = DEFAULT_PADDING_PX, force: bool = False) -> str | None:
    """Re-frame an original SVG's viewBox to enforce uniform optical padding on a 22x22 canvas.

    Preserves 100% of original paths, colours, gradients, and ``ColorScheme-Text`` styles.
    Returns ``None`` if ``padding_px <= 0`` or the SVG already has sufficient inner margins
    (unless ``force=True``).
    """
    if padding_px <= 0 and not force:
        return None
    try:
        root = ET.fromstring(svg_text)
    except ET.ParseError:
        return None

    vx, vy, vw, vh = _svg_viewbox(root)
    target_ratio = max(0.50, min(0.90, (22.0 - 2.0 * padding_px) / 22.0))
    ink = _measure_svg_ink(root, (vx, vy, vw, vh))

    if ink is not None:
        ix0, iy0, ix1, iy1 = ink
        ink_w = ix1 - ix0
        ink_h = iy1 - iy0
        fill_ratio = max(ink_w / vw, ink_h / vh)
        if not force and fill_ratio <= target_ratio + 0.04:
            return None
        cx = (ix0 + ix1) / 2.0
        cy = (iy0 + iy1) / 2.0
        ink_span = max(ink_w, ink_h)
    else:
        # SVG uses internal transforms — only re-frame if forced or non-standard viewBox
        if not force and (abs(vw - 22.0) < 0.5 and abs(vh - 22.0) < 0.5):
            return None
        cx = vx + vw / 2.0
        cy = vy + vh / 2.0
        ink_span = max(vw, vh)

    new_side = ink_span / target_ratio
    nx = cx - new_side / 2.0
    ny = cy - new_side / 2.0
    root.attrib["viewBox"] = f"{nx:.2f} {ny:.2f} {new_side:.2f} {new_side:.2f}"
    root.attrib["width"] = "22"
    root.attrib["height"] = "22"
    root.attrib["preserveAspectRatio"] = "xMidYMid meet"

    # Remove transparent full-canvas spacer rects so they don't confuse clip bounds
    for parent in root.iter():
        for child in list(parent):
            if child.tag.split("}")[-1] == "rect" and child.attrib.get("opacity") in ("0", "0.0"):
                parent.remove(child)

    return '<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(root, encoding="unicode") + "\n"


def normalize_png_padding(
    src_path: Path,
    dst_path: Path,
    *,
    canvas_size: int,
    padding_px_22: int = DEFAULT_PADDING_PX,
    force: bool = False,
) -> bool:
    """Preserve original PNG colours/artwork while normalising optical inner margins."""
    if padding_px_22 <= 0 and not force:
        return False
    try:
        from PIL import Image
    except ImportError:
        return False

    try:
        im = Image.open(src_path).convert("RGBA")
    except Exception:
        return False

    bbox = im.getbbox()
    if not bbox:
        return False

    w, h = im.size
    bw = bbox[2] - bbox[0]
    bh = bbox[3] - bbox[1]
    target_ratio = max(0.50, min(0.90, (22.0 - 2.0 * padding_px_22) / 22.0))
    fill_ratio = max(bw / max(1, w), bh / max(1, h))
    if not force and fill_ratio <= target_ratio + 0.04:
        return False

    cropped = im.crop(bbox)
    inner_max = max(8, int(round(canvas_size * target_ratio)))
    scale = min(inner_max / max(1, bw), inner_max / max(1, bh))
    new_w = max(1, int(round(bw * scale)))
    new_h = max(1, int(round(bh * scale)))
    resized = cropped.resize((new_w, new_h), Image.Resampling.LANCZOS)

    out = Image.new("RGBA", (canvas_size, canvas_size), (0, 0, 0, 0))
    ox = (canvas_size - new_w) // 2
    oy = (canvas_size - new_h) // 2
    out.paste(resized, (ox, oy), resized)
    dst_path.parent.mkdir(parents=True, exist_ok=True)
    out.save(dst_path, format="PNG")
    return True


def _search_roots(data_home: Path, extra_roots: list[Path] | None = None) -> list[Path]:
    if extra_roots is not None:
        return [r for r in extra_roots if r.is_dir()]
    candidates = [
        data_home / "icons" / "hicolor",
        data_home / "flatpak" / "exports" / "share" / "icons" / "hicolor",
        Path("/usr/share/icons/Yaru-dark"),
        Path("/usr/share/icons/Yaru"),
        Path("/usr/share/icons/breeze-dark"),
        Path("/usr/share/icons/breeze"),
        Path("/usr/share/icons/hicolor"),
        Path("/var/lib/flatpak/exports/share/icons/hicolor"),
        Path("/usr/share/pixmaps"),
    ]
    return [c for c in candidates if c.is_dir()]


def _find_original_icon(icon_name: str, roots: list[Path]) -> tuple[str, Path] | None:
    """Locate the highest-quality original SVG or PNG for ``icon_name`` across inherited themes."""
    svg_subdirs = (
        "22x22/panel",
        "24x24/panel",
        "scalable/status",
        "symbolic/status",
        "symbolic/apps",
        "symbolic/actions",
        "status/22",
        "status/24",
        "status/scalable",
        "22x22/status",
        "24x24/status",
        "22x22/apps",
        "24x24/apps",
        "16x16/apps",
        "32x32/apps",
        "48x48/apps",
        "64x64/apps",
        "128x128/apps",
        "256x256/apps",
        "scalable/apps",
        "scalable/actions",
        "apps/22",
        "apps/24",
        "apps/48",
        "apps/scalable",
    )
    png_subdirs = (
        "128x128/apps",
        "64x64/apps",
        "48x48/apps",
        "32x32/apps",
        "24x24/apps",
        "22x22/apps",
        "48x48/status",
        "24x24/status",
        "22x22/status",
        "24x24/panel",
        "22x22/panel",
        "16x16/apps",
    )

    for root in roots:
        if root.name == "pixmaps":
            continue
        for sub in svg_subdirs:
            p = root / sub / f"{icon_name}.svg"
            if p.is_file():
                return ("svg", p)

    for root in roots:
        if root.name == "pixmaps":
            for ext in ("svg", "png"):
                p = root / f"{icon_name}.{ext}"
                if p.is_file():
                    return (ext, p)
            continue
        for sub in png_subdirs:
            p = root / sub / f"{icon_name}.png"
            if p.is_file():
                return ("png", p)
    return None


def _discover_oversized_system_svgs(roots: list[Path]) -> set[str]:
    """Automatically find oversized status/panel SVGs installed on the host."""
    found: set[str] = set()
    scan_dirs = (
        ("hicolor", "scalable/status"),
        ("Yaru-dark", "22x22/panel"),
        ("Yaru", "22x22/panel"),
    )
    for root in roots:
        for theme_name, rel in scan_dirs:
            if root.name != theme_name:
                continue
            d = root / rel
            if not d.is_dir():
                continue
            for svg_file in d.glob("*.svg"):
                if svg_file.is_symlink():
                    continue
                if theme_name == "hicolor":
                    found.add(svg_file.stem)
                    continue
                # In Yaru panel dir (900+ icons), fast-check non-standard viewBox icons first
                try:
                    head = svg_file.read_text(encoding="utf-8", errors="ignore")[:400]
                except OSError:
                    continue
                m = re.search(r'viewBox="([^"]+)"', head)
                if m and m.group(1).strip() not in ("0 0 22 22", "0 0 24 24", "0 0 16 16"):
                    found.add(svg_file.stem)
    return found


def _discover_live_sni_icon_names() -> set[str]:
    """Best-effort query of running KDE StatusNotifierWatcher tray items (skipped in sandbox)."""
    if os.environ.get("UNITY_AMBIANCE_SANDBOX") == "1":
        return set()
    qdbus = shutil.which("qdbus6") or shutil.which("qdbus-qt6") or shutil.which("qdbus")
    if not qdbus:
        return set()
    names: set[str] = set()
    try:
        res = subprocess.run(
            [qdbus, "org.kde.StatusNotifierWatcher", "/StatusNotifierWatcher", "RegisteredStatusNotifierItems"],
            capture_output=True,
            text=True,
            timeout=2,
            check=False,
        )
        if res.returncode != 0:
            return set()
        for line in res.stdout.splitlines():
            item = line.strip()
            if "/" not in item:
                continue
            service, obj_path = item.split("/", 1)
            obj_path = "/" + obj_path
            r2 = subprocess.run(
                [qdbus, service, obj_path, "org.kde.StatusNotifierItem.IconName"],
                capture_output=True,
                text=True,
                timeout=1,
                check=False,
            )
            if r2.returncode != 0:
                continue
            icon_name = r2.stdout.strip()
            if (
                icon_name
                and "/" not in icon_name
                and " " not in icon_name
                and not icon_name.startswith(("Error:", "audio-", "network-", "battery-", "input-", "preferences-", "microphone-"))
            ):
                names.add(icon_name)
    except Exception:
        return set()
    return names


def _state_path(data_home: Path) -> Path:
    return data_home / "unity-ambiance" / STATE_FILENAME


def _notify_kde_icons_changed(cache_home: Path) -> None:
    try:
        (cache_home / "icon-cache.kcache").unlink(missing_ok=True)
    except OSError:
        pass
    if os.environ.get("UNITY_AMBIANCE_SANDBOX") == "1":
        return
    dbus_send = shutil.which("dbus-send")
    if dbus_send:
        try:
            # KGlobalSettings::IconChanged == 4
            subprocess.run(
                [
                    dbus_send,
                    "--session",
                    "--type=signal",
                    "/KGlobalSettings",
                    "org.kde.KGlobalSettings.notifyChange",
                    "int32:4",
                    "int32:0",
                ],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=3,
                check=False,
            )
        except Exception:
            pass


def _cleanup_previous_files(data_home: Path) -> int:
    state_file = _state_path(data_home)
    removed = 0
    files_to_remove: set[Path] = set()
    if state_file.is_file():
        try:
            st = json.loads(state_file.read_text(encoding="utf-8"))
            for fp in st.get("files", []):
                files_to_remove.add(Path(fp))
        except Exception:
            pass

    icons_root = data_home / "icons"
    for theme_name in THEME_FOLDERS + BREEZE_THEME_FOLDERS:
        for sz in FIXED_TRAY_SIZES:
            for icon_name in set(TRAY_ICON_CATALOG) | set(CURATED_TRAY_ICONS):
                files_to_remove.add(icons_root / theme_name / "status" / sz / f"{icon_name}.svg")
                files_to_remove.add(icons_root / theme_name / "status" / sz / f"{icon_name}.png")

    for p in files_to_remove:
        try:
            if p.is_file() or p.is_symlink():
                p.unlink()
                removed += 1
        except OSError:
            pass
    return removed


def _prune_empty_breeze_dirs(data_home: Path) -> None:
    icons_root = data_home / "icons"
    for bt in BREEZE_THEME_FOLDERS:
        for sz in FIXED_TRAY_SIZES:
            d = icons_root / bt / "status" / sz
            try:
                if d.is_dir() and not any(d.iterdir()):
                    d.rmdir()
            except OSError:
                pass
        for sub in (icons_root / bt / "status", icons_root / bt):
            try:
                if sub.is_dir() and not any(sub.iterdir()):
                    sub.rmdir()
            except OSError:
                pass


def enable_tweak(
    data_home: Path,
    cache_home: Path,
    *,
    mode: str = DEFAULT_MODE,
    padding_px: int = DEFAULT_PADDING_PX,
    accent: str = "#DD4814",
    extra_icons: list[str] | None = None,
    source_roots: list[Path] | None = None,
) -> dict[str, object]:
    mode = mode if mode in ("padding", "monochrome") else DEFAULT_MODE
    padding_px = max(MIN_PADDING_PX, min(MAX_PADDING_PX, int(padding_px)))

    icons_root = data_home / "icons"
    active_themes = [t for t in THEME_FOLDERS if (icons_root / t).is_dir()]
    for bt in BREEZE_THEME_FOLDERS:
        if (icons_root / bt).is_dir() or (source_roots is None and (Path("/usr/share/icons") / bt / "index.theme").is_file()):
            active_themes.append(bt)

    # Clear any prior override files first so switching padding <-> monochrome leaves zero stale SVGs/PNGs.
    _cleanup_previous_files(data_home)

    installed_files: list[str] = []
    themes_touched: list[str] = []
    processed_icons: list[str] = []
    themes_touched.extend(active_themes)

    if mode == "monochrome":
        for theme_name in active_themes:
            if theme_name == "breeze":
                fg = "#232629"
            elif theme_name == "breeze-dark":
                fg = "#FCFCFC"
            else:
                fg = "#F4F3F1"
            theme_dir = icons_root / theme_name
            for sz in FIXED_TRAY_SIZES:
                out_dir = theme_dir / "status" / sz
                out_dir.mkdir(parents=True, exist_ok=True)
                for icon_name, body in TRAY_ICON_CATALOG.items():
                    dst = out_dir / f"{icon_name}.svg"
                    dst.write_text(_svg_wrap(body, fg=fg, accent=accent, padding_px=padding_px), encoding="utf-8")
                    installed_files.append(str(dst))
        processed_icons = sorted(TRAY_ICON_CATALOG.keys())
    else:
        roots = _search_roots(data_home, source_roots)
        candidate_names: set[str] = set(CURATED_TRAY_ICONS)
        candidate_names |= _discover_oversized_system_svgs(roots)
        candidate_names |= _discover_live_sni_icon_names()
        if extra_icons:
            candidate_names |= {x.strip() for x in extra_icons if x.strip()}

        # Resolve and normalise each candidate once, then emit into active UnityAmbiance & Breeze themes
        for icon_name in sorted(candidate_names):
            found = _find_original_icon(icon_name, roots)
            if not found:
                continue
            kind, src_path = found
            if kind == "svg":
                try:
                    raw_svg = src_path.read_text(encoding="utf-8", errors="ignore")
                except OSError:
                    continue
                norm_svg = normalize_svg_padding(raw_svg, padding_px=padding_px)
                if norm_svg is None:
                    if "breeze" in active_themes:
                        adapted_only = adapt_svg_for_light_panel(raw_svg)
                        if adapted_only != raw_svg:
                            processed_icons.append(icon_name)
                            theme_dir = icons_root / "breeze"
                            for sz in FIXED_TRAY_SIZES:
                                out_dir = theme_dir / "status" / sz
                                out_dir.mkdir(parents=True, exist_ok=True)
                                dst = out_dir / f"{icon_name}.svg"
                                dst.write_text(adapted_only, encoding="utf-8")
                                installed_files.append(str(dst))
                    continue
                processed_icons.append(icon_name)
                for theme_name in active_themes:
                    out_svg = adapt_svg_for_light_panel(norm_svg) if theme_name == "breeze" else norm_svg
                    theme_dir = icons_root / theme_name
                    for sz in FIXED_TRAY_SIZES:
                        out_dir = theme_dir / "status" / sz
                        out_dir.mkdir(parents=True, exist_ok=True)
                        dst = out_dir / f"{icon_name}.svg"
                        dst.write_text(out_svg, encoding="utf-8")
                        installed_files.append(str(dst))
            elif kind == "png":
                wrote_any = False
                for theme_name in active_themes:
                    theme_dir = icons_root / theme_name
                    for sz in FIXED_TRAY_SIZES:
                        dst = theme_dir / "status" / sz / f"{icon_name}.png"
                        if normalize_png_padding(
                            src_path,
                            dst,
                            canvas_size=int(sz),
                            padding_px_22=padding_px,
                        ):
                            installed_files.append(str(dst))
                            wrote_any = True
                if wrote_any:
                    processed_icons.append(icon_name)

    state_file = _state_path(data_home)
    state_file.parent.mkdir(parents=True, exist_ok=True)
    state_data = {
        "enabled": True,
        "mode": mode,
        "paddingPx": padding_px,
        "accent": accent,
        "themes": themes_touched,
        "iconCount": len(processed_icons),
        "icons": processed_icons,
        "files": installed_files,
    }
    state_file.write_text(json.dumps(state_data, indent=2) + "\n", encoding="utf-8")
    _notify_kde_icons_changed(cache_home)
    return state_data


def disable_tweak(data_home: Path, cache_home: Path) -> dict[str, object]:
    removed = _cleanup_previous_files(data_home)
    _prune_empty_breeze_dirs(data_home)
    _state_path(data_home).unlink(missing_ok=True)
    _notify_kde_icons_changed(cache_home)
    return {"enabled": False, "mode": "off", "removed": removed}


def read_status(data_home: Path) -> dict[str, object]:
    state_file = _state_path(data_home)
    if not state_file.is_file():
        return {"enabled": False, "mode": "off", "paddingPx": DEFAULT_PADDING_PX, "iconCount": 0}
    try:
        st = json.loads(state_file.read_text(encoding="utf-8"))
        return {
            "enabled": bool(st.get("enabled", False)),
            "mode": str(st.get("mode") or DEFAULT_MODE),
            "paddingPx": int(st["paddingPx"]) if "paddingPx" in st else DEFAULT_PADDING_PX,
            "iconCount": int(st.get("iconCount") or 0),
            "themes": st.get("themes", []),
        }
    except Exception:
        return {"enabled": False, "mode": "off", "paddingPx": DEFAULT_PADDING_PX, "iconCount": 0}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="Optional system tray icon optical padding & style tweak for Unity Ambiance"
    )
    ap.add_argument("action", choices=("enable", "disable", "status"))
    ap.add_argument("--mode", choices=("padding", "monochrome"), default=DEFAULT_MODE)
    ap.add_argument("--padding", type=int, default=DEFAULT_PADDING_PX, help="Optical margin in px on 22x22 slot (0-5, default 3; 0 = no extra padding)")
    ap.add_argument("--extra-icons", default="", help="Comma-separated extra icon names to normalise")
    ap.add_argument("--data-home", default=os.environ.get("XDG_DATA_HOME") or str(Path.home() / ".local/share"))
    ap.add_argument("--cache-home", default=os.environ.get("XDG_CACHE_HOME") or str(Path.home() / ".cache"))
    ap.add_argument("--accent", default="#DD4814")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    dh = Path(args.data_home).expanduser()
    ch = Path(args.cache_home).expanduser()
    extras = [x.strip() for x in args.extra_icons.split(",") if x.strip()]

    if args.action == "enable":
        res = enable_tweak(dh, ch, mode=args.mode, padding_px=args.padding, accent=args.accent, extra_icons=extras)
        if args.json:
            print(json.dumps(res, indent=2))
        else:
            print(
                f"Tray icon tweak enabled (mode={res['mode']}, padding={res['paddingPx']} px, "
                f"{res['iconCount']} icons normalised across {', '.join(res['themes']) or 'no installed icon themes yet'})."
            )
    elif args.action == "disable":
        res = disable_tweak(dh, ch)
        if args.json:
            print(json.dumps(res, indent=2))
        else:
            print(f"Tray icon tweak disabled (removed {res['removed']} override files).")
    else:
        res = read_status(dh)
        if args.json:
            print(json.dumps(res, indent=2))
        else:
            print(
                f"tray-icons: {'enabled' if res['enabled'] else 'disabled'} "
                f"(mode={res['mode']}, padding={res['paddingPx']} px, icons={res['iconCount']})"
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
