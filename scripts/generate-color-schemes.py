#!/usr/bin/env python3
"""Generate KDE Plasma 6 .colors files from design/tokens/colors.json.

The output contains the standard KDE colour sets plus the explicit
[Colors:Icon] and [Colors:Active] sections required by the project contract.
[Colors:Header][Inactive] and [ColorEffects:*] encode inactive/disabled states;
[WM] encodes active/inactive window manager colours.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOKENS = json.loads((ROOT / "design" / "tokens" / "colors.json").read_text(encoding="utf-8"))


def hx(value: str) -> str:
    value = value.lstrip("#").upper()
    r, g, b = (int(value[i : i + 2], 16) for i in (0, 2, 4))
    return f"{r},{g},{b}"


def emit_section(name: str, values: list[tuple[str, str]]) -> str:
    lines = [f"[{name}]"]
    lines += [f"{key}={value}" for key, value in values]
    return "\n".join(lines) + "\n"


def foreground_set(c: dict[str, str], *, dark_surface: bool = False) -> list[tuple[str, str]]:
    if dark_surface:
        # This palette is always used on a dark surface (#2C2B29/#1D2227),
        # including in the Light variant, so foregrounds must be light.
        return [
            ("ForegroundActive", hx("#FF9D7A")),
            ("ForegroundInactive", hx(c["textOnDarkSecondary"])),
            ("ForegroundLink", hx("#FF9D7A")),
            ("ForegroundNegative", hx("#FF9E94")),
            ("ForegroundNeutral", hx("#FFD166")),
            ("ForegroundNormal", hx(c["textOnDark"])),
            ("ForegroundPositive", hx("#7EE2A8")),
            ("ForegroundVisited", hx("#D7B5FF")),
        ]
    return [
        ("ForegroundActive", hx(c["textActive"])),
        ("ForegroundInactive", hx(c["textSecondary"])),
        ("ForegroundLink", hx(c["textLink"])),
        ("ForegroundNegative", hx(c["negative"])),
        ("ForegroundNeutral", hx(c["neutral"])),
        ("ForegroundNormal", hx(c["textPrimary"])),
        ("ForegroundPositive", hx(c["positive"])),
        ("ForegroundVisited", hx(c["textVisited"])),
    ]


def colour_set(
    c: dict[str, str],
    *,
    bg: str,
    alt: str,
    fg_normal: str,
    fg_inactive: str,
    fg_set: list[tuple[str, str]] | None = None,
    focus: str | None = None,
    hover: str | None = None,
) -> list[tuple[str, str]]:
    pairs: list[tuple[str, str]] = [
        ("BackgroundAlternate", hx(alt)),
        ("BackgroundNormal", hx(bg)),
        ("DecorationFocus", hx(focus or c["focusRing"])),
        ("DecorationHover", hx(hover or c["accentHover"])),
    ]
    if fg_set is None:
        base = foreground_set(c)
        # Override normal/inactive foreground for this colour set.
        base = [(k, v) for k, v in base if k not in ("ForegroundNormal", "ForegroundInactive")]
        base += [
            ("ForegroundInactive", hx(fg_inactive)),
            ("ForegroundNormal", hx(fg_normal)),
        ]
        base.sort(key=lambda kv: kv[0])
        pairs += base
    else:
        pairs += fg_set
    return pairs


def _cream_meta() -> dict[str, object]:
    light_meta = TOKENS["variants"]["light"]
    c = dict(light_meta["colors"])
    c.update(
        {
            "window": "#F7F4EE",
            "windowAlternate": "#EFECE4",
            "base": "#FFFFFF",
            "baseAlternate": "#FAF8F4",
            "button": "#F2EFE8",
            "buttonAlternate": "#E9E4DB",
            "header": "#EFECE4",
            "headerAlternate": "#E6E1D7",
            "headerInactive": "#F5F2EB",
            "headerInactiveAlternate": "#EFECE4",
            "textPrimary": "#2F2D2A",
            "textSecondary": "#6A655D",
            "textDisabled": "#9A948A",
            "textOnHeader": "#2F2D2A",
            "textOnHeaderSecondary": "#6A655D",
            "border": "#D5CFC3",
            "borderStrong": "#AFA89B",
            "iconNormal": "#2F2D2A",
            "iconDisabled": "#9A948A",
        }
    )
    return {
        "id": "UnityAmbiance-Cream",
        "name": "Unity Ambiance Cream",
        "schemeName": "UnityAmbiance-Cream",
        "colors": c,
    }


def build_variant(variant: str) -> str:
    meta = _cream_meta() if variant == "cream" else TOKENS["variants"][variant]
    c = meta["colors"]
    is_light = variant in ("light", "cream")
    is_cream = variant == "cream"
    out: list[str] = [
        f"# Unity Ambiance for KDE Plasma 6 - {meta['name']} colour scheme\n"
        "# Generated from design/tokens/colors.json by scripts/generate-color-schemes.py.\n"
        "# SPDX-License-Identifier: MIT\n"
    ]

    out.append(
        emit_section(
            "ColorEffects:Disabled",
            [
                ("Color", hx(c["textDisabled"])),
                ("ColorAmount", "0"),
                ("ColorEffect", "0"),
                ("ContrastAmount", "0.65"),
                ("ContrastEffect", "1"),
                ("IntensityAmount", "0.1"),
                ("IntensityEffect", "2"),
            ],
        )
    )
    out.append(
        emit_section(
            "ColorEffects:Inactive",
            [
                ("ChangeSelectionColor", "false"),
                ("Color", hx(c["textSecondary"])),
                ("ColorAmount", "0.025"),
                ("ColorEffect", "2"),
                ("ContrastAmount", "0.1"),
                ("ContrastEffect", "2"),
                ("Enable", "true"),
                ("IntensityAmount", "0"),
                ("IntensityEffect", "0"),
            ],
        )
    )

    # Standard colour sets.
    out.append(
        emit_section(
            "Colors:Button",
            colour_set(
                c,
                bg=c["button"],
                alt=c["buttonAlternate"],
                fg_normal=c["textPrimary"],
                fg_inactive=c["textSecondary"],
                focus=c["accent"],
            ),
        )
    )
    out.append(
        emit_section(
            "Colors:Selection",
            colour_set(
                c,
                bg=c["selection"],
                alt=c["selectionHover"],
                fg_normal=c["selectionText"],
                fg_inactive=c["selectionTextInactive"],
                fg_set=[
                    ("ForegroundActive", hx(c["selectionText"])),
                    ("ForegroundInactive", hx(c["selectionTextInactive"])),
                    ("ForegroundLink", hx("#FFE3D6")),
                    ("ForegroundNegative", hx("#FFDAD6")),
                    ("ForegroundNeutral", hx("#FFE8B8")),
                    ("ForegroundNormal", hx(c["selectionText"])),
                    ("ForegroundPositive", hx("#D8FFE5")),
                    ("ForegroundVisited", hx("#FFE3D6")),
                ],
                focus=c["focusRing"],
                hover=c["accentHover"],
            ),
        )
    )
    out.append(
        emit_section(
            "Colors:Tooltip",
            colour_set(
                c,
                bg=c["tooltip"],
                alt=c["tooltipAlternate"],
                fg_normal=c["textOnDark"],
                fg_inactive=c["textOnDarkSecondary"],
                fg_set=foreground_set(c, dark_surface=True),
            ),
        )
    )
    out.append(
        emit_section(
            "Colors:View",
            colour_set(
                c,
                bg=c["base"],
                alt=c["baseAlternate"],
                fg_normal=c["textPrimary"],
                fg_inactive=c["textSecondary"],
            ),
        )
    )
    out.append(
        emit_section(
            "Colors:Window",
            colour_set(
                c,
                bg=c["window"],
                alt=c["windowAlternate"],
                fg_normal=c["textPrimary"],
                fg_inactive=c["textSecondary"],
            ),
        )
    )
    out.append(
        emit_section(
            "Colors:Complementary",
            colour_set(
                c,
                bg=c["surfaceDark"],
                alt=c["surfaceDeep"],
                fg_normal=c["textOnDark"],
                fg_inactive=c["textOnDarkSecondary"],
                fg_set=foreground_set(c, dark_surface=True),
            ),
        )
    )
    if is_light:
        # In Light mode, KDE apps (Dolphin, System Settings, Kirigami) paint
        # window toolbars/headers with [Colors:Header] and expect dark icons/text
        # when the window style is light; keep [WM] dark graphite for titlebars.
        out.append(
            emit_section(
                "Colors:Header",
                colour_set(
                    c,
                    bg=c["windowAlternate"],
                    alt=c["window"],
                    fg_normal=c["textPrimary"],
                    fg_inactive=c["textSecondary"],
                    focus=c["focusRing"],
                    hover=c["accentHover"],
                ),
            )
        )
        out.append(
            "[Colors:Header][Inactive]\n"
            + "\n".join(
                f"{key}={value}"
                for key, value in colour_set(
                    c,
                    bg=c["window"],
                    alt=c["windowAlternate"],
                    fg_normal=c["textSecondary"],
                    fg_inactive=c["textSecondary"],
                    focus=c["focusRing"],
                    hover=c["accentHover"],
                )
            )
            + "\n"
        )
    else:
        out.append(
            emit_section(
                "Colors:Header",
                colour_set(
                    c,
                    bg=c["header"],
                    alt=c["headerAlternate"],
                    fg_normal=c["textOnHeader"],
                    fg_inactive=c["textOnHeaderSecondary"],
                    fg_set=[
                        ("ForegroundActive", hx(c["accentHover"])),
                        ("ForegroundInactive", hx(c["textOnHeaderSecondary"])),
                        ("ForegroundLink", hx("#FFB38F")),
                        ("ForegroundNegative", hx("#FF9E94")),
                        ("ForegroundNeutral", hx("#FFD166")),
                        ("ForegroundNormal", hx(c["textOnHeader"])),
                        ("ForegroundPositive", hx("#7EE2A8")),
                        ("ForegroundVisited", hx("#E0C2FF")),
                    ],
                    focus=c["accentHover"],
                    hover=c["accentHover"],
                ),
            )
        )
        # KDE groups can have a sub-group suffix, producing [Colors:Header][Inactive].
        header_inactive = [
            ("BackgroundAlternate", hx(c["headerInactiveAlternate"])),
            ("BackgroundNormal", hx(c["headerInactive"])),
            ("DecorationFocus", hx(c["accentHover"])),
            ("DecorationHover", hx(c["accentHover"])),
            ("ForegroundActive", hx(c["textOnHeaderSecondary"])),
            ("ForegroundInactive", hx(c["textOnHeaderSecondary"])),
            ("ForegroundLink", hx("#FFB38F")),
            ("ForegroundNegative", hx("#FF9E94")),
            ("ForegroundNeutral", hx("#FFD166")),
            ("ForegroundNormal", hx(c["textOnHeaderSecondary"])),
            ("ForegroundPositive", hx("#7EE2A8")),
            ("ForegroundVisited", hx("#E0C2FF")),
        ]
        out.append(
            "[Colors:Header][Inactive]\n"
            + "\n".join(f"{key}={value}" for key, value in header_inactive)
            + "\n"
        )
    # Explicit Icon category requested by the project contract. It mirrors Window/View
    # iconography tokens; standard KDE apps that do not read this group simply ignore it.
    out.append(
        emit_section(
            "Colors:Icon",
            [
                ("BackgroundAlternate", hx(c["windowAlternate"])),
                ("BackgroundNormal", hx(c["window"])),
                ("DecorationFocus", hx(c["focusRing"])),
                ("DecorationHover", hx(c["accentHover"])),
                ("ForegroundActive", hx(c["iconActive"])),
                ("ForegroundInactive", hx(c["textDisabled"])),
                ("ForegroundLink", hx(c["textLink"])),
                ("ForegroundNegative", hx(c["negative"])),
                ("ForegroundNeutral", hx(c["neutral"])),
                ("ForegroundNormal", hx(c["iconNormal"])),
                ("ForegroundPositive", hx(c["positive"])),
                ("ForegroundVisited", hx(c["textVisited"])),
            ],
        )
    )
    # Explicit Active category: mirrors the active window palette for tools that
    # inspect active colours as a named set. KDE itself uses [WM] active* keys.
    active_fg_set = (
        None
        if is_cream
        else [
            ("ForegroundActive", hx(c["accentHover"])),
            ("ForegroundInactive", hx(c["textOnHeaderSecondary"])),
            ("ForegroundLink", hx("#FFB38F")),
            ("ForegroundNegative", hx("#FF9E94")),
            ("ForegroundNeutral", hx("#FFD166")),
            ("ForegroundNormal", hx(c["textOnHeader"])),
            ("ForegroundPositive", hx("#7EE2A8")),
            ("ForegroundVisited", hx("#E0C2FF")),
        ]
    )
    out.append(
        emit_section(
            "Colors:Active",
            colour_set(
                c,
                bg=c["header"],
                alt=c["headerAlternate"],
                fg_normal=c["textOnHeader"],
                fg_inactive=c["textOnHeaderSecondary"],
                fg_set=active_fg_set,
                focus=c["accentHover"],
                hover=c["accentHover"],
            ),
        )
    )

    out.append(
        emit_section(
            "General",
            [
                ("ColorScheme", meta["schemeName"]),
                ("Name", meta["name"]),
                ("shadeSortColumn", "true"),
            ],
        )
    )
    out.append(emit_section("KDE", [("contrast", "4")]))
    out.append(
        emit_section(
            "WM",
            [
                ("activeBackground", hx(c["header"])),
                ("activeBlend", hx(c["header"])),
                ("activeForeground", hx(c["textOnHeader"])),
                ("inactiveBackground", hx(c["headerInactive"])),
                ("inactiveBlend", hx(c["headerInactive"])),
                ("inactiveForeground", hx(c["textOnHeaderSecondary"])),
            ],
        )
    )
    return "\n".join(out)


def main() -> None:
    out_dir = ROOT / "colors"
    out_dir.mkdir(parents=True, exist_ok=True)
    for variant, meta in TOKENS["variants"].items():
        path = out_dir / f"{meta['schemeName']}.colors"
        path.write_text(build_variant(variant), encoding="utf-8")
        print(f"wrote {path.relative_to(ROOT)}")
    cream_path = out_dir / "UnityAmbiance-Cream.colors"
    cream_path.write_text(build_variant("cream"), encoding="utf-8")
    print(f"wrote {cream_path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
