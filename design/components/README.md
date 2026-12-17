# Component design notes

Token definitions live in `../tokens/`; original SVG prototypes live in
`../svg/` (`titlebar-light.svg`, `titlebar-dark.svg`,
`components-light.svg`, `components-dark.svg`). Runtime component
implementations and contract details are documented in `../../docs/components.md`.

Component summary:

- **Colour schemes** — KDE 6 `.colors` with all required groups/states.
- **Plasma Style** — 56-file Plasma 6.7 contract per variant, generated from
  tokens; dark panels in both variants by design.
- **Kvantum** — Light/Dark adapted from GPL-3.0+ KvAmbiance; user-local only.
- **Global Themes** — Light/Dark with defaults, splash, wallpaper, previews,
  layout script; do not auto-reset panels through our installer.
- **Splash/Wallpaper** — original procedural art from `generate-assets.py`.
- **Layouts** — Unity Classic (top panel + left dock) and Ambiance Modern
  (bottom panel), applied only with explicit `--layout`.

Shared control geometry, states and accessibility are defined in
`../tokens/dimensions.json`, `states.json`, `typography.json` and
`docs/design-system.md`.
