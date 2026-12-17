# ADR 0008 — Material Decoration fork for Phase 3 LIM

- Status: Accepted (Implemented in Phase 3)
- Date: 2026-12-17
- Context: LIM (Locally Integrated Menu) is a central feature of the target
  suite, and the existing system Material Decoration provides LIM, menu
  search, mnemonics and window-state handling. Overwriting the system plugin
  or the user's `kdecoration_materialrc` is forbidden.

## Decision (for Phase 3)

- Fork upstream `/home/serhii/material-decoration` (GPL-2.0-or-later,
  commit `4670e7a`, C++20/Qt6/KF6, current plugin ID
  `com.github.guiodic.material`, KCM `org.kde.kdecoration.material.kcm`,
  config `kdecoration_materialrc`) into the project tree in Phase 3.
- Assign a project-owned plugin ID (for example
  `org.ambiance.unity.decoration`) and separate settings file (for example
  `kdecoration_unityambiancerc`) so the system plugin and existing Material
  config remain untouched.
- Install the forked plugin and KCM user-level (user Qt plugin/KDecoration
  path, e.g. under `~/.local/lib` / `~/.local/share`, verified during Phase
  3), never overwrite `/usr/lib/x86_64-linux-gnu/qt6/plugins/org.kde.kdecoration3/materialdecoration.so`.
- Preserve upstream functionality: LIM menus in titlebar, menu search,
  mnemonics, tiling popup, window-state handling and behavior. Use
  `UseSystemColors` (default true) so Ambiance/Light and Dark palettes follow
  the active KDE colour scheme; define an Ambiance titlebar/menu profile
  (dark `#3C3B37` header for Light, dark variant surfaces, orange accent)
  without modifying current Material rc.
- Provide `--lim` activation path in Phase 3 only, with backup/restore and
  tests. Phase 2 keeps `--lim` rejected (exit 2) and does not ship a
  non-functional decoration package. Theme-only operation must work with the
  currently installed Material Decoration untouched.
- An Aurorae fallback may be documented only if needed; it cannot provide LIM.

## Implementation status

- Forked into `window-decoration/material-decoration`, renamed to
  `org.ambiance.unity.decoration` / `unityambiancedecoration_kcm` /
  `kdecoration_unityambiancerc`, customized to a 30 px dark graphite titlebar
  gradient (with `updateColors()` aligned for Light/Dark), 22 px left circle
  buttons, built via `scripts/build-decoration.sh`, and activated via
  `install.sh --lim`.
