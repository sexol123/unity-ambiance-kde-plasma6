# Compatibility — Unity Ambiance for KDE Plasma 6

## 1. Target and audited environment

Phase 0 baseline (`docs/environment.md`) on 2026-12-16:

| Component | Value |
|---|---|
| Distribution | PikaOS 4 (`ID=pika`, Debian sid base) |
| Kernel | Linux 7.3.9-pikaos x86_64 |
| Session | Wayland (`wayland-0`), KDE Plasma |
| Plasma Shell / KWin | 6.7.4 |
| Qt / KF6 | 6.10.2 / 6.30.0 |
| Display | HDMI-A-1 2560×1440 @ 143.99 Hz, scale 1, HDR/WCG/sRGB |
| Kvantum | 1.1.8 (`qt6-style-kvantum`, `qt-style-kvantum-themes`) |
| Breeze contract | `plasma-desktoptheme` 6.7.4-2 |
| Available icons/cursors | Yaru, Yaru-dark, Breeze, Breeze Dark, Papirus, etc. |
| Fonts | Noto Sans, Ubuntu, DejaVu Sans/Mono available |

Build/validation tools present: Bash, Python 3.14, Pillow (PIL), gzip,
`kpackagetool6` 2.0, `qdbus6`, Plasma apply helpers, `kvantummanager`, `magick`,
`jq`, `xmllint`, `dpkg-deb`, `gsettings`.
Absent: `shellcheck`, `rsvg-convert`, `inkscape`, `ninja`, `meson`,
`plasma-apply-style`, `plasma-apply-window-decoration`, `gtk3-demo`, `Xvfb`,
`flatpak`.

## 2. Compatibility status

Status values: Not Started, In Progress, Blocked, Implemented, Tested,
Verified.

| Area | Status | Notes / evidence |
|---|---|---|
| Plasma 6.7.4 package contract (56 SVGZ files per style) | Tested | Static validation of 112 SVGZ files: XML/gzip parse, unique IDs, all contract IDs, `current-color-scheme`, effective fills on all primitives, neutral hover palette classes, task state painting; `kpackagetool6 --show` and isolated `--install` pass. |
| KDE colour scheme parsing (all required groups) | Tested | `validate-project.py` checks sections/keys/RGB values in both files. |
| Kvantum theme file validity / system isolation | Tested | SVG XML parse, `.kvconfig` sections/attribution, system `KvAmbiance` hash unchanged in validation. Selection writes `~/.config/Kvantum/kvantum.kvconfig` (capital K, verified from `libkvantum.so`); live config now holds `theme=UnityAmbiance-Dark`, but live `kdeglobals [KDE] widgetStyle` is `Breeze` (rewritten after apply; `kdedefaults` says `kvantum`), so live rendering is not yet verified. |
| Global Theme package structure | Tested | `kpackagetool6 --show` and isolated `--install` pass; defaults/colorscheme/splash/wallpaper/preview structure validated. |
| Layout templates | Tested (structure/package/script) | `kpackagetool6 --show` and isolated `--install` pass; applet IDs verified present on target; layout application tested only against stubbed `qdbus6` in sandbox, not live Plasma Shell. |
| Installer/backup/restore/uninstall | Tested | 78 assertions in isolated temp HOME with stubbed Plasma helpers; covers light/dark apply, uppercase Kvantum config / lowercase absence, negative no-layout check, explicit layout, restore dry-run/rollback, backup manifest, uninstall. Live Dark install/apply first surfaced the Kvantum path bug; fixed tree re-installed/applied Dark at 01:28 local (backups `kde-backups/2026-12-17_01-28-15`, `_01-28-16`), all 12 installed targets hash-match build. Live restore/uninstall not run. |
| Live application on Wayland / visual verification | In Progress | Fixed tree re-installed/applied Dark live on PikaOS 4 / Plasma 6.7.4 Wayland at 01:28 local; all 12 installed targets hash-match build. 07:50 screenshot spot-check: Dark wallpaper, solid dark top panel, dark Material titlebar without orange outline. Full visual checks below, live Kvantum rendering and live restore/uninstall remain pending. |
| Scaling 100/125/150/200% and FHD/QHD/4K | Not Started (live visual) | SVG contract and generated assets cover 1080p/1440p/2160p; Plasma scales SVG/theme; actual visual checks not performed live. |
| Multi-monitor | Not Started (live visual) | Layout scripts use Panel default screen selection; not live-tested on multiple outputs. |
| Long titles / large menus / active window switching | Not Started (live visual) | Plasma Style SVG contract includes relevant widgets; live behaviour not yet inspected. |
| Legacy UnityAmbiance coexistence | Tested | Hash-verified unchanged in validation; sandbox install/restore/uninstall leaves sentinel legacy files untouched. |
| System Material Decoration / KWin config untouched | Tested (sandbox) | `install.sh`/`apply-theme.sh` never touch KWin decoration; Global Theme defaults keep `materialdecoration`/`Material`; live config not modified during development. |
| Kvantum icon/cursor fallback | Tested (logic) | Apply checks Yaru/Yaru-dark presence and keeps current theme when absent; fallback path not run on a host without Yaru. |
| Phase 3 Material Decoration fork / LIM | Tested | Built & staged (`org.ambiance.unity.decoration`); `updateColors()` fixed for dark graphite Light/Dark titlebars; 18/19 CTest pass (1 skipped offscreen); sandbox `--lim` lifecycle verified. Live Wayland KWin session reload pending user re-login. |
| Phase 3 GTK3 AppMenu Wayland | Tested | `unity-ambiance.sh` strips conflicting X11 modules and enables `appmenu-gtk-module-wayland` only when `libappmenu-gtk-module-wayland.so` exists; `gtk-lim.py` tested in `tests/appmenu/test-gtk-lim.sh`. |
| GTK4/Flatpak AppMenu | Blocked | No GTK4 module installed, flatpak absent, upstream source has no GTK4 implementation; documented only. |
| GTK widget visual theme (`--lim` preset) | Tested | Optional GTK3/GTK4 CSS presets generated in `gtk/themes/` and imported only under `--lim` with clean `restore`/`uninstall` rollback. |
| Debian packaging & cross-distro setup | Tested | `setup.sh` (Debian/Kubuntu/PikaOS, Fedora KDE, Arch KDE) and `packaging/debian/build-deb.sh` tested (`tests/integration/test-setup-and-packaging.sh`, 18 assertions PASS). |

## 3. Scaling and display matrix (manual live acceptance checklist)

These checks must be run on the live Plasma 6 Wayland session after an
authorized install/apply. Record results in `docs/testing.md` and update
statuses only after actual observation.

| Check | How | Status |
|---|---|---|
| 100%, 125%, 150%, 200% scaling | Switch System Settings → Display scale; inspect panel, dialogs, buttons, checkboxes, scrollbars, menus, tooltips, OSD, calendar | Not performed live |
| FHD 1920×1080 / QHD 2560×1440 / 4K 3840×2160 | Check wallpaper/splash variants and panel geometry on each resolution | Not performed live |
| Panel sizes | Thin/default/thick panel (min 24 to max 56 px); verify background tiling/margins and no clipping | Not performed live |
| Multi-monitor | Two displays with different scales; verify panel placement, wallpaper fill, splash on primary | Not performed live |
| Long window titles | Open app with long title; verify title truncation with controls present | Not performed live (decoration is still Material) |
| Large menus | Open long context/app menus; verify selected/hovered rows, scroll indicators, margins | Not performed live |
| Active window switching | Alt+Tab/click between windows; verify active/inactive header/decoration states and panel active indicators | Not performed live |
| Dialogs / tooltips / OSD / notifications | Trigger each transient surface; verify dark surface and readable text | Not performed live |
| Splash screen | Log out/in or preview Global Theme splash; verify animation/readable text/aspect scaling | Not performed live |
| Wallpaper | Apply through `--apply`; verify applied or fallback config | Dark wallpaper observed applied live in 07:50 screenshot; Light and `plasma-apply-wallpaperimage` fallback chains only sandbox-tested |

## 4. Known limitations and design choices

- **Dark panels & dark shell in Light variant:** Plasma panel backgrounds
  (`#3C3B37` / `#2C2B29`) and Plasma Shell SVGs/`colors` remain dark graphite
  in both Light and Dark variants so panel clocks, KickerDash categories,
  and shell popups always render light text on dark surfaces.
- **GTK3 & GTK4/libadwaita CSS harmonisation:** Standard `--apply` installs
  and imports dedicated, parser-clean `gtk-3.0.css` and `gtk-4.0.css`
  (libadwaita named colours + circular Unity CSD buttons) with clean rollback
  (opt-out: `--no-gtk`). Flatpak GTK apps can opt in via `./setup.sh --flatpak-gtk`.
- **Window decorations (`Unity Ambiance` & `Unity Ambiance Neutral`):** Without
  `--lim`, the user's current KWin decoration is preserved. With `--lim`, both
  `org.ambiance.unity.decoration` (accented Close button) and
  `org.ambiance.unity.neutral.decoration` (neutral no-accent Close button) are
  installed, with Classic Matte / Modern Flat button style and LIM visibility
  rules (`HideApplicationMenu`, `HideMenuWhenMaximized`, `MenuActiveWindowOnly`,
  `MenuAlwaysShow`, `ShowCaptionOnHover`) configurable via CLI or KCM.
- **Global Menu & LIM pairing (`--menu-mode`):** Supports `both` (Ubuntu Unity
  hybrid — default), `both --hide-lim-maximized` (smart hybrid), `global`
  (top-panel Global Menu only), `lim` (titlebar LIM only), and `none` (standard
  in-window menubars).
- **Global Theme reset layout:** Our `--apply` never calls
  `plasma-apply-lookandfeel`; if a user manually chooses the Global Theme in
  System Settings and accepts KDE's layout reset prompt, the L&F default
  layout script (Ambiance Modern) may run. Use the documented installer
  commands to avoid implicit layout changes.
- **Kvantum licensing:** Kvantum themes are GPL-3.0-or-later derivatives; see
  `kvantum/NOTICE.md`. Rest of project is MIT.
- **No live screenshots:** Preview images are generated mockups.

## 5. Requirements for users

- KDE Plasma 6 (contract validated against 6.7.4).
- Python 3 for installer/validation helpers (standard library only; Pillow
  needed only for rebuilding assets).
- `kpackagetool6` recommended for package validation (installer itself copies
  packages into user directories; optional `kpackagetool6` tests use it).
- `qdbus6` required only for `--layout`.
- Kvantum + Qt6 Kvantum plugin optional (without it, `widgetStyle` is left
  unchanged and a warning is printed).
- Yaru / Yaru-dark icon themes and Yaru cursor are optional; fallback keeps
  current KDE theme.
- `plasma-apply-*` helpers are used when available; direct KConfig fallback
  works without a session bus, though Plasma Shell/apps need re-login or
  restart to reload.
