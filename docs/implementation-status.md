# Implementation Status — Unity Ambiance for KDE Plasma 6

Last updated: 2026-12-26 (Release `1.5.4` — Full Suite + Visual Configurator + KDE Breeze Base + Unity Session Indicator + Unity Global Menu)

Status values: `Not Started`, `In Progress`, `Blocked`, `Implemented`, `Tested`,
`Verified`. `Tested` means automated static, CTest, packaging, or isolated
sandbox tests ran and passed; `Verified` is reserved until full multi-scale /
multi-monitor live acceptance is completed.

## 1. Phase overview

| Phase | Scope | Status | Evidence / note |
|---|---|---|---|
| Phase 0 | Read-only baseline audit and documentation (`environment.md`, `audit.md`, `migration-map.md`, `implementation-status.md`) | Tested | Baseline audit completed 2026-12-16; preserved as historical reference. |
| Phase 1 | Design system, ADRs, tokens, SVG prototypes, contrast checks | Tested | `design/tokens/*.json`, `design/svg/*.svg`, `scripts/contrast-check.py`, `docs/contrast-report.md` (36 pairs, 0 failures), ADRs 0001–0010. |
| Phase 2 | Core theme suite: colour schemes, 4 dark-shell Plasma 6 Styles (Modern Flat & Classic Backlit), Kvantum, 4 Global Themes, wallpapers/splash/previews, FollowsColorScheme icons, Aurorae themes, layouts, installer/backup/restore/validate | Tested | `scripts/validate.sh` (3420+ checks PASS), `test-plasma-theme.py`, `test-kvantum.py`, `test-kpackages.sh`, `test-install-sandbox.sh`. |
| Phase 3 | KDecoration3 LIM decorations (`Unity Ambiance` + `Unity Ambiance Neutral`), Unity Global Menu (`org.ambiance.unity.globalmenu` + `libunityglobalmenuplugin.so`, `--menu-mode unity-lim`), full GTK3 & GTK4/libadwaita CSS + `--flatpak-gtk`, Wayland/X11 session-aware GTK3 AppMenu | Tested | Full CMake + `--globalmenu-only` builds pass; CTest (`GlobalMenuModelTest`, `UnityVariantsAndMenuTest`, etc.) pass; `test-gtk-lim.sh` (11 assertions) & `test-install-sandbox.sh` pass. |
| Phase 4 | Visual Configurator GUI (`unity-ambiance-configurator`, 20 presets, 10 EU locales, Version & Updates), cross-distro `setup.sh` (Debian/Ubuntu/PikaOS, Fedora, Arch, openSUSE, atomic OS, Plasma 6.0–6.8+ fallback, `qdbus-qt6`, `restart-plasma.sh`, `--install-humanity-icons`, `--install-yaru-icons`, `--check-update`, `--upgrade`, `--button-position`), Debian `.deb` packaging, unified `tests/run-all.sh` (12 suites) | Tested | All 12 automated suites pass (`validate.sh` 10,637+ checks, `test-install-sandbox.sh`, `test-configurator.py`, `test-browser-integration.py`, `test-versioning.py`). Live multi-scale (100–200%) & multi-monitor manual checklist in `docs/testing.md` remains optional manual verification. |

## 2. Component status table

| Component | Status | Verification | Actual state |
|---|---|---|---|
| Visual Configurator (`./unity-ambiance-configurator`) | Tested | `tests/test-configurator.py` + `desktop-file-validate` | Zero-dependency Python 3 stdlib localhost web app; 20 presets (Ambiance + Ubuntu 26.10 + Breeze), 10 European locales (`en, ru, uk, de, fr, es, it, pl, pt, nl`), live Normal/Maximized preview, Apps & Integrations tab, Version & Updates panel, streaming console, safe backup deletion, `kdialog` askpass, `.desktop` launcher. |
| Unity Global Menu (`org.ambiance.unity.globalmenu`) | Tested | CMake full + `--globalmenu-only`, `GlobalMenuModelTest`, live Plasma 6.7.4 check | Qt6 QML DBusMenu plugin (`libunityglobalmenuplugin.so`) + plasmoid supporting `always`, `maximized`, `hover`, `maximized-hover` (`--menu-mode unity-lim`), live panel widget sync, and standalone Plasma 6.0+ build. |
| KDecoration3 LIM Window Decorations (`--lim`, Plasma 6.3+) | Tested | Build + CTest + sandbox + live Plasma 6.7.4 Wayland | `org.ambiance.unity.decoration` (accented) & `org.ambiance.unity.neutral.decoration` (neutral) + KCM (Classic Matte / Modern Flat, `CloseButtonUsesAccent`, LIM rules) + top-panel drag clamp + Plasma 6.3–6.8+ compile guards. |
| Aurorae top-panel button themes | Tested | `validate-project.py` + sandbox | `UnityAmbiance`, `-Modern`, `-Neutral`, `-Modern-Neutral` + `configs/application-title-bar.cfg` preset (`scripts/configure-top-bar.py`); also provides Plasma 6.0–6.2 window decoration fallback. |
| Unity 2×2 Workspace Switcher (`org.ambiance.unity.workspaceswitcher`) | Tested | `validate-project.py` + live Plasma 6.7.4 | 48×48 backlit 2×2 Expo tile with full `configGeneral.qml` settings dialog and `configure-workspaces.sh` 2×2 KWin setup. |
| Color Schemes (Light / Dark) | Tested | `validate-project.py` + `contrast-check.py` | `colors/UnityAmbiance{,-Dark}.colors`; 36 WCAG contrast pairs, 0 failures; dynamic accent support via `apply-accent.py`. |
| Plasma 6 Styles (4 editions) | Tested | `validate-project.py` + `test-plasma-theme.py` + `kpackagetool6` | `UnityAmbiance6{,-Dark}` (Modern Flat) & `UnityAmbiance6-Classic{,-Dark}` (Classic Backlit); 56 SVGZ × 4 styles (224 SVGZ); dark-shell contrast, smooth gradient shadows, micro-pip grouped task expanders. |
| Kvantum Themes (Light / Dark) | Tested | `validate-project.py` + `test-kvantum.py` | `kvantum/UnityAmbiance` (paired Light + `UnityAmbianceDark`) & `kvantum/UnityAmbiance-Dark`; GPL-3.0+ attribution; uppercase `~/.config/Kvantum/kvantum.kvconfig`. |
| Global Themes / Wallpapers / Splash / Icons | Tested | `validate-project.py` + `kpackagetool6` | 4 Global Themes (with bundled `contents/colors`), 1080p/1440p/4K wallpapers, QML splash, `FollowsColorScheme=true` icon wrappers + MIT Unity BFB icon, optional `--install-humanity-icons`. |
| GTK3 & GTK4/libadwaita CSS + AppMenu | Tested | `validate-project.py` + `test-gtk-lim.sh` (11 assertions) | Dedicated `gtk-3.0.css`, `gtk-4.0.css`, `neutral-buttons.css` applied by default (opt-out `--no-gtk`), `--flatpak-gtk`, and Wayland/X11 session-aware `GTK_MODULES` in `unity-ambiance.sh`. |
| GTK4/Flatpak AppMenu | Blocked | Upstream limitation | No upstream GTK4 DBusMenu module exists; documented limitation only (GTK4/libadwaita visual CSS works normally). |
| Cross-distro setup, compatibility & Debian packaging | Tested | `test-install-sandbox.sh` + `test-setup-and-packaging.sh` (39 assertions) | `setup.sh` (Debian/Ubuntu/PikaOS, Fedora, Arch, openSUSE, atomic OS, Plasma 6.0–6.2 automatic fallback), `detect_qdbus()`, `restart-plasma.sh`, and `packaging/debian/build-deb.sh`. |
| Live multi-scale (100–200%) & multi-monitor acceptance | In Progress | Manual checklist in `docs/testing.md` | Core Dark & `unity-lim` session tested on Plasma 6.7.4 Wayland QHD; full multi-scale / multi-monitor / Light-pass acceptance remains open. |
