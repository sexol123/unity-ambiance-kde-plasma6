# ADR 0001 — Package identifiers and user-local install roots

- Status: Accepted
- Date: 2026-12-17
- Context: The user's legacy Plasma 5-era theme is installed at
  `~/.local/share/plasma/desktoptheme/UnityAmbiance` and must remain untouched.
  The specification requires project-owned Light/Dark packages and a
  user-local installer with no system-wide changes.

## Decision

Use distinct project identifiers that cannot collide with the legacy theme or
system themes:

| Artifact | Light ID | Dark ID | Installed (user) path |
|---|---|---|---|
| Colour scheme | `UnityAmbiance` | `UnityAmbiance-Dark` | `~/.local/share/color-schemes/<ID>.colors` |
| Plasma Style | `UnityAmbiance6` | `UnityAmbiance6-Dark` | `~/.local/share/plasma/desktoptheme/<ID>` |
| Kvantum theme | `UnityAmbiance` | `UnityAmbiance-Dark` | `~/.config/Kvantum/<ID>` |
| Global Theme | `org.ambiance.unity.desktop` | `org.ambiance.unitydark.desktop` | `~/.local/share/plasma/look-and-feel/<ID>` |
| Layout template | `org.ambiance.unity.classic` | `org.ambiance.modern` (shared) | `~/.local/share/plasma/layout-templates/<ID>` |
| Wallpaper package | `UnityAmbiance` | `UnityAmbiance-Dark` | `~/.local/share/wallpapers/<ID>` |

Project source directories keep the same names: `plasma/UnityAmbiance6*`,
`colors/UnityAmbiance*.colors`, `kvantum/UnityAmbiance*`,
`look-and-feel/org.ambiance.unity*.desktop`, `wallpapers/UnityAmbiance*`.

`install.sh` and all other scripts are user-local only and never invoke `sudo`.
System locations (`/usr/share/...`) are never written. The legacy
`~/.local/share/plasma/desktoptheme/UnityAmbiance` is not a managed target;
`validate.sh` checks a recorded hash fixture for it and for system
`/usr/share/Kvantum/KvAmbiance`.

## Consequences

- The legacy theme can coexist with the new suite and can still be selected.
- `plasma-apply-desktoptheme` / L&F defaults select `UnityAmbiance6` /
  `UnityAmbiance6-Dark`, not the old `UnityAmbiance`.
- Kvantum and colour-scheme names do not include `6`; the Plasma Style retains
  `6` to avoid the legacy name collision. Documentation and `migration-map.md`
  use this exact naming.
