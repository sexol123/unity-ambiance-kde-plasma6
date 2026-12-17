# ADR 0010 — GTK visual styling scope in Phase 2

- Status: Accepted (Phase 2 preserved; optional `--lim` GTK presets added in Phase 3)
- Date: 2026-12-17
- Context: The specification asks for coordinated Qt/GTK/Plasma appearance and
  notes an optional GTK preset in the migration map, while Phase 2 is defined
  as the Theme without LIM and must not alter GTK AppMenu wiring. Current user
  GTK3/GTK4 config uses Yaru-dark / Papirus-Colors and custom colors.css.

## Decision

- Phase 2 ships no GTK CSS theme files in `gtk/themes/` and makes no changes
  to `~/.config/gtk-3.0` or `~/.config/gtk-4.0`.
- Qt/Plasma and Kvantum style Qt applications; existing installed Yaru GTK
  styling remains responsible for GTK app visuals, and the installer only
  selects Yaru icon/cursor themes for KDE. This avoids shipping an untested
  GTK CSS override and avoids conflict with AppMenu module configuration.
- A future optional GTK visual preset may be added in Phase 3 or later only if
  it is tested on GTK3/GTK4 Wayland apps, backed up, and explicit-apply;
  colour-token-derived GTK CSS is out of scope for Phase 2 claims.

## Consequences

- Standard Phase 2 installation and `--apply` continue to leave `~/.config/gtk-3.0`
  and `~/.config/gtk-4.0` untouched (inheriting Yaru).
- Phase 3 adds `scripts/generate-gtk-themes.py` (`gtk/themes/UnityAmbiance{,-Dark}/`)
  and `scripts/gtk-lim.py`, applied **only** when `--lim` is passed and cleanly
  reverted on `restore.sh` / `uninstall.sh`.
