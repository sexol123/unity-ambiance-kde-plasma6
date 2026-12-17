# Unity Ambiance for KDE Plasma 6

An original, installable **Unity Ambiance** design suite for **KDE Plasma 6**,
targeting PikaOS 4 / Plasma 6.7.4 / Wayland (and other Plasma 6 systems).
It provides both **Light** and **Dark** variants from one shared token set:

- Light: light windows, dark graphite headers/panels, Ubuntu orange accents.
- Dark: graphite and aubergine surfaces, orange accents.

Phase 3 and Phase 4 of the project deliver the **complete Unity Ambiance
suite (Theme + LIM + Cross-Distro Setup + Packaging)**:
colour schemes, dark-shell Plasma 6 Styles (with Light/Dark panel parity),
Kvantum themes, Global Themes (splash, wallpaper, previews), two optional
layouts (`unity-classic` and `ambiance-modern`), forked KDecoration3 LIM window
decoration (`org.ambiance.unity.decoration`, 30 px dark gradient titlebar with
22 px left circle buttons), GTK3/GTK4 optional CSS presets, GTK3 Wayland
AppMenu conflict resolution, one-command cross-distro setup (`setup.sh`),
Debian `.deb` packaging (`packaging/debian/`), and safe backup/restore/uninstall
tooling.

## What is included

| Component | Light | Dark | Location |
|---|---|---|---|
| KDE colour scheme | `UnityAmbiance` | `UnityAmbiance-Dark` | `colors/` |
| Plasma 6 Style (Modern Flat) | `UnityAmbiance6` | `UnityAmbiance6-Dark` | `plasma/` |
| Plasma 6 Style (Classic Backlit) | `UnityAmbiance6-Classic` | `UnityAmbiance6-Classic-Dark` | `plasma/` |
| Kvantum theme (GPL-3.0+) | `UnityAmbiance` | `UnityAmbiance-Dark` | `kvantum/` |
| Global Theme (Flat / Classic) | `org.ambiance.unity[classic].desktop` | `org.ambiance.unity[classic]dark.desktop` | `look-and-feel/` |
| Unity 2×2 Workspace Switcher | `org.ambiance.unity.workspaceswitcher` | `org.ambiance.unity.workspaceswitcher` | `plasmoids/` |
| Wallpaper package | `UnityAmbiance` | `UnityAmbiance-Dark` | `wallpapers/` |
| Splash theme assets | `UnityAmbiance` | `UnityAmbiance-Dark` | `splash/` |
| LIM Window Decoration (GPL-2.0+) | `org.ambiance.unity.decoration` | `org.ambiance.unity.decoration` | `window-decoration/` |
| Optional GTK3/GTK4 CSS presets | `UnityAmbiance` | `UnityAmbiance-Dark` | `gtk/themes/` |
| Design tokens | shared | shared | `design/tokens/` |
| Optional layouts | Unity Classic, Ambiance Modern | — | `layouts/` |
| Setup & packaging | `setup.sh`, `.deb` builder | — | `setup.sh`, `packaging/` |
| Scripts | build, validate, install, apply, backup, restore, uninstall, compatibility | — | `scripts/` |

The package IDs avoid colliding with the legacy user theme
`~/.local/share/plasma/desktoptheme/UnityAmbiance`, which is **never modified
or overwritten**. The Plasma Styles use `UnityAmbiance6` / `UnityAmbiance6-Dark`;
colour schemes and Kvantum themes use `UnityAmbiance` / `UnityAmbiance-Dark`.

## Project structure

```text
unity-ambiance-plasma6/
├── README.md, LICENSE, CHANGELOG.md, CONTRIBUTING.md
├── colors/                  # KDE .colors schemes (Light/Dark)
├── plasma/                  # Plasma 6 Style packages (56 SVGZ + metadata each)
├── look-and-feel/           # Global Theme packages (L&F, splash, wallpaper, previews)
├── kvantum/                 # Kvantum themes derived from GPL-3.0+ KvAmbiance
├── wallpapers/              # Original 1920x1080, 2560x1440, 3840x2160 PNG wallpapers
├── splash/                  # Original splash QML, background images, logo, busy indicator
├── layouts/                 # Unity Classic and Ambiance Modern layout templates
├── design/
│   ├── tokens/              # colors.json, dimensions.json, typography.json, states.json
│   ├── svg/                 # SVG design prototypes (titlebars, controls, typography)
│   ├── reference/           # reference notes
│   └── components/          # component notes
├── scripts/                 # build, validate, install, apply, backup, restore, uninstall
├── tests/                   # unified runner (tests/run-all.sh) and component/sandbox suites
├── docs/                    # architecture, design system, installation, testing, ADRs
├── window-decoration/       # forked KDecoration3 LIM decoration (material-decoration)
├── gtk/themes/              # optional GTK3/GTK4 CSS presets for --lim
├── packaging/               # Debian .deb packaging (packaging/debian/build-deb.sh)
└── icons/, cursors/         # reserved (system Yaru icons/cursors used as fallbacks)
```

## Quick start

One-command cross-distro setup (Debian KDE, Kubuntu, PikaOS, Fedora KDE, Arch
Linux KDE):

```bash
cd ~/Projects/unity-ambiance-plasma6

# One-command setup: install distro deps (via sudo) + build LIM + apply Dark + Unity Classic
./setup.sh --install-deps --apply dark --layout unity-classic --lim

# Or print the dependency command for your distro first:
./setup.sh --print-deps --lim
```

User-local scripts (never use `sudo`):

```bash
# 1. Rebuild all generated artifacts from design/tokens/ (optional)
./scripts/build.sh

# 2. Full automated validation & test suite (read-only / isolated sandboxes)
./tests/run-all.sh

# 3. Install user-local theme packages only
./scripts/install.sh

# 4. Install and apply a variant in one step (no panel/decoration changes)
./scripts/install.sh --apply light
# or: ./scripts/install.sh --apply dark

# 5. Apply with Classic Backlit Plasma Style, custom Accent colour, and/or Unity 2x2 Workspaces
./scripts/install.sh --apply dark --style classic --unity-workspaces
./scripts/install.sh --apply dark --accent blue

# 6. Apply with explicit panel layout and/or Phase 3 LIM window decoration
./scripts/install.sh --apply dark --layout unity-classic --unity-workspaces --lim
./scripts/install.sh --apply light --layout ambiance-modern
```

Applying a theme (`--apply light|dark`) changes colour scheme, Plasma Style,
Kvantum selection, icon/cursor selection (when available), splash, and
wallpaper. It **never** changes the Plasma panel layout or KWin window
decoration. A layout is changed **only** when `--layout` is passed explicitly,
and LIM decoration / GTK integration is activated **only** when `--lim` is
passed explicitly (auto-building via `scripts/build-decoration.sh` if not yet
staged). When LIM is active in `kwinrc`, `apply-layout.sh unity-classic` omits
`org.kde.plasma.appmenu` from the top bar so menus live solely in titlebars.

Every install and apply/layout operation creates a timestamped backup under
`kde-backups/YYYY-MM-DD_HH-MM-SS/` containing a `manifest.json`:

```bash
./scripts/backup.sh --list
./scripts/restore.sh --list
./scripts/restore.sh kde-backups/2026-12-17_00-00-00          # rollback that backup
./scripts/restore.sh <backup-dir> --dry-run                   # preview
./scripts/uninstall.sh --dry-run
./scripts/uninstall.sh                                        # remove project files only
```

`restore.sh` restores exactly the paths recorded in a backup's `manifest.json`.
`uninstall.sh` removes only project-owned installation targets (or restores
pre-existing files that were replaced), restores touched config keys to their
pre-install values, and preserves `kde-backups/` and the legacy
`UnityAmbiance` theme.

## Design system

All generated colours, SVG elements, Kvantum mappings, wallpapers and previews
derive from `design/tokens/colors.json`; geometry, typography and interaction
states are in `design/tokens/{dimensions,typography,states}.json`.

- Contrast report: `docs/contrast-report.md` (36 pairs, 0 failures; WCAG 2.x
  text ≥ 4.5:1, non-text ≥ 3.0:1).
- Design system overview: `docs/design-system.md`.
- Components and Plasma contract: `docs/components.md`.
- Architecture: `docs/architecture.md`.
- Installation and rollback: `docs/installation.md`.
- Compatibility and limitations: `docs/compatibility.md`.
- Testing and evidence: `docs/testing.md`.
- Troubleshooting: `docs/troubleshooting.md`.
- Decisions: `docs/adrs/`.
- Live status: `docs/implementation-status.md`.

## What is verified vs. deferred

**Implemented and statically/sandbox tested in this tree:**

- Token files and contrast checks (36 pairs, 0 failures).
- Two `.colors` schemes with all required KDE 6 sections (`Button`, `Selection`,
  `Tooltip`, `View`, `Window`, `Complementary`, `Header`, `Header][Inactive`,
  `Icon`, `Active`, `Disabled`, `Inactive`, `WM`).
- Two Plasma 6 Styles with the full Breeze 6.7.4-derived 56-file SVGZ contract
  (43 widgets, dialogs/background, opaque/solid/translucent, weather), dark-shell
  palette parity (`plasma/*/colors` and dark shell SVGs in both Light and Dark
  so KickerDash, panels, and popups always have light text on dark surfaces), and
  compact 16×16 `group-expander-*` task chevrons; validated by `validate-project.py`
  and `tests/plasma/test-plasma-theme.py`.
- Two Kvantum themes adapted from GPL-3.0+ `KvAmbiance` with Dark inner-border
  fixes, Light button border contrast improvement, and `tests/kvantum/test-kvantum.py`.
- Forked KDecoration3 LIM decoration (`window-decoration/material-decoration` ->
  `org.ambiance.unity.decoration` + KCM + tiling script): 30 px dark graphite
  gradient titlebar in both Light and Dark (`updateColors()` fixed to match
  dark titlebar), 22 px Unity circle buttons on left (`XIAN`), built and passing
  CTest (18 passed, 1 Wayland-only skipped offscreen).
- Optional GTK3/GTK4 CSS presets (`gtk/themes/`), `scripts/gtk-lim.py`, and
  host-conditional `appmenu-gtk-module-wayland` env wiring (`tests/appmenu/test-gtk-lim.sh`).
- Cross-distro `setup.sh` (Debian/Kubuntu/PikaOS, Fedora KDE, Arch KDE) and
  Debian `.deb` builder (`packaging/debian/build-deb.sh`), tested by
  `tests/integration/test-setup-and-packaging.sh`.
- Full lifecycle sandbox tests (`tests/test-install-sandbox.sh`, 133 assertions)
  and `kpackagetool6` isolated install tests (`tests/test-kpackages.sh`, 20 assertions).

**Pending user live desktop verification:**

- Full live visual inspection after running `./setup.sh --apply dark --layout unity-classic --lim`
  (or Light variant) and restarting KWin/Plasma session on Wayland: LIM titlebars
  and AppMenu search/mnemonics, KickerDash category legibility, 64 px left dock +
  24 px top bar geometry, Kvantum Light/Dark widget rendering, scaling
  100/125/150/200%, FHD/QHD/4K, multi-monitor, splash/lockscreen, and live
  restore/uninstall.
- GTK4 and Flatpak AppMenu remain out of upstream scope (GTK3 Wayland AppMenu
  is supported when `libappmenu-gtk-module-wayland.so` is installed).

## Licensing

Project-owned source, documentation, original SVGs, generated wallpapers,
splash artwork, previews and scripts are licensed under the MIT License (see
`LICENSE`). The Kvantum themes in `kvantum/UnityAmbiance*` are adapted from
the GPL-3.0-or-later `KvAmbiance` theme and are distributed under
GPL-3.0-or-later; see `kvantum/NOTICE.md` for attribution. No third-party icon,
cursor or font files are bundled; installed system themes/fonts are referenced
only as fallbacks.

## Safety rules followed by this project

- No `sudo`, no system-wide writes, no package manager invocations.
- Never overwrite the system `KvAmbiance`, system Material Decoration,
  `kdecoration_materialrc`, or the legacy user `UnityAmbiance` theme.
- All user changes are preceded by a manifest-backed backup.
- Panel layouts change only with explicit `--layout`.
- No secrets, config files, database files or private data are stored in the
  project tree.
