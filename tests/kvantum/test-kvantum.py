#!/usr/bin/env python3
"""Verify generated Kvantum Light and Dark themes (SVG patches, attribution, contrast)."""
from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent


def srgb_channel(value: int) -> float:
    c = value / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def luminance(hex_color: str) -> float:
    h = hex_color.lstrip("#")
    if h.lower() == "white":
        h = "ffffff"
    elif h.lower() == "black":
        h = "000000"
    r, g, b = (int(h[i : i + 2], 16) for i in (0, 2, 4))
    return 0.2126 * srgb_channel(r) + 0.7152 * srgb_channel(g) + 0.0722 * srgb_channel(b)


def contrast(fg: str, bg: str) -> float:
    a, b = sorted((luminance(fg), luminance(bg)), reverse=True)
    return (a + 0.05) / (b + 0.05)


def parse_section(text: str, section_name: str) -> dict[str, str]:
    out: dict[str, str] = {}
    in_sec = False
    target = f"[{section_name}]"
    for raw in text.splitlines():
        line = raw.strip()
        if line.startswith("[") and line.endswith("]"):
            in_sec = line == target
            continue
        if in_sec and "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            out[k.strip()] = v.strip()
    return out


def parse_general_colors(text: str) -> dict[str, str]:
    return parse_section(text, "GeneralColors")


def main() -> None:
    checks = 0
    menu_bg_expected = {
        "UnityAmbiance": ("#f7f6f4", "#c6c1b8", "#333333"),
        "UnityAmbiance-Dark": ("#383733", "#242321", "#ebebeb"),
        "UnityAmbiance-ClassicLight": ("#3c3b37", "#242321", "#ebebeb"),
        "UnityAmbiance-Cream": ("#faf8f4", "#d2ccc0", "#2f2d2a"),
    }
    for name in ("UnityAmbiance", "UnityAmbiance-Dark", "UnityAmbiance-ClassicLight", "UnityAmbiance-Cream"):
        d = ROOT / "kvantum" / name
        cfg_text = (d / f"{name}.kvconfig").read_text(encoding="utf-8")
        svg_text = (d / f"{name}.svg").read_text(encoding="utf-8")
        ET.fromstring(svg_text)
        assert "GPL-3.0" in cfg_text and "KvAmbiance" in cfg_text, f"{name}: missing attribution"
        gc = parse_general_colors(cfg_text)
        assert contrast(gc["text.color"], gc["base.color"]) >= 4.5, f"{name}: low text/base contrast"
        assert contrast(gc["window.text.color"], gc["window.color"]) >= 4.5, f"{name}: low window text contrast"

        # Context menu padding proportions, separator element, border, and contrast checks.
        exp_bg, exp_border, exp_fg = menu_bg_expected[name]
        gen_sec = parse_section(cfg_text, "%General")
        menu_sec = parse_section(cfg_text, "Menu")
        mi_sec = parse_section(cfg_text, "MenuItem")
        assert gen_sec.get("check_size") == "13", f"{name}: [%General] check_size must be 13 (got {gen_sec.get('check_size')})"
        assert menu_sec.get("text.margin.top") == "4" and menu_sec.get("text.margin.bottom") == "4", (
            f"{name}: [Menu] outer top/bottom margin must be 4px"
        )
        assert menu_sec.get("text.margin.left") == "4" and menu_sec.get("text.margin.right") == "4", (
            f"{name}: [Menu] outer left/right margin must be 4px"
        )
        assert mi_sec.get("text.margin.left") == "8" and mi_sec.get("text.margin.right") == "10", (
            f"{name}: [MenuItem] left/right margins must be balanced 8/10 (got {mi_sec.get('text.margin.left')}/{mi_sec.get('text.margin.right')})"
        )
        assert mi_sec.get("text.iconspacing") == "4", (
            f"{name}: [MenuItem] text.iconspacing must be 4 (got {mi_sec.get('text.iconspacing')})"
        )
        assert mi_sec.get("text.normal.color", "").lower() == exp_fg, (
            f"{name}: [MenuItem] text.normal.color expected {exp_fg}, got {mi_sec.get('text.normal.color')}"
        )
        tb_sec = parse_section(cfg_text, "ToolbarButton")
        assert tb_sec.get("indicator.element") == "tarrow" and tb_sec.get("indicator.size") == "5", (
            f"{name}: [ToolbarButton] indicator must default to subtle tarrow/5 (got {tb_sec.get('indicator.element')}/{tb_sec.get('indicator.size')})"
        )
        assert contrast(exp_fg, exp_bg) >= 7.0, f"{name}: menu text/bg contrast too low"
        assert 'id="menuitem-separator"' in svg_text, f"{name}: missing menuitem-separator SVG group"
        m_bg = re.search(r'<path\b[^>]*\bid="menu-normal"[^>]*>', svg_text)
        assert m_bg and f"fill:{exp_bg}" in m_bg.group(0).lower(), f"{name}: menu-normal fill expected {exp_bg}"
        m_bd = re.search(r'<path\b[^>]*\bid="menu-normal-left"[^>]*>', svg_text)
        assert m_bd and f"fill:{exp_border}" in m_bd.group(0).lower(), f"{name}: menu-normal-left border expected {exp_border}"
        for hidden_id in ("menu-radio-normal", "rect2330", "rect5072", "rect2336"):
            m_hid = re.search(rf'<[^>]*\bid="{hidden_id}"[^>]*>', svg_text)
            assert m_hid and "opacity:0" in m_hid.group(0).lower(), f"{name}: {hidden_id} must be hidden (opacity:0) to avoid cluttering menus with empty checkboxes"
        checks += 16

        if name == "UnityAmbiance-Dark":
            for pid, expected_hex in (
                ("path5131", "#353430"),
                ("path5157", "#353430"),
                ("rect5273", "#c23c0e"),
                ("rect5281", "#c23c0e"),
            ):
                m = re.search(rf'<[^>]*\bid="{pid}"[^>]*>', svg_text)
                assert m and expected_hex in m.group(0).lower(), f"{name}: {pid} missing {expected_hex}"
                checks += 1
        else:
            for pid, expected_op in (("path5294", "fill-opacity:.38"), ("path5306", "fill-opacity:.34")):
                m = re.search(rf'<[^>]*\bid="{pid}"[^>]*>', svg_text)
                assert m and expected_op in m.group(0), f"{name}: {pid} missing {expected_op}"
                checks += 1
            tb = parse_section(cfg_text, "Toolbar")
            assert tb.get("interior") == "false", f"{name}: Toolbar interior must be false"
            assert tb.get("frame") == "false", f"{name}: Toolbar frame must be false"
            expected_tb_fg = "#2f2d2a" if name == "UnityAmbiance-Cream" else "#333333"
            assert tb.get("text.normal.color", "").lower() == expected_tb_fg, (
                f"{name}: Toolbar text.normal.color must be {expected_tb_fg}, got {tb.get('text.normal.color')}"
            )
            tbb = parse_section(cfg_text, "ToolbarButton")
            assert tbb.get("text.normal.color", "").lower() == expected_tb_fg, (
                f"{name}: ToolbarButton text.normal.color must be {expected_tb_fg}, got {tbb.get('text.normal.color')}"
            )
            gen_sec = parse_section(cfg_text, "%General")
            assert gen_sec.get("merge_menubar_with_toolbar") == "false", (
                f"{name}: %General merge_menubar_with_toolbar must be false in Light variant"
            )
            if name == "UnityAmbiance":
                assert (d / "UnityAmbianceDark.kvconfig").is_file() and (d / "UnityAmbianceDark.svg").is_file(), (
                    f"{name}: paired UnityAmbianceDark.{{kvconfig,svg}} must exist for widgetStyle=kvantum-dark"
                )
            checks += 6

    print(f"Kvantum theme tests: PASS ({checks} assertions)")


if __name__ == "__main__":
    main()
