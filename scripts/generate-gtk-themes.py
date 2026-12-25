#!/usr/bin/env python3
"""Generate GTK3 and GTK4/libadwaita Unity Ambiance CSS presets from design/tokens/colors.json.

Emits distinct, parser-clean CSS files for GTK3 (gtk-3.0.css) and GTK4 /
libadwaita (gtk-4.0.css), plus a small neutral-buttons.css override used when
--no-button-accent / Unity Ambiance Neutral is selected.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOKENS = json.loads((ROOT / "design" / "tokens" / "colors.json").read_text(encoding="utf-8"))


def _palette(variant: str) -> dict[str, str]:
    if variant.startswith("breeze-"):
        return _breeze_palette(variant)
    if variant == "cream":
        meta = TOKENS["variants"]["light"]
        c = meta["colors"]
        return {
            **c,
            "schemeName": "UnityAmbiance-Cream",
            "window": "#F7F4EE",
            "windowAlternate": "#EFECE4",
            "base": "#FFFFFF",
            "border": "#D7D1C5",
            "headerBg": "#EFECE4",
            "headerInactiveBg": "#F5F2EB",
            "headerBorder": "#D5CFC3",
            "textOnHeader": "#2F2D2A",
            "textOnHeaderSecondary": "#6A655D",
            "sidebarBg": "#F2EFE8",
            "sidebarInactiveBg": "#ECE8E0",
            "cardBg": "#FFFFFF",
            "popoverBg": "#FAF8F4",
            "popoverFg": "#2F2D2A",
            "popoverBorder": "#D2CCC0",
            "popoverSeparator": "#DFD9CD",
            "preferDark": "false",
            "btnPillBg": "rgba(45, 42, 38, 0.09)",
            "btnPillHover": "rgba(45, 42, 38, 0.16)",
            "btnPillActive": "rgba(45, 42, 38, 0.24)",
            "btnBackdropBg": "rgba(45, 42, 38, 0.06)",
            "btnGlyph": "#383530",
            "btnGlyphHover": "#1F1D1A",
            "btnGlyphBackdrop": "#7A756D",
            "headerHoverBg": "rgba(45, 42, 38, 0.10)",
            "headerActiveBg": "rgba(45, 42, 38, 0.16)",
        }
    if variant == "classiclight":
        meta = TOKENS["variants"]["light"]
        c = meta["colors"]
        return {
            **c,
            "schemeName": "UnityAmbiance-ClassicLight",
            "headerBg": "#3C3B37",
            "headerInactiveBg": "#42413C",
            "headerBorder": "#2E2D2A",
            "sidebarBg": "#EBE9E4",
            "sidebarInactiveBg": "#E6E4DE",
            "cardBg": "#FFFFFF",
            "popoverBg": "#3C3B37",
            "popoverFg": "#EBEBEB",
            "popoverBorder": "#242321",
            "popoverSeparator": "#52504A",
            "preferDark": "false",
            "btnPillBg": "rgba(255, 255, 255, 0.12)",
            "btnPillHover": "rgba(255, 255, 255, 0.21)",
            "btnPillActive": "rgba(255, 255, 255, 0.28)",
            "btnBackdropBg": "rgba(255, 255, 255, 0.08)",
            "btnGlyph": "#F4F3F1",
            "btnGlyphHover": "#FFFFFF",
            "btnGlyphBackdrop": "#BEB9B2",
            "headerHoverBg": "rgba(255, 255, 255, 0.12)",
            "headerActiveBg": "rgba(255, 255, 255, 0.18)",
        }
    meta = TOKENS["variants"][variant]
    c = meta["colors"]
    if variant == "dark":
        return {
            **c,
            "schemeName": meta["schemeName"],
            "headerBg": "#353430",
            "headerInactiveBg": "#302F2C",
            "headerBorder": "#262522",
            "sidebarBg": "#3B3A36",
            "sidebarInactiveBg": "#363531",
            "cardBg": "#464540",
            "popoverBg": "#383733",
            "popoverFg": "#EBEBEB",
            "popoverBorder": "#242321",
            "popoverSeparator": "#52504A",
            "preferDark": "true",
            "btnPillBg": "rgba(255, 255, 255, 0.11)",
            "btnPillHover": "rgba(255, 255, 255, 0.20)",
            "btnPillActive": "rgba(255, 255, 255, 0.28)",
            "btnBackdropBg": "rgba(255, 255, 255, 0.07)",
            "btnGlyph": "#F4F3F1",
            "btnGlyphHover": "#FFFFFF",
            "btnGlyphBackdrop": "#BEB9B2",
            "headerHoverBg": "rgba(255, 255, 255, 0.12)",
            "headerActiveBg": "rgba(255, 255, 255, 0.18)",
        }
    return {
        **c,
        "schemeName": meta["schemeName"],
        "headerBg": "#3C3B37",
        "headerInactiveBg": "#42413C",
        "headerBorder": "#2E2D2A",
        "sidebarBg": "#EBE9E4",
        "sidebarInactiveBg": "#E6E4DE",
        "cardBg": "#FFFFFF",
        "popoverBg": "#F7F6F4",
        "popoverFg": "#333333",
        "popoverBorder": "#C6C1B8",
        "popoverSeparator": "#DBD7D0",
        "preferDark": "false",
        "btnPillBg": "rgba(255, 255, 255, 0.12)",
        "btnPillHover": "rgba(255, 255, 255, 0.21)",
        "btnPillActive": "rgba(255, 255, 255, 0.28)",
        "btnBackdropBg": "rgba(255, 255, 255, 0.08)",
        "btnGlyph": "#F4F3F1",
        "btnGlyphHover": "#FFFFFF",
        "btnGlyphBackdrop": "#BEB9B2",
        "closeBg": c["accent"],
        "closeHover": c["accentHover"],
        "closeFg": "#FFFFFF",
        "closeHoverFg": "#FFFFFF",
        "headerHoverBg": "rgba(255, 255, 255, 0.12)",
        "headerActiveBg": "rgba(255, 255, 255, 0.18)",
    }


def _breeze_palette(variant: str) -> dict[str, str]:
    if variant == "breeze-dark":
        return {
            "schemeName": "BreezeDark",
            "window": "#202326",
            "windowAlternate": "#292C30",
            "base": "#141618",
            "textPrimary": "#FCFCFC",
            "textSecondary": "#A1A9B1",
            "textDisabled": "#686E74",
            "textOnHeader": "#FCFCFC",
            "textOnHeaderSecondary": "#A1A9B1",
            "textOnDark": "#FCFCFC",
            "selection": "#3DAEE9",
            "selectionText": "#FCFCFC",
            "accent": "#3DAEE9",
            "accentHover": "#67C0EF",
            "focusRing": "#3DAEE9",
            "border": "#3B4045",
            "panel": "#202326",
            "dock": "#202326",
            "tooltip": "#292C30",
            "tooltipAlternate": "#3B4045",
            "headerBg": "#292C30",
            "headerInactiveBg": "#202326",
            "headerBorder": "#3B4045",
            "sidebarBg": "#25282C",
            "sidebarInactiveBg": "#202326",
            "cardBg": "#292C30",
            "popoverBg": "#292C30",
            "popoverFg": "#FCFCFC",
            "popoverBorder": "#3B4045",
            "popoverSeparator": "#3B4045",
            "preferDark": "true",
            "btnPillBg": "transparent",
            "btnPillHover": "rgba(252, 252, 252, 0.15)",
            "btnPillActive": "rgba(252, 252, 252, 0.25)",
            "btnBackdropBg": "transparent",
            "btnGlyph": "#FCFCFC",
            "btnGlyphHover": "#FFFFFF",
            "btnGlyphBackdrop": "#A1A9B1",
            "closeBg": "transparent",
            "closeHover": "#DA4453",
            "closeFg": "#FCFCFC",
            "closeHoverFg": "#FFFFFF",
            "headerHoverBg": "rgba(252, 252, 252, 0.11)",
            "headerActiveBg": "rgba(252, 252, 252, 0.18)",
        }
    if variant == "breeze-classiclight":
        return {
            "schemeName": "BreezeClassic",
            "window": "#EFF0F1",
            "windowAlternate": "#E3E5E7",
            "base": "#FFFFFF",
            "textPrimary": "#232629",
            "textSecondary": "#7F8C8D",
            "textDisabled": "#A1A9B1",
            "textOnHeader": "#EFF0F1",
            "textOnHeaderSecondary": "#A1A9B1",
            "textOnDark": "#FCFCFC",
            "selection": "#3DAEE9",
            "selectionText": "#FCFCFC",
            "accent": "#3DAEE9",
            "accentHover": "#67C0EF",
            "focusRing": "#3DAEE9",
            "border": "#C7CCD1",
            "panel": "#31363B",
            "dock": "#31363B",
            "tooltip": "#31363B",
            "tooltipAlternate": "#434A51",
            "headerBg": "#31363B",
            "headerInactiveBg": "#2C3136",
            "headerBorder": "#232629",
            "sidebarBg": "#E6E8EA",
            "sidebarInactiveBg": "#EFF0F1",
            "cardBg": "#FFFFFF",
            "popoverBg": "#FCFCFC",
            "popoverFg": "#232629",
            "popoverBorder": "#C7CCD1",
            "popoverSeparator": "#DCE0E3",
            "preferDark": "false",
            "btnPillBg": "transparent",
            "btnPillHover": "rgba(239, 240, 241, 0.16)",
            "btnPillActive": "rgba(239, 240, 241, 0.26)",
            "btnBackdropBg": "transparent",
            "btnGlyph": "#EFF0F1",
            "btnGlyphHover": "#FFFFFF",
            "btnGlyphBackdrop": "#A1A9B1",
            "closeBg": "transparent",
            "closeHover": "#DA4453",
            "closeFg": "#EFF0F1",
            "closeHoverFg": "#FFFFFF",
            "headerHoverBg": "rgba(239, 240, 241, 0.12)",
            "headerActiveBg": "rgba(239, 240, 241, 0.20)",
        }
    return {
        "schemeName": "BreezeLight",
        "window": "#EFF0F1",
        "windowAlternate": "#E3E5E7",
        "base": "#FFFFFF",
        "textPrimary": "#232629",
        "textSecondary": "#7F8C8D",
        "textDisabled": "#A1A9B1",
        "textOnHeader": "#232629",
        "textOnHeaderSecondary": "#7F8C8D",
        "textOnDark": "#FCFCFC",
        "selection": "#3DAEE9",
        "selectionText": "#FCFCFC",
        "accent": "#3DAEE9",
        "accentHover": "#67C0EF",
        "focusRing": "#3DAEE9",
        "border": "#C7CCD1",
        "panel": "#EFF0F1",
        "dock": "#EFF0F1",
        "tooltip": "#31363B",
        "tooltipAlternate": "#434A51",
        "headerBg": "#E3E5E7",
        "headerInactiveBg": "#EFF0F1",
        "headerBorder": "#C7CCD1",
        "sidebarBg": "#E6E8EA",
        "sidebarInactiveBg": "#EFF0F1",
        "cardBg": "#FFFFFF",
        "popoverBg": "#FCFCFC",
        "popoverFg": "#232629",
        "popoverBorder": "#C7CCD1",
        "popoverSeparator": "#DCE0E3",
        "preferDark": "false",
        "btnPillBg": "transparent",
        "btnPillHover": "rgba(35, 38, 41, 0.12)",
        "btnPillActive": "rgba(35, 38, 41, 0.22)",
        "btnBackdropBg": "transparent",
        "btnGlyph": "#232629",
        "btnGlyphHover": "#232629",
        "btnGlyphBackdrop": "#7F8C8D",
        "closeBg": "transparent",
        "closeHover": "#DA4453",
        "closeFg": "#232629",
        "closeHoverFg": "#FFFFFF",
        "headerHoverBg": "rgba(35, 38, 41, 0.08)",
        "headerActiveBg": "rgba(35, 38, 41, 0.14)",
    }


def gtk3_css_for(variant: str) -> str:
    p = _palette(variant)
    return f"""/* Generated by scripts/generate-gtk-themes.py from design/tokens/colors.json.
 * Unity Ambiance {variant.title()} GTK3 CSS preset ({p['schemeName']}).
 * Applied by install.sh / apply-theme.sh (and --lim activation path).
 */
@define-color theme_bg_color {p['window']};
@define-color theme_fg_color {p['textPrimary']};
@define-color theme_base_color {p['base']};
@define-color theme_text_color {p['textPrimary']};
@define-color theme_selected_bg_color {p['selection']};
@define-color theme_selected_fg_color {p['selectionText']};
@define-color theme_unfocused_bg_color {p['windowAlternate']};
@define-color theme_unfocused_fg_color {p['textSecondary']};
@define-color insensitive_fg_color {p['textDisabled']};
@define-color borders {p['border']};
@define-color unfocused_borders {p['border']};
@define-color accent_color {p['accent']};
@define-color accent_bg_color {p['selection']};
@define-color accent_fg_color {p['selectionText']};
@define-color unity_accent {p['accent']};
@define-color unity_accent_hover {p['accentHover']};
@define-color unity_close_bg {p.get('closeBg', p['accent'])};
@define-color unity_close_hover {p.get('closeHover', p['accentHover'])};
@define-color unity_close_fg {p.get('closeFg', '#FFFFFF')};
@define-color unity_close_hover_fg {p.get('closeHoverFg', '#FFFFFF')};
@define-color unity_header_bg {p['headerBg']};
@define-color unity_header_inactive_bg {p['headerInactiveBg']};
@define-color unity_header_border {p['headerBorder']};
@define-color unity_header_fg {p['textOnHeader']};
@define-color unity_header_fg_inactive {p['textOnHeaderSecondary']};
@define-color unity_sidebar_bg {p['sidebarBg']};
@define-color unity_panel {p['panel']};
@define-color unity_dock {p['dock']};
@define-color unity_tooltip {p['tooltip']};

window, .background {{
  background-color: @theme_bg_color;
  color: @theme_fg_color;
}}

/* Flat Ubuntu Unity dark graphite headerbar */
headerbar, .titlebar {{
  background-image: none;
  background-color: @unity_header_bg;
  color: @unity_header_fg;
  border-color: @unity_header_border;
  border-bottom-color: @unity_header_border;
  box-shadow: none;
  text-shadow: none;
  -GtkWidget-window-dragging: true;
}}

headerbar:backdrop, .titlebar:backdrop {{
  background-image: none;
  background-color: @unity_header_inactive_bg;
  color: @unity_header_fg_inactive;
}}

headerbar .title, .titlebar .title {{
  color: @unity_header_fg;
  font-weight: 600;
}}

headerbar .subtitle, .titlebar .subtitle {{
  color: @unity_header_fg_inactive;
}}

headerbar:backdrop .title, .titlebar:backdrop .title {{
  color: @unity_header_fg_inactive;
}}

headerbar button, .titlebar button {{
  background-image: none;
  background-color: transparent;
  border-color: transparent;
  box-shadow: none;
  color: @unity_header_fg;
}}

headerbar button:hover, .titlebar button:hover {{
  background-color: {p['headerHoverBg']};
}}

headerbar button:checked, headerbar button:active,
.titlebar button:checked, .titlebar button:active {{
  background-color: {p['headerActiveBg']};
}}

/* Unity Ambiance circular CSD window buttons */
headerbar button.titlebutton,
.titlebar button.titlebutton {{
  min-width: 18px;
  min-height: 18px;
  padding: 0;
  margin: 0 3px;
  border-radius: 9999px;
  border: none;
  background-image: none;
  box-shadow: none;
  background-color: {p['btnPillBg']};
  color: {p['btnGlyph']};
}}

/* Keep symbolic control glyphs crisp inside circular Unity buttons (no overlapping bg images). */
headerbar button.titlebutton image,
.titlebar button.titlebutton image {{
  background-image: none;
  color: {p['btnGlyph']};
  -gtk-icon-shadow: none;
}}

headerbar button.titlebutton:hover,
.titlebar button.titlebutton:hover {{
  background-color: {p['btnPillHover']};
  color: {p['btnGlyphHover']};
}}

headerbar button.titlebutton:active,
.titlebar button.titlebutton:active,
headerbar button.titlebutton:checked,
.titlebar button.titlebutton:checked {{
  background-color: {p['btnPillActive']};
  color: {p['btnGlyphHover']};
}}

headerbar button.titlebutton:backdrop,
.titlebar button.titlebutton:backdrop {{
  background-color: {p['btnBackdropBg']};
  color: {p['btnGlyphBackdrop']};
}}

headerbar button.titlebutton.close,
.titlebar button.titlebutton.close {{
  background-color: @unity_close_bg;
  color: @unity_close_fg;
}}

headerbar button.titlebutton.close image,
.titlebar button.titlebutton.close image {{
  background-image: none;
  color: @unity_close_fg;
}}

headerbar button.titlebutton.close:hover,
.titlebar button.titlebutton.close:hover {{
  background-color: @unity_close_hover;
  color: @unity_close_hover_fg;
}}

headerbar button.titlebutton.close:hover image,
.titlebar button.titlebutton.close:hover image {{
  background-image: none;
  color: @unity_close_hover_fg;
}}

headerbar button.titlebutton.close:backdrop,
.titlebar button.titlebutton.close:backdrop {{
  background-color: {p['btnBackdropBg']};
  color: {p['btnGlyphBackdrop']};
}}

headerbar button.titlebutton.close:backdrop:hover,
.titlebar button.titlebutton.close:backdrop:hover {{
  background-color: @unity_close_hover;
  color: @unity_close_hover_fg;
}}

/* Menus, menubars and popovers */
menubar, .menubar {{
  background-color: @theme_bg_color;
  color: @theme_fg_color;
  border-bottom: 1px solid @borders;
}}

menubar > menuitem:hover, .menubar > menuitem:hover {{
  background-color: @theme_selected_bg_color;
  color: @theme_selected_fg_color;
}}

menu, .menu, .context-menu, popover, popover.background {{
  background-color: {p['popoverBg']};
  color: {p['popoverFg']};
  border: 1px solid {p['popoverBorder']};
  border-radius: 5px;
  padding: 4px 2px;
}}

menu menuitem, .menu menuitem, .context-menu menuitem {{
  color: {p['popoverFg']};
  padding: 4px 10px;
  min-height: 0;
}}

menu separator, .menu separator, .context-menu separator {{
  margin: 3px 8px;
  background-color: {p['popoverSeparator']};
}}

menu menuitem:hover, .menu menuitem:hover, .context-menu menuitem:hover {{
  background-color: @theme_selected_bg_color;
  color: @theme_selected_fg_color;
}}

popover modelbutton {{
  color: {p['popoverFg']};
  padding: 3px 10px;
  min-height: 18px;
  border-radius: 4px;
}}

popover modelbutton:hover, popover modelbutton:selected {{
  background-color: @theme_selected_bg_color;
  color: @theme_selected_fg_color;
}}

/* Sidebars and views */
.sidebar, placessidebar, stacksidebar {{
  background-color: @unity_sidebar_bg;
}}

placessidebar row:selected, stacksidebar row:selected,
treeview.view:selected, treeview.view:selected:focus {{
  background-color: @theme_selected_bg_color;
  color: @theme_selected_fg_color;
}}

/* Selections, accents and controls */
selection, *:selected, *:selected:focus {{
  background-color: @theme_selected_bg_color;
  color: @theme_selected_fg_color;
}}

switch:checked {{
  background-color: @unity_accent;
  border-color: @unity_accent;
}}

checkbutton check:checked, radiobutton radio:checked {{
  background-color: @unity_accent;
  border-color: @unity_accent;
  color: @theme_selected_fg_color;
}}

progressbar progress, scale highlight {{
  background-color: @unity_accent;
  border-color: @unity_accent;
}}

notebook > header > tabs > tab:checked {{
  border-color: @unity_accent;
  box-shadow: inset 0 -2px @unity_accent;
}}

scrollbar slider:hover {{
  background-color: @unity_accent_hover;
}}

scrollbar slider:active {{
  background-color: @unity_accent;
}}

tooltip, tooltip.background {{
  background-color: @unity_tooltip;
  color: {p['textOnDark']};
  border-color: {p['tooltipAlternate']};
}}

entry:focus, spinbutton:focus, textview:focus {{
  outline-color: {p['focusRing']};
  border-color: @unity_accent;
}}

button:focus, checkbutton:focus, radiobutton:focus, switch:focus {{
  outline-color: {p['focusRing']};
}}

/* GTK3 dark preference hint: {p['preferDark']} */
"""


def gtk4_css_for(variant: str) -> str:
    p = _palette(variant)
    return f"""/* Generated by scripts/generate-gtk-themes.py from design/tokens/colors.json.
 * Unity Ambiance {variant.title()} GTK4 & libadwaita CSS preset ({p['schemeName']}).
 * Applied by install.sh / apply-theme.sh (and --lim activation path).
 */
@define-color accent_color {p['accent']};
@define-color accent_bg_color {p['selection']};
@define-color accent_fg_color {p['selectionText']};
@define-color window_bg_color {p['window']};
@define-color window_fg_color {p['textPrimary']};
@define-color view_bg_color {p['base']};
@define-color view_fg_color {p['textPrimary']};
@define-color headerbar_bg_color {p['headerBg']};
@define-color headerbar_fg_color {p['textOnHeader']};
@define-color headerbar_border_color {p['headerBorder']};
@define-color headerbar_backdrop_color {p['headerInactiveBg']};
@define-color headerbar_shade_color rgba(0, 0, 0, 0.26);
@define-color headerbar_darker_shade_color rgba(0, 0, 0, 0.36);
@define-color sidebar_bg_color {p['sidebarBg']};
@define-color sidebar_fg_color {p['textPrimary']};
@define-color sidebar_backdrop_color {p['sidebarInactiveBg']};
@define-color sidebar_shade_color rgba(0, 0, 0, 0.10);
@define-color secondary_sidebar_bg_color {p['sidebarInactiveBg']};
@define-color secondary_sidebar_fg_color {p['textPrimary']};
@define-color secondary_sidebar_backdrop_color {p['windowAlternate']};
@define-color card_bg_color {p['cardBg']};
@define-color card_fg_color {p['textPrimary']};
@define-color card_shade_color rgba(0, 0, 0, 0.12);
@define-color dialog_bg_color {p['window']};
@define-color dialog_fg_color {p['textPrimary']};
@define-color popover_bg_color {p['popoverBg']};
@define-color popover_fg_color {p['popoverFg']};
@define-color popover_shade_color rgba(0, 0, 0, 0.22);
@define-color thumbnail_bg_color {p['base']};
@define-color thumbnail_fg_color {p['textPrimary']};
@define-color shade_color rgba(0, 0, 0, 0.24);
@define-color scrollbar_outline_color rgba(0, 0, 0, 0.18);

/* Compatibility aliases for non-libadwaita GTK4 themes */
@define-color theme_bg_color {p['window']};
@define-color theme_fg_color {p['textPrimary']};
@define-color theme_base_color {p['base']};
@define-color theme_text_color {p['textPrimary']};
@define-color theme_selected_bg_color {p['selection']};
@define-color theme_selected_fg_color {p['selectionText']};
@define-color borders {p['border']};
@define-color unity_accent {p['accent']};
@define-color unity_accent_hover {p['accentHover']};
@define-color unity_close_bg {p.get('closeBg', p['accent'])};
@define-color unity_close_hover {p.get('closeHover', p['accentHover'])};
@define-color unity_close_fg {p.get('closeFg', '#FFFFFF')};
@define-color unity_close_hover_fg {p.get('closeHoverFg', '#FFFFFF')};
@define-color unity_header_bg {p['headerBg']};
@define-color unity_header_inactive_bg {p['headerInactiveBg']};
@define-color unity_header_fg {p['textOnHeader']};
@define-color unity_header_fg_inactive {p['textOnHeaderSecondary']};
@define-color unity_tooltip {p['tooltip']};

window, window.background {{
  background-color: @window_bg_color;
  color: @window_fg_color;
}}

/* Flat Ubuntu Unity dark graphite headerbar */
headerbar, .titlebar {{
  background-image: none;
  background-color: @unity_header_bg;
  color: @unity_header_fg;
  border-color: @headerbar_border_color;
  box-shadow: none;
}}

headerbar:backdrop, .titlebar:backdrop {{
  background-image: none;
  background-color: @unity_header_inactive_bg;
  color: @unity_header_fg_inactive;
}}

headerbar .title, .titlebar .title {{
  color: @unity_header_fg;
  font-weight: 600;
}}

headerbar:backdrop .title, .titlebar:backdrop .title {{
  color: @unity_header_fg_inactive;
}}

headerbar button, .titlebar button {{
  background-image: none;
  color: @unity_header_fg;
}}

headerbar button:hover, .titlebar button:hover {{
  background-color: {p['headerHoverBg']};
}}

/* Unity Ambiance circular GTK4/libadwaita window controls.
 * Keep the outer <button> container transparent on hover/active so libadwaita
 * never draws a tall vertical capsule behind the circular <image> disc. */
headerbar windowcontrols > button,
headerbar windowcontrols > button:hover,
headerbar windowcontrols > button:active,
headerbar windowcontrols > button:checked,
headerbar windowcontrols > button:backdrop,
.titlebar windowcontrols > button,
.titlebar windowcontrols > button:hover,
.titlebar windowcontrols > button:active,
.titlebar windowcontrols > button:checked,
.titlebar windowcontrols > button:backdrop,
windowcontrols > button,
windowcontrols > button:hover,
windowcontrols > button:active,
windowcontrols > button:checked,
windowcontrols > button:backdrop {{
  min-width: 18px;
  min-height: 18px;
  padding: 0;
  margin: 0 3px;
  border: none;
  border-radius: 9999px;
  background-color: transparent;
  background-image: none;
  box-shadow: none;
}}

windowcontrols > button > image {{
  min-width: 18px;
  min-height: 18px;
  padding: 0;
  border-radius: 9999px;
  background-image: none;
  background-color: {p['btnPillBg']};
  color: {p['btnGlyph']};
  -gtk-icon-size: 16px;
}}

windowcontrols > button:hover > image {{
  background-color: {p['btnPillHover']};
  color: {p['btnGlyphHover']};
}}

windowcontrols > button:active > image,
windowcontrols > button:checked > image {{
  background-color: {p['btnPillActive']};
  color: {p['btnGlyphHover']};
}}

windowcontrols > button:backdrop > image {{
  background-color: {p['btnBackdropBg']};
  color: {p['btnGlyphBackdrop']};
}}

windowcontrols > button.close > image {{
  background-image: none;
  background-color: @unity_close_bg;
  color: @unity_close_fg;
}}

windowcontrols > button.close:hover > image {{
  background-color: @unity_close_hover;
  color: @unity_close_hover_fg;
}}

windowcontrols > button.close:backdrop > image {{
  background-color: {p['btnBackdropBg']};
  color: {p['btnGlyphBackdrop']};
}}

windowcontrols > button.close:backdrop:hover > image {{
  background-color: @unity_close_hover;
  color: @unity_close_hover_fg;
}}

popover, popover.background {{
  background-color: transparent;
  background-image: none;
  border: none;
  box-shadow: none;
}}

popover > arrow,
popover.background > arrow,
popover.menu > arrow {{
  background-color: @popover_bg_color;
  border: 1px solid {p['popoverBorder']};
}}

popover > contents,
popover.background > contents,
popover.menu > contents,
popover.menu.background > contents {{
  background-color: @popover_bg_color;
  color: @popover_fg_color;
  border: 1px solid {p['popoverBorder']};
  border-radius: 6px;
  padding: 4px;
  min-width: 0;
  box-shadow: 0 4px 14px rgba(0, 0, 0, 0.28);
}}

popover.menu > contents > stack > box,
popover.menu > contents > scrolledwindow > viewport > stack > box,
popover.menu box.inline-buttons {{
  padding: 0;
  margin: 0;
}}

popover.menu modelbutton {{
  color: @popover_fg_color;
  padding: 3px 10px;
  min-height: 18px;
  min-width: 0;
  border-radius: 4px;
}}

popover.menu modelbutton:hover,
popover.menu modelbutton:selected {{
  background-color: @accent_bg_color;
  color: @accent_fg_color;
}}

popover.menu modelbutton label {{
  padding: 0;
  margin: 0;
}}

popover.menu contents > list,
popover.menu contents > listview,
popover.menu scrolledwindow > viewport > list,
popover.menu scrolledwindow > listview {{
  padding: 2px 0;
}}

popover.menu contents > list > row,
popover.menu contents > listview > row,
popover.menu scrolledwindow > viewport > list > row,
popover.menu scrolledwindow > listview > row {{
  margin: 0 2px;
  padding: 4px 10px;
  min-height: 18px;
  border-radius: 4px;
}}

popover.menu separator,
popover.menu.background separator {{
  margin: 3px 6px;
  background-color: {p['popoverSeparator']};
}}

selection {{
  background-color: @accent_bg_color;
  color: @accent_fg_color;
}}

tooltip, tooltip.background {{
  background-color: @unity_tooltip;
  color: {p['textOnDark']};
  border-color: {p['tooltipAlternate']};
}}

switch:checked {{
  background-color: @unity_accent;
}}

progressbar > trough > progress,
scale > trough > highlight {{
  background-color: @unity_accent;
}}

scrollbar slider:hover {{
  background-color: @unity_accent_hover;
}}

scrollbar slider:active {{
  background-color: @unity_accent;
}}

entry:focus-within, spinbutton:focus-within, textview:focus {{
  outline-color: {p['focusRing']};
}}

/* GTK4 dark preference hint: {p['preferDark']} */
"""


def _resolve_palette(variant: str) -> dict[str, str]:
    if variant.startswith("breeze-"):
        return _breeze_palette(variant)
    return _palette(variant)


def neutral_buttons_css(variant: str = "dark") -> str:
    p = _resolve_palette(variant)
    return f"""/* Generated by scripts/generate-gtk-themes.py.
 * Neutral (no accent color) Close button override for Unity Ambiance / Breeze GTK3/GTK4.
 */
@define-color unity_close_bg {p['btnPillBg']};
@define-color unity_close_hover {p['btnPillHover']};
@define-color unity_close_fg {p['btnGlyph']};
@define-color unity_close_hover_fg {p['btnGlyphHover']};
"""


def main() -> None:
    targets = (
        ("light", "UnityAmbiance"),
        ("dark", "UnityAmbiance-Dark"),
        ("classiclight", "UnityAmbiance-ClassicLight"),
        ("cream", "UnityAmbiance-Cream"),
        ("breeze-light", "UnityBreeze"),
        ("breeze-dark", "UnityBreeze-Dark"),
        ("breeze-classiclight", "UnityBreeze-ClassicLight"),
    )
    for variant, folder in targets:
        out = ROOT / "gtk" / "themes" / folder
        out.mkdir(parents=True, exist_ok=True)
        (out / "gtk-3.0.css").write_text(gtk3_css_for(variant), encoding="utf-8")
        (out / "gtk-4.0.css").write_text(gtk4_css_for(variant), encoding="utf-8")
        (out / "neutral-buttons.css").write_text(neutral_buttons_css(variant), encoding="utf-8")
        for obsolete_svg in ("close.svg", "maximize.svg", "restore.svg"):
            (out / obsolete_svg).unlink(missing_ok=True)
    print("generate-gtk-themes: wrote Ambiance and Breeze GTK3/GTK4/libadwaita CSS presets")


if __name__ == "__main__":
    main()
