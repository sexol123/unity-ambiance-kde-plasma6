# ADR 0003 — Plasma Style contract strategy and original SVG generation

- Status: Accepted
- Date: 2026-12-17
- Context: Phase 0 found the legacy `UnityAmbiance` Plasma Style targets an
  old Plasma 5 partial contract (38 widget SVGs, mostly hard-coded colours,
  no `metadata.json`, missing KDE 6 `solid/`/`translucent/`/weather widgets and
  310 element IDs present in installed Breeze 6.7.4). The old theme's licence
  is unverified (`GPL` without version) and its artwork must not be copied.
  Recoloring Breeze artwork or shipping Breeze-derived SVGs would violate the
  requirement for an original Ambiance Plasma Style.

## Decision

1. Use the installed Breeze 6.7.4 Plasma Style only as a **structural contract
   reference**. Extract file names, view boxes and semantic element IDs into
   `scripts/plasma-contract.json` (56 files: 43 widgets, `dialogs/background`,
   4 opaque, 4 solid, 4 translucent, weather). No Breeze SVG artwork, paths,
   gradients or code are copied.
2. Author `scripts/generate-plasma-styles.py` to draw original SVG elements
  procedurally from `design/tokens/colors.json` and geometry/state rules for
  56 files per variant:
   - `plasma/UnityAmbiance6` (Light)
   - `plasma/UnityAmbiance6-Dark` (Dark)
3. Every SVG includes the complete `current-color-scheme` CSS class palette
   (all required KDE colour scheme classes) plus contract-required element IDs
   (`frame`, backgrounds, focus rings, states, margins hints, etc.).
4. Package each style with KF6 `metadata.json`
   (`KPackageStructure: Plasma/Theme`, `X-Plasma-API: 5.0`), `plasmarc`
   (`[Theme] name=default`) and `colors` (copy of the matching colour scheme
   without comments).
5. Deliberate visual choice: panels and tooltips are hard-coded graphite/dark
   in both variants, matching Ambiance's dark-panel identity even in Light.
   Surfaces that should follow the active scheme use colour-scheme classes.
   This is documented in `docs/components.md` and `docs/compatibility.md`.
6. Gzip SVGZ files are written deterministically (`mtime=0`).

## Validation

`scripts/validate-project.py` checks for each of the 112 SVGZ files:
gzip/XML parse, unique element IDs, completeness against every contract ID,
presence of `current-color-scheme`, no Breeze references, and no system paths.
`kpackagetool6 --type Plasma/Theme --show` and sandbox `--install` pass.

## Consequences

- The new styles are independent of Breeze artwork and old UnityAmbiance
  artwork and can be regenerated solely from tokens.
- Visual fidelity is intentional Ambiance reinterpretation, not a pixel copy
  of old UnityAmbiance; live visual inspection or adjustments remain manual
  acceptance work.
- If a future Plasma release changes required element IDs, extend
  `plasma-contract.json` and the generator, then rerun validation.
