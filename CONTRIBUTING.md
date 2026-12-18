# Contributing — Unity Ambiance for KDE Plasma 6

This project builds the Unity Ambiance Light/Dark theme suite for KDE Plasma 6.
Read `README.md`, `docs/architecture.md`, `docs/design-system.md` and the ADRs
in `docs/adrs/` before making changes.

## Ground rules

- **Single source of truth:** edit `design/tokens/*.json` for design changes,
  then regenerate with `./scripts/build.sh`. Do not hand-edit generated files
  such as `colors/*.colors`, `plasma/**`, `kvantum/UnityAmbiance*`,
  `gtk/themes/**`, `icons/**`, `wallpapers/**`, `splash/**`, or
  `look-and-feel/**` without updating the generator.
- **Never touch the legacy theme or system files in `scripts/*.sh`:** do not
  modify `~/.local/share/plasma/desktoptheme/UnityAmbiance`,
  `/usr/share/Kvantum/`, system Material Decoration files, or `/etc`, and never
  invoke `sudo`/`doas` inside `scripts/*.sh` (only root `setup.sh` may invoke
  `sudo` for explicit `--install-deps`, `--install-humanity-icons`, or system
  Qt6 plugin placement on Wayland `cap_sys_nice`).
- **No silent layout changes:** Plasma panel layouts may only be changed by an
  explicit `--layout` request after a backup. Do not add layout calls to
  `--apply` or to Global Theme application.
- **Cross-version Plasma 6 portability:** use `detect_qdbus()` instead of
  hard-coding `qdbus6`, never run `plasmashell --version` with
  `QT_QPA_PLATFORM=offscreen` (use `detect_plasma_version` / `libPlasma.so.6.*`),
  and keep `src/globalmenu` decoupled from `KDecoration3` (`--globalmenu-only`).
- **No fake implementations:** do not add placeholder packages, assets or
  claims. Document known limitations (such as GTK4 AppMenu) accurately in
  `docs/implementation-status.md` and `docs/compatibility.md`.
- **Licensing:** project-owned code/assets are MIT; Kvantum derivatives are
  GPL-3.0-or-later (`kvantum/NOTICE.md`); the window decoration fork in
  `window-decoration/material-decoration/` is GPL-2.0-or-later. Do not copy
  unverified third-party artwork or icon sets into the project.
- **Safe scripts:** shell scripts must pass `bash -n`, use `set -euo pipefail`,
  never delete unrelated user files, and create manifest backups before
  modifying anything.
- **Quality checks:** before submitting changes run:

  ```bash
  ./scripts/build.sh
  ./tests/run-all.sh
  ```

- **Status discipline:** update `docs/implementation-status.md` and
  `CHANGELOG.md`. Use only `Not Started`, `In Progress`, `Blocked`,
  `Implemented`, `Tested`, `Verified`; mark `Verified` only after the relevant
  test has actually been run on the target environment.

## Changing colours or geometry

1. Edit `design/tokens/colors.json` (or dimensions/typography/states).
2. Run `./scripts/build.sh`; this regenerates the contrast report, colour
   schemes, Plasma Styles, Kvantum themes, wallpapers/splash/previews and
   Global Themes.
3. Run `./scripts/validate.sh`. Contrast checks must stay at 0 failures.
4. Inspect `docs/contrast-report.md` and update the relevant ADR if a token
   decision changes.
5. For Kvantum palette transitions not covered by the generator's mapping,
   extend `scripts/generate-kvantum-themes.py` and keep the GPL attribution.

## Changing the Plasma Style contract

`scripts/plasma-contract.json` records the 56-file Plasma 6.7 SVGZ contract
(file names, view boxes, semantic element IDs) extracted from the installed
Breeze Plasma Style. It is used only as a structural contract; no Breeze
artwork is copied. If Plasma changes its contract, extract the new contract
into a separate file, review the diff, and update
`scripts/generate-plasma-styles.py` and `docs/components.md`.

## Tests and live verification

- Static/sandbox tests never touch the live desktop. `tests/test-install-sandbox.sh`
  uses a temporary `HOME`, stubbed Plasma CLI tools and a temporary backup root.
- Live application (applying a variant or layout to the real desktop) must be
  done deliberately by a user with backups, and reported accurately in
  `docs/testing.md` and `docs/implementation-status.md`.
- If you test on Wayland/Plasma, record scaling levels, resolutions, panel sizes
  and multi-monitor setup used.

## Reporting issues

Include Plasma/Qt versions, session type (Wayland/X11), the command used, the
backup directory created, relevant sanitized log output and whether the test
was static, sandboxed or live.
