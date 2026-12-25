# Installation & Supported Distributions

All core scripts under `scripts/` are **strictly user-local** (no `sudo`, no `/usr` writes). The root `./setup.sh` wrapper handles cross-distro dependency installation, Plasma version checks, Wayland `cap_sys_nice` system Qt6 plugin placement, diagnostics, and complete uninstallation.

---

## Requirements

- **KDE Plasma 6.0+** (Qt 6.6+, KF 6.0+) — full visual theme suite, Aurorae buttons, GTK3/GTK4 CSS, Layouts, Workspace Switcher, Visual Configurator, and standalone **Unity Global Menu** (`--globalmenu-only`).
- **KDE Plasma 6.3+** (Qt 6.7+, KF 6.8+, `KDecoration3`) — adds the C++ `--lim` window decorations (`Unity Ambiance` & `Unity Ambiance Neutral`). On Plasma 6.0–6.2, `./setup.sh` automatically falls back to `--globalmenu-only` + Aurorae without failing.
- **Wayland** or **X11** session, **Python 3** (stdlib only for runtime/configurator; Pillow only if rebuilding raster assets via `./scripts/build.sh`).
- **Optional (recommended):** Qt6 Kvantum (`libkvantum.so`), Yaru icons/cursors, Ubuntu font, and Plasma 6 applet [Application Title Bar](https://store.kde.org/p/2135509) (`com.github.antroids.application-title-bar`) for merged maximized top-bar buttons.

---

## One-Command Setup

Inspect the exact dependency command for your distro first:
```bash
./setup.sh --print-deps               # Theme + Kvantum + Icons/Fonts
./setup.sh --print-deps --lim         # + CMake/Qt6/KF6/KDecoration3 build deps
./setup.sh --print-deps --lim --build-gtk-appmenu
```

Common install commands:
```bash
# Full Ubuntu Unity 7 Dark experience (deps + Global Menu + LIM + 2x2 workspaces + maximized merge)
./setup.sh --install-deps --apply dark --layout unity-classic --unity-maximized --unity-workspaces --lim

# Install theme + LIM + unity-lim Global Menu WITHOUT replacing your existing panels
./setup.sh --install-deps --apply dark --menu-mode unity-lim --lim

# Classic Ambiance Light (3D backlit tiles + dark top panel)
./setup.sh --install-deps --apply light --style classic --layout unity-classic --lim

# Neutral monochrome Close button + keep your existing KDE/GTK fonts
./setup.sh --apply dark --no-button-accent --keep-fonts --lim

# Install optional humanity-icon-theme (silences Yaru fallback logs on Debian/Ubuntu/PikaOS)
./setup.sh --install-humanity-icons
```

---

## Supported Distributions

| Family | Package Manager | Distributions |
|---|---|---|
| **Debian / Ubuntu** | `apt-get` | Debian 13+, Ubuntu/Kubuntu 24.10+, KDE neon, PikaOS 4, Tuxedo OS |
| **Fedora / RHEL** | `dnf` | Fedora KDE 40/41/42+, Nobara, Ultramarine |
| **Arch** | `pacman` | Arch Linux, EndeavourOS, CachyOS, Manjaro, Garuda |
| **openSUSE** | `zypper` | openSUSE Tumbleweed, Slowroll, Leap 16 |
| **Atomic / Immutable** | user-local | Fedora Kinoite, Bazzite, SteamOS (auto-detected via `/run/ostree-booted`; skips `/usr` writes cleanly) |

See [docs/installation.md](https://github.com/sexol123/unity-ambiance-kde-plasma6/blob/main/docs/installation.md) for copy-paste package commands per distro.

---

## Update, Reconfigure, Backup, Restore & Uninstall

```bash
# Check installed vs repository version, Plasma/Qt ABI, and GitHub updates
./setup.sh --version
./setup.sh --check-update

# Smart upgrade: keeps your active theme/menu/layout settings, runs migrations,
# clears stale Plasma caches, and rebuilds C++ plugins automatically if needed
./setup.sh --upgrade
./setup.sh --upgrade --pull

# Quick reconfigure without reinstalling packages
./setup.sh --configure --apply light --accent aubergine --menu-density comfortable

# Run full diagnostics
./setup.sh --doctor

# Safely restart Plasma Shell (systemd and non-systemd safe)
./scripts/restart-plasma.sh

# List or restore any timestamped backup
./setup.sh --restore --list
./setup.sh --restore kde-backups/YYYY-MM-DD_HH-MM-SS --dry-run
./setup.sh --restore kde-backups/YYYY-MM-DD_HH-MM-SS

# Preview or perform a complete safe uninstall (user files + configs + browsers + system LIM .so)
./setup.sh --uninstall --dry-run
./setup.sh --uninstall
```

---

## Debian `.deb` Package Build

```bash
./packaging/debian/build-deb.sh
# Output: packaging/dist/unity-ambiance-plasma6_1.4.0_all.deb
```
