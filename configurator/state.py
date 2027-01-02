#!/usr/bin/env python3
"""State reader, curated presets, and validated CLI command builder for Unity Ambiance Configurator."""
from __future__ import annotations

import importlib.util
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

HEX_RE = re.compile(r"^#[0-9a-fA-F]{6}$")
BACKUP_NAME_RE = re.compile(r"^[0-9A-Za-z._-]+$")

ACCENT_SWATCHES: list[dict[str, str]] = [
    {"id": "default", "hex": "#DD4814", "name_en": "Ubuntu Orange", "name_ru": "Ubuntu Оранжевый"},
    {"id": "orange", "hex": "#DD4814", "name_en": "Ubuntu Orange", "name_ru": "Ubuntu Оранжевый"},
    {"id": "aubergine", "hex": "#8C2D73", "name_en": "Aubergine", "name_ru": "Баклажановый"},
    {"id": "purple", "hex": "#7B4CE2", "name_en": "Purple", "name_ru": "Фиолетовый"},
    {"id": "blue", "hex": "#1E78D6", "name_en": "Blue", "name_ru": "Синий"},
    {"id": "teal", "hex": "#00897B", "name_en": "Teal", "name_ru": "Бирюзовый"},
    {"id": "green", "hex": "#2E8540", "name_en": "Green", "name_ru": "Зелёный"},
    {"id": "red", "hex": "#C9332B", "name_en": "Red", "name_ru": "Красный"},
    {"id": "amber", "hex": "#D97706", "name_en": "Amber", "name_ru": "Янтарный"},
    {"id": "pink", "hex": "#C83E7B", "name_en": "Pink", "name_ru": "Розовый"},
]

RGB_TO_ACCENT: dict[str, str] = {
    "61,174,233": "breeze",
    "233,84,32": "default",
    "221,72,20": "default",
    "140,45,115": "aubergine",
    "119,33,111": "aubergine",
    "123,76,226": "purple",
    "120,81,169": "purple",
    "30,120,214": "blue",
    "0,137,123": "teal",
    "30,142,138": "teal",
    "46,133,64": "green",
    "59,140,71": "green",
    "201,51,43": "red",
    "200,55,55": "red",
    "217,119,6": "amber",
    "217,130,24": "amber",
    "200,62,123": "pink",
    "194,59,122": "pink",
}

PRESETS: list[dict[str, Any]] = [
    # --- Desktop & Menu Workflow Presets ---
    {
        "id": "unity-lim-hybrid",
        "category": "workflow",
        "badge_en": "Workflow · Recommended",
        "badge_ru": "Режим · Рекомендуемый",
        "name_en": "Unity LIM + Maximized Global Menu",
        "name_ru": "LIM всегда + Global Menu только в полном экране",
        "desc_en": "Always-on LIM in normal window titlebars; top-panel Global Menu appears ONLY when a window is maximized or fullscreen (zero duplication).",
        "desc_ru": "LIM всегда виден в заголовках обычных окон; глобальное меню в верхней панели появляется ТОЛЬКО у развёрнутых и полноэкранных окон (без дублирования).",
        "settings": {
            "themeBase": "ambiance",
            "variant": "dark",
            "style": "flat",
            "buttonStyle": "modern",
            "buttonPosition": "left",
            "noButtonAccent": False,
            "accent": "default",
            "menuMode": "unity-lim",
            "globalMenuVisibility": "maximized",
            "limVisibility": "always",
            "hideLimMaximized": True,
            "limHamburger": False,
            "limOverflowHover": True,
            "layout": "keep",
            "dockSize": 52,
            "unityMaximized": True,
            "unityWorkspaces": True,
            "lim": True,
            "harmonizeGtk": True,
        },
    },
    {
        "id": "ubuntu-2610-native",
        "category": "workflow",
        "badge_en": "Workflow · Ubuntu 26.10",
        "badge_ru": "Режим · Ubuntu 26.10",
        "name_en": "Ubuntu 26.10 Desktop (Native + Right Controls)",
        "name_ru": "Ubuntu 26.10 (Нативный + кнопки справа)",
        "desc_en": "26 px dark top bar with centered clock & Activities pill, 56 px left dock with bottom Show Apps grid, right window buttons, and traditional in-window menus.",
        "desc_ru": "Верхняя панель 26 px с часами по центру и пилюлей Обзора, левый док 56 px с кнопкой «Приложения» внизу, кнопки окон справа и обычные меню без слияния.",
        "settings": {
            "themeBase": "ambiance",
            "variant": "dark",
            "style": "flat",
            "buttonStyle": "modern",
            "buttonPosition": "right",
            "noButtonAccent": True,
            "accent": "default",
            "menuMode": "none",
            "globalMenuVisibility": "always",
            "limVisibility": "hover",
            "hideLimMaximized": False,
            "limHamburger": False,
            "limOverflowHover": True,
            "layout": "ubuntu-modern",
            "dockSize": 56,
            "unityMaximized": False,
            "unityWorkspaces": True,
            "lim": True,
            "harmonizeGtk": True,
        },
    },
    {
        "id": "ubuntu-2610-lim-hybrid",
        "category": "workflow",
        "badge_en": "Workflow · Ubuntu + LIM",
        "badge_ru": "Режим · Ubuntu + LIM",
        "name_en": "Ubuntu 26.10 Modern + Titlebar LIM (Hybrid)",
        "name_ru": "Ubuntu 26.10 + LIM в заголовках (Гибрид)",
        "desc_en": "Ubuntu 26.10 dock & centered top bar paired with right-side window controls and compact titlebar LIM (no fullscreen Global Menu).",
        "desc_ru": "Компоновка Ubuntu 26.10 (док, часы по центру, кнопки окон справа) с меню LIM прямо в заголовках окон — без глобального меню в верхней панели.",
        "settings": {
            "themeBase": "ambiance",
            "variant": "dark",
            "style": "flat",
            "buttonStyle": "modern",
            "buttonPosition": "right",
            "noButtonAccent": True,
            "accent": "default",
            "menuMode": "lim",
            "globalMenuVisibility": "always",
            "limVisibility": "always",
            "hideLimMaximized": False,
            "limHamburger": False,
            "limOverflowMode": "full",
            "limOverflowIcon": "ellipsis",
            "limOverflowHover": True,
            "layout": "ubuntu-modern",
            "dockSize": 56,
            "unityMaximized": False,
            "unityWorkspaces": True,
            "lim": True,
            "harmonizeGtk": True,
        },
    },
    {
        "id": "global-menu-hamburger-lim",
        "category": "workflow",
        "badge_en": "Workflow · Compact LIM",
        "badge_ru": "Режим · Гамбургер LIM",
        "name_en": "Global Menu + Hamburger LIM Button",
        "name_ru": "Global Menu + LIM кнопкой-гамбургером",
        "desc_en": "Full horizontal Global Menu in the top panel paired with a single clean hamburger menu button (☰) in window titlebars.",
        "desc_ru": "Полноценное Global Menu в верхней панели и компактная кнопка-гамбургер (☰) LIM в заголовке окна вместо длинной строки меню.",
        "settings": {
            "themeBase": "ambiance",
            "variant": "dark",
            "style": "flat",
            "buttonStyle": "modern",
            "noButtonAccent": False,
            "accent": "default",
            "menuMode": "both",
            "globalMenuVisibility": "always",
            "limVisibility": "always",
            "hideLimMaximized": True,
            "limHamburger": True,
            "limOverflowHover": True,
            "layout": "keep",
            "unityMaximized": True,
            "unityWorkspaces": True,
            "lim": True,
            "harmonizeGtk": True,
        },
    },
    {
        "id": "unity7-classic-dark",
        "category": "workflow",
        "badge_en": "Workflow · Unity 7",
        "badge_ru": "Режим · Классика 16.04",
        "name_en": "Ubuntu Unity 7 Classic (Full Layout)",
        "name_ru": "Ubuntu Unity 7 Классика (Полная раскладка)",
        "desc_en": "Replaces panels with 24 px top bar + 52 px 3D backlit left dock, matte Unity 7 buttons, hover LIM + Global Menu & 2×2 Expo grid.",
        "desc_ru": "Ставит верхнюю панель 24 px + левый док 52 px с 3D-подсветкой, матовые кнопки Unity 7, LIM по наведению, Global Menu и сетку 2×2.",
        "settings": {
            "themeBase": "ambiance",
            "variant": "dark",
            "style": "classic",
            "buttonStyle": "unity7",
            "buttonPosition": "left",
            "noButtonAccent": False,
            "accent": "default",
            "menuMode": "both",
            "globalMenuVisibility": "always",
            "limVisibility": "hover",
            "hideLimMaximized": True,
            "limHamburger": False,
            "limOverflowHover": True,
            "layout": "unity-classic",
            "dockSize": 52,
            "unityMaximized": True,
            "unityWorkspaces": True,
            "lim": True,
            "harmonizeGtk": True,
        },
    },
    {
        "id": "global-menu-focus",
        "category": "workflow",
        "badge_en": "Workflow · Clean Titles",
        "badge_ru": "Режим · Чистые заголовки",
        "name_en": "Pure Global Menu (macOS / Unity Bar)",
        "name_ru": "Только Global Menu (чистые заголовки)",
        "desc_en": "All app menus live exclusively in the top bar; window titlebars stay completely clean and draggable with LIM turned off.",
        "desc_ru": "Все меню приложений находятся только в верхней панели; заголовки окон остаются полностью чистыми и легко перетаскиваются без LIM.",
        "settings": {
            "themeBase": "ambiance",
            "variant": "dark",
            "style": "flat",
            "buttonStyle": "modern",
            "noButtonAccent": False,
            "accent": "blue",
            "menuMode": "global",
            "globalMenuVisibility": "always",
            "limVisibility": "hover",
            "hideLimMaximized": False,
            "limHamburger": False,
            "limOverflowHover": True,
            "layout": "keep",
            "unityMaximized": True,
            "unityWorkspaces": True,
            "lim": True,
            "harmonizeGtk": True,
        },
    },
    {
        "id": "ambiance-modern-bottom",
        "category": "workflow",
        "badge_en": "Workflow · Bottom Panel",
        "badge_ru": "Режим · Нижняя панель",
        "name_en": "Ambiance Modern (Bottom Taskbar + LIM)",
        "name_ru": "Ambiance Modern (Нижняя панель + LIM)",
        "desc_en": "Familiar 40 px bottom panel layout with LIM inside window titlebars and calm Teal accents.",
        "desc_ru": "Привычная нижняя панель 40 px с меню LIM прямо в заголовках окон и спокойным бирюзовым акцентом.",
        "settings": {
            "themeBase": "ambiance",
            "variant": "dark",
            "style": "flat",
            "buttonStyle": "modern",
            "buttonPosition": "right",
            "noButtonAccent": False,
            "accent": "teal",
            "menuMode": "lim",
            "globalMenuVisibility": "always",
            "limVisibility": "always",
            "hideLimMaximized": False,
            "limHamburger": False,
            "limOverflowHover": True,
            "layout": "ambiance-modern",
            "unityMaximized": False,
            "unityWorkspaces": True,
            "lim": True,
            "harmonizeGtk": True,
        },
    },
    {
        "id": "standard-windows",
        "category": "workflow",
        "badge_en": "Workflow · Traditional",
        "badge_ru": "Режим · Обычные меню",
        "name_en": "Traditional Menus (No Global / No LIM)",
        "name_ru": "Стандартные меню внутри окон",
        "desc_en": "Full Unity Ambiance colours, Plasma Style, Kvantum, and GTK3/GTK4 look while keeping standard in-window menubars.",
        "desc_ru": "Полное оформление Unity Ambiance (цвета, Plasma, Kvantum, GTK3/GTK4), но с обычными меню внутри окон.",
        "settings": {
            "themeBase": "ambiance",
            "variant": "dark",
            "style": "flat",
            "buttonStyle": "modern",
            "noButtonAccent": False,
            "accent": "default",
            "menuMode": "none",
            "globalMenuVisibility": "always",
            "limVisibility": "hover",
            "hideLimMaximized": False,
            "limHamburger": False,
            "limOverflowHover": True,
            "layout": "keep",
            "unityMaximized": False,
            "unityWorkspaces": False,
            "lim": True,
            "harmonizeGtk": True,
        },
    },
    # --- Visual & Colour Theme Presets (preserve active menu/panel workflow!) ---
    {
        "id": "modern-flat-dark",
        "category": "visual",
        "badge_en": "Visual · Dark",
        "badge_ru": "Визуал · Тёмная",
        "name_en": "Modern Flat Unity (Dark)",
        "name_ru": "Современный Flat Unity (Тёмная)",
        "desc_en": "Clean flat Unity 7.4+ dark graphite aesthetic with crisp Yaru flat circular buttons and Ubuntu Orange accent.",
        "desc_ru": "Чистый плоский тёмно-графитовый стиль Unity 7.4+ с чёткими кнопками Yaru и оранжевым акцентом Ubuntu.",
        "settings": {
            "themeBase": "ambiance",
            "variant": "dark",
            "style": "flat",
            "buttonStyle": "modern",
            "noButtonAccent": False,
            "accent": "default",
        },
    },
    {
        "id": "modern-flat-light",
        "category": "visual",
        "badge_en": "Visual · Ambiance Light",
        "badge_ru": "Визуал · Светлая Ambiance",
        "name_en": "Ambiance Light (Dark Header, Light Menus)",
        "name_ru": "Ambiance Светлая (тёмная шапка, светлые меню)",
        "desc_en": "Warm light windows & light context menus (high-contrast icons in Qt & GTK) with classic dark graphite window headers.",
        "desc_ru": "Светлые окна и светлые контекстные меню (высокий контраст иконок в Qt и GTK) в сочетании с тёмной графитовой шапкой окон.",
        "settings": {
            "themeBase": "ambiance",
            "variant": "light",
            "style": "flat",
            "buttonStyle": "modern",
            "noButtonAccent": False,
            "accent": "default",
        },
    },
    {
        "id": "pure-light-cream",
        "category": "visual",
        "badge_en": "Visual · Pure Cream",
        "badge_ru": "Визуал · Светлый крем",
        "name_en": "Pure Light Cream (All-Light Radiance)",
        "name_ru": "Чистая светлая кремовая (полностью светлая)",
        "desc_en": "All-light warm cream titlebars (#EFECE4), warm cream windows, light cream Qt & GTK context menus, and Ubuntu orange Close button.",
        "desc_ru": "Полностью светлая тема: кремовая шапка окон (#EFECE4), кремовые окна, светлые контекстные меню в Qt и GTK и оранжевая кнопка закрытия.",
        "settings": {
            "themeBase": "ambiance",
            "variant": "cream",
            "style": "flat",
            "buttonStyle": "modern",
            "noButtonAccent": False,
            "accent": "default",
        },
    },
    {
        "id": "unity7-classic-light",
        "category": "visual",
        "badge_en": "Visual · Classic 16.04",
        "badge_ru": "Визуал · Классика 16.04",
        "name_en": "Classic Light Ubuntu 16.04 (Dark Menus)",
        "name_ru": "Классическая Светлая 16.04 (тёмные меню)",
        "desc_en": "Authentic Ubuntu 14.04–16.04 Ambiance: dark headers, light windows, dark graphite menus, 3D backlit dock tiles & matte Unity 7 buttons.",
        "desc_ru": "Аутентичный Ubuntu 14.04–16.04 Ambiance: тёмные шапки, светлые окна, тёмные меню, 3D-плитки дока и матовые кнопки Unity 7.",
        "settings": {
            "themeBase": "ambiance",
            "variant": "light-classic",
            "style": "classic",
            "buttonStyle": "unity7",
            "noButtonAccent": False,
            "accent": "default",
        },
    },
    {
        "id": "neutral-minimal",
        "category": "visual",
        "badge_en": "Visual · Neutral",
        "badge_ru": "Визуал · Без акцента",
        "name_en": "Neutral Graphite (Accent-Free Buttons)",
        "name_ru": "Нейтральный графит (кнопки без акцента)",
        "desc_en": "Uses the Neutral window decoration (monochrome graphite Close button with zero orange) and flat modern style.",
        "desc_ru": "Декорация Neutral с монохромной графитовой кнопкой закрытия (без оранжевого цвета) и плоским стилем.",
        "settings": {
            "themeBase": "ambiance",
            "variant": "dark",
            "style": "flat",
            "buttonStyle": "modern",
            "noButtonAccent": True,
            "accent": "default",
        },
    },
    {
        "id": "aubergine-studio",
        "category": "visual",
        "badge_en": "Visual · Aubergine",
        "badge_ru": "Визуал · Баклажановый",
        "name_en": "Ubuntu Aubergine Studio",
        "name_ru": "Ubuntu Баклажановая студия",
        "desc_en": "Deep Ubuntu Aubergine (#77216F) accent across Plasma, Kvantum, GTK3/GTK4, and Close button with 3D backlit dock.",
        "desc_ru": "Глубокий баклажановый акцент Ubuntu (#77216F) во всём интерфейсе: Plasma, Kvantum, GTK3/GTK4 и кнопки окон.",
        "settings": {
            "themeBase": "ambiance",
            "variant": "dark",
            "style": "classic",
            "buttonStyle": "modern",
            "noButtonAccent": False,
            "accent": "aubergine",
        },
    },
    {
        "id": "breeze-unity-dark",
        "category": "visual",
        "badge_en": "Visual · KDE Breeze Dark",
        "badge_ru": "Визуал · KDE Breeze Тёмная",
        "name_en": "KDE Breeze Dark (Native Breeze + Unity)",
        "name_ru": "KDE Breeze Тёмная (Breeze + функции Unity)",
        "desc_en": "Native KDE Breeze Dark colours, Plasma Style, Breeze widgets/icons/GTK & chevron window controls while keeping Global Menu, LIM & Unity layout.",
        "desc_ru": "Нативная тёмная тема KDE Breeze (цвета, Plasma, виджеты, иконки, GTK и кнопки Breeze) со всеми функциями Unity (Global Menu, LIM, док).",
        "settings": {
            "themeBase": "breeze",
            "variant": "dark",
            "style": "flat",
            "buttonStyle": "breeze",
            "noButtonAccent": False,
            "accent": "default",
        },
    },
    {
        "id": "breeze-unity-light",
        "category": "visual",
        "badge_en": "Visual · KDE Breeze Light",
        "badge_ru": "Визуал · KDE Breeze Светлая",
        "name_en": "KDE Breeze Light (Native Breeze + Unity)",
        "name_ru": "KDE Breeze Светлая (Breeze + функции Unity)",
        "desc_en": "Crisp KDE Breeze Light windows, panels, icons, widgets, and GTK with native Breeze titlebar buttons and full Unity LIM/Global Menu.",
        "desc_ru": "Светлая тема KDE Breeze (светлые окна, панели, иконки, виджеты и GTK) с кнопками Breeze, Global Menu и LIM.",
        "settings": {
            "themeBase": "breeze",
            "variant": "light",
            "style": "flat",
            "buttonStyle": "breeze",
            "noButtonAccent": False,
            "accent": "default",
        },
    },
    {
        "id": "breeze-twilight-classic",
        "category": "visual",
        "badge_en": "Visual · KDE Breeze Twilight",
        "badge_ru": "Визуал · KDE Breeze Сумерки",
        "name_en": "KDE Breeze Twilight (Dark Headers, Light Apps)",
        "name_ru": "KDE Breeze Twilight (тёмные панели, светлые окна)",
        "desc_en": "Breeze Classic/Twilight hybrid: dark Breeze panels & window headers paired with bright Breeze Light application windows.",
        "desc_ru": "Гибрид Breeze Classic/Twilight: тёмная панель и шапки окон Breeze в сочетании со светлыми окнами Breeze Light.",
        "settings": {
            "themeBase": "breeze",
            "variant": "light-classic",
            "style": "flat",
            "buttonStyle": "breeze",
            "noButtonAccent": False,
            "accent": "default",
        },
    },
    {
        "id": "breeze-neutral-dark",
        "category": "visual",
        "badge_en": "Visual · Breeze Neutral",
        "badge_ru": "Визуал · Breeze Нейтральный",
        "name_en": "KDE Breeze Neutral Dark (Accent-Free)",
        "name_ru": "KDE Breeze Нейтральный тёмный (без красного)",
        "desc_en": "Dark KDE Breeze with monochrome accent-free window controls (no red Close hover) and subtle Breeze Blue selection.",
        "desc_ru": "Тёмный KDE Breeze с монохромными кнопками без красной подсветки закрытия и спокойным акцентом Breeze.",
        "settings": {
            "themeBase": "breeze",
            "variant": "dark",
            "style": "flat",
            "buttonStyle": "breeze",
            "noButtonAccent": True,
            "accent": "default",
        },
    },
    {
        "id": "breeze-teal-light",
        "category": "visual",
        "badge_en": "Visual · Breeze Teal Light",
        "badge_ru": "Визуал · Breeze Бирюзовая светлая",
        "name_en": "KDE Breeze Light Teal (Calm Minimal)",
        "name_ru": "KDE Breeze Светлая бирюзовая (минимализм)",
        "desc_en": "Crisp KDE Breeze Light paired with serene Teal accents and monochrome neutral window controls.",
        "desc_ru": "Светлый KDE Breeze в сочетании со спокойным бирюзовым акцентом и нейтральными монохромными кнопками.",
        "settings": {
            "themeBase": "breeze",
            "variant": "light",
            "style": "flat",
            "buttonStyle": "breeze",
            "noButtonAccent": True,
            "accent": "teal",
        },
    },
    {
        "id": "breeze-ubuntu-orange",
        "category": "visual",
        "badge_en": "Visual · Breeze + Ubuntu",
        "badge_ru": "Визуал · Breeze + Ubuntu",
        "name_en": "KDE Breeze Unity Orange (Hybrid)",
        "name_ru": "KDE Breeze + Оранжевый Ubuntu (гибрид)",
        "desc_en": "Native KDE Breeze Dark surfaces, Breeze Plasma Style & chevron controls tinted with signature Ubuntu Orange accent.",
        "desc_ru": "Нативная тёмная тема KDE Breeze, виджеты и кнопки Breeze с фирменным оранжевым акцентом Ubuntu.",
        "settings": {
            "themeBase": "breeze",
            "variant": "dark",
            "style": "flat",
            "buttonStyle": "breeze",
            "noButtonAccent": False,
            "accent": "orange",
        },
    },
]


def _read_ini_key(path: Path, section: str, key: str) -> str:
    if not path.is_file():
        return ""
    cur = ""
    try:
        for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
            s = line.strip()
            if s.startswith("[") and s.endswith("]"):
                cur = s[1:-1]
                continue
            if cur == section and "=" in line and not s.startswith(("#", ";")):
                k, v = line.split("=", 1)
                if k.strip() == key:
                    return v.strip()
    except OSError:
        return ""
    return ""


def _is_flatpak() -> bool:
    if os.environ.get("UNITY_AMBIANCE_SANDBOX") == "1":
        return False
    return os.environ.get("UNITY_AMBIANCE_FLATPAK") == "1" or Path("/.flatpak-info").is_file()


def _host_path(path_str: str) -> Path:
    if _is_flatpak():
        cand = Path("/run/host") / path_str.lstrip("/")
        if cand.exists():
            return cand
    return Path(path_str)


def _host_which(cmd: str) -> str | None:
    if _is_flatpak():
        for prefix in ("/run/host/usr/bin", "/run/host/usr/local/bin", "/run/host/bin"):
            cand = Path(prefix) / cmd
            if cand.is_file() and os.access(cand, os.X_OK):
                return f"/{'/'.join(cand.parts[3:])}"
    return shutil.which(cmd)


def _detect_distro() -> dict[str, Any]:
    pretty = "Linux"
    fam = "unknown"
    os_release = _host_path("/etc/os-release")
    if os_release.is_file():
        data: dict[str, str] = {}
        for line in os_release.read_text(encoding="utf-8", errors="replace").splitlines():
            if "=" in line and not line.startswith("#"):
                k, v = line.split("=", 1)
                data[k.strip()] = v.strip().strip('"')
        pretty = data.get("PRETTY_NAME") or data.get("NAME") or pretty
        tokens = f"{data.get('ID', '')} {data.get('ID_LIKE', '')}".lower()
        if any(t in tokens for t in ("debian", "ubuntu", "pika", "neon", "pop", "mint")):
            fam = "debian"
        elif any(t in tokens for t in ("fedora", "rhel", "centos", "nobara", "rocky", "alma")):
            fam = "fedora"
        elif any(t in tokens for t in ("arch", "manjaro", "endeavour", "cachy", "garuda")):
            fam = "arch"
        elif any(t in tokens for t in ("suse", "opensuse")):
            fam = "opensuse"
    atomic = Path("/run/ostree-booted").exists()
    return {"pretty": pretty, "family": fam, "atomic": atomic}


def _detect_plasma_info() -> dict[str, Any]:
    ver = ""
    supports_kdec3 = True
    lib_dirs = [Path("/usr/lib/x86_64-linux-gnu"), Path("/usr/lib/aarch64-linux-gnu"), Path("/usr/lib64"), Path("/usr/lib")]
    if _is_flatpak() and Path("/run/host/usr").is_dir():
        lib_dirs = [Path("/run/host") / str(p).lstrip("/") for p in lib_dirs] + lib_dirs
    for base in lib_dirs:
        if not base.is_dir():
            continue
        for pat in ("libPlasma.so.6.*", "libkdecorations3.so.6.*"):
            matches = sorted(base.glob(pat))
            for cand in matches:
                m = re.search(r"(\d+)\.(\d+)(?:\.(\d+))?", cand.name)
                if m:
                    ver = m.group(0)
                    major, minor = int(m.group(1)), int(m.group(2))
                    supports_kdec3 = (major > 6) or (major == 6 and minor >= 3)
                    break
            if ver:
                break
        if ver:
            break
    if not ver and shutil.which("dpkg-query"):
        try:
            out = subprocess.check_output(
                ["dpkg-query", "-W", "-f=${Version}\n", "plasma-workspace"],
                text=True,
                stderr=subprocess.DEVNULL,
                timeout=3,
            )
            m = re.search(r"(?:\d+:)?(\d+)\.(\d+)(?:\.(\d+))?", out)
            if m:
                ver = ".".join(p for p in m.groups() if p)
                major, minor = int(m.group(1)), int(m.group(2))
                supports_kdec3 = (major > 6) or (major == 6 and minor >= 3)
        except Exception:
            pass
    session = os.environ.get("XDG_SESSION_TYPE") or ("wayland" if os.environ.get("WAYLAND_DISPLAY") else "x11")
    return {
        "version": ver or "6.x",
        "supportsKDecoration3": supports_kdec3,
        "sessionType": session,
    }


def _detect_qdbus() -> str:
    for name in ("qdbus6", "qdbus-qt6", "qdbus"):
        if _host_which(name):
            return name
    return "qdbus6"


def _detect_qt_paths() -> tuple[str, str]:
    plugin_dir = ""
    qml_dir = ""
    if not _is_flatpak():
        qtpaths_bin = shutil.which("qtpaths6") or shutil.which("qtpaths")
        if qtpaths_bin:
            try:
                plugin_dir = subprocess.check_output([qtpaths_bin, "--plugin-dir"], text=True, timeout=3).strip()
            except Exception:
                pass
        if shutil.which("qmake6"):
            try:
                qml_dir = subprocess.check_output(["qmake6", "-query", "QT_INSTALL_QML"], text=True, timeout=3).strip()
            except Exception:
                pass
    for d in (
        "/usr/lib/x86_64-linux-gnu/qt6/plugins",
        "/usr/lib/aarch64-linux-gnu/qt6/plugins",
        "/usr/lib64/qt6/plugins",
        "/usr/lib/qt6/plugins",
    ):
        hd = _host_path(d)
        if not plugin_dir and hd.is_dir():
            plugin_dir = str(hd)
    if not plugin_dir:
        for d in sorted(_host_path("/usr/lib").glob("*/qt6/plugins")):
            if d.is_dir():
                plugin_dir = str(d)
                break
    for d in (
        "/usr/lib/x86_64-linux-gnu/qt6/qml",
        "/usr/lib/aarch64-linux-gnu/qt6/qml",
        "/usr/lib64/qt6/qml",
        "/usr/lib/qt6/qml",
    ):
        hd = _host_path(d)
        if not qml_dir and hd.is_dir():
            qml_dir = str(hd)
    if not qml_dir:
        for d in sorted(_host_path("/usr/lib").glob("*/qt6/qml")):
            if d.is_dir():
                qml_dir = str(d)
                break
    return plugin_dir, qml_dir


def _resolve_backup_root(project_root: Path) -> Path:
    env_root = os.environ.get("UNITY_AMBIANCE_BACKUP_ROOT") or os.environ.get("UNITY_AMBIANCE_BACKUP_DIR")
    if env_root:
        return Path(env_root)
    repo_backups = project_root / "kde-backups"
    if (repo_backups.is_dir() and os.access(repo_backups, os.W_OK)) or (
        not repo_backups.exists() and os.access(project_root, os.W_OK)
    ):
        return repo_backups
    state_home = Path(os.environ.get("XDG_STATE_HOME") or (Path.home() / ".local/state"))
    return state_home / "unity-ambiance" / "backups"


def _protected_backup_paths() -> set[Path]:
    """Return resolved backup directories referenced by install-manifest.json."""
    data_home = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local/share"))
    manifest_file = data_home / "unity-ambiance" / "install-manifest.json"
    protected: set[Path] = set()
    if manifest_file.is_file():
        try:
            mdata = json.loads(manifest_file.read_text(encoding="utf-8"))
            for key in ("preInstallBackup", "lastInstallBackup"):
                bp = str(mdata.get(key) or "").strip()
                if bp:
                    protected.add(Path(bp).resolve())
            for entry in mdata.get("entries") or []:
                if isinstance(entry, dict):
                    bp = str(entry.get("backupDir") or "").strip()
                    if bp:
                        protected.add(Path(bp).resolve())
        except Exception:
            pass
    return protected


def read_backups(project_root: Path) -> list[dict[str, Any]]:
    backup_root = _resolve_backup_root(project_root)
    if not backup_root.is_dir():
        return []
    protected = _protected_backup_paths()
    items: list[dict[str, Any]] = []
    for entry in sorted(backup_root.iterdir(), key=lambda p: p.name, reverse=True):
        if not entry.is_dir() or entry.is_symlink():
            continue
        manifest = entry / "manifest.json"
        if not manifest.is_file():
            continue
        try:
            data = json.loads(manifest.read_text(encoding="utf-8"))
        except Exception:
            data = {}
        try:
            is_protected = entry.resolve() in protected
        except OSError:
            is_protected = False
        items.append({
            "name": entry.name,
            "path": str(entry),
            "action": data.get("action", "backup"),
            "createdAt": data.get("createdAt", ""),
            "entries": len(data.get("entries", [])),
            "protected": is_protected,
        })
    return items[:25]


def delete_backup(backup_name: Any, project_root: Path) -> dict[str, Any]:
    """Safely delete a non-baseline backup directory inside the resolved backup root."""
    bname = str(backup_name or "").strip()
    if not bname or not BACKUP_NAME_RE.match(bname) or ".." in bname:
        raise ValueError("Invalid backup name")

    backup_root = _resolve_backup_root(project_root)
    if not backup_root.is_dir():
        raise ValueError("Backup directory does not exist")

    resolved_root = backup_root.resolve()
    raw_target = backup_root / bname
    if raw_target.is_symlink():
        raise ValueError("Refusing to delete symlinked backup entry")
    if not raw_target.is_dir():
        raise ValueError(f"Backup not found: {bname}")

    resolved_target = raw_target.resolve()
    if resolved_target.parent != resolved_root:
        raise ValueError("Backup path escapes backup root")
    if not (resolved_target / "manifest.json").is_file():
        raise ValueError("Target directory is missing manifest.json")

    if resolved_target in _protected_backup_paths():
        raise PermissionError("Cannot delete the baseline pre-install backup required for Safe Uninstall")

    shutil.rmtree(resolved_target)
    return {
        "deleted": bname,
        "state": read_system_state(project_root),
    }


def read_system_state(project_root: Path) -> dict[str, Any]:
    cfg_home = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
    data_home = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local/share"))
    state_dir = data_home / "unity-ambiance"

    manifest_file = state_dir / "install-manifest.json"
    installed = manifest_file.is_file()

    kdeglobals = cfg_home / "kdeglobals"
    plasmarc = cfg_home / "plasmarc"
    kwinrc = cfg_home / "kwinrc"
    kdecrc = cfg_home / "kdecoration_unityambiancerc"
    appletsrc = cfg_home / "plasma-org.kde.plasma.desktop-appletsrc"

    color_scheme = _read_ini_key(kdeglobals, "General", "ColorScheme")
    widget_style = _read_ini_key(kdeglobals, "KDE", "widgetStyle")
    kv_active_theme = _read_ini_key(cfg_home / "Kvantum" / "kvantum.kvconfig", "General", "theme")
    titlebar_style = _read_ini_key(kdecrc, "Windeco", "TitleBarStyle")

    theme_state_file = state_dir / "theme-state.json"
    recorded_theme_state: dict[str, Any] = {}
    if theme_state_file.is_file():
        try:
            loaded_ts = json.loads(theme_state_file.read_text(encoding="utf-8"))
            if isinstance(loaded_ts, dict):
                recorded_theme_state = loaded_ts
        except Exception:
            recorded_theme_state = {}

    has_project_config = installed or theme_state_file.is_file() or kdecrc.is_file()
    if recorded_theme_state.get("themeBase") in ("ambiance", "breeze"):
        theme_base = str(recorded_theme_state["themeBase"])
    elif has_project_config and (color_scheme.startswith("Breeze") or widget_style == "Breeze" or titlebar_style == "TitleBarSystemColors"):
        theme_base = "breeze"
    else:
        theme_base = "ambiance"

    if theme_base == "breeze":
        if color_scheme == "BreezeLight":
            variant = "cream" if recorded_theme_state.get("variant") == "cream" else "light"
        elif color_scheme == "BreezeClassic":
            variant = "light-classic"
        else:
            variant = "dark"
    elif color_scheme == "UnityAmbiance-Cream":
        variant = "cream"
    elif color_scheme == "UnityAmbiance":
        variant = "light-classic" if kv_active_theme == "UnityAmbiance-ClassicLight" else "light"
    else:
        variant = "dark"

    plasma_theme = _read_ini_key(plasmarc, "Theme", "name")
    if plasma_theme.startswith("UnityAmbiance6-Classic"):
        style = "classic"
    elif plasma_theme == "UnityAmbiance":
        style = "legacy"
    else:
        style = "flat"

    accent_rgb = _read_ini_key(kdeglobals, "General", "AccentColor")
    accent = "default"
    if accent_rgb:
        if theme_base == "breeze" and accent_rgb == "61,174,233":
            accent = "default"
        elif theme_base == "breeze" and accent_rgb in ("233,84,32", "221,72,20"):
            accent = "orange"
        elif accent_rgb in RGB_TO_ACCENT:
            accent = RGB_TO_ACCENT[accent_rgb]
        else:
            parts = [p.strip() for p in accent_rgb.split(",")]
            if len(parts) == 3 and all(p.isdigit() for p in parts):
                r, g, b = (max(0, min(255, int(p))) for p in parts)
                accent = f"#{r:02x}{g:02x}{b:02x}"

    btn_kdec = _read_ini_key(kdecrc, "Windeco", "UnityButtonStyle")
    if btn_kdec == "ButtonBreeze":
        button_style = "breeze"
    elif btn_kdec == "ButtonUnityClassic":
        button_style = "unity7"
    elif not btn_kdec and theme_base == "breeze":
        button_style = "breeze"
    else:
        button_style = "modern"

    deco_lib = _read_ini_key(kwinrc, "org.kde.kdecoration2", "library")
    cur_left_btns = _read_ini_key(kwinrc, "org.kde.kdecoration2", "ButtonsOnLeft")
    cur_right_btns = _read_ini_key(kwinrc, "org.kde.kdecoration2", "ButtonsOnRight")
    button_position = (
        "right"
        if any(c in cur_right_btns for c in ("X", "I", "A")) and not any(c in cur_left_btns for c in ("X", "I", "A"))
        else "left"
    )
    close_accent_cfg = _read_ini_key(kdecrc, "Windeco", "CloseButtonUsesAccent").lower()
    no_button_accent = (deco_lib == "org.ambiance.unity.neutral.decoration") or (close_accent_cfg == "false")

    hide_lim = _read_ini_key(kdecrc, "Windeco", "HideApplicationMenu").lower() == "true"
    always_show = _read_ini_key(kdecrc, "Windeco", "MenuAlwaysShow").lower() == "true"
    caption_hover = _read_ini_key(kdecrc, "Windeco", "ShowCaptionOnHover").lower() == "true"
    active_only = _read_ini_key(kdecrc, "Windeco", "MenuActiveWindowOnly").lower() == "true"
    hide_lim_max = _read_ini_key(kdecrc, "Windeco", "HideMenuWhenMaximized").lower() == "true"
    lim_hamburger = _read_ini_key(kdecrc, "Windeco", "HamburgerMenu").lower() == "true"
    ov_mode_raw = _read_ini_key(kdecrc, "Windeco", "MenuOverflowMode")
    lim_overflow_mode = "preserve-title" if ov_mode_raw in ("OverflowReserveTitle", "1") else "full"
    ov_icon_raw = _read_ini_key(kdecrc, "Windeco", "OverflowButtonStyle")
    lim_overflow_icon = "hamburger" if ov_icon_raw in ("OverflowHamburger", "1") else "ellipsis"
    ov_hover_raw = _read_ini_key(kdecrc, "Windeco", "OverflowHoverEnabled").lower()
    lim_overflow_hover = (ov_hover_raw != "false")
    if theme_base == "ambiance" and variant == "light" and titlebar_style == "TitleBarLightCream":
        variant = "cream"
    borderless_max = _read_ini_key(kwinrc, "Windows", "BorderlessMaximizedWindows").lower() == "true"
    ws_num = _read_ini_key(kwinrc, "Desktops", "Number")
    ws_rows = _read_ini_key(kwinrc, "Desktops", "Rows")
    workspaces_2x2 = (ws_num == "4" and ws_rows == "2")

    if active_only and always_show:
        lim_visibility = "active-only"
    elif active_only:
        lim_visibility = "active-hover"
    elif always_show and caption_hover:
        lim_visibility = "always-caption-hover"
    elif always_show:
        lim_visibility = "always"
    else:
        lim_visibility = "hover"

    has_appmenu = False
    has_unity_gm = False
    has_titlebar = False
    gm_vis_code = "0"
    dock_size = 52
    if appletsrc.is_file():
        atext = appletsrc.read_text(encoding="utf-8", errors="replace")
        has_appmenu = "plugin=org.kde.plasma.appmenu" in atext
        has_unity_gm = "plugin=org.ambiance.unity.globalmenu" in atext
        has_titlebar = "plugin=com.github.antroids.application-title-bar" in atext
        # Parse visibilityMode strictly within the org.ambiance.unity.globalmenu applet's sections.
        gm_applet_prefix = None
        left_panel_ids: list[str] = []
        cur_sec = ""
        for raw_line in atext.splitlines():
            sline = raw_line.strip()
            if sline.startswith("[") and sline.endswith("]"):
                cur_sec = sline
                continue
            if sline == "plugin=org.ambiance.unity.globalmenu" and "[Applets][" in cur_sec:
                gm_applet_prefix = cur_sec[:-1] + "]["
            elif gm_applet_prefix and cur_sec.startswith(gm_applet_prefix) and sline.startswith("visibilityMode="):
                cand = sline.split("=", 1)[1].strip()
                if cand.isdigit():
                    gm_vis_code = cand
            elif sline == "location=5":
                cm = re.match(r"^\[Containments\]\[(\d+)\]$", cur_sec)
                if cm:
                    left_panel_ids.append(cm.group(1))
        plasmashellrc = cfg_home / "plasmashellrc"
        if left_panel_ids and plasmashellrc.is_file():
            for pid in left_panel_ids:
                th = _read_ini_key(plasmashellrc, f"PlasmaViews][Panel {pid}", "thickness")
                if th.isdigit():
                    dock_size = max(40, min(64, int(th)))
                    break

    klaunchrc = cfg_home / "klaunchrc"
    launch_animation = "keep"
    if klaunchrc.is_file():
        busy_cur = _read_ini_key(klaunchrc, "FeedbackStyle", "BusyCursor").lower()
        bouncing = _read_ini_key(klaunchrc, "BusyCursorSettings", "Bouncing").lower()
        blinking = _read_ini_key(klaunchrc, "BusyCursorSettings", "Blinking").lower()
        glide_on = _read_ini_key(kwinrc, "Plugins", "glideEnabled").lower() == "true"
        scale_on = _read_ini_key(kwinrc, "Plugins", "scaleEnabled").lower() == "true"
        if busy_cur == "false":
            launch_animation = "none"
        elif busy_cur == "true":
            if blinking == "true":
                launch_animation = "blink"
            elif bouncing == "true" and glide_on:
                launch_animation = "glide"
            elif bouncing == "true" and scale_on:
                launch_animation = "bounce"

    vis_by_code = {"0": "always", "1": "maximized", "2": "hover", "3": "maximized-hover"}
    global_menu_visibility = vis_by_code.get(gm_vis_code, "always")

    if hide_lim and not (has_appmenu or has_unity_gm):
        menu_mode = "none"
    elif hide_lim:
        menu_mode = "global"
    elif has_unity_gm and global_menu_visibility == "maximized" and not hide_lim:
        menu_mode = "unity-lim"
    elif not (has_appmenu or has_unity_gm):
        menu_mode = "lim"
    else:
        menu_mode = "both"

    gtk3_active = (cfg_home / "gtk-3.0" / "gtk.css").is_file() and "unity-ambiance" in (
        cfg_home / "gtk-3.0" / "gtk.css"
    ).read_text(encoding="utf-8", errors="replace")
    gtk4_active = (cfg_home / "gtk-4.0" / "gtk.css").is_file() and "unity-ambiance" in (
        cfg_home / "gtk-4.0" / "gtk.css"
    ).read_text(encoding="utf-8", errors="replace")

    sys_plugins, sys_qml = _detect_qt_paths()
    lim_plugin_installed = bool(
        (state_dir / "qt6/plugins/org.kde.kdecoration3/org.ambiance.unity.decoration.so").is_file()
        or (sys_plugins and (Path(sys_plugins) / "org.kde.kdecoration3/org.ambiance.unity.decoration.so").is_file())
        or (sys_plugins and (_host_path(sys_plugins) / "org.kde.kdecoration3/org.ambiance.unity.decoration.so").is_file())
    )
    gm_plugin_installed = bool(
        (state_dir / "qt6/qml/org/ambiance/unity/globalmenu/libunityglobalmenuplugin.so").is_file()
        or (sys_qml and (Path(sys_qml) / "org/ambiance/unity/globalmenu/libunityglobalmenuplugin.so").is_file())
        or (sys_qml and (_host_path(sys_qml) / "org/ambiance/unity/globalmenu/libunityglobalmenuplugin.so").is_file())
    )

    kvantum_available = _host_which("kvantummanager") is not None
    flatpak_available = _host_which("flatpak") is not None
    titlebar_installed = (
        (data_home / "plasma/plasmoids/com.github.antroids.application-title-bar").is_dir()
        or _host_path("/usr/share/plasma/plasmoids/com.github.antroids.application-title-bar").is_dir()
    )

    browser_state_file = state_dir / "browser-state.json"
    firefox_mode = "keep"
    chromium_mode = "keep"
    if browser_state_file.is_file():
        try:
            bst = json.loads(browser_state_file.read_text(encoding="utf-8"))
            if isinstance(bst, dict):
                firefox_mode = _validate_choice(bst.get("firefoxMode"), ("keep", "ssd", "csd-hide-max"), "keep")
                chromium_mode = _validate_choice(bst.get("chromiumMode"), ("keep", "ssd"), "keep")
        except Exception:
            pass

    menu_density = "comfortable"
    toolbar_arrows = "subtle"
    for kv_cand in (
        cfg_home / "Kvantum/UnityAmbiance/UnityAmbianceDark.kvconfig",
        cfg_home / "Kvantum/UnityAmbiance/UnityAmbiance.kvconfig",
        cfg_home / "Kvantum/UnityAmbiance-Dark/UnityAmbiance-Dark.kvconfig",
        cfg_home / "Kvantum/UnityAmbiance-ClassicLight/UnityAmbiance-ClassicLight.kvconfig",
        cfg_home / "Kvantum/UnityAmbiance-Cream/UnityAmbiance-Cream.kvconfig",
    ):
        if kv_cand.is_file():
            mt_raw = _read_ini_key(kv_cand, "MenuItem", "text.margin.top")
            if mt_raw.isdigit():
                mt_val = int(mt_raw)
                if mt_val <= 2:
                    menu_density = "compact"
                elif mt_val >= 6:
                    menu_density = "spacious"
                else:
                    menu_density = "comfortable"
            tb_ind = _read_ini_key(kv_cand, "ToolbarButton", "indicator.element")
            if tb_ind == "none":
                toolbar_arrows = "hidden"
            elif tb_ind == "arrow":
                toolbar_arrows = "standard"
            elif tb_ind == "tarrow":
                toolbar_arrows = "subtle"
            if mt_raw or tb_ind:
                break

    cur_font = _read_ini_key(kdeglobals, "General", "font")
    font_size = 10
    font_weight = "regular"
    if cur_font.startswith("Ubuntu,"):
        font_mode = "ubuntu"
    elif cur_font.startswith("Noto Sans,"):
        font_mode = "noto"
    else:
        font_mode = "keep" if installed else "ubuntu"
    if cur_font:
        fparts = cur_font.split(",")
        if len(fparts) >= 2 and fparts[1].isdigit():
            font_size = max(8, min(14, int(fparts[1])))
        if len(fparts) >= 5 and fparts[4].isdigit():
            wc = int(fparts[4])
            # Qt6 writes CSS-scale weights (300=Light, 400=Regular, 500=Medium, 700=Bold);
            # Qt5/legacy 10-field strings use 0-99 weights (25=Light, 50=Regular, 57=Medium, 75=Bold).
            if wc > 100:
                if wc <= 350:
                    font_weight = "light"
                elif wc >= 650:
                    font_weight = "bold"
                elif wc >= 480:
                    font_weight = "medium"
                else:
                    font_weight = "regular"
            else:
                if wc <= 30:
                    font_weight = "light"
                elif wc >= 70:
                    font_weight = "bold"
                elif wc >= 55:
                    font_weight = "medium"
                else:
                    font_weight = "regular"

    yaru_installed = (
        _host_path("/usr/share/icons/Yaru/index.theme").is_file()
        or (data_home / "icons/Yaru/index.theme").is_file()
    )
    humanity_installed = (
        _host_path("/usr/share/icons/Humanity").is_dir()
        or (data_home / "icons/Humanity/index.theme").is_file()
    )
    tray_icons_enabled = False
    tray_icons_mode = "padding"
    tray_padding_px = 3
    tray_state_file = data_home / "unity-ambiance" / "tray-icons-state.json"
    if tray_state_file.is_file():
        try:
            tdata = json.loads(tray_state_file.read_text(encoding="utf-8"))
            tray_icons_enabled = bool(tdata.get("enabled", False))
            if tdata.get("mode") in ("padding", "monochrome"):
                tray_icons_mode = str(tdata["mode"])
            if isinstance(tdata.get("paddingPx"), int):
                tray_padding_px = max(0, min(5, int(tdata["paddingPx"])))
        except Exception:
            tray_icons_enabled = False
    localsend_info: dict[str, Any] = {
        "installed": False,
        "scope": "none",
        "localSend": {"detectedBinary": "", "wrapperExists": False},
        "build": {"ready": False, "missing": []},
    }
    ls_mod = _load_localsend_module(project_root)
    if ls_mod is not None:
        try:
            localsend_info = ls_mod.inspect_state(data_home=data_home)
        except Exception:
            pass
    backup_root_path = str(_resolve_backup_root(project_root).resolve())

    lang_env = (os.environ.get("LC_ALL") or os.environ.get("LANG") or "en").lower()
    supported_langs = ("en", "ru", "uk", "de", "fr", "es", "it", "pl", "pt", "nl")
    default_lang = "en"
    for code in supported_langs:
        if lang_env.startswith(code):
            default_lang = code
            break
    if lang_env.startswith("be"):
        default_lang = "ru"

    plasma_info = _detect_plasma_info()
    version_info = read_version_info(project_root, check_remote=False)
    setup_ready = bool(
        installed
        and gm_plugin_installed
        and (lim_plugin_installed or not plasma_info["supportsKDecoration3"])
    )
    return {
        "installed": installed,
        "setupHealth": "ready" if setup_ready else "needed",
        "versionInfo": version_info,
        "backupRoot": backup_root_path,
        "defaultLang": default_lang,
        "distro": _detect_distro(),
        "plasma": plasma_info,
        "status": {
            "plasmaVersion": plasma_info["version"],
            "sessionType": plasma_info["sessionType"],
            "supportsKDecoration3": plasma_info["supportsKDecoration3"],
            "themeBase": theme_base,
            "colorScheme": color_scheme or "default",
            "plasmaTheme": plasma_theme or "default",
            "decorationLibrary": deco_lib or "default",
            "limPluginInstalled": lim_plugin_installed,
            "globalMenuPluginInstalled": gm_plugin_installed,
            "hasKdeAppmenu": has_appmenu,
            "hasUnityGlobalMenu": has_unity_gm,
            "hasTitlebarApplet": has_titlebar,
            "titlebarAppletInstalled": titlebar_installed,
            "borderlessMaximized": borderless_max,
            "workspaces2x2": workspaces_2x2,
            "gtk3Active": gtk3_active,
            "gtk4Active": gtk4_active,
            "yaruInstalled": yaru_installed,
            "humanityInstalled": humanity_installed,
            "trayIconsEnabled": tray_icons_enabled,
            "trayIconsMode": tray_icons_mode,
            "trayPaddingPx": tray_padding_px,
            "localSendPurposeInstalled": bool(localsend_info.get("installed", False)),
            "localSendScope": str(localsend_info.get("scope") or "none"),
            "localSendBinary": str((localsend_info.get("localSend") or {}).get("detectedBinary") or ""),
            "localSendWrapperExists": bool((localsend_info.get("localSend") or {}).get("wrapperExists", False)),
            "localSendBuildReady": bool((localsend_info.get("build") or {}).get("ready", False)),
            "kvantumAvailable": kvantum_available,
            "flatpakAvailable": flatpak_available,
            "firefoxMode": firefox_mode,
            "chromiumMode": chromium_mode,
        },
        "currentSettings": {
            "themeBase": theme_base,
            "variant": variant,
            "style": style,
            "buttonStyle": button_style,
            "buttonPosition": button_position,
            "noButtonAccent": no_button_accent,
            "accent": accent,
            "menuMode": menu_mode,
            "globalMenuVisibility": global_menu_visibility,
            "limVisibility": lim_visibility,
            "hideLimMaximized": hide_lim_max,
            "limHamburger": lim_hamburger,
            "limOverflowMode": lim_overflow_mode,
            "limOverflowIcon": lim_overflow_icon,
            "limOverflowHover": lim_overflow_hover,
            "layout": "keep",
            "dockSize": dock_size,
            "unityMaximized": borderless_max,
            "fullTopbarPreset": False,
            "unityWorkspaces": workspaces_2x2,
            "lim": plasma_info["supportsKDecoration3"],
            "rebuildDecoration": False,
            "noSystemLim": False,
            "harmonizeGtk": True if (not installed or gtk3_active or gtk4_active) else False,
            "menuDensity": menu_density,
            "toolbarArrows": toolbar_arrows,
            "fontMode": font_mode,
            "fontSize": font_size,
            "fontWeight": font_weight,
            "launchAnimation": launch_animation,
            "firefoxMode": firefox_mode,
            "chromiumMode": chromium_mode,
            "installDeps": not installed,
            "buildGtkAppmenu": False,
            "installHumanity": False,
        },
        "accents": ACCENT_SWATCHES,
        "presets": PRESETS,
        "backups": read_backups(project_root),
    }


def _validate_choice(value: Any, allowed: tuple[str, ...], default: str) -> str:
    s = str(value or "").strip()
    return s if s in allowed else default


def _validate_accent(value: Any) -> str:
    s = str(value or "default").strip()
    allowed_names = {a["id"] for a in ACCENT_SWATCHES} | {"orange"}
    if s in allowed_names:
        return s
    if HEX_RE.match(s):
        return s.lower()
    return "default"


def _load_localsend_module(project_root: Path) -> Any:
    ls_path = project_root / "scripts" / "configure-localsend.py"
    if not ls_path.is_file():
        return None
    spec = importlib.util.spec_from_file_location("unity_ambiance_configure_localsend", str(ls_path))
    if not spec or not spec.loader:
        return None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _load_version_module(project_root: Path) -> Any:
    vc_path = project_root / "scripts" / "version-check.py"
    if not vc_path.is_file():
        return None
    spec = importlib.util.spec_from_file_location("unity_ambiance_version_check", str(vc_path))
    if not spec or not spec.loader:
        return None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read_version_info(
    project_root: Path,
    *,
    check_remote: bool = False,
    force_remote: bool = False,
) -> dict[str, Any]:
    mod = _load_version_module(project_root)
    if mod is None:
        return {
            "repoVersion": "1.5.4",
            "installed": False,
            "status": "not-installed",
            "upgradeAvailable": False,
            "needsDecorationRebuild": False,
            "reasons": [],
            "migrations": [],
            "remote": {"remoteStatus": "not-checked", "updateAvailable": False},
        }
    return mod.inspect_version_state(
        project_root,
        check_remote=check_remote,
        force_remote=force_remote,
    )


def build_command(action: str, payload: dict[str, Any], project_root: Path) -> list[str]:
    """Build a strictly validated command argv list for setup.sh or Plasma helpers."""
    setup_sh = str(project_root / "setup.sh")

    if action == "doctor":
        return [setup_sh, "--doctor"]

    if action == "upgrade":
        cmd = [setup_sh, "--upgrade", "--yes"]
        if payload.get("pull"):
            cmd.append("--pull")
        if payload.get("rebuildDecoration"):
            cmd.append("--rebuild-decoration")
        if payload.get("noSystemLim"):
            cmd.append("--no-system-lim")
        return cmd

    if action == "uninstall":
        cmd = [setup_sh, "--uninstall"]
        if payload.get("dryRun"):
            cmd.append("--dry-run")
        return cmd

    if action == "restore":
        cmd = [setup_sh, "--restore"]
        bname = str(payload.get("backupName") or "").strip()
        if bname:
            if not BACKUP_NAME_RE.match(bname) or ".." in bname:
                raise ValueError("Invalid backup name")
            backup_root = _resolve_backup_root(project_root)
            raw_target = backup_root / bname
            if raw_target.is_symlink():
                raise ValueError("Refusing to restore symlinked backup entry")
            target = raw_target.resolve()
            if not target.is_dir() or target.parent != backup_root.resolve():
                raise ValueError(f"Backup not found: {bname}")
            if not (target / "manifest.json").is_file():
                raise ValueError("Backup directory is missing manifest.json")
            cmd.append(str(target))
        if payload.get("dryRun"):
            cmd.append("--dry-run")
        return cmd

    if action == "yaru":
        return [setup_sh, "--install-yaru-icons"]

    if action == "humanity":
        return [setup_sh, "--install-humanity-icons"]

    if action == "flatpak-gtk":
        return [setup_sh, "--flatpak-gtk"]

    if action == "unflatpak-gtk":
        return [setup_sh, "--unflatpak-gtk"]

    if action == "tray-icons":
        tmode = _validate_choice(payload.get("mode"), ("padding", "monochrome"), "padding")
        raw_pad = payload.get("paddingPx")
        try:
            tpad = 3 if raw_pad is None or raw_pad == "" else max(0, min(5, int(raw_pad)))
        except (TypeError, ValueError):
            tpad = 3
        return [setup_sh, f"--tray-icons={tmode}", f"--tray-padding={tpad}"]

    if action == "no-tray-icons":
        return [setup_sh, "--no-tray-icons"]

    if action == "localsend-on":
        scope = _validate_choice(payload.get("scope"), ("user", "system"), "user")
        cmd = [setup_sh, f"--localsend-purpose={scope}"]
        if payload.get("createWrapper"):
            cmd.append("--localsend-wrapper")
        return cmd

    if action == "localsend-off":
        return [setup_sh, "--no-localsend-purpose"]

    if action == "restart-plasma":
        return [str(project_root / "scripts" / "restart-plasma.sh")]

    if action == "reload-kwin":
        return [_detect_qdbus(), "org.kde.KWin", "/KWin", "reconfigure"]

    if action == "browsers":
        ff_mode = _validate_choice(payload.get("firefoxMode"), ("keep", "ssd", "csd-hide-max", "restore"), "keep")
        cr_mode = _validate_choice(payload.get("chromiumMode"), ("keep", "ssd", "restore"), "keep")
        return [
            sys.executable,
            str(project_root / "scripts" / "configure-browsers.py"),
            "--firefox",
            ff_mode,
            "--chromium",
            cr_mode,
        ]

    if action not in ("install", "configure"):
        raise ValueError(f"Unsupported action: {action}")

    theme_base = _validate_choice(payload.get("themeBase"), ("ambiance", "breeze"), "ambiance")
    variant = _validate_choice(payload.get("variant"), ("dark", "light", "light-classic", "cream"), "dark")
    style = _validate_choice(payload.get("style"), ("flat", "classic", "legacy"), "flat")
    default_btn_style = "breeze" if theme_base == "breeze" else "modern"
    button_style = _validate_choice(payload.get("buttonStyle"), ("auto", "modern", "unity7", "breeze"), default_btn_style)
    button_position = _validate_choice(payload.get("buttonPosition"), ("auto", "left", "right"), "auto")
    accent = _validate_accent(payload.get("accent"))
    menu_mode = _validate_choice(payload.get("menuMode"), ("both", "unity-lim", "global", "lim", "none"), "both")
    gm_vis = _validate_choice(
        payload.get("globalMenuVisibility"),
        ("always", "maximized", "hover", "maximized-hover"),
        "always",
    )
    lim_vis = _validate_choice(
        payload.get("limVisibility"),
        ("hover", "always", "always-caption-hover", "active-only", "active-hover"),
        "hover",
    )
    layout = _validate_choice(payload.get("layout"), ("keep", "unity-classic", "ubuntu-modern", "ambiance-modern"), "keep")

    cmd = [setup_sh]
    if action == "configure":
        cmd.append("--configure")
    else:
        if payload.get("installDeps"):
            cmd.append("--install-deps")
        if payload.get("buildGtkAppmenu"):
            cmd.append("--build-gtk-appmenu")
        if payload.get("installHumanity"):
            cmd.append("--install-humanity-icons")

    cmd.extend(["--apply", variant])
    if theme_base != "ambiance" or action == "configure":
        cmd.extend(["--theme-base", theme_base])
    if theme_base == "ambiance":
        cmd.extend(["--style", style])
    cmd.extend(["--button-style", button_style])
    if button_position != "auto":
        cmd.extend(["--button-position", button_position])

    if payload.get("noButtonAccent"):
        cmd.append("--no-button-accent")
    else:
        cmd.append("--button-accent")

    if accent and accent != "default":
        cmd.extend(["--accent", accent])
    else:
        cmd.extend(["--accent", "default"])

    cmd.extend(["--menu-mode", menu_mode])
    if menu_mode in ("both", "unity-lim", "global"):
        cmd.extend(["--global-menu-visibility", gm_vis])
    if menu_mode in ("both", "unity-lim", "lim"):
        cmd.extend(["--lim-visibility", lim_vis])
        if payload.get("hideLimMaximized"):
            cmd.append("--hide-lim-maximized")
        else:
            cmd.append("--show-lim-maximized")
        if payload.get("limHamburger"):
            cmd.append("--lim-hamburger")
        else:
            cmd.append("--no-lim-hamburger")
        ov_mode = _validate_choice(payload.get("limOverflowMode"), ("full", "preserve-title"), "full")
        ov_icon = _validate_choice(payload.get("limOverflowIcon"), ("ellipsis", "hamburger"), "ellipsis")
        if ov_mode != "full" or action == "configure":
            cmd.extend(["--lim-overflow-mode", ov_mode])
        if ov_icon != "ellipsis" or action == "configure":
            cmd.extend(["--lim-overflow-icon", ov_icon])
        if payload.get("limOverflowHover", True):
            cmd.append("--lim-overflow-hover")
        else:
            cmd.append("--no-lim-overflow-hover")

    if payload.get("fullTopbarPreset"):
        cmd.append("--full-topbar-preset")

    if not payload.get("harmonizeGtk", True):
        cmd.append("--no-gtk")

    menu_density = _validate_choice(payload.get("menuDensity"), ("comfortable", "compact", "spacious"), "comfortable")
    toolbar_arrows = _validate_choice(payload.get("toolbarArrows"), ("subtle", "hidden", "standard"), "subtle")
    font_mode = _validate_choice(payload.get("fontMode"), ("ubuntu", "keep", "noto"), "ubuntu")
    try:
        font_size = max(8, min(14, int(payload.get("fontSize") or 10)))
    except (TypeError, ValueError):
        font_size = 10
    font_weight = _validate_choice(payload.get("fontWeight"), ("regular", "medium", "light", "bold"), "regular")
    launch_anim = _validate_choice(payload.get("launchAnimation"), ("keep", "none", "bounce", "blink", "glide"), "keep")
    try:
        dock_size = max(40, min(64, int(payload.get("dockSize") or 52)))
    except (TypeError, ValueError):
        dock_size = 52

    if menu_density != "comfortable" or action == "configure":
        cmd.extend(["--menu-density", menu_density])
    if theme_base != "breeze" and (toolbar_arrows != "subtle" or action == "configure"):
        cmd.extend(["--toolbar-arrows", toolbar_arrows])
    if font_mode != "ubuntu" or action == "configure":
        cmd.extend(["--font-mode", font_mode])
    if font_mode != "keep" and (font_size != 10 or font_weight != "regular"):
        cmd.extend(["--font-size", str(font_size), "--font-weight", font_weight])
    if launch_anim != "keep":
        cmd.extend(["--launch-animation", launch_anim])
    if dock_size != 52 or ("dockSize" in payload and action == "configure"):
        cmd.extend(["--dock-size", str(dock_size)])

    ff_mode = _validate_choice(payload.get("firefoxMode"), ("keep", "ssd", "csd-hide-max", "restore"), "keep")
    cr_mode = _validate_choice(payload.get("chromiumMode"), ("keep", "ssd", "restore"), "keep")
    if ff_mode != "keep":
        cmd.extend(["--firefox-mode", ff_mode])
    if cr_mode != "keep":
        cmd.extend(["--chromium-mode", cr_mode])

    if action == "install":
        if payload.get("lim", True):
            cmd.append("--lim")
            if payload.get("rebuildDecoration"):
                cmd.append("--rebuild-decoration")
            if payload.get("noSystemLim"):
                cmd.append("--no-system-lim")
        if layout != "keep":
            cmd.extend(["--layout", layout])
            if layout in ("unity-classic", "ubuntu-modern") and payload.get("unityMaximized"):
                cmd.append("--unity-maximized")
        if payload.get("unityWorkspaces"):
            cmd.append("--unity-workspaces")

    return cmd


def format_cli_preview(action: str, payload: dict[str, Any], project_root: Path) -> str:
    argv = build_command(action, payload, project_root)
    if argv and argv[0] == str(project_root / "setup.sh"):
        argv = ["./setup.sh"] + argv[1:]
    return " ".join(shlex.quote(a) for a in argv)
