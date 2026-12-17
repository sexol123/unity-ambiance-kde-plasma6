# ADR 0006 — Installer, backup, restore and uninstall contract

- Status: Accepted
- Date: 2026-12-17
- Context: The specification requires a safe user-level installer with
  `--apply light|dark`, explicit `--layout`, backups in
  `kde-backups/YYYY-MM-DD_HH-MM-SS/` with `manifest.json`, and
  `restore.sh`/`uninstall.sh` that never delete pre-existing user files or
  unrelated data.

## Decision

### Install (`scripts/install.sh`)

- User-local only; never uses `sudo` or system paths.
- Runs `scripts/validate.sh --quick` before changes unless `--skip-validation`.
- Creates a pre-install backup covering all managed destination paths,
  the project state directory, KDE config files touched by `--apply`, and
  Plasma panel config. Then installs packages by copying into the user
  directories listed in ADR 0001.
- Writes `~/.local/share/unity-ambiance/install-manifest.json` listing target
  path, kind, source, pre-existing flag, and backup path for pre-existing
  entries.
- `--apply light|dark` calls `scripts/apply-theme.sh`, which itself backs up
  the config files it is about to touch with action label `apply-<variant>`.
- `--layout unity-classic|ambiance-modern` calls `scripts/apply-layout.sh`
  ONLY when explicitly passed; it backs up appletsrc/plasmarc with action
  label `layout-<name>` before evaluating the Plasma Shell script. It fails
  safely without changing anything if Plasma Shell's D-Bus scripting interface
  is unreachable.
- `--lim` exits with status 2 and explains that LIM is Phase 3; no files are
  changed.

### Apply (`scripts/apply-theme.sh`)

- Sets colour scheme (via `plasma-apply-colorscheme` or direct KDE config
  merge fallback), Plasma Style (`plasmarc` + helper), Kvantum theme config and
  `widgetStyle=kvantum` (only if Qt6 plugin found), Yaru icons/cursors only if
  installed, splash theme and L&F marker, and wallpaper package/config.
- Never calls `plasma-apply-lookandfeel` (which could reset panels/applets),
  never edits appletsrc, never changes KWin decoration. Global Theme defaults
  preserve `library=materialdecoration`, `theme=Material`.

### Backup (`scripts/backup.sh`, `scripts/lib.sh`)

- Backup folder naming: `<BACKUP_ROOT>/YYYY-MM-DD_HH-MM-SS` (suffix `_N` on
  collision), default `<project>/kde-backups/` overridable via
  `UNITY_AMBIANCE_BACKUP_ROOT` for tests.
- Each backup contains `files/NNNN` copies (`cp -a`) and `manifest.json`
  (`schemaVersion: 1`, project/version, action, UTC timestamp, HOME, entries
  with path, existed flag, backup path, kind, SHA-256 for regular files or
  symlink target). Entries that did not exist record `existed: false`.

### Restore (`scripts/restore.sh`)

- Restores exactly the paths in the chosen backup's `manifest.json` (defaults
  to most recent backup; `--dry-run` previews; `--list` lists backups).
- For entries that existed, removes current path and copies backup back.
- For entries that did not exist at backup time, removes the path created
  later. It never touches paths not present in the manifest.

### Uninstall (`scripts/uninstall.sh`)

- Uses `install-manifest.json` to remove only targets installed by this
  project; if a target existed before install, restores its backup copy.
- Restores each touched config key (ColorScheme, LookAndFeelPackage,
  widgetStyle, Icons Theme, plasmarc Theme name/Wallpaper Image, cursorTheme,
  Kvantum theme, ksplash Theme) to its pre-install value only if the current
  value is one of ours; removes the key if it was absent before. Unrelated
  keys and unrelated files are preserved.
- Removes project state dir; preserves `kde-backups/`, backups, legacy
  `~/.local/share/plasma/desktoptheme/UnityAmbiance` and system files.

## Evidence

`tests/test-install-sandbox.sh` exercises `--lim` rejection, light install
(with config fallback), negative layout check without `--layout`, restore
round-trip, dark install with layout, backup manifest checks, uninstall and
custom backup: 78 assertions pass in an isolated temp HOME with stub helpers.

## Consequences

- Multiple backups may exist per install (install, apply, layout); each is
  self-describing via `action` in `manifest.json`. Use `restore.sh <dir>` with
  the install backup for a full package+config rollback.
- A live restore requires re-login/restart of Plasma applications to reload
  configuration.
