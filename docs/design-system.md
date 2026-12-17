# Design System — Unity Ambiance for KDE Plasma 6

The design system is defined by four JSON token files in `design/tokens/` and
is shared by all generated artifacts (colour schemes, Plasma Styles, Kvantum,
wallpapers, splash, previews and Global Themes). Visual prototypes live in
`design/svg/`.

## 1. Colour tokens (`colors.json`)

Two variants share component structure and state semantics:

| Purpose | Light | Dark |
|---|---|---|
| Window background | `#F2F1F0` | `#41403B` |
| Window alternate | `#E8E6E3` | `#484742` |
| Base / view | `#FFFFFF` | `#2E2D2A` |
| Button | `#F2F1F0` | `#1D2227` |
| Header (active titlebar) | `#3C3B37` | `#2C2B29` |
| Header inactive | `#4A4944` | `#353430` |
| Panel | `#3C3B37` (dark in both) | `#2C2B29` |
| Dock | `#2C2B29` | `#1D2227` |
| Tooltip | `#2C2B29` | `#1D2227` |
| Primary text | `#333333` | `#EBEBEB` |
| Secondary text | `#67635E` | `#C9C5BC` |
| Disabled text | `#9B9690` | `#8D8A84` |
| Text on header | `#FFFFFF` | `#FFFFFF` |
| Header secondary text | `#D6D2C9` | `#C9C5BC` |
| Link / active text | `#A5320B` | `#FF9D7A` |
| Accent (graphic/focus) | `#DD4814` | `#DD4814` (graphic); focus ring `#F07746` |
| Accent hover | `#F07746` | `#F07746` |
| Accent active / selection | `#C23C0E` | `#C23C0E` |
| Selection text | `#FFFFFF` | `#FFFFFF` |
| Positive status | `#1A6B32` | `#7EE2A8` |
| Negative status | `#B42318` | `#FF9E94` |
| Neutral status | `#7A5200` | `#FFD166` |
| Border / strong border | `#BEB9B3` / `#8F8A84` | `#5A5852` / `#77736C` |

Full token list (including alternates, hover, panel/dock accents, icon and
overlay/shadow tokens) is in `design/tokens/colors.json`.

### Contrast rules

`scripts/contrast-check.py` computes WCAG 2.x relative-luminance ratios for
all configured text (minimum 4.5:1) and non-text (minimum 3.0:1) pairs. The
current report (`docs/contrast-report.md`) checks **36 pairs with 0 failures**.
Key adjustments:

- Light secondary text darkened `#77736E` → `#67635E` to pass AA.
- Selection background uses `#C23C0E` with white text (5.32:1); raw `#DD4814`
  with white is 4.19:1 and is not used for normal text. White on `#F07746`
  is never used for text.
- Dark accent text/link uses `#FF9D7A`; dark focus ring uses `#F07746`
  (3.68:1 on `#41403B`, ≥ 3.0:1). Raw `#DD4814` remains the graphic accent.

## 2. Dimensions and geometry (`dimensions.json`)

Logical pixels at 100%; Qt/Plasma scale for 125/150/200% and fractional scaling.

- Spacing scale: `2, 4, 6, 8, 12, 16, 24, 32` (`xxs`…`xxxl`).
- Radii: small `2`, control `3`, menu `4`, window `6`.
- Borders: hairline/normal `1`, focus `2`.
- Titlebar: height `30` (compact `26`), padding `8`, button `22`, glyph `12`,
  spacing `4`; order **close, minimize, maximize** on the left with circular
  orange-accented close button and dark neutral minimize/maximize buttons;
  title centred, 11pt weight 600.
- Panels: top `28`, bottom `40`, dock width `48`; icon sizes 16/22/24/32.
- Controls: button min height `26`, input `28`, checkbox/radio `16`, switch
  `38×20`, menu item `24`, tab `28`, scrollbar `12`, slider handle `14`,
  progress bar `4`.
- Dialogs/popups: min dialog width `360`, padding `12`; popup padding `6`,
  radius `4`, shadow blur `12`.
- Splash: logical `1920×1080`, logo `96`, busy indicator `36`.
- Wallpapers: `1920×1080`, `2560×1440`, `3840×2160`.
- Previews: thumbnail `600×337`, fullscreen `1920×1080`, splash `300×169`.
- SVG tiling hints for background/panel/tooltip/button/lineEdit/toolbar are
  recorded in `tilingHints`.

## 3. Typography (`typography.json`)

- Fonts are **not bundled**. UI/display family stack: `Noto Sans`, `Ubuntu`,
  `DejaVu Sans`, `sans-serif`. Monospace: `DejaVu Sans Mono`,
  `Noto Sans Mono`, `monospace`. Noto Sans is available on the target system.
- Sizes: caption 8pt, small 9pt, body 10pt, label 10pt/500, title 11pt/600,
  heading 12pt/600, display 24pt/400; explicit line heights.
- Role mapping: window title `textOnHeader` (inactive:
  `textOnHeaderSecondary`), menu/body `textPrimary`, tooltip `small`/
  `textOnDark`, panel/clock `panelText`, splash tagline/footer header colours.
- KDE font keys are recorded under `kdeKeys`; the installer does not override
  the user's font settings in Phase 2 (theme inherits system Noto Sans).

## 4. Interaction states (`states.json`)

States: normal, hover, pressed, focus, disabled, checked, selected,
highlighted, activeWindow, inactiveWindow, positive, negative, neutral,
invalid. Key rules:

- Hover uses a neutral alternate surface (`ViewHover` = `baseAlternate`,
  `ButtonHover` = `windowAlternate`) with `borderStrong`; orange `accent` /
  `accentHover` is reserved for focus rings, selection, active task/tab edge
  indicators and checked controls, not whole hover boxes. Pressed uses
  `accentActive`/`selection`; focus ring is 2 px `focusRing` with 1 px offset
  and must always be visible.
- Disabled opacity 0.5; selected/highlighted backgrounds use `selection` /
  `selectionHover` with white selection text.
- Active window titlebar uses `header`/`textOnHeader` with `accent` border;
  inactive uses `headerInactive`/`textOnHeaderSecondary`.
- Motion tokens: 100 / 180 / 300 ms, `cubic-bezier(0.25, 0.1, 0.25, 1)`.
- Accessibility: minimum text contrast 4.5:1, non-text 3.0:1, visible focus,
  minimum target 24, do not rely on colour alone.

## 5. SVG prototypes (`design/svg/`)

- `titlebar-light.svg`, `titlebar-dark.svg`: active/inactive titlebar and
  circular button geometry/colour prototypes (design reference only; the live
  window decoration remains the installed Material Decoration in Phase 2 and
  is not replaced until Phase 3).
- `components-light.svg`, `components-dark.svg`: buttons across states,
  inputs (normal/focused), checkbox/radio/switch, selected/normal rows,
  tooltip, status colours, and typography samples with contrast values.

These are design/verification prototypes (source SVG, MIT), not installed
runtime files.

## 6. Single source of truth workflow

```text
edit design/tokens/*.json
  → ./scripts/build.sh
  → review docs/contrast-report.md and generated artifacts
  → ./scripts/validate.sh
```

Generators must not hard-code colours that contradict tokens; any new visual
value belongs in tokens first and must be reflected in the relevant ADR and
regenerated artifacts.
