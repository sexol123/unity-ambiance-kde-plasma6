---
name: release-and-qa-workflow
description: >-
  Structured quality, cross-file consistency, versioning, portability, and
  pre-release verification workflow for Unity Ambiance for KDE Plasma 6.
  Activate before committing, bumping versions, polishing UI/themes/scripts,
  or publishing changes.
---

# Release & QA Consistency Workflow

Run this checklist before finalizing any feature, fix, polish pass, or release.

## 1. Cross-File Consistency Audit

Check every touched subsystem against its paired locations:

- **Visual Configurator & Presets:**
  - `configurator/state.py` (`PRESETS`, `build_command`, `format_cli_preview`)
  - `configurator/ui/index.html`, `configurator/ui/app.js`, `configurator/ui/style.css`
  - `configurator/ui/i18n.js` — all **10 locales** (`en, ru, uk, de, fr, es, it, pl, pt, nl`) must have matching keys.
  - Preset count (`len(PRESETS)`) in `README.md`, `packaging/README.md`, `docs/compatibility.md`, `docs/implementation-status.md`, `wiki/Home.md`, `wiki/Visual-Configurator.md`, `wiki/Architecture-and-Development.md`.
- **Desktop / Icon / Installer Tracking:**
  - `configurator/unity-ambiance-configurator.desktop.in` & `configurator/unity-ambiance-configurator.svg`
  - `configurator/server.py` (`ensure_desktop_entry`, `FAVICON_SVG`)
  - `scripts/install.sh`, `scripts/lib.sh` (`installed_asset_paths`), `scripts/uninstall.sh`
- **Themes, Top Bar & Plasmoids (`ambiance` & `breeze`):**
  - `scripts/apply-theme.sh`, `scripts/apply-layout.sh`, `scripts/configure-top-bar.py`
  - `widgetButtonsIconsTheme`: `1` = implicit Breeze icons (never `0`/Plasma for Breeze), `2` = Aurorae.
  - `plasmoids/org.ambiance.unity.{globalmenu,session,workspaceswitcher}/` — check spacing, alignment, light/dark colors, and `metadata.json`.
  - If `window-decoration/material-decoration/` C++ sources changed, run `./scripts/build-decoration.sh` and remind the user to run `./setup.sh --upgrade --rebuild-decoration`.
- **Upgrade Migrations:**
  - When changing default config keys or fixing live config bugs, increment `MIGRATION_EPOCH` in `scripts/version-check.py`, add idempotent migration in `scripts/install.sh`, and assert it in `tests/test-versioning.py`.

## 2. Portability & Atypical Paths Check

- Verify no `/home/<user>` literals exist outside synthetic unit-test fixtures.
- Verify any new bash script under `scripts/` resolves symlinks on `BASH_SOURCE[0]` before sourcing `lib.sh`.
- Verify temporary/build/backup paths fall back cleanly to `XDG_STATE_HOME` / `XDG_CACHE_HOME` when `$PROJECT_ROOT` is read-only.
- Verify `.desktop`, `env`, and CSS paths handle spaces and apostrophes safely.

## 3. Version Synchronization (Single Command)

When bumping version (`X.Y.Z`):

1. Run:
   ```bash
   python3 scripts/bump-version.py X.Y.Z
   ```
2. Add a `## [X.Y.Z] — YYYY-MM-DD — ...` release section at the top of `CHANGELOG.md` listing only verified changes.
3. Verify zero version drift across all 40+ tracked files:
   ```bash
   python3 scripts/bump-version.py --check
   ```

## 4. Mandatory Verification & Clean Commit

1. Run the full 12-suite test runner after all final edits:
   ```bash
   bash tests/run-all.sh
   ```
   Require `ALL TEST SUITES PASSED` and exit code `0` (`validate-project.py` also executes `bump-version --check`, `CHANGELOG` heading check, preset-count sync, and `/home/<user>` guard).
2. Inspect `git status --short` carefully so untracked local screenshots, banners, or temporary files are not staged unintentionally.
3. Commit and push only after all checks pass cleanly.
