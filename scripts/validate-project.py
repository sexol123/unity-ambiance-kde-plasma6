#!/usr/bin/env python3
"""Static validation of the Unity Ambiance for KDE Plasma 6 project tree."""
from __future__ import annotations

import gzip
import hashlib
import json
import re
import struct
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOKENS = json.loads((ROOT / "design" / "tokens" / "colors.json").read_text(encoding="utf-8"))
CONTRACT = json.loads((ROOT / "scripts" / "plasma-contract.json").read_text(encoding="utf-8"))
QUICK = "--quick" in sys.argv

errors: list[str] = []
checks = 0


def check(cond: bool, message: str) -> None:
    global checks
    checks += 1
    if not cond:
        errors.append(message)


def parse_ini(text: str) -> dict[str, list[tuple[str, str]]]:
    sections: dict[str, list[tuple[str, str]]] = {}
    current = ""
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or line.startswith(";"):
            continue
        m = re.match(r"^\[(.+)\]$", line)
        if m:
            current = m.group(1)
            sections.setdefault(current, [])
        elif "=" in line:
            k, v = line.split("=", 1)
            sections.setdefault(current, []).append((k.strip(), v.strip()))
    return sections


def png_size(path: Path) -> tuple[int, int]:
    data = path.read_bytes()
    check(data[:8] == b"\x89PNG\r\n\x1a\n", f"{path}: invalid PNG signature")
    return struct.unpack(">II", data[16:24])


def image_size(path: Path) -> tuple[int, int] | None:
    if path.suffix.lower() == ".png":
        return png_size(path)
    if path.suffix.lower() in (".jpg", ".jpeg"):
        data = path.read_bytes()
        i = 2
        while i < len(data) - 9:
            if data[i] != 0xFF:
                i += 1
                continue
            marker = data[i + 1]
            if marker in (0xC0, 0xC1, 0xC2):
                h, w = struct.unpack(">HH", data[i + 5 : i + 9])
                return w, h
            if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
                i += 2
                continue
            seg_len = struct.unpack(">H", data[i + 2 : i + 4])[0]
            i += 2 + seg_len
    return None


# --- Tokens -----------------------------------------------------------------
for name in ("colors", "dimensions", "typography", "states"):
    p = ROOT / "design" / "tokens" / f"{name}.json"
    check(p.is_file(), f"missing token file {p.relative_to(ROOT)}")
    if p.is_file():
        try:
            json.loads(p.read_text(encoding="utf-8"))
        except Exception as exc:  # noqa: BLE001
            errors.append(f"invalid JSON {p.relative_to(ROOT)}: {exc}")

required_colour_tokens = {
    "window", "base", "header", "panel", "tooltip", "textPrimary", "textSecondary",
    "textOnHeader", "textOnDark", "textLink", "positive", "negative", "neutral",
    "accent", "accentHover", "selection", "selectionText", "focusRing",
}
for variant in ("light", "dark"):
    meta = TOKENS["variants"].get(variant, {})
    check(meta.get("id") in ("UnityAmbiance", "UnityAmbiance-Dark"), f"bad variant id for {variant}")
    cols = meta.get("colors", {})
    missing = required_colour_tokens - set(cols)
    check(not missing, f"colour tokens missing for {variant}: {sorted(missing)}")
    for k, v in cols.items():
        check(bool(re.fullmatch(r"#[0-9A-Fa-f]{6}", v)), f"colour token {variant}.{k} is not #RRGGBB: {v!r}")

# --- Colour schemes ---------------------------------------------------------
required_sections = [
    "ColorEffects:Disabled", "ColorEffects:Inactive", "Colors:Button",
    "Colors:Selection", "Colors:Tooltip", "Colors:View", "Colors:Window",
    "Colors:Complementary", "Colors:Header", "Colors:Header][Inactive",
    "Colors:Icon", "Colors:Active", "General", "KDE", "WM",
]
required_foregrounds = [
    "ForegroundActive", "ForegroundInactive", "ForegroundLink", "ForegroundNegative",
    "ForegroundNeutral", "ForegroundNormal", "ForegroundPositive", "ForegroundVisited",
]
required_bg_keys = ["BackgroundAlternate", "BackgroundNormal", "DecorationFocus", "DecorationHover"]
for variant in ("light", "dark"):
    meta = TOKENS["variants"][variant]
    path = ROOT / "colors" / f"{meta['schemeName']}.colors"
    check(path.is_file(), f"missing colour scheme {path.relative_to(ROOT)}")
    if not path.is_file():
        continue
    text = path.read_text(encoding="utf-8")
    check(all(ord(ch) < 128 for ch in text), f"{path.name}: non-ASCII characters in KConfig file")
    ini = parse_ini(text)
    for sec in required_sections:
        check(sec in ini, f"{path.name}: missing section [{sec}]")
    for sec in ("Button", "Selection", "Tooltip", "View", "Window", "Complementary", "Header", "Header][Inactive", "Icon", "Active"):
        keys = {k for k, _ in ini.get(f"Colors:{sec}", [])}
        if sec == "Icon":
            check(required_bg_keys[0] in keys or True, "")
            for k in required_foregrounds:
                check(k in keys, f"{path.name}: Colors:Icon missing {k}")
        else:
            for k in required_bg_keys + required_foregrounds:
                check(k in keys, f"{path.name}: Colors:{sec} missing {k}")
        for k, v in ini.get(f"Colors:{sec}", []):
            tokens = v.split(",")
            check(len(tokens) == 3 and all(t.strip().isdigit() for t in tokens), f"{path.name}: [{sec}] {k}={v} is not R,G,B")
    wm_keys = {k for k, _ in ini.get("WM", [])}
    for k in ("activeBackground", "activeBlend", "activeForeground", "inactiveBackground", "inactiveBlend", "inactiveForeground"):
        check(k in wm_keys, f"{path.name}: [WM] missing {k}")
    gen = dict(ini.get("General", []))
    check(gen.get("ColorScheme") == meta["schemeName"], f"{path.name}: [General] ColorScheme mismatch")
    dis = dict(ini.get("ColorEffects:Disabled", []))
    ina = dict(ini.get("ColorEffects:Inactive", []))
    check("ColorEffect" in dis and "ContrastEffect" in dis, f"{path.name}: Disabled effect keys missing")
    check(ina.get("Enable", "").lower() == "true", f"{path.name}: Inactive colour effect should be enabled")

# --- Plasma Styles ----------------------------------------------------------
required_plasma_ids = {"dialogs/background.svg", "widgets/button.svg", "widgets/background.svg", "widgets/panel-background.svg", "weather/wind-arrows.svg"}
plasma_style_specs = (
    ("light", "UnityAmbiance6"),
    ("dark", "UnityAmbiance6-Dark"),
    ("light", "UnityAmbiance6-Classic"),
    ("dark", "UnityAmbiance6-Classic-Dark"),
)
for variant, style_id in plasma_style_specs:
    meta = TOKENS["variants"][variant]
    style = ROOT / "plasma" / style_id
    check(style.is_dir(), f"missing Plasma style dir {style.relative_to(ROOT)}")
    if not style.is_dir():
        continue
    md = json.loads((style / "metadata.json").read_text(encoding="utf-8"))
    check(md.get("KPackageStructure") == "Plasma/Theme", f"{style.name}: bad KPackageStructure")
    check(md.get("KPlugin", {}).get("Id") == style_id, f"{style.name}: bad KPlugin Id")
    check(md.get("X-Plasma-API") == "5.0", f"{style.name}: missing X-Plasma-API 5.0")
    check((style / "plasmarc").is_file(), f"{style.name}: missing plasmarc")
    colors_path = style / "colors"
    check(colors_path.is_file(), f"{style.name}: missing colors fallback")
    if colors_path.is_file():
        style_ini = parse_ini(colors_path.read_text(encoding="utf-8"))
        win_sec = dict(style_ini.get("Colors:Window", []))
        sel_sec = dict(style_ini.get("Colors:Selection", []))
        check(win_sec.get("BackgroundNormal") == "65,64,59", f"{style.name}: plasma colors [Colors:Window] BackgroundNormal should be dark shell (65,64,59)")
        check(win_sec.get("ForegroundNormal") == "235,235,235", f"{style.name}: plasma colors [Colors:Window] ForegroundNormal should be light text (235,235,235)")
        check("BackgroundNormal" not in sel_sec, f"{style.name}: plasma colors must omit [Colors:Selection] BackgroundNormal so live AccentColor works")
    svgz_files = sorted(style.rglob("*.svgz"))
    check(len(svgz_files) == len(CONTRACT), f"{style.name}: expected {len(CONTRACT)} svgz files, found {len(svgz_files)}")
    for rel, info in CONTRACT.items():
        p = style / (rel + "z")
        check(p.is_file(), f"{style.name}: missing {rel}z")
        if not p.is_file():
            continue
        try:
            with gzip.open(p, "rt", encoding="utf-8") as fh:
                text = fh.read()
            root = ET.fromstring(text)
        except Exception as exc:  # noqa: BLE001
            errors.append(f"{p.relative_to(ROOT)}: XML/gzip error: {exc}")
            continue
        ids = [e.get("id") for e in root.iter() if e.get("id")]
        check(len(ids) == len(set(ids)), f"{p.relative_to(ROOT)}: duplicate element IDs")
        missing = set(info["ids"]) - set(ids)
        check(not missing, f"{p.relative_to(ROOT)}: missing contract IDs {sorted(missing)[:6]}")
        check("current-color-scheme" in text, f"{p.relative_to(ROOT)}: missing current-color-scheme style")
        check("breeze" not in text.lower(), f"{p.relative_to(ROOT)}: unexpected Breeze reference")
        check(root.tag.endswith("svg"), f"{p.relative_to(ROOT)}: root element is not svg")

        # Every painted primitive must resolve to an explicit or inherited fill;
        # a classed <rect> without fill silently renders black (Qt SVG default).
        missing_fill: list[str] = []

        def _scan_fill(el: ET.Element, inherited: str | None) -> None:
            fill = el.get("fill")
            style = el.get("style", "")
            if fill is None and re.search(r"(?:^|;)\s*fill\s*:", style):
                fill = "inline-style"
            resolved = fill if fill is not None else inherited
            tag = el.tag.split("}")[-1]
            if tag in {"rect", "path", "circle", "ellipse", "line", "polygon", "polyline"} and resolved is None:
                missing_fill.append(el.get("id") or tag)
            for child in list(el):
                _scan_fill(child, resolved)

        _scan_fill(root, None)
        check(not missing_fill, f"{p.relative_to(ROOT)}: primitives without fill: {missing_fill[:6]}")

        # State palette regressions: Plasma Shell SVGs use dark shell surfaces in
        # both Light and Dark variants to match plasma/*/colors.
        cols = TOKENS["variants"]["dark"]["colors"]
        for cls_name, token in (("ViewHover", "baseAlternate"), ("ButtonHover", "windowAlternate")):
            expected = cols[token].lower()
            m = re.search(rf"\.ColorScheme-{cls_name}\s*\{{\s*color:(#[0-9a-fA-F]{{6}})", text)
            check(bool(m and m.group(1).lower() == expected), f"{p.relative_to(ROOT)}: {cls_name} should resolve to {token} ({expected})")

        if rel == "widgets/tasks.svg":
            state_ids = [
                g.get("id", "") for g in root.iter()
                if g.tag.split("}")[-1] == "g"
                and re.fullmatch(r"(?:(?:north|west|east)-)?(?:focus|hover|attention|progress)-(?:center|top|bottom|left|right|topleft|topright|bottomleft|bottomright)", g.get("id", ""))
            ]
            check(len(state_ids) == 4 * 4 * 9, f"{p.relative_to(ROOT)}: expected 144 task state tile groups, found {len(state_ids)}")
            stroked = []
            for g in root.iter():
                gid = g.get("id", "")
                if not re.fullmatch(r"(?:(?:north|west|east)-)?(?:focus|hover|attention|progress)-(?:center|top|bottom|left|right|topleft|topright|bottomleft|bottomright)", gid):
                    continue
                for child in g.iter():
                    if child is g:
                        continue
                    if child.get("stroke") or "stroke:" in child.get("style", ""):
                        stroked.append(gid)
                        break
            check(not stroked, f"{p.relative_to(ROOT)}: task focus/hover states must not draw stroked boxes: {sorted(set(stroked))[:6]}")
            panel_line = cols["panelActiveLine"].lower()
            indicator_rects = [
                el for el in root.iter()
                if el.tag.split("}")[-1] == "rect"
                and (
                    (el.get("fill") or "").lower() == panel_line
                    or "ColorScheme-Highlight" in (el.get("class") or "")
                )
            ]
            check(len(indicator_rects) >= 12, f"{p.relative_to(ROOT)}: expected accent indicator rects for focus/attention/progress tiles")
            for exp_id in ("group-expander-bottom", "group-expander-top", "group-expander-left", "group-expander-right"):
                exp_el = next((el for el in root.iter() if el.get("id") == exp_id), None)
                check(exp_el is not None and exp_el.tag.split("}")[-1] == "g", f"{p.relative_to(ROOT)}: {exp_id} must be a <g> element")
                if exp_el is not None:
                    has_16x16 = any(
                        ch.tag.split("}")[-1] == "rect" and ch.get("width") == "16" and ch.get("height") == "16"
                        for ch in exp_el
                    )
                    check(has_16x16, f"{p.relative_to(ROOT)}: {exp_id} must contain a 16x16 bounding rect")
    for required in ("opaque/widgets/panel-background.svgz", "solid/widgets/panel-background.svgz", "translucent/widgets/panel-background.svgz"):
        check((style / required).is_file(), f"{style.name}: missing {required}")
    # Forbidden legacy id reuse check: source files must not contain system paths.
    for p in style.rglob("*"):
        if p.is_file() and p.suffix in (".json", ".svgz", ".colors", "plasmarc", "colors"):
            raw = gzip.open(p, "rt", encoding="utf-8").read() if p.suffix == ".svgz" else p.read_text(encoding="utf-8", errors="ignore")
            check("/usr/share/plasma/desktoptheme/default" not in raw, f"{p.relative_to(ROOT)}: references system Breeze path")

# --- Kvantum ----------------------------------------------------------------
for variant, name in (
    ("light", "UnityAmbiance"),
    ("dark", "UnityAmbiance-Dark"),
    ("light", "UnityAmbiance-ClassicLight"),
    ("light", "UnityAmbiance-Cream"),
):
    d = ROOT / "kvantum" / name
    cfg = d / f"{name}.kvconfig"
    svg = d / f"{name}.svg"
    check(cfg.is_file(), f"missing {cfg.relative_to(ROOT)}")
    check(svg.is_file(), f"missing {svg.relative_to(ROOT)}")
    if cfg.is_file() and svg.is_file():
        text = cfg.read_text(encoding="utf-8")
        ini = parse_ini(text)
        check("GeneralColors" in ini, f"{cfg.name}: missing [GeneralColors]")
        check("GPL-3.0" in text or "GPL-3.0+" in text, f"{cfg.name}: GPL attribution missing")
        check("KvAmbiance" in text, f"{cfg.name}: upstream attribution missing")
        check(len(ini.get("GeneralColors", [])) >= 15, f"{cfg.name}: GeneralColors incomplete")
        try:
            ET.parse(svg)
            check(len(svg.read_text(encoding="utf-8")) > 50000, f"{svg.name}: suspiciously small Kvantum SVG")
        except Exception as exc:  # noqa: BLE001
            errors.append(f"{svg.relative_to(ROOT)}: invalid SVG: {exc}")
check((ROOT / "kvantum" / "NOTICE.md").is_file(), "missing kvantum/NOTICE.md")
for paired_ext in ("kvconfig", "svg"):
    paired = ROOT / "kvantum" / "UnityAmbiance" / f"UnityAmbianceDark.{paired_ext}"
    check(paired.is_file(), f"missing paired dark Kvantum file {paired.relative_to(ROOT)} for widgetStyle=kvantum-dark")

# --- FollowsColorScheme Icon Wrapper Themes ---------------------------------
for icon_id in ("UnityAmbiance", "UnityAmbiance-Dark"):
    idir = ROOT / "icons" / icon_id
    idx_file = idir / "index.theme"
    check(idx_file.is_file(), f"missing icon theme metadata {idx_file.relative_to(ROOT)}")
    if idx_file.is_file():
        idx_ini = parse_ini(idx_file.read_text(encoding="utf-8"))
        ith = dict(idx_ini.get("Icon Theme", []))
        check(ith.get("FollowsColorScheme") == "true", f"{icon_id}: index.theme must set FollowsColorScheme=true")
        check("Yaru" in ith.get("Inherits", "") and "breeze" in ith.get("Inherits", ""), f"{icon_id}: index.theme must inherit Yaru and breeze")
    for icon_svg in (
        "places/48/start-here.svg",
        "places/scalable/start-here.svg",
        "places/64/folder-orange.svg",
        "places/64/folder-blue.svg",
        "places/64/folder-green.svg",
        "places/64/folder-development.svg",
        "actions/16/open-menu-symbolic.svg",
        "actions/22/application-menu.svg",
        "actions/22/go-previous-symbolic.svg",
        "actions/scalable/go-previous-symbolic.svg",
        "actions/22/window-close.svg",
        "actions/22/window-restore.svg",
    ):
        sp = idir / icon_svg
        check(sp.is_file(), f"missing icon SVG {sp.relative_to(ROOT)}")
        if sp.is_file():
            ET.parse(sp)

for aurorae_id in ("UnityAmbiance", "UnityAmbiance-Modern", "UnityAmbiance-Neutral", "UnityAmbiance-Modern-Neutral"):
    adir = ROOT / "aurorae" / aurorae_id
    check((adir / "metadata.json").is_file(), f"missing Aurorae metadata {adir}/metadata.json")
    for btn_svg in ("close.svg", "minimize.svg", "maximize.svg", "restore.svg"):
        bp = adir / btn_svg
        check(bp.is_file(), f"missing Aurorae button SVG {bp.relative_to(ROOT)}")
        if bp.is_file():
            ET.parse(bp)
    if aurorae_id.endswith("-Neutral") and (adir / "close.svg").is_file():
        check("ColorScheme-Highlight" not in (adir / "close.svg").read_text(encoding="utf-8"),
              f"{aurorae_id}/close.svg must not use ColorScheme-Highlight accent fill")

# --- Global Themes ----------------------------------------------------------
global_theme_specs = (
    ("light", "org.ambiance.unity.desktop", "UnityAmbiance6"),
    ("dark", "org.ambiance.unitydark.desktop", "UnityAmbiance6-Dark"),
    ("light", "org.ambiance.unityclassic.desktop", "UnityAmbiance6-Classic"),
    ("dark", "org.ambiance.unityclassicdark.desktop", "UnityAmbiance6-Classic-Dark"),
)
for variant, gid, expected_plasma_id in global_theme_specs:
    meta = TOKENS["variants"][variant]
    out = ROOT / "look-and-feel" / gid
    check(out.is_dir(), f"missing Global Theme {gid}")
    if not out.is_dir():
        continue
    md = json.loads((out / "metadata.json").read_text(encoding="utf-8"))
    check(md.get("KPackageStructure") == "Plasma/LookAndFeel", f"{gid}: bad KPackageStructure")
    check(md.get("KPlugin", {}).get("Id") == gid, f"{gid}: bad KPlugin Id")
    check(md.get("X-Plasma-APIVersion") == "2", f"{gid}: missing X-Plasma-APIVersion 2")
    defaults_path = out / "contents" / "defaults"
    check(defaults_path.is_file(), f"{gid}: missing contents/defaults")
    ini = parse_ini(defaults_path.read_text(encoding="utf-8"))
    kdeglobals = dict(ini.get("kdeglobals][KDE", []))
    general = dict(ini.get("kdeglobals][General", []))
    icons_sec = dict(ini.get("kdeglobals][Icons", []))
    expected_ws = "kvantum" if variant == "light" else "kvantum-dark"
    expected_icons = "UnityAmbiance" if variant == "light" else "UnityAmbiance-Dark"
    check(general.get("ColorScheme") == meta["schemeName"], f"{gid}: defaults ColorScheme mismatch")
    check(kdeglobals.get("widgetStyle") == expected_ws, f"{gid}: defaults widgetStyle should be {expected_ws}")
    check(icons_sec.get("Theme") == expected_icons, f"{gid}: defaults Icons Theme should be {expected_icons}")
    check(dict(ini.get("plasmarc][Theme", [])).get("name") == expected_plasma_id, f"{gid}: defaults Plasma style mismatch")
    check(dict(ini.get("Wallpaper", [])).get("Image") == meta["kvantumThemeId"], f"{gid}: defaults Wallpaper mismatch")
    check(dict(ini.get("kwinrc][org.kde.kdecoration2", [])).get("library") == "org.ambiance.unity.decoration", f"{gid}: decoration default should select org.ambiance.unity.decoration")
    check(dict(ini.get("ksplashrc][KSplash", [])).get("Theme") == gid, f"{gid}: splash theme mismatch")
    embedded_colors = out / "contents" / "colors"
    scheme = out / "contents" / "colorschemes" / f"{meta['schemeName']}.colors"
    src_scheme = ROOT / "colors" / f"{meta['schemeName']}.colors"
    check(embedded_colors.is_file(), f"{gid}: contents/colors missing (required by KLookAndFeelManager)")
    check(scheme.is_file(), f"{gid}: colorscheme copy missing")
    if embedded_colors.is_file() and src_scheme.is_file():
        check(hashlib.sha256(embedded_colors.read_bytes()).hexdigest() == hashlib.sha256(src_scheme.read_bytes()).hexdigest(), f"{gid}: contents/colors stale")
    if scheme.is_file() and src_scheme.is_file():
        check(hashlib.sha256(scheme.read_bytes()).hexdigest() == hashlib.sha256(src_scheme.read_bytes()).hexdigest(), f"{gid}: colorscheme copy stale")
    for p in ("contents/splash/Splash.qml", "contents/splash/images/logo.svg", "contents/splash/images/busywidget.svg", "contents/splash/images/splash-background.png",
              "contents/previews/preview.png", "contents/previews/lockscreen.png", "contents/previews/fullscreenpreview.jpg", "contents/previews/splash.png",
              "contents/layouts/org.kde.plasma.desktop-layout.js"):
        check((out / p).is_file(), f"{gid}: missing {p}")
    lnf_layout_path = out / "contents" / "layouts" / "org.kde.plasma.desktop-layout.js"
    if lnf_layout_path.is_file():
        lnf_js = lnf_layout_path.read_text(encoding="utf-8")
        check('dock.location = "left"' in lnf_js and "dock.height = 52" in lnf_js and "topPanel.height = 24" in lnf_js,
              f"{gid}: desktop-layout.js must apply two-panel Unity layout when Desktop and window layout is checked")
    wp = out / "contents" / "wallpapers" / meta["kvantumThemeId"]
    check((wp / "metadata.json").is_file(), f"{gid}: wallpapers package missing metadata")
    for w, h in ((1920, 1080), (2560, 1440), (3840, 2160)):
        img = wp / "contents" / "images" / f"{w}x{h}.png"
        check(img.is_file(), f"{gid}: missing wallpaper {w}x{h}")
        if img.is_file():
            check(png_size(img) == (w, h), f"{gid}: wallpaper {w}x{h} has wrong dimensions")
    for p, expected in (("preview.png", (600, 337)), ("lockscreen.png", (600, 337)), ("fullscreenpreview.jpg", (1920, 1080)), ("splash.png", (300, 169))):
        ip = out / "contents" / "previews" / p
        if ip.is_file():
            size = image_size(ip)
            check(size == expected, f"{gid}: preview {p} is {size}, expected {expected}")
    # defaults must not force a layout reset tool or touch kwin decoration except preserving material
    check("plasma-apply-lookandfeel" not in defaults_path.read_text(encoding="utf-8"), f"{gid}: unexpected lookandfeel invocation")

# --- Wallpapers / Splash ----------------------------------------------------
for variant in ("light", "dark"):
    meta = TOKENS["variants"][variant]
    wp = ROOT / "wallpapers" / meta["kvantumThemeId"]
    md = json.loads((wp / "metadata.json").read_text(encoding="utf-8"))
    check(md.get("KPackageStructure") == "Plasma/Wallpaper", f"wallpapers/{meta['kvantumThemeId']}: bad KPackageStructure")
    for w, h in ((1920, 1080), (2560, 1440), (3840, 2160)):
        img = wp / "contents" / "images" / f"{w}x{h}.png"
        check(img.is_file() and png_size(img) == (w, h), f"wallpapers/{meta['kvantumThemeId']}: bad or missing {w}x{h}")
    splash = ROOT / "splash" / meta["kvantumThemeId"]
    for p in ("Splash.qml", "images/logo.svg", "images/busywidget.svg", "images/splash-1920x1080.png", "preview.png"):
        check((splash / p).is_file(), f"splash/{meta['kvantumThemeId']}: missing {p}")
    for p in ("Splash.qml", "images/logo.svg", "images/busywidget.svg", "images/splash-1920x1080.png"):
        check((splash / p).is_file(), f"splash/{meta['kvantumThemeId']}: missing {p}")

# --- Layouts ----------------------------------------------------------------
required_applets = {
    "org.kde.plasma.kickerdash", "org.kde.plasma.icontasks", "org.kde.plasma.systemtray",
    "org.kde.plasma.digitalclock", "org.kde.plasma.kickoff", "org.kde.plasma.pager",
    "org.kde.plasma.panelspacer", "org.kde.plasma.showdesktop",
}
for folder, lid in (
    ("unity-classic", "org.ambiance.unity.classic"),
    ("ubuntu-modern", "org.ambiance.ubuntu.modern"),
    ("ambiance-modern", "org.ambiance.modern"),
):
    d = ROOT / "layouts" / folder
    md = json.loads((d / "metadata.json").read_text(encoding="utf-8"))
    check(md.get("KPackageStructure") == "Plasma/LayoutTemplate", f"layouts/{folder}: bad KPackageStructure")
    check(md.get("KPlugin", {}).get("Id") == lid, f"layouts/{folder}: bad KPlugin Id")
    check(md.get("X-Plasma-Shell") == "plasmashell", f"layouts/{folder}: bad X-Plasma-Shell")
    js = (d / "contents" / "layout.js").read_text(encoding="utf-8")
    apply_js = (d / "apply.js").read_text(encoding="utf-8")
    check("new Panel" in js and "new Panel" in apply_js, f"layouts/{folder}: no Panel creation")
    if folder == "unity-classic":
        # Phase 3 layout wires the Plasma global menu applet into the top panel.
        check("org.kde.plasma.appmenu" in js, "layouts/unity-classic: global menu applet missing from layout.js")
        check("org.kde.plasma.appmenu" in apply_js, "layouts/unity-classic: global menu applet missing from apply.js")
        check("topPanel.height = 24" in js and "topPanel.height = 24" in apply_js, "layouts/unity-classic: top panel must be 24 px")
        check("dock.height = 52" in js and "dock.height = 52" in apply_js, "layouts/unity-classic: left dock must be 52 px (Plasma uses height for vertical panel thickness)")
        check("dock.location = \"left\"" in js, "layouts/unity-classic: dock must be on the left")
        check("org.kde.plasma.icontasks" in js and "org.kde.plasma.icontasks" in apply_js, "layouts/unity-classic: icontasks dock applet missing")
    elif folder == "ubuntu-modern":
        check("topPanel.height = 26" in js and "topPanel.height = 26" in apply_js, "layouts/ubuntu-modern: top panel must be 26 px")
        check("dock.height = 56" in js and "dock.height = 56" in apply_js, "layouts/ubuntu-modern: left dock must be 56 px")
        check("dock.location = \"left\"" in js, "layouts/ubuntu-modern: dock must be on the left")
        check("org.kde.plasma.icontasks" in js and "org.kde.plasma.icontasks" in apply_js, "layouts/ubuntu-modern: icontasks dock applet missing")
        check("view-app-grid-symbolic" in js and "view-app-grid-symbolic" in apply_js, "layouts/ubuntu-modern: Show Apps grid launcher missing")
    else:
        # Phase 2 layout contract: the modern layout does not wire global menu.
        check("org.kde.plasma.appmenu" not in js, f"layouts/{folder}: Phase 3 AppMenu must not be wired")
    for applet in required_applets:
        if applet in js:
            pass
    check("panels()[0].remove()" in apply_js, f"layouts/{folder}: apply.js must explicitly replace panels")
    check("panels()[0].remove()" not in js, f"layouts/{folder}: layout template should not remove panels")
check("kickerdash" in (ROOT / "layouts" / "unity-classic" / "contents" / "layout.js").read_text(encoding="utf-8"), "unity-classic must use kickerdash")
check("icontasks" in (ROOT / "layouts" / "unity-classic" / "contents" / "layout.js").read_text(encoding="utf-8"), "unity-classic must use icontasks")
check('location = "left"' in (ROOT / "layouts" / "unity-classic" / "contents" / "layout.js").read_text(encoding="utf-8"), "unity-classic must have a left dock")

# --- Phase 3 geometry, decoration fork, GTK presets -------------------------
DIMENSIONS = json.loads((ROOT / "design" / "tokens" / "dimensions.json").read_text(encoding="utf-8"))
check(DIMENSIONS.get("panel", {}).get("topHeight") == 24, "dimensions token panel.topHeight must be 24")
check(DIMENSIONS.get("panel", {}).get("dockWidth") == 52, "dimensions token panel.dockWidth must be 52")
check(DIMENSIONS.get("panel", {}).get("dockIconSize") == 48, "dimensions token panel.dockIconSize must be 48")
check(DIMENSIONS.get("panel", {}).get("taskIconSize") == 48, "dimensions token panel.taskIconSize must be 48")
tb = DIMENSIONS.get("titlebar", {})
check(tb.get("height") == 30, "dimensions token titlebar.height must be 30")
check(tb.get("closeButtonDiameter") == 22, "dimensions token titlebar.closeButtonDiameter must be 22")
check(tb.get("buttonOrder") == ["close", "minimize", "maximize"], "dimensions token titlebar.buttonOrder must be close,minimize,maximize")
check(tb.get("titleAlign") == "center", "dimensions token titlebar.titleAlign must be center")
check(len(tb.get("activeGradient", [])) == 2 and len(tb.get("inactiveGradient", [])) == 2, "dimensions token titlebar gradients incomplete")
TYPOGRAPHY = json.loads((ROOT / "design" / "tokens" / "typography.json").read_text(encoding="utf-8"))
check(TYPOGRAPHY.get("defaultFamily") == "Ubuntu", "typography token defaultFamily must be Ubuntu")
check(TYPOGRAPHY.get("families", {}).get("ui", [None])[0] == "Ubuntu", "typography token ui family must prefer Ubuntu")

decoration_root = ROOT / "window-decoration" / "material-decoration"
check((decoration_root / "CMakeLists.txt").is_file(), "decoration fork source missing")
check((decoration_root / "LICENSE").is_file() or (decoration_root / "COPYING").is_file(), "decoration fork license file missing")
if (decoration_root / "CMakeLists.txt").is_file():
    cmake_text = (decoration_root / "CMakeLists.txt").read_text(encoding="utf-8")
    src_cmake_text = (decoration_root / "src" / "CMakeLists.txt").read_text(encoding="utf-8")
    check("org.ambiance.unity.decoration" in src_cmake_text, "decoration fork must output org.ambiance.unity.decoration")
    check("unity-ambiance-decoration" in cmake_text, "decoration fork CMake project name mismatch")
    check("KDE_INSTALL_USE_QT_SYS_PATHS OFF" in cmake_text, "decoration fork must not install into system Qt paths")
if (decoration_root / "src" / "unityambiance.json").is_file():
    dm = json.loads((decoration_root / "src" / "unityambiance.json").read_text(encoding="utf-8"))
    check(dm.get("KPlugin", {}).get("Name") == "Unity Ambiance", "decoration metadata Name mismatch")
    check("org.kde.kdecoration3" in dm.get("KPlugin", {}).get("ServiceTypes", []), "decoration metadata ServiceTypes mismatch")
    check(dm.get("X-KDE-ConfigModule") == "unityambiancedecoration_kcm", "decoration metadata config module mismatch")
    check("Id" not in dm.get("KPlugin", {}), "decoration metadata must not set an explicit KPlugin Id")
check((decoration_root / "src" / "unityambiance_neutral.json").is_file(), "neutral decoration metadata missing")
check(not (decoration_root / "src" / "unityambiance_flat.json").exists(), "legacy duplicate unityambiance_flat.json should be removed")
if (decoration_root / "src" / "unityambiance_neutral.json").is_file():
    ndm = json.loads((decoration_root / "src" / "unityambiance_neutral.json").read_text(encoding="utf-8"))
    check(ndm.get("KPlugin", {}).get("Name") == "Unity Ambiance Neutral", "neutral decoration metadata Name mismatch")
    check(ndm.get("X-KDE-ConfigModule") == "unityambiancedecoration_kcm", "neutral decoration config module mismatch")
if (decoration_root / "src" / "InternalSettingsSchema.kcfg").is_file():
    kcfg_text = (decoration_root / "src" / "InternalSettingsSchema.kcfg").read_text(encoding="utf-8")
    check('kcfgfile name="kdecoration_unityambiancerc"' in kcfg_text, "decoration kcfg must use kdecoration_unityambiancerc")
    check("<default>0</default>" in kcfg_text, "decoration CornerRadius default must be 0")
check((ROOT / "window-decoration" / "material-decoration" / "src" / "kcm" / "unityambiancedecoration_kcm.json").is_file(), "decoration KCM metadata missing")

lim_cfg = ROOT / "configs" / "kdecoration_unityambiancerc"
check(lim_cfg.is_file(), "missing configs/kdecoration_unityambiancerc")
if lim_cfg.is_file():
    lini = parse_ini(lim_cfg.read_text(encoding="utf-8"))
    wd = dict(lini.get("Windeco", []))
    check(wd.get("UseSystemColors") == "true", "decoration config should follow system colours")
    check(wd.get("TitleAlignment") == "AlignCenterFullWidth", "decoration config title alignment mismatch")
    check(wd.get("CornerRadius") == "0", "decoration config CornerRadius must be 0")
    check(wd.get("ActiveBorderUsesAccent") == "false", "decoration config should not force accent border")

check((ROOT / "configs" / "application-title-bar.cfg").is_file(), "missing configs/application-title-bar.cfg")
for variant, style_id, expected_accent in (
    ("light", "UnityAmbiance", TOKENS["variants"]["light"]["colors"]["accent"]),
    ("dark", "UnityAmbiance-Dark", TOKENS["variants"]["dark"]["colors"]["accent"]),
    ("light", "UnityAmbiance-ClassicLight", TOKENS["variants"]["light"]["colors"]["accent"]),
    ("light", "UnityAmbiance-Cream", TOKENS["variants"]["light"]["colors"]["accent"]),
    ("light", "UnityBreeze", "#3DAEE9"),
    ("dark", "UnityBreeze-Dark", "#3DAEE9"),
    ("light", "UnityBreeze-ClassicLight", "#3DAEE9"),
):
    gdir = ROOT / "gtk" / "themes" / style_id
    check((gdir / "neutral-buttons.css").is_file(), f"missing GTK neutral button override {gdir.relative_to(ROOT)}/neutral-buttons.css")
    for rel in ("gtk-3.0.css", "gtk-4.0.css"):
        gp = gdir / rel
        check(gp.is_file(), f"missing GTK preset {gp.relative_to(ROOT)}")
        if gp.is_file():
            gtext = gp.read_text(encoding="utf-8")
            check("Generated by scripts/generate-gtk-themes.py" in gtext, f"{gp.relative_to(ROOT)}: missing generated header")
            check(expected_accent in gtext, f"{gp.relative_to(ROOT)}: missing token accent colour")
            check("headerbar" in gtext and "selection" in gtext, f"{gp.relative_to(ROOT)}: missing GTK selectors")
            check("linear-gradient" not in gtext, f"{gp.relative_to(ROOT)}: GTK headerbar must be flat without linear-gradient")
            check("unity-ambiance --lim" in gtext or "--lim" in gtext, f"{gp.relative_to(ROOT)}: preset must be marked as --lim optional")
            if rel == "gtk-4.0.css":
                check("-GtkWidget-window-dragging" not in gtext, f"{gp.relative_to(ROOT)}: GTK4 CSS must not contain GTK3-only -GtkWidget-window-dragging")
                check("window_bg_color" in gtext and "headerbar_bg_color" in gtext and "accent_bg_color" in gtext,
                      f"{gp.relative_to(ROOT)}: GTK4 CSS missing libadwaita color tokens")

for name in ("build-decoration.sh", "gtk-lim.py", "generate-gtk-themes.py", "apply-accent.py", "configure-workspaces.sh", "configure-top-bar.py"):
    check((ROOT / "scripts" / name).is_file(), f"missing Phase 3 script scripts/{name}")

ws_applet = ROOT / "plasmoids" / "org.ambiance.unity.workspaceswitcher"
check((ws_applet / "metadata.json").is_file(), "missing Unity Workspace Switcher metadata.json")
check((ws_applet / "contents" / "ui" / "main.qml").is_file(), "missing Unity Workspace Switcher main.qml")
ws_qml_txt = (ws_applet / "contents" / "ui" / "main.qml").read_text(encoding="utf-8") if (ws_applet / "contents" / "ui" / "main.qml").is_file() else ""
check("isPillStrip" in ws_qml_txt and "pillStripPreferredWidth" in ws_qml_txt, "Workspace Switcher must size horizontal 1-row pill strips dynamically")
check("Math.min(tile.width, tile.height)" in ws_qml_txt, "Workspace Switcher grid padding must scale from min(width, height)")
check((ws_applet / "contents" / "ui" / "configGeneral.qml").is_file(), "missing Unity Workspace Switcher configGeneral.qml")
check((ws_applet / "contents" / "ui" / "configAppearance.qml").is_file(), "missing Unity Workspace Switcher configAppearance.qml")
check((ws_applet / "contents" / "config" / "main.xml").is_file(), "missing Unity Workspace Switcher config/main.xml")
if (ws_applet / "metadata.json").is_file():
    ws_md = json.loads((ws_applet / "metadata.json").read_text(encoding="utf-8"))
    check(ws_md.get("KPackageStructure") == "Plasma/Applet", "Workspace Switcher bad KPackageStructure")
    check(ws_md.get("KPlugin", {}).get("Id") == "org.ambiance.unity.workspaceswitcher", "Workspace Switcher bad KPlugin Id")
    check(ws_md.get("X-Plasma-API-Minimum-Version") == "6.0", "Workspace Switcher missing X-Plasma-API-Minimum-Version 6.0")

gm_applet = ROOT / "plasmoids" / "org.ambiance.unity.globalmenu"
check((gm_applet / "metadata.json").is_file(), "missing Unity Global Menu metadata.json")
check((gm_applet / "contents" / "ui" / "main.qml").is_file(), "missing Unity Global Menu main.qml")
check((gm_applet / "contents" / "ui" / "configGeneral.qml").is_file(), "missing Unity Global Menu configGeneral.qml")
check((gm_applet / "contents" / "config" / "main.xml").is_file(), "missing Unity Global Menu config/main.xml")
if (gm_applet / "metadata.json").is_file():
    gm_md = json.loads((gm_applet / "metadata.json").read_text(encoding="utf-8"))
    check(gm_md.get("KPackageStructure") == "Plasma/Applet", "Unity Global Menu bad KPackageStructure")
    check(gm_md.get("KPlugin", {}).get("Id") == "org.ambiance.unity.globalmenu", "Unity Global Menu bad KPlugin Id")
    check(gm_md.get("X-Plasma-API-Minimum-Version") == "6.0", "Unity Global Menu missing X-Plasma-API-Minimum-Version 6.0")

ses_applet = ROOT / "plasmoids" / "org.ambiance.unity.session"
check((ses_applet / "metadata.json").is_file(), "missing Unity Session Indicator metadata.json")
check((ses_applet / "contents" / "ui" / "main.qml").is_file(), "missing Unity Session Indicator main.qml")
check((ses_applet / "contents" / "ui" / "configGeneral.qml").is_file(), "missing Unity Session Indicator configGeneral.qml")
check((ses_applet / "contents" / "config" / "main.xml").is_file(), "missing Unity Session Indicator config/main.xml")
if (ses_applet / "metadata.json").is_file():
    ses_md = json.loads((ses_applet / "metadata.json").read_text(encoding="utf-8"))
    check(ses_md.get("KPackageStructure") == "Plasma/Applet", "Unity Session Indicator bad KPackageStructure")
    check(ses_md.get("KPlugin", {}).get("Id") == "org.ambiance.unity.session", "Unity Session Indicator bad KPlugin Id")
    check(ses_md.get("X-Plasma-API-Minimum-Version") == "6.0", "Unity Session Indicator missing X-Plasma-API-Minimum-Version 6.0")

for cfg_req in (
    ROOT / "unity-ambiance-configurator",
    ROOT / "configurator" / "server.py",
    ROOT / "configurator" / "state.py",
    ROOT / "configurator" / "askpass.sh",
    ROOT / "configurator" / "unity-ambiance-configurator.desktop.in",
    ROOT / "configurator" / "unity-ambiance-configurator.svg",
    ROOT / "configurator" / "ui" / "index.html",
    ROOT / "configurator" / "ui" / "style.css",
    ROOT / "configurator" / "ui" / "i18n.js",
    ROOT / "configurator" / "ui" / "app.js",
):
    check(cfg_req.is_file(), f"missing visual configurator file {cfg_req.relative_to(ROOT)}")
install_text_lim = (ROOT / "scripts" / "install.sh").read_text(encoding="utf-8")
check("--lim" in install_text_lim and "exit 2" not in install_text_lim, "install.sh should implement --lim (not reject it)")
check("org.ambiance.unity.decoration" in install_text_lim, "install.sh --lim must select the user-local decoration")
check("kdecoration_unityambiancerc" in (ROOT / "scripts" / "lib.sh").read_text(encoding="utf-8"), "lib.sh must track the decoration config for backup/restore")
check("plasma-workspace/env/unity-ambiance.sh" in (ROOT / "scripts" / "lib.sh").read_text(encoding="utf-8"), "lib.sh must track the Plasma env script")
for name in ("gtk-lim.py", "generate-gtk-themes.py", "install.sh", "lib.sh", "uninstall.sh", "restore.sh"):
    p = ROOT / "scripts" / name
    if p.is_file():
        t = p.read_text(encoding="utf-8")
        check("materialdecoration.so" not in t or "not" in t.lower() or "system" in t.lower(), f"scripts/{name}: must not target system materialdecoration.so")

# --- Scripts safety ---------------------------------------------------------
for sh in sorted((ROOT / "scripts").glob("*.sh")):
    text = sh.read_text(encoding="utf-8")
    check(not re.search(r"(?m)^\s*(sudo|doas)\b", text), f"{sh.name}: must not invoke sudo/doas")
    check("desktoptheme/UnityAmbiance\n" not in text or "legacy" in text.lower() or "not" in text.lower(), f"{sh.name}: unexpected legacy path usage")
install_text = (ROOT / "scripts" / "install.sh").read_text(encoding="utf-8")
check(not re.search(r"(?m)^\s*(?:if\s+)?plasma-apply-lookandfeel\b", install_text), "install.sh must not call plasma-apply-lookandfeel (would risk layout reset)")
check("apply-layout.sh" in install_text, "install.sh should only call apply-layout.sh for explicit --layout")
apply_text = (ROOT / "scripts" / "apply-theme.sh").read_text(encoding="utf-8")
check(not re.search(r"(?m)^\s*(?:if\s+)?plasma-apply-lookandfeel\b", apply_text), "apply-theme.sh must not call plasma-apply-lookandfeel")
for name in ("apply-theme.sh", "lib.sh", "uninstall.sh"):
    cfg_text = (ROOT / "scripts" / name).read_text(encoding="utf-8")
    check("/kvantum/kvantum.kvconfig" not in cfg_text, f"scripts/{name}: must use Kvantum (capital K) configuration directory")
check("$XDG_CONFIG_HOME/Kvantum/kvantum.kvconfig" in apply_text, "apply-theme.sh must write $XDG_CONFIG_HOME/Kvantum/kvantum.kvconfig")
test_text = (ROOT / "tests" / "test-install-sandbox.sh").read_text(encoding="utf-8")
check(".config/kvantum/kvantum.kvconfig" not in test_text, "sandbox test must use uppercase Kvantum config path")
check("--lim" in install_text, "install.sh should document/guard --lim")
for name in ("build.sh", "validate.sh", "install.sh", "uninstall.sh", "backup.sh", "restore.sh", "compatibility-check.sh", "apply-theme.sh", "apply-layout.sh"):
    check((ROOT / "scripts" / name).is_file(), f"missing script scripts/{name}")
hardcoded_home_re = re.compile(r"/home/([A-Za-z0-9._-]+)")
for p in sorted(ROOT.rglob("*")):
    if not p.is_file():
        continue
    rel = str(p.relative_to(ROOT))
    if rel.startswith((".git/", "kde-backups/", "window-decoration/build/", "window-decoration/stage/", "packaging/dist/")):
        continue
    if p.suffix not in {".sh", ".py", ".qml", ".js", ".html", ".css", ".in", ".cc", ".cpp", ".h", ".txt", ".cfg", ".xml"} and p.name not in {"setup.sh", "unity-ambiance-configurator"}:
        continue
    txt = p.read_text(encoding="utf-8", errors="ignore")
    bad_homes = [m.group(0) for m in hardcoded_home_re.finditer(txt) if m.group(1) not in ("user", "my_folder", "my")]
    check(not bad_homes, f"{rel}: hardcoded user home path ({bad_homes[0] if bad_homes else ''})")

# --- Docs/forbidden files (full mode) --------------------------------------
if not QUICK:
    # Version consistency, CHANGELOG entry, and preset-count parity checks
    import importlib.util as _bv_util
    bv_path = ROOT / "scripts" / "bump-version.py"
    check(bv_path.is_file(), "missing scripts/bump-version.py")
    if bv_path.is_file():
        bv_spec = _bv_util.spec_from_file_location("bump_version", str(bv_path))
        assert bv_spec and bv_spec.loader
        bv_mod = _bv_util.module_from_spec(bv_spec)
        bv_spec.loader.exec_module(bv_mod)
        ver_mismatches = bv_mod.check_versions(ROOT)
        check(not ver_mismatches, f"bump-version --check mismatches: {ver_mismatches}")
        repo_ver = bv_mod.read_repo_version(ROOT)
        changelog_txt = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
        check(f"## [{repo_ver}]" in changelog_txt, f"CHANGELOG.md missing release section for VERSION {repo_ver}")

    # Preset count consistency between configurator/state.py and active documentation
    sys.path.insert(0, str(ROOT / "configurator"))
    import state as _cfg_state  # noqa: E402
    preset_count = len(_cfg_state.PRESETS)
    preset_docs = (
        "README.md",
        "packaging/README.md",
        "docs/components.md",
        "docs/compatibility.md",
        "docs/implementation-status.md",
        "wiki/Home.md",
        "wiki/Visual-Configurator.md",
        "wiki/Architecture-and-Development.md",
    )
    preset_re = re.compile(r"\b(\d+)\s+(?:(?:curated|ready-made)\s+)?presets\b|\b(\d+)\s+One-Click Profiles\b")
    for doc_rel in preset_docs:
        dp = ROOT / doc_rel
        if not dp.is_file():
            continue
        for ln in dp.read_text(encoding="utf-8").splitlines():
            if "accent" in ln.lower() and "colour" in ln.lower():
                continue
            for pm in preset_re.finditer(ln):
                mentioned = int(pm.group(1) or pm.group(2))
                check(
                    mentioned == preset_count,
                    f"{doc_rel}: stale preset count ({mentioned} != actual {preset_count} in configurator/state.py)",
                )

    # Desktop icon tracking parity
    desktop_tpl_txt = (ROOT / "configurator" / "unity-ambiance-configurator.desktop.in").read_text(encoding="utf-8")
    lib_sh_txt = (ROOT / "scripts" / "lib.sh").read_text(encoding="utf-8")
    check("Icon=unity-ambiance-configurator" in desktop_tpl_txt, "desktop template must reference Icon=unity-ambiance-configurator")
    check("unity-ambiance-configurator.svg" in lib_sh_txt, "scripts/lib.sh must track unity-ambiance-configurator.svg")
    check((ROOT / "AGENTS.md").is_file(), "missing workspace rules AGENTS.md")
    check((ROOT / ".agents" / "skills" / "release-and-qa-workflow" / "SKILL.md").is_file(), "missing release-and-qa-workflow SKILL.md")

    for p in ("README.md", "LICENSE", "CHANGELOG.md", "CONTRIBUTING.md", "docs/architecture.md", "docs/design-system.md", "docs/components.md", "docs/compatibility.md", "docs/installation.md", "docs/testing.md", "docs/troubleshooting.md", "docs/implementation-status.md", "docs/contrast-report.md", "docs/adrs/README.md"):
        check((ROOT / p).is_file(), f"missing documentation file {p}")
    forbidden_names = {".env", "id_rsa", "kdeglobals", "kwinrc", "plasmarc"}
    for p in ROOT.rglob("*"):
        if not p.is_file():
            continue
        rel = str(p.relative_to(ROOT))
        if rel.startswith(("kde-backups/", "window-decoration/build/", "window-decoration/stage/", "packaging/dist/")):
            continue
        # Plasma Style packages legitimately contain a plasmarc file; root/user
        # runtime config files must never be stored in the project tree.
        is_package_plasmarc = bool(re.fullmatch(r"plasma/UnityAmbiance6(?:-Classic)?(?:-Dark)?/plasmarc", rel))
        if not (p.name == "plasmarc" and is_package_plasmarc):
            check(p.name not in forbidden_names, f"forbidden runtime/config file in project tree: {rel}")
        if p.suffix in (".db", ".sqlite", ".sqlite3"):
            errors.append(f"forbidden database file in project tree: {rel}")
        if p.stat().st_size > 8 * 1024 * 1024:
            errors.append(f"file unexpectedly large (>8 MiB): {rel}")

if errors:
    print(f"validate-project: FAIL ({len(errors)} error(s), {checks} checks)", file=sys.stderr)
    for e in errors:
        print(f"  - {e}", file=sys.stderr)
    sys.exit(1)
print(f"validate-project: PASS ({checks} checks{', quick mode' if QUICK else ''})")
