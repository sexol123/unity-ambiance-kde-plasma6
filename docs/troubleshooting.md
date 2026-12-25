# Troubleshooting — Unity Ambiance for KDE Plasma 6

All commands are run from `~/Projects/unity-ambiance-plasma6`. Every install,
apply or layout operation leaves a manifest-backed backup under
`kde-backups/`; if something goes wrong, inspect with
`./scripts/restore.sh --list` and roll back with
`./scripts/restore.sh <backup-dir>` (preview with `--dry-run`).

## Theme installed but colours/Plasma Style did not change immediately

`apply-theme.sh` uses `plasma-apply-colorscheme`,
`plasma-apply-desktoptheme`, `plasma-apply-cursortheme` and
`plasma-apply-wallpaperimage` when available. If a helper cannot reach the
running session, the script falls back to updating KDE config files
(`kdeglobals`, `plasmarc`, `ksplashrc`, `kcminputrc`, Kvantum config) and
prints a warning. Log out and back in (or restart plasmashell/apps) to reload
configuration. Check the current keys:

```bash
python3 scripts/kde-config-merge.py get ~/.config/kdeglobals General ColorScheme
python3 scripts/kde-config-merge.py get ~/.config/plasmarc Theme name
python3 scripts/kde-config-merge.py get ~/.config/Kvantum/kvantum.kvconfig General theme
```

## Wallpaper warning: "plasma-apply-wallpaperimage did not complete"

The helper needs a running Plasma session. The wallpaper package is installed
under `~/.local/share/wallpapers/UnityAmbiance[-Dark]` and `plasmarc` is set,
but the application was not confirmed. Set it manually in System Settings →
Wallpaper (select "Unity Ambiance" / "Unity Ambiance Dark") or run
`plasma-apply-wallpaperimage ~/.local/share/wallpapers/UnityAmbiance`
inside the live session.

## `--apply` printed "Kvantum style plugin not found"

The installer keeps `widgetStyle` unchanged when no Qt6 `libkvantum.so` is
found under `/usr/lib`/`/usr/local/lib`. Install `qt6-style-kvantum` (system
package) if you want Kvantum styling, then rerun
`./scripts/apply-theme.sh light|dark`. The theme files are already installed
in `~/.config/Kvantum/`.

## Yaru or Humanity icon/cursor warnings (`Icon theme "Humanity" not found`)

If `Yaru` / `Yaru-dark` icon or cursor themes are not installed, the installer
keeps your current theme and prints a warning. Install the system Yaru theme
or select another icon/cursor set in System Settings.

On Debian/Ubuntu/PikaOS, Yaru's `index.theme` lists `Humanity` as a fallback
parent, which can emit harmless `kf.iconthemes: Icon theme "Humanity" not found.`
messages in logs. Install the optional package with:

```bash
./setup.sh --install-humanity-icons
```

## `--layout` fails: cannot reach Plasma Shell scripting interface

`apply-layout.sh` requires a Qt6 D-Bus CLI (`qdbus6`, `qdbus-qt6`, or `qdbus` —
automatically detected across Debian/Ubuntu/Arch/Fedora/openSUSE) and a running
Plasma 6 session (`org.kde.plasmashell /PlasmaShell`). If the interface is
unreachable, the script exits **before changing panels**; your layout is
untouched. Run it from within the Plasma Wayland/X11 session after logging in.

If the layout script was submitted but you want your previous panel
configuration back, restore the `layout-*` backup printed by the script:

```bash
./scripts/restore.sh --list | head
./scripts/restore.sh kde-backups/<layout-backup-dir>
./scripts/restart-plasma.sh   # works on both systemd and non-systemd distros
```

## Panels changed after choosing the Global Theme in System Settings

Our `install.sh --apply` never calls `plasma-apply-lookandfeel` and never
changes panels. However, selecting the Global Theme in KDE System Settings
may show KDE's layout reset option; accepting it runs the L&F package's
`contents/layouts/org.kde.plasma.desktop-layout.js` (Ambiance Modern). If
that happened and you want the previous layout back, restore the install
backup's `plasma-org.kde.plasma.desktop-appletsrc` (or the layout backup) with
`./scripts/restore.sh <backup-dir>`, then re-login. To avoid surprises use
`./scripts/install.sh --apply light|dark` plus explicit `--layout` only when
desired.

## Legacy `UnityAmbiance` theme still present / selected

This is intentional. The project installs new IDs (`UnityAmbiance6` /
`UnityAmbiance6-Dark` for Plasma Style; `UnityAmbiance` /
`UnityAmbiance-Dark` for colour schemes and Kvantum) and never modifies
`~/.local/share/plasma/desktoptheme/UnityAmbiance`. If KDE still shows the old
theme after apply because your config had it selected elsewhere, choose
`UnityAmbiance6` / `UnityAmbiance6-Dark` in System Settings or rerun
`./scripts/apply-theme.sh`. You can keep the old theme installed as a
fallback; uninstall never removes it.

## Window decoration not appearing or reverting on Wayland (`cap_sys_nice`)

On many distributions (including PikaOS, Debian, Fedora, Arch), `/usr/bin/kwin_wayland`
has Linux file capability `cap_sys_nice=ep`. This sets `AT_SECURE=1`, causing
glibc/Qt6 to ignore user-level `QT_PLUGIN_PATH`.

**Solution:** Run `./setup.sh --lim` (without `sudo`; it prompts for `sudo` only
to install `org.ambiance.unity.decoration.so`, `org.ambiance.unity.neutral.decoration.so`,
and `unityambiancedecoration_kcm.so` into the system Qt6 plugin directory), then
log out and back in. Run `./setup.sh --doctor` to verify the exact paths.

## Duplicate "Unity Ambiance" and "Unity Ambiance Flat" decorations

Older builds shipped an extra `org.ambiance.unity.flat.decoration.so` plugin.
Current versions replace it with **Unity Ambiance Neutral** (`org.ambiance.unity.neutral.decoration.so`,
accent-free Close button) and expose **Classic Unity 7 (Matte)** vs **Modern Flat (Yaru)**
directly inside the KCM configuration dialog. Re-running `./setup.sh --lim` (or
`./setup.sh --uninstall-system-lim`) automatically removes the obsolete flat `.so`.

## GTK3/GTK4 apps don't follow Unity Ambiance or show old colours

1. Run `./setup.sh --doctor` to verify that `~/.config/gtk-3.0/gtk.css` and
   `~/.config/gtk-4.0/gtk.css` import the active Unity Ambiance preset.
2. Re-apply with `./setup.sh --configure --apply dark` (or `light`) and restart
   running GTK apps.
3. For **Flatpak** GTK apps, run `./setup.sh --flatpak-gtk` so sandboxed apps
   can read `~/.config/gtk-3.0` and `~/.config/gtk-4.0`.
4. If GTK3 apps on Wayland fail to export Global Menu / LIM, check
   `~/.config/gtk-3.0/settings.ini` for `appmenu-gtk-module` (X11-only module
   that KDE's `kde-gtk-config` sometimes re-adds). Run `./setup.sh --build-gtk-appmenu --lim`
   and re-login so `appmenu-gtk-module-wayland` is used instead.

## Maximized Firefox or Chromium still shows its own Close/Min/Max buttons inside the tab bar

Firefox and Chromium-based browsers enable Client-Side Decorations (CSD) by default, so KWin's `BorderlessMaximizedWindows=true` cannot hide their internal tab-bar buttons. Use the built-in reversible browser integration options (also available in `./unity-ambiance-configurator` under **Apps & Integrations → Browsers**):

```bash
# Recommended: native Unity KWin titlebar (disappears completely when maximized)
./setup.sh --configure --firefox-mode ssd --chromium-mode ssd

# Alternative for Firefox: keep compact tabs in floating windows, hide buttons when maximized/fullscreen
./setup.sh --configure --firefox-mode csd-hide-max
```

Restart Firefox after applying, and **close Chromium/Chrome/Brave/Edge/Vivaldi before applying** so it does not overwrite `Preferences` on exit.

## Maximized windows have no Close/Minimize/Maximize buttons

If `BorderlessMaximizedWindows=true` is enabled in `~/.config/kwinrc`, maximized
windows hide their titlebar and rely on a top-panel applet such as
**Application Title Bar** (`com.github.antroids.application-title-bar`,
https://store.kde.org/p/2135509). Either install that applet and run
`./scripts/apply-layout.sh unity-classic --unity-maximized`, or disable
borderless maximized windows via:

```bash
python3 scripts/kde-config-merge.py set ~/.config/kwinrc Windows BorderlessMaximizedWindows false
qdbus6 org.kde.KWin /KWin reconfigure
```

## Duplicate menus (both top-panel Global Menu and titlebar LIM visible)

Choose your preferred pairing with `--menu-mode`, `--global-menu-visibility`,
and `--hide-lim-maximized`:

```bash
# Always-on LIM in titlebar + top-panel Global Menu ONLY when maximized/fullscreen
./setup.sh --configure --menu-mode unity-lim

# Smart hybrid: top-panel Global Menu + LIM on unmaximized windows only
./setup.sh --configure --menu-mode both --hide-lim-maximized

# Top-panel Global Menu only (hide LIM in all titlebars)
./setup.sh --configure --menu-mode global

# Titlebar LIM only (omit Global Menu from top panel)
./scripts/apply-layout.sh unity-classic --menu-mode lim
```

## Unity Global Menu (`--menu-mode unity-lim`) does not appear on maximized windows

1. Verify `org.ambiance.unity.globalmenu` is installed and active on your top
   panel by running `./setup.sh --doctor`.
2. Ensure `libunityglobalmenuplugin.so` is installed (`./scripts/build-decoration.sh --globalmenu-only`
   on Plasma 6.0–6.2, or `./setup.sh --lim` on Plasma 6.3+), then reload Plasma
   with `./scripts/restart-plasma.sh` (or log out and back in).
3. If your top panel previously had standard `org.kde.plasma.appmenu`, re-run
   `./setup.sh --configure --menu-mode unity-lim` — `apply-theme.sh` upgrades or
   inserts `org.ambiance.unity.globalmenu` on the live top panel automatically.

## Plasma 6.0–6.2 says KDecoration3 is unavailable

The C++ LIM window decorations (`Unity Ambiance` & `Unity Ambiance Neutral`)
require **KDecoration3** (introduced in **KDE Plasma 6.3**). On Plasma
6.0–6.2, `./setup.sh` and the Visual Configurator automatically detect the
Plasma version, build only the standalone **Unity Global Menu**
(`--globalmenu-only`, requiring only `ECM` + `Qt6`), and keep Aurorae / your
existing window decoration without failing.

## Visual Configurator browser does not open or sudo password prompt fails

- `./unity-ambiance-configurator` prints a localized localhost URL
  (`http://127.0.0.1:<port>/`) to the terminal. Copy and open it in any browser,
  or pass `--port <N>` / `--no-browser`.
- For actions that need `sudo` (installing distro packages or copying system
  Qt6 plugins on Wayland `cap_sys_nice`), the configurator uses
  `configurator/askpass.sh` (`kdialog --password`). If `kdialog` is not
  installed, run the command shown in the configurator's preview directly in a
  terminal instead.

## Plasma Shell disappeared after running `plasmashell --replace` manually

Running `plasmashell --replace` directly in a terminal binds Plasma to that
terminal's job/session, so closing Konsole kills `plasmashell`. Always use the
included safe restart helper instead (works on both systemd and non-systemd
distributions):

```bash
./scripts/restart-plasma.sh
```

## Uninstall says install manifest not found

`uninstall.sh` uses `~/.local/share/unity-ambiance/install-manifest.json`.
If it is missing (for example after a full `restore.sh` of the pre-install
backup, or if packages were copied manually), uninstall cannot know which
targets were installed by the project. You can inspect/restore backups or
manually remove only the project-owned destinations listed in
`docs/installation.md` (never remove the legacy `UnityAmbiance` theme). To
restore prior state, use `./scripts/restore.sh <install-backup-dir>`.

## Restore/uninstall left config pointing at theme files that no longer exist

`uninstall.sh` reverts keys only if their current value is one of this
project's IDs, and restores the pre-install value from the install backup
(or removes the key if it was absent before). If you changed those keys
manually after installing, uninstall intentionally leaves them alone. Set
your preferred values in System Settings or restore the relevant backup:

```bash
./scripts/backup.sh --list
./scripts/restore.sh --list
./scripts/restore.sh kde-backups/<backup-dir> --dry-run
./scripts/restore.sh kde-backups/<backup-dir>
```

## Kvantum theme renders oddly / wrong colours

Kvantum themes are adapted from GPL-3.0+ `KvAmbiance`. Verify Qt apps use
Kvantum (`kdeglobals [KDE] widgetStyle=kvantum`) and that
`~/.config/Kvantum/kvantum.kvconfig` (capital **K**) contains
`[General] theme=UnityAmbiance` or `UnityAmbiance-Dark`. Kvantum ignores a
lowercase `~/.config/kvantum/kvantum.kvconfig`; older builds of this project
mistakenly wrote that path. If such a lowercase file exists and has no other
purpose, remove it manually after checking it; the installer never deletes
pre-existing files it did not record. Restart/relaunch Qt applications (or
re-login) after changing the Kvantum theme, because running apps keep the
previous style until reloaded.

If the uppercase config is correct but Qt apps still look like Breeze, check
`~/.config/kdeglobals [KDE] widgetStyle` as well. On a live session this key
was rewritten from `kvantum` back to `Breeze` shortly after apply (while
`~/.config/kdedefaults/kdeglobals` still said `kvantum`). Re-run
`./scripts/apply-theme.sh dark` (or `light`), or choose Kvantum in System
Settings → Colors & Themes → Application Style, then restart Qt applications
and check again.

## Orange outline around the active window

Without `--lim`, theme installation does not modify KWin decorations. A
pre-existing Material Decoration may have `~/.config/kdecoration_materialrc
[Windeco] ActiveBorderUsesAccent=true`, which draws an orange accent border
around the active window. Change it in **System Settings → Window Decorations**
(or set `ActiveBorderUsesAccent=false` in that file). Under `--lim`, `Unity
Ambiance` and `Unity Ambiance Neutral` use their own isolated
`~/.config/kdecoration_unityambiancerc` and never touch system Material
Decoration or system `KvAmbiance`.

## Light “panels” have dark background by design

Both Light and Dark Plasma Styles use graphite/dark panel backgrounds to
preserve Ambiance's dark-panel identity. This is intentional (ADR 0003,
`docs/components.md`). If panel text has poor contrast under a custom panel
colour configuration, configure panel text/icons appropriately in System
Settings or report it as a visual issue for a future token adjustment.

## Validation fails on reference integrity hash

`validate.sh` compares hashes in `tests/fixtures/reference-hashes.json`
against the legacy user theme and system `/usr/share/Kvantum/KvAmbiance`.
If one of those changed because you or a package update modified it (not this
project), restore the original files or update the fixture deliberately after
review; never use this as a reason to overwrite the legacy theme. In an
isolated temp HOME for tests, set `UNITY_AMBIANCE_SANDBOX=1` so the legacy
HOME check is skipped (system check still runs).

## Where to get more detail

```bash
./scripts/compatibility-check.sh
./scripts/validate.sh
./scripts/restore.sh --list
cat docs/implementation-status.md
cat docs/compatibility.md
```
