# Installation — Unity Ambiance for KDE Plasma 6

All runtime installer scripts (`scripts/*.sh`) are **user-local**, never use
`sudo`, never write to `/usr`, and never overwrite the legacy
`~/.local/share/plasma/desktoptheme/UnityAmbiance` theme. For cross-distro
one-command setup that optionally installs OS packages first, use the root
`./setup.sh` wrapper.

## 1. One-command cross-distro setup (`setup.sh`)

Supports **Debian KDE, Kubuntu, PikaOS, Fedora KDE, and Arch Linux KDE**:

```bash
cd ~/Projects/unity-ambiance-plasma6

# Inspect the dependency command for this distro without installing anything:
./setup.sh --print-deps --lim

# Install dependencies (via sudo) + build LIM decoration + install + apply Dark + Unity Classic:
./setup.sh --install-deps --apply dark --layout unity-classic --lim
```

`setup.sh` forwards all theme/layout/LIM flags directly to `scripts/install.sh`.

## 2. Pre-flight checks (read-only)

```bash
./scripts/compatibility-check.sh
./scripts/validate.sh
```

`compatibility-check.sh` reports Plasma/Qt versions, package metadata validity
(`kpackagetool6 --show`), Kvantum/Yaru/Ubuntu font availability, CMake/KDecoration3
build readiness, Wayland GTK3 AppMenu availability, layout applets, and legacy
theme safety. `validate.sh` runs syntax, contrast, structural, `kpackagetool6`,
and portable reference-integrity checks (`--strict-refs` enforces host-specific
baseline hashes).

If you want to regenerate all artifacts from tokens first (optional; built
outputs are already present):

```bash
./scripts/build.sh
```

Build requires Python 3 with Pillow (PIL) and `gzip`.

## 2. Install packages only (not applied)

```bash
./scripts/install.sh
```

This validates quickly, creates a pre-install backup, and copies to:

- `~/.local/share/color-schemes/UnityAmbiance.colors` and `UnityAmbiance-Dark.colors`
- `~/.local/share/plasma/desktoptheme/UnityAmbiance6`, `UnityAmbiance6-Dark`, `UnityAmbiance6-Classic`, and `UnityAmbiance6-Classic-Dark`
- `~/.config/Kvantum/UnityAmbiance` and `UnityAmbiance-Dark`
- `~/.local/share/plasma/look-and-feel/org.ambiance.unity.desktop`, `org.ambiance.unitydark.desktop`, `org.ambiance.unityclassic.desktop`, and `org.ambiance.unityclassicdark.desktop`
- `~/.local/share/plasma/plasmoids/org.ambiance.unity.workspaceswitcher` (Unity 7 `2×2` Workspace Switcher Launcher tile)
- `~/.local/share/plasma/layout-templates/org.ambiance.unity.classic` and `org.ambiance.modern`
- `~/.local/share/wallpapers/UnityAmbiance` and `UnityAmbiance-Dark`
- `~/.local/share/icons/UnityAmbiance` and `UnityAmbiance-Dark` (`FollowsColorScheme=true` wrappers inheriting Yaru + Breeze symbolic recoloring + square 48×48 Unity BFB `start-here` icon)
- state `~/.local/share/unity-ambiance/install-manifest.json`

No configuration is changed by a bare `install.sh`. You can then select the
theme manually in System Settings or run `--apply` later.

## 3. Install and apply Light or Dark

```bash
./scripts/install.sh --apply light
# or
./scripts/install.sh --apply dark
```

`--apply` performs:

1. Colour scheme: `plasma-apply-colorscheme UnityAmbiance|UnityAmbiance-Dark`
   when available, otherwise merges the `.colors` file into
   `~/.config/kdeglobals` and sets `[General] ColorScheme`.
2. Plasma Style: sets `plasmarc [Theme] name=UnityAmbiance6[-Dark]` and calls
   `plasma-apply-desktoptheme` when available.
3. Kvantum: sets `~/.config/Kvantum/kvantum.kvconfig [General] theme=UnityAmbiance`
   (whose directory bundles both Light `UnityAmbiance` and Dark `UnityAmbianceDark`),
   selects `kdeglobals [KDE] widgetStyle=kvantum` (Light) or `widgetStyle=kvantum-dark`
   (Dark), and syncs `~/.config/kdedefaults/` so switching Global Themes directly
   in KDE System Settings (between Breeze, Breeze Dark, Unity Ambiance, and
   Unity Ambiance Dark) switches Kvantum Light/Dark, colours (`contents/colors`),
   icons, Plasma Style, and window decorations cleanly without running a script.
4. Icons/cursor: selects `UnityAmbiance` (Light) / `UnityAmbiance-Dark` (Dark)
   `FollowsColorScheme=true` wrapper themes (inheriting `Yaru-dark`/`Yaru` +
   `breeze`/`breeze-dark` so symbolic icons recolor cleanly on dark panels,
   dark popups, and dark/light Qt toolbars); selects `Yaru` cursor if installed.
5. Splash / L&F marker: `ksplashrc [KSplash] Theme` and
   `kdeglobals [KDE] LookAndFeelPackage`.
6. Wallpaper: `plasma-apply-wallpaperimage` when a running Plasma session
   accepts it, plus `plasmarc [Wallpaper] Image`. If no live session is
   reachable, a warning is printed and the wallpaper package remains installed
   (not claimed as applied). Re-login or apply manually in System Settings.

`--apply` **does not** change:
- Plasma panels/applets/layout (`plasma-org.kde.plasma.desktop-appletsrc`),
- KWin window decoration (`kwinrc`, `kdecoration_materialrc`),
- GTK configs or AppMenu environment.

It also avoids `plasma-apply-lookandfeel`, which could reset the panel layout.
Restart Plasma shell or re-login if an app/panel does not pick up changes
immediately after a fallback config update.

Apply an already-installed variant without reinstalling:

```bash
./scripts/apply-theme.sh light
./scripts/apply-theme.sh dark
./scripts/apply-theme.sh dark --style classic
./scripts/apply-theme.sh dark --style legacy
./scripts/apply-theme.sh dark --accent blue
```

### Design editions (`--style`), Accent colours (`--accent`), and Unity Workspaces (`--unity-workspaces`)

- `--style flat|classic|legacy` (alias `--design`):
  - `flat` (default): clean modern flat Unity 7.4+ Plasma Style (`UnityAmbiance6[-Dark]`).
  - `classic`: 3D glossy backlit glass Launcher tiles on the dock with inward right-edge white `◀` arrow, aubergine-tinted smoky glass panels, and matched Classic Global Themes (`UnityAmbiance6-Classic[-Dark]`).
  - `legacy`: activates the user's pre-existing `~/.local/share/plasma/desktoptheme/UnityAmbiance` Plasma Style (without ever modifying its files), paired with the Classic Global Theme defaults.
- `--accent <preset|#RRGGBB>`: sets KDE's `AccentColor` (dynamically recolouring all 4 Plasma Styles, the Unity BFB icon, the Workspace Switcher tile, and the KWin Close button) and re-tints installed Kvantum & GTK presets. Built-in presets: `default`/`orange`, `aubergine`, `purple`, `blue`, `teal`, `green`, `red`, `amber`, `pink`, or any `#RRGGBB`.
- `--unity-workspaces` (or `./scripts/configure-workspaces.sh --enable`): configures KWin for a `2×2` virtual desktop grid (`4` desktops, `2` rows) with `Grid View` (Expo) and `Slide` effects enabled, and installs the `Unity Workspace Switcher` (`org.ambiance.unity.workspaceswitcher`) Launcher tile.

## 4. Optional layouts (explicit opt-in only)

Panel layouts are applied **only** when you explicitly request one:

```bash
./scripts/install.sh --layout unity-classic
./scripts/install.sh --layout ambiance-modern
# combine with apply, LIM, and optional maximized-window top-bar merge:
./setup.sh --apply dark --layout unity-classic --lim
# optional maximized-window merge (requires Application Title Bar or Window Buttons applet):
./setup.sh --apply dark --layout unity-classic --lim --unity-maximized
```

or after installation:

```bash
./scripts/apply-layout.sh unity-classic
./scripts/apply-layout.sh unity-classic --unity-maximized
./scripts/apply-layout.sh ambiance-modern
```

Layout behavior:

- **Unity Classic**: `24 px` dark top panel (`org.kde.plasma.appmenu`,
  `panelspacer`, `systemtray`, single-line `digitalclock`) created after the
  `64 px` left dock (`dock.height = 64`, `kickerdash` + `icontasks`,
  `floating = false`) so the top bar claims the full top-left corner. When
  `--lim` decoration (`org.ambiance.unity.decoration`) is active in `kwinrc`,
  `apply-layout.sh` automatically omits `org.kde.plasma.appmenu` so menus live
  solely in window titlebars without duplication. With `--unity-maximized`, if
  `com.github.antroids.application-title-bar` or `org.kde.windowbuttons` is
  installed, it is added to the top panel and `BorderlessMaximizedWindows=true`
  is enabled in `kwinrc`.
- **Ambiance Modern**: `40 px` bottom panel with `kickoff`, `pager`,
  `icontasks`, `panelspacer`, `systemtray`, `digitalclock`, `showdesktop`.

`apply-layout.sh` first checks Plasma Shell's D-Bus scripting interface
(`qdbus6 org.kde.plasmashell /PlasmaShell ...`). If unreachable, it exits with
an error **without changing anything**. If reachable, it backs up
`plasma-org.kde.plasma.desktop-appletsrc`, `plasmarc`, and `kwinrc` with action
`layout-<name>`, then replaces current panels using the layout's `apply.js`.
Re-login or restart Plasma shell if needed. To undo, use `restore.sh` with the
`layout-*` backup (re-login afterwards) or apply your desired layout.

**Warning:** replacing panels removes existing panel applets from the active
layout; the backup allows exact rollback. Do not pass `--layout` unless you
intend to replace your current panels.

## 4b. Phase 3 LIM Window Decoration & GTK integration (`--lim`)

```bash
# Recommended on Wayland (also installs KDecoration3 .so to system Qt6 plugin dir
# if kwin_wayland has cap_sys_nice / AT_SECURE=1):
./setup.sh --apply dark --layout unity-classic --lim

# User-local only (builds/stages + installs to ~/.local/share/unity-ambiance):
./scripts/install.sh --apply dark --layout unity-classic --lim

# Force rebuild of the decoration plugin first:
./scripts/install.sh --apply dark --lim --rebuild-decoration
```

`--lim` builds/stages `window-decoration/material-decoration` into
`window-decoration/stage` (via `scripts/build-decoration.sh`), installs the
user-local KDecoration3 plugin and KCM under `~/.local/share/unity-ambiance/qt6/plugins/`,
writes both `~/.config/plasma-workspace/env/unity-ambiance.sh` (executable `0755`)
and `~/.config/environment.d/90-unity-ambiance.conf`, sets `kwinrc` to
`org.ambiance.unity.decoration` (`ButtonsOnLeft=XIAN`), removes conflicting X11
`appmenu-gtk*-module` entries from `gtk-3.0/settings.ini`, and imports the
optional GTK3/GTK4 CSS preset (`gtk/themes/`). Because `/usr/bin/kwin_wayland`
often carries `cap_sys_nice=ep` (`AT_SECURE=1`, causing glibc/Qt6 to ignore
`QT_PLUGIN_PATH`), `./setup.sh --lim` also installs `org.ambiance.unity.decoration.so`
and `unityambiancedecoration_kcm.so` into the system Qt6 plugin directory via
`sudo install` (reversible with `./setup.sh --uninstall-system-lim`). Re-login
or restart KWin/Plasma afterwards to load the newly installed plugin.

## 4c. Debian `.deb` packaging

```bash
./packaging/debian/build-deb.sh
# Produces packaging/dist/unity-ambiance-plasma6_1.0.0_all.deb
```

## 5. Backups

Every install, apply, and layout operation creates a backup under
`kde-backups/YYYY-MM-DD_HH-MM-SS/` (a suffix `_1`, `_2`, … is added on
same-second collisions) with:

```text
kde-backups/2026-12-17_00-00-00/
├── manifest.json      # schemaVersion, action, createdAt, HOME, entries[]
└── files/0001...
```

`manifest.json` entries record path, whether it existed before (`existed`),
backup file path, kind (file/directory/symlink) and SHA-256 (regular files)
or symlink target. Backups include managed install paths, state dir, touched
KDE config files and panel config, depending on the operation.

Custom backup (defaults to all managed/config/layout paths if no PATH given):

```bash
./scripts/backup.sh --action manual
./scripts/backup.sh --list
./scripts/backup.sh --action notes ~/some-file.txt
```

## 6. Restore / rollback

```bash
./scripts/restore.sh --list                  # list backups
./scripts/restore.sh <backup-dir> --dry-run  # preview
./scripts/restore.sh <backup-dir>            # restore exact recorded paths
./scripts/restore.sh                         # restore most recent backup
```

`restore.sh` only touches paths recorded in the chosen `manifest.json`:
existing entries are restored with `cp -a`; entries that did not exist when
the backup was made are removed. Nothing outside the manifest is deleted.
To fully roll back an install+apply, use the backup whose `action` is
`install` referenced by `preInstallBackup` in
`~/.local/share/unity-ambiance/install-manifest.json` (or printed by
`install.sh` at the end). Re-login or restart Plasma/apps after restore.

## 7. Uninstall

```bash
./scripts/uninstall.sh --dry-run
./scripts/uninstall.sh
```

`uninstall.sh` reads `install-manifest.json` and:

- removes project-installed colour schemes, Plasma Styles, Kvantum themes,
  Global Themes, layout templates and wallpaper packages, or restores the
  pre-existing versions from the install backup if they existed before;
- reverts config keys (`ColorScheme`, `LookAndFeelPackage`, `widgetStyle`,
  `Icons Theme`, `plasmarc Theme name`, `plasmarc Wallpaper Image`,
  `cursorTheme`, Kvantum `theme`, `ksplash Theme`) only if their current
  values belong to this theme; restores old values or removes keys that were
  absent before;
- deletes the project state directory `~/.local/share/unity-ambiance`;
- preserves `kde-backups/`, all backups, the legacy
  `~/.local/share/plasma/desktoptheme/UnityAmbiance`, and unrelated user
  files/config keys.

Re-login/restart applications to reload restored configuration.

## 8. Sandbox testing without touching the desktop

The installer supports test isolation variables:

- `UNITY_AMBIANCE_SANDBOX=1` — relaxes HOME legacy hash check in validation
  (system reference check remains).
- `UNITY_AMBIANCE_BACKUP_ROOT=<dir>` — alternate backup root instead of
  `<project>/kde-backups`.

`tests/test-install-sandbox.sh` builds a temporary HOME with sentinel configs,
stubs Plasma CLI helpers, and exercises the full lifecycle; it never touches
the real desktop. See `docs/testing.md`.

## 9. Manual selection in System Settings

After a bare install, the packages are visible in KDE System Settings:
Colours (`UnityAmbiance`, `UnityAmbiance-Dark`), Plasma Style
(`UnityAmbiance6`, `UnityAmbiance6-Dark`), Global Theme (Unity Ambiance /
Unity Ambiance Dark), and Kvantum Manager (`UnityAmbiance`,
`UnityAmbiance-Dark`). Note that applying the Global Theme via System Settings
may offer KDE's layout reset (Ambiance Modern); to preserve current panels,
select individual components or use `scripts/install.sh --apply` instead.
