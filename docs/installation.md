# Universal Installation Guide — Unity Ambiance for KDE Plasma 6

This guide covers universal installation, configuration, multi-distro dependency
setup, Global Menu / LIM combinations, GTK3 & GTK4/libadwaita theming, safe
rollback, and complete uninstallation across **KDE Plasma 6** Linux
distributions.

All core installer scripts under `scripts/` are **user-local** (no `sudo`, no
`/usr` writes). The root `./setup.sh` script wraps dependency installation,
Wayland `cap_sys_nice` system plugin installation, interactive setup,
diagnostics (`--doctor`), and complete uninstallation (`--uninstall`).

---

## 1. Supported Distributions & Dependencies

### Requirements
- **KDE Plasma 6.0+** (Qt 6.6+, KF 6.0+) for the full visual suite, Aurorae button themes, GTK3/GTK4 CSS, Layouts, Workspace Switcher, Visual Configurator, and standalone **Unity Global Menu** (`--globalmenu-only`).
- **KDE Plasma 6.3+** (Qt 6.7+, KF 6.8+, `KDecoration3`) for the C++ `--lim` window decorations (`Unity Ambiance` & `Unity Ambiance Neutral`; contract validated on Plasma 6.7.4 / Qt 6.10 / KF6 6.30, with compile-time guards for 6.3–6.8+). On Plasma 6.0–6.2, `./setup.sh` automatically falls back to `--globalmenu-only` + Aurorae without failing.
- **Wayland** or **X11** session (session-aware GTK3 AppMenu handling; works with `qdbus6`, `qdbus-qt6`, or `qdbus`, and both systemd and non-systemd init systems via `scripts/restart-plasma.sh`).
- **Python 3** (standard library for install/apply/Visual Configurator; Pillow only if regenerating assets via `scripts/build.sh`)
- **Optional (recommended)**: Qt6 Kvantum (`libkvantum.so`), Yaru icon/cursor theme, Humanity fallback icons (`--install-humanity-icons`), Ubuntu font
- **For `--lim` window decoration (Plasma 6.3+)**: CMake, C++20 compiler, Qt6/KF6/KDecoration3 & Wayland protocol dev headers (standalone `--globalmenu-only` requires only `ECM` + `Qt6`)
- **For maximized top-panel window buttons (`--unity-maximized`)**: Plasma 6 applet [Application Title Bar](https://store.kde.org/p/2135509) (`com.github.antroids.application-title-bar`) installed via **Right-click Panel → Add Widgets → Get New Widgets**

### Automatic Dependency Installation (`--install-deps`)

You can inspect the exact package command for your distro before running anything:

```bash
./setup.sh --print-deps               # Theme + Kvantum + Icons/Fonts only
./setup.sh --print-deps --lim         # Include CMake/Qt6/KF6/KDecoration3 build deps
./setup.sh --print-deps --lim --build-gtk-appmenu  # Also include GTK3 Wayland AppMenu build deps
```

Or let `./setup.sh --install-deps ...` install them automatically.

### Per-Distribution Package Commands

#### Debian 13+ / Kubuntu 24.10+ / Ubuntu (Plasma 6) / KDE neon / PikaOS 4 / Tuxedo OS
```bash
sudo apt-get update && sudo apt-get install -y \
  python3 python3-pil qt6-style-kvantum qt-style-kvantum-themes \
  cmake g++ extra-cmake-modules gettext \
  qt6-base-dev qt6-declarative-dev libkdecorations3-dev \
  libkf6config-dev libkf6configwidgets-dev libkf6coreaddons-dev \
  libkf6guiaddons-dev libkf6i18n-dev libkf6iconthemes-dev \
  libkf6windowsystem-dev libkf6widgetsaddons-dev libkf6kcmutils-dev \
  plasma-wayland-protocols wayland-protocols libwayland-dev
# Optional visual packages (fonts-ubuntu may require non-free on stock Debian):
sudo apt-get install -y yaru-theme-icon fonts-ubuntu
# Optional for GTK3 Wayland AppMenu module build:
sudo apt-get install -y git meson ninja-build pkg-config libgtk-3-dev libdbusmenu-gtk3-dev
```

#### Fedora KDE Spin (40 / 41 / 42+) / Nobara / Ultramarine
```bash
sudo dnf install -y \
  python3 python3-pillow kvantum yaru-icon-theme \
  cmake gcc-c++ extra-cmake-modules gettext \
  qt6-qtbase-devel qt6-qtdeclarative-devel kdecoration-devel \
  kf6-kconfig-devel kf6-kconfigwidgets-devel kf6-kcoreaddons-devel \
  kf6-kguiaddons-devel kf6-ki18n-devel kf6-kiconthemes-devel \
  kf6-kwindowsystem-devel kf6-kwidgetsaddons-devel kf6-kcmutils-devel \
  plasma-wayland-protocols-devel wayland-protocols-devel wayland-devel
# Optional Ubuntu font (may require RPM Fusion / COPR on some Fedora versions):
sudo dnf install -y ubuntu-family-fonts || true
# Optional for GTK3 Wayland AppMenu module build:
sudo dnf install -y git meson ninja-build pkgconf-pkg-config gtk3-devel libdbusmenu-gtk3-devel
```

#### Arch Linux / EndeavourOS / CachyOS / Manjaro / Garuda (KDE)
```bash
sudo pacman -S --needed \
  python python-pillow kvantum ttf-ubuntu-font-family \
  cmake gcc extra-cmake-modules gettext qt6-base qt6-declarative \
  kdecoration kconfig kconfigwidgets kcoreaddons kguiaddons ki18n \
  kiconthemes kwindowsystem kwidgetsaddons kcmutils \
  plasma-wayland-protocols wayland-protocols wayland
# Optional Yaru icons (AUR): yay -S yaru-icon-theme
# Optional for GTK3 Wayland AppMenu module build:
sudo pacman -S --needed git meson ninja pkgconf gtk3 libdbusmenu-gtk3
```

#### openSUSE Tumbleweed / Slowroll / Leap (KDE)
```bash
sudo zypper install \
  python3 python3-Pillow kvantum-manager kvantum-qt6 \
  cmake gcc-c++ extra-cmake-modules gettext-tools \
  qt6-base-devel qt6-declarative-devel kdecoration6-devel \
  kf6-kconfig-devel kf6-kconfigwidgets-devel kf6-kcoreaddons-devel \
  kf6-kguiaddons-devel kf6-ki18n-devel kf6-kiconthemes-devel \
  kf6-kwindowsystem-devel kf6-kwidgetsaddons-devel kf6-kcmutils-devel \
  plasma-wayland-protocols-devel wayland-protocols-devel wayland-devel
# Optional visual packages:
sudo zypper install ubuntu-fonts yaru-icon-theme || true
# Optional for GTK3 Wayland AppMenu module build:
sudo zypper install git meson ninja pkg-config gtk3-devel libdbusmenu-gtk3-devel
```

#### Atomic / Immutable Distros (Fedora Kinoite, Bazzite, SteamOS)
- `./setup.sh` automatically detects `/run/ostree-booted` and atomic OS variants.
- All user-local theme assets (Plasma Style, Colours, Global Themes, Kvantum, GTK3/GTK4 CSS, Wallpapers, Icons, Aurorae, Layouts, Workspace Switcher) install cleanly into `~/.local/share/` and `~/.config/` with **no `/usr` writes**.
- For Kvantum, layer `kvantum` via `rpm-ostree install kvantum` (or use KDE Breeze style).
- For the C++ `--lim` KDecoration3 plugin on atomic systems where `kwin_wayland` carries `cap_sys_nice`, either build in a matching distrobox/toolbox and layer the `.so` files, or run `./setup.sh --apply dark --layout unity-classic` without `--lim` (using top-panel Global Menu + Aurorae/Breeze decoration).

---

## 2. Visual Configurator, Guided Wizard & One-Command CLI

### Visual Configurator App (Easiest for Beginners)
Launch the zero-dependency GUI configurator (works out of the box with Python 3 even before installing dependencies, supports **10 European languages** — English, Russian, Ukrainian, German, French, Spanish, Italian, Polish, Portuguese, Dutch — and installs a **Unity Ambiance Configurator** entry into your KDE Application Launcher):

```bash
./unity-ambiance-configurator
# or:
./setup.sh --gui
```

The terminal prints a localized link (`http://127.0.0.1:<port>/`) and opens your default browser automatically (or pass `--no-browser` / `--port <N>`). It provides:
- **20 one-click presets** (split into Workflow and Visual categories, covering **Unity Ambiance**, **Ubuntu 26.10**, and **KDE Breeze** bases, plus `unity-lim`: always-on LIM + Global Menu only for maximized/fullscreen windows)
- **Live Normal / Maximized desktop preview** that updates in real time
- Full controls for colours, accents, buttons, Neutral mode, menus/LIM, layouts, 2×2 workspaces, GTK3/GTK4, Flatpak, dependencies, and Humanity icons
- Live streaming console, diagnostics, timestamped backup restore, and safe complete uninstall (with dry-run preview and graphical KDE `kdialog` password prompt for system-level steps)

### Interactive Terminal Wizard
Simply run `./setup.sh` in a terminal (or `./setup.sh --interactive`):

```bash
./setup.sh
```

The wizard lets you choose:
1. Install & apply Unity Ambiance
2. Reconfigure an existing installation (Light/Dark, Flat/Classic, Accent, Neutral/Accented buttons, Global Menu & LIM mode)
3. Run diagnostics (`--doctor`)
4. Restore a backup
5. Complete safe uninstall

### Common CLI Presets

```bash
# 1. Full Ubuntu Unity 7 Dark setup (deps + Global Menu + LIM + 2x2 workspaces + maximized merge)
./setup.sh --install-deps --apply dark --layout unity-classic --unity-maximized --unity-workspaces --lim

# 2. Classic Ambiance Light (light windows, dark top panel, Classic 3D backlit dock)
./setup.sh --install-deps --apply light --style classic --layout unity-classic --lim

# 3. Neutral (no orange/accent colour on Close button) + Modern Flat style
./setup.sh --apply dark --no-button-accent --lim

# 4. Keep existing panels, only install & apply theme + GTK + LIM
./setup.sh --apply dark --lim

# 5. Custom accent colour (orange, aubergine, purple, blue, teal, green, red, amber, pink, or #RRGGBB)
./setup.sh --apply dark --accent aubergine --lim

# 6. Include optional GTK3 Wayland AppMenu module build (for GIMP/Inkscape/etc. Global Menu & LIM)
./setup.sh --install-deps --build-gtk-appmenu --apply dark --layout unity-classic --lim

# 7. Install optional humanity-icon-theme (silences Yaru's fallback log on Debian/Ubuntu/PikaOS)
./setup.sh --install-humanity-icons
```

---

## 3. Window Decorations & Button Styles

Installing with `--lim` provides **two distinct KDecoration3 plugins** in **System Settings → Colors & Themes → Window Decorations** (zero duplication):

1. **Unity Ambiance** (`org.ambiance.unity.decoration`): Ubuntu Unity titlebar with accented Close button (follows KDE AccentColor / Ubuntu Orange).
2. **Unity Ambiance Neutral** (`org.ambiance.unity.neutral.decoration`): identical Unity Ambiance titlebar & LIM features with a **neutral graphite Close button** (no accent colour).

Click the **Configure** (pencil) icon on either decoration to customize:
- **Window button style**: `Classic Unity 7 (Matte)` vs `Modern Flat (Yaru)`
- **Use accent color for Close button**: toggle accent on/off
- **Menu and Search** tab: full LIM visibility controls (see Section 4)

Matching top-panel **Aurorae** button themes for `com.github.antroids.application-title-bar` are installed automatically in `~/.local/share/aurorae/themes/`:
- `UnityAmbiance` (Classic matte, accented)
- `UnityAmbiance-Modern` (Modern flat, accented)
- `UnityAmbiance-Neutral` (Classic matte, neutral)
- `UnityAmbiance-Modern-Neutral` (Modern flat, neutral)

---

## 4. Global Menu & LIM Combinations

Unity Ambiance supports every combination of **top-panel Global Menu** (`org.kde.plasma.appmenu`) and **window-titlebar LIM** (Locally Integrated Menu):

| Mode flag | Top-panel Global Menu | Titlebar LIM | Best for |
|---|---|---|---|
| `--menu-mode both` *(default)* | Yes (horizontal bar) | Yes | Authentic Ubuntu Unity hybrid (especially with `BorderlessMaximizedWindows=true`) |
| `--menu-mode unity-lim` | **Maximized / fullscreen windows only** (`org.ambiance.unity.globalmenu`) | **Always visible** (hidden when maximized) | Zero duplication: unmaximized windows use LIM in titlebar, maximized windows move menu into the top panel |
| `--menu-mode both --hide-lim-maximized` | Yes (horizontal bar) | Unmaximized windows only | Zero menu duplication even when maximized windows keep titlebars |
| `--menu-mode global` | Yes (horizontal bar) | Disabled (`HideApplicationMenu=true`) | Classic top-panel Global Menu only, clean window titlebars |
| `--menu-mode lim` | Omitted from top panel | Yes | Menus strictly inside window titlebars |
| `--menu-mode none` | Omitted from top panel | Disabled (`UBUNTU_MENUPROXY` off) | Standard in-window menubars |

### Top-Panel Global Menu Visibility (`--global-menu-visibility`)

| Value | Behaviour |
|---|---|
| `always` | Always display the active application's menu bar in the top panel |
| `maximized` | Display in top panel **only when the active window is maximized or fullscreen** (collapses to 0 px for normal windows; automatically upgrades `org.kde.plasma.appmenu` to `org.ambiance.unity.globalmenu`) |
| `hover` | Hidden until mouse hovers the menu zone on the top panel or `Alt` is held |
| `maximized-hover` | Combines `maximized` + `hover` |

### LIM Titlebar Visibility Conditions (`--lim-visibility`)

| Value | Behaviour |
|---|---|
| `hover` *(default)* | Authentic Unity 7: shows window title normally; reveals menu on titlebar hover or `Alt`. |
| `always` | Menu is always visible in the titlebar. |
| `always-caption-hover` | Menu is always visible; hovering reveals the full window title when shortened. |
| `active-only` | Menu is always visible on the focused window; unfocused windows show only their title. |
| `active-hover` | Menu appears on hover of the focused window only. |

### Top-Panel Application Title Bar Preset (`buttons.cfg`)

The Unity Classic layout places widgets on the 24 px top bar in exact Ubuntu Unity order:
```text
[Application Title Bar (Close/Min/Max + Title)] [Global Menu] [Spacer] [System Tray] [Digital Clock]
```

If you install [Application Title Bar](https://store.kde.org/p/2135509) (`com.github.antroids.application-title-bar`), the project ships a ready-to-import preset at `configs/application-title-bar.cfg` and applies it automatically with `--layout unity-classic --unity-maximized` (or to an existing panel with `--full-topbar-preset`).

---

## 5. GTK3, GTK4 / libadwaita & Flatpak Apps

During `--apply light|dark`, Unity Ambiance automatically harmonises GTK3 and GTK4/libadwaita apps (opt-out: `--no-gtk`):

- **GTK3** (`~/.config/gtk-3.0/gtk.css` + `settings.ini`): imports token-derived `gtk-3.0.css` with flat dark graphite headerbars, circular Unity CSD Close/Min/Max buttons, menus, popovers, sidebars, tabs, switches, scrollbars, and focus rings; syncs `gtk-application-prefer-dark-theme`, `gtk-decoration-layout=close,minimize,maximize:`, font, icons, and cursor.
- **GTK4 & libadwaita** (`~/.config/gtk-4.0/gtk.css` + `settings.ini`): imports a dedicated, parser-clean `gtk-4.0.css` defining all libadwaita color variables (`window_bg_color`, `view_bg_color`, `headerbar_bg_color`, `sidebar_bg_color`, `card_bg_color`, `popover_bg_color`, `accent_bg_color`, etc.) and circular `windowcontrols > button` styling.
- **Neutral GTK buttons**: passing `--no-button-accent` also imports `neutral-buttons.css` so GTK CSD Close buttons match `Unity Ambiance Neutral`.
- **Flatpak GTK apps**: sandboxed Flatpak apps cannot read `~/.config/gtk-{3.0,4.0}` by default. Enable read-only access with:
  ```bash
  ./setup.sh --flatpak-gtk
  # Revert anytime:
  ./setup.sh --unflatpak-gtk
  ```
- **GTK3 AppMenu (Global Menu & LIM for GTK3 apps)**: pass `--build-gtk-appmenu` to build and install [appmenu-gtk-module-wayland](https://github.com/guiodic/appmenu-gtk-module-wayland). The session env script (`~/.config/plasma-workspace/env/unity-ambiance.sh`) is session-aware: on **Wayland** it drops conflicting X11 `appmenu-gtk-module` entries and enables `appmenu-gtk-module-wayland` + `UBUNTU_MENUPROXY=1`; on **X11** (`XDG_SESSION_TYPE=x11`) it drops `appmenu-gtk-module-wayland` and preserves/enables X11 `appmenu-gtk-module`.

### Optional Browser Integration (Firefox & Chromium)

Browsers using Client-Side Decorations (CSD) normally keep their own window buttons inside the tab bar even when maximized under `BorderlessMaximizedWindows=true`. You can opt into clean, reversible browser integration via CLI or the Visual Configurator (**Apps & Integrations → Browsers**):

```bash
# Firefox: native Unity KWin titlebar (disappears cleanly when maximized; zero duplicate buttons)
./setup.sh --configure --firefox-mode ssd

# Firefox: keep compact tabs-in-titlebar when floating, hide CSD buttons ONLY when maximized/fullscreen (userChrome.css)
./setup.sh --configure --firefox-mode csd-hide-max

# Chromium / Chrome / Brave / Edge / Vivaldi / Opera: enable system Unity titlebar (close browser first!)
./setup.sh --configure --chromium-mode ssd

# Revert browser tweaks anytime (also reverted automatically by ./setup.sh --uninstall)
./setup.sh --configure --firefox-mode restore --chromium-mode restore
```

---

## 6. Reconfiguration, Diagnostics, Backup, Restore & Uninstall

### Quick Reconfigure (no full reinstall)
```bash
./setup.sh --configure --apply light --menu-mode both --lim-visibility hover
./setup.sh --configure --apply dark --accent teal --no-button-accent --hide-lim-maximized
```

### Diagnostics (`--doctor`)
```bash
./setup.sh --doctor
```
Checks Plasma/Qt versions, Kvantum Qt6 plugin, Yaru icons & Ubuntu font, `kwin_wayland` `cap_sys_nice` vs system plugin status, `kwinrc` decoration & `BorderlessMaximizedWindows`, top-panel applets, GTK3/GTK4 CSS status, and X11 `appmenu-gtk-module` conflicts.

### Backups & Exact Rollback
Every install, apply, and layout operation writes a timestamped backup with `manifest.json` under `kde-backups/YYYY-MM-DD_HH-MM-SS/`:

```bash
./setup.sh --restore --list
./setup.sh --restore kde-backups/YYYY-MM-DD_HH-MM-SS --dry-run
./setup.sh --restore kde-backups/YYYY-MM-DD_HH-MM-SS
```

### Complete Safe Uninstall
```bash
./setup.sh --uninstall --dry-run   # preview everything that will be removed/restored
./setup.sh --uninstall             # remove user files + restore configs + remove system LIM .so
```

`--uninstall` removes only project-owned files, restores pre-existing user files and KDE/GTK/top-bar/workspace config keys to their pre-install values, removes project-owned system Qt6 `.so` files (never touching system Material Decoration or Breeze), and preserves `kde-backups/` and any legacy `~/.local/share/plasma/desktoptheme/UnityAmbiance` theme.

### Restarting Plasma Shell Safely
If you want to reload Plasma Shell after changing panels or plugins without logging out, use the included helper (supports both systemd user sessions and non-systemd distros such as Gentoo OpenRC, Void, Artix, or Devuan):

```bash
./scripts/restart-plasma.sh
```

---

## 7. Debian `.deb` Package Build

```bash
./packaging/debian/build-deb.sh
# Produces packaging/dist/unity-ambiance-plasma6_1.5.4_all.deb
```
