# ADR 0005 — Wallpapers, splash, icons, cursors and fonts policy

- Status: Accepted
- Date: 2026-12-17
- Context: The specification requires original Ambiance-style splash and
  wallpaper assets, no unlicensed logos, and prefer existing compatible icon
  and cursor sets if licensing/availability allow. Phase 0 found available
  Yaru icon/cursor themes, Noto Sans/Ubuntu fonts, and that old UnityAmbiance
  artwork licences are unverified. No Inkscape/rsvg-convert is installed.

## Decision

### Wallpapers and splash (original, generated)

- `scripts/generate-assets.py` uses Pillow (PIL) to draw original procedural
  artwork from the shared palette: aubergine-to-graphite gradients, orange
  halo/arc geometry, orange beams and subtle dot texture. No logos, no
  third-party images.
- Wallpaper packages `wallpapers/UnityAmbiance` and
  `wallpapers/UnityAmbiance-Dark` provide PNGs at 1920×1080, 2560×1440 and
  3840×2160 with `metadata.json` (`KPackageStructure: Plasma/Wallpaper`).
- Splash assets live in `splash/UnityAmbiance*`: `Splash.qml` (original QML),
  `images/logo.svg`, `images/busywidget.svg`, background PNGs for the three
  sizes, and preview images. Global Themes embed copies under
  `contents/splash/` and `contents/previews/`.
- Previews: `preview.png` and `lockscreen.png` (600×337),
  `fullscreenpreview.jpg` (1920×1080) and `splash.png` (300×169) are generated
  mockups clearly labelled as previews, not screenshots of a live desktop.

### Icons and cursors

- No icon or cursor files are bundled in Phase 2.
- Global Theme defaults request `Yaru` (Light) / `Yaru-dark` (Dark) icons and
  `Yaru` cursor, which are available on the target PikaOS 4 system; the
  installer checks presence and keeps the user's current theme when missing.
- If Yaru is absent, KDE's current or Breeze fallback remains active; this is
  documented in `docs/compatibility.md`.

### Fonts

- No fonts are bundled. Typography tokens use `Noto Sans` (installed),
  `Ubuntu`, `DejaVu Sans`, `sans-serif` fallback; monospace uses
  `DejaVu Sans Mono`, `Noto Sans Mono`, `monospace`. Qt/Plasma applies its own
  scaling for 125/150/200% and fractional scaling; assets are rasterised at
  logical resolution and scale via Plasma.

### Licence

- All generated artwork and QML are project-owned MIT.
- No old UnityAmbiance or Breeze artwork is reused.

## Consequences

- Assets are reproducible from tokens with Python 3 + Pillow + gzip.
- Visual appearance of the generated wallpapers/splash is deterministic and
  can be rebuilt; actual rendering of splash QML on the live session remains
  a manual verification step.
