# Reference notes

This directory is reserved for future design reference extracts. In Phase 2,
all visual references were inspected read-only and their decisions documented
instead of copying third-party assets:

- Specification and palette starting values: `~/Plan.odt` (Phase 0 extract
  notes in `docs/environment.md`, `docs/audit.md`, `docs/migration-map.md`).
- Legacy `~/.local/share/plasma/desktoptheme/UnityAmbiance` — visual/history
  reference only; never modified or copied (unverified licence).
- System `/usr/share/plasma/desktoptheme/default` (Breeze 6.7.4) — structural
  contract only; element IDs/view boxes extracted to
  `scripts/plasma-contract.json`; no artwork copied.
- System `/usr/share/Kvantum/KvAmbiance` — GPL-3.0-or-later base adapted into
  project-owned Kvantum themes; see `kvantum/NOTICE.md` and ADR 0004.
- Current installed icon/cursor themes (Yaru/Yaru-dark) — referenced as
  optional fallbacks, not bundled.
- Typography — system Noto Sans / Ubuntu / DejaVu Sans, not bundled.

See `docs/design-system.md` and `docs/adrs/` for resulting decisions and
`design/svg/` for original prototypes.
