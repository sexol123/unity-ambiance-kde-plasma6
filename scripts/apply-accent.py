#!/usr/bin/env python3
"""Apply a custom or preset accent colour to installed Unity Ambiance assets.

Plasma 6 Styles, FollowsColorScheme icons, Unity Workspace Switcher, and the
Unity Ambiance KWin Window Decoration already follow KDE's runtime AccentColor
(ColorScheme-Highlight / QPalette::Highlight) dynamically when changed in
KDE System Settings -> Colors.

This helper additionally re-tints installed user-local Kvantum SVG/kvconfig
files and optional GTK3/GTK4 CSS presets when ``--accent`` is passed to
``install.sh`` / ``apply-theme.sh``, and prints the ``R,G,B`` triplet on stdout
for ``kdeglobals [General] AccentColor``.
"""
from __future__ import annotations

import argparse
import colorsys
import re
import sys
from pathlib import Path

PRESETS: dict[str, str] = {
    "default": "#DD4814",
    "breeze": "#3DAEE9",
    "orange": "#DD4814",
    "ubuntu": "#DD4814",
    "aubergine": "#8C2D73",
    "purple": "#7B4CE2",
    "blue": "#1E78D6",
    "teal": "#00897B",
    "green": "#2E8540",
    "red": "#C9332B",
    "amber": "#D97706",
    "pink": "#C83E7B",
}

BREEZE_SOURCE_SHADES = (
    "#3daee9",
    "#67c0ef",
)

# Source orange family emitted by generate-kvantum-themes.py / generate-gtk-themes.py.
SOURCE_SHADES = (
    "#dd4814",  # base accent
    "#f07746",  # hover / lighter
    "#c23c0e",  # selection / active
    "#a5320b",  # deep border / link
    "#ff9d7a",  # dark-mode link
    "#e7a588",  # soft tint 1
    "#dfa186",  # soft tint 2
    "#d68b69",  # muted focus rim
    "#b4532b",  # warm muted border
    "#9c4829",  # dark muted border 1
    "#8b4024",  # dark muted border 2
    "#7a3920",  # dark muted border 3
)


def parse_hex(spec: str) -> str:
    key = spec.strip().lower()
    if key in PRESETS:
        return PRESETS[key].lower()
    if re.fullmatch(r"#?[0-9a-f]{6}", key):
        return "#" + key.lstrip("#")
    raise ValueError(
        f"Unknown accent '{spec}'. Expected one of {', '.join(sorted(PRESETS))} or #RRGGBB."
    )


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    s = h.lstrip("#")
    return int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)


def adjust_hls(base_hex: str, *, dl: float = 0.0, ds_scale: float = 1.0) -> str:
    r, g, b = (c / 255.0 for c in hex_to_rgb(base_hex))
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    l2 = max(0.08, min(0.90, l + dl))
    s2 = max(0.10, min(1.00, s * ds_scale))
    r2, g2, b2 = colorsys.hls_to_rgb(h, l2, s2)
    return f"#{round(r2 * 255):02x}{round(g2 * 255):02x}{round(b2 * 255):02x}"


def derive_palette(accent_hex: str) -> dict[str, str]:
    base = accent_hex.lower()
    if base == "#dd4814":
        return {k: k for k in SOURCE_SHADES}
    return {
        "#dd4814": base,
        "#f07746": adjust_hls(base, dl=+0.12, ds_scale=0.95),
        "#c23c0e": adjust_hls(base, dl=-0.06, ds_scale=1.00),
        "#a5320b": adjust_hls(base, dl=-0.13, ds_scale=1.00),
        "#ff9d7a": adjust_hls(base, dl=+0.24, ds_scale=0.92),
        "#e7a588": adjust_hls(base, dl=+0.26, ds_scale=0.65),
        "#dfa186": adjust_hls(base, dl=+0.23, ds_scale=0.60),
        "#d68b69": adjust_hls(base, dl=+0.16, ds_scale=0.55),
        "#b4532b": adjust_hls(base, dl=-0.04, ds_scale=0.72),
        "#9c4829": adjust_hls(base, dl=-0.10, ds_scale=0.70),
        "#8b4024": adjust_hls(base, dl=-0.14, ds_scale=0.68),
        "#7a3920": adjust_hls(base, dl=-0.18, ds_scale=0.66),
    }


def derive_breeze_palette(accent_hex: str) -> dict[str, str]:
    base = accent_hex.lower()
    if base == "#3daee9":
        return {k: k for k in BREEZE_SOURCE_SHADES}
    return {
        "#3daee9": base,
        "#67c0ef": adjust_hls(base, dl=+0.12, ds_scale=0.95),
    }


def retint_file(src: Path, dst: Path, mapping: dict[str, str]) -> None:
    if not src.is_file():
        return
    text = src.read_text(encoding="utf-8")
    pattern = re.compile("|".join(re.escape(k) for k in sorted(mapping, key=len, reverse=True)), re.IGNORECASE)
    updated = pattern.sub(lambda m: mapping[m.group(0).lower()], text)
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(updated, encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description="Apply preset or #RRGGBB accent colour.")
    ap.add_argument("--accent", required=True, help="Preset name or #RRGGBB")
    ap.add_argument("--theme-base", choices=["ambiance", "breeze"], default="ambiance", help="Base theme (ambiance or breeze)")
    ap.add_argument("--check", action="store_true", help="Validate --accent and print R,G,B without editing files")
    ap.add_argument("--project-root", type=Path, default=None)
    ap.add_argument("--config-dir", type=Path, default=None)
    ap.add_argument("--state-dir", type=Path, default=None)
    args = ap.parse_args()

    effective_spec = args.accent
    if args.theme_base == "breeze" and effective_spec.strip().lower() == "default":
        effective_spec = "breeze"

    try:
        base_hex = parse_hex(effective_spec)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    if args.check:
        r, g, b = hex_to_rgb(base_hex)
        print(f"{r},{g},{b}")
        return 0

    if args.project_root is None or args.config_dir is None or args.state_dir is None:
        print("ERROR: --project-root, --config-dir, and --state-dir are required unless --check is set", file=sys.stderr)
        return 2

    proj = args.project_root
    if args.theme_base == "ambiance":
        mapping = derive_palette(base_hex)
        kv_dst = args.config_dir / "Kvantum"
        for rel in (
            "UnityAmbiance/UnityAmbiance.kvconfig",
            "UnityAmbiance/UnityAmbiance.svg",
            "UnityAmbiance/UnityAmbianceDark.kvconfig",
            "UnityAmbiance/UnityAmbianceDark.svg",
            "UnityAmbiance-Dark/UnityAmbiance-Dark.kvconfig",
            "UnityAmbiance-Dark/UnityAmbiance-Dark.svg",
            "UnityAmbiance-ClassicLight/UnityAmbiance-ClassicLight.kvconfig",
            "UnityAmbiance-ClassicLight/UnityAmbiance-ClassicLight.svg",
            "UnityAmbiance-Cream/UnityAmbiance-Cream.kvconfig",
            "UnityAmbiance-Cream/UnityAmbiance-Cream.svg",
        ):
            if (kv_dst / rel).is_file() and (proj / "kvantum" / rel).is_file():
                retint_file(proj / "kvantum" / rel, kv_dst / rel, mapping)

        gtk_dst = args.state_dir / "gtk"
        for rel in (
            "UnityAmbiance/gtk-3.0.css",
            "UnityAmbiance/gtk-4.0.css",
            "UnityAmbiance-Dark/gtk-3.0.css",
            "UnityAmbiance-Dark/gtk-4.0.css",
            "UnityAmbiance-ClassicLight/gtk-3.0.css",
            "UnityAmbiance-ClassicLight/gtk-4.0.css",
            "UnityAmbiance-Cream/gtk-3.0.css",
            "UnityAmbiance-Cream/gtk-4.0.css",
        ):
            if (gtk_dst / rel).is_file() and (proj / "gtk" / "themes" / rel).is_file():
                retint_file(proj / "gtk" / "themes" / rel, gtk_dst / rel, mapping)
    else:
        breeze_mapping = derive_breeze_palette(base_hex)
        gtk_dst = args.state_dir / "gtk"
        for rel in (
            "UnityBreeze/gtk-3.0.css",
            "UnityBreeze/gtk-4.0.css",
            "UnityBreeze-Dark/gtk-3.0.css",
            "UnityBreeze-Dark/gtk-4.0.css",
            "UnityBreeze-ClassicLight/gtk-3.0.css",
            "UnityBreeze-ClassicLight/gtk-4.0.css",
        ):
            if (gtk_dst / rel).is_file() and (proj / "gtk" / "themes" / rel).is_file():
                retint_file(proj / "gtk" / "themes" / rel, gtk_dst / rel, breeze_mapping)

    r, g, b = hex_to_rgb(base_hex)
    print(f"{r},{g},{b}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
