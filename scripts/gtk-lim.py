#!/usr/bin/env python3
"""User-local GTK3 & GTK4/libadwaita configuration helpers for Unity Ambiance.

Edits only files inside the user's XDG config directory (or explicitly passed
paths), preserving unrelated settings and supporting exact rollback on
uninstall/restore.
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

SECTION_RE = re.compile(r"^\[(.+)\]\s*$")
CONFLICT_MODULES = {"appmenu-gtk-module", "appmenu-gtk3-module"}
WAYLAND_MODULE = "appmenu-gtk-module-wayland"
PRESET_MARKER = "/* unity-ambiance --lim GTK preset */"
NEUTRAL_MARKER = "/* unity-ambiance neutral GTK buttons */"
DENSITY_START = "/* unity-ambiance menu-density start */"
DENSITY_END = "/* unity-ambiance menu-density end */"

GTK_MENU_DENSITY_CSS = {
    "gtk3": {
        "compact": "menu menuitem, .menu menuitem, .context-menu menuitem, popover modelbutton { padding: 2px 8px; min-height: 0; }",
        "comfortable": "menu menuitem, .menu menuitem, .context-menu menuitem, popover modelbutton { padding: 4px 10px; min-height: 0; }",
        "spacious": "menu menuitem, .menu menuitem, .context-menu menuitem, popover modelbutton { padding: 6px 12px; min-height: 0; }",
    },
    "gtk4": {
        "compact": "popover.menu modelbutton { padding: 2px 8px; min-height: 14px; }",
        "comfortable": "popover.menu modelbutton { padding: 3px 10px; min-height: 18px; }",
        "spacious": "popover.menu modelbutton { padding: 5px 12px; min-height: 20px; }",
    },
}


def split_sections(lines: list[str]):
    """Yield (section, start, end) ranges, end exclusive."""
    starts: list[tuple[str, int]] = []
    current = ""
    for i, raw in enumerate(lines):
        m = SECTION_RE.match(raw.strip())
        if m:
            if starts:
                yield starts[-1][0], starts[-1][1] + 1, i
            current = m.group(1)
            starts.append((current, i))
    if starts:
        yield starts[-1][0], starts[-1][1] + 1, len(lines)


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8") if path.exists() else ""


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def set_key_preserving(path: Path, section: str, key: str, value: str) -> None:
    """Set an INI key while preserving unrelated lines, comments and order."""
    lines = read_text(path).splitlines()
    if not any(SECTION_RE.match(line.strip()) and SECTION_RE.match(line.strip()).group(1) == section for line in lines):
        if lines and lines[-1].strip():
            lines.append("")
        lines.extend([f"[{section}]", f"{key}={value}"])
        write_text(path, "\n".join(lines) + "\n")
        return
    for sec, start, end in split_sections(lines):
        if sec != section:
            continue
        for i in range(start, end):
            stripped = lines[i].strip()
            if not stripped or stripped.startswith("#") or stripped.startswith(";"):
                continue
            if "=" in stripped:
                existing_key = stripped.split("=", 1)[0].strip()
                if existing_key == key:
                    lines[i] = f"{key}={value}"
                    write_text(path, "\n".join(lines) + "\n")
                    return
        insert_at = end
        while insert_at > start and not lines[insert_at - 1].strip():
            insert_at -= 1
        lines.insert(insert_at, f"{key}={value}")
        write_text(path, "\n".join(lines) + "\n")
        return
    raise RuntimeError(f"section [{section}] not found in {path}")


def unset_key_preserving(path: Path, section: str, key: str) -> None:
    if not path.exists():
        return
    lines = path.read_text(encoding="utf-8").splitlines()
    for sec, start, end in split_sections(lines):
        if sec != section:
            continue
        kept = []
        changed = False
        for i, raw in enumerate(lines):
            if start <= i < end and "=" in raw and raw.split("=", 1)[0].strip() == key:
                changed = True
                continue
            kept.append(raw)
        if changed:
            write_text(path, "\n".join(kept) + "\n")
        return


def resolve_gtk3_conflict(path: Path) -> tuple[bool, str, str]:
    """Remove the conflicting X11 AppMenu module from gtk-modules.

    Returns (changed, before, after).
    """
    if not path.exists():
        return False, "", ""
    lines = path.read_text(encoding="utf-8").splitlines()
    before = after = ""
    changed = False
    for sec, start, end in split_sections(lines):
        if sec != "Settings":
            continue
        for i in range(start, end):
            raw = lines[i]
            stripped = raw.strip()
            if not stripped or stripped.startswith("#") or stripped.startswith(";"):
                continue
            if "=" not in stripped:
                continue
            key, value = stripped.split("=", 1)
            if key.strip() != "gtk-modules":
                continue
            before = value.strip()
            modules = [m for m in before.split(":") if m]
            filtered = [m for m in modules if m not in CONFLICT_MODULES]
            after = ":".join(filtered)
            if filtered == modules:
                return False, before, after
            changed = True
            if after:
                lines[i] = f"gtk-modules={after}"
            else:
                del lines[i]
            write_text(path, "\n".join(lines) + "\n")
            return changed, before, after
    return False, before, after


def set_css_import(
    css_path: Path,
    preset_css: Path,
    *,
    neutral_css: Path | None = None,
    density_rule: str = "",
) -> None:
    lines = read_text(css_path).splitlines()
    cleaned: list[str] = []
    skip_next_import = False
    in_density = False
    for raw in lines:
        st = raw.strip()
        if st == DENSITY_START:
            in_density = True
            continue
        if in_density:
            if st == DENSITY_END:
                in_density = False
            continue
        if st in (PRESET_MARKER, NEUTRAL_MARKER):
            skip_next_import = True
            continue
        if skip_next_import and "@import" in raw and ("unity-ambiance" in raw or "neutral-buttons" in raw or "UnityAmbiance" in raw or "UnityBreeze" in raw):
            skip_next_import = False
            continue
        skip_next_import = False
        cleaned.append(raw)
    while cleaned and not cleaned[-1].strip():
        cleaned.pop()
    if cleaned:
        cleaned.append("")
    cleaned.append(PRESET_MARKER)
    cleaned.append(f'@import url("{preset_css.resolve().as_uri()}");')
    if neutral_css is not None and neutral_css.is_file():
        cleaned.append(NEUTRAL_MARKER)
        cleaned.append(f'@import url("{neutral_css.resolve().as_uri()}");')
    if density_rule:
        cleaned.append(DENSITY_START)
        cleaned.append(density_rule)
        cleaned.append(DENSITY_END)
    write_text(css_path, "\n".join(cleaned) + "\n")


def detect_font() -> str:
    import shutil
    import subprocess

    if shutil.which("fc-match"):
        try:
            family = subprocess.check_output(
                ["fc-match", "-f", "%{family}", "Ubuntu"],
                text=True,
                stderr=subprocess.DEVNULL,
                timeout=5,
            )
            if "Ubuntu" in family:
                return "Ubuntu 10"
        except Exception:  # noqa: BLE001
            pass
    return "Noto Sans 10"


def sync_gsettings_button_layout(target_layout: str, state_dir: Path | None) -> None:
    """Keep GNOME/GTK gsettings button-layout aligned with gtk-decoration-layout (no duplicate left+right buttons)."""
    import os
    import shutil
    import subprocess

    if os.environ.get("UNITY_AMBIANCE_SANDBOX") == "1":
        return
    gsettings = shutil.which("gsettings")
    if not gsettings:
        return
    try:
        cur = subprocess.check_output(
            [gsettings, "get", "org.gnome.desktop.wm.preferences", "button-layout"],
            text=True,
            stderr=subprocess.DEVNULL,
            timeout=3,
        ).strip().strip("'")
    except Exception:
        return
    if state_dir is not None:
        prev_file = state_dir / "gsettings-button-layout.prev"
        if not prev_file.exists():
            state_dir.mkdir(parents=True, exist_ok=True)
            prev_file.write_text(cur + "\n", encoding="utf-8")
    if cur != target_layout:
        try:
            subprocess.run(
                [gsettings, "set", "org.gnome.desktop.wm.preferences", "button-layout", target_layout],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=3,
                check=False,
            )
        except Exception:
            pass


def restore_gsettings_button_layout(state_dir: Path | None) -> None:
    import os
    import shutil
    import subprocess

    if os.environ.get("UNITY_AMBIANCE_SANDBOX") == "1" or state_dir is None:
        return
    prev_file = state_dir / "gsettings-button-layout.prev"
    if not prev_file.is_file():
        return
    gsettings = shutil.which("gsettings")
    if not gsettings:
        return
    old_val = prev_file.read_text(encoding="utf-8").strip()
    try:
        if old_val:
            subprocess.run(
                [gsettings, "set", "org.gnome.desktop.wm.preferences", "button-layout", old_val],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=3,
                check=False,
            )
    except Exception:
        pass
    prev_file.unlink(missing_ok=True)


def cmd_configure(args: argparse.Namespace) -> None:
    config_dir = Path(args.config_dir).expanduser()
    preset_dir = Path(args.preset_dir).expanduser()
    font = "" if args.keep_font else (args.font or detect_font())
    prefer_dark = "true" if args.variant == "dark" else "false"
    neutral_css = (preset_dir / "neutral-buttons.css") if args.neutral_buttons else None
    density3 = GTK_MENU_DENSITY_CSS["gtk3"].get(args.menu_density, "") if args.menu_density else ""
    density4 = GTK_MENU_DENSITY_CSS["gtk4"].get(args.menu_density, "") if args.menu_density else ""
    deco_layout = args.decoration_layout or "close,minimize,maximize:"
    gtk3 = config_dir / "gtk-3.0"
    gtk4 = config_dir / "gtk-4.0"

    settings3 = gtk3 / "settings.ini"
    set_key_preserving(settings3, "Settings", "gtk-application-prefer-dark-theme", prefer_dark)
    set_key_preserving(settings3, "Settings", "gtk-decoration-layout", deco_layout)
    if args.gtk_theme:
        set_key_preserving(settings3, "Settings", "gtk-theme-name", args.gtk_theme)
    if font:
        set_key_preserving(settings3, "Settings", "gtk-font-name", font)
    if args.icon_theme:
        set_key_preserving(settings3, "Settings", "gtk-icon-theme-name", args.icon_theme)
    if args.cursor_theme:
        set_key_preserving(settings3, "Settings", "gtk-cursor-theme-name", args.cursor_theme)
    if args.menu_mode == "none":
        set_key_preserving(settings3, "Settings", "gtk-shell-shows-menubar", "0")
    elif args.menu_mode in ("both", "unity-lim", "global", "lim"):
        set_key_preserving(settings3, "Settings", "gtk-shell-shows-menubar", "1")
    if not args.keep_x11_appmenu:
        changed, before, after = resolve_gtk3_conflict(settings3)
        print(f"gtk-3.0 gtk-modules: {'changed ' + before + ' -> ' + after if changed else (before or 'unchanged')}")
    set_css_import(gtk3 / "gtk.css", preset_dir / "gtk-3.0.css", neutral_css=neutral_css, density_rule=density3)

    settings4 = gtk4 / "settings.ini"
    set_key_preserving(settings4, "Settings", "gtk-application-prefer-dark-theme", prefer_dark)
    set_key_preserving(settings4, "Settings", "gtk-decoration-layout", deco_layout)
    if args.gtk_theme:
        set_key_preserving(settings4, "Settings", "gtk-theme-name", args.gtk_theme)
    if font:
        set_key_preserving(settings4, "Settings", "gtk-font-name", font)
    if args.icon_theme:
        set_key_preserving(settings4, "Settings", "gtk-icon-theme-name", args.icon_theme)
    if args.cursor_theme:
        set_key_preserving(settings4, "Settings", "gtk-cursor-theme-name", args.cursor_theme)
    set_css_import(gtk4 / "gtk.css", preset_dir / "gtk-4.0.css", neutral_css=neutral_css, density_rule=density4)
    state_dir = Path(args.state_dir).expanduser() if args.state_dir else None
    sync_gsettings_button_layout(deco_layout, state_dir)
    print(f"GTK preset applied for {args.variant}: {preset_dir}")


def remove_css_import(css_path: Path) -> bool:
    """Remove only the managed import blocks, keeping unrelated CSS."""
    if not css_path.exists():
        return False
    lines = css_path.read_text(encoding="utf-8").splitlines()
    kept: list[str] = []
    removed = False
    skip_next = False
    in_density = False
    for raw in lines:
        st = raw.strip()
        if st == DENSITY_START:
            removed = True
            in_density = True
            continue
        if in_density:
            if st == DENSITY_END:
                in_density = False
            continue
        if st in (PRESET_MARKER, NEUTRAL_MARKER):
            removed = True
            skip_next = True
            continue
        if skip_next and "@import" in raw and ("unity-ambiance" in raw or "neutral-buttons" in raw or "UnityAmbiance" in raw or "UnityBreeze" in raw):
            skip_next = False
            continue
        skip_next = False
        kept.append(raw)
    while kept and not kept[-1].strip():
        kept.pop()
    if removed:
        write_text(css_path, ("\n".join(kept) + "\n") if kept else "")
    return removed


def restore_key_if_ours(path: Path, backup: Path | None, key: str, ours: set[str]) -> bool:
    """Restore a settings.ini key from backup when it still holds our value."""
    if not path.exists():
        return False
    lines = path.read_text(encoding="utf-8").splitlines()
    for sec, start, end in split_sections(lines):
        if sec != "Settings":
            continue
        current = None
        for i in range(start, end):
            stripped = lines[i].strip()
            if "=" in stripped and stripped.split("=", 1)[0].strip() == key:
                current = stripped.split("=", 1)[1].strip()
                break
        if current is None:
            return False
        matched = current in ours if isinstance(ours, set) else bool(ours(current))
        if not matched:
            return False
        old = None
        if backup and backup.exists():
            blines = backup.read_text(encoding="utf-8").splitlines()
            for bsec, bstart, bend in split_sections(blines):
                if bsec != "Settings":
                    continue
                for i in range(bstart, bend):
                    stripped = blines[i].strip()
                    if "=" in stripped and stripped.split("=", 1)[0].strip() == key:
                        old = stripped.split("=", 1)[1].strip()
                        break
                break
        if old is not None:
            set_key_preserving(path, "Settings", key, old)
        else:
            unset_key_preserving(path, "Settings", key)
        return True
    return False


def cmd_unconfigure(args: argparse.Namespace) -> None:
    config_dir = Path(args.config_dir).expanduser()
    gtk3 = config_dir / "gtk-3.0"
    gtk4 = config_dir / "gtk-4.0"
    b3 = Path(args.backup_gtk3).expanduser() if args.backup_gtk3 else None
    b4 = Path(args.backup_gtk4).expanduser() if args.backup_gtk4 else None

    remove_css_import(gtk3 / "gtk.css")
    remove_css_import(gtk4 / "gtk.css")

    for settings, backup in ((gtk3 / "settings.ini", b3), (gtk4 / "settings.ini", b4)):
        if not settings.exists():
            continue
        slines = settings.read_text(encoding="utf-8").splitlines()
        current_mods = None
        for sec, start, end in split_sections(slines):
            if sec != "Settings":
                continue
            for i in range(start, end):
                stripped = slines[i].strip()
                if "=" in stripped and stripped.split("=", 1)[0].strip() == "gtk-modules":
                    current_mods = stripped.split("=", 1)[1].strip()
                    break
            break
        if backup and backup.exists():
            blines = backup.read_text(encoding="utf-8").splitlines()
            old_mods = None
            for sec, start, end in split_sections(blines):
                if sec != "Settings":
                    continue
                for i in range(start, end):
                    stripped = blines[i].strip()
                    if "=" in stripped and stripped.split("=", 1)[0].strip() == "gtk-modules":
                        old_mods = stripped.split("=", 1)[1].strip()
                        break
                break
            if old_mods is not None:
                old_filtered = ":".join(m for m in old_mods.split(":") if m and m not in CONFLICT_MODULES)
                if old_filtered == (current_mods or ""):
                    set_key_preserving(settings, "Settings", "gtk-modules", old_mods)
        restore_key_if_ours(
            settings,
            backup,
            "gtk-decoration-layout",
            {
                "close,minimize,maximize:",
                "close,maximize,minimize:",
                ":minimize,maximize,close",
                ":maximize,minimize,close",
            },
        )
        restore_key_if_ours(
            settings,
            backup,
            "gtk-font-name",
            lambda v: v.startswith("Ubuntu ") or v.startswith("Noto Sans "),
        )
        restore_key_if_ours(settings, backup, "gtk-application-prefer-dark-theme", {"true", "false"})
        restore_key_if_ours(settings, backup, "gtk-theme-name", {"Breeze", "Breeze-Dark"})
        restore_key_if_ours(settings, backup, "gtk-icon-theme-name", {"UnityAmbiance", "UnityAmbiance-Dark", "Yaru", "Yaru-dark", "breeze", "breeze-dark"})
        restore_key_if_ours(settings, backup, "gtk-cursor-theme-name", {"Yaru", "breeze_cursors"})
        restore_key_if_ours(settings, backup, "gtk-shell-shows-menubar", {"0", "1"})
    state_dir = Path(args.state_dir).expanduser() if getattr(args, "state_dir", "") else None
    restore_gsettings_button_layout(state_dir)
    print("GTK customisation removed")


def cmd_modules(args: argparse.Namespace) -> None:
    path = Path(args.settings)
    if not path.exists():
        print("")
        return
    lines = path.read_text(encoding="utf-8").splitlines()
    for sec, start, end in split_sections(lines):
        if sec != "Settings":
            continue
        for i in range(start, end):
            line = lines[i].strip()
            if line.startswith("gtk-modules="):
                print(line.split("=", 1)[1])
                return
    print("")


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p_cfg = sub.add_parser("configure")
    p_cfg.add_argument("--config-dir", required=True)
    p_cfg.add_argument("--variant", choices=["light", "light-classic", "dark", "cream"], required=True)
    p_cfg.add_argument("--preset-dir", required=True)
    p_cfg.add_argument("--state-dir", default="")
    p_cfg.add_argument("--decoration-layout", default="close,minimize,maximize:")
    p_cfg.add_argument("--font", default="")
    p_cfg.add_argument("--keep-font", action="store_true")
    p_cfg.add_argument("--menu-density", default="", choices=["", "compact", "comfortable", "spacious"])
    p_cfg.add_argument("--icon-theme", default="")
    p_cfg.add_argument("--cursor-theme", default="")
    p_cfg.add_argument("--gtk-theme", default="")
    p_cfg.add_argument("--menu-mode", default="", choices=["", "both", "unity-lim", "global", "lim", "none"])
    p_cfg.add_argument("--neutral-buttons", action="store_true")
    p_cfg.add_argument("--keep-x11-appmenu", action="store_true")
    p_cfg.set_defaults(func=cmd_configure)

    p_mod = sub.add_parser("modules")
    p_mod.add_argument("settings")
    p_mod.set_defaults(func=cmd_modules)

    p_un = sub.add_parser("unconfigure")
    p_un.add_argument("--config-dir", required=True)
    p_un.add_argument("--state-dir", default="")
    p_un.add_argument("--backup-gtk3", default="")
    p_un.add_argument("--backup-gtk4", default="")
    p_un.set_defaults(func=cmd_unconfigure)

    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
