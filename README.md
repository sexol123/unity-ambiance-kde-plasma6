# Unity Ambiance for KDE Plasma 6

An original, installable **Unity Ambiance** desktop suite for **KDE Plasma 6** (Wayland and X11), inspired by **Ubuntu Unity 7**. It provides both **Light** and **Dark** themes from one shared design-token set:

- **Light**: warm light windows, dark graphite headers/panels, Ubuntu orange accents (or custom/neutral).
- **Dark**: warm graphite and aubergine surfaces, crisp light typography, Ubuntu orange accents (or custom/neutral).

## Highlights

- **Cross-distro one-command setup & interactive wizard (`./setup.sh`)**: Debian KDE, Ubuntu/Kubuntu, KDE neon, PikaOS, Fedora KDE, Arch/EndeavourOS/CachyOS/Manjaro, openSUSE Tumbleweed/Slowroll/Leap, plus immutable/atomic OS detection (Kinoite/Bazzite/SteamOS).
- **Two Plasma 6 Style editions**: **Modern Flat** (`UnityAmbiance6[-Dark]`) and **Classic Backlit** (`UnityAmbiance6-Classic[-Dark]`) with full 56-file Breeze 6 SVGZ contract.
- **Two distinct KDecoration3 Window Decorations** (zero duplication):
  - **Unity Ambiance** (`org.ambiance.unity.decoration`): classic accented Close button (follows KDE AccentColor / Ubuntu Orange), with button shape (**Classic Unity 7 Matte** or **Modern Flat Yaru**) configurable in System Settings KCM.
  - **Unity Ambiance Neutral** (`org.ambiance.unity.neutral.decoration`): accent-free monochrome/graphite window buttons (also toggleable per-setting via `CloseButtonUsesAccent=false`).
- **Complete Global Menu + LIM flexibility**:
  - Top-panel **Unity Global Menu** (`org.ambiance.unity.globalmenu`, plus standard `org.kde.plasma.appmenu`) with **Always**, **Maximized/Fullscreen only** (`--menu-mode unity-lim`), **Hover/Alt**, and **Maximized + Hover/Alt** modes + **Application Title Bar** (`com.github.antroids.application-title-bar`, matching Ubuntu's merged maximized top bar with `configs/application-title-bar.cfg`).
  - Titlebar **LIM** (Locally Integrated Menu) with configurable conditions: **Both (Ubuntu hybrid)**, **Unity LIM + Maximized Global Menu (`unity-lim`)**, **Global Menu only**, **LIM only**, **None**, **On hover/Alt**, **Always visible**, **Reveal title on hover**, **Hide LIM on maximized windows**, and **Show LIM on active window only**.
- **Full GTK3 & GTK4/libadwaita visual harmonisation**:
  - Dedicated, warning-free CSS overlays for GTK3 (`gtk-3.0.css`) and GTK4/libadwaita (`gtk-4.0.css`), circular Unity CSD window buttons (accented or neutral), Light/Dark sync, GTK3 Wayland AppMenu wiring, and optional user-local Flatpak GTK override (`./setup.sh --flatpak-gtk`).
- **Unity 2×2 Workspace Switcher** (`org.ambiance.unity.workspaceswitcher`) + KWin 2×2 grid / Expo setup.
- **Dynamic Accent Colours** (`--accent orange|aubergine|purple|blue|teal|green|red|amber|pink|#RRGGBB`) across Plasma, Kvantum, GTK, icons, and KWin buttons.
- **Safe backups, diagnostics (`--doctor`), restore, and complete uninstall (`--uninstall`)**: every operation creates a manifest-backed backup under `kde-backups/`.

---

## Quick Start

```bash
git clone <repo-url> unity-ambiance-plasma6
cd unity-ambiance-plasma6

# Option A: Interactive guided wizard (install, configure, doctor, restore, or uninstall)
./setup.sh

# Option B: One-command full Ubuntu Unity experience (Dark + Global Menu + LIM + 2x2 workspaces + deps)
./setup.sh --install-deps --apply dark --layout unity-classic --unity-maximized --unity-workspaces --lim

# Option C: Install theme + LIM + Global Menu WITHOUT replacing your existing panels
./setup.sh --install-deps --apply dark --menu-mode both --lim

# Option D: Neutral (no accent colour on Close button) + smart LIM (hidden when maximized)
./setup.sh --apply dark --no-button-accent --menu-mode both --hide-lim-maximized --lim

# Option E: Inspect distro dependency command without installing anything
./setup.sh --print-deps --lim
```

> **Note:** Never run `./setup.sh` with `sudo ./setup.sh`. Run as your normal user; `setup.sh` invokes `sudo` only when installing OS packages (`--install-deps`) or copying the compiled `.so` plugins into the system Qt6 plugin directory (needed on Wayland when `kwin_wayland` carries `cap_sys_nice`).

---

## Global Menu & LIM Matrix

You can freely combine top-panel **Global Menu** (`org.kde.plasma.appmenu`) and window-titlebar **LIM** via CLI flags or **System Settings → Window Decorations → Unity Ambiance → Menu and Search**:

| Goal | Command / Flags | Top Panel Global Menu | Titlebar LIM |
|---|---|---|---|
| **Ubuntu Unity hybrid (default)** | `--menu-mode both` | Enabled (horizontal) | Enabled (hover / Alt) |
| **Always-on LIM + Global Menu only when maximized** | `--menu-mode unity-lim` | Maximized / fullscreen only (`org.ambiance.unity.globalmenu`) | Always visible (hidden when maximized) |
| **Smart hybrid (zero duplication when maximized)** | `--menu-mode both --hide-lim-maximized` | Enabled (horizontal) | Unmaximized windows only |
| **Global Menu only** | `--menu-mode global` | Enabled (horizontal) | Hidden |
| **LIM only** | `--menu-mode lim` | Omitted | Enabled |
| **Standard in-window menubars** | `--menu-mode none` | Omitted | Hidden (`UBUNTU_MENUPROXY` off) |

Top-panel Global Menu visibility modifiers (`--global-menu-visibility`):
- `always`: always show active window's menu on the top panel.
- `maximized`: show on top panel ONLY when the active window is maximized or fullscreen (auto-upgrades `org.kde.plasma.appmenu` to `org.ambiance.unity.globalmenu`).
- `hover`: hide on top panel until hovered or `Alt` is held.
- `maximized-hover`: show ONLY for maximized/fullscreen windows AND reveal on hover/`Alt`.

LIM titlebar visibility modifiers (`--lim-visibility`):
- `hover` (default): authentic Unity 7 — shows window title at rest, fades in menu on hover or `Alt`.
- `always`: menu always visible in the titlebar.
- `always-caption-hover`: menu always visible; hovering reveals the full window title if shortened.
- `active-only`: menu always visible on the focused window; unfocused windows show only their title.
- `active-hover`: menu reveals on hover of the focused window only.

---

## Reconfigure, Diagnose, Restore & Uninstall

```bash
# Reconfigure variant, accent, button style, or menu/LIM mode without reinstalling
./setup.sh --configure --apply light --menu-mode both --lim-visibility hover
./setup.sh --configure --apply dark --accent blue --no-button-accent

# Diagnose environment, plugins, top panel, Kvantum, and GTK conflicts
./setup.sh --doctor

# Optional: allow Flatpak GTK3/GTK4 apps to adopt Unity Ambiance CSS
./setup.sh --flatpak-gtk

# Preview or perform a complete, safe uninstall (user files + config rollback + system LIM .so)
./setup.sh --uninstall --dry-run
./setup.sh --uninstall

# List or restore any timestamped backup
./setup.sh --restore --list
./setup.sh --restore kde-backups/YYYY-MM-DD_HH-MM-SS
```

---

## What Is Included

| Component | Variants | Location |
|---|---|---|
| KDE colour schemes | `UnityAmbiance`, `UnityAmbiance-Dark` | `colors/` |
| Plasma 6 Styles | `UnityAmbiance6[-Dark]`, `UnityAmbiance6-Classic[-Dark]` | `plasma/` |
| Kvantum themes (GPL-3.0+) | `UnityAmbiance` (Light + Dark), `UnityAmbiance-Dark` | `kvantum/` |
| Global Themes | `org.ambiance.unity[classic][dark].desktop` | `look-and-feel/` |
| LIM Window Decorations (GPL-2.0+) | `org.ambiance.unity.decoration`, `org.ambiance.unity.neutral.decoration` | `window-decoration/` |
| Aurorae top-panel button themes | `UnityAmbiance`, `-Modern`, `-Neutral`, `-Modern-Neutral` | `aurorae/` |
| Application Title Bar preset | Unity top-bar buttons + title preset | `configs/application-title-bar.cfg` |
| GTK3 & GTK4/libadwaita CSS | `UnityAmbiance`, `UnityAmbiance-Dark` (+ `neutral-buttons.css`) | `gtk/themes/` |
| Unity 2×2 Workspace Switcher | `org.ambiance.unity.workspaceswitcher` | `plasmoids/` |
| Unity Global Menu | `org.ambiance.unity.globalmenu` (+ Qt6 QML plugin) | `plasmoids/`, `window-decoration/` |
| Panel layout templates | `unity-classic`, `ambiance-modern` | `layouts/` |
| Wallpapers & Splash | 1080p / 1440p / 4K original PNGs + QML splash | `wallpapers/`, `splash/` |
| FollowsColorScheme icon wrappers | `UnityAmbiance`, `UnityAmbiance-Dark` (inheriting Yaru/Breeze) | `icons/` |
| Debian `.deb` packager | `packaging/debian/build-deb.sh` | `packaging/` |

---

## Documentation

- **Full Universal Cross-Distro Installation Guide**: [docs/installation.md](docs/installation.md)
- **Troubleshooting & Common Pitfalls**: [docs/troubleshooting.md](docs/troubleshooting.md)
- **Compatibility Matrix**: [docs/compatibility.md](docs/compatibility.md)
- **Architecture & Design System**: [docs/architecture.md](docs/architecture.md), [docs/design-system.md](docs/design-system.md)
- **Testing & Verification**: [docs/testing.md](docs/testing.md)
- **Contrast Report (WCAG 2.x)**: [docs/contrast-report.md](docs/contrast-report.md)

## Development & Testing

```bash
# Regenerate all theme assets from design/tokens/
./scripts/build.sh

# Build & run CTest on the KDecoration3 LIM decoration fork
./scripts/build-decoration.sh

# Run the entire automated validation & sandbox test suite (9 suites)
./tests/run-all.sh
```

## Licensing

Project-owned scripts, tokens, SVGs, Plasma Styles, Global Themes, wallpapers, splash artwork, and docs are **MIT** (`LICENSE`). Kvantum themes in `kvantum/` are **GPL-3.0-or-later** (`kvantum/NOTICE.md`). The forked window decoration in `window-decoration/material-decoration/` is **GPL-2.0-or-later**.
