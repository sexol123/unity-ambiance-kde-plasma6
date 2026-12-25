# Testing — Unity Ambiance for KDE Plasma 6

This document records all automated test suites, what has been verified, and
the manual live acceptance checklist. Automated tests never modify the live user
desktop, legacy `~/.local/share/plasma/desktoptheme/UnityAmbiance`, system
`KvAmbiance`, system `materialdecoration.so`, or `/usr`.

## 1. Test commands

```bash
# Run all 12 automated test suites in sequence
./tests/run-all.sh

# Static & contract validation (read-only)
./scripts/validate.sh
./scripts/validate.sh --quick          # fast check used by install.sh
./scripts/validate.sh --no-packages    # skip kpackagetool6

# Component & integration suites
python3 ./tests/plasma/test-plasma-theme.py
python3 ./tests/kvantum/test-kvantum.py
./tests/appmenu/test-gtk-lim.sh
./tests/decoration/test-decoration.sh
./tests/integration/test-setup-and-packaging.sh
python3 ./tests/test-configurator.py
python3 ./tests/test-browser-integration.py
python3 ./tests/test-versioning.py

# Standalone Unity Global Menu build check (Plasma 6.0+ compatibility, no KDecoration3)
./scripts/build-decoration.sh --globalmenu-only

# Isolated sandbox lifecycle test (temp HOME, stubbed Plasma helpers)
./tests/test-install-sandbox.sh

# kpackagetool6 package install test into isolated XDG dirs
./tests/test-kpackages.sh

# Read-only environment & compatibility report
./scripts/compatibility-check.sh

# Regenerate all theme artifacts from design/tokens/
./scripts/build.sh
```

## 2. Automated suites in `tests/run-all.sh` (12 suites)

1. **Static & contract validation (`scripts/validate.sh`):**
   - `bash -n` on `setup.sh`, `configurator/askpass.sh`, and all `scripts/*.sh`;
   - `python3 -m py_compile` on `unity-ambiance-configurator`, `configurator/*.py`, and all `scripts/*.py`;
   - `scripts/contrast-check.py` (36 configured pairs, must report 0 failures);
   - `scripts/validate-project.py` (tokens, `.colors`, all 4 Plasma Styles / 224 SVGZ files, Kvantum, 4 Global Themes, wallpapers/splash/previews, Aurorae, GTK3/GTK4 CSS, icons, plasmoids, layouts, script safety rules — no `sudo`/`doas` inside `scripts/*.sh`, no `plasma-apply-lookandfeel` in install/apply, uppercase `Kvantum/kvantum.kvconfig`);
   - XML/JSON well-formedness across SVGs, QML dirs, Kvantum, and metadata;
   - `kpackagetool6 --show` across Plasma Styles, Global Themes, Plasmoids, and Layout Templates;
   - Reference hash integrity (`tests/fixtures/reference-hashes.json`, automatically skipped on hosts without legacy/system references unless `--strict-refs`).
2. **Compatibility check (`scripts/compatibility-check.sh`):** Read-only check of OS/distro, Plasma version (`libPlasma.so.6.*`), Qt/KF6, `qdbus6`/`qdbus-qt6`/`qdbus`, Kvantum, Yaru/Humanity icons, Ubuntu font, layout applets, and legacy safety.
3. **Plasma Style tests (`tests/plasma/test-plasma-theme.py`):** Verifies dark-shell `plasma/*/colors`, compact task expander pips, `plasmoidheading`, `timer`/`plot-background`, and panel colours across editions.
4. **Kvantum theme tests (`tests/kvantum/test-kvantum.py`):** Verifies SVG border/contrast fixes, ≥ 4.5:1 text contrast, paired `UnityAmbianceDark`, and GPL attribution.
5. **GTK / AppMenu LIM tests (`tests/appmenu/test-gtk-lim.sh`):** Verifies `gtk-lim.py` configure/unconfigure, GTK3/GTK4 CSS imports, and session-aware `unity-ambiance.sh` `GTK_MODULES` conflict filtering (11 assertions).
6. **Isolated `kpackagetool6` install tests (`tests/test-kpackages.sh`):** Installs Plasma packages into isolated XDG directories and validates `--show`.
7. **Isolated sandbox lifecycle tests (`tests/test-install-sandbox.sh`):** Runs full `install.sh` → `apply-theme.sh` → `apply-layout.sh` → `restore.sh` → `uninstall.sh` → `backup.sh` flows in a temp `HOME` with stubbed Plasma helpers and `qdbus6`, covering `--apply light|dark`, `--lim`, `--menu-mode unity-lim`, `--no-button-accent`, GTK3/GTK4 CSS, Aurorae, Workspace Switcher, Global Menu, uppercase `Kvantum/kvantum.kvconfig`, and legacy sentinel preservation.
8. **Decoration & Global Menu build + CTest (`tests/decoration/test-decoration.sh`):** Builds `window-decoration/material-decoration` (`Unity Ambiance`, `Unity Ambiance Neutral`, `unityambiancedecoration_kcm`, and `libunityglobalmenuplugin.so`) and runs CTest (`GlobalMenuModelTest`, `UnityVariantsAndMenuTest`, button/menu/titlebar unit tests; `tabletreply` skips offscreen).
9. **Setup & Debian packaging tests (`tests/integration/test-setup-and-packaging.sh`):** Tests `setup.sh` flags (`--help`, `--print-deps`, `--lim`, `--install-humanity-icons`, Plasma version detection, distro mappings) and `packaging/debian/build-deb.sh` `.deb` archive contents (39 assertions).
10. **Visual Configurator tests (`tests/test-configurator.py`):** Validates `configurator/state.py` preset definitions, CLI arg generation, Plasma `< 6.3` fallback, `detect_qdbus()`, 10-locale `i18n.js` completeness, localized terminal banner, HTTP API endpoints (`/api/state`, `/api/presets`, `/api/preview-command`, `/api/backups`, `/api/doctor`, static assets), and `.desktop.in` validity.
11. **Browser integration tests (`tests/test-browser-integration.py`):** Validates Firefox (`ssd`, `csd-hide-max`, `restore`), Chromium/Chrome/Brave/Edge/Vivaldi/Opera (`ssd`, `restore`), `UnityBreeze*` GTK CSS integration, and tray icon padding/monochrome generators (125 assertions).
12. **Versioning, migrations & update check tests (`tests/test-versioning.py`):** Validates single-source `VERSION`, SemVer comparison, Plasma ABI/decoration hash drift detection, `--upgrade` migrations, and `metadata.json` parity (28 assertions).

## 3. Actual test results (2026-12-18, Release `1.1.0`)

| Check | Result |
|---|---|
| `./scripts/validate.sh --quick` | PASS — 3420 checks PASS, 0 contrast failures, `bash -n` / `py_compile` / XML / JSON clean |
| `./scripts/compatibility-check.sh` | PASS — KDE Plasma 6.7.4 detected via `libPlasma.so.6.*`, 0 warnings, 0 critical failures |
| `./scripts/build-decoration.sh --globalmenu-only` | PASS — standalone `libunityglobalmenuplugin.so` builds with only `ECM` + `Qt6` (Plasma 6.0+ compatible) |
| `./scripts/build-decoration.sh --skip-tests` | PASS — full staging of `org.ambiance.unity.decoration.so`, `org.ambiance.unity.neutral.decoration.so`, `unityambiancedecoration_kcm.so`, `libunityglobalmenuplugin.so` |
| `tests/appmenu/test-gtk-lim.sh` | PASS — 11 assertions |
| `tests/integration/test-setup-and-packaging.sh` | PASS — 39 assertions |
| `python3 tests/test-configurator.py` | PASS — 83 assertions |
| `desktop-file-validate configurator/unity-ambiance-configurator.desktop.in` | PASS |
| Live multi-scale / multi-monitor acceptance | In progress — Dark & `unity-lim` Global Menu verified live on Plasma 6.7.4 Wayland QHD; full Light/scaling/multi-monitor checklist below remains open |

## 4. Manual live acceptance checklist (to be performed with backups)

Before running: `./scripts/compatibility-check.sh`; confirm `kde-backups/` is
writable; run `./scripts/validate.sh`.

1. **Light & Dark variants:** test both via `./unity-ambiance-configurator` and
   `./setup.sh --apply light|dark --lim`, verifying colours, Plasma Styles
   (Modern Flat & Classic Backlit), Kvantum Qt apps, GTK3 & GTK4/libadwaita apps,
   icons, cursor, wallpaper, and splash.
2. **Global Menu & LIM modes:** verify `--menu-mode both`, `--menu-mode unity-lim`
   (titlebar LIM on normal windows; top-panel `org.ambiance.unity.globalmenu` on
   maximized/fullscreen windows), `global`, `lim`, and `none`.
3. **Window decorations:** verify `Unity Ambiance` (accented Close) and
   `Unity Ambiance Neutral` (neutral Close), Classic Matte vs Modern Flat buttons,
   and top-panel drag clamp.
4. **Scaling & displays:** test 100/125/150/200% scaling, 1920×1080 / 2560×1440 /
   3840×2160 resolutions, multi-monitor setups, long titles, large menus,
   tooltips/OSD/notifications, and 2×2 Expo workspaces.
5. **Rollback & uninstall:** verify `./setup.sh --restore <backup-dir>` and
   `./setup.sh --uninstall` cleanly restore pre-install configs while leaving
   legacy `UnityAmbiance`, system files, and `kde-backups/` untouched.
