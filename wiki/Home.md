# Unity Ambiance for KDE Plasma 6 — Wiki

Welcome to the official documentation wiki for **Unity Ambiance for KDE Plasma 6** — an original, installable **Ubuntu Unity 7 Ambiance** desktop suite for **KDE Plasma 6** (Wayland & X11), supporting **Light** and **Dark** themes, **Visual Configurator (10 European languages)**, **Unity Global Menu (`unity-lim`)**, **KDecoration3 LIM**, **GTK3/GTK4/libadwaita**, and **Firefox/Chromium** integration.

---

## Quick Start

```bash
git clone https://github.com/sexol123/unity-ambiance-kde-plasma6.git
cd unity-ambiance-kde-plasma6

# 1. Easiest for beginners — Visual GUI Configurator (10 presets, 10 languages, live preview)
./unity-ambiance-configurator

# 2. Interactive terminal wizard (install, reconfigure, doctor, restore, uninstall)
./setup.sh

# 3. Full one-command Ubuntu Unity Dark setup (deps + Global Menu + LIM + 2×2 workspaces)
./setup.sh --install-deps --apply dark --layout unity-classic --unity-maximized --unity-workspaces --lim
```

> **Important:** Never run `./setup.sh` with `sudo ./setup.sh`. Run as your normal user; `setup.sh` asks for `sudo` only when installing OS packages or placing `.so` plugins into system Qt6 directories for Wayland `cap_sys_nice`.

---

## Wiki Contents

| Page | Description |
|---|---|
| **[Visual Configurator](Visual-Configurator)** | Graphical studio (`./unity-ambiance-configurator`), 10 presets, 10 European languages, live Normal/Maximized preview, backups & uninstall |
| **[Installation](Installation)** | Supported distros (Debian, Ubuntu/Kubuntu, KDE neon, PikaOS, Fedora, Arch, openSUSE, Atomic OS), dependencies, Debian `.deb` packaging, restore & uninstall |
| **[Global Menu and LIM](Global-Menu-and-LIM)** | All menu modes (`both`, `unity-lim`, `global`, `lim`, `none`), Unity Global Menu visibility, LIM conditions, Application Title Bar & GTK3 AppMenu |
| **[Appearance and Customization](Appearance-and-Customization)** | Light/Dark, Modern Flat vs Classic Backlit, Neutral buttons, dynamic accents, **Context Menu Density**, **UI Font Policy**, 2×2 Expo switcher & GTK3/GTK4 |
| **[Browser Integration](Browser-Integration)** | Clean maximized titlebar/CSD integration for **Firefox / LibreWolf / Floorp** and **Chromium / Chrome / Brave / Edge / Vivaldi / Opera** |
| **[Compatibility Matrix](Compatibility-Matrix)** | KDE Plasma 6.0–6.2 vs Plasma 6.3–6.8+, Wayland & X11, `qdbus-qt6`, non-systemd `restart-plasma.sh`, Atomic OS & graceful fallbacks |
| **[Troubleshooting](Troubleshooting)** | Common pitfalls, diagnostics (`--doctor`), Wayland `cap_sys_nice`, Kvantum, Global Menu, Firefox/Chromium & recovery |
| **[Architecture and Development](Architecture-and-Development)** | Design tokens, build pipeline, 11 automated test suites (`./tests/run-all.sh`), contributing rules & third-party credits/licenses |

---

## Key Highlights

- **Two-tier KDE Plasma 6 support:** **Plasma 6.0+** for the full visual suite, Aurorae, GTK3/GTK4, Layouts, Expo Switcher, Visual Configurator & standalone `Unity Global Menu` (`--globalmenu-only`); **Plasma 6.3+** (`KDecoration3`) for the C++ LIM window decorations (`Unity Ambiance` & `Unity Ambiance Neutral`).
- **Safe by design:** Every install, apply, or layout change writes a timestamped manifest backup under `kde-backups/`. Pre-existing user files, legacy `UnityAmbiance`, system `KvAmbiance`, and system `materialdecoration.so` are never overwritten.
- **Zero-duplication menus (`--menu-mode unity-lim`):** Always-visible LIM in normal window titlebars + top-panel `org.ambiance.unity.globalmenu` shown exclusively for maximized/fullscreen windows.
