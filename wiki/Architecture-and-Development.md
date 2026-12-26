# Architecture, Development, Testing & Credits

## Architecture Overview

Unity Ambiance is a **token-driven desktop suite**: all colour schemes, Plasma 6 Styles (224 SVGZ files across 4 editions), Kvantum themes, GTK3/GTK4 CSS overlays, `FollowsColorScheme` icons, Aurorae themes, wallpapers, splash screens, and Global Themes are generated reproducibly from `design/tokens/*.json`.

```text
design/tokens/*.json
  ├── scripts/contrast-check.py         ──► docs/contrast-report.md (36 pairs, 0 failures)
  ├── scripts/generate-color-schemes.py ──► colors/UnityAmbiance{,-Dark,-Cream}.colors
  ├── scripts/generate-plasma-styles.py ──► plasma/UnityAmbiance6{,-Classic}{,-Dark}/
  ├── scripts/generate-kvantum-themes.py──► kvantum/UnityAmbiance{,-Dark,-ClassicLight,-Cream}/
  ├── scripts/generate-gtk-themes.py    ──► gtk/themes/UnityAmbiance{,-Dark,-ClassicLight,-Cream}/
  ├── scripts/generate-icon-themes.py   ──► icons/UnityAmbiance{,-Dark}/ + aurorae/
  ├── scripts/generate-assets.py        ──► wallpapers/, splash/
  ├── scripts/generate-look-and-feel.py ──► look-and-feel/org.ambiance.unity*.desktop/
  └── VERSION + scripts/version-check.py──► install-manifest v2, ABI/C++ drift & --upgrade

window-decoration/material-decoration/ (CMake + Qt6 / KDecoration3)
  ├── BUILD_GLOBALMENU=ON (Plasma 6.0+, ECM + Qt6 only) ──► libunityglobalmenuplugin.so
  └── BUILD_DECORATION=ON (Plasma 6.3+, KDecoration3)   ──► org.ambiance.unity[.neutral].decoration.so
                                                            + unityambiancedecoration_kcm.so
```

---

## Development & Build Commands

```bash
# Regenerate all theme assets from design/tokens/
./scripts/build.sh

# Build & run CTest on KDecoration3 LIM decorations + Unity Global Menu (Plasma 6.3+)
./scripts/build-decoration.sh

# Build ONLY standalone Unity Global Menu Qt6 QML plugin (Plasma 6.0+, no KDecoration3)
./scripts/build-decoration.sh --globalmenu-only

# Run full static & package validation (10,500+ checks, read-only)
./scripts/validate.sh

# Run all 12 automated test suites (static, sandbox, CTest, packaging, configurator, browsers, versioning)
./tests/run-all.sh
```

### Automated Test Suites (`./tests/run-all.sh`)
1. `scripts/validate.sh` — syntax (`bash -n`, `py_compile`), WCAG contrast, 224 SVGZ contract, `kpackagetool6 --show`, safety guards
2. `scripts/compatibility-check.sh` — read-only environment & Plasma version check
3. `tests/plasma/test-plasma-theme.py` — dark-shell Plasma Style & SVGZ checks (including Classic 3D `hint-stretch-borders`)
4. `tests/kvantum/test-kvantum.py` — 4-variant Kvantum contrast, menu proportions, hidden unchecked outlines & GPL attribution
5. `tests/appmenu/test-gtk-lim.sh` — GTK3/GTK4 CSS & Wayland/X11 `GTK_MODULES` tests
6. `tests/test-kpackages.sh` — isolated `kpackagetool6` install tests
7. `tests/test-install-sandbox.sh` — 206-assertion isolated HOME install/apply/layout/restore/uninstall lifecycle
8. `tests/decoration/test-decoration.sh` — CMake build + CTest (21 suites: `GlobalMenuModelTest`, `UnityVariantsAndMenuTest`, etc.)
9. `tests/integration/test-setup-and-packaging.sh` — `setup.sh` flags & Debian `.deb` archive checks
10. `tests/test-configurator.py` — Visual Configurator API, 18 presets, 10 EU locales, CLI builder & security token checks
11. `tests/test-browser-integration.py` — Firefox/Chromium/Vivaldi integration, GTK3/GTK4 menu & symbolic icon checks, top-bar button sync
12. `tests/test-versioning.py` — SemVer, C++ source hash, Plasma/Qt ABI drift, GitHub payload parsing, `schemaVersion: 2` upgrade migrations

---

## Ground Rules for Contributors
- Edit `design/tokens/*.json` and run `./scripts/build.sh` instead of hand-editing generated artifacts.
- Never invoke `sudo`/`doas` inside `scripts/*.sh` (only root `setup.sh` may elevate for OS packages / system Qt6 `.so` copy).
- Use `detect_qdbus()` instead of hard-coding `qdbus6`, and never spawn `plasmashell --version` offscreen.
- Never modify legacy `~/.local/share/plasma/desktoptheme/UnityAmbiance`, system `KvAmbiance`, or system `materialdecoration.so`.

---

## Third-Party Credits & Licensing

Full copyright and attribution details are maintained in [`THIRD_PARTY.md`](https://github.com/sexol123/unity-ambiance-kde-plasma6/blob/main/THIRD_PARTY.md) and [`LICENSE`](https://github.com/sexol123/unity-ambiance-kde-plasma6/blob/main/LICENSE):

- **Original project code, design tokens, procedural SVGs, Plasma Styles, Global Themes, plasmoids, Visual Configurator, wallpapers, splash, and docs:** **MIT License**.
- **`window-decoration/material-decoration/` (GPL-2.0-or-later):** Forked from [guiodic/material-decoration](https://github.com/guiodic/material-decoration) — **Guido Iodice (`guiodic`)**, **Vlad Zahorodnii (`zzag`)**, **Chris Holland (`Zren`)**, **nicman23**, **Zain Ahmad**, **Kai Uwe Broulik**, **Chinmoy Ranjan Pradhan**, **Hugo Pereira Da Costa**, **Martin Gräßlin**, and **KDE Developers**.
- **`window-decoration/material-decoration/src/libdbusmenuqt/` (LGPL-2.0-or-later):** Copyright **Canonical Ltd.** (contributor: **Aurélien Gâteau**).
- **`kvantum/` (GPL-3.0-or-later):** Adapted from `KvAmbiance` in [tsujan/Kvantum](https://github.com/tsujan/Kvantum) by **Pedram Pourang (Tsu Jan)** (`kvantum/NOTICE.md`).
- **Optional external integrations (not bundled):** [appmenu-gtk-module-wayland](https://github.com/guiodic/appmenu-gtk-module-wayland) (**Guido Iodice**, based on `vala-panel-appmenu` / **Konstantin Pugin (`rilian-la-te`)** & **Canonical Ltd.**), [Application Title Bar](https://store.kde.org/p/2135509) (**antroids**), [Window Buttons Applet](https://store.kde.org/p/2151931) (**Michail Vourlakos** / Plasma 6 forks), **Yaru**, **Humanity**, and **Ubuntu Font** (**Canonical Ltd. / Ubuntu Community / Dalton Maag**).
- **Visual inspiration & structural contract:** Inspired by **Ubuntu Unity 7 & Ambiance** (**Canonical Ltd. / Ubuntu Design Team**); Plasma 6 SVGZ structure follows the **KDE Breeze 6** contract (**KDE Visual Design Group**, no Breeze artwork copied).
