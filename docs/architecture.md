# Architecture — Unity Ambiance for KDE Plasma 6

## 1. Overview

Unity Ambiance for KDE Plasma 6 is a **data-and-generator based desktop suite**
for **KDE Plasma 6** (**Plasma 6.0+** core & Unity Global Menu; **Plasma 6.3+**
for the C++ KDecoration3 LIM window decoration). Rather than maintaining dozens
of hand-edited theme files that drift apart, the project keeps one shared
design-token set and reproducible generators that produce every installable
package, complemented by Plasma 6 plasmoids, C++/Qt6 plugins, a cross-distro
setup wrapper (`setup.sh`), and a zero-dependency Visual Configurator
(`unity-ambiance-configurator`).

```text
design/tokens/*.json
        │
        ├── scripts/contrast-check.py ───────────────► docs/contrast-report.md
        ├── scripts/generate-color-schemes.py ──────► colors/UnityAmbiance*.colors
        ├── scripts/generate-plasma-styles.py ──────► plasma/UnityAmbiance6{,-Classic}{,-Dark}/
        │        (uses scripts/plasma-contract.json as structure contract)
        ├── scripts/generate-kvantum-themes.py ─────► kvantum/UnityAmbiance{,-Dark}/
        │        (reads system /usr/share/Kvantum/KvAmbiance as GPL-3.0+ base)
        ├── scripts/generate-gtk-themes.py ─────────► gtk/themes/UnityAmbiance{,-Dark}/
        ├── scripts/generate-icon-themes.py ────────► icons/UnityAmbiance{,-Dark}/
        ├── scripts/generate-assets.py ─────────────► wallpapers/, splash/
        └── scripts/generate-look-and-feel.py ──────► look-and-feel/org.ambiance.unity*.desktop/
                 (bundles colour scheme, splash, previews, wallpapers, layout script)

window-decoration/material-decoration/ (CMake + Qt6 / KDecoration3)
        ├── BUILD_GLOBALMENU=ON (Plasma 6.0+, ECM + Qt6 only) ──► libunityglobalmenuplugin.so
        └── BUILD_DECORATION=ON (Plasma 6.3+, KDecoration3)   ──► org.ambiance.unity[.neutral].decoration.so
                                                                  + unityambiancedecoration_kcm.so
```

`scripts/build.sh` runs the theme asset pipeline in order.
`scripts/build-decoration.sh` builds and stages the Qt6 Global Menu plugin and
(on Plasma 6.3+) the KDecoration3 LIM window decorations (`--globalmenu-only`
builds only the standalone QML plugin for Plasma 6.0–6.2). `scripts/validate.sh`
checks syntax, contrast, package structure, SVGZ contracts, package metadata
(`kpackagetool6`), and reference-file integrity without modifying the desktop.

## 2. Runtime components and install locations

| Component | Installed path (user) | Selected by / Notes |
|---|---|---|
| Colour schemes | `~/.local/share/color-schemes/UnityAmbiance*.colors` | `kdeglobals [General] ColorScheme` |
| Plasma 6 Styles | `~/.local/share/plasma/desktoptheme/UnityAmbiance6*` | `plasmarc [Theme] name` (Modern Flat & Classic Backlit, Light & Dark) |
| Kvantum themes | `~/.config/Kvantum/UnityAmbiance*` | `~/.config/Kvantum/kvantum.kvconfig [General] theme` & `widgetStyle=kvantum[-dark]` |
| Global Themes | `~/.local/share/plasma/look-and-feel/org.ambiance.unity*.desktop` | `kdeglobals [KDE] LookAndFeelPackage`, splash via `ksplashrc` |
| Layout templates | `~/.local/share/plasma/layout-templates/org.ambiance.*` | Explicit `scripts/apply-layout.sh` |
| Plasmoids | `~/.local/share/plasma/plasmoids/org.ambiance.unity.{workspaceswitcher,globalmenu}` | Unity 2×2 Expo switcher & Unity Global Menu (`always`/`maximized`/`hover`) |
| Aurorae button themes | `~/.local/share/aurorae/themes/UnityAmbiance*` | Top-panel `Application Title Bar` (`configs/application-title-bar.cfg`) & Plasma 6.0–6.2 fallback |
| Icon wrapper themes | `~/.local/share/icons/UnityAmbiance{,-Dark}` | `FollowsColorScheme=true` wrappers inheriting Yaru/Breeze + MIT Unity BFB icon |
| GTK3 & GTK4 CSS | `~/.local/share/unity-ambiance/gtk/` + `~/.config/gtk-{3.0,4.0}/gtk.css` | Token-derived CSS + `neutral-buttons.css`; optional Flatpak override (`--flatpak-gtk`) |
| Wallpapers & Splash | `~/.local/share/wallpapers/UnityAmbiance*` + Global Theme `contents/splash` | `plasmarc [Wallpaper] Image`, `ksplashrc [KSplash] Theme` |
| Visual Configurator launcher | `~/.local/share/applications/unity-ambiance-configurator.desktop` | Zero-dependency localhost web GUI (`./unity-ambiance-configurator`) |
| Qt6 QML / KWin plugins (`--lim` / `--globalmenu-only`) | `~/.local/lib/qt6/{plugins,qml}/` (+ system Qt6 plugin/QML dirs via `setup.sh` when `kwin_wayland` uses `cap_sys_nice`) | `org.ambiance.unity[.neutral].decoration.so`, `unityambiancedecoration_kcm.so`, `libunityglobalmenuplugin.so` |
| Session environment | `~/.config/plasma-workspace/env/unity-ambiance.sh` & `~/.config/environment.d/90-unity-ambiance.conf` | Session-aware `GTK_MODULES` (Wayland vs X11), `UBUNTU_MENUPROXY`, `QML_IMPORT_PATH` |
| Install state | `~/.local/share/unity-ambiance/install-manifest.json` | Used by `scripts/uninstall.sh` for exact cleanup |

All core scripts under `scripts/` are strictly **user-local** (no `sudo`, no
`/usr` writes). Only root `setup.sh` invokes `sudo` when explicitly asked for OS
packages (`--install-deps`, `--install-humanity-icons`) or when copying compiled
`.so` plugins into system Qt6 directories for Wayland `cap_sys_nice`. The legacy
`~/.local/share/plasma/desktoptheme/UnityAmbiance` and system
`/usr/share/Kvantum/KvAmbiance` / `materialdecoration.so` are never modified.

## 3. Design boundaries

- **Design tokens** (`design/tokens/`) are the single source of truth for
  colours, geometry, typography, and interaction states.
- **Plasma Styles** are original procedural SVG implementations against the
  Plasma 6 56-file contract (`scripts/plasma-contract.json`, extracted from
  Breeze purely as structural metadata). No Breeze or legacy UnityAmbiance
  artwork is copied.
- **Kvantum** themes (`kvantum/`, GPL-3.0-or-later, attributed in
  `kvantum/NOTICE.md`) and the **Material Decoration fork**
  (`window-decoration/material-decoration/`, GPL-2.0-or-later) keep their
  upstream licences isolated; all original project code, tokens, SVGs,
  plasmoids, configurator, and assets are **MIT**.
- **Independent installation & explicit layout changes:** `install.sh` installs
  individual packages cleanly and never calls `plasma-apply-lookandfeel`. Panel
  layouts are replaced only when `--layout` is explicitly passed; live top-panel
  widget sync (`apply-theme.sh`) updates only matching Global Menu / Title Bar
  settings without tearing down user panels.
- **Cross-version & cross-session portability:**
  - `detect_qdbus()` (`scripts/lib.sh`, plasmoids, `configurator/state.py`)
    resolves `qdbus6` → `qdbus-qt6` → `qdbus`.
  - Plasma version detection inspects `libPlasma.so.6.*` / `libkdecorations3.so.6.*`
    (with package-manager fallback) without spawning `plasmashell --version`
    offscreen, avoiding `drkonqi` crashes.
  - `unity-ambiance.sh` configures Wayland vs X11 `GTK_MODULES` dynamically at
    session start.
  - `scripts/restart-plasma.sh` supports both systemd user units and non-systemd
    init systems (`kquitapp6` + `kstart` / `setsid`).

## 4. Installer & configurator lifecycle

```text
unity-ambiance-configurator (optional GUI, 10 EU locales, live preview, kdialog askpass)
        │
        ▼
setup.sh (distro/atomic/Plasma version detection, --install-deps, --gui, --doctor, --uninstall)
        │
        ├── [optional] scripts/build-decoration.sh [--globalmenu-only]
        ├── [optional] system Qt6 .so copy (only when kwin_wayland has cap_sys_nice)
        └── scripts/install.sh (user-local only, no sudo)
              ├── validate.sh --quick (unless --skip-validation)
              ├── create_backup(install, targets + state + config + appletsrc)
              ├── copy packages into ~/.local/share and ~/.config/Kvantum
              ├── write ~/.local/share/unity-ambiance/install-manifest.json
              ├── [if --apply light|dark] scripts/apply-theme.sh (own backup; theme + GTK + live top-bar sync)
              ├── [if --layout ...]       scripts/apply-layout.sh (own backup; PlasmaShell D-Bus script)
              └── [if --unity-workspaces] scripts/configure-workspaces.sh (2×2 KWin Grid View)
```

- `scripts/lib.sh` provides manifest-backed timestamped backups under
  `kde-backups/YYYY-MM-DD_HH-MM-SS/` (overridable via
  `UNITY_AMBIANCE_BACKUP_ROOT` for sandbox tests), `detect_qdbus()`, and
  crash-free Plasma version detection.
- `scripts/kde-config-merge.py` provides dependency-free KConfig/INI merge, get,
  set, and unset helpers.
- `scripts/restore.sh` restores exact paths recorded in a backup manifest.
- `scripts/uninstall.sh` reverts only project-owned files and config keys whose
  current values belong to this suite, preserving unrelated user data,
  `kde-backups/`, and any legacy `UnityAmbiance` theme.

## 5. Repository layout (actual)

```text
README.md, LICENSE, CHANGELOG.md, CONTRIBUTING.md
setup.sh                              Cross-distro CLI setup, interactive wizard, --doctor, --uninstall
unity-ambiance-configurator           Visual Configurator launcher (Python 3 stdlib localhost web app)
configurator/                         Visual Configurator backend (state.py, server.py, askpass.sh,
                                      unity-ambiance-configurator.desktop.in) & UI (index.html, style.css,
                                      i18n.js [10 EU locales], app.js)
design/tokens/                        {colors,dimensions,typography,states}.json
design/svg/                           {titlebar,components}-{light,dark}.svg
colors/                               UnityAmbiance.colors, UnityAmbiance-Dark.colors
plasma/                               UnityAmbiance6{,-Dark}/, UnityAmbiance6-Classic{,-Dark}/
kvantum/                              UnityAmbiance/, UnityAmbiance-Dark/, NOTICE.md
look-and-feel/                        org.ambiance.unity{,dark,classic,classicdark}.desktop/
wallpapers/                           UnityAmbiance{,-Dark}/
splash/                               UnityAmbiance{,-Dark}/
layouts/                              unity-classic/, ubuntu-modern/, ambiance-modern/
plasmoids/                            org.ambiance.unity.workspaceswitcher/, org.ambiance.unity.globalmenu/
aurorae/                              UnityAmbiance{,-Modern,-Neutral,-Modern-Neutral}/
configs/                              application-title-bar.cfg
icons/                                UnityAmbiance{,-Dark}/ (FollowsColorScheme wrappers + MIT BFB icon)
gtk/themes/                           UnityAmbiance{,-Dark}/{gtk-3.0,gtk-4.0,neutral-buttons}.css
window-decoration/material-decoration/ KDecoration3 LIM decorations (Unity Ambiance + Neutral) &
                                       decoupled Qt6 QML Global Menu plugin (src/globalmenu/)
packaging/                            debian/ (control.in, build-deb.sh), README.md
scripts/                              build.sh, build-decoration.sh, validate.sh, install.sh,
                                      apply-theme.sh, apply-layout.sh, apply-accent.py,
                                      configure-top-bar.py, configure-workspaces.sh, gtk-lim.py,
                                      backup.sh, restore.sh, uninstall.sh, restart-plasma.sh,
                                      compatibility-check.sh, lib.sh, plasma-contract.json,
                                      generate-*.py, contrast-check.py, validate-project.py,
                                      kde-config-merge.py
tests/                                run-all.sh (10 suites), test-install-sandbox.sh,
                                      test-kpackages.sh, test-configurator.py,
                                      plasma/, kvantum/, appmenu/, decoration/, integration/, fixtures/
docs/                                 installation, compatibility, architecture, design-system,
                                      components, testing, troubleshooting, contrast-report,
                                      implementation-status, changelog, audit, environment,
                                      migration-map, adrs/
```

## 6. Build requirements and reproducibility

- **Core theme & Visual Configurator:** Bash, Python 3 (stdlib; Pillow only for
  regenerating raster assets via `scripts/build.sh`), `gzip`. No Node.js, Rust,
  or network access needed.
- **Standalone Unity Global Menu (`--globalmenu-only`, Plasma 6.0+):** CMake,
  C++20 compiler, `extra-cmake-modules`, `Qt6` (`Core`, `DBus`, `Gui`,
  `Widgets`, `Qml`, `Quick`). Does **not** require `KDecoration3` or `KF6`.
- **Full LIM Window Decorations (`--lim`, Plasma 6.3+):** Above plus
  `KDecoration3`, `KF6` (`Config`, `ConfigWidgets`, `CoreAddons`, `GuiAddons`,
  `I18n`, `IconThemes`, `WindowSystem`, `WidgetsAddons`, `KCMUtils`), and
  `PlasmaWaylandProtocols` / `Wayland`.
- **Reproducibility:** SVGZ gzip headers use `mtime=0`; raster assets are
  deterministically generated from tokens.
