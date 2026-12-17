# ADR 0004 — Kvantum theme adaptation and GPL licensing

- Status: Accepted
- Date: 2026-12-17
- Context: The specification asks for a Light Kvantum theme using installed
  `KvAmbiance` as a starting point and a Dark variant. Phase 0 required
  licence verification and forbade overwriting system `KvAmbiance`.

## Decision

- Verified from `/usr/share/doc/qt-style-kvantum-themes/copyright` that
  `KvAmbiance` is GPL-3.0-or-later, Copyright 2014–2026 Pedram Pourang
  (Tsu Jan), upstream https://github.com/tsujan/Kvantum.
- `scripts/generate-kvantum-themes.py` reads system
  `/usr/share/Kvantum/KvAmbiance` and writes project-owned derived themes:
  - `kvantum/UnityAmbiance/UnityAmbiance.kvconfig` + `.svg`
  - `kvantum/UnityAmbiance-Dark/UnityAmbiance-Dark.kvconfig` + `.svg`
  The generator maps KvAmbiance colours to the shared light/dark tokens (accent,
  selection, hover, header, tooltip, window/base surfaces, dark overrides)
  while retaining the upstream KvAmbiance structure.
- System `KvAmbiance` files are never modified. The themes install only under
  `~/.config/Kvantum/UnityAmbiance*`.
- Derived files carry GPL-3.0-or-later attribution in headers and in
  `kvantum/NOTICE.md`; `LICENSE` records the licence exception, while the rest
  of the project remains MIT.
- `install.sh --apply` selects the installed user theme in
  `~/.config/Kvantum/kvantum.kvconfig` and sets `widgetStyle=kvantum` only if
  the Qt6 Kvantum plugin (`libkvantum.so`) is present. Backups allow rollback.
- `validate.sh` verifies the system KvAmbiance file hash fixture is unchanged
  and the generated SVG parses as XML.

## Consequences

- The repository contains GPL-3.0-or-later derivative files under `kvantum/`;
  redistribution must preserve attribution and GPL terms for those files.
- If the shared palette changes, `scripts/build.sh` regenerates the Kvantum
  files from the system reference; palette mapping lives in
  `scripts/generate-kvantum-themes.py`.
- Live visual verification of Qt6 apps using the user theme remains a manual
  acceptance step (not performed during Phase 2 development).
