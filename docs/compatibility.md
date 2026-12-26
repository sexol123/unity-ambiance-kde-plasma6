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
| Plasma 6 SVGZ contract (56 SVGZ files × 4 styles) | Tested | Static validation of all 4 Plasma 6 Styles (`UnityAmbiance6[-Dark]` Modern Flat and `UnityAmbiance6-Classic[-Dark]` Classic Backlit; 224 SVGZ files): XML/gzip parse, unique IDs, all contract IDs, `current-color-scheme`, effective fills on all primitives, neutral hover palette classes, task state painting, dock expander pips; `kpackagetool6 --show` and isolated `--install` pass. |
| KDE colour scheme parsing (all required groups) | Tested | `validate-project.py` checks sections/keys/RGB values in both Light and Dark `.colors` files (36 contrast pairs, 0 failures). |
| Kvantum theme file validity / system isolation | Tested | SVG XML parse, `.kvconfig` sections/attribution, `UnityAmbianceDark` paired variant, system `KvAmbiance` hash unchanged in validation. Selection writes `~/.config/Kvantum/kvantum.kvconfig` (capital K) and `widgetStyle=kvantum` / `kvantum-dark`. |
| Global Theme package structure (4 packages) | Tested | `org.ambiance.unity[classic][dark].desktop`; `kpackagetool6 --show` and isolated `--install` pass; bundled `contents/colors`, defaults, splash, wallpapers, previews validated. |
| Layout templates & live top-panel sync | Tested | `org.ambiance.unity.classic` and `org.ambiance.modern` pass `kpackagetool6 --show`/install and sandbox tests; `apply-theme.sh` also syncs existing top-panel applets (`Application Title Bar`, `Unity Global Menu`, `appmenu`) via `PlasmaShell.evaluateScript` using auto-detected `qdbus6`/`qdbus-qt6`/`qdbus`. |
| Unity Global Menu (`org.ambiance.unity.globalmenu`) & Qt6 QML plugin | Tested | `libunityglobalmenuplugin.so` + QML plasmoid supporting `always`, `maximized`, `hover`, `maximized-hover` (`--menu-mode unity-lim`). Builds both with full decoration and standalone (`--globalmenu-only` on Plasma 6.0+ with only `ECM` + `Qt6`); `GlobalMenuModelTest` CTest passes. |
| Unity 2×2 Workspace Switcher (`org.ambiance.unity.workspaceswitcher`) | Tested | Full KCM-style Settings dialog (`configGeneral.qml`: tile style, opacity, size, window previews, scroll switching, middle-click action, gloss/border/tooltips) and `configure-workspaces.sh` 2×2 KWin Grid View setup. |
| Visual Configurator (`./unity-ambiance-configurator`) | Tested | Zero-dependency Python 3 stdlib localhost web app, 18 curated presets, 10 European locales (`en, ru, uk, de, fr, es, it, pl, pt, nl`), live Normal/Maximized preview, Apps & Integrations, safe backup deletion, built-in Version & Updates panel, live streaming console, `kdialog` askpass, `.desktop` launcher (`desktop-file-validate` OK); `tests/test-configurator.py` PASS. |
| Installer/backup/restore/uninstall | Tested | `tests/test-install-sandbox.sh` (169+ assertions in isolated temp HOME) covers light/dark apply, `--lim`, `--menu-mode unity-lim`, GTK3/GTK4 CSS, Aurorae, Workspace Switcher, Global Menu, restore dry-run/rollback, backup manifest, and uninstall. |
| Legacy UnityAmbiance coexistence | Tested | Hash-verified unchanged in validation; sandbox install/restore/uninstall leaves sentinel legacy files untouched. |
| System Material Decoration / KWin isolation | Tested | Without `--lim`, `install.sh`/`apply-theme.sh` leave KWin decoration untouched. With `--lim`, project-owned `org.ambiance.unity.decoration` and `org.ambiance.unity.neutral.decoration` never overwrite system `materialdecoration.so`. |
| KDecoration3 LIM Window Decorations (`--lim`, Plasma 6.3+) | Tested | Built & staged (`Unity Ambiance` + `Unity Ambiance Neutral` + KCM + tiling script + top-panel drag clamp); compile-time guards for Plasma 6.3–6.5, 6.6+ (`ExcludeFromCapture`), and 6.8+ (`KDecoration3::Styles`); CTest passes (`GlobalMenuModelTest`, `UnityVariantsAndMenuTest`, etc.). |
| GTK3 & GTK4/libadwaita CSS harmonisation | Tested | Generated `gtk-3.0.css`, `gtk-4.0.css`, and `neutral-buttons.css` applied by default on `--apply` (opt-out `--no-gtk`), with clean rollback and opt-in Flatpak override (`--flatpak-gtk`). |
| GTK3 AppMenu (Wayland & X11) | Tested | Session-aware `unity-ambiance.sh` enables `appmenu-gtk-module-wayland` on Wayland (stripping X11 `appmenu-gtk-module`) and preserves/enables X11 `appmenu-gtk-module` on `XDG_SESSION_TYPE=x11`; `tests/appmenu/test-gtk-lim.sh` 11 assertions PASS. |
| GTK4/Flatpak AppMenu | Blocked | No upstream GTK4 DBusMenu module exists; documented limitation only (visual GTK4/libadwaita CSS theming works normally). |
| Cross-distro setup & Debian packaging | Tested | `setup.sh` (Debian/Ubuntu/Kubuntu/KDE neon/PikaOS, Fedora KDE, Arch/Manjaro/EndeavourOS/CachyOS, openSUSE, atomic OS detection, `--install-humanity-icons`, Plasma < 6.3 fallback) and `packaging/debian/build-deb.sh` tested (`tests/integration/test-setup-and-packaging.sh`, 39 assertions PASS). |
| Live scaling (100–200%), multi-monitor, 4K acceptance | In Progress | Core live session usage verified on Plasma 6.7.4 Wayland QHD; full multi-scale / multi-monitor acceptance matrix remains in Section 3 below. |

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

## 5. Supported KDE Plasma 6 versions & configuration matrix

### Minimum KDE Plasma 6 versions

| Tier | Minimum Plasma | Qt / KF6 | Included capabilities | Example distributions |
|---|---|---|---|---|
| **Core Suite + Unity Global Menu** | **Plasma 6.0+** | Qt 6.6+ / KF 6.0+ | Colour schemes, Plasma 6 Styles (Modern Flat & Classic Backlit), Kvantum, Global Themes, Wallpapers, Icons, **Aurorae** window button themes, GTK3 & GTK4/libadwaita CSS, Panel Layouts, Unity 2×2 Workspace Switcher, **Unity Global Menu (`--globalmenu-only`)**, Visual Configurator (10 EU locales) | Ubuntu/Kubuntu 24.10+, Fedora 40+, Debian 13+, Arch, openSUSE, SteamOS, Kinoite, Bazzite |
| **Full Suite with C++ LIM Decoration (`--lim`)** | **Plasma 6.3+** | Qt 6.7+ / KF 6.8+ (`KDecoration3`) | Everything above **plus** KDecoration3 C++ window decorations (`Unity Ambiance` & `Unity Ambiance Neutral`) with titlebar LIM, top-panel drag clamp, and KCM settings. Compile-time guards cover Plasma 6.3–6.5, 6.6+ (`ExcludeFromCapture`), and 6.8+ (`KDecoration3::Styles`). | Debian 13 Trixie, Kubuntu 25.04+, PikaOS 4, Fedora 41/42/43+, Arch / EndeavourOS / CachyOS, openSUSE Tumbleweed / Leap 16, KDE neon |

> On Plasma 6.0–6.2 (`KDecoration2` era), `./setup.sh` and the Visual Configurator automatically detect the Plasma version, skip `KDecoration3`, build only `Unity Global Menu` (`--globalmenu-only`), and keep Aurorae/existing window decorations without failing.

### Supported system & session configurations

| Configuration | Behaviour |
|---|---|
| **Wayland (`kwin_wayland` with `cap_sys_nice`)** | `./setup.sh --lim` installs decoration + Global Menu QML plugins into both user-local and system Qt6 directories; `unity-ambiance.sh` enables `appmenu-gtk-module-wayland` and strips conflicting X11 `appmenu-gtk-module`. |
| **X11 (`XDG_SESSION_TYPE=x11`)** | `unity-ambiance.sh` preserves/enables X11 `appmenu-gtk-module` and strips `appmenu-gtk-module-wayland`; user-local `QT_PLUGIN_PATH` works directly. |
| **Fedora / openSUSE (`qdbus-qt6`)** | All scripts, plasmoids, and the Visual Configurator auto-detect `qdbus6` → `qdbus-qt6` → `qdbus`. |
| **Non-systemd (Gentoo OpenRC, Void, Artix, Devuan)** | `scripts/restart-plasma.sh` uses `systemctl --user restart plasma-plasmashell.service` on systemd and falls back cleanly to `kquitapp6` + `kstart` / `setsid` on non-systemd init systems. |
| **Atomic / Immutable OS (Kinoite, Bazzite, SteamOS)** | Auto-detected via `/run/ostree-booted` and `/etc/os-release`; skips `/usr` writes cleanly. All theme assets + user-local Unity Global Menu (`QML_IMPORT_PATH`) install strictly under `~/.local/share/` and `~/.config/`. |
| **No `application-title-bar` installed** | `BorderlessMaximizedWindows` is never forced on without a maximized titlebar applet; `--menu-mode unity-lim` still avoids menu duplication via `HideMenuWhenMaximized=true`. |
| **No Kvantum / No Yaru / No Ubuntu font** | Graceful fallbacks: keeps Breeze widget style + Unity colours, preserves current icon/cursor theme if Yaru is missing, and falls back to Noto Sans if Ubuntu font is absent. |
| **Flatpak GTK3/GTK4 apps** | Opt-in user-local override via `./setup.sh --flatpak-gtk` (reversible with `--unflatpak-gtk`). |

## 6. Requirements for users

- KDE Plasma 6.0+ (Plasma 6.3+ for `--lim` C++ KDecoration3 plugin; reference contract validated against Plasma 6.7.4).
- Python 3 (standard library only; Pillow needed only for rebuilding assets).
- `kpackagetool6` recommended for package validation.
- `qdbus6`, `qdbus-qt6`, or `qdbus` required for `--layout` and live panel/KWin sync.
- Kvantum + Qt6 Kvantum plugin optional.
- Yaru / Yaru-dark icon themes, Humanity fallback icons (`--install-humanity-icons`), and Ubuntu font are optional with clean fallbacks.
