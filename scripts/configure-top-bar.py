#!/usr/bin/env python3
"""Synchronise existing com.github.antroids.application-title-bar top-panel applets.

When the user has ``com.github.antroids.application-title-bar`` on their top
panel (for Unity 7 ``BorderlessMaximizedWindows=true``), its upstream defaults:
1. Order maximized buttons as ``Close, Maximize, Minimize`` (``X A I``) instead
   of Unity 7's ``Close, Minimize, Maximize`` (``X I A``).
2. Use ``widgetButtonsIconsTheme=0`` (Plasma), which draws Breeze icons and
   applies a permanent ``MultiEffect { blur: 2 }`` to the Maximize button.

This helper non-destructively updates any existing instance of that applet in
``plasma-org.kde.plasma.desktop-appletsrc`` to use Unity ``Close, Minimize,
Maximize`` ordering and our crisp, unblurred ``UnityAmbiance[-Modern]`` Aurorae
SVG button theme, recording previous values for clean uninstall rollback.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

SECTION_RE = re.compile(r"^\[(.+)\]\s*$")
APPLET_HDR_RE = re.compile(r"^Containments\]\[\d+\]\[Applets\]\[\d+$")


def parse_lines(text: str) -> list[str]:
    return text.splitlines()


def configure(appletsrc: Path, state_file: Path, aurorae_theme: str) -> bool:
    if not appletsrc.is_file():
        return False
    raw = appletsrc.read_text(encoding="utf-8")
    lines = parse_lines(raw)

    # Locate all [Containments][C][Applets][A] blocks with plugin=com.github.antroids.application-title-bar
    cur_sec = ""
    target_prefixes: list[str] = []
    for ln in lines:
        m = SECTION_RE.match(ln.strip())
        if m:
            cur_sec = m.group(1)
            continue
        if APPLET_HDR_RE.match(cur_sec) and ln.strip() == "plugin=com.github.antroids.application-title-bar":
            target_prefixes.append(cur_sec)

    if not target_prefixes:
        return False

    # Parse into ordered section->lines dict preserving exact formatting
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

    saved_before: dict[str, dict[str, str | None]] = {}
    if state_file.is_file():
        try:
            saved_before = json.loads(state_file.read_text(encoding="utf-8"))
        except Exception:
            saved_before = {}

    changed = False
    for prefix in target_prefixes:
        app_sec = f"{prefix}][Configuration][Appearance"
        if app_sec not in sec_map:
            sec_order.append(app_sec)
            sec_map[app_sec] = []

        kv: dict[str, str] = {}
        for ln in sec_map[app_sec]:
            if "=" in ln and not ln.lstrip().startswith(("#", ";")):
                k, v = ln.split("=", 1)
                kv[k.strip()] = v.strip()

        if app_sec not in saved_before:
            saved_before[app_sec] = {
                "widgetElementsMaximized": kv.get("widgetElementsMaximized"),
                "widgetElements": kv.get("widgetElements"),
                "widgetButtonsIconsTheme": kv.get("widgetButtonsIconsTheme"),
                "widgetButtonsAuroraeTheme": kv.get("widgetButtonsAuroraeTheme"),
                "widgetButtonsMargins": kv.get("widgetButtonsMargins"),
            }

        updates: dict[str, str] = {
            "widgetButtonsIconsTheme": "2",
            "widgetButtonsAuroraeTheme": aurorae_theme,
            "widgetButtonsMargins": kv.get("widgetButtonsMargins", "2"),
        }
        for list_key in ("widgetElementsMaximized", "widgetElements"):
            val = kv.get(list_key, "")
            if "windowCloseButton,windowMaximizeButton,windowMinimizeButton" in val:
                updates[list_key] = val.replace(
                    "windowCloseButton,windowMaximizeButton,windowMinimizeButton",
                    "windowCloseButton,windowMinimizeButton,windowMaximizeButton",
                )

        # Apply updates to sec_map[app_sec]
        body = [ln for ln in sec_map[app_sec] if ln.strip() != ""]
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
        sec_map[app_sec] = new_body

    if changed:
        state_file.parent.mkdir(parents=True, exist_ok=True)
        state_file.write_text(json.dumps(saved_before, indent=2) + "\n", encoding="utf-8")
        out_chunks: list[str] = []
        if sec_map[""]:
            out_chunks.extend(sec_map[""])
        for s in sec_order:
            out_chunks.append(f"[{s}]")
            out_chunks.extend(sec_map[s])
        appletsrc.write_text("\n".join(out_chunks).rstrip() + "\n", encoding="utf-8")
    return changed


def unconfigure(appletsrc: Path, state_file: Path) -> bool:
    if not state_file.is_file() or not appletsrc.is_file():
        return False
    saved = json.loads(state_file.read_text(encoding="utf-8"))
    lines = parse_lines(appletsrc.read_text(encoding="utf-8"))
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

    out_chunks: list[str] = []
    if sec_map[""]:
        out_chunks.extend(sec_map[""])
    for s in sec_order:
        out_chunks.append(f"[{s}]")
        out_chunks.extend(sec_map[s])
    appletsrc.write_text("\n".join(out_chunks).rstrip() + "\n", encoding="utf-8")
    state_file.unlink(missing_ok=True)
    return True


def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p_cfg = sub.add_parser("configure")
    p_cfg.add_argument("--appletsrc", type=Path, required=True)
    p_cfg.add_argument("--state-file", type=Path, required=True)
    p_cfg.add_argument("--aurorae-theme", default="UnityAmbiance-Modern")
    p_unc = sub.add_parser("unconfigure")
    p_unc.add_argument("--appletsrc", type=Path, required=True)
    p_unc.add_argument("--state-file", type=Path, required=True)
    args = ap.parse_args()
    if args.cmd == "configure":
        configure(args.appletsrc, args.state_file, args.aurorae_theme)
    else:
        unconfigure(args.appletsrc, args.state_file)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
