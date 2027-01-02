# Visual Configurator

The **Unity Ambiance Configurator** is a zero-dependency graphical studio built with Python 3's standard library. It works immediately on a fresh Plasma 6 desktop before installing any extra packages, and also installs a **Unity Ambiance Configurator** launcher into your KDE Application Launcher (Dash).

![Unity Ambiance Visual Configurator — Presets Studio](../docs/screenshots/configurator-presets.png)

## Launching

```bash
./unity-ambiance-configurator
# or:
./setup.sh --gui
```

Useful options:
- `--port <N>` — bind to a specific localhost port instead of an automatic free port.
- `--browser auto|firefox|chromium` — choose the standalone chromeless browser engine (default `auto` prefers Firefox/Gecko so Wayland & X11 docks display the dedicated Configurator icon natively, falling back to Chromium-family browsers).
- `--no-browser` — print the localized URL (`http://127.0.0.1:<port>/unity-ambiance-configurator`) without launching a browser window automatically.

The server binds strictly to `127.0.0.1` and protects every API call with a per-session `X-Unity-Token`.

---

## 10 European Languages

The UI, preset descriptions, terminal startup banner, and `.desktop` launcher ship in **10 languages** (auto-detected from `$LANG`, switchable live in the header):
- **EN** English · **RU** Русский · **UK** Українська · **DE** Deutsch · **FR** Français · **ES** Español · **IT** Italiano · **PL** Polski · **PT** Português · **NL** Nederlands

---

## Tabs & Capabilities

### 1. Setup & Install (Component Health Check)
- Green / Amber setup readiness indicator checking theme installation, C++ KDecoration3 LIM plugin, Unity Global Menu QML plugin, GTK3/GTK4 CSS, and optional Humanity icons.
- One-click **Install / Update Suite** plus dependency, GTK3 Wayland AppMenu, and Humanity icon helpers.

### 2. Presets (20 One-Click Profiles)
Split into **Desktop & Menu Workflows** and **Visual & Colour Themes** (visual presets preserve your active menu/panel workflow, switched cleanly between **Unity Ambiance (Kvantum)** and **KDE Breeze (Native)** bases). Click any card to inspect it immediately in the **Live Desktop Preview** (toggle **Normal Window** vs **Maximized**):
- **Workflows (8):** Unity LIM + Maximized Global Menu (`unity-lim`), Ubuntu 26.10 Desktop (Native + Right Controls), Ubuntu 26.10 Modern + Titlebar LIM (Hybrid), Global Menu + Hamburger LIM (`☰`), Ubuntu Unity 7 Classic Dark, Pure Global Menu, Ambiance Modern (Bottom Panel), Traditional Menus.
- **Visual Themes (12):** 6 Unity Ambiance/Kvantum profiles (Modern Flat Dark, Ambiance Light, Pure Light Cream, Classic Light, Neutral Dark, Classic Backlit) + 6 KDE Breeze profiles (Breeze Dark, Breeze Light, Breeze Twilight, Breeze Neutral Dark, Breeze Light Teal, Breeze Unity Orange).

### 3. Appearance
- **Colour Variant:** Dark / Light (light menus) / Light Classic (dark menus) / Pure Light Cream (Radiance)
- **Plasma 6 Style Edition:** Modern Flat / Classic Backlit (52×52 3D glossy tiles) / Legacy
- **Window Control Buttons:** Modern Flat (Yaru) / Classic Unity 7 (Matte) / KDE Breeze + **Window button placement (Left / Right / Auto)** + **Neutral Close button** toggle
- **Accent Colour:** 9 curated presets or custom `#RRGGBB` picker
- **Context Menu Density, Typography & Animations:**
  - Menu item padding: **Comfortable**, **Compact**, or **Spacious** (applied across Kvantum and GTK3/GTK4)
  - UI Font Policy: **Ubuntu**, **Keep existing KDE & GTK fonts**, or **Noto Sans**, plus **Font Size (8–14 pt)** and **Font Weight (Light / Regular / Medium / Bold)**
  - Native KDE app launch & window animation (`keep`, `bounce`, `glide`, `blink`, `none`)

### 4. Menus & LIM
- Menu Architecture (`unity-lim`, `both`, `global`, `lim`, `none`)
- Top-panel Global Menu visibility (`always`, `maximized`, `hover`, `maximized-hover`)
- Titlebar LIM visibility (`hover`, `always`, `always-caption-hover`, `active-only`, `active-hover`), **Hamburger LIM (`☰`)**, **LIM Overflow Mode (`Full width` vs `Preserve window title`)**, **Overflow Icon (`…` vs `☰`)**, and **Hover-to-open overflow dropdown**
- Hide LIM when maximized & sync full Application Title Bar preset

### 5. Panels & System
- Panel layout (`Keep existing panels`, `Unity Classic`, `Ambiance Modern`), **Left Dock Size (40–64 px, default 52 px)**, maximized merge & 2×2 Expo workspaces
- C++ `--lim` & Global Menu plugin options (auto-adapts on Plasma 6.0–6.2)
- GTK3 & GTK4/libadwaita harmonisation + one-click Flatpak GTK CSS toggle
- **Browsers (Firefox & Chromium):** per-browser titlebar/CSD mode + instant **Apply Browser Settings Now** button
- **System Tray Icon Padding & Alignment (Optional Tweak):** opt-in user-local toggle (`--tray-icons[=padding|monochrome]`, `--tray-padding 0..5`, `--no-tray-icons`) that normalises inner margins of oversized tray/status icons (Steam, `supergfxctl` `[H]`, NVIDIA, Remmina, Flatpak/user `hicolor` & live D-Bus tray apps) while preserving original icons & colours by default (plus optional monochrome mode and `0 px` no-padding option), without touching 48/64 px dock icons

### 6. Backups, Updates & Uninstall
- **Version & Updates card** (plus header version/update badges): displays repository version/commit, installed version, Plasma/Qt ABI health, on-demand **Check for Updates** (GitHub Releases/tags/commits), and one-click **Smart Upgrade** (preserves settings, runs migrations, auto-rebuilds C++ plugins if needed)
- **Live System Status** grid + full `--doctor` diagnostics
- **Timestamped Backups** with **Copy Full Path**, **Preview (`--dry-run`)**, and **Restore** buttons
- **Safe Complete Uninstall** with dry-run preview and graphical KDE `kdialog --password` askpass (`configurator/askpass.sh`) for system-level steps
- Header utilities: **Reload KWin**, **Restart Plasma** (with post-apply confirmation modal), and **CLI Command Preview** with Copy button
