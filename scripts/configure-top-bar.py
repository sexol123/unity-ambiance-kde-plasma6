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


def detect_kwin_button_order(kwinrc: Path | None) -> tuple[str, str]:
    """Return (first_btn, second_btn) for Minimize/Maximize matching KWin's ButtonsOnLeft/Right.

    Defaults to Ubuntu Unity order: Minimize ('I') before Maximize ('A').
    """
    default = ("windowMinimizeButton", "windowMaximizeButton")
    if not kwinrc or not kwinrc.is_file():
        return default
    in_sec = False
    left = ""
    right = ""
    for raw in kwinrc.read_text(encoding="utf-8", errors="replace").splitlines():
        st = raw.strip()
        if st.startswith("[") and st.endswith("]"):
            in_sec = st == "[org.kde.kdecoration2]"
            continue
        if in_sec and "=" in st and not st.startswith(("#", ";")):
            k, v = st.split("=", 1)
            ks = k.strip()
            if ks == "ButtonsOnLeft":
                left = v.strip()
            elif ks == "ButtonsOnRight":
                right = v.strip()
    for side in (left, right):
        idx_i = side.find("I")
        idx_a = side.find("A")
        if idx_i >= 0 and idx_a >= 0:
            return (
                ("windowMaximizeButton", "windowMinimizeButton")
                if idx_a < idx_i
                else ("windowMinimizeButton", "windowMaximizeButton")
            )
    return default


def detect_kwin_button_side(kwinrc: Path | None) -> str:
    """Return 'right' if KWin ButtonsOnRight holds window controls without ButtonsOnLeft, else 'left'."""
    if not kwinrc or not kwinrc.is_file():
        return "left"
    in_sec = False
    left = ""
    right = ""
    for raw in kwinrc.read_text(encoding="utf-8", errors="replace").splitlines():
        st = raw.strip()
        if st.startswith("[") and st.endswith("]"):
            in_sec = st == "[org.kde.kdecoration2]"
            continue
        if in_sec and "=" in st and not st.startswith(("#", ";")):
            k, v = st.split("=", 1)
            ks = k.strip()
            if ks == "ButtonsOnLeft":
                left = v.strip()
            elif ks == "ButtonsOnRight":
                right = v.strip()
    if any(ch in right for ch in ("X", "I", "A")) and not any(ch in left for ch in ("X", "I", "A")):
        return "right"
    return "left"


def sync_button_pair(elements_csv: str, first_btn: str, second_btn: str, btn_side: str = "auto") -> str:
    """Ensure Close/Minimize/Maximize inside a comma-separated element list match btn_side and (first_btn, second_btn)."""
    items = [x.strip() for x in elements_csv.split(",") if x.strip()]
    if btn_side in ("left", "right"):
        has_close = "windowCloseButton" in items
        has_first = first_btn in items
        has_second = second_btn in items
        if has_close or has_first or has_second:
            btn_set = {"windowCloseButton", first_btn, second_btn}
            non_btns = [x for x in items if x not in btn_set]
            ordered_btns: list[str] = []
            if btn_side == "right":
                if has_first:
                    ordered_btns.append(first_btn)
                if has_second:
                    ordered_btns.append(second_btn)
                if has_close:
                    ordered_btns.append("windowCloseButton")
                return ",".join(non_btns + ordered_btns)
            if has_close:
                ordered_btns.append("windowCloseButton")
            if has_first:
                ordered_btns.append(first_btn)
            if has_second:
                ordered_btns.append(second_btn)
            return ",".join(ordered_btns + non_btns)
    if first_btn in items and second_btn in items:
        i1 = items.index(first_btn)
        i2 = items.index(second_btn)
        if i1 > i2:
            items[i1], items[i2] = items[i2], items[i1]
    return ",".join(items)


def configure(
    appletsrc: Path,
    state_file: Path,
    aurorae_theme: str,
    *,
    apply_full_preset: bool = False,
    global_menu_visibility: str = "",
    use_unity_globalmenu: bool = False,
    kwinrc: Path | None = None,
    buttons_theme: str = "aurorae",
    dash_icon: str = "",
    workspace_tile_style: str = "",
    button_position: str = "auto",
) -> bool:
    if not appletsrc.is_file():
        return False
    lines = appletsrc.read_text(encoding="utf-8").splitlines()

    cur_sec = ""
    titlebar_prefixes: list[str] = []
    appmenu_prefixes: list[str] = []
    unity_globalmenu_prefixes: list[str] = []
    dash_prefixes: list[str] = []
    workspace_prefixes: list[str] = []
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
            elif stripped == "plugin=org.kde.plasma.kickerdash":
                dash_prefixes.append(cur_sec)
            elif stripped == "plugin=org.ambiance.unity.workspaceswitcher":
                workspace_prefixes.append(cur_sec)

    if (
        not titlebar_prefixes
        and not appmenu_prefixes
        and not unity_globalmenu_prefixes
        and not (dash_icon and dash_prefixes)
        and not (workspace_tile_style != "" and workspace_prefixes)
    ):
        return False

    sec_order, sec_map = parse_sections(lines)

    saved_before: dict[str, dict[str, str | None]] = {}
    if state_file.is_file():
        try:
            saved_before = json.loads(state_file.read_text(encoding="utf-8"))
        except Exception:
            saved_before = {}

    first_btn, second_btn = detect_kwin_button_order(kwinrc)
    btn_side = detect_kwin_button_side(kwinrc) if button_position == "auto" else button_position
    if btn_side == "right":
        synced_max_default = f"windowTitle,{first_btn},{second_btn},windowCloseButton"
    else:
        synced_max_default = f"windowCloseButton,{first_btn},{second_btn},windowTitle"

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
            updates["widgetElementsMaximized"] = synced_max_default
            if buttons_theme == "breeze":
                updates["widgetButtonsIconsTheme"] = "1"
                updates["widgetButtonsAuroraeTheme"] = ""
            else:
                updates["widgetButtonsIconsTheme"] = "2"
                updates["widgetButtonsAuroraeTheme"] = aurorae_theme
        else:
            if buttons_theme == "breeze":
                updates = {
                    "widgetButtonsIconsTheme": "1",
                    "widgetButtonsAuroraeTheme": "",
                    "widgetButtonsMargins": kv.get("widgetButtonsMargins", "0"),
                }
            else:
                updates = {
                    "widgetButtonsIconsTheme": "2",
                    "widgetButtonsAuroraeTheme": aurorae_theme,
                    "widgetButtonsMargins": kv.get("widgetButtonsMargins", "0"),
                }
            max_val = kv.get("widgetElementsMaximized", "")
            if max_val:
                synced_max = sync_button_pair(max_val, first_btn, second_btn, btn_side)
                if synced_max != max_val:
                    updates["widgetElementsMaximized"] = synced_max
            else:
                # Applet's built-in default reverses Maximize/Minimize; write the synced list explicitly.
                updates["widgetElementsMaximized"] = synced_max_default
                if not kv.get("overrideElementsMaximized"):
                    updates["overrideElementsMaximized"] = "true"
            norm_val = kv.get("widgetElements", "")
            if norm_val:
                synced_norm = sync_button_pair(norm_val, first_btn, second_btn, btn_side)
                if synced_norm != norm_val:
                    updates["widgetElements"] = synced_norm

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

    if dash_icon:
        for prefix in dash_prefixes:
            gen_sec = f"{prefix}][Configuration][General"
            cur_icon = ""
            for ln in sec_map.get(gen_sec, []):
                if "=" in ln and not ln.lstrip().startswith(("#", ";")):
                    k, v = ln.split("=", 1)
                    if k.strip() == "icon":
                        cur_icon = v.strip()
                        break
            if cur_icon == "view-app-grid-symbolic":
                continue
            if apply_section_updates(sec_order, sec_map, gen_sec, {"icon": dash_icon}, saved_before):
                changed = True

    if workspace_tile_style != "":
        for prefix in workspace_prefixes:
            gen_sec = f"{prefix}][Configuration][General"
            if apply_section_updates(sec_order, sec_map, gen_sec, {"tileStyle": workspace_tile_style}, saved_before):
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
    p_cfg.add_argument("--kwinrc", type=Path, default=None, help="Read KWin ButtonsOnLeft/Right to sync Minimize/Maximize order")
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
    p_cfg.add_argument("--buttons-theme", choices=("aurorae", "breeze"), default="aurorae")
    p_cfg.add_argument("--dash-icon", default="")
    p_cfg.add_argument("--workspace-tile-style", default="")
    p_cfg.add_argument("--button-position", choices=("auto", "left", "right"), default="auto")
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
            kwinrc=args.kwinrc,
            buttons_theme=args.buttons_theme,
            dash_icon=args.dash_icon,
            workspace_tile_style=args.workspace_tile_style,
            button_position=args.button_position,
        )
    else:
        unconfigure(args.appletsrc, args.state_file)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
