#!/usr/bin/env python3
"""User-local GTK configuration helpers for the explicit --lim activation path.

This script only edits files inside the user's XDG config directory (or the
paths explicitly passed to it by the installer). It preserves unrelated
settings and is never called by ordinary theme installation or --apply.
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

SECTION_RE = re.compile(r"^\[(.+)\]\s*$")
CONFLICT_MODULES = {"appmenu-gtk-module", "appmenu-gtk3-module"}
WAYLAND_MODULE = "appmenu-gtk-module-wayland"
PRESET_MARKER = "/* unity-ambiance --lim GTK preset */"


def split_sections(lines: list[str]) -> list[tuple[str, int, int]]:
    """Return (section, start, end) ranges, end exclusive."""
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


def set_css_import(css_path: Path, preset_css: Path) -> None:
    lines = read_text(css_path).splitlines()
    cleaned: list[str] = []
    skip_next_import = False
    for raw in lines:
        if raw.strip() == PRESET_MARKER:
            skip_next_import = True
            continue
        if skip_next_import and "unity-ambiance" in raw and "@import" in raw:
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


def cmd_configure(args: argparse.Namespace) -> None:
    config_dir = Path(args.config_dir).expanduser()
    preset_dir = Path(args.preset_dir).expanduser()
    font = args.font or detect_font()
    gtk3 = config_dir / "gtk-3.0"
    gtk4 = config_dir / "gtk-4.0"

    settings3 = gtk3 / "settings.ini"
    set_key_preserving(settings3, "Settings", "gtk-decoration-layout", "close,minimize,maximize:")
    set_key_preserving(settings3, "Settings", "gtk-font-name", font)
    changed, before, after = resolve_gtk3_conflict(settings3)
    print(f"gtk-3.0 gtk-modules: {'changed ' + before + ' -> ' + after if changed else (before or 'unchanged')}")
    set_css_import(gtk3 / "gtk.css", preset_dir / "gtk-3.0.css")

    settings4 = gtk4 / "settings.ini"
    set_key_preserving(settings4, "Settings", "gtk-decoration-layout", "close,minimize,maximize:")
    set_key_preserving(settings4, "Settings", "gtk-font-name", font)
    set_css_import(gtk4 / "gtk.css", preset_dir / "gtk-4.0.css")
    print(f"GTK preset applied for {args.variant}: {preset_dir}")


def remove_css_import(css_path: Path) -> bool:
    """Remove only the managed --lim import block, keeping unrelated CSS."""
    if not css_path.exists():
        return False
    lines = css_path.read_text(encoding="utf-8").splitlines()
    kept: list[str] = []
    removed = False
    skip_next = False
    for raw in lines:
        if raw.strip() == PRESET_MARKER:
            removed = True
            skip_next = True
            continue
        if skip_next and "@import" in raw and "unity-ambiance" in raw:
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
            if stripped.startswith(key + "="):
                current = stripped.split("=", 1)[1].strip()
                break
        if current is None or current not in ours:
            return False
        old = None
        if backup and backup.exists():
            for bsec, bstart, bend in split_sections(backup.read_text(encoding="utf-8").splitlines()):
                if bsec != "Settings":
                    continue
                for i in range(bstart, bend):
                    stripped = backup.read_text(encoding="utf-8").splitlines()[i].strip()
                    if stripped.startswith(key + "="):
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

    # For gtk-modules, restore the backup value only if the current value is
    # exactly our conflict-free filtered result.
    for settings, backup in ((gtk3 / "settings.ini", b3), (gtk4 / "settings.ini", b4)):
        if not settings.exists():
            continue
        current_mods = None
        for sec, start, end in split_sections(settings.read_text(encoding="utf-8").splitlines()):
            if sec != "Settings":
                continue
            for i in range(start, end):
                stripped = settings.read_text(encoding="utf-8").splitlines()[i].strip()
                if stripped.startswith("gtk-modules="):
                    current_mods = stripped.split("=", 1)[1].strip()
                    break
            break
        if current_mods is not None:
            filtered = ":".join(m for m in current_mods.split(":") if m and m not in CONFLICT_MODULES)
            ours_mods = {filtered}
            if backup and backup.exists():
                old_mods = None
                for sec, start, end in split_sections(backup.read_text(encoding="utf-8").splitlines()):
                    if sec != "Settings":
                        continue
                    for i in range(start, end):
                        stripped = backup.read_text(encoding="utf-8").splitlines()[i].strip()
                        if stripped.startswith("gtk-modules="):
                            old_mods = stripped.split("=", 1)[1].strip()
                            break
                    break
                if old_mods is not None:
                    old_filtered = ":".join(m for m in old_mods.split(":") if m and m not in CONFLICT_MODULES)
                    if old_filtered == current_mods:
                        set_key_preserving(settings, "Settings", "gtk-modules", old_mods)
        restore_key_if_ours(settings, backup, "gtk-decoration-layout", {"close,minimize,maximize:"})
        restore_key_if_ours(settings, backup, "gtk-font-name", {"Ubuntu 10", "Noto Sans 10"})
    print("GTK --lim customisation removed")


def cmd_modules(args: argparse.Namespace) -> None:
    path = Path(args.settings)
    if not path.exists():
        print("")
        return
    for sec, start, end in split_sections(path.read_text(encoding="utf-8").splitlines()):
        if sec != "Settings":
            continue
        for i in range(start, end):
            line = path.read_text(encoding="utf-8").splitlines()[i].strip()
            if line.startswith("gtk-modules="):
                print(line.split("=", 1)[1])
                return
    print("")


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p_cfg = sub.add_parser("configure")
    p_cfg.add_argument("--config-dir", required=True)
    p_cfg.add_argument("--variant", choices=["light", "dark"], required=True)
    p_cfg.add_argument("--preset-dir", required=True)
    p_cfg.add_argument("--font", default="")
    p_cfg.set_defaults(func=cmd_configure)
    p_mod = sub.add_parser("modules")
    p_mod.add_argument("settings")
    p_mod.set_defaults(func=cmd_modules)
    p_un = sub.add_parser("unconfigure")
    p_un.add_argument("--config-dir", required=True)
    p_un.add_argument("--backup-gtk3", default="")
    p_un.add_argument("--backup-gtk4", default="")
    p_un.set_defaults(func=cmd_unconfigure)
    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
