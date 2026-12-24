# Compatibility Matrix

Unity Ambiance is engineered to work reliably across **KDE Plasma 6.0 through 6.8+**, Wayland and X11, systemd and non-systemd distributions, and atomic/immutable operating systems.

---

## Minimum KDE Plasma 6 Versions

| Tier | Minimum Plasma | Qt / KF6 | Included Capabilities | Example Distributions |
|---|---|---|---|---|
| **Core Suite + Unity Global Menu** | **Plasma 6.0+** | Qt 6.6+ / KF 6.0+ | Colour schemes, 4 Plasma 6 Styles (Modern Flat & Classic Backlit), Kvantum, 4 Global Themes, Wallpapers, `FollowsColorScheme` Icons, **Aurorae** window button themes, GTK3 & GTK4/libadwaita CSS, Panel Layouts, Unity 2×2 Workspace Switcher, **Unity Global Menu (`--globalmenu-only`)**, Firefox/Chromium integration, Visual Configurator (10 EU locales) | Ubuntu/Kubuntu 24.10+, Fedora 40+, Debian 13+, Arch, openSUSE, SteamOS, Kinoite, Bazzite |
| **Full Suite with C++ LIM Decoration (`--lim`)** | **Plasma 6.3+** | Qt 6.7+ / KF 6.8+ (`KDecoration3`) | Everything above **plus** KDecoration3 C++ window decorations (`Unity Ambiance` & `Unity Ambiance Neutral`) with titlebar LIM, top-panel drag clamp, and KCM settings. Compile-time guards cover Plasma 6.3–6.5, 6.6+ (`ExcludeFromCapture`), and 6.8+ (`KDecoration3::Styles`). | Debian 13 Trixie, Kubuntu 25.04+, PikaOS 4, Fedora 41/42/43+, Arch / EndeavourOS / CachyOS, openSUSE Tumbleweed / Leap 16, KDE neon |

> On **Plasma 6.0–6.2** (`KDecoration2` era), `./setup.sh` and the Visual Configurator automatically detect the Plasma version via `libPlasma.so.6.*` (crash-free, never spawning offscreen `plasmashell`), skip `KDecoration3`, build only the standalone **Unity Global Menu** (`--globalmenu-only`, requiring only `ECM` + `Qt6`), and keep Aurorae / your existing decoration without failing.

---

## System & Session Configurations

| Configuration | Behaviour |
|---|---|
| **Wayland (`kwin_wayland` with `cap_sys_nice`)** | `./setup.sh --lim` installs decoration + Global Menu QML plugins into both user-local and system Qt6 directories; `unity-ambiance.sh` enables `appmenu-gtk-module-wayland` and strips conflicting X11 `appmenu-gtk-module`. |
| **X11 (`XDG_SESSION_TYPE=x11`)** | `unity-ambiance.sh` preserves/enables X11 `appmenu-gtk-module` and drops `appmenu-gtk-module-wayland`; user-local `QT_PLUGIN_PATH` works directly. |
| **Fedora / openSUSE (`qdbus-qt6`)** | All scripts, plasmoids, and the Visual Configurator auto-detect `qdbus6` → `qdbus-qt6` → `qdbus`. |
| **Non-systemd (Gentoo OpenRC, Void, Artix, Devuan)** | `scripts/restart-plasma.sh` uses `systemctl --user restart plasma-plasmashell.service` on systemd and falls back cleanly to `kquitapp6` + `kstart` / `setsid` on non-systemd init systems. |
| **Atomic / Immutable OS (Kinoite, Bazzite, SteamOS)** | Auto-detected via `/run/ostree-booted` and `/etc/os-release`; skips `/usr` writes cleanly. All theme assets + user-local Unity Global Menu (`QML_IMPORT_PATH`) install strictly under `~/.local/share/` and `~/.config/`. |
| **No `application-title-bar` installed** | `BorderlessMaximizedWindows` is never forced on without a maximized titlebar applet; `--menu-mode unity-lim` still avoids menu duplication via `HideMenuWhenMaximized=true`. |
| **No Kvantum / No Yaru / No Ubuntu font** | Graceful fallbacks: keeps Breeze widget style + Unity colours, preserves current icon/cursor theme if Yaru is missing, and falls back to Noto Sans (or keeps user fonts with `--keep-fonts`). |
| **Flatpak GTK3/GTK4 apps** | Opt-in user-local override via `./setup.sh --flatpak-gtk` (reversible with `--unflatpak-gtk`). |
| **GTK4 AppMenu** | Not supported upstream (no GTK4 DBusMenu module exists); GTK4/libadwaita visual CSS theming works normally. |
