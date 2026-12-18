#!/usr/bin/env python3
"""Synchronise existing top-panel Unity applets in plasma-org.kde.plasma.desktop-appletsrc.

Handles:
1. ``com.github.antroids.application-title-bar``: configures Unity 7 maximized
   button order (``Close, Minimize, Maximize``), crisp unblurred Aurorae SVG
   buttons (``UnityAmbiance[-Modern][-Neutral]``), and clean Ubuntu Unity
   titlebar metrics matching ``configs/application-title-bar.cfg``.
2. ``org.kde.plasma.appmenu`` and ``org.ambiance.unity.globalmenu``: ensures
   horizontal Ubuntu-style Global Menu bar (``compactView=false``) when present
   on a panel, and when a Unity visibility mode (``maximized``, ``hover``,
   ``maximized-hover``) or ``--use-unity-globalmenu`` is requested, upgrades an
   existing ``org.kde.plasma.appmenu`` slot to ``org.ambiance.unity.globalmenu``
   and writes ``visibilityMode``.

All previous values (including original plugin IDs) are recorded in
``--state-file`` so ``unconfigure`` restores the user's exact pre-install
applet settings.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

SECTION_RE = re.compile(r"^\[(.+)\]\s*$")
APPLET_HDR_RE = re.compile(r"^Containments\]\[\d+\]\[Applets\]\[\d+$")

GLOBAL_MENU_VISIBILITY_MAP: dict[str, str] = {
    "always": "0",
    "maximized": "1",
    "hover": "2",
    "maximized-hover": "3",
}

UNITY_TITLEBAR_DEFAULTS: dict[str, str] = {
    "overrideElementsMaximized": "true",
    "widgetElements": "windowTitle,spacer",
    "widgetElementsMaximized": "windowCloseButton,windowMinimizeButton,windowMaximizeButton,windowTitle",
    "widgetButtonsIconsTheme": "2",
    "widgetButtonsMargins": "0",
    "widgetMargins": "1",
    "widgetSpacing": "0",
    "windowTitleSource": "2",
    "windowTitleSourceMaximized": "2",
    "windowTitleFontBold": "true",
    "windowTitleFontSize": "11",
    "windowTitleMarginsLeft": "10",
    "windowTitleMarginsRight": "10",
    "windowTitleUndefined": "Plasma",
    "windowTitleDragEnabled": "true",
    "windowTitleDragOnlyMaximized": "true",
}


def parse_sections(lines: list[str]) -> tuple[list[str], dict[str, list[str]]]:
    sec_order: list[str] = []
    sec_map: dict[str, list[str]] = {"": []}
    cur = ""
    for ln in lines:
        m = SECTION_RE.match(ln.strip())
        if m:
            cur = m.group(1)
            if cur not in sec_map:
                sec_order.append(cur)
                sec_map[cur] = []
        else:
            sec_map[cur].append(ln)
    return sec_order, sec_map


def serialize_sections(sec_order: list[str], sec_map: dict[str, list[str]]) -> str:
    out_chunks: list[str] = []
    if sec_map[""]:
        out_chunks.extend(sec_map[""])
    for s in sec_order:
        out_chunks.append(f"[{s}]")
        out_chunks.extend(sec_map[s])
    return "\n".join(out_chunks).rstrip() + "\n"


def apply_section_updates(
    sec_order: list[str],
    sec_map: dict[str, list[str]],
    section: str,
    updates: dict[str, str],
    saved_before: dict[str, dict[str, str | None]],
) -> bool:
    if section not in sec_map:
        sec_order.append(section)
        sec_map[section] = []

    kv: dict[str, str] = {}
    for ln in sec_map[section]:
        if "=" in ln and not ln.lstrip().startswith(("#", ";")):
            k, v = ln.split("=", 1)
            kv[k.strip()] = v.strip()

    if section not in saved_before:
        saved_before[section] = {k: kv.get(k) for k in updates}
    else:
        for k in updates:
            saved_before[section].setdefault(k, kv.get(k))

    changed = False
    body = [ln for ln in sec_map[section] if ln.strip() != ""]
    seen_keys: set[str] = set()
    new_body: list[str] = []
    for ln in body:
        if "=" in ln and not ln.lstrip().startswith(("#", ";")):
            k, _ = ln.split("=", 1)
            ks = k.strip()
            if ks in updates:
                new_ln = f"{ks}={updates[ks]}"
                if new_ln != ln:
                    changed = True
                new_body.append(new_ln)
                seen_keys.add(ks)
                continue
        new_body.append(ln)
    for ks, val in updates.items():
        if ks not in seen_keys:
            new_body.append(f"{ks}={val}")
            changed = True
    new_body.append("")
    sec_map[section] = new_body
    return changed


def configure(
    appletsrc: Path,
    state_file: Path,
    aurorae_theme: str,
    *,
    apply_full_preset: bool = False,
    global_menu_visibility: str = "",
    use_unity_globalmenu: bool = False,
) -> bool:
    if not appletsrc.is_file():
        return False
    lines = appletsrc.read_text(encoding="utf-8").splitlines()

    cur_sec = ""
    titlebar_prefixes: list[str] = []
    appmenu_prefixes: list[str] = []
    unity_globalmenu_prefixes: list[str] = []
    for ln in lines:
        m = SECTION_RE.match(ln.strip())
        if m:
            cur_sec = m.group(1)
            continue
        if APPLET_HDR_RE.match(cur_sec):
            stripped = ln.strip()
            if stripped == "plugin=com.github.antroids.application-title-bar":
                titlebar_prefixes.append(cur_sec)
            elif stripped == "plugin=org.kde.plasma.appmenu":
                appmenu_prefixes.append(cur_sec)
            elif stripped == "plugin=org.ambiance.unity.globalmenu":
                unity_globalmenu_prefixes.append(cur_sec)

    if not titlebar_prefixes and not appmenu_prefixes and not unity_globalmenu_prefixes:
        return False

    sec_order, sec_map = parse_sections(lines)

    saved_before: dict[str, dict[str, str | None]] = {}
    if state_file.is_file():
        try:
            saved_before = json.loads(state_file.read_text(encoding="utf-8"))
        except Exception:
            saved_before = {}

    changed = False
    for prefix in titlebar_prefixes:
        app_sec = f"{prefix}][Configuration][Appearance"
        kv: dict[str, str] = {}
        for ln in sec_map.get(app_sec, []):
            if "=" in ln and not ln.lstrip().startswith(("#", ";")):
                k, v = ln.split("=", 1)
                kv[k.strip()] = v.strip()

        if apply_full_preset:
            updates = dict(UNITY_TITLEBAR_DEFAULTS)
            updates["widgetButtonsAuroraeTheme"] = aurorae_theme
        else:
            updates = {
                "widgetButtonsIconsTheme": "2",
                "widgetButtonsAuroraeTheme": aurorae_theme,
                "widgetButtonsMargins": kv.get("widgetButtonsMargins", "0"),
            }
            for list_key in ("widgetElementsMaximized", "widgetElements"):
                val = kv.get(list_key, "")
                if "windowCloseButton,windowMaximizeButton,windowMinimizeButton" in val:
                    updates[list_key] = val.replace(
                        "windowCloseButton,windowMaximizeButton,windowMinimizeButton",
                        "windowCloseButton,windowMinimizeButton,windowMaximizeButton",
                    )

        if apply_section_updates(sec_order, sec_map, app_sec, updates, saved_before):
            changed = True

    vis_code = GLOBAL_MENU_VISIBILITY_MAP.get(global_menu_visibility, "")
    should_upgrade_appmenu = use_unity_globalmenu or (vis_code in ("1", "2", "3"))

    for prefix in appmenu_prefixes:
        if should_upgrade_appmenu:
            if apply_section_updates(
                sec_order,
                sec_map,
                prefix,
                {"plugin": "org.ambiance.unity.globalmenu"},
                saved_before,
            ):
                changed = True
            unity_globalmenu_prefixes.append(prefix)
        else:
            app_sec = f"{prefix}][Configuration][Appearance"
            if apply_section_updates(sec_order, sec_map, app_sec, {"compactView": "false"}, saved_before):
                changed = True

    for prefix in unity_globalmenu_prefixes:
        app_sec = f"{prefix}][Configuration][Appearance"
        gm_updates: dict[str, str] = {"compactView": "false"}
        if vis_code:
            gm_updates["visibilityMode"] = vis_code
        if apply_section_updates(sec_order, sec_map, app_sec, gm_updates, saved_before):
            changed = True

    if changed:
        state_file.parent.mkdir(parents=True, exist_ok=True)
        state_file.write_text(json.dumps(saved_before, indent=2) + "\n", encoding="utf-8")
        appletsrc.write_text(serialize_sections(sec_order, sec_map), encoding="utf-8")
    return changed


def unconfigure(appletsrc: Path, state_file: Path) -> bool:
    if not state_file.is_file() or not appletsrc.is_file():
        return False
    saved = json.loads(state_file.read_text(encoding="utf-8"))
    lines = appletsrc.read_text(encoding="utf-8").splitlines()
    sec_order, sec_map = parse_sections(lines)

    for app_sec, prev_kv in saved.items():
        if app_sec not in sec_map:
            continue
        new_body: list[str] = []
        handled: set[str] = set()
        for ln in sec_map[app_sec]:
            if ln.strip() == "":
                continue
            if "=" in ln and not ln.lstrip().startswith(("#", ";")):
                ks = ln.split("=", 1)[0].strip()
                if ks in prev_kv:
                    handled.add(ks)
                    if prev_kv[ks] is not None:
                        new_body.append(f"{ks}={prev_kv[ks]}")
                    continue
            new_body.append(ln)
        for ks, old_v in prev_kv.items():
            if ks not in handled and old_v is not None:
                new_body.append(f"{ks}={old_v}")
        new_body.append("")
        sec_map[app_sec] = new_body

    appletsrc.write_text(serialize_sections(sec_order, sec_map), encoding="utf-8")
    state_file.unlink(missing_ok=True)
    return True


def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p_cfg = sub.add_parser("configure")
    p_cfg.add_argument("--appletsrc", type=Path, required=True)
    p_cfg.add_argument("--state-file", type=Path, required=True)
    p_cfg.add_argument("--aurorae-theme", default="UnityAmbiance-Modern")
    p_cfg.add_argument("--full-preset", action="store_true", help="Apply full Unity Application Title Bar preset (matching configs/application-title-bar.cfg)")
    p_cfg.add_argument(
        "--global-menu-visibility",
        choices=("", "always", "maximized", "hover", "maximized-hover"),
        default="",
        help="Visibility mode for Unity Global Menu (maximized/hover/maximized-hover auto-upgrade org.kde.plasma.appmenu)",
    )
    p_cfg.add_argument(
        "--use-unity-globalmenu",
        action="store_true",
        help="Upgrade existing org.kde.plasma.appmenu slots to org.ambiance.unity.globalmenu",
    )
    p_unc = sub.add_parser("unconfigure")
    p_unc.add_argument("--appletsrc", type=Path, required=True)
    p_unc.add_argument("--state-file", type=Path, required=True)
    args = ap.parse_args()
    if args.cmd == "configure":
        configure(
            args.appletsrc,
            args.state_file,
            args.aurorae_theme,
            apply_full_preset=args.full_preset,
            global_menu_visibility=args.global_menu_visibility,
            use_unity_globalmenu=args.use_unity_globalmenu,
        )
    else:
        unconfigure(args.appletsrc, args.state_file)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
