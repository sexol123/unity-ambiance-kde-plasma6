#!/usr/bin/env python3
"""Optional, reversible Unity Ambiance browser titlebar/CSD integration
for Firefox (and Gecko forks) and Chromium-based browsers.

SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import argparse
import configparser
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

START_MARK_JS = "// >>> unity-ambiance-browser-start"
END_MARK_JS = "// <<< unity-ambiance-browser-end"
START_MARK_CSS = "/* >>> unity-ambiance-browser-start */"
END_MARK_CSS = "/* <<< unity-ambiance-browser-end */"


def xdg_data_home() -> Path:
    return Path(os.environ.get("XDG_DATA_HOME") or (Path.home() / ".local/share"))


def xdg_config_home() -> Path:
    return Path(os.environ.get("XDG_CONFIG_HOME") or (Path.home() / ".config"))


def state_path() -> Path:
    return xdg_data_home() / "unity-ambiance" / "browser-state.json"


def load_state() -> dict[str, Any]:
    path = state_path()
    if path.is_file():
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return data
        except Exception:
            pass
    return {"version": 1, "firefoxMode": "keep", "chromiumMode": "keep", "firefox": {}, "chromium": {}}


def save_state(state: dict[str, Any], dry_run: bool) -> None:
    if dry_run:
        return
    path = state_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(state, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def remove_state_if_empty(state: dict[str, Any], dry_run: bool) -> None:
    if state.get("firefox") or state.get("chromium"):
        save_state(state, dry_run)
        return
    if not dry_run:
        try:
            state_path().unlink(missing_ok=True)
        except OSError:
            pass


# ---------------------------------------------------------------------------
# Firefox / Gecko profile discovery & configuration
# ---------------------------------------------------------------------------

def firefox_roots() -> list[tuple[str, Path]]:
    home = Path.home()
    cfg = xdg_config_home()
    return [
        ("Firefox", cfg / "mozilla" / "firefox"),
        ("Firefox", home / ".mozilla" / "firefox"),
        ("Firefox (Flatpak)", home / ".var/app/org.mozilla.firefox/config/mozilla/firefox"),
        ("Firefox (Flatpak)", home / ".var/app/org.mozilla.firefox/.mozilla/firefox"),
        ("Firefox (Snap)", home / "snap/firefox/common/.config/mozilla/firefox"),
        ("Firefox (Snap)", home / "snap/firefox/common/.mozilla/firefox"),
        ("LibreWolf", cfg / "librewolf"),
        ("LibreWolf", home / ".librewolf"),
        ("LibreWolf (Flatpak)", home / ".var/app/io.gitlab.librewolf-community/config/librewolf"),
        ("LibreWolf (Flatpak)", home / ".var/app/io.gitlab.librewolf-community/.librewolf"),
        ("Floorp", cfg / "floorp"),
        ("Floorp", home / ".floorp"),
        ("Waterfox", cfg / "waterfox"),
        ("Waterfox", home / ".waterfox"),
        ("Zen Browser", cfg / "zen"),
        ("Zen Browser", home / ".zen"),
    ]


def discover_firefox_profiles() -> list[dict[str, Any]]:
    profiles: list[dict[str, Any]] = []
    seen: set[Path] = set()
    for app_name, root in firefox_roots():
        if not root.is_dir():
            continue
        ini_path = root / "profiles.ini"
        found_in_root: list[Path] = []
        if ini_path.is_file():
            cp = configparser.ConfigParser(interpolation=None)
            try:
                cp.read(ini_path, encoding="utf-8")
                for sec in cp.sections():
                    if not sec.startswith("Profile"):
                        continue
                    rel_path = cp.get(sec, "Path", fallback="").strip()
                    if not rel_path:
                        continue
                    is_rel = cp.get(sec, "IsRelative", fallback="1").strip() == "1"
                    pdir = (root / rel_path) if is_rel else Path(rel_path)
                    if pdir.is_dir():
                        found_in_root.append(pdir)
            except Exception:
                pass
        if not found_in_root:
            # Fallback: scan direct subdirectories containing prefs.js
            for child in sorted(root.iterdir()):
                if child.is_dir() and (child / "prefs.js").is_file():
                    found_in_root.append(child)
        for pdir in found_in_root:
            resolved = pdir.resolve()
            if resolved in seen:
                continue
            seen.add(resolved)
            profiles.append({
                "app": app_name,
                "path": str(pdir),
                "name": pdir.name,
            })
    return profiles


def strip_marked_block(text: str, start_mark: str, end_mark: str) -> str:
    pattern = re.compile(
        r"\n?" + re.escape(start_mark) + r".*?" + re.escape(end_mark) + r"\n?",
        re.DOTALL,
    )
    cleaned = pattern.sub("\n", text)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned).strip("\n")
    return (cleaned + "\n") if cleaned else ""


def upsert_marked_block(text: str, start_mark: str, end_mark: str, body: str) -> str:
    base = strip_marked_block(text, start_mark, end_mark)
    block = f"{start_mark}\n{body.rstrip()}\n{end_mark}\n"
    if not base:
        return block
    return base.rstrip("\n") + "\n\n" + block


def read_ff_pref(prefs_js: Path, key: str) -> str | None:
    if not prefs_js.is_file():
        return None
    text = prefs_js.read_text(encoding="utf-8", errors="replace")
    m = re.search(rf'user_pref\("{re.escape(key)}",\s*([^)]+)\);', text)
    return m.group(1).strip() if m else None


def restore_ff_pref(prefs_js: Path, key: str, orig_val: str | None, dry_run: bool) -> None:
    if not prefs_js.is_file():
        return
    text = prefs_js.read_text(encoding="utf-8", errors="replace")
    line_re = re.compile(rf'^user_pref\("{re.escape(key)}",\s*[^)]+\);\s*\n?', re.MULTILINE)
    if orig_val is None:
        new_text = line_re.sub("", text)
    else:
        replacement = f'user_pref("{key}", {orig_val});\n'
        if line_re.search(text):
            new_text = line_re.sub(replacement, text, count=1)
        else:
            new_text = text.rstrip("\n") + "\n" + replacement
    if new_text != text and not dry_run:
        prefs_js.write_text(new_text, encoding="utf-8")


def apply_firefox(mode: str, state: dict[str, Any], dry_run: bool) -> list[str]:
    messages: list[str] = []
    profiles = discover_firefox_profiles()
    ff_state: dict[str, Any] = state.setdefault("firefox", {})

    if mode == "restore":
        all_paths = sorted({p["path"] for p in profiles} | set(ff_state.keys()))
        if not all_paths:
            messages.append("Firefox: no configured profiles to restore.")
            state["firefoxMode"] = "keep"
            return messages
        for pstr in all_paths:
            pdir = Path(pstr)
            rec = ff_state.get(pstr, {})
            user_js = pdir / "user.js"
            user_chrome = pdir / "chrome" / "userChrome.css"
            if user_js.is_file():
                old = user_js.read_text(encoding="utf-8", errors="replace")
                new = strip_marked_block(old, START_MARK_JS, END_MARK_JS)
                if new != old:
                    if not dry_run:
                        if not new.strip() and rec.get("createdUserJs"):
                            user_js.unlink(missing_ok=True)
                        else:
                            user_js.write_text(new, encoding="utf-8")
                    messages.append(f"Firefox restore: cleaned {user_js}")
            if user_chrome.is_file():
                old = user_chrome.read_text(encoding="utf-8", errors="replace")
                new = strip_marked_block(old, START_MARK_CSS, END_MARK_CSS)
                if new != old:
                    if not dry_run:
                        if not new.strip() and rec.get("createdUserChrome"):
                            user_chrome.unlink(missing_ok=True)
                        else:
                            user_chrome.write_text(new, encoding="utf-8")
                    messages.append(f"Firefox restore: cleaned {user_chrome}")
            # Restore prefs.js overrides we previously tracked
            prefs_js = pdir / "prefs.js"
            orig_prefs = rec.get("origPrefs", {})
            for key in ("browser.tabs.inTitlebar", "toolkit.legacyUserProfileCustomizations.stylesheets"):
                if key in orig_prefs:
                    restore_ff_pref(prefs_js, key, orig_prefs[key], dry_run)
            ff_state.pop(pstr, None)
        state["firefoxMode"] = "keep"
        return messages

    if not profiles:
        messages.append("Firefox: no profiles found (skipped).")
        state["firefoxMode"] = mode
        return messages

    css_body = (
        "/* Unity Ambiance Firefox integration: crisp circular buttons + clean maximized/fullscreen */\n"
        ":root[sizemode=\"maximized\"] .titlebar-buttonbox-container,\n"
        ":root[sizemode=\"fullscreen\"] .titlebar-buttonbox-container {\n"
        "  display: none !important;\n"
        "}\n"
        ".titlebar-button {\n"
        "  min-width: 18px !important;\n"
        "  min-height: 18px !important;\n"
        "  width: 18px !important;\n"
        "  height: 18px !important;\n"
        "  padding: 0 !important;\n"
        "  margin: 0 3px !important;\n"
        "  border-radius: 9999px !important;\n"
        "  background-color: rgba(255, 255, 255, 0.12) !important;\n"
        "  color: #F4F3F1 !important;\n"
        "}\n"
        ".titlebar-button:hover {\n"
        "  background-color: rgba(255, 255, 255, 0.22) !important;\n"
        "  color: #FFFFFF !important;\n"
        "}\n"
        ".titlebar-close {\n"
        "  background-color: #E95420 !important;\n"
        "  color: #FFFFFF !important;\n"
        "}\n"
        ".titlebar-close:hover {\n"
        "  background-color: #F07746 !important;\n"
        "}\n"
        ".titlebar-close:-moz-window-inactive {\n"
        "  background-color: rgba(255, 255, 255, 0.08) !important;\n"
        "  color: #BEB9B2 !important;\n"
        "}"
    )

    for prof in profiles:
        pdir = Path(prof["path"])
        pstr = prof["path"]
        rec = ff_state.setdefault(pstr, {})
        prefs_js = pdir / "prefs.js"
        orig_prefs = rec.setdefault("origPrefs", {})
        for key in ("browser.tabs.inTitlebar", "toolkit.legacyUserProfileCustomizations.stylesheets"):
            if key not in orig_prefs:
                orig_prefs[key] = read_ff_pref(prefs_js, key)

        user_js = pdir / "user.js"
        user_chrome = pdir / "chrome" / "userChrome.css"

        if mode == "ssd":
            js_body = 'user_pref("browser.tabs.inTitlebar", 0);'
            old_js = user_js.read_text(encoding="utf-8", errors="replace") if user_js.is_file() else ""
            if not user_js.exists():
                rec.setdefault("createdUserJs", True)
            new_js = upsert_marked_block(old_js, START_MARK_JS, END_MARK_JS, js_body)
            if not dry_run:
                user_js.write_text(new_js, encoding="utf-8")
            # Remove any previously added csd-hide-max userChrome block
            if user_chrome.is_file():
                old_css = user_chrome.read_text(encoding="utf-8", errors="replace")
                new_css = strip_marked_block(old_css, START_MARK_CSS, END_MARK_CSS)
                if new_css != old_css and not dry_run:
                    if not new_css.strip() and rec.get("createdUserChrome"):
                        user_chrome.unlink(missing_ok=True)
                    else:
                        user_chrome.write_text(new_css, encoding="utf-8")
            messages.append(f"{prof['app']} ({prof['name']}): enabled native Unity titlebar (browser.tabs.inTitlebar=0)")
        elif mode == "csd-hide-max":
            js_body = (
                'user_pref("browser.tabs.inTitlebar", 1);\n'
                'user_pref("toolkit.legacyUserProfileCustomizations.stylesheets", true);'
            )
            old_js = user_js.read_text(encoding="utf-8", errors="replace") if user_js.is_file() else ""
            if not user_js.exists():
                rec.setdefault("createdUserJs", True)
            new_js = upsert_marked_block(old_js, START_MARK_JS, END_MARK_JS, js_body)
            if not dry_run:
                user_js.write_text(new_js, encoding="utf-8")

            old_css = user_chrome.read_text(encoding="utf-8", errors="replace") if user_chrome.is_file() else ""
            if not user_chrome.exists():
                rec.setdefault("createdUserChrome", True)
            new_css = upsert_marked_block(old_css, START_MARK_CSS, END_MARK_CSS, css_body)
            if not dry_run:
                user_chrome.parent.mkdir(parents=True, exist_ok=True)
                user_chrome.write_text(new_css, encoding="utf-8")
            messages.append(
                f"{prof['app']} ({prof['name']}): compact CSD floating + hidden buttons when maximized/fullscreen (userChrome.css)"
            )

    state["firefoxMode"] = mode
    return messages


# ---------------------------------------------------------------------------
# Chromium-family profile discovery & configuration
# ---------------------------------------------------------------------------

def chromium_roots() -> list[tuple[str, Path, bool]]:
    """Returns (display_name, config_root, is_vivaldi)."""
    cfg = xdg_config_home()
    home = Path.home()
    return [
        ("Chromium", cfg / "chromium", False),
        ("Google Chrome", cfg / "google-chrome", False),
        ("Google Chrome Beta", cfg / "google-chrome-beta", False),
        ("Google Chrome Unstable", cfg / "google-chrome-unstable", False),
        ("Brave", cfg / "BraveSoftware" / "Brave-Browser", False),
        ("Vivaldi", cfg / "vivaldi", True),
        ("Microsoft Edge", cfg / "microsoft-edge", False),
        ("Opera", cfg / "opera", False),
        ("Chromium (Flatpak)", home / ".var/app/org.chromium.Chromium/config/chromium", False),
        ("Google Chrome (Flatpak)", home / ".var/app/com.google.Chrome/config/google-chrome", False),
        ("Brave (Flatpak)", home / ".var/app/com.brave.Browser/config/BraveSoftware/Brave-Browser", False),
        ("Vivaldi (Flatpak)", home / ".var/app/com.vivaldi.Vivaldi/config/vivaldi", True),
        ("Microsoft Edge (Flatpak)", home / ".var/app/com.microsoft.Edge/config/microsoft-edge", False),
        ("Chromium (Snap)", home / "snap/chromium/common/chromium", False),
    ]


def discover_chromium_profiles() -> list[dict[str, Any]]:
    profiles: list[dict[str, Any]] = []
    seen: set[Path] = set()
    for app_name, root, is_vivaldi in chromium_roots():
        if not root.is_dir():
            continue
        candidates: list[Path] = []
        default_prefs = root / "Default" / "Preferences"
        if default_prefs.is_file():
            candidates.append(default_prefs)
        for child in sorted(root.iterdir()):
            if child.is_dir() and child.name.startswith("Profile "):
                p = child / "Preferences"
                if p.is_file():
                    candidates.append(p)
        # Opera stores Preferences directly in root sometimes
        root_prefs = root / "Preferences"
        if not candidates and root_prefs.is_file():
            candidates.append(root_prefs)
        for pfile in candidates:
            resolved = pfile.resolve()
            if resolved in seen:
                continue
            seen.add(resolved)
            profiles.append({
                "app": app_name,
                "path": str(pfile),
                "profile": pfile.parent.name,
                "isVivaldi": is_vivaldi,
            })
    return profiles


def running_chromium_hint() -> list[str]:
    """Best-effort check for running Chromium-family processes (never fails)."""
    running: list[str] = []
    pgrep = shutil.which("pgrep")
    if not pgrep:
        return running
    for name in ("chromium", "chrome", "brave", "vivaldi", "msedge", "opera"):
        try:
            res = subprocess.run([pgrep, "-x", name], capture_output=True, text=True, timeout=1)
            if res.returncode == 0 and res.stdout.strip():
                running.append(name)
        except Exception:
            pass
    return running


def apply_chromium(mode: str, state: dict[str, Any], dry_run: bool) -> list[str]:
    messages: list[str] = []
    profiles = discover_chromium_profiles()
    cr_state: dict[str, Any] = state.setdefault("chromium", {})

    if mode == "restore":
        all_paths = sorted({p["path"] for p in profiles} | set(cr_state.keys()))
        if not all_paths:
            messages.append("Chromium-family: no configured profiles to restore.")
            state["chromiumMode"] = "keep"
            return messages
        for pstr in all_paths:
            pfile = Path(pstr)
            rec = cr_state.get(pstr, {})
            if pfile.is_file() and rec:
                try:
                    data = json.loads(pfile.read_text(encoding="utf-8"))
                except Exception:
                    cr_state.pop(pstr, None)
                    continue
                if "origCustomChromeFrame" in rec:
                    browser_obj = data.setdefault("browser", {})
                    orig = rec["origCustomChromeFrame"]
                    if orig is None:
                        browser_obj.pop("custom_chrome_frame", None)
                    else:
                        browser_obj["custom_chrome_frame"] = orig
                if "origVivaldiNativeWindow" in rec:
                    viv_win = data.setdefault("vivaldi", {}).setdefault("window", {})
                    orig_v = rec["origVivaldiNativeWindow"]
                    if orig_v is None:
                        viv_win.pop("use_native_window", None)
                    else:
                        viv_win["use_native_window"] = orig_v
                if not dry_run:
                    tmp = pfile.with_suffix(".unity-tmp")
                    tmp.write_text(json.dumps(data, separators=(",", ":")), encoding="utf-8")
                    os.replace(tmp, pfile)
                messages.append(f"Chromium restore: reverted {pfile}")
            cr_state.pop(pstr, None)
        state["chromiumMode"] = "keep"
        return messages

    if not profiles:
        messages.append("Chromium-family: no profiles found (skipped).")
        state["chromiumMode"] = mode
        return messages

    running = running_chromium_hint()
    if running:
        messages.append(
            f"Note: {', '.join(running)} appears to be running. Close it and re-apply if it overwrites Preferences on exit."
        )

    for prof in profiles:
        pfile = Path(prof["path"])
        pstr = prof["path"]
        try:
            data = json.loads(pfile.read_text(encoding="utf-8"))
        except Exception as exc:
            messages.append(f"Skipped unreadable {pfile}: {exc}")
            continue
        if not isinstance(data, dict):
            continue
        rec = cr_state.setdefault(pstr, {})
        browser_obj = data.setdefault("browser", {})
        if not isinstance(browser_obj, dict):
            continue
        if "origCustomChromeFrame" not in rec:
            rec["origCustomChromeFrame"] = browser_obj.get("custom_chrome_frame", None)
        browser_obj["custom_chrome_frame"] = False

        if prof.get("isVivaldi"):
            viv_win = data.setdefault("vivaldi", {}).setdefault("window", {})
            if isinstance(viv_win, dict):
                if "origVivaldiNativeWindow" not in rec:
                    rec["origVivaldiNativeWindow"] = viv_win.get("use_native_window", None)
                viv_win["use_native_window"] = True

        if not dry_run:
            tmp = pfile.with_suffix(".unity-tmp")
            tmp.write_text(json.dumps(data, separators=(",", ":")), encoding="utf-8")
            os.replace(tmp, pfile)
        messages.append(f"{prof['app']} ({prof['profile']}): enabled system Unity titlebar (custom_chrome_frame=false)")

    state["chromiumMode"] = mode
    return messages


def detect_summary() -> dict[str, Any]:
    st = load_state()
    ff = discover_firefox_profiles()
    cr = discover_chromium_profiles()
    return {
        "firefoxMode": st.get("firefoxMode", "keep"),
        "chromiumMode": st.get("chromiumMode", "keep"),
        "firefoxProfiles": ff,
        "chromiumProfiles": cr,
        "firefoxApps": sorted({p["app"] for p in ff}),
        "chromiumApps": sorted({p["app"] for p in cr}),
        "stateFile": str(state_path()),
        "hasActiveState": bool(st.get("firefox") or st.get("chromium")),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Configure optional Unity Ambiance titlebar/CSD integration for Firefox and Chromium browsers."
    )
    parser.add_argument(
        "--firefox",
        choices=("keep", "ssd", "csd-hide-max", "restore"),
        default="keep",
        help="Firefox mode: keep (untouched), ssd (native Unity titlebar), csd-hide-max (hide CSD buttons when maximized), restore",
    )
    parser.add_argument(
        "--chromium",
        choices=("keep", "ssd", "restore"),
        default="keep",
        help="Chromium/Chrome/Brave/Vivaldi/Edge/Opera mode: keep, ssd (Use system title bar), restore",
    )
    parser.add_argument("--restore-all", action="store_true", help="Revert all Unity Ambiance browser overrides")
    parser.add_argument("--detect", action="store_true", help="Print JSON summary of detected browser profiles and state")
    parser.add_argument("--dry-run", action="store_true", help="Preview changes without writing files")
    args = parser.parse_args(argv)

    if args.detect:
        print(json.dumps(detect_summary(), indent=2))
        return 0

    state = load_state()
    messages: list[str] = []

    ff_mode = "restore" if args.restore_all else args.firefox
    cr_mode = "restore" if args.restore_all else args.chromium

    if ff_mode != "keep":
        messages.extend(apply_firefox(ff_mode, state, args.dry_run))
    if cr_mode != "keep":
        messages.extend(apply_chromium(cr_mode, state, args.dry_run))

    if ff_mode != "keep" or cr_mode != "keep":
        remove_state_if_empty(state, args.dry_run)

    for line in messages:
        print(f"    {line}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
