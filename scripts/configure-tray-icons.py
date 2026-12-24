#!/usr/bin/env python3
"""Optional Monochrome System Tray Icon Tweak for Unity Ambiance (KDE Plasma 6).

Installs opt-in, uniform optical-size (16x16 glyph inside 22x22 canvas)
ColorScheme-Text symbolic SVGs into the user's installed UnityAmbiance and
UnityAmbiance-Dark icon themes at fixed tray sizes (16, 22, 24 px) so noisy or
oversized third-party tray icons (Steam, NVIDIA, Discord, OBS, Spotify,
Flameshot, KeePassXC, qBittorrent, Dropbox, Nextcloud, Syncthing, VLC, Slack,
Thunderbird, Zoom) match native Plasma symbolic tray icons — while leaving
larger 48/64 px dock & launcher icons completely untouched.

100% user-local, opt-in, and fully reversible via ``disable``.
Note: Apps that send raw RGBA IconPixmap bitmaps over D-Bus instead of an
IconName (e.g. some Electron/Wine apps) cannot be overridden by icon themes.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

STATE_FILENAME = "tray-icons-state.json"
FIXED_TRAY_SIZES = ("16", "22", "24")
THEME_FOLDERS = ("UnityAmbiance", "UnityAmbiance-Dark")


def _svg_wrap(body: str, *, fg: str, accent: str = "#DD4814") -> str:
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<svg xmlns="http://www.w3.org/2000/svg" width="22" height="22" viewBox="0 0 22 22">\n'
        '  <defs>\n'
        '    <style id="current-color-scheme" type="text/css">\n'
        f'      .ColorScheme-Text {{ color:{fg}; }}\n'
        f'      .ColorScheme-Highlight {{ color:{accent}; }}\n'
        '    </style>\n'
        '  </defs>\n'
        f'  {body}\n'
        '</svg>\n'
    )


def _notif_dot() -> str:
    return '<circle cx="17.2" cy="17.2" r="2.3" class="ColorScheme-Highlight" fill="currentColor"/>'


def _steam_body(*, notif: bool = False) -> str:
    # Crisp optical-sized Steam glyph (14.4 px diameter inside 22x22) instead of
    # Yaru's oversized 22 px full-bleed circle: outlined ring + classic crank arm.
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
    # Minimalist geometric monochrome GPU/eye mark (16x11 optical box inside 22x22).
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


def _video_cam_body() -> str:
    return (
        '<g class="ColorScheme-Text" fill="none" stroke="currentColor" stroke-width="1.5" '
        'stroke-linecap="round" stroke-linejoin="round">'
        '<rect x="4.0" y="7.2" width="9.6" height="7.6" rx="1.6"/>'
        '<path d="M 13.6 9.8 L 17.8 7.6 V 14.4 L 13.6 12.2 Z"/>'
        '</g>'
    )


TRAY_ICON_CATALOG: dict[str, str] = {
    # Steam (replaces Yaru's oversized 22 px full-bleed circle)
    "steam_tray_mono": _steam_body(notif=False),
    "steam_tray_mono_notif": _steam_body(notif=True),
    "steam-tray": _steam_body(notif=False),
    "steam-panel": _steam_body(notif=False),
    "steam-indicator": _steam_body(notif=False),
    # NVIDIA & hybrid GPU indicators (replaces green full-colour blob in tray)
    "nvidia-settings": _nvidia_body(),
    "nvidia": _nvidia_body(),
    "nvidia-icon": _nvidia_body(),
    "nvidia-tray": _nvidia_body(),
    "optimus-indicator-nvidia": _nvidia_body(),
    "prime-nvidia": _nvidia_body(),
    "prime-indicator": _nvidia_body(),
    # Discord / Vesktop
    "discord-tray": _discord_body(),
    "discord-tray-unread": _discord_body(notif=True),
    "discord-tray-muted": _discord_body(muted=True),
    "discord-tray-deafened": _discord_body(muted=True),
    "vesktop-tray": _discord_body(),
    # OBS Studio
    "obs-tray": _obs_body(active=False),
    "obs-tray-active": _obs_body(active=True),
    # Spotify
    "spotify-indicator": _spotify_body(),
    "spotify-tray": _spotify_body(),
    # Flameshot
    "flameshot-tray": _flameshot_body(),
    "flameshot-monochrome": _flameshot_body(),
    # KeePassXC
    "keepassxc-tray": _keepassxc_body(locked=False),
    "keepassxc-unlocked": _keepassxc_body(locked=False),
    "keepassxc-locked": _keepassxc_body(locked=True),
    "keepassxc-monochrome-light": _keepassxc_body(locked=False),
    "keepassxc-monochrome-dark": _keepassxc_body(locked=False),
    # Torrent clients
    "qbittorrent-tray": _qbittorrent_body(),
    "qbittorrent-tray-dark": _qbittorrent_body(),
    "qbittorrent-tray-light": _qbittorrent_body(),
    "transmission-tray-icon": _transmission_body(),
    # Cloud & sync
    "dropboxstatus-idle": _cloud_sync_body(active=False),
    "dropboxstatus-busy": _cloud_sync_body(active=True),
    "Nextcloud_ok": _cloud_sync_body(active=False),
    "Nextcloud_sync": _cloud_sync_body(active=True),
    "syncthing-tray": _syncthing_body(),
    "syncthing-default": _syncthing_body(),
    # Media & communication
    "vlc-panel": _vlc_body(),
    "slack-tray": _slack_body(),
    "thunderbird-tray": _mail_body(),
    "zoom-tray": _video_cam_body(),
}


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


def enable_tweak(data_home: Path, cache_home: Path, *, accent: str = "#DD4814") -> dict[str, object]:
    icons_root = data_home / "icons"
    installed_files: list[str] = []
    themes_touched: list[str] = []

    for theme_name in THEME_FOLDERS:
        theme_dir = icons_root / theme_name
        if not theme_dir.is_dir():
            continue
        themes_touched.append(theme_name)
        # Unity top panel is always dark graphite on both Light & Dark themes
        # (and ColorScheme-Text overrides fg automatically under KDE Plasma 6).
        fg = "#F4F3F1"
        for sz in FIXED_TRAY_SIZES:
            out_dir = theme_dir / "status" / sz
            out_dir.mkdir(parents=True, exist_ok=True)
            for icon_name, body in TRAY_ICON_CATALOG.items():
                dst = out_dir / f"{icon_name}.svg"
                dst.write_text(_svg_wrap(body, fg=fg, accent=accent), encoding="utf-8")
                installed_files.append(str(dst))

    state_file = _state_path(data_home)
    state_file.parent.mkdir(parents=True, exist_ok=True)
    state_data = {
        "enabled": True,
        "accent": accent,
        "themes": themes_touched,
        "iconCount": len(TRAY_ICON_CATALOG),
        "files": installed_files,
    }
    state_file.write_text(json.dumps(state_data, indent=2) + "\n", encoding="utf-8")
    _notify_kde_icons_changed(cache_home)
    return state_data


def disable_tweak(data_home: Path, cache_home: Path) -> dict[str, object]:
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

    # Also clean up known catalog paths in case state was lost.
    icons_root = data_home / "icons"
    for theme_name in THEME_FOLDERS:
        for sz in FIXED_TRAY_SIZES:
            for icon_name in TRAY_ICON_CATALOG:
                files_to_remove.add(icons_root / theme_name / "status" / sz / f"{icon_name}.svg")

    for p in files_to_remove:
        try:
            if p.is_file() or p.is_symlink():
                p.unlink()
                removed += 1
        except OSError:
            pass

    state_file.unlink(missing_ok=True)
    _notify_kde_icons_changed(cache_home)
    return {"enabled": False, "removed": removed}


def read_status(data_home: Path) -> dict[str, object]:
    state_file = _state_path(data_home)
    if not state_file.is_file():
        return {"enabled": False, "iconCount": len(TRAY_ICON_CATALOG)}
    try:
        st = json.loads(state_file.read_text(encoding="utf-8"))
        return {
            "enabled": bool(st.get("enabled", False)),
            "iconCount": int(st.get("iconCount") or len(TRAY_ICON_CATALOG)),
            "themes": st.get("themes", []),
        }
    except Exception:
        return {"enabled": False, "iconCount": len(TRAY_ICON_CATALOG)}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Optional monochrome system tray icon tweak for Unity Ambiance")
    ap.add_argument("action", choices=("enable", "disable", "status"))
    ap.add_argument("--data-home", default=os.environ.get("XDG_DATA_HOME") or str(Path.home() / ".local/share"))
    ap.add_argument("--cache-home", default=os.environ.get("XDG_CACHE_HOME") or str(Path.home() / ".cache"))
    ap.add_argument("--accent", default="#DD4814")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    dh = Path(args.data_home).expanduser()
    ch = Path(args.cache_home).expanduser()

    if args.action == "enable":
        res = enable_tweak(dh, ch, accent=args.accent)
        if args.json:
            print(json.dumps(res, indent=2))
        else:
            print(
                f"Monochrome tray icon tweak enabled ({res['iconCount']} icons across "
                f"{', '.join(res['themes']) or 'no installed icon themes yet'})."
            )
    elif args.action == "disable":
        res = disable_tweak(dh, ch)
        if args.json:
            print(json.dumps(res, indent=2))
        else:
            print(f"Monochrome tray icon tweak disabled (removed {res['removed']} override SVG files).")
    else:
        res = read_status(dh)
        if args.json:
            print(json.dumps(res, indent=2))
        else:
            print(f"tray-icons: {'enabled' if res['enabled'] else 'disabled'} ({res['iconCount']} supported tray icons)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
