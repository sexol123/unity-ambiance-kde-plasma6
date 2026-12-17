# Phase 0 Audit — Unity Ambiance for KDE Plasma 6

Audit date: 2026-12-16
Scope: read-only inspection and documentation. No installs, removals, configuration writes, theme applications, Plasma/KWin restarts, or sudo operations were performed.

## 1. Objective

Establish an accurate baseline for building the installable **Unity Ambiance for KDE Plasma 6** suite on PikaOS 4 / Plasma 6.7.4 / Wayland, with two separate delivery stages:

- **Theme** — Light/Dark visual suite without LIM (Plasma Style, colour schemes, Kvantum themes, Global Themes, icons/wallpaper/fonts policy, safe installer/backup/restore).
- **Theme + LIM** — the Theme plus occupied Locally Integrated Menu and GTK3 AppMenu Wayland integration, based on the existing Material Decoration and AppMenu implementations.

The detailed environment capture is in `environment.md`; artifact mapping and status are in `migration-map.md` and `implementation-status.md`.

## 2. Key findings

### F1 — Plasma 5-era reference theme is usable as design reference, not as a drop-in Plasma 6 package

`~/.local/share/plasma/desktoptheme/UnityAmbiance` is a user-level legacy theme (`metadata.desktop`, `X-Plasma-API=5.0`, 117 files, 832 KB) with 38 widget SVGs, one dialog background, and 70 icons. It parses cleanly as XML, but it is structurally behind the installed Breeze 6.7.4 Plasma Style contract:

- Missing 5 widget files: `margins-highlight.svgz`, `menubaritem.svgz`, `plasmoidheading.svgz`, `radiobutton.svgz`, `switch.svgz`.
- Missing `solid/` (4 files), `translucent/widgets/background.svgz`, `weather/wind-arrows.svgz`.
- No `metadata.json`; old package ID `UnityAmbiance` collides with the existing user theme name.
- Only 1 old SVG uses `current-color-scheme`, versus 114 of 122 SVG/SVGZ files in Breeze 6.7.4.
- A textual element-ID comparison against Breeze found 310 Breeze element IDs absent across the 33 common widget files (includes `current-color-scheme`, shadow/hint/inset/focusframe and state elements). This is a quantitative gap indicator, not a visual parity measurement.
- Old colour scheme lacks a `[Colors:Header]` section (present in KDE 6 current `kdeglobals` and needed for KDE 6 header/titlebar consistency).

**Conclusion:** build the new Plasma Styles on the Breeze 6.7.4 contract, preserving old theme visual identity where verified, under new IDs `UnityAmbiance6` / `UnityAmbiance6-Dark`. The old `UnityAmbiance` directory remains untouched.

### F2 — KvAmbiance is an authentic light reference, but system-owned

The installed system `KvAmbiance` (author Tsu Jan, described as a fair clone of Ubuntu’s Ambiance) and `KvAmbiance.colors` already match the chosen Light palette fundamentals:

- Window/Button background `#F2F1F0` (`242,241,240`)
- View `#FFFFFF`
- Text `#31363B` (`49,54,59`)
- Selection `#DC6434` (`220,100,52`)
- WM active background `#3C3B37` (`60,59,55`)

The old user theme’s dark palette matches the requested Dark variant: Window `#41403B`, alternate `#484742`, Button `#1D2227`. The project will ship its own Kvantum themes and colour schemes under `UnityAmbiance6` / `UnityAmbiance6-Dark`; system `KvAmbiance` is reference only and must not be overwritten. Its theme-file licence/copyright must be verified from the package documentation before reusing any SVG/Kvantum asset.

### F3 — Material Decoration is a working LIM foundation that must be forked, not overwritten

- Upstream `/home/serhii/material-decoration`: GPL-2.0-or-later, C++20/Qt6/KF6, clean at commit `4670e7a` (`26.11.19-4`).
- Current plugin ID `com.github.guiodic.material`; KCM ID `org.kde.kdecoration.material.kcm`; config file `kdecoration_materialrc`.
- Installed system plugin `/usr/lib/x86_64-linux-gnu/qt6/plugins/org.kde.kdecoration3/materialdecoration.so` is root-owned and SHA-256 identical to the source build binary. It is the active KWin decoration (`library=materialdecoration`, `theme=Material`).
- LIM, menu search, mnemonics, tiling popup, window state handling, and decoration tests exist upstream. `UseSystemColors` defaults to true, so the existing implementation can follow the active Qt/KDE colour scheme for the Ambiance palettes rather than hard-coding a new colour engine.
- Current user settings are in `kdecoration_materialrc`; a fork should use its own plugin ID and settings file so the user’s existing Material configuration is not clobbered.

**Conclusion:** Phase 3 should create a separate Ambiance fork/plugin with a project-owned plugin ID, installed user-level under `~/.local/share` / user Qt plugin path, preserving system Material. LIM remains optional and is applied only through the explicit `--lim` path; theme-only installation must not depend on it.

### F4 — GTK3 AppMenu Wayland exists and works from a system-wide install; integration has conflict points

- Upstream `/home/serhii/appmenu-gtk-module-wayland`: LGPLv3, clean at `1e7a12e8` (`26.11.30`), GTK3-only experimental module.
- Installed files currently: `libappmenu-gtk-module-wayland.so`, `/etc/profile.d/appmenu-gtk-module-wayland.sh`, and schema `org.appmenu.gtk-module.wayland`.
- The distro X11 module (`appmenu-gtk3-module 25.04-1+b2`) is also installed with `libappmenu-gtk-module.so` and schema `org.appmenu.gtk-module`.
- Session environment already loads `GTK_MODULES=appmenu-gtk-module-wayland` and `UBUNTU_MENUPROXY=1`, while `~/.config/gtk-3.0/settings.ini` independently lists `gtk-modules=...:appmenu-gtk-module`. This is a concrete duplicate-module/conflicting-export risk that must be resolved and tested in Phase 3.
- `/usr/lib/x86_64-linux-gnu/gtk-4.0` does not exist, and the inspected AppMenu source contains no GTK4 implementation. Flatpak is not installed, so Flatpak behaviour cannot be verified locally unless installed later with authorization; GTK4/Flatpak must remain documented-only unless actually tested.
- The optional `appmenu-gtk-module-wayland.service` user unit is not installed currently.

**Conclusion:** reuse the existing LGPLv3 module and its Wayland integration in Phase 3, with user-level/session-level wiring that avoids touching distro packages, explicitly handles the existing `gtk-3.0/settings.ini` entry, and tests GTK3 apps on Wayland. LIM/titlebar menu behaviour for Qt/KDE apps comes from the forked Material Decoration; GTK3 app menus rely on this module.

### F5 — Current session layout is minimal and differs from the target Unity layout

Current panels: left `icontasks` + `kickerdash`; bottom `systemtray` (with `digitalclock` and standard tray applets). Active decoration has titlebar buttons left `MNE`, right `HFIAX`. The user has explicitly required that no layout change happens unless `--layout` is passed.

Plasmoid IDs needed for a Unity-like layout are available as plugin binaries (`org.kde.plasma.appmenu`, `org.kde.plasma.digitalclock`, `org.kde.plasma.systemtray`, `org.kde.plasma.kickoff`, `org.kde.plasma.panelspacer`, `org.kde.plasma.showdesktop`, `org.kde.plasma.pager`), even though `/usr/share/plasma/plasmoids` lists only 17 package directories. Layout templates are read from `/usr/share/plasma/layout-templates` and Look and Feel packages; Phase 1 must fix the exact panel/launcher/applet arrangement and Phase 2 must test it before it becomes a default.

### F6 — Tooling gaps affect how SVG and shell work can be validated

Present: CMake/Make/g++, Python 3, ImageMagick, jq, xmllint, kpackagetool6, Kvantum Manager, Plasma apply helpers, GSettings, dpkg-deb, git, qdbus6, kreadconfig6/kwriteconfig6.

Absent: `ninja`, `meson`, `shellcheck`, `rsvg-convert`, `inkscape`, `gtk3-demo`, `Xvfb`, `flatpak`, `plasma-apply-style`, `plasma-apply-window-decoration`.

Effects:

- CMake-based builds can proceed with Make; Meson-only paths (if needed) are unavailable.
- No Inkscape/rsvg pipeline: edit SVG/SVGZ via XML/ZIP tooling and verify render behaviour on the live session later; ImageMagick is available but its SVG renderer support must be verified in Phase 2.
- Shell script linting cannot use shellcheck unless installed later; `bash -n`/manual review can be used in the meantime.
- GTK3 UI smoke tests may need existing GTK3 apps or a small locally built test program; `gtk3-demo` is absent.

### F7 — Assets and licensing need explicit decisions

- Old `UnityAmbiance` theme metadata lists `GPL` without version and author DarkBeastOfPrey; its 70 icons and SVG assets must not be assumed to have a specific compatible licence until provenance is checked.
- System `KvAmbiance` has no local licence field; package copyright must be reviewed before adaptation.
- Installed icon themes (Papirus, Yaru, Breeze) and wallpapers have their own licences; the new suite should not bundle or override third-party icon themes without permission/licence compliance. Phase 1 should decide inheritance/fallback policy rather than copying icon sets.
- Available fonts include Noto Sans (current UI/GTK font) and Ubuntu; no new font files need to be bundled unless a licence-cleared decision says otherwise.

## 3. Blockers and authorization boundaries

No hard blocker prevents starting Phase 1 design documentation. The following are boundaries or test constraints, not silent blockers:

1. **No live application/install tests may run in Phase 0.** Applying themes, installing plugins, changing layout, restarting Plasma/KWin, or using sudo require explicit authorization in later phases.
2. **System files must remain untouched.** The system Material plugin, system `KvAmbiance`, old `UnityAmbiance`, distro AppMenu module, and current configs are baseline references only.
3. **Visual verification requires an authorized live session test.** Full theme acceptance (Light/Dark, Kvantum, Material Decoration fork, LIM, GTK3 app menu) cannot be claimed until actually run on this Wayland session with backups.
4. **GTK4/Flatpak AppMenu is not verifiable with current installed software** (no GTK4 module, no flatpak). It is not a blocker for Theme or Theme + LIM stage, where GTK3 is the verified target.
5. **Licence verification** is required before copying old-theme or system KvAmbiance assets (F7).

## 4. Recommended next steps — Phase 1 decisions

1. Write ADRs for: package IDs and installation roots; colour tokens for Light and Dark (including `#DD4814`/`#F07746` accent decision versus old `#DC4A26`); Plasma Style base strategy (Breeze 6.7.4 contract adaptation); Kvantum theme strategy; asset/icon/wallpaper/font licences and fallbacks; backup/restore/installer contract; Material Decoration fork plugin ID/settings filename; AppMenu GTK3 wiring and duplicate-module resolution.
2. Define the Theme-without-LIM acceptance checklist and the Theme + LIM acceptance checklist separately, including `--apply light|dark`, `--lim`, `--layout` negative tests (layout unchanged without `--layout`) and backup manifest verification.
3. Resolve the exact Unity layout specification (panels, applets, launcher, window button order, spacing) against the installed applet IDs before building layout templates.
4. Confirm whether any additional system packages (for example test tools) are wanted; otherwise plan around the current toolchain and document unavailable checks.

Phase 0 ends here pending review before Phase 1.
