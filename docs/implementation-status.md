# Implementation Status — Unity Ambiance for KDE Plasma 6

Last updated: 2026-12-17 (Full Suite: Phase 2 + Phase 3 LIM + Phase 4 Packaging)

Status values: `Not Started`, `In Progress`, `Blocked`, `Implemented`, `Tested`,
`Verified`. `Tested` means automated static, CTest, packaging, or isolated
sandbox tests ran and passed; `Verified` is reserved until the user completes
live visual acceptance on the target desktop.

## 1. Phase overview

| Phase | Scope | Status | Evidence / note |
|---|---|---|---|
| Phase 0 | Read-only baseline audit and documentation (`environment.md`, `audit.md`, `migration-map.md`, `implementation-status.md`) | Tested | Baseline audit completed 2026-12-16; reconciled with final implementation. |
| Phase 1 | Design system, ADRs, tokens, SVG prototypes, contrast checks | Tested | `design/tokens/*.json`, `design/svg/*.svg`, `scripts/contrast-check.py`, `docs/contrast-report.md` (36 pairs, 0 failures), ADRs 0001–0010. |
| Phase 2 | Theme without LIM: colour schemes, dark-shell Plasma 6 Styles, Kvantum, Global Themes, wallpapers/splash/previews, layouts, installer/backup/restore/validate | Tested | All artifacts rebuilt and validated (`validate.sh` 2475 checks PASS, `test-plasma-theme.py` 32 assertions PASS, `test-kvantum.py` 12 assertions PASS, `test-kpackages.sh` 20 assertions PASS). Live desktop verification pending final re-apply. |
| Phase 3 | Theme + LIM: forked Material Decoration (`org.ambiance.unity.decoration`), `--lim`, GTK3/GTK4 optional presets, GTK3 Wayland AppMenu env/conflict resolution | Tested | Built and staged in `window-decoration/stage`; CTest 18 passed / 1 skipped (`tabletreply` offscreen); `test-gtk-lim.sh` 11 assertions PASS; `test-install-sandbox.sh` 133 assertions PASS. Live Wayland session verification pending user re-login. |
| Phase 4 | Cross-distro `setup.sh`, Debian `.deb` packaging, unified `tests/run-all.sh`, live visual/scaling/multi-monitor acceptance | In Progress | `setup.sh` and `packaging/debian/build-deb.sh` tested (`test-setup-and-packaging.sh` 18 assertions PASS). Manual live visual/scaling/multi-monitor checklist in `docs/testing.md` remains pending user verification. |

## 2. Component status table

| Component | Status | Verification | Actual state |
|---|---|---|---|
| Material Decoration fork (Phase 3 LIM) | Tested | Build + CTest + sandbox install | `window-decoration/material-decoration` built as `org.ambiance.unity.decoration` + `unityambiancedecoration_kcm` + `unity-ambiance-tiling`; `Decoration::updateColors()` fixed for dark graphite Light/Dark titlebars; 30 px titlebar, 22 px left circle buttons; 18/19 CTest pass (1 skipped offscreen). |
| GTK3 Wayland AppMenu (`--lim`) | Tested | `test-gtk-lim.sh` + sandbox | `install.sh --lim` writes `plasma-workspace/env/unity-ambiance.sh` (only enables `appmenu-gtk-module-wayland` when `.so` exists) and `gtk-lim.py` strips conflicting X11 `appmenu-gtk*-module` from `gtk-3.0/settings.ini` with rollback. |
| GTK4/Flatpak AppMenu | Blocked | Static environment check | No GTK4 AppMenu module installed, `flatpak` absent, upstream has no GTK4 implementation; documented limitation only. |
| Optional GTK3/GTK4 CSS presets | Tested | `validate-project.py` + `test-gtk-lim.sh` | `gtk/themes/UnityAmbiance{,-Dark}/{gtk-3.0,gtk-4.0}.css` generated from tokens and imported only via `--lim` with clean `uninstall.sh` / `restore.sh` rollback. |
| Color Schemes (Light / Dark) | Tested | Static validation + sandbox | `colors/UnityAmbiance{,-Dark}.colors`; validated for ASCII KConfig, all KDE 6 sections/keys, RGB values. |
| Plasma Styles (Light / Dark) | Tested | `validate-project.py` + `test-plasma-theme.py` + `kpackagetool6` | `plasma/UnityAmbiance6{,-Dark}`; 56 SVGZ each; dark-shell palette (`plasma/*/colors` + dark shell SVGs in both variants for KickerDash/panel contrast); compact 16×16 `group-expander-*` chevrons. |
| Kvantum Themes (Light / Dark) | Tested | `validate-project.py` + `test-kvantum.py` | `kvantum/UnityAmbiance{,-Dark}`; GPL-3.0+ attribution; Dark inner-border fixes, Light button border contrast tweak, ≥ 4.5:1 text contrast. |
| Global Themes / Wallpapers / Splash | Tested | `validate-project.py` + `kpackagetool6` | `look-and-feel/`, `wallpapers/`, `splash/`; all resolutions (1080p/1440p/2160p) and previews verified. |
| Layout templates (`unity-classic`, `ambiance-modern`) | Tested | `validate-project.py` + `kpackagetool6` + sandbox apply | `unity-classic` uses `dock.height = 64`, `topPanel.height = 24`, `floating = false`, Dash on left dock, and `apply-layout.sh` omits `org.kde.plasma.appmenu` when LIM is active. |
| Cross-distro setup & installer | Tested | `test-install-sandbox.sh` + `test-setup-and-packaging.sh` | `setup.sh` supports Debian/Kubuntu/PikaOS, Fedora KDE, Arch KDE; `install.sh` auto-builds `--lim` decoration when un-staged; portable `validate.sh`. |
| Debian packaging | Tested | `test-setup-and-packaging.sh` | `packaging/debian/build-deb.sh` produces valid `unity-ambiance-plasma6_1.0.0_all.deb` without `sudo`. |
| Live visual / scaling / multi-monitor acceptance | In Progress | Manual checklist in `docs/testing.md` | Pending user execution of `./setup.sh --apply dark --layout unity-classic --lim` (and Light) on the live Plasma 6 Wayland session. |
