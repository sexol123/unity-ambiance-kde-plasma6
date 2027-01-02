# Changelog

All notable changes to **Unity Ambiance for KDE Plasma 6** are documented here.
Statuses used in project docs: Not Started, In Progress, Blocked, Implemented,
Tested, Verified.

## [1.5.4] — 2027-01-01 — Ubuntu 26.10 Modern Layout, Flatpak Packaging & Panel Preservation

### Added

- **Ubuntu 26.10 Modern Layout & Right-Side Window Controls (`layouts/ubuntu-modern/`, `--button-position auto|left|right`, Configurator 20 Presets):**
  - Added the `ubuntu-modern` Plasma 6 layout template (26 px top panel with Activities pill, centered clock, system tray, and Unity Session Indicator; 56 px left dock with bottom `view-app-grid-symbolic` Show Apps button and `iconSpacing = "1"`).
  - Added configurable window button placement (`--button-position auto|left|right`) across `setup.sh`, `scripts/install.sh`, `scripts/apply-theme.sh`, `scripts/apply-layout.sh`, `scripts/configure-top-bar.py`, `scripts/gtk-lim.py`, and the Visual Configurator live preview.
  - Added Ubuntu 26.10 presets (`ubuntu-2610-native` and `ubuntu-2610-lim-hybrid`, bringing the total to **20 presets**) across all 10 UI locales with neutral Yaru window button accents (`noButtonAccent`) by default, plus LIM left-inset spacing support in `window-decoration/material-decoration/src/Decoration.cc`.
- **Flatpak Package & GitHub Actions Distribution Pipeline (`packaging/flatpak/`, `.github/workflows/flatpak.yml`):**
  - Added Flatpak manifest (`io.github.sexol123.UnityAmbianceConfigurator`), launcher, desktop entry, and AppStream metadata with `flatpak-spawn --host` command bridging in `configurator/server.py` and `configurator/state.py`.
  - Added GitHub Actions workflow to build, validate, and publish `.flatpak`, `.deb`, `.flatpakrepo`, and `SHA256SUMS.txt` artifacts and release assets.

### Fixed & Improved

- **Ubuntu Activities Workspace Pill (`plasmoids/org.ambiance.unity.workspaceswitcher/contents/ui/main.qml`):**
  - Implemented single-row `isPillStrip` Activities geometry (`pillStripPreferredWidth`, translucent inactive dots, borderless `#FFFFFF` active pill floating directly on transparent panel background with subtle hover highlight, and responsive height clamping via `Math.min(tile.width, tile.height)`).
- **Pinned Dock Launchers & Slot-Aware User Plasmoid Preservation (`scripts/apply-layout.sh`, `scripts/configure-top-bar.py`):**
  - Preserved pinned taskbar `launchers` (`org.kde.plasma.icontasks` / `taskmanager`) and non-managed custom user plasmoids (sorted by `AppletOrder` with their `[Configuration][...]` groups and relative slots: `left`, `before_tray`, `after_tray`, `end`, and `dock`) when re-applying layouts.

## [1.5.3] — 2026-12-26 — Portability, Atypical Paths & README Preview Gallery

### Fixed & Improved

- **Atypical Launch Paths & Cross-Machine Portability (`setup.sh`, `unity-ambiance-configurator`, `scripts/lib.sh`, `scripts/install.sh`, `scripts/build-decoration.sh`, `scripts/compatibility-check.sh`, `configurator/`):**
  - Added recursive symlink resolution across `setup.sh`, `unity-ambiance-configurator`, `packaging/debian/build-deb.sh`, and `scripts/*.sh` so invoking entrypoints via symlinks or from arbitrary working directories resolves `PROJECT_ROOT` accurately.
  - Added automatic XDG fallbacks when the repository resides in a read-only directory (such as `/opt` or `/usr/share`): backups fall back to `${XDG_STATE_HOME:-$HOME/.local/state}/unity-ambiance/backups` and C++ decoration build/staging fall back to `${XDG_CACHE_HOME:-$HOME/.cache}/unity-ambiance/`.
  - Safely quoted `.desktop` `Exec=` paths per Freedesktop spec (`_desktop_quote_exec`), POSIX-escaped `QT_PLUGIN_PATH`/`QML_IMPORT_PATH` in `unity-ambiance.sh` for paths containing spaces or apostrophes, and recorded `projectRoot` in `install-manifest.json`.
  - Expanded Qt6 plugin/QML detection in `configurator/state.py` and `scripts/compatibility-check.sh` to support `qtpaths`, `aarch64-linux-gnu`, and `/usr/lib/*/qt6/*` multiarch layouts, passed `--home` consistently in `scripts/restore.sh`, removed the leftover hardcoded test home path in `tests/test-install-sandbox.sh`, and added a hardcoded `/home/<user>` guard in `scripts/validate-project.py`.
- **Full-Width README Screenshot Gallery (`README.md`, `docs/screenshots/`):**
  - Added fresh screenshots showcasing KDE Breeze base with Unity Session Indicator, Breeze Configurator preset studio, Ambiance Hamburger LIM workflow, and 2×2 Expo workspace grid, arranged in a single full-width column for clear readability.

## [1.5.2] — 2026-12-25 — Dedicated Configurator App Icon, Breeze Preview & Panel Polish

### Added

- **Dedicated Visual Configurator Application Icon (`configurator/unity-ambiance-configurator.svg`):**
  - Added a dedicated Unity Ambiance Configurator vector icon installed into `~/.local/share/icons/hicolor/scalable/apps/unity-ambiance-configurator.svg` (tracked by `install.sh` / `lib.sh`, created automatically at launch by `configurator/server.py`, and cleaned up on `uninstall.sh`) and switched `Icon=unity-ambiance-configurator` in both `.desktop` entries so the Configurator always displays its own icon in Kickoff/Dash and the dock — including under KDE Breeze (`breeze` / `breeze-dark`).

### Fixed & Improved

- **Configurator Breeze Live Preview & Preset Card Tags (`configurator/ui/app.js`, `configurator/ui/style.css`):**
  - Replaced misaligned Unicode glyphs (`⌄` / `⌃`) in the Live Desktop Preview Breeze window controls with crisp vertically centered inline SVGs (including the restored diamond glyph in `Maximized` mode) and deduplicated repeated `breeze` tags on Breeze preset cards (`breeze · dark · accented` instead of `breeze · dark · breeze`).
- **Unity Session Indicator Top-Panel Icon Proportion (`plasmoids/org.ambiance.unity.session/contents/ui/main.qml`):**
  - Refined the compact panel power icon sizing (`18×18` max with 3 px top/bottom clearance on 24 px top bars) so it aligns visually with neighboring tray icons and the panel clock.
- **Documentation Sync (`packaging/README.md`, `docs/implementation-status.md`):**
  - Updated stale `12 presets` references to `18 presets`.

## [1.5.1] — 2026-12-25 — Breeze Maximized Button Fix, Yaru Icon Fallback & Polish

### Added

- **User-Local Yaru Icon Installer & Cursor Fallback (`setup.sh --install-yaru-icons`, `scripts/apply-theme.sh`, Configurator UI):**
  - Added user-local Ubuntu Yaru icon theme installer fallback (`~/.local/share/icons/Yaru` / `Yaru-dark`) with clean cursor fallback (`Yaru` -> `DMZ-White` -> `breeze_cursors`) and a one-click install action in the Visual Configurator across all 10 locales.

### Fixed & Improved

- **Breeze Maximized Top-Panel Maximize Button Highlight (`scripts/apply-theme.sh`, `scripts/apply-layout.sh`, `scripts/configure-top-bar.py`, `scripts/version-check.py` `MIGRATION_EPOCH=4`):**
  - Switched Breeze top-bar `com.github.antroids.application-title-bar` `widgetButtonsIconsTheme` from `0` (*Plasma: Global icon theme*, which renders a white radial glow and blur on checked/maximized `windowMaximizeButton`) to `1` (*Breeze: Implicit Breeze icons*, matching Breeze KDecoration buttons with no spurious maximized highlight), and added an automatic epoch 4 upgrade migration for existing Breeze setups.
- **Window Decoration Outline Default & Migration (`configs/kdecoration_unityambiancerc`, `scripts/install.sh`, `scripts/version-check.py`):**
  - Disabled the default thin white active window outline (`OutlineActive=false`) with automatic upgrade migration for existing non-custom-border configurations.
- **Configurator Standalone Firefox Profile Stability (`configurator/server.py`):**
  - Suppressed Firefox's *Troubleshoot Mode* crash recovery dialog in the isolated Visual Configurator profile.
- **Plasmoid Config Alignment & Session Log Out Icon (`plasmoids/org.ambiance.unity.*`):**
  - Fixed SpinBox padding and label vertical alignment across plasmoid settings pages and centered the `logout-symbolic.svg` icon inside `Unity Session Indicator`.
- **Full-Project Audit Fixes (`scripts/`, `kvantum/`, `layouts/`, `configurator/`, `docs/`):**
  - Resolved Breeze/Kvantum, accent applier, layout, backup restore, validator, and configurator edge cases and synchronized documentation.

## [1.5.0] — 2026-12-25 — KDE Breeze Base, Unity Session Indicator, Apps & Integrations, Configurator Backup Management & Kvantum/Light Polish

### Added

- **KDE Breeze Base Option (`--theme-base breeze`, `UnityBreeze` GTK themes, 6 Breeze visual presets):**
  - Lets users pair Unity 7 workflow (top bar, LIM, Global Menu, dock, 2×2 workspace switcher, Unity Session Indicator) with native **KDE Breeze** (`BreezeLight`, `BreezeClassic`, `BreezeDark`, `Breeze` widget style, `breeze`/`breeze-dark` icons & cursors) alongside the classic **Kvantum Ambiance** base (`--theme-base ambiance`).
  - Added Kvantum vs Breeze base switcher and 6 KDE Breeze visual presets (`breeze-unity-dark`, `breeze-unity-light`, `breeze-twilight-classic`, `breeze-neutral-dark`, `breeze-teal-light`, `breeze-ubuntu-orange`) to the Visual Configurator (**18 presets total**).
- **Unity Session Indicator Applet (`plasmoids/org.ambiance.unity.session`, `org.ambiance.unity.session`):**
  - Classic Unity 7 top-right session & power menu featuring About This Computer, Desktop Help (toggleable, hidden by default), Unity Configurator launcher, System Settings, inline Switch User account drawer, Lock Screen, Log Out, Suspend, Restart, Shut Down, and per-item visibility toggles.
- **Apps & Integrations Tab & Optional LocalSend KDE Purpose Plugin (`integrations/localsend-purpose-kde`, `scripts/configure-localsend.py`, `--localsend-purpose`, `--no-localsend-purpose`):**
  - Dedicated Visual Configurator tab for browser/Flatpak/tray/LocalSend integrations, with optional user-local or system-wide build/install of the Dolphin/KDE Purpose "Send via LocalSend" share plugin and `~/.local/bin/localsend_app` Flatpak/AppImage wrapper detection.
- **Unity Workspace Switcher Enhancements (`plasmoids/org.ambiance.unity.workspaceswitcher`):**
  - Optional active/hovered desktop color highlight, per-tile hover window preview tooltip (isolated in a hidden `Loader` to eliminate dock artifacts), and configurable outer tile border (disabled by default).
- **Safe Backup Deletion in Visual Configurator (`POST /api/backup/delete`, `delete_backup()`):**
  - Protects `preInstallBackup` referenced in `install-manifest.json` (HTTP `409 Conflict` + disabled Delete button with baseline badge) so Safe Uninstall always retains its original snapshot, validates backup names/paths strictly, and requires confirmation before deleting other snapshots.
- **Configurable Kvantum Toolbar Dropdown Arrows (`--toolbar-arrows subtle|hidden|standard`):**
  - Allows toning down (`tarrow`, 5 px default) or hiding (`none`) delayed-popup dropdown arrows on toolbar buttons such as Dolphin's Back/Forward.

### Fixed & Improved

- **Light Theme Live Switching & Auth Dialog Icon (`scripts/apply-theme.sh`, `scripts/generate-icon-themes.py`):**
  - Unified `apply-theme.sh` on `widgetStyle=kvantum` (switching `Kvantum/kvantum.kvconfig` between `UnityAmbiance` and `UnityAmbiance-Dark`) so running Qt/Kirigami apps (`polkit-kde-authentication-agent-1`, System Settings, Discover) reload light/dark controls live over D-Bus without stale `kvantum-dark` dark-on-dark buttons/inputs.
  - Added high-contrast vector `dialog-password` (`status/32, 48, 64`) and `dialog-password-symbolic` (`status/16, 22, 24, scalable`) padlock icons for crisp Polkit and password field rendering on both light and dark surfaces.
- **Kvantum Tabs, Frame Padding & Context Menus (`scripts/generate-kvantum-themes.py`, `scripts/generate-gtk-themes.py`):**
  - Switched `[Tab]` to clean segmented `button` / `ebutton` geometry with `focusFrame=false`, disabled `[TabFrame]` double borders, fixed dark-theme tab close icons (`×`) and vertical tab dividers, tightened `layout_margin=6` and `[GenericFrame]` `frame=1` with `frame.expansion=0` (reducing Dolphin status overlay height from 43 px to 31 px), and increased menu item left padding (`text.margin.left=8`) and outer horizontal padding (`4px`).
- **Crisp Pixel-Aligned Session, Grid & Pin Icons (`plasmoids/org.ambiance.unity.session/contents/icons/`, `scripts/generate-icon-themes.py`):**
  - Added dedicated bold `power-symbolic.svg` (`20x20`) for uniform panel visibility in both Breeze and Kvantum, pixel-snapped `configurator-symbolic.svg` (`16x16`) and `view-list-icons` / `view-grid-symbolic` (`16/22/24 px`), and restored the classic diagonal pushpin silhouette for `window-pin` / `window-unpin`.

## [1.4.0] — 2026-12-25 — Optional Tray Icon Padding Tweak, Native Configurator Dock Icon, Kvantum Checkmark Polish & Previews

### Added

- **Optional System Tray Icon Padding & Style Tweak (`scripts/configure-tray-icons.py`, `--tray-icons[=padding|monochrome]`, `--tray-padding 0..5`, `--no-tray-icons`):**
  - Strictly opt-in (off by default), 100% user-local, preserved across `--upgrade` / `install.sh`, and cleanly removed by `--no-tray-icons` or `--uninstall`.
  - Default **`padding` mode** preserves **100% of original icons and colours** from installed themes (`Yaru-dark`, `Yaru`, `breeze-dark`, `breeze`, `hicolor`, user `~/.local/share/icons/hicolor`, and Flatpak icon exports), normalising only inner optical margins at fixed tray sizes (`16/22/24/32 px`) without touching 48/64 px dock/launcher icons.
  - Automatically scans oversized `hicolor/scalable/status` (`supergfxctl-plasmoid-*` `[H]` / dGPU icons), non-standard `Yaru` panel SVGs (`steam_tray_mono.svg`, `org.remmina.Remmina-status.svg`), curated third-party apps (NVIDIA, Discord, OBS, Spotify, Flameshot, KeePassXC, qBittorrent, Dropbox, Nextcloud, VLC, etc.), and live KDE D-Bus `StatusNotifierWatcher` tray icons (`anomaly.hex-symbolic`, etc.).
  - Optional **`monochrome` mode** replaces supported third-party tray icons with `ColorScheme-Text` symbolic SVGs; configurable **`0–5 px` inner margin** (`0 px` = no extra padding / full size, `3 px` = KDE Plasma standard `16×16` inside `22×22`).
  - Integrated into Visual Configurator (**Panels & System** tab + **Maintenance** status row) across all **10 locales (248 keys each, 100% parity)**.
- **Desktop & Visual Configurator preview screenshots (`docs/screenshots/desktop-unity-dark.png`, `docs/screenshots/configurator-presets.png`):**
  - Added side-by-side preview gallery to `README.md`, `wiki/Home.md`, and `wiki/Visual-Configurator.md`.

### Fixed & Improved

- **Dedicated Visual Configurator dock icon across Wayland & X11 (`configurator/server.py`, `configurator/unity-ambiance-configurator.desktop.in`, `configurator/ui/index.html`):**
  - Prefers a chromeless **Firefox / Gecko** standalone window (`--no-remote`, isolated cache profile, `userChrome.css`, `dom.allow_scripts_to_close_windows=true`, `--class=unity-ambiance-configurator`) in `auto` mode because Firefox honours `--class` natively on both Wayland and X11, displaying the Configurator's own icon in Plasma's dock instead of the browser icon.
  - Falls back cleanly to extended Chromium-family browsers (`--app=http://127.0.0.1:<port>/unity-ambiance-configurator`, isolated profile, `CHROME_DESKTOP`, hidden Wayland `app_id` `.desktop` alias cleaned up on uninstall) and refreshes `kbuildsycoca6`; adds `--browser auto|firefox|chromium` flag and matching `/favicon.svg`.
- **Refined Kvantum context menu checkmark & compact left margin (`scripts/generate-kvantum-themes.py`, `kvantum/`):**
  - Replaced KvAmbiance's bulky 3 px-thick checkmark (`path2338`/`path5080`) with a crisp, slim ~10×7 px glyph (`fill-opacity: 0.82` normal, crisp white on focus) and tightened `[MenuItem]` left gutter (`text.margin.left=2`, `check_size=13`, `text.iconspacing=4`) across all 4 Kvantum variants.

## [1.3.0] — 2026-12-24 — 4-Variant Menu Matrix, Smart Versioning & Upgrade, LIM Overflow Controls & Visual Polish

### Added

- **Single-source versioning, ABI/C++ drift detection & Smart Upgrade (`VERSION`, `scripts/version-check.py`, `setup.sh`, Visual Configurator):**
  - Central `VERSION` file consumed by `scripts/lib.sh`, `install.sh --version`, `packaging/debian/build-deb.sh`, `setup.sh`, and the Visual Configurator.
  - `install-manifest.json` upgraded to `schemaVersion: 2` (recording `version`, `previousVersion`, `gitCommit`, `migrationEpoch`, deterministic C++ `decorationSourceHash`, `plasmaVersion`, and `qtVersion`) with automatic stale Plasma/icon cache cleanup and obsolete plugin removal on upgrade.
  - `./setup.sh --version`, `./setup.sh --check-update` (cached GitHub Releases/tags/commits check, safe offline/sandbox), and `./setup.sh --upgrade [--pull]` preserving all active settings and auto-rebuilding C++ plugins when C++ sources or Plasma/Qt minor ABI change.
  - Visual Configurator topbar version/update pills, **Version & Updates** card in Maintenance tab, `POST /api/check-update`, and **Smart Upgrade** action across all 10 locales (233 keys each, 100% parity), plus `tests/test-versioning.py` (27 assertions, 12th suite in `tests/run-all.sh`).
- **4-variant light/dark context menu matrix (`dark`, `light`, `light-classic`, `cream`):**
  - `light` now pairs dark graphite headers with clean light menus (`UnityAmbiance`); `light-classic` preserves Ubuntu 16.04 dark menus (`UnityAmbiance-ClassicLight`); `cream` adds dedicated `UnityAmbiance-Cream.colors` and `UnityAmbiance-Cream` Kvantum/GTK presets.
- **Configurable LIM overflow & hover controls (`Decoration.{h,cc}`, `MenuOverflowButton.{h,cc}`, `AppMenuButtonGroup.cc`, KCM, CLI, Configurator):**
  - `--lim-overflow-mode full|preserve-title` (reserve centered window title space and fold excess items dynamically on `captionChanged`).
  - `--lim-overflow-icon ellipsis|hamburger` (baseline-aligned `…` dots or `☰` icon) and `--lim-overflow-hover` / `--no-lim-overflow-hover`.

### Fixed

- **Windowed vs maximized Minimize/Maximize button synchronization (`scripts/configure-top-bar.py`, `scripts/apply-theme.sh`):** Reads KWin's `ButtonsOnLeft`/`ButtonsOnRight` order (`XIAN` default: Close, Minimize, Maximize; or custom `XAI`) and synchronizes both `plasma-org.kde.plasma.desktop-appletsrc` (overriding `application-title-bar`'s reversed built-in default), live `plasmashell` memory via `evaluateScript`, and GTK3/GTK4 `gtk-decoration-layout`.
- **Classic Backlit 3D dock tiles (`scripts/generate-plasma-styles.py`):** Added `hint-stretch-borders` and native `52×52` 9-slice geometry with `gradientUnits="userSpaceOnUse"` to `widgets/tasks.svgz` so `KSvg::FrameSvg` stretches border gloss smoothly without repeating bright top-gloss chunks near bottom corners.
- **Plasma 6 `SearchField` focus geometry & search icons (`scripts/generate-plasma-styles.py`, `scripts/generate-icon-themes.py`):** Fixed `widgets/lineedit.svgz` `hover`/`focus` overlay margins (`0.001` transparent centers) and enlarged `search`/`edit-find`/`edit-clear` symbolic glyphs to full-bleed filled paths.
- **GTK3, GTK4/libadwaita & Firefox visual fixes (`scripts/generate-gtk-themes.py`, `scripts/generate-icon-themes.py`, `scripts/gtk-lim.py`):**
  - Converted window control and chevron symbolic SVGs to pure filled paths (`fill-rule="evenodd"`, zero `stroke`, zero `fill="none"`) so GTK symbolic recoloring renders crisp `× − □ ❐` and arrows instead of solid squares.
  - Scoped GTK4 `.background`, kept `popover.background` transparent (eliminating opaque outer grey rectangles), removed the vertical hover capsule on GTK4 headerbar `windowcontrols`, and overrode libadwaita's nested `scrolledwindow > viewport > stack > box` padding and `min-height` stacking for compact, proportional context menus.
- **Kvantum context menus (`scripts/generate-kvantum-themes.py`, `scripts/apply-theme.sh`):** Added `menuitem-separator` SVG group, hid empty unchecked checkbox/radio outlines (`opacity:0`), tightened left menu gutter (`text.margin.left=4`, `check_size=14`, `text.iconspacing=5`), and broadcast D-Bus `KGlobalSettings::StyleChanged` on apply so running apps and `kwin_wayland` reload updated Kvantum SVGs live.
- **Global Menu symmetric item padding (`GlobalMenuModel.cc`, `plasmoids/org.ambiance.unity.globalmenu/contents/ui/main.qml`):** Trimmed `DBusMenuImporter`'s two trailing submenu spaces (`"  "`) so active/hovered Global Menu buttons have equal left and right inner padding matching LIM.
- **LIM overflow button polish (`MenuOverflowButton.cc`, `Decoration.cc`):** Aligned `…` dots to the menu font baseline, sized the overflow pill compactly, and halved the gap between the overflow button and window caption.

## [1.2.0] — 2026-12-24 — Polish Release: Pure Light Cream, Wayland Global Menu Hover Fix, Setup UX, Firefox XDG & Wiki

### Added

- **Pure Light Cream variant (`--apply cream` / `light-pure`)**: all-light warm cream KWin titlebar (`TitleBarLightCream`, `#EFECE4`) with crisp dark glyphs and matching `UnityAmbiance-Cream` GTK3/GTK4 CSS.
- **Hamburger LIM preset & toggle (`--lim-hamburger`, `global-menu-hamburger-lim`)** and **LIM overflow ellipsis (`•••`) with hover dropdown (`--lim-overflow-hover`)** when titlebar menu items approach the window caption.
- **Visual Configurator UX redesign**: dedicated **Setup & Install** tab above Presets with Green/Amber health indicator and component checklist, single smart primary button (`Install & Apply` vs `Apply Changes`), **Restart Plasma Shell?** confirmation modal, separated **Desktop & Menu Workflows** vs **Visual & Colour Themes** preset sections (visual presets preserve the active menu/panel workflow), and **Copy Full Path** buttons for `kde-backups/` and individual backups.
- **Typography, density, dock & animation controls**: `--menu-density comfortable|compact|spacious`, `--font-mode ubuntu|keep|noto`, `--font-size 8..14`, `--font-weight light|regular|medium|bold`, `--dock-size 40..64` (new sleek `52 px` default), and optional native KDE launch animation (`--launch-animation keep|none|bounce|blink|glide`).
- **User-local Humanity icon fallback shim**: when `humanity-icon-theme` is unavailable in distro repos (e.g., Debian sid / PikaOS / atomic OS), `--install-humanity-icons` installs a zero-conflict `~/.local/share/icons/Humanity/index.theme` shim silencing `kf.iconthemes` warnings.
- **Full GitHub Wiki (`wiki/`) & Roadmap (`docs/TODO.md`)**: 12 structured Wiki pages covering installation, Visual Configurator, Global Menu/LIM matrix, appearance, browsers, compatibility, troubleshooting, architecture, and roadmap.

### Fixed

- **Firefox 147+/162+ XDG profile discovery & CSD window buttons (`scripts/configure-browsers.py`, `scripts/generate-gtk-themes.py`)**: scans `$XDG_CONFIG_HOME/mozilla/firefox` (plus Flatpak/Snap and forks), eliminates double-icon overlap on GTK titlebuttons, and styles clean circular Unity CSD controls in `csd-hide-max` mode.
- **Wayland Global Menu hover switching & multi-click bug (`GlobalMenuModel.cc`)**: anchor-relative pointer tracking, deferred 1-tick popup handoff (`m_switchGeneration`), and 180 ms close bounce guard.
- **Window titlebar dragging in Pure Global Menu mode (`Decoration.cc`, `AppMenuButtonGroup.cc`)**: hidden LIM items no longer swallow titlebar press events when LIM is suppressed.
- **Maximized Global Menu live visibility & mode matrix (`main.qml`, `apply-layout.sh`, `apply-theme.sh`)**: avoids Plasma 6 `HiddenStatus` 0 px freeze (`PassiveStatus`), standardizes on `org.ambiance.unity.globalmenu`, and cleanly inserts/removes top-panel Global Menu across all `--menu-mode` transitions.
- **Top-panel / left-dock 1 px seam (`scripts/generate-plasma-styles.py`)**: borderless flush edges and tighter 4 px shadow on `panel-background.svgz`.
- **GTK3/GTK4 vs Qt/Kvantum context menu parity & `gsettings` button-layout sync (`scripts/gtk-lim.py`, `setup.sh --doctor`)**: aligned padding/radius/separators and synchronized `org.gnome.desktop.wm.preferences button-layout` with automatic rollback.

## [1.1.0] — 2026-12-18 — Visual Configurator, Unity Global Menu (`unity-lim`), Neutral Variant & Plasma 6.0–6.8+ Compatibility

### Added

- **Visual Configurator App (`./unity-ambiance-configurator` / `./setup.sh --gui`):**
  Zero-dependency Python 3 stdlib local web studio (`configurator/`) with:
  - **10 curated one-click presets** (Ubuntu Unity 7 Classic, Modern Dark Hybrid, Always-On LIM + Maximized Global Menu, Classic Light, Neutral Monochrome, Global Menu Only, LIM Only, Safe Minimal, etc.).
  - **10 European locales** (`EN, RU, UK, DE, FR, ES, IT, PL, PT, NL`) with localized UI, preset cards, terminal startup banner, and `.desktop` launcher (`configurator/unity-ambiance-configurator.desktop.in`).
  - Live interactive **Normal / Maximized** desktop preview, full settings tabs, real-time streaming task console, diagnostics viewer, timestamped backup restore, safe complete uninstall with dry-run preview, and graphical KDE `kdialog --password` askpass (`configurator/askpass.sh`).
  - Automated test suite `tests/test-configurator.py` (83 assertions) wired into `tests/run-all.sh` (10/10 suites).
- **Unity Global Menu (`org.ambiance.unity.globalmenu` + `libunityglobalmenuplugin.so`):**
  - Custom Plasma 6 Global Menu plasmoid and Qt6 QML DBusMenu plugin (`window-decoration/material-decoration/src/globalmenu/`) supporting visibility modes `always`, `maximized`, `hover`, and `maximized-hover` (`--global-menu-visibility`).
  - New `--menu-mode unity-lim` mode: always-visible titlebar LIM on normal windows + top-panel Global Menu shown exclusively when the active window is maximized or fullscreen (zero menu duplication).
  - Live panel widget upgrade/insertion via `PlasmaShell.evaluateScript` in `scripts/apply-theme.sh` when switching menu modes without resetting the panel layout.
- **`Unity Ambiance Neutral` decoration & full button-style control:**
  - Second distinct KDecoration3 plugin (`org.ambiance.unity.neutral.decoration`, accent-free graphite Close button) alongside `org.ambiance.unity.decoration`, with **Classic Unity 7 (Matte)** vs **Modern Flat (Yaru)** and `CloseButtonUsesAccent` configurable directly in KCM or via `--no-button-accent`.
  - Matching Aurorae top-panel button themes (`aurorae/UnityAmbiance{,-Modern,-Neutral,-Modern-Neutral}`) and `configs/application-title-bar.cfg` preset synced by `scripts/configure-top-bar.py`.
- **Full GTK3 & GTK4/libadwaita visual harmonisation (`gtk/themes/`):**
  - Dedicated parser-clean `gtk-3.0.css`, `gtk-4.0.css`, and `neutral-buttons.css` overlays applied by default during `--apply` (opt-out `--no-gtk`), plus opt-in Flatpak GTK override (`./setup.sh --flatpak-gtk` / `--unflatpak-gtk`).
- **Rich Expo Workspace Switcher settings (`plasmoids/org.ambiance.unity.workspaceswitcher`):**
  - Added full KCM-style `configGeneral.qml` settings page (tile style, size, opacity, gloss highlight, border, workspace numbers, window preview mode, scroll switching & wrap-around, middle-click action, hover tooltip & window count, press animation).
- **Optional Humanity icon fallback (`--install-humanity-icons`):**
  - Added `--install-humanity-icons` to `setup.sh` (and Visual Configurator) to install `humanity-icon-theme` on Debian/Ubuntu/PikaOS and silence Yaru's missing-parent fallback warnings.
- **Cross-version KDE Plasma 6.0–6.8+ & cross-configuration support:**
  - Two-tier compatibility: **Plasma 6.0+** (Qt 6.6+, KF 6.0+) for the complete visual theme suite + Aurorae + GTK3/GTK4 + Workspace Switcher + Visual Configurator + standalone `Unity Global Menu` (`--globalmenu-only`, requiring only `ECM` + `Qt6`); **Plasma 6.3+** (`KDecoration3`) for the C++ LIM window decorations with compile-time guards for Plasma 6.6 (`ExcludeFromCapture`) and 6.8 (`KDecoration3::Styles`).
  - Automatic Plasma version detection (`libPlasma.so.6.*` / `libkdecorations3.so.6.*` with package-manager fallback — zero subprocess crashes) and automatic Plasma `< 6.3` fallback to `--globalmenu-only` + Aurorae in `setup.sh` and `configurator/state.py`.
  - Universal `detect_qdbus()` (`qdbus6` → `qdbus-qt6` → `qdbus`) across all scripts, plasmoids, and the Visual Configurator (fixes Fedora/openSUSE).
  - Session-aware `GTK_MODULES` in `unity-ambiance.sh` (Wayland `appmenu-gtk-module-wayland` vs X11 `appmenu-gtk-module`).
  - Non-systemd-safe Plasma restart helper `scripts/restart-plasma.sh` (systemd user service with `kquitapp6` + `kstart`/`setsid` fallback).
  - Interactive wizard, `--configure`, `--doctor`, `--uninstall`, openSUSE (`zypper`), and atomic/immutable OS detection (Kinoite/Bazzite/SteamOS) in `setup.sh`.

### Fixed

- **Top-panel drag clamp (`window-decoration/material-decoration`):** Prevented dragged windows from sliding permanently underneath the top panel where titlebars become unreachable.
- **Left-dock task expander chevron (`widgets/tasks.svgz`):** Replaced the wide `<` arrow with a clean Ubuntu Unity-style micro-pip indicator on grouped tasks.
- **Unity Global Menu live visibility on maximized windows (`plasmoids/org.ambiance.unity.globalmenu/contents/ui/main.qml`):** Fixed `root.screenGeometry` binding (replacing undefined `Plasmoid.containment.screenGeometry` in Plasma 6), added explicit `Layout.*` sizing on `barRoot`, kept `menuRow` measured before reveal, and added a Wayland focus-loss guard while dropdown menus are open.
- **Global Menu QML plugin prefix & signal connection (`GlobalMenuModel.cc`, `src/globalmenu/CMakeLists.txt`):** Forced `PREFIX "lib"` for `libunityglobalmenuplugin.so` and replaced lambda `Qt::UniqueConnection` with a dedicated `onCurrentMenuAboutToHide()` slot.
- **Obsolete `org.ambiance.unity.flat.decoration.so` cleanup:** Automatically removed during `--lim` install and `--uninstall-system-lim` to eliminate duplicate decoration entries.
- **GTK/Firefox symbolic window control icons (`scripts/generate-icon-themes.py`):** Removed background `<circle>` discs from `window-{close,minimize,maximize,restore}-symbolic.svg` (keeping pure monochrome glyphs so GTK3/GTK4/Firefox symbolic recoloring no longer flattens buttons into double-circle dots).
- **Optional Firefox & Chromium browser titlebar integration (`scripts/configure-browsers.py`, `--firefox-mode`, `--chromium-mode`, Visual Configurator):** Added reversible `ssd` (native Unity KWin titlebar) and Firefox `csd-hide-max` (`userChrome.css` hiding CSD buttons when maximized/fullscreen) options across Firefox/LibreWolf/Floorp/Waterfox and Chromium/Chrome/Brave/Edge/Vivaldi/Opera (including Flatpak/Snap profiles), with automatic rollback on `restore` / `--uninstall` and `tests/test-browser-integration.py` (28 assertions).

## [1.0.0] — 2026-12-17 — Full Suite (Theme + LIM + Cross-Distro Setup + Packaging)

### Added

- **Cross-distro one-command setup (`setup.sh`):** Detects Debian/Kubuntu/PikaOS
  (`apt-get`), Fedora KDE (`dnf`), and Arch Linux KDE (`pacman`); supports
  `--install-deps`, `--print-deps`, `--build-gtk-appmenu`, system KWin plugin
  installation when `kwin_wayland` uses `cap_sys_nice` (reversible via
  `--uninstall-system-lim`), and forwards all flags to `scripts/install.sh`.
- **Phase 3 LIM Window Decoration (`window-decoration/material-decoration`):**
  Built and staged user-local KDecoration3 plugin
  (`org.ambiance.unity.decoration`), KCM (`unityambiancedecoration_kcm`), and
  tiling script (`unity-ambiance-tiling`), with `scripts/build-decoration.sh`
  auto-build support in `install.sh --lim`.
- **Optional GTK3/GTK4 CSS presets (`gtk/themes/`) & AppMenu Wayland wiring:**
  Added `scripts/generate-gtk-themes.py` and `scripts/gtk-lim.py` to manage
  GTK decoration layout, optional CSS imports, and conflicting X11
  `appmenu-gtk-module` removal with full backup/uninstall rollback.
- **Debian packaging (`packaging/debian/`):** Added `control.in`, `build-deb.sh`
  (builds `unity-ambiance-plasma6_1.0.0_all.deb` without `sudo`), and
  `packaging/README.md`.
- **Full component & integration test suite (`tests/run-all.sh`):** Added
  `tests/plasma/test-plasma-theme.py`, `tests/kvantum/test-kvantum.py`,
  `tests/appmenu/test-gtk-lim.sh`, `tests/decoration/test-decoration.sh`, and
  `tests/integration/test-setup-and-packaging.sh`, alongside expanded
  `tests/test-install-sandbox.sh` (133 assertions).

### Fixed

- **Portable validation (`scripts/validate.sh`, `scripts/validate-project.py`):**
  Host-specific legacy/system reference hash checks are skipped automatically on
  hosts/distros where those reference files are absent (strict enforcement moved
  to `--strict-refs`).
- **Dark-shell consistency in Light Plasma Style (`scripts/generate-plasma-styles.py`):**
  `UnityAmbiance6` now uses dark-shell surfaces, borders, text tokens, and
  `plasma/*/colors` (keeping the `#3C3B37` Light panel/header) so KickerDash
  categories, panel clocks/trays, `plasmoidheading` footers, `timer`, and
  `plot-background` remain high-contrast light-on-dark.
- **Compact task group expanders (`widgets/tasks.svgz`):** Replaced oversized
  `group-expander-*` paths with compact 16×16 directional chevron groups.
- **Kvantum visual polish (`scripts/generate-kvantum-themes.py`):** Toned down
  glaring white inner borders and bright orange outlines in Dark SVG and
  strengthened Light button outer border opacity for KCalc/control clarity.
- **Unity Classic layout & LIM/AppMenu de-duplication:** Fixed left dock
  thickness (`dock.height = 64` per Plasma Scripting API), placed `kickerdash`
  at the top of the left dock, set `floating = false`, configured `icontasks`,
  and updated `apply-layout.sh` to omit `org.kde.plasma.appmenu` from the top
  panel when `--lim` decoration is active in `kwinrc`.
- **LIM titlebar colour parity (`Decoration.cc`):** `Decoration::updateColors()`
  now sets dark graphite titlebar background and light foreground colours in
  both Light and Dark modes to match `paintTitleBarBackground()`.
- **Safe GTK3 Wayland AppMenu env script (`install.sh`):** Only appends
  `appmenu-gtk-module-wayland` to `GTK_MODULES` when
  `libappmenu-gtk-module-wayland.so` actually exists on the host.
- **KWin button layout & uninstall (`install.sh`, `uninstall.sh`):** `--lim`
  sets `ButtonsOnLeft=XIAN`, and `uninstall.sh` restores both `XIAN` and `XIA`.
- **Plasma cache clearing (`apply-theme.sh`):** Clears stale
  `plasma_theme_*.kcache` / `plasma-svgelements-*` cache files on theme switch.
- **Gradient panel/dialog shadows & borderless panel SVG (`generate-plasma-styles.py`):**
  Replaced flat translucent `#000000` shadow bars ("имитация тени") with smooth
  3-stop SVG `<linearGradient>` / `<radialGradient>` fades and transparent
  `shadow-center`, removed 4-sided panel/plasmoidheading border strokes, set
  compact panel axis margins (`4px` horizontal, `2px` vertical), and replaced
  opaque `tasks.svgz` slot fills + inner indicator lines ("полоски на панели")
  with transparent overlays and outer-edge accents (`west-*` on `left`).
- **Light Dolphin toolbar & header contrast (`generate-kvantum-themes.py`, `generate-color-schemes.py`):**
  Light Kvantum `[Toolbar]`/`[ToolbarButton]` and Light `[Colors:Header]` now
  use light surfaces with `#333333` text/icons while keeping `[WM]` dark graphite.
- **Unity Classic top-left corner, single-line clock & `--unity-maximized`:**
  Creates the left dock before the top panel so the top bar spans the top-left
  corner cleanly, formats the top-panel clock (`dateDisplayFormat=BesideTime`,
  `showSeconds=Never`), writes `environment.d/90-unity-ambiance.conf` +
  `0755` `unity-ambiance.sh`, and adds optional `--unity-maximized`.
- **Classic Backlit Plasma Styles & Global Themes (`--style flat|classic|legacy`):**
  Added `UnityAmbiance6-Classic`, `UnityAmbiance6-Classic-Dark`,
  `org.ambiance.unityclassic.desktop`, and `org.ambiance.unityclassicdark.desktop`
  featuring 3D backlit glossy Launcher tiles, inward right-edge active white
  triangle arrows, and aubergine-tinted smoky glass panels, plus `--style legacy`
  to select a pre-existing user `UnityAmbiance` Plasma Style unmodified.
- **Multi-Accent Colour support (`--accent` & dynamic `ColorScheme-Highlight`):**
  Plasma Styles, `start-here.svg`, Unity Workspace Switcher, and the KWin
  `Close` button dynamically follow KDE System Settings Accent Colour;
  `scripts/apply-accent.py` (`--accent <preset|#RRGGBB>`) additionally re-tints
  installed Kvantum and GTK presets.
- **Unity 2×2 Workspace Switcher (`--unity-workspaces`):** Added Plasma 6 QML
  Applet `plasmoids/org.ambiance.unity.workspaceswitcher` (48×48 backlit
  aubergine `2×2` Launcher tile triggering KWin Grid View / Expo) and
  `scripts/configure-workspaces.sh` (`kwinrc [Desktops] Number=4, Rows=2`,
  `gridviewEnabled=true`, `slideEnabled=true`).
- **HiDPI-sharp circular window buttons & warm dark QML surfaces:** Reworked
  `paintUnityAmbianceCircleButton()` in `Button.cc` with physical-pixel-snapped
  18 px 3-stop bevelled circles, recessed dark socket rings, and pixel-aligned
  `−` / `□` / `×` glyphs; replaced cold `#1D2227` dark QML button/tooltip tokens
  with warm Ambiance charcoal (`#383733` / `#282724`) and added a full analog
  `widgets/clock.svgz` dial for System Settings preview cards.
- **Script-free KDE System Settings switching (`generate-look-and-feel.py`, `generate-kvantum-themes.py`, `apply-theme.sh`):**
  Bundled `contents/colors` inside both Global Themes (fixing `KLookAndFeelManager`
  hyphen stripping on `UnityAmbiance-Dark`), paired `UnityAmbianceDark.{kvconfig,svg}`
  inside `kvantum/UnityAmbiance/` with `widgetStyle=kvantum` (Light) /
  `widgetStyle=kvantum-dark` (Dark), set `org.ambiance.unity.decoration` in
  Global Theme defaults (guarded when `--lim` is absent), and synced
  `~/.config/kdedefaults/` so System Settings switches Light/Dark/Breeze cleanly.
- **`FollowsColorScheme=true` icon wrapper themes (`scripts/generate-icon-themes.py`):**
  Added `icons/UnityAmbiance` and `icons/UnityAmbiance-Dark` inheriting
  `Yaru-dark,Yaru,breeze*` with `FollowsColorScheme=true`, original MIT square
  48×48 `start-here.svg` Unity BFB launcher icon, and `ColorScheme-Text`
  `open-menu-symbolic.svg` / `application-menu.svg`, eliminating black-on-dark
  symbolic icons in Plasma popups, system tray, and dark Dolphin/Konsole toolbars.
- **Stroke-free 9-slice Plasma 6 widget polish & KWin window shadows:**
  Replaced SVG `stroke` borders in `tile_family()` with exact-bounds filled
  1 px borders (eliminating popup edge tick marks and vanished toolbutton middle
  borders), fixed `tabbar.svgz` `north-active-tab` bottom accent underline,
  made `bar_meter_horizontal.svgz` a continuous 6 px 9-slice pill, eliminated
  the self-intersecting vertical seam in `switch.svgz`, refined `slider.svgz`
  (6 px groove + crisp `#F2F1F0` knob) and `radiobutton.svgz` (`#8C877E` ring),
  and upgraded `kdecoration_unityambiancerc` to `ShadowLarge` + `OutlineActive=true`.

## [Unreleased] — 2026-12-17 — Live visual fix pass (Phase 2)

### Fixed

- **Plasma SVG missing fills:** classed `<rect>` primitives were emitted without
  a `fill` attribute, so Qt SVG fell back to black and dark popups/controls
  rendered black with gray seam lines. Every painted primitive now resolves an
  explicit or inherited fill, and validation rejects missing fills.
- **Per-tile seam/grid strokes:** 9-slice frames were drawn as separate
  stroked rounded boxes per tile. Frames are now seamless tiles with flat
  edge-to-edge fills, rounded outward corners only, and border strokes only on
  outer edges (also applied to glowbar, dragger and switch track).
- **Dark hover/task orange boxes:** dark `ViewHover`/`ButtonHover` now resolve
  to neutral `baseAlternate`/`windowAlternate`; scrollbar and action-button
  hover are neutral; task focus/hover no longer draw stroked boxes, and active
  task/tab/progress/attention states use subtle fills with a thin orange
  inner-edge indicator stripe. Focus rings remain 2 px `focusRing`.
- **Margin hints:** top/bottom margin hints now use height and left/right
  margin hints use width matching the frame margins; shadow hints match shadow
  margins.
- **Kvantum config path:** `apply-theme.sh`, `lib.sh`, `uninstall.sh`,
  `docs/troubleshooting.md` and sandbox tests now use
  `$XDG_CONFIG_HOME/Kvantum/kvantum.kvconfig` (capital `K`), the path Kvantum
  actually reads. Previously theme selection was written to lowercase
  `kvantum/` and ignored by Kvantum, leaving Qt widgets on the old theme.

### Tests and documentation

- `scripts/validate-project.py` adds regressions for effective SVG fills,
  neutral hover CSS classes, absence of stroked task focus/hover boxes,
  accent task indicator stripes, and Kvantum path case.
- Full validation: 2231 checks PASS; sandbox lifecycle test: 78 assertions
  PASS; package tests: 20 assertions PASS; compatibility check: 0 warnings;
  repeated builds produce identical artifact hashes.
- Documented live findings and remaining live re-verification in
  `docs/implementation-status.md`, `docs/testing.md`,
  `docs/compatibility.md`, `docs/troubleshooting.md` and
  `docs/migration-map.md`.
- Live re-install check (2026-12-17): the fixed tree was re-installed and
  applied Dark at 01:28 local on PikaOS 4 / Plasma 6.7.4 Wayland (install and
  apply backups in `kde-backups/2026-12-17_01-28-15` /
  `2026-12-17_01-28-16`); all 12 installed targets hash-match this build
  (59 files per Plasma Style), and config keys select Dark. A 07:50 local
  screenshot spot-check showed the Dark wallpaper, solid dark top panel and
  dark Material titlebar without the orange outline. Package/build version in
  metadata remains `1.0.0`; this section is left Unreleased until the next
  versioned package/install cycle.

### Known limitations

- Live verification is partial: the fixed tree is installed and applied Dark,
  but the Light/Dark widget/popup/menu/dialog pass, scaling 100/125/150/200%,
  FHD/QHD/4K, multi-monitor, panel sizes, long titles, large menus, active
  window switching, splash/lockscreen and live restore/uninstall remain
  pending; the theme is not marked `Verified`.
- Kvantum live rendering is not verified yet: the uppercase config contains
  `theme=UnityAmbiance-Dark`, but `~/.config/kdeglobals [KDE] widgetStyle`
  was rewritten to `Breeze` at 01:29 after the apply (while
  `kdedefaults/kdeglobals` says `kvantum`). Re-run `./scripts/apply-theme.sh
  dark` or select Kvantum in System Settings, restart Qt apps, then check.
- Orange window borders from pre-existing Material Decoration
  (`ActiveBorderUsesAccent=true`) are not modified by `apply-theme.sh`; the
  current Dark screenshot showed no orange outline, but the external setting
  remains outside this theme's control. See `docs/troubleshooting.md`.

## [1.0.0-theme] — 2026-12-17 — Phase 2: Theme without LIM

### Added

- Shared design token set in `design/tokens/` (`colors.json`,
  `dimensions.json`, `typography.json`, `states.json`) plus contrast checker
  and report (36 pairs, 0 failures).
- KDE colour schemes `UnityAmbiance` and `UnityAmbiance-Dark` with all KDE 6
  colour groups, disabled/inactive effects, `[Colors:Header]` and
  `[Colors:Header][Inactive]`, `Icon`/`Active` extensions and `[WM]`.
- Plasma 6 Styles `UnityAmbiance6` and `UnityAmbiance6-Dark`: 56 SVGZ files
  each (43 widgets, dialogs/background, opaque/solid/translucent backgrounds,
  weather/wind-arrows), full Breeze 6.7.4-derived element-ID contract, colour
  scheme class palettes, `metadata.json`, `plasmarc`, `colors`.
- Kvantum themes `UnityAmbiance` and `UnityAmbiance-Dark`, adapted from
  GPL-3.0-or-later `KvAmbiance` with project naming, dark overrides and
  attribution in `kvantum/NOTICE.md`.
- Global Themes `org.ambiance.unity.desktop` and
  `org.ambiance.unitydark.desktop`: metadata, defaults, colour scheme copies,
  original splash QML/assets, original wallpapers at 1920×1080, 2560×1440 and
  3840×2160, previews and layout scripts.
- Original wallpapers, splash backgrounds, geometric logo, busy indicator and
  desktop mockup previews generated by `scripts/generate-assets.py`.
- Layout templates `org.ambiance.unity.classic` (Unity Classic: top panel and
  left dock) and `org.ambiance.modern` (Ambiance Modern: bottom panel) under
  `layouts/`; explicit application via `scripts/apply-layout.sh`.
- Scripts: `build.sh`, `validate.sh`, `install.sh`, `apply-theme.sh`,
  `apply-layout.sh`, `backup.sh`, `restore.sh`, `uninstall.sh`,
  `compatibility-check.sh`, plus Python generators/helpers.
- User-local installer with timestamped manifest backups, `--apply light|dark`,
  explicit `--layout`, `--lim` Phase 3 rejection, config-key rollback on
  uninstall and legacy/system protection checks.
- Isolated sandbox lifecycle test (`tests/test-install-sandbox.sh`, 78
  assertions) and package installation test (`tests/test-kpackages.sh`).
- Documentation set: architecture, design system, components, compatibility,
  installation, testing, troubleshooting, ADRs, updated status and migration
  map.

### Known limitations

- No live visual application of the theme was performed during Phase 2
  development; visual verification on the live Wayland session remains a
  manual acceptance step.
- `--lim`, forked Material Decoration, GTK3 AppMenu Wayland wiring and
  GTK4/Flatpak AppMenu support are Phase 3 work (`--lim` is rejected).
- GTK application visuals inherit the installed GTK theme; no GTK CSS theme
  is shipped in Phase 2.
- Debian packaging (`packaging/debian/`) and final release/ARM64/Pi
  verification are Phase 4 and not yet implemented.
