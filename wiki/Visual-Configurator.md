# Visual Configurator

The **Unity Ambiance Configurator** is a zero-dependency graphical studio built with Python 3's standard library. It works immediately on a fresh Plasma 6 desktop before installing any extra packages, and also installs a **Unity Ambiance Configurator** launcher into your KDE Application Launcher (Dash).

## Launching

```bash
./unity-ambiance-configurator
# or:
./setup.sh --gui
```

Useful options:
- `--port <N>` — bind to a specific localhost port instead of an automatic free port.
- `--no-open` — print the localized URL (`http://127.0.0.1:<port>/`) without launching a browser automatically.

The server binds strictly to `127.0.0.1` and protects every API call with a per-session `X-Unity-Token`.

---

## 10 European Languages

The UI, preset descriptions, terminal startup banner, and `.desktop` launcher ship in **10 languages** (auto-detected from `$LANG`, switchable live in the header):
- **EN** English · **RU** Русский · **UK** Українська · **DE** Deutsch · **FR** Français · **ES** Español · **IT** Italiano · **PL** Polski · **PT** Português · **NL** Nederlands

---

## Tabs & Capabilities

### 1. Presets (10 One-Click Profiles)
Click any card to load a complete configuration and inspect it immediately in the **Live Desktop Preview** (toggle **Normal Window** vs **Maximized**):
- **Unity LIM + Maximized Global Menu** (`unity-lim` — zero menu duplication)
- **Ubuntu Unity 7 Classic Dark** & **Classic Light** (3D backlit tiles, matte buttons)
- **Modern Flat Dark** & **Modern Flat Light** (Yaru circular controls)
- **Neutral Monochrome** (accent-free graphite Close button)
- **Aubergine Studio**, **Global Menu Focus**, **Ambiance Modern (Bottom Panel)**, and **Standard Windows**

### 2. Appearance
- **Colour Variant:** Dark / Light
- **Plasma 6 Style Edition:** Modern Flat / Classic Backlit / Legacy
- **Window Control Buttons:** Modern Flat (Yaru) / Classic Unity 7 (Matte) + **Neutral Close button** toggle
- **Accent Colour:** 9 curated presets or custom `#RRGGBB` picker
- **Context Menu Density & UI Font:**
  - Menu item padding: **Comfortable (5 px, Breeze-like)**, **Compact (2 px, Unity 7 / KvAmbiance)**, or **Spacious (8 px)**
  - UI Font Policy: **Ubuntu 10 pt**, **Keep existing KDE & GTK fonts**, or **Noto Sans 10 pt**

### 3. Menus & LIM
- Menu Architecture (`unity-lim`, `both`, `global`, `lim`, `none`)
- Top-panel Global Menu visibility (`always`, `maximized`, `hover`, `maximized-hover`)
- Titlebar LIM visibility (`hover`, `always`, `always-caption-hover`, `active-only`, `active-hover`)
- Hide LIM when maximized & sync full Application Title Bar preset

### 4. Panels & System
- Panel layout (`Keep existing panels`, `Unity Classic`, `Ambiance Modern`), maximized merge & 2×2 Expo workspaces
- C++ `--lim` & Global Menu plugin options (auto-adapts on Plasma 6.0–6.2)
- GTK3 & GTK4/libadwaita harmonisation + one-click Flatpak GTK CSS toggle
- **Browsers (Firefox & Chromium):** per-browser titlebar/CSD mode + instant **Apply Browser Settings Now** button
- Distro dependencies (`--install-deps`), optional GTK3 Wayland AppMenu build, and optional `humanity-icon-theme`

### 5. Backups & Uninstall
- **Live System Status** grid + full `--doctor` diagnostics
- **Timestamped Backups** with **Preview (`--dry-run`)** and **Restore** buttons
- **Safe Complete Uninstall** with dry-run preview and graphical KDE `kdialog --password` askpass (`configurator/askpass.sh`) for system-level steps
- Header utilities: **Reload KWin**, **Restart Plasma** (systemd & non-systemd safe), and **CLI Command Preview** with Copy button
