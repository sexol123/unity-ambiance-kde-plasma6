#!/usr/bin/env python3
"""Generate project-owned Kvantum themes adapted from system KvAmbiance.

Upstream KvAmbiance (Kvantum themes package) is GPL-3.0+:
Copyright 2014-2026 Pedram Pourang (Tsu Jan) <tsujan2000@gmail.com>.
The generated files remain GPL-3.0+ and carry attribution. System files are
only read, never modified.

Theme matrix emitted:
  - UnityAmbiance              : Light windows (#F2F1F0), light menus (#F7F6F4) + paired UnityAmbianceDark
  - UnityAmbiance-Dark         : Dark graphite windows (#41403B), dark menus (#383733)
  - UnityAmbiance-ClassicLight : Light windows (#F2F1F0), classic Ubuntu 16.04 dark menus (#3C3B37)
  - UnityAmbiance-Cream        : Pure warm cream windows (#F7F4EE), light cream menus (#FAF8F4)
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

CFG_CREAM = dict(CFG_LIGHT)
CFG_CREAM.update({
    "#f2f1f0": "#f7f4ee",
    "#f8f8f8": "#faf8f4",
    "#f4f4f4": "#faf8f4",
    "#f0f0f0": "#efece4",
    "#e9e9e9": "#f2efe8",
    "#ECECEC": "#f5f2eb",
    "#BEBEBE": "#d5cfc3",
    "#D9D9D9": "#dfdad0",
    "#dcdbd9": "#dfdad0",
    "#4C4C4C": "#2f2d2a",
    "#4C4C4CD7": "#6a655dd7",
    "#141414": "#2f2d2a",
    "#787878": "#8a847a",
    "#232323": "#2f2d2a",
})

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
    "#eeedea": "#f2f1f0", "#ececec": "#f0eeeb",
}

SVG_CREAM = dict(SVG_LIGHT)
SVG_CREAM.update({
    "#f2f1f0": "#f7f4ee", "#f8f8f8": "#faf8f4", "#f4f4f4": "#faf8f4",
    "#e8e8e8": "#efece4", "#efefef": "#f5f2eb", "#fafafa": "#fffefc",
    "#f0f0f0": "#efece4", "#dadada": "#dfd9cd", "#dcdcdc": "#dfd9cd",
    "#d2d2d2": "#d5cfc3", "#e0e0e0": "#e8e3d9", "#e9e9e9": "#f2efe8",
    "#b0afae": "#cec7ba", "#b4b4b4": "#cec7ba", "#c8c8c8": "#d5cfc3",
    "#cdcdcd": "#dad4c8", "#d0d0d0": "#d5cfc3", "#eeedea": "#f7f4ee",
    "#ececec": "#f2efe8",
})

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

# Proportional context & dropdown menu geometry shared across ALL variants:
# - Balanced 4 px outer menu margin on all sides + crisp 1 px border (5 px total edge)
# - Balanced 8 px left / 10 px right horizontal item margin, 13 px check indicator,
#   and 4 px icon spacing so icons keep comfortable left breathing room while
#   shortcuts and submenu arrows align cleanly on the right.
COMMON_MENU_OVERRIDES: dict[tuple[str, str], str] = {
    ("[%General]", "merge_menubar_with_toolbar"): "false",
    ("[%General]", "check_size"): "13",
    ("[%General]", "attach_active_tab"): "false",
    ("[%General]", "mirror_doc_tabs"): "false",
    ("[%General]", "joined_inactive_tabs"): "true",
    ("[%General]", "layout_spacing"): "5",
    ("[%General]", "layout_margin"): "6",
    ("[Dock]", "frame.expansion"): "0",
    ("[DockTitle]", "frame.expansion"): "0",
    ("[GenericFrame]", "frame.top"): "1",
    ("[GenericFrame]", "frame.bottom"): "1",
    ("[GenericFrame]", "frame.left"): "1",
    ("[GenericFrame]", "frame.right"): "1",
    ("[GenericFrame]", "frame.expansion"): "0",
    ("[ToolTip]", "frame.expansion"): "0",
    ("[StatusBar]", "frame.expansion"): "0",
    ("[Tab]", "interior.element"): "button",
    ("[Tab]", "frame.element"): "button",
    ("[Tab]", "frame.expandedElement"): "ebutton",
    ("[Tab]", "focusFrame"): "false",
    ("[Tab]", "focusRectElement"): "none",
    ("[Tab]", "indicator.element"): "tab",
    ("[Tab]", "indicator.size"): "12",
    ("[Tab]", "frame.top"): "3",
    ("[Tab]", "frame.bottom"): "3",
    ("[Tab]", "frame.left"): "3",
    ("[Tab]", "frame.right"): "3",
    ("[Tab]", "frame.expansion"): "0",
    ("[Tab]", "text.margin.top"): "3",
    ("[Tab]", "text.margin.bottom"): "3",
    ("[Tab]", "text.margin.left"): "8",
    ("[Tab]", "text.margin.right"): "8",
    ("[TabFrame]", "frame"): "false",
    ("[TabFrame]", "interior"): "false",
    ("[TabFrame]", "frame.expansion"): "0",
    ("[TabBarFrame]", "inherits"): "GenericFrame",
    ("[TabBarFrame]", "frame"): "true",
    ("[TabBarFrame]", "frame.element"): "tabBarFrame",
    ("[TabBarFrame]", "interior"): "false",
    ("[TabBarFrame]", "frame.top"): "2",
    ("[TabBarFrame]", "frame.bottom"): "2",
    ("[TabBarFrame]", "frame.left"): "2",
    ("[TabBarFrame]", "frame.right"): "2",
    ("[TabBarFrame]", "frame.expansion"): "0",
    ("[Menu]", "frame.top"): "1",
    ("[Menu]", "frame.bottom"): "1",
    ("[Menu]", "frame.left"): "1",
    ("[Menu]", "frame.right"): "1",
    ("[Menu]", "text.margin"): "1",
    ("[Menu]", "text.margin.top"): "4",
    ("[Menu]", "text.margin.bottom"): "4",
    ("[Menu]", "text.margin.left"): "4",
    ("[Menu]", "text.margin.right"): "4",
    ("[Menu]", "text.shadow"): "false",
    ("[MenuItem]", "frame.top"): "1",
    ("[MenuItem]", "frame.bottom"): "1",
    ("[MenuItem]", "frame.left"): "0",
    ("[MenuItem]", "frame.right"): "0",
    ("[MenuItem]", "text.margin.top"): "4",
    ("[MenuItem]", "text.margin.bottom"): "4",
    ("[MenuItem]", "text.margin.left"): "8",
    ("[MenuItem]", "text.margin.right"): "10",
    ("[MenuItem]", "text.iconspacing"): "4",
    ("[Toolbar]", "interior"): "false",
    ("[Toolbar]", "frame"): "false",
    ("[ToolbarButton]", "frame.element"): "button",
    ("[ToolbarButton]", "interior.element"): "button",
    ("[ToolbarButton]", "indicator.element"): "tarrow",
    ("[ToolbarButton]", "indicator.size"): "5",
}

LIGHT_TOOLBAR_OVERRIDES: dict[tuple[str, str], str] = {
    ("[Toolbar]", "text.normal.color"): "#333333",
    ("[Toolbar]", "text.normal.inactive.color"): "#67635ed7",
    ("[ToolbarButton]", "text.normal.color"): "#333333",
    ("[ToolbarButton]", "text.normal.inactive.color"): "#67635ed7",
    ("[ToolbarButton]", "text.focus.color"): "#333333",
    ("[ToolbarButton]", "text.press.color"): "#333333",
    ("[ToolbarButton]", "text.toggle.color"): "#333333",
}

DARK_CFG_KEY_OVERRIDES: dict[tuple[str, str], str] = {
    **COMMON_MENU_OVERRIDES,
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
    ("[Tab]", "text.normal.color"): "#c9c5bc",
    ("[Tab]", "text.focus.color"): "#ffffff",
    ("[Tab]", "text.toggle.color"): "#ffffff",
    ("[Tab]", "text.toggle.inactive.color"): "#c9c5bcd7",
    ("[Menu]", "text.normal.color"): "#ebebeb",
    ("[MenuItem]", "text.normal.color"): "#ebebeb",
    ("[MenuItem]", "text.normal.inactive.color"): "#c9c5bcd2",
    ("[MenuItem]", "text.focus.color"): "#ffffff",
    ("[MenuItem]", "text.shadow"): "false",
    ("[MenuBar]", "text.normal.color"): "#ebebeb",
    ("[MenuBar]", "text.normal.inactive.color"): "#c9c5bcd2",
    ("[MenuBarItem]", "text.normal.color"): "#ebebeb",
    ("[MenuBarItem]", "text.normal.inactive.color"): "#c9c5bcd2",
    ("[MenuBarItem]", "text.focus.color"): "#ffffff",
    ("[ItemView]", "text.toggle.inactive.color"): "#c9c5bcbe",
}

# Light (Modern Ambiance Light): dark KWin headers + warm light windows + LIGHT context menus
# so KDE FollowsColorScheme monochrome icons keep >11:1 contrast and Qt matches GTK.
LIGHT_CFG_KEY_OVERRIDES: dict[tuple[str, str], str] = {
    **COMMON_MENU_OVERRIDES,
    **LIGHT_TOOLBAR_OVERRIDES,
    ("[Menu]", "text.normal.color"): "#333333",
    ("[MenuItem]", "text.normal.color"): "#333333",
    ("[MenuItem]", "text.normal.inactive.color"): "#67635ed7",
    ("[MenuItem]", "text.focus.color"): "#ffffff",
    ("[MenuItem]", "text.shadow"): "false",
    ("[MenuBar]", "text.normal.color"): "#333333",
    ("[MenuBar]", "text.normal.inactive.color"): "#67635ed7",
    ("[MenuBarItem]", "text.normal.color"): "#333333",
    ("[MenuBarItem]", "text.normal.inactive.color"): "#67635ed7",
    ("[MenuBarItem]", "text.focus.color"): "#ffffff",
    ("[Tab]", "text.normal.color"): "#4f4b46",
    ("[Tab]", "text.focus.color"): "#262421",
    ("[Tab]", "text.toggle.color"): "#262421",
    ("[Tab]", "text.toggle.inactive.color"): "#67635ed7",
}

# ClassicLight (Ubuntu 14.04-16.04 Ambiance): dark headers + light windows + DARK menus.
CLASSIC_LIGHT_CFG_KEY_OVERRIDES: dict[tuple[str, str], str] = {
    **COMMON_MENU_OVERRIDES,
    **LIGHT_TOOLBAR_OVERRIDES,
    ("[Menu]", "text.normal.color"): "#ebebeb",
    ("[MenuItem]", "text.normal.color"): "#ebebeb",
    ("[MenuItem]", "text.normal.inactive.color"): "#d6d2c9d2",
    ("[MenuItem]", "text.focus.color"): "#ffffff",
    ("[MenuItem]", "text.shadow"): "false",
    ("[MenuBar]", "text.normal.color"): "#ebebeb",
    ("[MenuBar]", "text.normal.inactive.color"): "#d6d2c9d2",
    ("[MenuBarItem]", "text.normal.color"): "#ebebeb",
    ("[MenuBarItem]", "text.normal.inactive.color"): "#d6d2c9d2",
    ("[MenuBarItem]", "text.focus.color"): "#ffffff",
    ("[Tab]", "text.normal.color"): "#4f4b46",
    ("[Tab]", "text.focus.color"): "#262421",
    ("[Tab]", "text.toggle.color"): "#262421",
    ("[Tab]", "text.toggle.inactive.color"): "#67635ed7",
}

# Cream (Pure Light Cream / Radiance): all-light cream headers, windows, and menus.
CREAM_CFG_KEY_OVERRIDES: dict[tuple[str, str], str] = {
    **COMMON_MENU_OVERRIDES,
    ("[Toolbar]", "text.normal.color"): "#2f2d2a",
    ("[Toolbar]", "text.normal.inactive.color"): "#6a655dd7",
    ("[ToolbarButton]", "text.normal.color"): "#2f2d2a",
    ("[ToolbarButton]", "text.normal.inactive.color"): "#6a655dd7",
    ("[ToolbarButton]", "text.focus.color"): "#2f2d2a",
    ("[ToolbarButton]", "text.press.color"): "#2f2d2a",
    ("[ToolbarButton]", "text.toggle.color"): "#2f2d2a",
    ("[Menu]", "text.normal.color"): "#2f2d2a",
    ("[MenuItem]", "text.normal.color"): "#2f2d2a",
    ("[MenuItem]", "text.normal.inactive.color"): "#6a655dd7",
    ("[MenuItem]", "text.focus.color"): "#ffffff",
    ("[MenuItem]", "text.shadow"): "false",
    ("[MenuBar]", "text.normal.color"): "#2f2d2a",
    ("[MenuBar]", "text.normal.inactive.color"): "#6a655dd7",
    ("[MenuBarItem]", "text.normal.color"): "#2f2d2a",
    ("[MenuBarItem]", "text.normal.inactive.color"): "#6a655dd7",
    ("[MenuBarItem]", "text.focus.color"): "#ffffff",
    ("[Tab]", "text.normal.color"): "#524d46",
    ("[Tab]", "text.focus.color"): "#2f2d2a",
    ("[Tab]", "text.toggle.color"): "#2f2d2a",
    ("[Tab]", "text.toggle.inactive.color"): "#6a655dd7",
}

MENU_BORDER_IDS = (
    "menu-normal-left",
    "menu-normal-topleft",
    "menu-normal-top",
    "menu-normal-topright",
    "menu-normal-right",
    "menu-normal-bottomright",
    "menu-normal-bottom",
    "menu-normal-bottomleft",
)

MENUBAR_INACTIVE_IDS = (
    "menubar-normal-inactive",
    "menubar-normal-inactive-bottom",
    "menubar-normal-inactive-bottomleft",
    "menubar-normal-inactive-bottomright",
    "menubar-normal-inactive-top",
    "menubar-normal-inactive-topleft",
    "menubar-normal-inactive-topright",
    "menubar-normal-inactive-left",
    "menubar-normal-inactive-right",
)

MENUBAR_BOTTOM_IDS = (
    "menubar-normal-bottom",
    "menubar-normal-bottomleft",
    "menubar-normal-bottomright",
)


def _set_element_style_prop(svg: str, elem_id: str, prop: str, value: str) -> str:
    """Set or replace a CSS property inside the opening tag of element id=`elem_id`."""
    tag_re = re.compile(rf'<([a-zA-Z0-9:_-]+)\b([^>]*?\bid="{re.escape(elem_id)}"[^>]*?)(/?)>')

    def _repl(match: re.Match[str]) -> str:
        tag, attrs, self_close = match.group(1), match.group(2), match.group(3)
        style_m = re.search(r'\bstyle="([^"]*)"', attrs)
        if style_m:
            style_val = style_m.group(1)
            prop_re = re.compile(rf'(^|;)\s*{re.escape(prop)}\s*:[^;]*')
            if prop_re.search(style_val):
                new_style = prop_re.sub(rf'\g<1>{prop}:{value}', style_val)
            else:
                sep = ";" if style_val and not style_val.endswith(";") else ""
                new_style = f"{style_val}{sep}{prop}:{value}"
            attrs = attrs[: style_m.start(1)] + new_style + attrs[style_m.end(1) :]
        else:
            attrs = f' style="{prop}:{value}"' + attrs
        return f"<{tag}{attrs}{self_close}>"

    return tag_re.sub(_repl, svg, count=1)


def _inject_menuitem_separator(svg: str, sep_color: str) -> str:
    """Inject Kvantum's standard menuitem-separator SVG group if absent."""
    if 'id="menuitem-separator"' in svg:
        return svg
    snippet = (
        '\n<g id="menuitem-separator">\n'
        '<path style="opacity:0;fill-rule:evenodd" d="m 226,660 h 10 v 8 h -10 z"/>\n'
        f'<path style="fill:{sep_color};fill-rule:evenodd" d="m 226,663.5 h 10 v 1 h -10 z"/>\n'
        '</g>\n</svg>'
    )
    return re.sub(r"</svg>\s*$", snippet, svg, count=1)


def adapt_svg(text: str, mapping: dict[str, str], variant: str) -> str:
    svg = replace_colors(text, mapping)
    is_dark = variant == "dark"
    if is_dark:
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
        for eid in ("spin-up-pressed", "rect5239", "rect5241", "rect5208"):
            svg = _set_element_style_prop(svg, eid, "fill", "#d6d2c9")
    else:
        # Slightly strengthen Light button outer border alpha so buttons remain
        # clearly separated from #F2F1F0 / #F7F4EE windows (e.g. KCalc keypad).
        for pid, old_op, new_op in (
            ("path5294", "fill-opacity:.278", "fill-opacity:.38"),
            ("path5306", "fill-opacity:.235", "fill-opacity:.34"),
        ):
            svg = re.sub(
                rf'(<path\b[^>]*?){re.escape(old_op)}([^>]*?\bid="{re.escape(pid)}")',
                rf'\g<1>{new_op}\g<2>',
                svg,
            )
        # Soften focused scroll-view outline (Dolphin file pane) in Light/Cream mode so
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

    # Variant-specific Menu, Menubar, Menu Glyph, Border, and Separator styling.
    menu_spec = {
        "dark": {
            "bg": "#383733",
            "border": "#242321",
            "sep": "#52504a",
            "menubar_top": "#373632",
            "menubar_bot": "#3f3e3a",
            "menubar_inactive": "#302f2c",
            "menubar_border": "#262522",
            "glyph": "#d6d2c9",
        },
        "classiclight": {
            "bg": "#3c3b37",
            "border": "#242321",
            "sep": "#52504a",
            "menubar_top": "#3c3b37",
            "menubar_bot": "#4a4944",
            "menubar_inactive": "#42413c",
            "menubar_border": "#2c2b29",
            "glyph": "#d6d2c9",
        },
        "light": {
            "bg": "#f7f6f4",
            "border": "#c6c1b8",
            "sep": "#dbd7d0",
            "menubar_top": "#edeae6",
            "menubar_bot": "#f2f1f0",
            "menubar_inactive": "#f2f1f0",
            "menubar_border": "#d6d2cc",
            "glyph": "#4a4742",
        },
        "cream": {
            "bg": "#faf8f4",
            "border": "#d2ccc0",
            "sep": "#dfd9cd",
            "menubar_top": "#efece4",
            "menubar_bot": "#f5f2eb",
            "menubar_inactive": "#f5f2eb",
            "menubar_border": "#d5cfc3",
            "glyph": "#383530",
        },
    }[variant]

    svg = _set_element_style_prop(svg, "menu-normal", "fill", menu_spec["bg"])
    for bid in MENU_BORDER_IDS:
        svg = _set_element_style_prop(svg, bid, "fill", menu_spec["border"])
    svg = _set_element_style_prop(svg, "stop5037", "stop-color", menu_spec["menubar_top"])
    svg = _set_element_style_prop(svg, "stop5039", "stop-color", menu_spec["menubar_bot"])
    for mid in MENUBAR_INACTIVE_IDS:
        svg = _set_element_style_prop(svg, mid, "fill", menu_spec["menubar_inactive"])
    for mid in MENUBAR_BOTTOM_IDS:
        svg = _set_element_style_prop(svg, mid, "fill", menu_spec["menubar_border"])

    # Recolor submenu arrows and active menu checkmarks/radio dots so they stay
    # high-contrast on both light/cream and dark menus, while hiding empty
    # unchecked checkbox/radio outlines (matching Breeze / KvYaru modern menus).
    glyph = menu_spec["glyph"]
    svg = _set_element_style_prop(svg, "flat-arrow-down-normal", "fill", glyph)
    if variant == "classiclight":
        m_flat = re.search(r'<g\b[^>]*\bid="flat-arrow-down-normal"[^>]*>.*?</g>', svg, re.DOTALL)
        if m_flat:
            tarrow_src = m_flat.group(0).replace('id="flat-arrow-down-normal"', 'id="tarrow-glyph-classiclight"', 1)
            tarrow_src = re.sub(r'fill:#[0-9a-fA-F]{3,8}', 'fill:#4a4742', tarrow_src, count=1)
            svg = svg[: m_flat.end()] + "\n" + tarrow_src + svg[m_flat.end() :]
            svg = re.sub(
                r'(<use\b[^>]*?\bxlink:href=")#flat-arrow-down-normal("[^>]*?\bid="tarrow-[^"]+")',
                r'\g<1>#tarrow-glyph-classiclight\g<2>',
                svg,
            )
    for hidden_outline_id in (
        "menu-radio-normal",
        "menu-radio-focused",
        "rect2330",
        "rect5072",
        "ellipse2322",
        "ellipse5060",
        "rect2336",
        "rect5078",
        "rect2344",
        "rect5092",
    ):
        svg = _set_element_style_prop(svg, hidden_outline_id, "opacity", "0")
    for fill_id in ("ellipse2324", "path2338", "rect2346"):
        svg = _set_element_style_prop(svg, fill_id, "fill", glyph)

    # Replace KvAmbiance's oversized 3 px-thick menu checkmark with a refined,
    # compact ~10x7 px glyph centred inside the 16x16 indicator box (360..376, 580..596)
    # so checked items next to icons (e.g. Konsole) stay crisp and unobtrusive.
    slim_check_d = "M 372.0 584.5 L 366.6 589.9 L 364.2 587.5 L 363.2 588.5 L 366.6 591.9 L 373.0 585.5 Z"
    for check_pid in ("path2338", "path5080"):
        svg = re.sub(
            rf'(<path\b[^>]*?\bid="{check_pid}"[^>]*?\bd=")[^"]*(")',
            rf'\g<1>{slim_check_d}\g<2>',
            svg,
            count=1,
        )
    svg = _set_element_style_prop(svg, "path2338", "fill-opacity", "0.82")

    # Crisp tab-close icons on both light and dark surfaces and clear vertical tab dividers
    close_fill = "#ebebeb" if variant == "dark" else "#333333"
    close_op = "0.65" if variant == "dark" else "0.52"
    close_dis_op = "0.28" if variant == "dark" else "0.24"
    svg = _set_element_style_prop(svg, "text1928", "fill", close_fill)
    svg = _set_element_style_prop(svg, "text1928", "fill-opacity", close_op)
    svg = _set_element_style_prop(svg, "path8708", "fill", close_fill)
    svg = _set_element_style_prop(svg, "path8708", "fill-opacity", close_dis_op)
    tab_sep = "#5a5852" if variant == "dark" else "#c9c4bc"
    svg = _set_element_style_prop(svg, "rect5311", "fill", tab_sep)

    svg = _inject_menuitem_separator(svg, menu_spec["sep"])
    return svg


def replace_colors(text: str, mapping: dict[str, str]) -> str:
    # Longest keys first so 8-digit colours are replaced before 6-digit prefixes.
    pattern = re.compile("|".join(re.escape(k) for k in sorted(mapping, key=len, reverse=True)), re.IGNORECASE)
    lowered = {k.lower(): v for k, v in mapping.items()}
    return pattern.sub(lambda m: lowered[m.group(0).lower()], text)


def adapt_config(text: str, mapping: dict[str, str], overrides: dict[tuple[str, str], str]) -> str:
    # Group required overrides by section so keys not originally present in
    # upstream KvAmbiance.kvconfig (e.g. [Menu] text.margin.*) are cleanly added.
    by_section: dict[str, list[tuple[str, str]]] = {}
    for (sec, key), val in overrides.items():
        by_section.setdefault(sec, []).append((key, val))

    out_lines: list[str] = []
    section = ""
    seen_in_section: set[str] = set()

    def _flush_missing(cur_sec: str) -> None:
        if cur_sec in by_section:
            for k, v in by_section[cur_sec]:
                if k not in seen_in_section:
                    out_lines.append(f"{k}={v}")

    for line in text.splitlines():
        if line.startswith("[") and line.endswith("]"):
            _flush_missing(section)
            section = line
            seen_in_section = set()
            out_lines.append(line)
            continue
        if "=" in line and not line.lstrip().startswith("#"):
            key, value = line.split("=", 1)
            seen_in_section.add(key)
            if (section, key) in overrides:
                line = f"{key}={overrides[(section, key)]}"
            else:
                line = f"{key}={replace_colors(value, mapping)}"
        out_lines.append(line)
    _flush_missing(section)

    result = "\n".join(out_lines) + "\n"
    result = result.replace(
        "comment=A fair clone of Ubuntu's Ambiance",
        "comment=Unity Ambiance for KDE Plasma 6 (adapted from KvAmbiance, GPL-3.0+)",
    )
    return result


def main() -> None:
    if not (SYSTEM / "KvAmbiance.kvconfig").is_file():
        raise SystemExit("System KvAmbiance theme not found; cannot regenerate Kvantum themes")

    base_cfg = (SYSTEM / "KvAmbiance.kvconfig").read_text(encoding="utf-8")
    base_svg = (SYSTEM / "KvAmbiance.svg").read_text(encoding="utf-8")

    specs = (
        ("light", "UnityAmbiance", CFG_LIGHT, SVG_LIGHT, LIGHT_CFG_KEY_OVERRIDES),
        ("dark", "UnityAmbiance-Dark", CFG_DARK, SVG_DARK, DARK_CFG_KEY_OVERRIDES),
        ("classiclight", "UnityAmbiance-ClassicLight", CFG_LIGHT, SVG_LIGHT, CLASSIC_LIGHT_CFG_KEY_OVERRIDES),
        ("cream", "UnityAmbiance-Cream", CFG_CREAM, SVG_CREAM, CREAM_CFG_KEY_OVERRIDES),
    )

    for variant, name, cfg_map, svg_map, overrides in specs:
        out = ROOT / "kvantum" / name
        out.mkdir(parents=True, exist_ok=True)
        cfg = adapt_config(base_cfg, cfg_map, overrides)
        cfg = cfg.replace(
            "author=Tsu Jan",
            "author=Unity Ambiance for KDE Plasma 6 contributors (adapted from Kvantum KvAmbiance by Tsu Jan)",
        )
        (out / f"{name}.kvconfig").write_text(cfg, encoding="utf-8")
        svg = adapt_svg(base_svg, svg_map, variant)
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
        "`UnityAmbiance`, `UnityAmbiance-Dark`, `UnityAmbiance-ClassicLight`, and\n"
        "`UnityAmbiance-Cream` are adapted from the system `KvAmbiance` Kvantum theme\n"
        "(see `/usr/share/doc/qt-style-kvantum-themes/copyright`).\n\n"
        "- Upstream project: Kvantum — https://github.com/tsujan/Kvantum\n"
        "- Copyright: 2014–2026 Pedram Pourang (Tsu Jan) <tsujan2000@gmail.com>\n"
        "- Licence: GPL-3.0-or-later\n\n"
        "The adapted theme files in these directories are distributed under\n"
        "GPL-3.0-or-later. They are installed only in the user's configuration\n"
        "(`~/.config/Kvantum/`) and never overwrite the system `KvAmbiance` files.\n\n"
        "Changes from upstream: project naming, Ubuntu orange accent alignment to\n"
        "the shared design tokens, light/classic-light/cream/dark colour & menu\n"
        "surface variants, proportional context-menu padding & visible separators,\n"
        "and comment metadata.\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
