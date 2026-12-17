# Project Phase Changelog

The canonical user-facing changelog is `../CHANGELOG.md`. This file records
phase-level notes referenced by `docs/implementation-status.md`.

## Phase 0 — 2026-12-16 — Read-only audit

- Inspected system, packages, session, current KDE/Kvantum/GTK configs, legacy
  `UnityAmbiance` theme, system Breeze 6.7.4 contract and KvAmbiance.
- Inspected upstream Material Decoration (`4670e7a`) and AppMenu GTK module
  Wayland (`1e7a12e`).
- Wrote `environment.md`, `audit.md`, `migration-map.md`,
  `implementation-status.md`. No installs or config writes.

## Phase 1 — 2026-12-17 — Design system and decisions

- Created `design/tokens/colors.json`, `dimensions.json`, `typography.json`,
  `states.json`.
- Implemented `scripts/contrast-check.py`; report in `contrast-report.md`
  (36 pairs, 0 failures).
- Added SVG prototypes in `design/svg/` for light/dark titlebars and component
  states.
- Recorded ADRs 0001–0010 under `docs/adrs/` covering naming, contrast,
  Plasma contract strategy, Kvantum licencing, assets, installer/backup,
  layouts, Phase 3 decoration fork and Phase 3 AppMenu.

## Phase 2 — 2026-12-17 — Theme without LIM

- Generated KDE colour schemes, Plasma 6 Styles, Kvantum themes, wallpapers,
  splash assets, previews and Global Themes from tokens.
- Added layout templates (Unity Classic, Ambiance Modern) and user-local
  installer/apply/backup/restore/uninstall/validation tooling.
- Created isolated sandbox lifecycle tests and package installation tests.
- Live visual application/verification not performed during Phase 2 coding;
  Phase 3 remains Not Started.

## Phase 2 live visual fix pass — 2026-12-17

- Owner applied Dark live on PikaOS 4 / Plasma 6.7.4 Wayland and reported dark
  black popups/seams, orange task/hover boxes and light Kvantum widgets.
- Root causes fixed in `scripts/generate-plasma-styles.py`: missing fill
  attribute on classed primitives; per-tile stroked/rounded frames replaced by
  seamless 9-slice tiles with outer-edge-only borders; dark hover palette
  neutralized; task focus/hover/tab/scrollbar/action-button orange boxes
  replaced by subtle surfaces and thin active-indicator stripes; margin hint
  dimensions corrected.
- Root cause fixed in `scripts/apply-theme.sh`, `scripts/lib.sh`,
  `scripts/uninstall.sh` and sandbox tests: Kvantum config path is now
  `$XDG_CONFIG_HOME/Kvantum/kvantum.kvconfig` (capital K) as read by Kvantum.
- Added validation regressions for effective SVG fills, hover palette classes,
  task state strokes/indicator stripes and Kvantum path case. Automated checks
  pass. The fixed tree was re-installed and applied Dark live at 01:28 local;
  all 12 installed targets hash-match the build and a 07:50 screenshot
  spot-check showed the Dark wallpaper, solid dark top panel and dark Material
  titlebar without the orange outline. The full live checklist and live
  Kvantum rendering remain pending (`kdeglobals [KDE] widgetStyle` was
  rewritten to `Breeze` after apply), so the theme is not marked Verified.
  See `implementation-status.md` and `testing.md`.
