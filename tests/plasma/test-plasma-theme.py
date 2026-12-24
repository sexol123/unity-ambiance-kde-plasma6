#!/usr/bin/env python3
"""Verify Plasma 6 Styles (UnityAmbiance6 and UnityAmbiance6-Dark) dark-shell consistency."""
from __future__ import annotations

import gzip
import re
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent


def parse_ini(text: str) -> dict[str, dict[str, str]]:
    sections: dict[str, dict[str, str]] = {}
    cur = ""
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or line.startswith(";"):
            continue
        if line.startswith("[") and line.endswith("]"):
            cur = line[1:-1]
            sections.setdefault(cur, {})
        elif "=" in line:
            k, v = line.split("=", 1)
            sections.setdefault(cur, {})[k.strip()] = v.strip()
    return sections


def read_svg(style: str, rel: str) -> tuple[str, ET.Element]:
    path = ROOT / "plasma" / style / rel
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        text = fh.read()
    return text, ET.fromstring(text)


def main() -> None:
    expected_panel = {
        "UnityAmbiance6": "#3c3b37",
        "UnityAmbiance6-Dark": "#2c2b29",
        "UnityAmbiance6-Classic": "#281925",
        "UnityAmbiance6-Classic-Dark": "#20131e",
    }
    expected_footer = {
        "UnityAmbiance6": "#41403b",
        "UnityAmbiance6-Dark": "#41403b",
        "UnityAmbiance6-Classic": "#34312e",
        "UnityAmbiance6-Classic-Dark": "#34312e",
    }
    checks = 0

    for style in ("UnityAmbiance6", "UnityAmbiance6-Dark", "UnityAmbiance6-Classic", "UnityAmbiance6-Classic-Dark"):
        is_classic = "Classic" in style
        colors_ini = parse_ini((ROOT / "plasma" / style / "colors").read_text(encoding="utf-8"))
        win = colors_ini.get("Colors:Window", {})
        sel = colors_ini.get("Colors:Selection", {})
        assert win.get("BackgroundNormal") == "65,64,59", f"{style}: expected dark Window bg, got {win.get('BackgroundNormal')}"
        assert win.get("ForegroundNormal") == "235,235,235", f"{style}: expected light Window fg, got {win.get('ForegroundNormal')}"
        assert "BackgroundNormal" not in sel, f"{style}: must omit [Colors:Selection] BackgroundNormal for live AccentColor inheritance"
        checks += 3

        tasks_text, tasks_root = read_svg(style, "widgets/tasks.svgz")
        for suffix in ("bottom", "top", "left", "right"):
            gid = f"group-expander-{suffix}"
            el = next((e for e in tasks_root.iter() if e.get("id") == gid), None)
            assert el is not None and el.tag.split("}")[-1] == "g", f"{style}: {gid} missing or not <g>"
            rect = next((c for c in el if c.tag.split("}")[-1] == "rect"), None)
            assert rect is not None and rect.get("width") == "16" and rect.get("height") == "16", (
                f"{style}: {gid} must have 16x16 bounding rect"
            )
            checks += 2
        # Running & minimized taskbar tiles must be visibly distinct from unlaunched icons.
        for tid in ("west-minimized-left", "west-normal-left", "minimized-bottom", "normal-bottom"):
            tel = next((e for e in tasks_root.iter() if e.get("id") == tid), None)
            assert tel is not None, f"{style}: missing {tid} in tasks.svgz"
            has_visual = any(c.tag.split("}")[-1] in ("rect", "path") for c in tel)
            assert has_visual, f"{style}: {tid} must render a visible tile/indicator"
        checks += 4
        norm_center = next((e for e in tasks_root.iter() if e.get("id") == "normal-center"), None)
        west_focus_left = next((e for e in tasks_root.iter() if e.get("id") == "west-focus-left"), None)
        west_focus_right = next((e for e in tasks_root.iter() if e.get("id") == "west-focus-right"), None)
        if is_classic:
            assert 'gradientUnits="userSpaceOnUse"' in tasks_text, (
                f"{style}: classic 3D tasks.svgz must use userSpaceOnUse gradients to prevent 9-slice seams"
            )
            assert 'id="hint-stretch-borders"' in tasks_text, (
                f"{style}: classic 3D tasks.svgz must declare hint-stretch-borders so FrameSvg stretches borders instead of tiling top gloss at bottom corners"
            )
            assert norm_center is not None and any(
                float(c.get("fill-opacity") or "0") > 0 for c in norm_center
            ), f"{style}: classic normal-center task tile should render 3D backlit glass"
            assert west_focus_left is not None and any(
                "ColorScheme-Highlight" in (c.get("class") or "") for c in west_focus_left
            ), f"{style}: classic west-focus-left should carry dynamic ColorScheme-Highlight edge indicator"
            assert west_focus_right is not None and any(
                c.tag.split("}")[-1] == "path" and c.get("fill-opacity") == "0.96"
                for c in west_focus_right
            ), f"{style}: classic west-focus-right should carry Unity 7 inward white triangle arrow"
        else:
            assert norm_center is not None and any(
                c.get("fill-opacity") == "0" for c in norm_center
            ), f"{style}: normal-center task tile should be transparent (no opaque stripes)"
            assert west_focus_left is not None and any(
                c.tag.split("}")[-1] == "rect"
                and c.get("x") == "0"
                and c.get("width") == "3"
                and "ColorScheme-Highlight" in (c.get("class") or "")
                for c in west_focus_left
            ), f"{style}: west-focus-left should carry outer-left 3px ColorScheme-Highlight indicator"
        checks += 3

        # lineedit.svgz: base owns 6px padding; hover/focus overlays must have ~0 margin so
        # Plasma TextField.qml / SearchField.qml never bloats the border outside input bounds.
        _, le_root = read_svg(style, "widgets/lineedit.svgz")
        le_base_l = next((e for e in le_root.iter() if e.get("id") == "base-hint-left-margin"), None)
        le_focus_l = next((e for e in le_root.iter() if e.get("id") == "focus-hint-left-margin"), None)
        le_focus_t = next((e for e in le_root.iter() if e.get("id") == "focus-hint-top-margin"), None)
        le_focus_c = next((e for e in le_root.iter() if e.get("id") == "focus-center"), None)
        assert le_base_l is not None and float(le_base_l.get("width") or "0") == 6.0, (
            f"{style}: lineedit base-hint-left-margin must be 6px"
        )
        assert le_focus_l is not None and float(le_focus_l.get("width") or "9") < 0.1, (
            f"{style}: lineedit focus-hint-left-margin must be ~0 (0.001) to prevent SearchField border bloat"
        )
        assert le_focus_t is not None and float(le_focus_t.get("height") or "9") < 0.1, (
            f"{style}: lineedit focus-hint-top-margin must be ~0 (0.001)"
        )
        assert le_focus_c is not None and any(c.get("fill-opacity") == "0" for c in le_focus_c), (
            f"{style}: lineedit focus-center must be transparent overlay"
        )
        checks += 4

        _, heading_root = read_svg(style, "widgets/plasmoidheading.svgz")
        footer = next((e for e in heading_root.iter() if e.get("id") == "footer-center"), None)
        assert footer is not None, f"{style}: missing footer-center"
        footer_fills = [c.get("fill", "").lower() for c in footer.iter() if c.get("fill")]
        assert expected_footer[style] in footer_fills and "#f2f1f0" not in footer_fills, (
            f"{style}: footer-center should be dark {expected_footer[style]}, got {footer_fills}"
        )
        for edge_id in ("footer-top", "header-bottom"):
            edge = next((e for e in heading_root.iter() if e.get("id") == edge_id), None)
            assert edge is not None and not any(
                c.get("stroke") and c.get("stroke") != "none" for c in edge.iter()
            ), f"{style}: plasmoidheading {edge_id} must be borderless"
        checks += 2

        panel_text, panel_root = read_svg(style, "widgets/panel-background.svgz")
        center = next((e for e in panel_root.iter() if e.get("id") == "center"), None)
        assert center is not None, f"{style}: missing panel-background center"
        panel_fills = [c.get("fill", "").lower() for c in center.iter() if c.get("fill")]
        assert expected_panel[style] in panel_fills, (
            f"{style}: panel-background center expected {expected_panel[style]}, got {panel_fills}"
        )
        assert "url(#shadow-grad-" in panel_text, f"{style}: panel-background missing gradient shadows"
        shadow_center = next((e for e in panel_root.iter() if e.get("id") == "shadow-center"), None)
        assert shadow_center is not None and any(
            c.get("fill-opacity") == "0" for c in shadow_center
        ), f"{style}: panel-background shadow-center must be transparent"
        top_margin = next((e for e in panel_root.iter() if e.get("id") == "hint-top-margin"), None)
        assert top_margin is not None and top_margin.get("height") == "2", (
            f"{style}: panel-background hint-top-margin should be height=2"
        )
        bottom_inset = next((e for e in panel_root.iter() if e.get("id") == "shadow-hint-bottom-inset"), None)
        assert bottom_inset is not None and bottom_inset.get("height") == "4", (
            f"{style}: panel-background shadow-hint-bottom-inset should be height=4"
        )
        # Arrows: square 22x22 invisible bounding box prevents vertical stretching in headers.
        _, arrows_root = read_svg(style, "widgets/arrows.svgz")
        left_arrow = next((e for e in arrows_root.iter() if e.get("id") == "left-arrow"), None)
        assert left_arrow is not None and left_arrow.tag.split("}")[-1] == "g" and any(
            c.tag.split("}")[-1] == "rect" and c.get("width") == "22" and c.get("height") == "22"
            for c in left_arrow
        ), f"{style}: left-arrow must include 22x22 bounding rect"
        checks += 6

        timer_text, timer_root = read_svg(style, "widgets/timer.svgz")
        digit = next((e for e in timer_root.iter() if e.get("id") == "0"), None)
        assert digit is not None and "ColorScheme-Text" in digit.get("class", ""), (
            f"{style}: timer digit should use ColorScheme-Text"
        )
        assert re.search(r"\.ColorScheme-Text\s*\{\s*color:#ebebeb", timer_text), (
            f"{style}: timer ColorScheme-Text must be light (#ebebeb)"
        )
        checks += 2

        plot_text, plot_root = read_svg(style, "widgets/plot-background.svgz")
        plotbg = next((e for e in plot_root.iter() if e.get("id") == "plotbg"), None)
        assert plotbg is not None and "ColorScheme-ViewBackground" in plotbg.get("class", ""), (
            f"{style}: plotbg should use ColorScheme-ViewBackground"
        )
        assert re.search(r"\.ColorScheme-ViewBackground\s*\{\s*color:#2e2d2a", plot_text), (
            f"{style}: plot-background ViewBackground must be dark (#2e2d2a)"
        )
        checks += 2

        # Verify stroke-free 9-slice tiles (prevents QSvgRenderer boundsOnElement
        # overflow and popup border tick marks).
        for nine_rel in ("dialogs/background.svgz", "widgets/background.svgz", "widgets/button.svgz", "widgets/tabbar.svgz", "widgets/bar_meter_horizontal.svgz"):
            _, nine_root = read_svg(style, nine_rel)
            for el in nine_root.iter():
                if el.tag.split("}")[-1] == "g" and any(
                    (el.get("id") or "").endswith(sfx)
                    for sfx in ("left", "right", "top", "bottom", "topleft", "topright", "bottomleft", "bottomright", "center")
                ):
                    assert not any(
                        c.get("stroke") and c.get("stroke") != "none" for c in el.iter()
                    ), f"{style}: {nine_rel} #{el.get('id')} must use stroke-free filled borders"
            checks += 1

        # TabBar: north-active-tab underline faces content at the bottom, with transparent body.
        _, tab_root = read_svg(style, "widgets/tabbar.svgz")
        north_bottom = next((e for e in tab_root.iter() if e.get("id") == "north-active-tab-bottom"), None)
        north_center = next((e for e in tab_root.iter() if e.get("id") == "north-active-tab-center"), None)
        assert north_bottom is not None and any(c.tag.split("}")[-1] == "rect" for c in north_bottom), (
            f"{style}: north-active-tab-bottom must carry accent underline rect"
        )
        assert north_center is not None and any(c.get("fill-opacity") == "0" for c in north_center), (
            f"{style}: north-active-tab-center must be transparent"
        )
        checks += 2

        # Progress bar (bar_meter_horizontal): seamless 9-slice groups + 6x6 bar-size hint.
        _, bar_root = read_svg(style, "widgets/bar_meter_horizontal.svgz")
        bar_c = next((e for e in bar_root.iter() if e.get("id") == "bar-active-center"), None)
        bar_hint = next((e for e in bar_root.iter() if e.get("id") == "hint-bar-size"), None)
        assert bar_c is not None and bar_c.tag.split("}")[-1] == "g", f"{style}: bar-active-center must be 9-slice <g>"
        assert bar_hint is not None and bar_hint.get("height") == "6", f"{style}: bar_meter hint-bar-size should be height=6"
        checks += 2

        # Switch, Slider & RadioButton visual polish checks.
        _, sw_root = read_svg(style, "widgets/switch.svgz")
        sw_hint = next((e for e in sw_root.iter() if e.get("id") == "hint-bar-size"), None)
        assert sw_hint is not None and sw_hint.get("width") == "38" and sw_hint.get("height") == "20", (
            f"{style}: switch hint-bar-size expected 38x20"
        )
        _, sl_root = read_svg(style, "widgets/slider.svgz")
        sl_handle = next((e for e in sl_root.iter() if e.get("id") == "horizontal-slider-handle"), None)
        assert sl_handle is not None and any(
            (c.get("fill") or "").lower() == "#f2f1f0" for c in sl_handle.iter()
        ), f"{style}: slider handle should be crisp light #f2f1f0"
        _, rb_root = read_svg(style, "widgets/radiobutton.svgz")
        rb_norm = next((e for e in rb_root.iter() if e.get("id") == "normal"), None)
        assert rb_norm is not None and any(
            (c.get("stroke") or "").lower() == "#8c877e" for c in rb_norm.iter()
        ), f"{style}: radiobutton normal must have visible #8c877e ring"

        # Analog Clock preview & dynamic Highlight accent checks.
        clock_text, clock_root = read_svg(style, "widgets/clock.svgz")
        clock_face = next((e for e in clock_root.iter() if e.get("id") == "ClockFace"), None)
        second_hand = next((e for e in clock_root.iter() if e.get("id") == "SecondHand"), None)
        assert clock_face is not None and "url(#clock-dial-grad)" in clock_text, (
            f"{style}: clock.svgz must provide radial dial gradient for System Settings preview cards"
        )
        assert second_hand is not None and any(
            "ColorScheme-Highlight" in (c.get("class") or "") for c in second_hand.iter()
        ), f"{style}: clock SecondHand should track dynamic ColorScheme-Highlight"
        # Arrows: square 22x22 invisible bounding box prevents vertical stretching in headers.
        _, arrows_root = read_svg(style, "widgets/arrows.svgz")
        left_arrow = next((e for e in arrows_root.iter() if e.get("id") == "left-arrow"), None)
        assert left_arrow is not None and left_arrow.tag.split("}")[-1] == "g" and any(
            c.tag.split("}")[-1] == "rect" and c.get("width") == "22" and c.get("height") == "22"
            for c in left_arrow
        ), f"{style}: left-arrow must include 22x22 bounding rect"
        checks += 6

    print(f"Plasma theme tests: PASS ({checks} assertions)")


if __name__ == "__main__":
    main()
