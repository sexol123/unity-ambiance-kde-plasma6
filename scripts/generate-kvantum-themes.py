#!/usr/bin/env python3
"""Generate project-owned Kvantum themes adapted from system KvAmbiance.

Upstream KvAmbiance (Kvantum themes package) is GPL-3.0+:
Copyright 2014-2026 Pedram Pourang (Tsu Jan) <tsujan2000@gmail.com>.
The generated files remain GPL-3.0+ and carry attribution. System files are
only read, never modified.
"""
from __future__ import annotations

import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SYSTEM = Path("/usr/share/Kvantum/KvAmbiance")

CFG_LIGHT = {
    "#f2f1f0": "#f2f1f0",
    "#f8f8f8": "#f5f4f2",
    "#f4f4f4": "#f5f4f2",
    "#f0f0f0": "#edeae6",
    "#e9e9e9": "#e8e6e3",
    "white": "white",
    "#ECECEC": "#f0eeeb",
    "#BEBEBE": "#beb9b3",
    "#D9D9D9": "#d6d2cc",
    "#f07746": "#dd4814",
    "#dcdbd9": "#d6d2cc",
    "#4C4C4C": "#333333",
    "#4C4C4CD7": "#67635ed7",
    "#141414": "#333333",
    "#787878": "#7c7771",
    "#0057AE": "#a5320b",
    "#452886": "#6b3fa0",
    "#fcfcfc": "#ffffff",
    "#dfdbd2": "#d6d2c9",
    "#dfdbd2d2": "#d6d2c9d2",
    "#f3efe6": "#f7f4f0",
    "#232323": "#333333",
    "#000000be": "#000000be",
    "#fffffff0": "#fffffff0",
}

CFG_DARK = {
    "#f2f1f0": "#41403b",
    "#f8f8f8": "#3b3a36",
    "#f4f4f4": "#484742",
    "#f0f0f0": "#3b3a36",
    "#e9e9e9": "#353430",
    "white": "#2e2d2a",
    "#ECECEC": "#484742",
    "#BEBEBE": "#5a5852",
    "#D9D9D9": "#484742",
    "#f07746": "#dd4814",
    "#dcdbd9": "#5a5852",
    "#4C4C4C": "#ebebeb",
    "#4C4C4CD7": "#c9c5bcd7",
    "#141414": "#ffffff",
    "#787878": "#8d8a84",
    "#0057AE": "#ff9d7a",
    "#452886": "#d7b5ff",
    "#fcfcfc": "#ffffff",
    "#dfdbd2": "#ebebeb",
    "#dfdbd2d2": "#c9c5bcd2",
    "#f3efe6": "#ffffff",
    "#232323": "#ffffff",
    "#000000be": "#000000be",
    "#fffffff0": "#fffffff0",
}

# Shared accent mapping applied before variant-specific neutral mapping.
SVG_LIGHT = {
    "#f2f1f0": "#f2f1f0", "#f8f8f8": "#f5f4f2", "#f4f4f4": "#f5f4f2",
    "#e8e8e8": "#edeae6", "#efefef": "#f0eeeb", "#fafafa": "#fdfcfb",
    "#fcfcfc": "#ffffff", "#f0f0f0": "#edeae6", "#dadada": "#d9d5d0",
    "#dcdcdc": "#d9d5d0", "#d2d2d2": "#d6d2cc", "#e0e0e0": "#e2dfda",
    "#e9e9e9": "#e8e6e3", "#5a5a5a": "#67635e", "#646464": "#77736e",
    "#505050": "#4a4743", "#8c8c8c": "#8f8a84", "#969696": "#9b9690",
    "#b0afae": "#beb9b3", "#b4b4b4": "#beb9b3", "#c8c8c8": "#cfcbc5",
    "#cdcdcd": "#d3cfc9", "#d0d0d0": "#d6d2cc", "#7b7b7b": "#8f8a84",
    "#8d8d8d": "#9b9690", "#383734": "#3c3b37", "#323232": "#333333",
    "#41403b": "#3c3b37", "#3c3b37": "#3c3b37", "#3f3d38": "#3c3b37",
    "#29271f": "#2c2b29", "#1e1d16": "#1d1a16", "#64635a": "#67635e",
    "#54524a": "#4a4944", "#535149": "#4a4944", "#f57745": "#dd4814",
    "#f07746": "#f07746", "#dc6434": "#c23c0e", "#ab461d": "#a5320b",
    "#ff733b": "#f07746", "#f36e39": "#dd4814", "#ca613f": "#b4532b",
    "#dc9578": "#e7a588", "#f47f4f": "#f07746", "#b65731": "#a5320b",
    "#ef703d": "#dd4814", "#bc4d20": "#c23c0e", "#d07e5c": "#d68b69",
    "#d9967b": "#dfa186", "#dc3434": "#b42318", "#3daee9": "#a5320b",
    "#b74aff": "#6b3fa0", "#973209": "#a5320b", "#d5d2cf": "#d6d2c9",
    "#eeedea": "#f2f1f0", "#ececec": "#f0eeeb", "#e0e0e0": "#e2dfda",
}
SVG_DARK = dict(SVG_LIGHT)
SVG_DARK.update({
    "#f2f1f0": "#41403b", "#f8f8f8": "#3b3a36", "#f4f4f4": "#484742",
    "#e8e8e8": "#353430", "#efefef": "#3b3a36", "#fafafa": "#ebebeb",
    "#fcfcfc": "#ebebeb", "#f0f0f0": "#3b3a36", "#dadada": "#353430",
    "#dcdcdc": "#353430", "#d2d2d2": "#484742", "#e0e0e0": "#3b3a36",
    "#e9e9e9": "#353430", "#fdfcfb": "#4c4b46", "#eeedea": "#3b3a36",
    "#ececec": "#484742",
    "#5a5a5a": "#c9c5bc", "#646464": "#c9c5bc", "#505050": "#d6d2c9",
    "#8c8c8c": "#8d8a84", "#969696": "#c9c5bc", "#b0afae": "#5a5852",
    "#b4b4b4": "#5a5852", "#c8c8c8": "#5a5852", "#cdcdcd": "#484742",
    "#d0d0d0": "#484742", "#7b7b7b": "#8d8a84", "#8d8d8d": "#c9c5bc",
    "#383734": "#2c2b29", "#323232": "#ebebeb", "#3f3d38": "#2c2b29",
    "#64635a": "#c9c5bc", "#54524a": "#484742", "#535149": "#484742",
    "#d5d2cf": "#5a5852", "#dc9578": "#8b4024", "#d9967b": "#7a3920",
    "#d07e5c": "#9c4829", "#ca613f": "#b4532b",
})

# Kvantum's generated config classes sometimes retain a light surface even in
# dark mode; these explicit section-key overrides keep the dark palette coherent.
DARK_CFG_KEY_OVERRIDES = {
    ("[GeneralColors]", "button.color"): "#353430",
    ("[GeneralColors]", "highlight.color"): "#dd4814",
    ("[GeneralColors]", "inactive.highlight.color"): "#5a5852",
    ("[GeneralColors]", "inactive.highlight.text.color"): "#ebebeb",
    ("[GeneralColors]", "text.color"): "#ebebeb",
    ("[GeneralColors]", "window.text.color"): "#ebebeb",
    ("[GeneralColors]", "button.text.color"): "#ebebeb",
    ("[GeneralColors]", "highlight.text.color"): "#ffffff",
    ("[GeneralColors]", "tooltip.text.color"): "#ffffff",
    ("[GeneralColors]", "link.color"): "#ff9d7a",
    ("[GeneralColors]", "link.visited.color"): "#d7b5ff",
    ("[GeneralColors]", "progress.indicator.text.color"): "#ffffff",
    ("[GeneralColors]", "disabled.text.color"): "#8d8a84",
    ("[ToolTip]", "text.color"): "#ebebeb",
    ("[%General]", "merge_menubar_with_toolbar"): "false",
    ("[Menu]", "text.normal.color"): "#ebebeb",
    ("[MenuItem]", "text.margin.top"): "5",
    ("[MenuItem]", "text.margin.bottom"): "5",
    ("[MenuItem]", "frame.top"): "2",
    ("[MenuItem]", "frame.bottom"): "2",
    ("[Toolbar]", "interior"): "false",
    ("[Toolbar]", "frame"): "false",
    ("[ToolbarButton]", "frame.element"): "button",
    ("[ToolbarButton]", "interior.element"): "button",
    ("[ToolbarButton]", "indicator.element"): "arrow",
}

# In Light mode, keep Qt toolbars (Dolphin, System Settings) on the warm light
# window surface so dark symbolic icons/breadcrumbs stay legible.
LIGHT_CFG_KEY_OVERRIDES = {
    ("[%General]", "merge_menubar_with_toolbar"): "false",
    ("[Menu]", "text.normal.color"): "#d6d2c9",
    ("[MenuItem]", "text.margin.top"): "5",
    ("[MenuItem]", "text.margin.bottom"): "5",
    ("[MenuItem]", "frame.top"): "2",
    ("[MenuItem]", "frame.bottom"): "2",
    ("[Toolbar]", "interior"): "false",
    ("[Toolbar]", "frame"): "false",
    ("[Toolbar]", "text.normal.color"): "#333333",
    ("[Toolbar]", "text.normal.inactive.color"): "#67635ed7",
    ("[ToolbarButton]", "frame.element"): "button",
    ("[ToolbarButton]", "interior.element"): "button",
    ("[ToolbarButton]", "text.normal.color"): "#333333",
    ("[ToolbarButton]", "text.normal.inactive.color"): "#67635ed7",
    ("[ToolbarButton]", "text.focus.color"): "#333333",
    ("[ToolbarButton]", "text.press.color"): "#333333",
    ("[ToolbarButton]", "text.toggle.color"): "#333333",
    ("[ToolbarButton]", "indicator.element"): "arrow",
}


def adapt_svg(text: str, mapping: dict[str, str], dark: bool) -> str:
    svg = replace_colors(text, mapping)
    if dark:
        # Remove glaring white inner border lines and inverted bright gradient
        # stops on dark toolbars, toolbuttons (selected folder grid), headers,
        # views, frames, and buttons while preserving white glyphs/checkmarks.
        for pid, replacement in (
            ("path5131", "#353430"),
            ("path5157", "#353430"),
            ("path5275", "#484742"),
            ("path5283", "#484742"),
            ("stop5026", "#484742"),
            ("stop5170", "#484742"),
            ("stop4639", "#484742"),
            ("stop5310", "#3e3d39"),
            ("stop5312", "#484742"),
            ("stop5099", "#5a5852"),
            ("stop5491", "#383733"),
            ("stop5497", "#484742"),
            ("stop5037", "#373632"),
            ("stop5039", "#3f3e3a"),
            ("stop2261", "#4a4944"),
            ("stop2263", "#383733"),
            ("stop3839", "#4a4944"),
            ("rect5273", "#c23c0e"),
            ("rect5281", "#c23c0e"),
        ):
            svg = re.sub(
                rf'(<(?:path|rect|stop)\b[^>]*?\bid="{re.escape(pid)}"[^>]*?)(?:#fff(?:fff)?|#f07746|#c9c5bc|#d6d2c9|#ebebeb|#2c2b29|#484742)',
                rf'\g<1>{replacement}',
                svg,
                flags=re.IGNORECASE,
            )
            svg = re.sub(
                rf'(<(?:path|rect|stop)\b[^>]*?)(?:#fff(?:fff)?|#f07746|#c9c5bc|#d6d2c9|#ebebeb|#2c2b29|#484742)([^>]*?\bid="{re.escape(pid)}")',
                rf'\g<1>{replacement}\g<2>',
                svg,
                flags=re.IGNORECASE,
            )
    else:
        # Slightly strengthen Light button outer border alpha so buttons remain
        # clearly separated from #F2F1F0 windows (e.g. KCalc keypad).
        for pid, old_op, new_op in (
            ("path5294", "fill-opacity:.278", "fill-opacity:.38"),
            ("path5306", "fill-opacity:.235", "fill-opacity:.34"),
        ):
            svg = re.sub(
                rf'(<path\b[^>]*?){re.escape(old_op)}([^>]*?\bid="{re.escape(pid)}")',
                rf'\g<1>{new_op}\g<2>',
                svg,
            )
        # Soften focused scroll-view outline (Dolphin file pane) in Light mode so
        # it stays subtle rather than drawing a glaring bright orange box.
        for pid, replacement in (("rect5273", "#d68b69"), ("rect5281", "#d68b69")):
            svg = re.sub(
                rf'(<rect\b[^>]*?\bid="{re.escape(pid)}"[^>]*?)#f07746',
                rf'\g<1>{replacement}',
                svg,
                flags=re.IGNORECASE,
            )
            svg = re.sub(
                rf'(<rect\b[^>]*?)#f07746([^>]*?\bid="{re.escape(pid)}")',
                rf'\g<1>{replacement}\g<2>',
                svg,
                flags=re.IGNORECASE,
            )
    return svg


def replace_colors(text: str, mapping: dict[str, str]) -> str:
    # Longest keys first so 8-digit colours are replaced before 6-digit prefixes.
    pattern = re.compile("|".join(re.escape(k) for k in sorted(mapping, key=len, reverse=True)), re.IGNORECASE)
    lowered = {k.lower(): v for k, v in mapping.items()}
    return pattern.sub(lambda m: lowered[m.group(0).lower()], text)


def adapt_config(text: str, mapping: dict[str, str], dark: bool) -> str:
    out_lines = []
    section = ""
    for line in text.splitlines():
        if line.startswith("[") and line.endswith("]"):
            section = line
        elif "=" in line and section.startswith("[General") or line.startswith("window.color") or line.startswith("base.color") or line.startswith("text.color"):
            pass
        if "=" in line and not line.lstrip().startswith("#"):
            key, value = line.split("=", 1)
            if dark and (section, key) in DARK_CFG_KEY_OVERRIDES:
                line = f"{key}={DARK_CFG_KEY_OVERRIDES[(section, key)]}"
            elif not dark and (section, key) in LIGHT_CFG_KEY_OVERRIDES:
                line = f"{key}={LIGHT_CFG_KEY_OVERRIDES[(section, key)]}"
            else:
                line = f"{key}={replace_colors(value, mapping)}"
        out_lines.append(line)
    result = "\n".join(out_lines) + "\n"
    result = result.replace(
        "comment=A fair clone of Ubuntu's Ambiance",
        "comment=Unity Ambiance for KDE Plasma 6 (adapted from KvAmbiance, GPL-3.0+)",
    )
    return result


def main() -> None:
    if not (SYSTEM / "KvAmbiance.kvconfig").is_file():
        raise SystemExit("System KvAmbiance theme not found; cannot regenerate Kvantum themes")
    for variant, name, cfg_map, svg_map in (
        ("light", "UnityAmbiance", CFG_LIGHT, SVG_LIGHT),
        ("dark", "UnityAmbiance-Dark", CFG_DARK, SVG_DARK),
    ):
        out = ROOT / "kvantum" / name
        out.mkdir(parents=True, exist_ok=True)
        cfg = adapt_config((SYSTEM / "KvAmbiance.kvconfig").read_text(encoding="utf-8"), cfg_map, variant == "dark")
        # Ensure the generated theme is namespaced and self-describing.
        cfg = cfg.replace("author=Tsu Jan", "author=Unity Ambiance for KDE Plasma 6 contributors (adapted from Kvantum KvAmbiance by Tsu Jan)")
        (out / f"{name}.kvconfig").write_text(cfg, encoding="utf-8")
        svg = adapt_svg((SYSTEM / "KvAmbiance.svg").read_text(encoding="utf-8"), svg_map, variant == "dark")
        (out / f"{name}.svg").write_text(svg, encoding="utf-8")
        print(f"generated kvantum/{name}")

    # Pair UnityAmbianceDark.{kvconfig,svg} inside kvantum/UnityAmbiance/ so Qt's
    # built-in widgetStyle=kvantum (Light) and widgetStyle=kvantum-dark (Dark)
    # switch automatically via KDE System Settings Global Themes without scripts.
    light_dir = ROOT / "kvantum" / "UnityAmbiance"
    dark_dir = ROOT / "kvantum" / "UnityAmbiance-Dark"
    shutil.copy2(dark_dir / "UnityAmbiance-Dark.kvconfig", light_dir / "UnityAmbianceDark.kvconfig")
    shutil.copy2(dark_dir / "UnityAmbiance-Dark.svg", light_dir / "UnityAmbianceDark.svg")

    notice = ROOT / "kvantum" / "NOTICE.md"
    notice.write_text(
        "# Kvantum themes — attribution and licence\n\n"
        "`UnityAmbiance` and `UnityAmbiance-Dark` are adapted from the system\n"
        "`KvAmbiance` Kvantum theme (see `/usr/share/doc/qt-style-kvantum-themes/copyright`).\n\n"
        "- Upstream project: Kvantum — https://github.com/tsujan/Kvantum\n"
        "- Copyright: 2014–2026 Pedram Pourang (Tsu Jan) <tsujan2000@gmail.com>\n"
        "- Licence: GPL-3.0-or-later\n\n"
        "The adapted theme files in these directories are distributed under\n"
        "GPL-3.0-or-later. They are installed only in the user's configuration\n"
        "(`~/.config/Kvantum/`) and never overwrite the system `KvAmbiance` files.\n\n"
        "Changes from upstream: project naming, Ubuntu orange accent alignment to\n"
        "the shared design tokens, light/dark colour mappings, and comment metadata.\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
