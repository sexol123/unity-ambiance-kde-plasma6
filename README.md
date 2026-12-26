# Unity Ambiance for KDE Plasma 6

An original, installable **Unity Ambiance** desktop suite for **KDE Plasma 6** (**Plasma 6.0+** core & Unity Global Menu; **Plasma 6.3+** for the C++ KDecoration3 LIM plugin; Wayland and X11), inspired by **Ubuntu Unity 7**. It provides **4 coordinated colour & menu variants** from one shared design-token set:

- **Dark (`--apply dark`)**: warm graphite and aubergine surfaces, dark menus, crisp light typography, Ubuntu orange accents (or custom/neutral).
- **Light (`--apply light`)**: warm light windows (`#F2F1F0`), dark graphite headers/panels (`#3C3B37`), and clean **light** context/dropdown menus.
- **Light Classic (`--apply light-classic`)**: authentic Ubuntu 16.04 hybrid — warm light windows paired with dark graphite headers and **dark** context/dropdown menus.
- **Pure Light Cream (`--apply cream`)**: Radiance-inspired all-light warm cream titlebars (`#EFECE4`), light windows (`#F7F4EE`), crisp dark glyphs, and matching light GTK/Kvantum menus.

## Preview

### Unity Ambiance Desktop (Classic Backlit Dark + Global Menu & LIM)
[![Unity Ambiance Dark Desktop on KDE Plasma 6](docs/screenshots/desktop-unity-dark.png)](docs/screenshots/desktop-unity-dark.png)
*Top panel with Unity Global Menu, left classic backlit dock, Unity 7 matte controls, LIM window menubar, and Visual Configurator Setup view.*

### KDE Breeze Base + Unity Session Indicator Menu
[![KDE Breeze Base with Unity Top Panel and Unity Session Indicator](docs/screenshots/desktop-breeze-session.png)](docs/screenshots/desktop-breeze-session.png)
*Native KDE Breeze styling paired with Unity top panel, left dock, 2×2 workspace switcher, and open Unity Session Indicator menu.*

### Visual Configurator — Workflows & Ambiance Presets
[![Unity Ambiance Visual Configurator — Workflows & Ambiance Presets](docs/screenshots/configurator-ambiance-presets.png)](docs/screenshots/configurator-ambiance-presets.png)
*Live Normal/Maximized desktop preview, Ambiance Modern Flat with Hamburger LIM workflow, 10 European languages, and Apps & Integrations.*

### Visual Configurator — KDE Breeze (Native) Base
[![Visual Configurator — KDE Breeze Base & Maximized Top-Bar Controls](docs/screenshots/configurator-breeze-presets.png)](docs/screenshots/configurator-breeze-presets.png)
*KDE Breeze (Native) preset switcher (`× ⌄ ◇` Breeze top-bar buttons in maximized window mode), 6 Breeze visual themes, and live Breeze preview.*

### 2×2 Virtual Desktop Grid (Expo View)
[![Unity 2x2 Virtual Desktop Grid (Expo)](docs/screenshots/desktop-workspaces-expo.png)](docs/screenshots/desktop-workspaces-expo.png)
*KWin 2×2 Workspace Grid across 4 virtual desktops with custom aubergine/orange Unity Ambiance wallpaper.*

### Visual Configurator — Full Presets Catalog
[![Unity Ambiance Visual Configurator Presets](docs/screenshots/configurator-presets.png)](docs/screenshots/configurator-presets.png)
*Curated 18-preset grid separating desktop/menu workflows from visual colour & button styles with streaming CLI output console.*

## Highlights

- **Visual Configurator App (`./unity-ambiance-configurator` / `./setup.sh --gui`)**: zero-dependency GUI studio in **10 European languages** (`EN, RU, UK, DE, FR, ES, IT, PL, PT, NL`) with a dedicated **Setup & Install** tab (Green/Amber health indicator), **18 ready-made presets** split into **Workflow** and **Visual** categories (including **KDE Breeze** presets), live interactive Normal/Maximized desktop preview, full settings tabs (Base Visual Theme: **Unity Ambiance** vs **KDE Breeze**, font size/weight, context menu density, toolbar button arrows, dock width, Hamburger LIM, LIM overflow mode/icon/hover, launch animations, **Apps & Integrations** for Firefox/Chromium/Tray icons/LocalSend Purpose plugin), **Version & Updates** panel (GitHub release/commit check, C++/Plasma ABI drift detection, one-click **Smart Upgrade**), Plasma Shell restart confirmation dialog, copyable backup paths + safe non-baseline backup deletion, live streaming console, diagnostics, one-click backup restore, and safe uninstall.
- **Selectable Visual Base (`--theme-base ambiance|breeze`)**: choose between the default **Unity Ambiance** aesthetic (warm graphite/aubergine, Kvantum, `UnityAmbiance6` Plasma Style, Yaru-based icons & cursors) or native **KDE Breeze** (`BreezeDark`/`BreezeLight`/`BreezeClassic`, `widgetStyle=Breeze`, Breeze Plasma Style, `breeze`/`breeze-dark` icons, `breeze_cursors`, Breeze GTK3/GTK4 styling, and Breeze chevron/X window controls) while keeping **all Unity desktop features identical** (Global Menu, Titlebar LIM, `unity-classic` dock & top bar, 2×2 Expo workspaces, browser integration, fonts, and backups).
- **Single-Source Versioning, ABI Drift Detection & Smart Upgrade (`VERSION`, `./setup.sh --check-update`, `./setup.sh --upgrade`)**: tracks installed version, git commit, C++ source hash, migration epoch, and KDE Plasma / Qt6 minor ABI in `install-manifest.json` (`schemaVersion: 2`); `--upgrade` preserves all active user settings, clears stale Plasma/icon caches, removes obsolete plugins, and automatically rebuilds C++ plugins whenever C++ sources or Plasma/Qt ABI changed.
- **Cross-distro & cross-configuration support (`./setup.sh`)**: Debian KDE, Ubuntu/Kubuntu, KDE neon, PikaOS, Fedora KDE, Arch/EndeavourOS/CachyOS/Manjaro, openSUSE Tumbleweed/Slowroll/Leap, atomic/immutable OS detection (Kinoite/Bazzite/SteamOS), automatic `qdbus6`/`qdbus-qt6`/`qdbus` detection, Wayland & X11 session-aware GTK AppMenu, non-systemd `scripts/restart-plasma.sh` fallback, and graceful Plasma 6.0–6.2 fallback (`--globalmenu-only` + Aurorae).
- **Two Plasma 6 Style editions**: **Modern Flat** (`UnityAmbiance6[-Dark]`) and **Classic Backlit** (`UnityAmbiance6-Classic[-Dark]`, 52×52 3D glossy tiles with `hint-stretch-borders` and `userSpaceOnUse` gradients) with full 56-file Breeze 6 SVGZ contract.
- **Two distinct KDecoration3 Window Decorations** (zero duplication):
  - **Unity Ambiance** (`org.ambiance.unity.decoration`): classic accented Close button (follows KDE AccentColor / Ubuntu Orange), with button shape (**Classic Unity 7 Matte** or **Modern Flat Yaru**) configurable in System Settings KCM.
  - **Unity Ambiance Neutral** (`org.ambiance.unity.neutral.decoration`): accent-free monochrome/graphite window buttons (also toggleable per-setting via `CloseButtonUsesAccent=false`).
  - Automatic **Minimize / Maximize button order sync** across windowed KWin titlebars (`ButtonsOnLeft`), maximized top-panel `Application Title Bar`, and GTK3/GTK4 CSD windows.
- **Complete Global Menu + LIM flexibility**:
  - Top-panel **Unity Global Menu** (`org.ambiance.unity.globalmenu`, plus standard `org.kde.plasma.appmenu`) with **Always**, **Maximized/Fullscreen only** (`--menu-mode unity-lim`), **Hover/Alt**, and **Maximized + Hover/Alt** modes, symmetric trimmed labels, and **Application Title Bar** (`com.github.antroids.application-title-bar`).
  - Titlebar **LIM** (Locally Integrated Menu) with configurable conditions: **Both (Ubuntu hybrid)**, **Unity LIM + Maximized Global Menu (`unity-lim`)**, **Global Menu only**, **LIM only**, **None**, **On hover/Alt**, **Always visible**, **Reveal title on hover**, **Hide LIM on maximized windows**, **Show LIM on active window only**, **Hamburger LIM (`--lim-hamburger`)**, and **overflow controls** (`--lim-overflow-mode full|preserve-title`, `--lim-overflow-icon ellipsis|hamburger`, `--lim-overflow-hover`).
- **Full GTK3 & GTK4/libadwaita visual harmonisation**:
  - Dedicated, warning-free CSS overlays across all 4 variants (`gtk-3.0.css`, `gtk-4.0.css`, `neutral-buttons.css`), transparent GTK4 `popover.background` with crisp compact context menus, pure-filled GTK/Firefox symbolic window button & search icons, circular Unity CSD buttons, Light/Dark sync, GTK3 Wayland AppMenu wiring, and optional user-local Flatpak GTK override (`./setup.sh --flatpak-gtk`).
- **Optional Firefox & Chromium Browser Integration (`--firefox-mode`, `--chromium-mode`)**:
  - Cleanly integrates **Firefox / LibreWolf / Floorp / Waterfox** (`ssd` native Unity titlebar or `csd-hide-max` compact floating tabs + hidden CSD buttons when maximized/fullscreen via `userChrome.css`) and **Chromium / Google Chrome / Brave / Edge / Vivaldi / Opera** (`ssd` system titlebar via `custom_chrome_frame=false`) so maximized browser windows sit flush under the Unity top panel with zero duplicate buttons — fully reversible via `restore` or `--uninstall`.
- **Unity 2×2 Workspace Switcher** (`org.ambiance.unity.workspaceswitcher`) + KWin 2×2 grid / Expo setup + **Unity Session Indicator** (`org.ambiance.unity.session`) top-bar power/session menu.
- **Dynamic Accent Colours** (`--accent orange|aubergine|purple|blue|teal|green|red|amber|pink|#RRGGBB`) across Plasma, Kvantum, GTK, icons, and KWin buttons.
- **Safe backups, diagnostics (`--doctor`), restore, and complete uninstall (`--uninstall`)**: every operation creates a manifest-backed backup under `kde-backups/`.

---

## Quick Start
 
```bash
git clone git@github.com:sexol123/unity-ambiance-kde-plasma6.git
cd unity-ambiance-kde-plasma6

# Option A: Visual GUI Configurator (easiest for beginners — 18 presets + 10 languages + live preview)
./unity-ambiance-configurator

# Option B: Interactive terminal wizard (install, configure, doctor, restore, or uninstall)
./setup.sh

# Option C: One-command full Ubuntu Unity experience (Dark + Global Menu + LIM + 2x2 workspaces + deps)
./setup.sh --install-deps --apply dark --layout unity-classic --unity-maximized --unity-workspaces --lim

# Option D: Install theme + LIM + Global Menu WITHOUT replacing your existing panels
./setup.sh --install-deps --apply dark --menu-mode both --lim

# Option E: Neutral (no accent colour on Close button) + smart LIM (hidden when maximized)
./setup.sh --apply dark --no-button-accent --menu-mode both --hide-lim-maximized --lim

# Option F: Inspect distro dependency command without installing anything
./setup.sh --print-deps --lim
```


```bash
git clone git@github.com:sexol123/unity-ambiance-kde-plasma6.git unity-ambiance-plasma6
cd unity-ambiance-kde-plasma6

# Option A: Visual GUI Configurator (easiest for beginners — 18 presets + 10 languages + live preview)
./unity-ambiance-configurator

# Option B: Interactive terminal wizard (install, configure, doctor, restore, or uninstall)
./setup.sh

# Option C: One-command full Ubuntu Unity experience (Dark + Global Menu + LIM + 2x2 workspaces + deps)
./setup.sh --install-deps --apply dark --layout unity-classic --unity-maximized --unity-workspaces --lim

# Option D: Install theme + LIM + Global Menu WITHOUT replacing your existing panels
./setup.sh --install-deps --apply dark --menu-mode both --lim

# Option E: Neutral (no accent colour on Close button) + smart LIM (hidden when maximized)
./setup.sh --apply dark --no-button-accent --menu-mode both --hide-lim-maximized --lim

# Option F: Inspect distro dependency command without installing anything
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

LIM overflow modifiers:
- `--lim-overflow-mode full|preserve-title`: use full titlebar width (default) or reserve window title space and fold excess items into the overflow button.
- `--lim-overflow-icon ellipsis|hamburger`: choose trailing baseline-aligned `…` dots or a `☰` hamburger icon for overflowed items.
- `--lim-overflow-hover` / `--no-lim-overflow-hover`: open the overflow dropdown on hover + click (default) or click only.
- `--lim-hamburger`: collapse the entire LIM menu bar into a single compact `☰` titlebar button.

---

## Update, Reconfigure, Diagnose, Restore & Uninstall

```bash
# Check installed version, local repo, C++/Plasma ABI, and latest GitHub release/commit
./setup.sh --version
./setup.sh --check-update

# Smart upgrade: preserves your current settings, runs migrations, clears stale caches,
# and rebuilds C++ plugins automatically if C++ sources or Plasma/Qt ABI changed
./setup.sh --upgrade
./setup.sh --upgrade --pull

# Reconfigure variant, accent, button style, or menu/LIM mode without reinstalling
./setup.sh --configure --apply light --menu-mode both --lim-visibility hover
./setup.sh --configure --apply dark --accent blue --no-button-accent

# Diagnose environment, plugins, top panel, Kvantum, and GTK conflicts
./setup.sh --doctor

# Optional: install Yaru icons & cursors (via distro package or user-local ubuntu/yaru GitHub fallback)
./setup.sh --install-yaru-icons

# Optional: allow Flatpak GTK3/GTK4 apps to adopt Unity Ambiance CSS
./setup.sh --flatpak-gtk

# Optional: normalise inner margins of oversized tray icons (keeps original icons & colours by default)
./setup.sh --tray-icons                      # uniform 3 px padding, original icons (Steam, supergfxctl, NVIDIA, etc.)
./setup.sh --tray-icons --tray-padding 4     # configurable 0-5 px inner margin (0 = no padding)
./setup.sh --tray-icons=monochrome           # optional monochrome symbolic style
./setup.sh --no-tray-icons                   # revert tray tweak

# Configure Kvantum toolbar dropdown arrows (subtle 5px tarrow, hidden, or standard 9px)
./setup.sh --configure --toolbar-arrows hidden

# Optional: install LocalSend KDE Purpose Share plugin (Share -> Send with LocalSend)
./setup.sh --localsend-purpose=user
./setup.sh --no-localsend-purpose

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
| Versioning & Smart Upgrade | Single-source `VERSION`, ABI/C++ drift & GitHub update check | `VERSION`, `scripts/version-check.py`, `setup.sh` |
| Visual Configurator GUI | 18 presets (Ambiance + Breeze bases), 10 EU locales, live preview, safe backup deletion, Apps & Integrations tab, native dock icon (Firefox/Chromium), `.desktop` launcher | `unity-ambiance-configurator`, `configurator/` |
| Optional Tray Icon Tweak | Opt-in `0–5 px` optical padding (original icons preserved) or monochrome symbolic tray SVGs | `scripts/configure-tray-icons.py` |
| KDE colour schemes | `UnityAmbiance`, `UnityAmbiance-Dark`, `UnityAmbiance-Cream` | `colors/` |
| Plasma 6 Styles | `UnityAmbiance6[-Dark]`, `UnityAmbiance6-Classic[-Dark]` | `plasma/` |
| Kvantum themes (GPL-3.0+) | `UnityAmbiance`, `-Dark`, `-ClassicLight`, `-Cream` | `kvantum/` |
| Global Themes | `org.ambiance.unity[classic][dark].desktop` | `look-and-feel/` |
| LIM Window Decorations (GPL-2.0+) | `org.ambiance.unity.decoration`, `org.ambiance.unity.neutral.decoration` | `window-decoration/` |
| Aurorae top-panel button themes | `UnityAmbiance`, `-Modern`, `-Neutral`, `-Modern-Neutral` | `aurorae/` |
| Application Title Bar preset | Unity top-bar buttons (synced with KWin) + title preset | `configs/application-title-bar.cfg` |
| GTK3 & GTK4/libadwaita CSS | `UnityAmbiance`, `-Dark`, `-ClassicLight`, `-Cream` + `UnityBreeze`, `-Dark`, `-ClassicLight` (+ `neutral-buttons.css`) | `gtk/themes/` |
| LocalSend KDE Purpose plugin (GPL-2.0+) | Optional Share via LocalSend Dolphin/KDE context menu plugin | `integrations/localsend-purpose-kde/`, `scripts/configure-localsend.py` |
| Unity 2×2 Workspace Switcher | `org.ambiance.unity.workspaceswitcher` | `plasmoids/` |
| Unity Global Menu | `org.ambiance.unity.globalmenu` (+ Qt6 QML plugin) | `plasmoids/`, `window-decoration/` |
| Unity Session Indicator | `org.ambiance.unity.session` | `plasmoids/` |
| Panel layout templates | `unity-classic`, `ambiance-modern` | `layouts/` |
| Wallpapers & Splash | 1080p / 1440p / 4K original PNGs + QML splash | `wallpapers/`, `splash/` |
| FollowsColorScheme icon wrappers | `UnityAmbiance`, `UnityAmbiance-Dark` (inheriting Yaru/Breeze) | `icons/` |
| Debian `.deb` packager | `packaging/debian/build-deb.sh` | `packaging/` |

---

## Documentation

- **Full Wiki (GitHub Wiki / local markdown)**: [wiki/Home.md](wiki/Home.md)
- **Planned Features & Roadmap**: [docs/TODO.md](docs/TODO.md), [wiki/Roadmap.md](wiki/Roadmap.md)
- **Full Universal Cross-Distro Installation Guide**: [docs/installation.md](docs/installation.md)
- **Troubleshooting & Common Pitfalls**: [docs/troubleshooting.md](docs/troubleshooting.md)
- **Compatibility Matrix**: [docs/compatibility.md](docs/compatibility.md)
- **Architecture & Design System**: [docs/architecture.md](docs/architecture.md), [docs/design-system.md](docs/design-system.md)
- **Testing & Verification**: [docs/testing.md](docs/testing.md)
- **Contrast Report (WCAG 2.x)**: [docs/contrast-report.md](docs/contrast-report.md)
- **Third-Party Credits & Licenses**: [THIRD_PARTY.md](THIRD_PARTY.md)

## Development & Testing

```bash
# Regenerate all theme assets from design/tokens/
./scripts/build.sh

# Build & run CTest on the KDecoration3 LIM decoration + Unity Global Menu plugin (Plasma 6.3+)
./scripts/build-decoration.sh

# Build ONLY the standalone Unity Global Menu Qt6 QML plugin (works on Plasma 6.0+ without KDecoration3)
./scripts/build-decoration.sh --globalmenu-only

# Safely restart Plasma Shell (systemd user unit or kquitapp6/kstart fallback on non-systemd)
./scripts/restart-plasma.sh

# Run the entire automated validation & sandbox test suite (12 suites)
./tests/run-all.sh
```

## Credits & Third-Party Attribution

This suite builds upon and integrates with several open-source projects (full author, copyright, and license details in [THIRD_PARTY.md](THIRD_PARTY.md)):

- **Window Decoration & LIM (`window-decoration/material-decoration/`)**: forked from [material-decoration](https://github.com/guiodic/material-decoration) (**GPL-2.0-or-later**) — maintained and extended by **Guido Iodice (`guiodic`)**, originally created by **Vlad Zahorodnii (`zzag`)**, LIM by **Chris Holland (`Zren`)**, Qt6 port by **nicman23**, with contributions from **Zain Ahmad**, **Kai Uwe Broulik**, **Chinmoy Ranjan Pradhan**, **Hugo Pereira Da Costa**, **Martin Gräßlin**, and **KDE Developers**.
- **`libdbusmenu-qt` (`window-decoration/material-decoration/src/libdbusmenuqt/`)**: Copyright **Canonical Ltd.** (contributor: **Aurélien Gâteau**, **LGPL-2.0-or-later**).
- **Kvantum themes (`kvantum/`)**: adapted from `KvAmbiance` in [Kvantum](https://github.com/tsujan/Kvantum) by **Pedram Pourang (Tsu Jan)** (**GPL-3.0-or-later**, see [kvantum/NOTICE.md](kvantum/NOTICE.md)).
- **Optional external integrations** (not bundled): [appmenu-gtk-module-wayland](https://github.com/guiodic/appmenu-gtk-module-wayland) by **Guido Iodice (`guiodic`)** (based on `vala-panel-appmenu` / `appmenu-gtk-module` by **Konstantin Pugin (`rilian-la-te`)** & **Canonical Ltd.**), [Application Title Bar](https://store.kde.org/p/2135509) by **antroids**, [Window Buttons Applet](https://store.kde.org/p/2151931) (**Michail Vourlakos / Plasma 6 forks**), **Yaru** & **Humanity** icons and **Ubuntu Font** (**Canonical Ltd. / Ubuntu Community / Dalton Maag**).
- **Design inspiration & contract**: inspired by **Ubuntu Unity 7 & Ambiance** (**Canonical Ltd. / Ubuntu Design Team**); Plasma 6 SVGZ structure follows the **KDE Breeze 6** contract (**KDE Visual Design Group**, no Breeze artwork copied).

## Licensing

Project-owned scripts, tokens, SVGs, Plasma Styles, Global Themes, plasmoids, Visual Configurator, wallpapers, splash artwork, and docs are **MIT** ([LICENSE](LICENSE)). Kvantum themes in `kvantum/` are **GPL-3.0-or-later** ([kvantum/NOTICE.md](kvantum/NOTICE.md)). The forked window decoration in `window-decoration/material-decoration/` and the optional LocalSend Purpose integration in `integrations/localsend-purpose-kde/` are **GPL-2.0-or-later**, and `window-decoration/material-decoration/src/libdbusmenuqt/` is **LGPL-2.0-or-later**. See [THIRD_PARTY.md](THIRD_PARTY.md) for the complete attribution notice.
