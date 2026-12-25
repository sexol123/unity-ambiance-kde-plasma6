#!/usr/bin/env python3
"""Generate the original Unity Ambiance Plasma 6 styles from shared tokens.

The generator consumes scripts/plasma-contract.json, a semantic inventory of
widget element IDs required by the Plasma 6.7 widget contract. Every SVG is
drawn from scratch by this script; no Breeze or legacy Unity Ambiance artwork
is copied. Output is written as compressed SVGZ packages under plasma/.
"""
from __future__ import annotations

import gzip
import json
import math
import shutil
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
TOKENS = json.loads((ROOT / "design" / "tokens" / "colors.json").read_text(encoding="utf-8"))
CONTRACT = json.loads((ROOT / "scripts" / "plasma-contract.json").read_text(encoding="utf-8"))

DEFAULT_VIEWBOX = {
    "widgets/frame.svg": (64, 64),
    "widgets/lineedit.svg": (64, 64),
    "widgets/listitem.svg": (64, 64),
    "widgets/tabbar.svg": (64, 64),
    "widgets/slider.svg": (64, 64),
    "widgets/scrollbar.svg": (64, 64),
    "widgets/viewitem.svg": (64, 64),
    "widgets/toolbar.svg": (64, 64),
    "widgets/pager.svg": (64, 64),
    "widgets/media-delegate.svg": (64, 64),
    "widgets/scrollwidget.svg": (64, 64),
    "widgets/containment-controls.svg": (64, 64),
    "widgets/dragger.svg": (64, 64),
    "widgets/clock.svg": (64, 64),
    "widgets/analog_meter.svg": (64, 64),
    "widgets/bar_meter_horizontal.svg": (64, 16),
    "widgets/bar_meter_vertical.svg": (16, 64),
    "widgets/branding.svg": (64, 64),
    "widgets/line.svg": (16, 16),
    "widgets/margins-highlight.svg": (64, 64),
    "widgets/picker.svg": (64, 64),
    "widgets/timer.svg": (64, 64),
    "weather/wind-arrows.svg": (44, 44),
    # The Breeze source had no viewBox on these; choose the same usable canvas size.
    "widgets/background.svg": (157, 64),
    "translucent/widgets/background.svg": (157, 64),
}


def hx(value: str) -> str:
    return "#" + value.lstrip("#").lower()


def shell_colors(variant: str) -> dict[str, str]:
    """Return Plasma Shell colour tokens (dark shell surfaces in both variants).

    Unity 7 Ambiance keeps panels, dash, and shell popups dark graphite even
    when application windows use the Light colour scheme. Overriding only the
    panel/header keys from the Light variant preserves the #3C3B37 top panel
    while keeping popup/widget fills, borders, and text dark-shell coherent.
    """
    colors = dict(TOKENS["variants"]["dark"]["colors"])
    if variant == "light":
        light = TOKENS["variants"]["light"]["colors"]
        for key in (
            "panel",
            "panelAlternate",
            "panelBorder",
            "header",
            "headerAlternate",
            "headerInactive",
            "headerInactiveAlternate",
            "panelText",
            "panelTextSecondary",
        ):
            colors[key] = light[key]
    return colors


def css_palette(variant: str) -> dict[str, str]:
    c = shell_colors(variant)
    return {
        "Text": c["textPrimary"],
        "Background": c["window"],
        "Highlight": c["accent"],
        "HighlightedText": c["selectionText"],
        "ViewText": c["textPrimary"],
        "ViewBackground": c["base"],
        "ViewHover": c["baseAlternate"],
        "ViewFocus": c["accent"],
        "ButtonText": c["textPrimary"],
        "ButtonBackground": c["button"],
        "ButtonHover": c["windowAlternate"],
        "ButtonFocus": c["focusRing"],
        "NeutralText": c["neutral"],
        "PositiveText": c["positive"],
        "NegativeText": c["negative"],
        "Frame": c["border"],
        "TooltipText": c["textOnDark"],
        "TooltipBackground": c["tooltip"],
    }


def style_block(pal: dict[str, str]) -> str:
    rules = []
    for key, value in pal.items():
        rules.append(
            f"      .ColorScheme-{key} {{ color:{hx(value)}; stop-color:{hx(value)}; }}"
        )
    return (
        '    <style type="text/css" id="current-color-scheme">\n'
        + "\n".join(rules)
        + "\n    </style>"
    )


class Painter:
    def __init__(self, rel: str, variant: str, palette: dict[str, str], *, edition: str = "flat") -> None:
        self.rel = rel
        self.variant = variant
        self.edition = edition
        self.pal = palette
        self.c = shell_colors(variant)
        self.contract = CONTRACT[rel]["ids"]
        self.contract_set = set(self.contract)
        info_vb = CONTRACT[rel]["viewBox"]
        if info_vb:
            vals = [float(x) for x in info_vb.split()]
            self.minx, self.miny, self.w, self.h = vals
        else:
            self.minx = self.miny = 0.0
            self.w, self.h = DEFAULT_VIEWBOX.get(rel, (64, 64))
        self.items: list[str] = []
        self.defs: list[str] = []
        self.ids: set[str] = set()
        # Content margin hints (prefix -> pixels) recorded while painting 9-slice
        # frames so hint elements carry the intended values.
        self.hint_margins: dict[str, float] = {}
        self.hint_axis_margins: dict[str, tuple[float, float]] = {}
        self.hint_insets: dict[str, float] = {}

    # ---- low level SVG helpers -------------------------------------------------
    def add(self, markup: str, element_id: str | None = None) -> None:
        if element_id is not None:
            if element_id in self.ids:
                return
            if element_id not in self.contract_set:
                return
            self.ids.add(element_id)
        self.items.append(markup)

    def filled_path(
        self,
        element_id: str,
        d: str,
        *,
        cls: str | None = None,
        fill: str | None = None,
        opacity: float = 1.0,
    ) -> None:
        if element_id not in self.contract_set or element_id in self.ids:
            return
        attrs = [f'id="{element_id}"', f'd="{d}"']
        if cls:
            attrs.append(f'class="ColorScheme-{cls}"')
            attrs.append('fill="currentColor"')
        elif fill:
            attrs.append(f'fill="{fill}"')
        else:
            attrs.append('fill="none"')
        if opacity != 1.0:
            attrs.append(f'opacity="{opacity:g}"')
        self.add("<path " + " ".join(attrs) + "/>", element_id)
        self.ids.add(element_id)

    def rect(
        self,
        element_id: str,
        x: float,
        y: float,
        w: float,
        h: float,
        *,
        cls: str | None = None,
        fill: str | None = None,
        opacity: float = 1.0,
        stroke: str | None = None,
        stroke_cls: str | None = None,
        sw: float = 1.0,
        rx: float = 0.0,
    ) -> None:
        if element_id not in self.contract_set or element_id in self.ids:
            return
        if fill is not None:
            fill_attr = f'fill="{fill}"'
        elif cls:
            fill_attr = 'fill="currentColor"'
        else:
            fill_attr = 'fill="none"'
        attrs = [
            f'id="{element_id}"',
            f'x="{x:g}"',
            f'y="{y:g}"',
            f'width="{w:g}"',
            f'height="{h:g}"',
        ]
        if rx:
            attrs.append(f'rx="{rx:g}" ry="{rx:g}"')
        if cls:
            attrs.append(f'class="ColorScheme-{cls}"')
        attrs.append(fill_attr)
        if stroke_cls:
            if cls is None:
                attrs.append(f'stroke="currentColor" class="ColorScheme-{stroke_cls}"')
            else:
                # A shape can only have one currentColor class; keep the fill
                # class and resolve the stroke from the palette directly.
                attrs.append(f'stroke="{self.pal.get(stroke_cls, "#888888")}"')
        elif stroke:
            attrs.append(f'stroke="{stroke}"')
        if (stroke or stroke_cls) and sw:
            attrs.append(f'stroke-width="{sw:g}"')
        if opacity != 1.0:
            attrs.append(f'opacity="{opacity:g}"')
        self.add("<rect " + " ".join(attrs) + "/>", element_id)
        self.ids.add(element_id)

    def circle(
        self,
        element_id: str,
        cx: float,
        cy: float,
        r: float,
        *,
        cls: str = "Background",
        fill: str | None = None,
        stroke: str | None = None,
        sw: float = 1.0,
        opacity: float = 1.0,
    ) -> None:
        if element_id not in self.contract_set:
            return
        attrs = [
            f'id="{element_id}"',
            f'cx="{cx:g}"',
            f'cy="{cy:g}"',
            f'r="{r:g}"',
        ]
        if fill:
            attrs.append(f'fill="{fill}"')
        else:
            attrs.append('fill="currentColor"')
            attrs.append(f'class="ColorScheme-{cls}"')
        if stroke:
            attrs.append(f'stroke="{stroke}" stroke-width="{sw:g}"')
        if opacity != 1.0:
            attrs.append(f'opacity="{opacity:g}"')
        self.add("<circle " + " ".join(attrs) + "/>", element_id)
        self.ids.add(element_id)

    def path(
        self,
        element_id: str,
        d: str,
        *,
        cls: str | None = "Text",
        fill: str = "none",
        stroke: str | None = None,
        sw: float = 1.5,
        opacity: float = 1.0,
        linecap: str = "round",
    ) -> None:
        if element_id not in self.contract_set or element_id in self.ids:
            return
        attrs = [f'id="{element_id}"', f'd="{d}"']
        if cls:
            attrs.append(f'class="ColorScheme-{cls}"')
        if fill == "currentColor":
            attrs.append('fill="currentColor"')
        elif fill == "none":
            attrs.append('fill="none"')
        else:
            attrs.append(f'fill="{fill}"')
        if stroke == "currentColor":
            attrs.append('stroke="currentColor"')
        elif stroke:
            attrs.append(f'stroke="{stroke}"')
        attrs += [
            f'stroke-width="{sw:g}"',
            f'stroke-linecap="{linecap}"',
            'stroke-linejoin="round"',
        ]
        if opacity != 1.0:
            attrs.append(f'opacity="{opacity:g}"')
        self.add("<path " + " ".join(attrs) + "/>", element_id)
        self.ids.add(element_id)

    # ---- geometry helpers ------------------------------------------------------
    @staticmethod
    def _path_rect(x: float, y: float, w: float, h: float, *, tl: float = 0.0, tr: float = 0.0, br: float = 0.0, bl: float = 0.0) -> str:
        """Closed rounded-rectangle path with independently rounded corners."""
        f = lambda v: f"{v:g}"
        out = [f"M {f(x + tl)} {f(y)}", f"H {f(x + w - tr)}"]
        if tr > 0:
            out.append(f"A {f(tr)} {f(tr)} 0 0 1 {f(x + w)} {f(y + tr)}")
        out.append(f"V {f(y + h - br)}")
        if br > 0:
            out.append(f"A {f(br)} {f(br)} 0 0 1 {f(x + w - br)} {f(y + h)}")
        out.append(f"H {f(x + bl)}")
        if bl > 0:
            out.append(f"A {f(bl)} {f(bl)} 0 0 1 {f(x)} {f(y + h - bl)}")
        out.append(f"V {f(y + tl)}")
        if tl > 0:
            out.append(f"A {f(tl)} {f(tl)} 0 0 1 {f(x + tl)} {f(y)}")
        out.append("Z")
        return " ".join(out)

    @classmethod
    def _filled_border_markup(
        cls,
        suffix: str,
        x: float,
        y: float,
        w: float,
        h: float,
        sw: float,
        rx: float,
        b_attrs_str: str,
    ) -> str | None:
        """Return a stroke-free filled border primitive strictly inside [x..x+w, y..y+h].

        Using filled shapes instead of SVG strokes prevents QSvgRenderer's
        boundsOnElement() from expanding tile bounds by sw/2, which otherwise
        creates 1 px transparent horizontal/vertical slits when FrameSvg tiles
        dialog/popup borders.
        """
        if suffix == "center" or sw <= 0.0:
            return None
        t = min(sw, w, h)
        if suffix == "top":
            return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{t:g}" {b_attrs_str}/>'
        if suffix == "bottom":
            return f'<rect x="{x:g}" y="{y + h - t:g}" width="{w:g}" height="{t:g}" {b_attrs_str}/>'
        if suffix == "left":
            return f'<rect x="{x:g}" y="{y:g}" width="{t:g}" height="{h:g}" {b_attrs_str}/>'
        if suffix == "right":
            return f'<rect x="{x + w - t:g}" y="{y:g}" width="{t:g}" height="{h:g}" {b_attrs_str}/>'
        r = max(0.0, min(rx, w, h))
        ir = max(0.0, r - t)
        iw = max(0.0, w - t)
        ih = max(0.0, h - t)
        if suffix == "topleft":
            outer = cls._path_rect(x, y, w, h, tl=r)
            inner = cls._path_rect(x + t, y + t, iw, ih, tl=ir) if iw > 0 and ih > 0 else ""
        elif suffix == "topright":
            outer = cls._path_rect(x, y, w, h, tr=r)
            inner = cls._path_rect(x, y + t, iw, ih, tr=ir) if iw > 0 and ih > 0 else ""
        elif suffix == "bottomleft":
            outer = cls._path_rect(x, y, w, h, bl=r)
            inner = cls._path_rect(x + t, y, iw, ih, bl=ir) if iw > 0 and ih > 0 else ""
        elif suffix == "bottomright":
            outer = cls._path_rect(x, y, w, h, br=r)
            inner = cls._path_rect(x, y, iw, ih, br=ir) if iw > 0 and ih > 0 else ""
        else:
            return None
        d = f"{outer} {inner}".strip()
        return f'<path fill-rule="evenodd" {b_attrs_str} d="{d}"/>'

    def tile_family(
        self,
        family: str,
        *,
        fill_cls: str | None = None,
        fill: str | None = None,
        fill_opacity: float = 1.0,
        border: str | None = None,
        border_cls: str | None = None,
        border_opacity: float = 1.0,
        sw: float = 1.0,
        rx: float = 0.0,
        margin: float = 8.0,
        opacity: float = 1.0,
        indicator: tuple[str, str] | None = None,
        indicator_thickness: float | None = None,
        indicator_opacity: float = 1.0,
        top_sheen: float = 0.0,
        pip_left: bool = False,
        pip_left_color: str = "#FFFFFF",
        pip_left_opacity: float = 0.94,
        arrow_right: bool = False,
        box_w: float | None = None,
        box_h: float | None = None,
    ) -> None:
        """Emit a seamless, stroke-free 9-slice frame.

        Every tile is filled edge-to-edge (with rounded outer corners only on
        the four corner tiles). Outer borders are rendered as filled 1 px strips
        strictly within the tile bounding box so QSvgRenderer::boundsOnElement
        never overflows and tiled popup edges have zero seams or tick marks.
        """
        W = min(self.w, box_w) if box_w is not None else self.w
        H = min(self.h, box_h) if box_h is not None else self.h
        m = max(1.0, min(margin, W / 3.0, H / 3.0))
        self.hint_margins.setdefault(family, m)
        sheen_id = ""
        if top_sheen > 0.0:
            safe_fam = (family or "base").replace("+", "_").replace("-", "_")
            sheen_id = f"sheen-{safe_fam}-{len(self.defs)}"
            self.defs.append(
                f'    <linearGradient id="{sheen_id}" x1="0%" y1="0%" x2="0%" y2="100%">'
                f'<stop offset="0%" stop-color="#FFFFFF" stop-opacity="{top_sheen:.3f}"/>'
                f'<stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>'
                f"</linearGradient>"
            )
        parts = {
            "center": (m, m, max(1.0, W - 2 * m), max(1.0, H - 2 * m)),
            "top": (m, 0, max(1.0, W - 2 * m), m),
            "bottom": (m, H - m, max(1.0, W - 2 * m), m),
            "left": (0, m, m, max(1.0, H - 2 * m)),
            "right": (W - m, m, m, max(1.0, H - 2 * m)),
            "topleft": (0, 0, m, m),
            "topright": (W - m, 0, m, m),
            "bottomleft": (0, H - m, m, m),
            "bottomright": (W - m, H - m, m, m),
        }
        corner_key = {"topleft": "tl", "topright": "tr", "bottomleft": "bl", "bottomright": "br"}
        edge_tiles = {
            "bottom": {"bottom", "bottomleft", "bottomright"},
            "top": {"top", "topleft", "topright"},
            "left": {"left", "topleft", "bottomleft"},
            "right": {"right", "topright", "bottomright"},
        }
        for suffix, (lx, ly, lw, lh) in parts.items():
            eid = f"{family}-{suffix}" if family else suffix
            if eid not in self.contract_set or eid in self.ids:
                continue
            x, y = self.minx + lx, self.miny + ly
            r = max(0.0, min(rx, lw, lh))
            radii = {"tl": 0.0, "tr": 0.0, "br": 0.0, "bl": 0.0}
            if suffix in corner_key:
                radii[corner_key[suffix]] = r
            fpath = self._path_rect(x, y, lw, lh, **radii)
            attrs: list[str]
            if fill_cls:
                attrs = [f'class="ColorScheme-{fill_cls}"', 'fill="currentColor"']
            elif fill is not None:
                attrs = [f'fill="{fill}"']
            else:
                attrs = ['fill="#000000"', 'fill-opacity="0"']
            if fill_opacity != 1.0 and 'fill-opacity="0"' not in attrs:
                attrs.append(f'fill-opacity="{fill_opacity:g}"')
            children = [f'<path {" ".join(attrs)} d="{fpath}"/>']
            if sheen_id and suffix in ("topleft", "top", "topright"):
                children.append(f'<path fill="url(#{sheen_id})" d="{fpath}"/>')
            if (border or border_cls) and sw > 0.0:
                if border_cls:
                    b_attrs_str = f'class="ColorScheme-{border_cls}" fill="currentColor"'
                else:
                    b_attrs_str = f'fill="{border}"'
                if border_opacity != 1.0:
                    b_attrs_str += f' fill-opacity="{border_opacity:g}"'
                b_markup = self._filled_border_markup(suffix, x, y, lw, lh, sw, r, b_attrs_str)
                if b_markup:
                    children.append(b_markup)
            if indicator and suffix in edge_tiles.get(indicator[0], set()):
                edge, color = indicator
                if color.startswith("cls:"):
                    ind_fill = f'class="ColorScheme-{color[4:]}" fill="currentColor"'
                else:
                    ind_fill = f'fill="{color}"'
                if indicator_opacity != 1.0:
                    ind_fill += f' fill-opacity="{indicator_opacity:g}"'
                default_th = 3.0 if edge in ("left", "right") else 2.5
                th = min(lh if edge in ("top", "bottom") else lw, indicator_thickness if indicator_thickness is not None else default_th)
                if edge == "bottom":
                    children.append(f'<rect x="{x:g}" y="{y + lh - th:g}" width="{lw:g}" height="{th:g}" {ind_fill}/>')
                elif edge == "top":
                    children.append(f'<rect x="{x:g}" y="{y:g}" width="{lw:g}" height="{th:g}" {ind_fill}/>')
                elif edge == "left":
                    children.append(f'<rect x="{x:g}" y="{y:g}" width="{th:g}" height="{lh:g}" {ind_fill}/>')
                elif edge == "right":
                    children.append(f'<rect x="{x + lw - th:g}" y="{y:g}" width="{th:g}" height="{lh:g}" {ind_fill}/>')
            if pip_left and suffix == "left":
                py = y + lh / 2.0 - 2.5
                children.append(
                    f'<rect x="{x:g}" y="{py:g}" width="2.4" height="5" rx="1" fill="{pip_left_color}" fill-opacity="{pip_left_opacity:g}"/>'
                )
            if arrow_right and suffix == "right":
                cy_mid = y + lh / 2.0
                ax1 = x + lw
                ax0 = max(x, ax1 - 3.6)
                children.append(
                    f'<path fill="#FFFFFF" fill-opacity="0.96" d="M {ax1:g} {cy_mid - 3.6:g} L {ax0:g} {cy_mid:g} L {ax1:g} {cy_mid + 3.6:g} Z"/>'
                )
            g_open = f'<g id="{eid}"'
            if opacity != 1.0:
                g_open += f' opacity="{opacity:g}"'
            g_open += ">"
            self.add(g_open + "".join(children) + "</g>", eid)

    def unity7_tile_family(
        self,
        family: str,
        *,
        fill_cls: str | None = None,
        fill_top: str = "#3E3C3B",
        fill_bot: str = "#222120",
        fill_opacity: float = 0.90,
        sheen_top: float = 0.40,
        sheen_mid: float = 0.14,
        rim_top_op: float = 0.42,
        rim_op: float = 0.22,
        pip_left: bool = False,
        pip_color: str = "#FFFFFF",
        pip_opacity: float = 0.88,
        arrow_right: bool = False,
        edge_indicator: tuple[str, str, float] | None = None,
    ) -> None:
        """Emit authentic Unity 7 / Unity-Evolution 3D glossy backlit launcher tile (9-slice).

        Uses userSpaceOnUse gradients spanning the full 40x40 inner tile so every
        9-slice piece (top, center, bottom, left, right, corners) joins seamlessly
        with zero horizontal/vertical seams or banding.
        """
        W, H = 52.0, 52.0
        m = 8.0
        pad = 2.0
        rx = 5.5
        self.hint_margins.setdefault(family, m)

        y_top = self.miny + pad
        y_bot = self.miny + H - pad
        y_gloss_end = y_top + (H - 2.0 * pad) * 0.50

        safe_fam = (family or "base").replace("+", "_").replace("-", "_")
        bg_grad_id = f"u7bg-{safe_fam}-{len(self.defs)}"
        if fill_cls:
            # Continuous top-to-bottom 3D depth shading over live ColorScheme-Highlight.
            self.defs.append(
                f'    <linearGradient id="{bg_grad_id}" gradientUnits="userSpaceOnUse" x1="0" y1="{y_top:g}" x2="0" y2="{y_bot:g}">'
                f'<stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.16"/>'
                f'<stop offset="48%" stop-color="#000000" stop-opacity="0.0"/>'
                f'<stop offset="100%" stop-color="#000000" stop-opacity="0.28"/>'
                f"</linearGradient>"
            )
        else:
            self.defs.append(
                f'    <linearGradient id="{bg_grad_id}" gradientUnits="userSpaceOnUse" x1="0" y1="{y_top:g}" x2="0" y2="{y_bot:g}">'
                f'<stop offset="0%" stop-color="{fill_top}" stop-opacity="{fill_opacity:.3f}"/>'
                f'<stop offset="100%" stop-color="{fill_bot}" stop-opacity="{fill_opacity:.3f}"/>'
                f"</linearGradient>"
            )

        gloss_id = f"u7gloss-{safe_fam}-{len(self.defs)}"
        self.defs.append(
            f'    <linearGradient id="{gloss_id}" gradientUnits="userSpaceOnUse" x1="0" y1="{y_top:g}" x2="0" y2="{y_gloss_end:g}">'
            f'<stop offset="0%" stop-color="#FFFFFF" stop-opacity="{sheen_top:.3f}"/>'
            f'<stop offset="55%" stop-color="#FFFFFF" stop-opacity="{sheen_mid:.3f}"/>'
            f'<stop offset="100%" stop-color="#FFFFFF" stop-opacity="0.0"/>'
            f"</linearGradient>"
        )

        # Full tile bounds inside the 44x44 9-slice with a crisp 2 px outer gap so adjacent
        # launcher tiles never fuse together.
        parts = {
            "center": (m, m, W - 2 * m, H - 2 * m),
            "top": (m, 0.0, W - 2 * m, m),
            "bottom": (m, H - m, W - 2 * m, m),
            "left": (0.0, m, m, H - 2 * m),
            "right": (W - m, m, m, H - 2 * m),
            "topleft": (0.0, 0.0, m, m),
            "topright": (W - m, 0.0, m, m),
            "bottomleft": (0.0, H - m, m, m),
            "bottomright": (W - m, H - m, m, m),
        }
        edge_tiles = {
            "bottom": {"bottom", "bottomleft", "bottomright"},
            "top": {"top", "topleft", "topright"},
            "left": {"left", "topleft", "bottomleft"},
            "right": {"right", "topright", "bottomright"},
        }

        for suffix, (lx, ly, lw, lh) in parts.items():
            eid = f"{family}-{suffix}" if family else suffix
            if eid not in self.contract_set or eid in self.ids:
                continue
            x, y = self.minx + lx, self.miny + ly
            # Transparent anchor rect guarantees exact 9-slice cell bounds despite outer pad.
            children = [f'<rect x="{x:g}" y="{y:g}" width="{lw:g}" height="{lh:g}" fill="#000000" fill-opacity="0"/>']

            # Inset tile rectangle inside this 9-slice cell.
            ix = x + (pad if suffix in ("left", "topleft", "bottomleft") else 0.0)
            iy = y + (pad if suffix in ("top", "topleft", "topright") else 0.0)
            iw = lw - (pad if suffix in ("left", "topleft", "bottomleft") else 0.0) - (pad if suffix in ("right", "topright", "bottomright") else 0.0)
            ih = lh - (pad if suffix in ("top", "topleft", "topright") else 0.0) - (pad if suffix in ("bottom", "bottomleft", "bottomright") else 0.0)

            r = min(rx, iw, ih)
            radii = {"tl": 0.0, "tr": 0.0, "br": 0.0, "bl": 0.0}
            if suffix == "topleft":
                radii["tl"] = r
            elif suffix == "topright":
                radii["tr"] = r
            elif suffix == "bottomleft":
                radii["bl"] = r
            elif suffix == "bottomright":
                radii["br"] = r

            fpath = self._path_rect(ix, iy, iw, ih, **radii)
            if fill_cls:
                children.append(f'<path class="ColorScheme-{fill_cls}" fill="currentColor" fill-opacity="{fill_opacity:g}" d="{fpath}"/>')
                children.append(f'<path fill="url(#{bg_grad_id})" d="{fpath}"/>')
            else:
                children.append(f'<path fill="url(#{bg_grad_id})" fill-opacity="1" d="{fpath}"/>')

            # Continuous upper glossy glass reflection spanning top + upper half of middle row.
            if suffix in ("topleft", "top", "topright"):
                children.append(f'<path fill="url(#{gloss_id})" d="{fpath}"/>')
            elif suffix in ("left", "center", "right"):
                gh = max(0.0, min(ih, y_gloss_end - iy))
                if gh > 0.0:
                    gpath = self._path_rect(ix, iy, iw, gh)
                    children.append(f'<path fill="url(#{gloss_id})" d="{gpath}"/>')

            # Uniform 1 px glass bevel border around all outer sides (zero jump at y=8).
            b_rim = self._filled_border_markup(suffix, ix, iy, iw, ih, 1.0, r, f'fill="#FFFFFF" fill-opacity="{rim_op:g}"')
            if b_rim:
                children.append(b_rim)

            # Subtle bottom drop-lip shadow inside the 2 px outer pad for 3D elevation.
            if suffix in ("bottomleft", "bottom", "bottomright"):
                sx = ix + (r * 0.5 if suffix == "bottomleft" else 0.0)
                sw_s = max(0.5, iw - (r * 0.5 if suffix in ("bottomleft", "bottomright") else 0.0))
                children.append(f'<rect x="{sx:g}" y="{iy + ih:g}" width="{sw_s:g}" height="1" fill="#000000" fill-opacity="0.45"/>')

            if edge_indicator and suffix in edge_tiles.get(edge_indicator[0], set()):
                e_dir, e_col, e_op = edge_indicator
                ind_fill = f'class="ColorScheme-{e_col[4:]}" fill="currentColor"' if e_col.startswith("cls:") else f'fill="{e_col}"'
                if e_op != 1.0:
                    ind_fill += f' fill-opacity="{e_op:g}"'
                th = 2.0
                if e_dir == "bottom":
                    children.append(f'<rect x="{ix:g}" y="{y + lh - th:g}" width="{iw:g}" height="{th:g}" {ind_fill}/>')
                elif e_dir == "top":
                    children.append(f'<rect x="{ix:g}" y="{y:g}" width="{iw:g}" height="{th:g}" {ind_fill}/>')
                elif e_dir == "right":
                    children.append(f'<rect x="{x + lw - th:g}" y="{iy:g}" width="{th:g}" height="{ih:g}" {ind_fill}/>')

            if pip_left and suffix == "left":
                py = y + lh / 2.0 - 2.5
                children.append(
                    f'<rect x="{x:g}" y="{py:g}" width="2.2" height="5" rx="1" fill="{pip_color}" fill-opacity="{pip_opacity:g}"/>'
                )

            if arrow_right and suffix == "right":
                cy_mid = y + lh / 2.0
                ax1 = x + lw
                ax0 = max(x + 1.5, ax1 - 5.2)
                children.append(
                    f'<path fill="#000000" fill-opacity="0.35" d="M {ax1:g} {cy_mid - 4.6:g} L {ax0 - 0.7:g} {cy_mid + 0.4:g} L {ax1:g} {cy_mid + 5.2:g} Z"/>'
                )
                children.append(
                    f'<path fill="#FFFFFF" fill-opacity="0.96" d="M {ax1:g} {cy_mid - 4.4:g} L {ax0:g} {cy_mid:g} L {ax1:g} {cy_mid + 4.4:g} Z"/>'
                )

            self.add(f'<g id="{eid}">' + "".join(children) + "</g>", eid)

    def box_family(
        self,
        family: str,
        *,
        fill_cls: str | None = "Background",
        fill: str | None = None,
        fill_opacity: float = 1.0,
        stroke: str | None = None,
        stroke_cls: str | None = None,
        sw: float = 1.0,
        rx: float = 3.0,
        opacity: float = 1.0,
        corner: float | None = None,
        box_w: float | None = 32.0,
        box_h: float | None = 32.0,
    ) -> None:
        """Emit compact 9-slice IDs for a family, only for IDs present in the contract."""
        eff_w = min(self.w, box_w) if box_w is not None else self.w
        eff_h = min(self.h, box_h) if box_h is not None else self.h
        m = corner if corner is not None else max(2.0, min(6.0, min(eff_w, eff_h) / 6))
        self.tile_family(
            family,
            fill_cls=fill_cls,
            fill=fill,
            fill_opacity=fill_opacity,
            border=stroke,
            border_cls=stroke_cls,
            sw=sw,
            rx=rx,
            margin=m,
            opacity=opacity,
            box_w=box_w,
            box_h=box_h,
        )

    def plain_box(
        self,
        *,
        fill_cls: str | None = "Background",
        fill: str | None = None,
        stroke: str | None = None,
        sw: float = 1.0,
        rx: float = 4.0,
        opacity: float = 1.0,
        margin: float = 0.0,
    ) -> None:
        m = max(margin, 4.0, min(8.0, min(self.w, self.h) / 8))
        border = stroke if stroke is not None else self.c["border"]
        self.tile_family("", fill_cls=fill_cls, fill=fill, border=border, sw=sw, rx=rx, margin=m, opacity=opacity)

    def hints(self, *, fill: str = "#ff6600", size: float = 5.0) -> None:
        """Create every hint element declared by the contract in a tidy row."""
        idx = 0
        for eid in self.contract:
            if not (eid.startswith("hint-") or "-hint-" in eid):
                continue
            if eid in self.ids:
                continue
            if "-hint-" in eid:
                prefix, suffix = eid.split("-hint-", 1)
            else:
                prefix, suffix = "", eid[len("hint-"):]
            if suffix == "tile-center":
                w = h = 8.0
            elif suffix == "stretch-borders":
                w = h = 5.0
            elif suffix.endswith("-margin"):
                direction = suffix.split("-", 1)[0]
                if prefix in self.hint_axis_margins:
                    hx_m, hy_m = self.hint_axis_margins[prefix]
                    val = max(0.001, hx_m if direction in ("left", "right") else hy_m)
                else:
                    val = max(0.001, self.hint_margins.get(prefix, 5.0))
                if direction in ("left", "right"):
                    w, h = val, 2.0
                else:
                    w, h = 2.0, val
            elif suffix.endswith("-inset"):
                direction = suffix.split("-", 1)[0]
                inset_val = self.hint_insets.get(prefix, 0.001)
                if direction in ("left", "right"):
                    w, h = inset_val, 4.0
                else:
                    w, h = 4.0, inset_val
            elif suffix == "bar-size":
                w, h = 10.0, 4.0
            elif suffix == "handle-size":
                w = h = 16.0
            elif suffix == "scrollbar-size":
                w, h = 8.0, 12.0
            elif suffix in ("size", "preferred-icon-size"):
                w = h = 16.0
            elif suffix == "rotation-angle":
                w, h = 8.0, 4.0
            elif suffix in ("focus-over-base", "compose-over-border", "show-separator", "glow-radius"):
                w = h = 4.0
            else:
                w = h = size
            x = self.minx + (idx * 7.0) % max(1.0, self.w - w)
            y = self.miny + ((idx // max(1, int(self.w // 7))) * 7.0) % max(1.0, self.h - h)
            idx += 1
            self.rect(eid, x, y, w, h, cls=None, fill=fill, opacity=0.9, rx=0)

    def shadow_family(self, prefix: str = "shadow", *, opacity: float = 0.22, margin: float = 10.0) -> None:
        has_shadow = any(eid == prefix or eid.startswith(prefix + "-") for eid in self.contract)
        if has_shadow:
            W, H = self.w, self.h
            m = max(1.0, min(margin, W / 2.0, H / 2.0))
            self.hint_margins[prefix] = m
            self.hint_insets[prefix] = m

            op0 = f"{opacity:.3f}"
            op1 = f"{opacity * 0.32:.3f}"
            stops = (
                f'<stop offset="0%" stop-color="#000000" stop-opacity="{op0}"/>'
                f'<stop offset="45%" stop-color="#000000" stop-opacity="{op1}"/>'
                f'<stop offset="100%" stop-color="#000000" stop-opacity="0"/>'
            )
            linear_specs = {
                "top": ("0%", "100%", "0%", "0%"),
                "bottom": ("0%", "0%", "0%", "100%"),
                "left": ("100%", "0%", "0%", "0%"),
                "right": ("0%", "0%", "100%", "0%"),
            }
            for edge, (x1, y1, x2, y2) in linear_specs.items():
                self.defs.append(
                    f'    <linearGradient id="{prefix}-grad-{edge}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">'
                    f'{stops}</linearGradient>'
                )
            radial_specs = {
                "topleft": ("100%", "100%"),
                "topright": ("0%", "100%"),
                "bottomleft": ("100%", "0%"),
                "bottomright": ("0%", "0%"),
            }
            for corner, (cx, cy) in radial_specs.items():
                self.defs.append(
                    f'    <radialGradient id="{prefix}-grad-{corner}" cx="{cx}" cy="{cy}" r="100%" fx="{cx}" fy="{cy}">'
                    f'{stops}</radialGradient>'
                )

            parts = {
                "center": (m, m, max(1.0, W - 2 * m), max(1.0, H - 2 * m)),
                "top": (m, 0, max(1.0, W - 2 * m), m),
                "bottom": (m, H - m, max(1.0, W - 2 * m), m),
                "left": (0, m, m, max(1.0, H - 2 * m)),
                "right": (W - m, m, m, max(1.0, H - 2 * m)),
                "topleft": (0, 0, m, m),
                "topright": (W - m, 0, m, m),
                "bottomleft": (0, H - m, m, m),
                "bottomright": (W - m, H - m, m, m),
            }
            for suffix, (lx, ly, lw, lh) in parts.items():
                eid = f"{prefix}-{suffix}"
                if eid not in self.contract_set or eid in self.ids:
                    continue
                x, y = self.minx + lx, self.miny + ly
                if suffix == "center":
                    child = f'<rect x="{x:g}" y="{y:g}" width="{lw:g}" height="{lh:g}" fill="#000000" fill-opacity="0"/>'
                else:
                    child = f'<rect x="{x:g}" y="{y:g}" width="{lw:g}" height="{lh:g}" fill="url(#{prefix}-grad-{suffix})"/>'
                self.add(f'<g id="{eid}">{child}</g>', eid)

        standard = {"center", "top", "bottom", "left", "right", "topleft", "topright", "bottomleft", "bottomright"}
        for eid in self.contract:
            if eid == prefix or eid.startswith(prefix + "-"):
                if "-hint-" in eid or eid in self.ids:
                    continue
                suffix = eid[len(prefix):].lstrip("-")
                # Auxiliary shadow elements (for example shadow-side) are not
                # used by FrameSvg; keep them tiny instead of drawing a large
                # dark overlay.
                if suffix not in standard:
                    self.rect(eid, self.minx, self.miny, 1.0, 1.0, fill="#000000", opacity=0.001)

    def finish(self) -> str:
        # Hints carry geometry (margin/inset sizes), so create them before the
        # generic placeholder pass.
        self.hints()
        # Fill any contract IDs that a painter did not cover with a neutral,
        # correctly-classed placeholder so the semantic contract is complete.
        for eid in self.contract:
            if eid in self.ids:
                continue
            if any(k in eid for k in ("selected", "active", "pressed", "checked", "progress", "attention")):
                self.rect(eid, self.minx + 2, self.miny + 2, max(1, self.w - 4), max(1, self.h - 4), cls="Highlight", rx=2)
            elif any(k in eid for k in ("hover", "focus")):
                self.rect(eid, self.minx + 2, self.miny + 2, max(1, self.w - 4), max(1, self.h - 4), cls="ButtonHover", rx=2)
            else:
                self.rect(eid, self.minx + 2, self.miny + 2, max(1, self.w - 4), max(1, self.h - 4), cls="Background", rx=2)
        body = "\n    ".join(self.items)
        defs_extra = ("\n" + "\n".join(self.defs)) if self.defs else ""
        return (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w:g}" height="{self.h:g}" '
            f'viewBox="{self.minx:g} {self.miny:g} {self.w:g} {self.h:g}">\n'
            "  <defs>\n"
            + style_block(self.pal)
            + defs_extra
            + "\n  </defs>\n  "
            + body
            + "\n</svg>\n"
        )


# ---------------------------------------------------------------------------
# Per-file painters
# ---------------------------------------------------------------------------


def paint_background(p: Painter, *, mode: str, fill_cls: str | None = "Background") -> None:
    c = p.c
    is_classic = p.edition == "classic"
    is_opaque_rel = p.rel.startswith(("opaque/", "solid/"))
    if mode == "panel":
        if is_classic:
            # Classic Unity 7 aubergine-tinted smoky glass dock/panel; borderless
            # flush edges prevent a visible 1px seam where top panel and left dock meet.
            panel_fill = "#281925" if p.variant == "light" else "#20131E"
            panel_op = 1.0 if is_opaque_rel else 0.90
            p.tile_family(
                "",
                fill=panel_fill,
                fill_opacity=panel_op,
                border=None,
                sw=0.0,
                rx=0.0,
                margin=4.0,
            )
        else:
            p.tile_family("", fill=c["panel"], border=None, sw=0.0, rx=0.0, margin=4.0)
        p.hint_axis_margins[""] = (4.0, 2.0)
        p.hint_margins.setdefault("thick", 4.0)
        if "thick-center" in p.contract_set:
            p.rect("thick-center", p.minx, p.miny, p.w, p.h, fill=c["panelAlternate"], opacity=0.001)
        p.shadow_family("shadow", opacity=0.16 if is_classic else 0.15, margin=4.0)
    elif mode == "tooltip":
        p.tile_family(
            "",
            fill="#281C26" if is_classic else c["tooltip"],
            border="#78726B" if is_classic else "#5A5852",
            sw=1.0,
            rx=5.0 if is_classic else 4.0,
            margin=6.0,
            top_sheen=0.06 if is_classic else 0.0,
            box_w=44.0,
            box_h=44.0,
        )
        p.shadow_family("shadow", opacity=0.28, margin=10.0)
    elif mode == "translucent":
        p.tile_family(
            "",
            fill="#322E2C" if is_classic else None,
            fill_cls=None if is_classic else fill_cls,
            border="#78726B" if is_classic else "#5A5852",
            sw=1.0,
            rx=6.0 if is_classic else 5.0,
            margin=8.0 if is_classic else 6.0,
            opacity=0.93,
            top_sheen=0.07 if is_classic else 0.0,
            box_w=44.0,
            box_h=44.0,
        )
        p.shadow_family("shadow", opacity=0.28, margin=10.0)
    else:
        p.tile_family(
            "",
            fill="#34312E" if is_classic else None,
            fill_cls=None if is_classic else fill_cls,
            border="#78726B" if is_classic else "#5A5852",
            sw=1.0,
            rx=6.0 if is_classic else 5.0,
            margin=8.0 if is_classic else 6.0,
            top_sheen=0.07 if is_classic else 0.0,
            box_w=44.0,
            box_h=44.0,
        )
        p.shadow_family("shadow", opacity=0.28, margin=10.0)
    if "toolbutton-pressed-center" in p.contract_set:
        p.rect("toolbutton-pressed-center", 8, 8, 24, 24, cls="Highlight", opacity=0.32, rx=3)


def paint_button(p: Painter) -> None:
    sheen = 0.14 if p.edition == "classic" else 0.0
    p.tile_family("normal", fill="#4C4B45", border="#67635E", sw=1.0, rx=3.5, margin=4.0, top_sheen=sheen, box_w=32.0, box_h=32.0)
    p.tile_family("hover", fill="#58564F", border="#8C877E", sw=1.0, rx=3.5, margin=4.0, top_sheen=sheen * 1.2, box_w=32.0, box_h=32.0)
    p.tile_family("pressed", fill_cls="Highlight", fill_opacity=0.38, border_cls="Highlight", sw=1.0, rx=3.5, margin=4.0, box_w=32.0, box_h=32.0)
    p.tile_family("focus", fill="#000000", fill_opacity=0.0, border_cls="Highlight", sw=1.5, rx=3.5, margin=4.0, box_w=32.0, box_h=32.0)
    p.tile_family("toolbutton-hover", fill="#FFFFFF", fill_opacity=0.10, border="#67635E", sw=1.0, rx=3.5, margin=4.0, top_sheen=sheen, box_w=32.0, box_h=32.0)
    p.tile_family("toolbutton-focus", fill="#000000", fill_opacity=0.0, border_cls="Highlight", sw=1.0, rx=3.5, margin=4.0, box_w=32.0, box_h=32.0)
    p.tile_family("toolbutton-pressed", fill_cls="Highlight", fill_opacity=0.32, border_cls="Highlight", sw=1.0, rx=3.5, margin=4.0, box_w=32.0, box_h=32.0)
    p.shadow_family("shadow", opacity=0.12, margin=4.0)
    for eid in ("normal-hint-compose-over-border", "pressed-hint-compose-over-border"):
        if eid in p.contract_set:
            p.rect(eid, 0, 0, 4, 4, fill="#00ff00", opacity=0.9)


def paint_lineedit(p: Painter) -> None:
    # Match KDE Plasma 6 TextField.qml / SearchField.qml overlay contract (Breeze):
    # - `base` owns the 6 px inner padding around text & inline search/clear icons.
    # - `hover` and `focus` overlay `base` with 0.001 margins and transparent centers
    #   so TextField.qml's negative-margin anchoring never bloats the border outside
    #   the input bounds.
    # - `focusframe` adds a crisp 2 px outer keyboard-focus halo.
    p.box_family("base", fill_cls="ViewBackground", stroke="#5A5852", sw=1.0, rx=4.0, corner=6.0)
    p.box_family("hover", fill_cls=None, fill="#000000", fill_opacity=0.0, stroke="#8C877E", sw=1.0, rx=4.0, corner=6.0)
    p.box_family("focus", fill_cls=None, fill="#000000", fill_opacity=0.0, stroke_cls="Highlight", sw=1.25, rx=4.0, corner=6.0)
    p.box_family("focusframe", fill_cls=None, fill="#000000", fill_opacity=0.0, stroke_cls="Highlight", sw=1.5, rx=5.0, corner=6.0)
    p.hint_margins["base"] = 6.0
    p.hint_margins["hover"] = 0.001
    p.hint_margins["focus"] = 0.001
    p.hint_margins["focusframe"] = 2.0
    if "hint-focus-over-base" in p.contract_set:
        p.rect("hint-focus-over-base", 0, 0, 4, 4, fill="#ff00ff", opacity=0.9)


def paint_frame(p: Painter) -> None:
    p.box_family("sunken", fill_cls="ViewBackground", stroke="#52504A", sw=1.0, rx=3.5, corner=6.0)
    p.box_family("plain", fill_cls="Background", stroke="#52504A", sw=1.0, rx=3.5, corner=6.0)
    p.box_family("raised", fill_cls="ButtonBackground", stroke="#5A5852", sw=1.0, rx=3.5, corner=6.0)


def paint_lineedit_like(p: Painter) -> None:
    paint_frame(p)


def paint_listitem(p: Painter) -> None:
    # Keep normal list rows transparent over popup surfaces (matching Breeze)
    # and section headers borderless so lists never draw horizontal edge ticks.
    p.box_family("normal", fill_cls=None, fill="#000000", fill_opacity=0.0, rx=3.0, corner=3.0)
    p.box_family("hover", fill_cls=None, fill="#FFFFFF", fill_opacity=0.08, rx=3.0, corner=3.0)
    p.box_family("pressed", fill_cls="Highlight", rx=3.0, corner=3.0)
    p.box_family("section", fill_cls=None, fill="#FFFFFF", fill_opacity=0.05, rx=2.0, corner=3.0)
    p.rect("separator", 4, p.h / 2 - 0.5, p.w - 8, 1, fill="#52504A", opacity=0.65)


def paint_viewitem(p: Painter) -> None:
    p.box_family("normal", fill_cls=None, fill="#000000", fill_opacity=0.0, rx=3.0, corner=3.0)
    p.box_family("hover", fill_cls=None, fill="#FFFFFF", fill_opacity=0.10, rx=3.0, corner=3.0)
    p.box_family("selected", fill_cls="Highlight", rx=3.0, corner=3.0)
    p.box_family("selected+hover", fill_cls="Highlight", rx=3.0, corner=3.0)


def paint_menubaritem(p: Painter) -> None:
    p.box_family("normal", fill_cls=None, fill="#000000", fill_opacity=0.0, rx=2.5, corner=3.0)
    p.box_family("hover", fill_cls=None, fill="#FFFFFF", fill_opacity=0.12, rx=2.5, corner=3.0)
    p.box_family("pressed", fill_cls="Highlight", rx=2.5, corner=3.0)


def paint_toolbar(p: Painter) -> None:
    p.box_family("", fill_cls="ButtonBackground", stroke="#52504A", sw=1.0, rx=0.0, corner=4.0)


def paint_tabbar(p: Painter) -> None:
    # Plasma TabBar naming: north-active-tab sits ABOVE content, so its accent
    # underline faces the content at the bottom edge (matching Breeze) and
    # tracks KDE's dynamic ColorScheme-Highlight accent colour.
    for side, edge in (("north", "bottom"), ("south", "top"), ("west", "right"), ("east", "left")):
        p.tile_family(
            f"{side}-active-tab",
            fill="#000000",
            fill_opacity=0.0,
            border=None,
            sw=0.0,
            rx=0.0,
            margin=4.0,
            indicator=(edge, "cls:Highlight"),
            indicator_thickness=2.5,
            box_w=32.0,
            box_h=24.0,
        )


def paint_plasmoidheading(p: Painter) -> None:
    c = p.c
    sheen = 0.14 if p.edition == "classic" else 0.0
    p.hint_margins.setdefault("", 4.0)
    p.tile_family(
        "header",
        fill="#2B2329" if p.edition == "classic" else c["header"],
        border=None,
        sw=0.0,
        rx=0.0,
        margin=4.0,
        indicator=("bottom", "#5A5550"),
        indicator_thickness=1.0,
        top_sheen=sheen,
        box_w=44.0,
        box_h=32.0,
    )
    p.tile_family(
        "footer",
        fill="#34312E" if p.edition == "classic" else c["window"],
        border=None,
        sw=0.0,
        rx=0.0,
        margin=4.0,
        indicator=("top", "#5A5550"),
        indicator_thickness=1.0,
        box_w=44.0,
        box_h=32.0,
    )


def paint_pager(p: Painter) -> None:
    p.box_family("normal", fill_cls="ButtonBackground", stroke="#5A5852", sw=1.0, rx=2.0, corner=3.0)
    p.box_family("hover", fill_cls="ButtonHover", stroke="#8C877E", sw=1.0, rx=2.0, corner=3.0)
    p.box_family("active", fill_cls="Highlight", rx=2.0, corner=3.0)


def paint_tasks(p: Painter) -> None:
    c = p.c
    directions = {"": "bottom", "north-": "bottom", "west-": "left", "east-": "right"}
    if p.edition == "classic":
        # Authentic Unity 7 / Unity-Evolution 3D glossy backlit Launcher tiles:
        # unlaunched pinned icons have no tile; running apps sit inside glossy dark
        # 3D glass tiles with crisp bevel rims; the active app lights up in full
        # ColorScheme-Highlight 3D glass with a bold white inward triangle on the right edge.
        classic_states = {
            # state: (fill_cls, fill_top, fill_bot, fill_op, sheen_top, sheen_mid, rim_top, rim_op, pip_l, pip_col, pip_op, arrow_r, horiz_ind)
            "normal": (None, "#504E4C", "#252423", 0.88, 0.34, 0.10, 0.34, 0.30, False, "#FFFFFF", 0.92, False, ("cls:Highlight", 0.72)),
            "minimized": (None, "#363433", "#1B1A19", 0.50, 0.12, 0.04, 0.20, 0.18, False, "#B8B3AA", 0.76, False, ("#B8B3AA", 0.78)),
            "hover": (None, "#5D5A57", "#2E2C2B", 0.92, 0.40, 0.12, 0.40, 0.38, False, "#FFFFFF", 0.94, False, ("#FFFFFF", 0.38)),
            "focus": ("Highlight", "#DD4814", "#B5380D", 0.90, 0.42, 0.12, 0.42, 0.38, False, "#FFFFFF", 0.96, True, ("cls:Highlight", 1.0)),
            "attention": ("Highlight", "#F06024", "#C83E0E", 0.96, 0.46, 0.14, 0.46, 0.42, False, "#FFFFFF", 0.98, False, ("cls:Highlight", 1.0)),
            "progress": ("Highlight", "#DD4814", "#B5380D", 0.70, 0.34, 0.10, 0.36, 0.30, False, "#FFFFFF", 0.94, False, ("cls:Highlight", 0.95)),
        }
        for direction, edge in directions.items():
            is_west = direction == "west-"
            for state, (f_cls, f_top, f_bot, f_op, sh_t, sh_m, r_top, r_op, pip_l, pip_col, pip_op, arrow_r, h_ind) in classic_states.items():
                fam = f"{direction}{state}"
                if not any(eid.startswith(fam + "-") for eid in p.contract_set):
                    continue
                e_ind = (edge, h_ind[0], h_ind[1]) if (not is_west and h_ind) else None
                p.unity7_tile_family(
                    fam,
                    fill_cls=f_cls,
                    fill_top=f_top,
                    fill_bot=f_bot,
                    fill_opacity=f_op,
                    sheen_top=sh_t,
                    sheen_mid=sh_m,
                    rim_top_op=r_top,
                    rim_op=r_op,
                    pip_left=(pip_l and is_west),
                    pip_color=pip_col,
                    pip_opacity=pip_op,
                    arrow_right=(arrow_r and is_west),
                    edge_indicator=e_ind,
                )
        # Crucial for 3D glossy 9-slice tiles: instruct KSvg::FrameSvg to stretch
        # left/right/top/bottom border slices in lockstep with center instead of
        # tiling them (tiling repeats the bright top gloss near bottom corners on
        # tiles taller than the SVG's natural slice height).
        if "hint-stretch-borders" not in p.ids:
            p.items.append(
                '<rect id="hint-stretch-borders" x="0" y="0" width="5" height="5" fill="#ff6600" opacity="0.9"/>'
            )
            p.ids.add("hint-stretch-borders")
    else:
        # Modern Flat Unity 7.4+ style: distinct running (normal), minimized,
        # hover, and active (focus) indicators so minimized apps never blend
        # into unlaunched pinned icons on the dock or bottom panel.
        states = {
            # state: (fill, fill_cls, fill_opacity, indicator_color, ind_opacity, ind_thickness)
            "normal": ("#000000", None, 0.0, "cls:Highlight", 0.72, 2.5),
            "minimized": ("#000000", None, 0.0, "#B8B3AA", 0.85, 2.5),
            "hover": ("#FFFFFF", None, 0.08, "#FFFFFF", 0.35, 2.0),
            "focus": ("#FFFFFF", None, 0.11, "cls:Highlight", 1.0, 3.0),
            "attention": (None, "Highlight", 0.26, "cls:Highlight", 1.0, 3.0),
            "progress": ("#FFFFFF", None, 0.09, "cls:Highlight", 1.0, 3.0),
        }
        for direction, edge in directions.items():
            for state, (fill, fill_cls, fill_opacity, indicator_color, ind_op, ind_th) in states.items():
                fam = f"{direction}{state}"
                if not any(eid.startswith(fam + "-") for eid in p.contract_set):
                    continue
                indicator = (edge, indicator_color) if indicator_color else None
                p.tile_family(
                    fam,
                    fill=fill,
                    fill_cls=fill_cls,
                    fill_opacity=fill_opacity,
                    rx=3.5,
                    margin=4.0,
                    indicator=indicator,
                    indicator_thickness=ind_th,
                    indicator_opacity=ind_op,
                    box_w=36.0,
                    box_h=36.0,
                )
    # Unity 7 / Ubuntu Dock style crisp dual circular pips for grouped windows
    # instead of a sharp '<' chevron that clashes with the left dock edge.
    expander_pips = {
        "group-expander-bottom": ((5.5, 10.5), (10.5, 10.5)),
        "group-expander-top": ((5.5, 5.5), (10.5, 5.5)),
        "group-expander-left": ((5.5, 5.5), (5.5, 10.5)),
        "group-expander-right": ((10.5, 5.5), (10.5, 10.5)),
    }
    for eid, coords in expander_pips.items():
        if eid in p.contract_set and eid not in p.ids:
            dots = "".join(
                f'<circle cx="{cx:g}" cy="{cy:g}" r="1.55" fill="{c["panelText"]}" fill-opacity="0.94" stroke="#181715" stroke-opacity="0.45" stroke-width="0.5"/>'
                for cx, cy in coords
            )
            p.add(
                f'<g id="{eid}">'
                f'<rect x="0" y="0" width="16" height="16" fill="#000000" fill-opacity="0"/>'
                f"{dots}"
                f"</g>",
                eid,
            )


def paint_switch(p: Painter) -> None:
    track_w = 38.0
    track_h = 20.0
    track_y = 2.0
    r = track_h / 2.0
    cap_w = r
    mid_w = track_w - 2.0 * cap_w
    for side, cls_name, fill in (
        ("active", "Highlight", None),
        ("inactive", None, "#5A5852"),
    ):
        p.filled_path(
            f"{side}-left",
            p._path_rect(2.0, track_y, cap_w, track_h, tl=r, bl=r),
            cls=cls_name,
            fill=fill,
        )
        p.filled_path(
            f"{side}-center",
            p._path_rect(2.0 + cap_w, track_y, mid_w, track_h),
            cls=cls_name,
            fill=fill,
        )
        p.filled_path(
            f"{side}-right",
            p._path_rect(2.0 + cap_w + mid_w, track_y, cap_w, track_h, tr=r, br=r),
            cls=cls_name,
            fill=fill,
        )
    for eid, inner in (
        ("handle", '<circle cx="10" cy="10" r="8" fill="#FFFFFF"/>'),
        ("handle-hover", '<circle cx="10" cy="10" r="8.2" fill="#FFFFFF" class="ColorScheme-Highlight" stroke="currentColor" stroke-width="1.4"/>'),
        ("handle-pressed", '<circle cx="10" cy="10" r="7.8" fill="#F2F1F0" class="ColorScheme-Highlight" stroke="currentColor" stroke-width="1.4"/>'),
        ("handle-focus", '<circle cx="10" cy="10" r="8.6" fill="#000000" fill-opacity="0" class="ColorScheme-Highlight" stroke="currentColor" stroke-width="1.8"/>'),
        ("handle-shadow", '<circle cx="10" cy="11.2" r="8" fill="#000000" fill-opacity="0.24"/>'),
    ):
        if eid in p.contract_set and eid not in p.ids:
            p.add(
                f'<g id="{eid}"><rect x="0" y="0" width="20" height="20" fill="#000000" fill-opacity="0"/>{inner}</g>',
                eid,
            )
    if "hint-bar-size" in p.contract_set:
        p.rect("hint-bar-size", 0, 0, track_w, track_h, fill="#ff6600", opacity=0.9)
        p.ids.add("hint-bar-size")
    if "hint-stretch-borders" in p.contract_set:
        p.rect("hint-stretch-borders", 0, 0, 5, 5, fill="#ff6600", opacity=0.9)
        p.ids.add("hint-stretch-borders")


def paint_checkmarks(p: Painter) -> None:
    if "checkbox" in p.contract_set:
        p.items.append(
            '<g id="checkbox">'
            '<rect x="1" y="1" width="14" height="14" rx="2.5" class="ColorScheme-Highlight" fill="currentColor" stroke="currentColor" stroke-width="1"/>'
            '<path d="M 4 8.2 L 6.8 11 L 12 5.2" fill="none" stroke="#FFFFFF" stroke-width="1.9" '
            'stroke-linecap="round" stroke-linejoin="round"/></g>'
        )
        p.ids.add("checkbox")
    if "radiobutton" in p.contract_set:
        p.items.append(
            '<g id="radiobutton">'
            '<circle cx="8" cy="24" r="7" class="ColorScheme-Highlight" fill="currentColor" stroke="currentColor" stroke-width="1"/>'
            '<circle cx="8" cy="24" r="3" fill="#FFFFFF"/></g>'
        )
        p.ids.add("radiobutton")


def paint_radiobutton(p: Painter) -> None:
    specs = {
        "normal": '<circle cx="10" cy="10" r="8.2" fill="#2E2D2A" stroke="#8C877E" stroke-width="1.5"/>',
        "hover": '<circle cx="10" cy="10" r="8.2" fill="#373632" class="ColorScheme-Highlight" stroke="currentColor" stroke-width="1.6"/>',
        "focus": '<circle cx="10" cy="10" r="8.4" fill="#373632" class="ColorScheme-Highlight" stroke="currentColor" stroke-width="2"/>',
        "checked": '<circle cx="10" cy="10" r="8.2" class="ColorScheme-Highlight" fill="currentColor" stroke="currentColor" stroke-width="1.2"/>',
        "symbol": '<circle cx="10" cy="10" r="3.5" fill="#FFFFFF"/>',
    }
    for eid, inner in specs.items():
        if eid in p.contract_set and eid not in p.ids:
            p.add(
                f'<g id="{eid}"><rect x="0" y="0" width="20" height="20" fill="#000000" fill-opacity="0"/>{inner}</g>',
                eid,
            )
    if "hint-size" in p.contract_set:
        p.rect("hint-size", 0, 0, 20, 20, fill="#ff6600", opacity=0.9)
        p.ids.add("hint-size")


def paint_slider(p: Painter) -> None:
    p.tile_family("groove", fill="#2A2927", border="#5A5852", sw=1.0, rx=2.5, margin=2.0, box_w=18.0, box_h=6.0)
    p.tile_family("groove-highlight", fill_cls="Highlight", border=None, sw=0.0, rx=2.5, margin=2.0, box_w=18.0, box_h=6.0)
    handle_specs = (
        (("horizontal-slider-handle", "vertical-slider-handle"), '<circle cx="10" cy="10" r="8" fill="#F2F1F0" stroke="#5A5852" stroke-width="1.3"/>'),
        (("horizontal-slider-hover", "vertical-slider-hover"), '<circle cx="10" cy="10" r="8.2" fill="#FFFFFF" class="ColorScheme-Highlight" stroke="currentColor" stroke-width="1.7"/>'),
        (("horizontal-slider-focus", "vertical-slider-focus"), '<circle cx="10" cy="10" r="8.4" fill="#FFFFFF" class="ColorScheme-Highlight" stroke="currentColor" stroke-width="2"/>'),
        (("vertical-slider-shadow", "horizontal-slider-shadow"), '<circle cx="10" cy="11.2" r="8.2" fill="#000000" fill-opacity="0.22"/>'),
    )
    for eids, inner in handle_specs:
        for eid in eids:
            if eid in p.contract_set and eid not in p.ids:
                p.add(
                    f'<g id="{eid}"><rect x="0" y="0" width="20" height="20" fill="#000000" fill-opacity="0"/>{inner}</g>',
                    eid,
                )
    if "hint-handle-size" in p.contract_set:
        p.rect("hint-handle-size", 0, 0, 20, 20, fill="#ff6600", opacity=0.9)
        p.ids.add("hint-handle-size")


def paint_scrollbar(p: Painter) -> None:
    c = p.c
    # Base strips per orientation.
    for orient in ("background-horizontal", "background-vertical"):
        p.box_family(orient, fill_cls="ButtonBackground", opacity=0.55, rx=3, corner=4)
    p.box_family("slider", fill_cls="Frame", opacity=0.95, rx=4, corner=4)
    p.box_family("mouseover-slider", fill_cls="ButtonHover", opacity=0.9, rx=4, corner=4)
    for suffix, (x, y, w, h) in {
        "top": (4, 0, p.w - 8, 4),
        "bottom": (4, p.h - 4, p.w - 8, 4),
        "left": (0, 4, 4, p.h - 8),
        "right": (p.w - 4, 4, 4, p.h - 8),
        "center": (4, 4, p.w - 8, p.h - 8),
    }.items():
        for fam in ("background-horizontal", "background-vertical", "slider", "mouseover-slider"):
            eid = f"{fam}-{suffix}"
            if eid in p.contract_set and eid not in p.ids:
                p.rect(eid, x, y, w, h, cls="Frame" if fam.startswith("slider") else "ButtonBackground", rx=3)
    if "private-hint-show-separator" in p.contract_set:
        p.rect("private-hint-show-separator", 0, 0, 4, 4, fill="#00ffff", opacity=0.9)
        p.ids.add("private-hint-show-separator")
    if "hint-scrollbar-size" in p.contract_set:
        p.rect("hint-scrollbar-size", 0, 0, 8, 12, fill="#ff6600", opacity=0.9)
        p.ids.add("hint-scrollbar-size")


def paint_actionbutton(p: Painter) -> None:
    c = p.c
    families = ["22-22", "24-24", "16-16"]
    for fam in families:
        p.box_family(fam, fill_cls="ButtonBackground", stroke=c["border"], sw=1, rx=3, corner=4)
        for state, stroke, fill in (
            ("normal", c["border"], "ButtonBackground"),
            ("hover", c["borderStrong"], "ButtonHover"),
            ("pressed", c["selection"], "ButtonBackground"),
            ("focus", c["focusRing"], "ButtonBackground"),
        ):
            eid = f"{fam}-{state}"
            if eid in p.contract_set:
                size = float(fam.split("-")[0])
                p.rect(eid, 0, 0, size, size, cls=fill, stroke=stroke, sw=1.5 if state == "focus" else 1, rx=3)
    for state, cls in (("normal", "ButtonBackground"), ("hover", "ButtonHover"), ("pressed", "ButtonBackground"), ("focus", "ButtonBackground")):
        if state in p.contract_set:
            p.rect(state, 4, 4, p.w - 8, p.h - 8, cls=cls, rx=3)


def paint_action_overlays(p: Painter) -> None:
    c = p.c
    for action in ("add", "remove", "open"):
        for state in ("normal", "hover", "pressed"):
            eid = f"{action}-{state}"
            if eid not in p.contract_set:
                continue
            fill = c["selection"] if state == "pressed" else (c["accentHover"] if state == "hover" else c["selection"])
            p.circle(eid, p.w / 2, p.h / 2, min(p.w, p.h) / 2 - 2, fill=fill)
            # Child glyph uses inline path inside a group is simpler; circle alone
            # already communicates the overlay state.
    # Glyphs layered as separate SVG groups with generated non-contract children.
    p.items.append(
        f'<g fill="none" stroke="{c["selectionText"]}" stroke-width="2.2" stroke-linecap="round">'
        f'<path d="M 12 18 H 24 M 18 12 V 24"/>'
        f'<path d="M 12 18 H 24"/>'
        f'<path d="M 14 14 L 24 18 L 14 22 Z"/></g>'
    )


def paint_arrows(p: Painter) -> None:
    # Each arrow group includes a square 22x22 invisible bounding box so
    # QSvgRenderer::boundsOnElement preserves a 1:1 aspect ratio and never
    # stretches chevrons vertically in Plasma / Kirigami headers.
    arrows = {
        "up-arrow": (0, 0, "M 6.5 13.5 L 11 8.5 L 15.5 13.5"),
        "down-arrow": (22, 0, "M 6.5 8.5 L 11 13.5 L 15.5 8.5"),
        "left-arrow": (0, 22, "M 13.5 6.5 L 8.5 11 L 13.5 15.5"),
        "right-arrow": (22, 22, "M 8.5 6.5 L 13.5 11 L 8.5 15.5"),
    }
    for eid, (ox, oy, rel_d) in arrows.items():
        if eid in p.contract_set:
            p.add(
                f'<g id="{eid}" transform="translate({ox},{oy})">'
                f'<rect x="0" y="0" width="22" height="22" fill="#000000" fill-opacity="0"/>'
                f'<path d="{rel_d}" fill="none" class="ColorScheme-Text" stroke="currentColor" '
                f'stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"/>'
                f"</g>",
                eid,
            )


def paint_configuration_icons(p: Painter) -> None:
    c = p.c
    icons = {
        "menu": "M 4 5 H 12 M 4 9 H 12 M 4 13 H 12",
        "configure": "M 8 4 L 9.5 6 L 12 6.5 L 10.5 8.5 L 10.5 11 L 8 10 L 5.5 11 L 5.5 8.5 L 4 6.5 L 6.5 6 Z",
        "rotate": "M 11 8 A 4 4 0 1 1 8 4 M 8 2 L 8 6 L 11 5",
        "move": "M 8 2 V 14 M 2 8 H 14 M 6 4 L 8 2 L 10 4 M 6 12 L 8 14 L 10 12 M 4 6 L 2 8 L 4 10 M 12 6 L 14 8 L 12 10",
        "size-vertical": "M 8 3 V 13 M 5 6 L 8 3 L 11 6 M 5 10 L 8 13 L 11 10",
        "size-horizontal": "M 3 8 H 13 M 6 5 L 3 8 L 6 11 M 10 5 L 13 8 L 10 11",
        "size-diagonal-tr2bl": "M 4 4 L 12 12 M 4 8 L 4 4 L 8 4 M 8 12 L 12 12 L 12 8",
        "size-diagonal-tl2br": "M 4 12 L 12 4 M 4 8 L 4 12 L 8 12 M 8 4 L 12 4 L 12 8",
        "maximize": "M 4 4 H 12 V 12 H 4 Z",
        "unmaximize": "M 5 7 H 12 V 13 H 5 Z M 7 7 V 5 H 13 V 11 H 12",
        "status": "M 4 4 H 12 V 12 H 4 Z M 6 4 V 12",
        "collapse": "M 4 6 L 8 10 L 12 6",
        "return-to-source": "M 12 5 H 7 V 3 L 3 6 L 7 9 V 7 H 12 Z",
        "restore": "M 5 7 H 12 V 13 H 5 Z M 7 7 V 4 H 13 V 10 H 12",
        "help": "M 5 6 A 3 3 0 1 1 8 9 V 10 M 8 12 V 12.5",
        "delete": "M 4 5 H 12 M 6 5 V 13 H 10 V 5 M 6 3 H 10",
        "add": "M 8 4 V 12 M 4 8 H 12",
        "remove": "M 4 8 H 12",
        "close": "M 4 4 L 12 12 M 12 4 L 4 12",
        "showbackground": "M 2 4 H 14 V 12 H 2 Z M 4 6 H 12 V 10 H 4 Z",
    }
    for eid, d in icons.items():
        p.path(eid, d, cls="ButtonText", stroke="currentColor", sw=1.5)
    if not all(eid in p.ids for eid in p.contract):
        # Some IDs (such as size/maximize grouping) might be groups; fallback
        # placeholder elements are added in finish().
        pass


def paint_busy(p: Painter) -> None:
    c = p.c
    cx, cy = p.w / 2, p.h / 2
    for eid in p.contract:
        if eid.startswith("ellipse"):
            p.path(eid, f"M {cx-10} {cy} A 10 10 0 0 1 {cx+10} {cy}", cls="Highlight", stroke="currentColor", sw=3)
    if "hint-rotation-angle" in p.contract_set:
        p.rect("hint-rotation-angle", 0, 0, 8, 4, fill="#ff6600", opacity=0.9)
        p.ids.add("hint-rotation-angle")
    for eid in ("busywidget", "22-22-busywidget", "16-16-busywidget"):
        if eid in p.contract_set:
            r = 14.0 if eid == "busywidget" else (11.0 if eid.startswith("22") else 8.0)
            p.path(eid, f"M {cx-r} {cy} A {r} {r} 0 1 1 {cx} {cy+r}", cls="Highlight", stroke="currentColor", sw=3)


def paint_simple_shapes(p: Painter) -> None:
    c = p.c
    rel = p.rel
    if rel == "widgets/calendar.svg":
        p.rect("event", 6, 6, 18, 18, cls="Highlight", rx=4, opacity=0.9)
    elif rel == "widgets/clock.svg":
        cx, cy = p.w / 2, p.h / 2
        p.defs.append(
            '    <radialGradient id="clock-dial-grad" cx="42%" cy="34%" r="68%">'
            '<stop offset="0%" stop-color="#52504A"/>'
            '<stop offset="65%" stop-color="#33322E"/>'
            '<stop offset="100%" stop-color="#22211E"/>'
            "</radialGradient>"
            '    <linearGradient id="clock-glass-grad" x1="0%" y1="0%" x2="0%" y2="100%">'
            '<stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.22"/>'
            '<stop offset="55%" stop-color="#FFFFFF" stop-opacity="0.02"/>'
            '<stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>'
            "</linearGradient>"
        )
        ticks: list[str] = []
        for hr in range(12):
            ang = math.radians(hr * 30.0 - 90.0)
            if hr % 3 == 0:
                tx = cx + 22.8 * math.cos(ang)
                ty = cy + 22.8 * math.sin(ang)
                ticks.append(f'<circle cx="{tx:.2f}" cy="{ty:.2f}" r="1.55" fill="#FFFFFF" fill-opacity="0.95"/>')
            else:
                x0 = cx + 21.6 * math.cos(ang)
                y0 = cy + 21.6 * math.sin(ang)
                x1 = cx + 24.0 * math.cos(ang)
                y1 = cy + 24.0 * math.sin(ang)
                ticks.append(
                    f'<path d="M {x0:.2f} {y0:.2f} L {x1:.2f} {y1:.2f}" fill="none" stroke="#D6D2C9" stroke-opacity="0.65" stroke-width="1.1" stroke-linecap="round"/>'
                )
        face_group = (
            '<g id="ClockFace">'
            f'<circle cx="{cx:g}" cy="{cy:g}" r="29.5" fill="#1E1D1B" stroke="#6E6A63" stroke-width="1.3"/>'
            f'<circle cx="{cx:g}" cy="{cy:g}" r="27.4" fill="url(#clock-dial-grad)" stroke="#141312" stroke-width="1"/>'
            + "".join(ticks)
            + "</g>"
        )
        p.add(face_group, "ClockFace")
        p.add(
            f'<g id="Glass"><circle cx="{cx:g}" cy="{cy:g}" r="26.5" fill="url(#clock-glass-grad)"/></g>',
            "Glass",
        )
        # Plasma rotates hands around their top/center pivot pointing north (12 o'clock) in local coords.
        hand_cls = "Highlight" if p.edition == "classic" else "Text"
        p.path("HourHand", f"M {cx:g} {cy + 2.5:g} L {cx:g} {cy - 13.5:g}", cls=hand_cls, stroke="currentColor", sw=2.4)
        p.path("MinuteHand", f"M {cx:g} {cy + 3:g} L {cx:g} {cy - 19.5:g}", cls=hand_cls, stroke="currentColor", sw=1.8)
        p.path("SecondHand", f"M {cx:g} {cy + 4:g} L {cx:g} {cy - 21.5:g}", cls="Highlight", stroke="currentColor", sw=1.1)
        p.path("HourHandShadow", f"M {cx + 1:g} {cy + 3.5:g} L {cx + 1:g} {cy - 12.5:g}", fill=c["shadow"], stroke=c["shadow"], sw=2.2, opacity=0.32)
        p.path("MinuteHandShadow", f"M {cx + 1:g} {cy + 4:g} L {cx + 1:g} {cy - 18.5:g}", fill=c["shadow"], stroke=c["shadow"], sw=1.7, opacity=0.30)
        p.path("SecondHandShadow", f"M {cx + 1:g} {cy + 5:g} L {cx + 1:g} {cy - 20.5:g}", fill=c["shadow"], stroke=c["shadow"], sw=1.0, opacity=0.25)
        p.add(
            f'<g id="HandCenterScrew">'
            f'<circle cx="{cx:g}" cy="{cy:g}" r="2.8" class="ColorScheme-Highlight" fill="currentColor"/>'
            f'<circle cx="{cx:g}" cy="{cy:g}" r="1.1" fill="#1E1D1B"/></g>',
            "HandCenterScrew",
        )
        p.items.append('<rect id="hint-hands-shadow-offset-to-south" x="0" y="0" width="4" height="4" fill="#ff6600" opacity="0.9"/>')
        p.ids.add("hint-hands-shadow-offset-to-south")
    elif rel == "widgets/branding.svg":
        p.path("brilliant", "M 0 0 H 4 V 4 H 0 Z", fill="#ff6600", stroke="none", sw=0)
    elif rel == "widgets/margins-highlight.svg":
        p.rect("fill", 0, 0, p.w, p.h, cls="Highlight", opacity=0.5)
        p.rect("topleft", 0, 0, 16, 16, cls="Highlight", opacity=0.6)
        p.rect("topright", p.w - 16, 0, 16, 16, cls="Highlight", opacity=0.6)
        p.rect("bottomleft", 0, p.h - 16, 16, 16, cls="Highlight", opacity=0.6)
        p.rect("bottomright", p.w - 16, p.h - 16, 16, 16, cls="Highlight", opacity=0.6)
    elif rel == "weather/wind-arrows.svg":
        for idx, eid in enumerate(p.contract):
            y = 4 + (idx % 4) * 10
            p.path(eid, f"M 4 {y} H 34 M 29 {y-3} L 34 {y} L 29 {y+3}", cls="Text", stroke="currentColor", sw=1.6)
    elif rel == "widgets/line.svg":
        p.rect("vertical-line", p.w / 2 - 0.5, 0, 1, p.h, cls="Frame")
        p.rect("horizontal-line", 0, p.h / 2 - 0.5, p.w, 1, cls="Frame")
    elif rel == "widgets/glowbar.svg":
        p.tile_family("", fill_cls="Highlight", rx=6.0, margin=14.0, opacity=0.35)
        if "hint-glow-radius" in p.contract_set:
            p.rect("hint-glow-radius", 0, 0, 4, 4, fill="#ff6600", opacity=0.9)
            p.ids.add("hint-glow-radius")
    elif rel in ("widgets/bar_meter_horizontal.svg", "widgets/bar_meter_vertical.svg"):
        is_horiz = rel == "widgets/bar_meter_horizontal.svg"
        bw, bh = (18.0, 6.0) if is_horiz else (6.0, 18.0)
        p.tile_family("bar-inactive", fill="#262523", border="#5A5852", sw=1.0, rx=2.5, margin=2.0, box_w=bw, box_h=bh)
        p.tile_family("bar-active", fill_cls="Highlight", border=None, sw=0.0, rx=2.5, margin=2.0, box_w=bw, box_h=bh)
        if "hint-bar-size" in p.contract_set:
            p.rect("hint-bar-size", 0, 0, 6, 6, fill="#ff6600", opacity=0.9)
            p.ids.add("hint-bar-size")
    elif rel == "widgets/analog_meter.svg":
        for eid in p.contract:
            if eid in ("background", "foreground"):
                p.rect(eid, 4, 4, p.w - 8, p.h - 8, cls="Background", stroke=c["border"], sw=1, rx=4)
            elif eid == "pointer":
                p.path(eid, f"M {p.w/2} {p.h/2} L {p.w/2+12} {p.h/2-14}", cls="Highlight", stroke="currentColor", sw=2)
            elif eid.startswith("label"):
                p.rect(eid, 6, 6, 8, 8, fill=c["textSecondary"], opacity=0.7)
            elif eid == "pointer-shadow":
                p.path(eid, f"M {p.w/2+1} {p.h/2+1} L {p.w/2+13} {p.h/2-13}", fill=c["shadow"], stroke=c["shadow"], sw=2, opacity=0.25)
            else:
                p.rect(eid, 0, 0, 4, 4, fill="#ff6600", opacity=0.9)
    elif rel == "widgets/notes.svg":
        colors = {
            "yellow-notes": "#E8D66B", "green-notes": "#9CCB7A", "red-notes": "#E08A82",
            "blue-notes": "#7FAFD9", "white-notes": "#F7F5EF", "pink-notes": "#E6A5C4",
            "orange-notes": "#F0A35E", "black-notes": "#2C2B29", "transluscent-notes": "#FFFFFF",
        }
        for eid, fill in colors.items():
            if eid in p.contract_set:
                p.rect(eid, 8, 8, p.w - 16, p.h - 16, fill=fill, opacity=0.55 if "transluscent" in eid else 0.95, stroke=c["border"], sw=1, rx=4)
    elif rel == "widgets/picker.svg":
        p.plain_box(fill_cls="Background", rx=3)
        if "hint-compose-over-border" in p.contract_set:
            p.rect("hint-compose-over-border", 0, 0, 4, 4, fill="#00ff00", opacity=0.9)
            p.ids.add("hint-compose-over-border")
        if "hint-stretch-borders" in p.contract_set:
            p.rect("hint-stretch-borders", 0, 0, 5, 5, fill="#ff6600", opacity=0.9)
            p.ids.add("hint-stretch-borders")
    elif rel == "widgets/dragger.svg":
        p.tile_family("", fill=c["accent"], rx=2.0, margin=10.0, opacity=0.45)
        for eid in ("background-vertical-top", "background-vertical-topleft", "background-vertical-topright"):
            p.rect(eid, 8, 8, p.w - 16, p.h - 16, fill=c["accent"], opacity=0.3, rx=2)
        for eid in ("hint-stretch-borders", "hint-preferred-icon-size"):
            if eid in p.contract_set:
                p.rect(eid, 0, 0, 5, 5, fill="#ff6600", opacity=0.9)
                p.ids.add(eid)
    elif rel == "widgets/scrollwidget.svg":
        p.box_family("border", fill_cls="Background", stroke=c["border"], sw=1, rx=0, corner=4)
    elif rel == "widgets/media-delegate.svg":
        p.box_family("picture", fill_cls="ViewBackground", stroke=c["border"], sw=1, rx=3, corner=4)
        p.box_family("picture-selected", fill_cls="Highlight", opacity=0.35, stroke=c["selection"], sw=1.5, rx=3, corner=4)
        p.box_family("focus", fill_cls=None, stroke=c["focusRing"], sw=2, rx=3, corner=4)
    elif rel == "widgets/containment-controls.svg":
        for eid in p.contract:
            if eid == "hint-tile-center":
                p.rect(eid, 0, 0, 8, 8, fill="#ff6600", opacity=0.9)
            elif any(side in eid for side in ("north", "south", "east", "west")):
                fill = c["accent"] if "center" in eid or "indicator" in eid else c["border"]
                p.rect(eid, 8, 8, p.w - 16, p.h - 16, fill=fill, opacity=0.55, rx=3)
            elif "indicator" in eid:
                p.rect(eid, 16, 16, p.w - 32, p.h - 32, fill=c["accent"], opacity=0.8, rx=2)
    elif rel == "widgets/timer.svg":
        for eid in p.contract:
            if eid in ("separator", "separator_1", "separatorB", "separatorB_1", "separatorC", "separatorC_1"):
                p.rect(eid, 0, 0, 2, p.h, cls="Text")
            else:
                p.rect(eid, 8, 8, p.w - 16, p.h - 16, cls="Text", opacity=0.85, rx=2)
    elif rel == "widgets/monitor.svg":
        for eid in p.contract:
            p.rect(eid, 8, 8, p.w - 16, p.h - 16, fill=c["panel"], opacity=0.7, rx=2)
        if "hint-stretch-borders" in p.contract_set:
            p.rect("hint-stretch-borders", 0, 0, 5, 5, fill="#ff6600", opacity=0.9)
            p.ids.add("hint-stretch-borders")
    elif rel == "widgets/plot-background.svg":
        p.items.append(
            f'<rect id="plotbg" x="0" y="0" width="{p.w}" height="{p.h}" '
            f'class="ColorScheme-ViewBackground" fill="currentColor"/>'
        )
    else:
        p.plain_box(fill_cls="Background", rx=3)


PAINTERS = {
    "dialogs/background.svg": lambda p: paint_background(p, mode="background"),
    "opaque/dialogs/background.svg": lambda p: paint_background(p, mode="tooltip"),
    "opaque/widgets/panel-background.svg": lambda p: paint_background(p, mode="panel"),
    "opaque/widgets/tooltip.svg": lambda p: paint_background(p, mode="tooltip"),
    "solid/dialogs/background.svg": lambda p: paint_background(p, mode="background"),
    "solid/widgets/background.svg": lambda p: paint_background(p, mode="background"),
    "solid/widgets/panel-background.svg": lambda p: paint_background(p, mode="panel"),
    "solid/widgets/tooltip.svg": lambda p: paint_background(p, mode="tooltip"),
    "translucent/dialogs/background.svg": lambda p: paint_background(p, mode="translucent"),
    "translucent/widgets/background.svg": lambda p: paint_background(p, mode="translucent"),
    "translucent/widgets/panel-background.svg": lambda p: paint_background(p, mode="panel"),
    "translucent/widgets/tooltip.svg": lambda p: paint_background(p, mode="tooltip"),
    "widgets/background.svg": lambda p: paint_background(p, mode="background"),
    "widgets/panel-background.svg": lambda p: paint_background(p, mode="panel"),
    "widgets/tooltip.svg": lambda p: paint_background(p, mode="tooltip"),
    "widgets/translucentbackground.svg": lambda p: paint_background(p, mode="translucent"),
    "widgets/actionbutton.svg": paint_actionbutton,
    "widgets/action-overlays.svg": paint_action_overlays,
    "widgets/arrows.svg": paint_arrows,
    "widgets/busywidget.svg": paint_busy,
    "widgets/button.svg": paint_button,
    "widgets/checkmarks.svg": paint_checkmarks,
    "widgets/configuration-icons.svg": paint_configuration_icons,
    "widgets/frame.svg": paint_frame,
    "widgets/lineedit.svg": paint_lineedit,
    "widgets/listitem.svg": paint_listitem,
    "widgets/menubaritem.svg": paint_menubaritem,
    "widgets/pager.svg": paint_pager,
    "widgets/plasmoidheading.svg": paint_plasmoidheading,
    "widgets/radiobutton.svg": paint_radiobutton,
    "widgets/scrollbar.svg": paint_scrollbar,
    "widgets/slider.svg": paint_slider,
    "widgets/switch.svg": paint_switch,
    "widgets/tabbar.svg": paint_tabbar,
    "widgets/tasks.svg": paint_tasks,
    "widgets/toolbar.svg": paint_toolbar,
    "widgets/viewitem.svg": paint_viewitem,
}


def render_file(rel: str, variant: str, *, edition: str = "flat") -> str:
    p = Painter(rel, variant, css_palette(variant), edition=edition)
    painter = PAINTERS.get(rel, paint_simple_shapes)
    painter(p)
    return p.finish()


def metadata(variant: str, *, edition: str = "flat") -> dict[str, object]:
    meta = TOKENS["variants"][variant]
    if edition == "classic":
        theme_id = "UnityAmbiance6-Classic" if variant == "light" else "UnityAmbiance6-Classic-Dark"
        display_name = "Unity Ambiance Classic" if variant == "light" else "Unity Ambiance Classic Dark"
        desc = (
            "Classic Unity 7 Ambiance backlit glass Plasma 6 style with 3D glossy Launcher tiles, "
            "aubergine smoky panels, and dynamic Accent Color support."
        )
    else:
        theme_id = meta["plasmaThemeId"]
        display_name = meta["name"] + " (Plasma Style)"
        desc = (
            "Original Unity Ambiance inspired Plasma 6 style with dynamic Accent Color support. "
            + ("Graphite panels with clean flat surfaces." if variant == "light" else "Dark graphite variant with clean flat surfaces.")
        )
    return {
        "KPackageStructure": "Plasma/Theme",
        "KPlugin": {
            "Authors": [{"Name": "Unity Ambiance for KDE Plasma 6 contributors"}],
            "Category": "Plasma Style",
            "Description": desc,
            "Id": theme_id,
            "License": "MIT",
            "Name": display_name,
            "Version": (ROOT / "VERSION").read_text(encoding="utf-8").strip() if (ROOT / "VERSION").is_file() else "1.5.0",
        },
        "X-Plasma-API": "5.0",
    }


def main() -> None:
    plasma_dir = ROOT / "plasma"
    for edition in ("flat", "classic"):
        for variant in TOKENS["variants"]:
            md = metadata(variant, edition=edition)
            theme_id = str(md["KPlugin"]["Id"])  # type: ignore[index]
            out = plasma_dir / theme_id
            if out.exists():
                shutil.rmtree(out)
            out.mkdir(parents=True)
            for rel in CONTRACT:
                svg = render_file(rel, variant, edition=edition)
                target = out / (rel + "z")
                target.parent.mkdir(parents=True, exist_ok=True)
                with target.open("wb") as raw:
                    with gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as gz:
                        gz.write(svg.encode("utf-8"))
            (out / "metadata.json").write_text(json.dumps(md, indent=2) + "\n", encoding="utf-8")
            (out / "plasmarc").write_text(
                "[Wallpaper]\n"
                "defaultWallpaperTheme=UnityAmbiance\n"
                "defaultFileSuffix=.png\n"
                "defaultWidth=1920\n"
                "defaultHeight=1080\n\n"
                "[AdaptiveTransparency]\n"
                "enabled=false\n",
                encoding="utf-8",
            )
            shell_scheme = TOKENS["variants"]["dark"]["schemeName"]
            scheme = (ROOT / "colors" / f"{shell_scheme}.colors").read_text(encoding="utf-8")
            # Follow Breeze Dark's Plasma colors convention: omit [Colors:Selection]
            # BackgroundNormal and all DecorationFocus/DecorationHover keys so Plasma
            # Shell inherits the user's live kdeglobals / AccentColor dynamically for
            # ColorScheme-Highlight while keeping dark panel and popup surfaces.
            lines: list[str] = []
            cur_sec = ""
            for ln in scheme.splitlines():
                if ln.startswith("#"):
                    continue
                stripped = ln.strip()
                if stripped.startswith("[") and stripped.endswith("]"):
                    cur_sec = stripped
                    lines.append(ln)
                    continue
                if stripped.startswith(("DecorationFocus=", "DecorationHover=")):
                    continue
                if cur_sec == "[Colors:Selection]" and stripped.startswith("BackgroundNormal="):
                    continue
                lines.append(ln)
            (out / "colors").write_text("\n".join(lines).strip() + "\n", encoding="utf-8")
            print(f"generated {out.relative_to(ROOT)} ({len(CONTRACT)} SVGZ files)")


if __name__ == "__main__":
    main()
