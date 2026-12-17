# Environment Baseline — Unity Ambiance for KDE Plasma 6

Audit date: 2026-12-16 (Europe/Berlin, UTC+01:00)
Phase: Phase 0 — read-only inspection. No packages installed, no configuration changed, no theme applied.

## 1. Host and operating system

| Item | Observed value |
|---|---|
| Distribution | PikaOS 4 (`ID=pika`, `VERSION_CODENAME=nest`, Debian sid base) |
| Kernel | Linux 7.3.9-pikaos `#101pika1` x86_64 |
| Host | nitro5 |
| Session | Wayland (`XDG_SESSION_TYPE=wayland`, `WAYLAND_DISPLAY=wayland-0`) |
| Desktop | KDE Plasma (`XDG_CURRENT_DESKTOP=KDE`, `DESKTOP_SESSION=pika-plasma`) |
| Plasma Shell | 6.7.4 |
| KWin | 6.7.4 (Wayland) |
| Qt | 6.10.2 |
| KF6 | 6.30.0 |
| GPUs | NVIDIA TU117M GeForce GTX 1650 Ti Mobile; AMD Renoir integrated Radeon |
| Display | 1 output: HDMI-A-1, 2560x1440 @ 143.99 Hz, scale 1, rotation 1, HDR enabled, wide colour gamut enabled, sRGB profile |

## 2. Relevant installed packages

| Package | Version |
|---|---|
| breeze | 4:6.7.4-1 |
| plasma-desktop | 4:6.7.4-2 |
| plasma-desktoptheme | 6.7.4-2 |
| plasma-workspace | 4:6.7.4-1 |
| kwin-common | 4:6.7.4-2 |
| qt6-style-kvantum | 1.1.8-1 |
| qt-style-kvantum-themes | 1.1.8-1 |
| appmenu-gtk3-module | 25.04-1+b2 |
| appmenu-gtk2-module | 24.05-1 |
| appmenu-gtk-module-common | 25.04-1+b2 |

Kvantum Manager reports 1.1.8; `kpackagetool6` reports 2.0.

## 3. Available and missing tools

Verified available:

- Build: `cmake` 4.3.4, `make`, `g++` 16.2.0 (Debian 16.2.0-3), `python3` 14.8, `git` 2.53.0, `bash`
- Plasmoid/package tools: `kpackagetool6`, `kbuildsycoca6`, `qdbus6`, `kreadconfig6`, `kwriteconfig6`
- Plasma helpers: `plasma-apply-lookandfeel`, `plasma-apply-desktoptheme`, `plasma-apply-colorscheme`, `lookandfeeltool`
- Kvantum: `kvantummanager`
- Assets/validation: `magick` (ImageMagick 7.1.2-31 Q16), `jq`, `xmllint`, `desktop-file-validate`, `dpkg-deb`, `gsettings`, `gdbus`
- Desktop utilities: `spectacle`, `systemsettings`

Not installed (verified missing):

- `ninja`, `meson`, `shellcheck`, `rsvg-convert`, `inkscape`
- `plasma-apply-style`, `plasma-apply-window-decoration`
- `gtk3-demo`, `Xvfb`, `flatpak`

Implication: Material Decoration and AppMenu CMake/Meson builds must use the available Unix Makefiles/CMake toolchain; no Inkscape/rsvg rendering pipeline is available. SVG/SVGZ editing and validation in Phase 2 must rely on direct XML/text processing and ImageMagick, and rendering behaviour still has to be tested on this host in that phase.

## 4. Current user configuration (baseline to preserve; not modified in Phase 0)

Files inspected read-only:

- `~/.config/kdeglobals`
- `~/.config/plasmarc`
- `~/.config/kwinrc`
- `~/.config/kdecoration_materialrc`
- `~/.config/Kvantum/kvantum.kvconfig`
- `~/.config/plasma-org.kde.plasma.desktop-appletsrc`
- `~/.config/ksplashrc`
- `~/.config/kcminputrc`
- `~/.config/gtk-3.0/settings.ini`
- `~/.config/gtk-4.0/settings.ini`, `colors.css`, `gtk.css`

Observed state:

| Setting | Current value |
|---|---|
| Global Theme | `org.artt.claydark.desktop` |
| Plasma Style / desktop theme | `UnityAmbiance` (user-installed old theme) |
| Widget style | `breeze` |
| Colour scheme | `ClayDark` (per `kdeglobals` sections and Look and Feel) |
| Icon theme | `Papirus-Colors` |
| Cursor | `Yaru` (size not explicitly returned by `kreadconfig6`) |
| KWin decoration | `materialdecoration`, theme `Material` |
| Titlebar buttons | left `MNE`, right `HFIAX` |
| Window border size | `Normal` |
| Kvantum theme | `Xen` |
| Wallpaper | `/usr/share/backgrounds/pika/duck_village_by_neytirix_dekbu6y.jpg` |
| GTK3 theme | `Yaru-dark`, icons `Papirus-Colors`, cursor `Yaru`, font `Noto Sans, 10` |
| GTK4 theme | `Yaru-dark`, icons `Papirus-Colors`, cursor `Yaru`, font `Noto Sans, 10` |

Active `kdecoration_materialrc` overrides (Material Decoration defaults otherwise apply, including `UseSystemColors=true`):

- `ActiveBorderUsesAccent=true`
- `ButtonSize=ButtonSmall`
- `InactiveBorderColor=0,0,0`
- `LongPressEnabled=false`
- `MenuAlwaysShow=false`
- `SearchEnabled=false`
- `ShadowSize=ShadowNone`
- `TilingPopupHoverEnabled=true`
- `UseSystemMenuFont=true`

GTK environment observed:

- `GTK_MODULES=appmenu-gtk-module-wayland`
- `UBUNTU_MENUPROXY=1`
- `~/.config/gtk-3.0/settings.ini` also contains `gtk-modules=colorreload-gtk-module:window-decorations-gtk-module:appmenu-gtk-module`
- `~/.config/gtk-4.0` exists with a colour CSS file; `/usr/lib/x86_64-linux-gnu/gtk-4.0` does not exist and no GTK4 AppMenu module is installed.

Plasma panels (current user session):

- Panel 146 (left): `org.kde.plasma.icontasks`, `org.kde.plasma.kickerdash`
- Panel 152 (bottom): `org.kde.plasma.systemtray` with child applets (including `org.kde.plasma.digitalclock` and standard tray applets)
- Desktop containments use `org.kde.plasma.folder`

Applet package layout note: `/usr/share/plasma/plasmoids` contains 17 packages (for example `icontasks`, `kickerdash`, `systemmonitor`, `activitypager`), while other applet plugins are installed as Qt plugin libraries under `/usr/lib/x86_64-linux-gnu/qt6/plugins/plasma/applets/` and/or QML under `/usr/lib/x86_64-linux-gnu/qt6/qml/`. Verified available plugin IDs include `org.kde.plasma.appmenu`, `org.kde.plasma.digitalclock`, `org.kde.plasma.systemtray`, `org.kde.plasma.kickoff`, `org.kde.plasma.panelspacer`, `org.kde.plasma.showdesktop`, `org.kde.plasma.pager`. Layout authoring can use these plugin IDs; Phase 2 must still verify each chosen applet in a test layout.

## 5. Existing upstream sources and installations

### 5.1 Material Decoration

| Item | Observed value |
|---|---|
| Source | `/home/serhii/material-decoration` |
| Remote | `https://github.com/guiodic/material-decoration.git` |
| Commit | `4670e7a8f004ba17782e688fbb9adb66aa96a989` |
| Describe | `26.11.19-4-g4670e7a` (2026-12-03) |
| Git status | clean |
| Licence | GNU GPL v2 (headers: GPL-2.0-or-later) |
| Build system | CMake, C++20, `-Wall -Werror`; requires ECM, Qt6 (Widgets, DBus, QmlIntegration, Qml), KF6 I18n |
| Plugin metadata | `src/material.json`: plugin Id `com.github.guiodic.material`, service type `org.kde.kdecoration3`, config module `materialdecoration_kcm` |
| KCM metadata | `src/kcm/materialdecoration_kcm.json`: Id `org.kde.kdecoration.material.kcm`, config file `kdecoration_materialrc` |
| Settings schema | `src/InternalSettingsSchema.kcfg`, group `Windeco`; includes `UseSystemColors` (default true), `MenusFollowDecorationColors`, border colours, title alignment, search, shadow, tiling popup, per-window exception lists |
| Tests | Test targets configured in `tests/CMakeLists.txt`, gated by `BUILD_TESTING` (currently OFF in build cache); examples: `buttonbackground`, `boxshadowhelper`, `appmenusearch`, `menumnemonics`, `menucolorssettings`, `buttonsvg`, `outlinecolor`, `tilingcontroller`, `windowstate` |
| Installed binary | `/usr/lib/x86_64-linux-gnu/qt6/plugins/org.kde.kdecoration3/materialdecoration.so`, root-owned; SHA-256 matches `/home/serhii/material-decoration/build/src/materialdecoration.so` (`a9df9d67…04eb20`) |
| Installed KCM | `/usr/lib/x86_64-linux-gnu/qt6/plugins/org.kde.kdecoration3.kcm/materialdecoration_kcm.so` |
| KWin script installed from source | `material-tiling` (`KWin/Script`) under data dir |

Material Decoration provides LIM (menu drawn in titlebar), menu search, mnemonics, tiling popup, and window state restoration. Its README notes GTK3 Wayland menu export requires the experimental `appmenu-gtk-module-wayland` module (or `GDK_BACKEND=x11`).

### 5.2 AppMenu GTK Wayland module

| Item | Observed value |
|---|---|
| Source | `/home/serhii/appmenu-gtk-module-wayland` |
| Remote | `https://github.com/guiodic/appmenu-gtk-module-wayland.git` |
| Commit | `1e7a12e838e7b6a41d0b64297b575ca953efe24a` |
| Describe | `26.11.30` (2026-11-30) |
| Git status | clean |
| Licence | GNU LGPL v3 |
| Build system | CMake and Meson; build dir contains `libappmenu-gtk-module-wayland.so` |
| Dependencies | GTK3, `libdbusmenu-gtk3`, GSettings schema compilation, D-Bus session for tests |

Installed system-wide from this source (root-owned, from earlier work):

- `/usr/lib/x86_64-linux-gnu/gtk-3.0/modules/libappmenu-gtk-module-wayland.so` (SHA-256 matches source build)
- `/etc/profile.d/appmenu-gtk-module-wayland.sh`
- `/usr/share/glib-2.0/schemas/org.appmenu.gtk-module.wayland.gschema.xml`
- Optional systemd user service `appmenu-gtk-module-wayland.service` is **not** installed.

This coexists with the distro’s X11 module:

- `/usr/lib/x86_64-linux-gnu/gtk-3.0/modules/libappmenu-gtk-module.so` (from `appmenu-gtk3-module`)
- `/usr/share/glib-2.0/schemas/org.appmenu.gtk-module.gschema.xml`

Both GSettings schemas define the same keys (`blacklist`, `whitelist`, `always-show-inner-menu`, `run-on-wayland`) under different schema IDs; `run-on-wayland` defaults to true in both. The custom product installs the optional user service only when systemd development metadata and `dbus-update-activation-environment` are detected at configure time.

## 6. Reference themes and assets

### 6.1 Old user Plasma theme: UnityAmbiance

- Path: `/home/serhii/.local/share/plasma/desktoptheme/UnityAmbiance`
- Owner: user (not owned by any dpkg package)
- Size: 117 files, 832 KB
- Metadata: legacy `metadata.desktop` (`X-KDE-PluginInfo-Name=UnityAmbiance`, author DarkBeastOfPrey, version 2.8, `X-Plasma-API=5.0`, licence listed as `GPL` without version); no `metadata.json`
- Structure: `widgets` 38 files, `dialogs` 1, `icons` 70, `opaque` 3, `translucent` 3; missing `solid/` and `weather/`
- Colours file sections: `ColorEffects:Disabled`, `ColorEffects:Inactive`, `Colors:Button`, `Colors:Selection`, `Colors:Tooltip`, `Colors:View`, `Colors:Window`, `Colors:Complementary`, `General`, `KDE`, `WM`
- Palette reference: Window `65,64,59` (`#41403B`), alternate `72,71,66` (`#484742`), Button `29,34,39` (`#1D2227`), foreground `235,235,235`, focus `220,74,38` (`#DC4A26`), hover/link `240,119,70` (`#F07746`)
- SVG validation: 115 SVG/SVGZ files parse as XML, 0 parse errors; only 1 file contains `current-color-scheme`
- Must not be modified or overwritten.

### 6.2 Installed Breeze Plasma Style contract (6.7.4)

- Path: `/usr/share/plasma/desktoptheme/default`
- Package: `plasma-desktoptheme 6.7.4-2` / `breeze 4:6.7.4-1`
- 124 files: `widgets` 43, `dialogs` 1, `icons` 66, `opaque` 3, `translucent` 4, `solid` 4, `weather` 1
- Has `metadata.json`, `plasmarc` (`[Theme] name=default`), `colors`
- SVG validation: 122 SVG/SVGZ files parse as XML, 0 parse errors; 114 files contain `current-color-scheme`
- Breeze has 5 widget files absent from the old theme: `margins-highlight.svgz`, `menubaritem.svgz`, `plasmoidheading.svgz`, `radiobutton.svgz`, `switch.svgz`; plus `solid/*` (4 files), `translucent/widgets/background.svgz`, `weather/wind-arrows.svgz`. Details are in `migration-map.md`.

### 6.3 System Kvantum theme: KvAmbiance

- Path: `/usr/share/Kvantum/KvAmbiance/` (`KvAmbiance.kvconfig` 9,661 bytes, `KvAmbiance.svg` 181,948 bytes)
- Owner: package `qt-style-kvantum-themes 1.1.8-1`
- Author field: Tsu Jan; comment "A fair clone of Ubuntu's Ambiance"
- Configuration: light theme, `left_tabs=true`, `attach_active_tab=true`, custom scrollbars/sliders/progress bars, `translucent_windows=false`, `blurring=false`; 39 Kvantum themes are installed under `/usr/share/Kvantum`
- Matching colour scheme: `/usr/share/color-schemes/KvAmbiance.colors` (also in package). Window/Button background `242,241,240` (`#F2F1F0`), View `255,255,255`, text `49,54,59` (`#31363B`), selection `220,100,52` (`#DC6434`), WM active background `60,59,55` (`#3C3B37`); sections do not include `Colors:Header`
- Licence for the theme files is not stated in the installed directory; package copyright/licence must be checked before copying or redistributing any part of `KvAmbiance`. It is a reference only in Phase 0 and is not overwritten.

### 6.4 Icons, fonts, wallpapers, cursors

- Icon themes available: `Papirus`, `Papirus-Colors`, `Papirus-Dark`, `ePapirus`, `Yaru` variants, `breeze`, `breeze-dark`, `breeze_cursors`, `Adwaita`, `hicolor`, and others.
- Cursor theme currently `Yaru`; `breeze_cursors` and `breeze` are also installed.
- Fonts include `Noto Sans`, `Ubuntu`, `DejaVu Sans`, `DejaVu Sans Mono`, `FiraCode Nerd Font`; `fc-match sans-serif` resolves to Noto Sans.
- Wallpapers in `/usr/share/wallpapers` include Pika, Bamboo, Clay, North, Yaru-Montain, and others; no project-owned wallpaper exists yet.

## 7. Scope constraints recorded for later phases

- Project root: `/home/serhii/Projects/unity-ambiance-plasma6` (currently contains only the four Phase 0 documents after this audit).
- New package IDs: `UnityAmbiance6` and `UnityAmbiance6-Dark`; Global Themes `org.ambiance.unity.desktop` and `org.ambiance.unitydark.desktop`.
- Do not touch `/home/serhii/.local/share/opencode/worktree/398ff0/brave-moon` or `/home/serhii/Plan.odt`.
- Do not modify the existing `UnityAmbiance` user theme, the system `materialdecoration` plugin/KCM/`kdecoration_materialrc`, system `KvAmbiance`, or existing AppMenu system files unless a later phase is explicitly authorized.
- Planned installer split: `install.sh`, `--apply light|dark`, `--lim`, `--layout`; layout only changed with explicit `--layout`; backups under `kde-backups/YYYY-MM-DD_HH-MM-SS/` with `manifest.json`; safe `restore.sh` / `uninstall.sh`.
