# Unity Ambiance for KDE Plasma 6 — Workspace Rules

Mandatory project invariants enforced for every change in this repository:

1. **Single-Source Versioning (`VERSION`):**
   - Never manually search-and-replace version numbers across files.
   - Always run `python3 scripts/bump-version.py <X.Y.Z>` to update `VERSION`, all 24 `metadata.json` packages, fallback literals (`scripts/lib.sh`, `configurator/state.py`, `configurator/ui/{index.html,app.js}`, `window-decoration/material-decoration/CMakeLists.txt`, `scripts/generate-*.py`), and docs/wiki references together.
   - Always add a corresponding `## [<X.Y.Z>]` section at the top of `CHANGELOG.md`.
   - Before committing, verify zero drift with `python3 scripts/bump-version.py --check`.

2. **Theme, Variant & Base Symmetry (`ambiance` vs `breeze`):**
   - Design/token/theme changes belong in `design/tokens/*.json` and `scripts/generate-*.py` (regenerate via `./scripts/build.sh` rather than hand-editing generated outputs).
   - Keep **both** `ambiance` (Kvantum/Yaru) and `breeze` (`--theme-base breeze`) working symmetrically across `scripts/apply-theme.sh`, `scripts/apply-layout.sh`, `scripts/configure-top-bar.py`, `scripts/install.sh`, and `configurator/`.
   - For `com.github.antroids.application-title-bar`, remember exact `IconTheme` enum indices: `0 = Plasma` (glows when checked), `1 = Breeze`, `2 = Aurorae`, `3 = Oxygen`.
   - Whenever User-visible strings or options change in `configurator/ui/`, update all 10 locales in `configurator/ui/i18n.js` (zero missing keys) and keep preset counts synchronized in docs (`README.md`, `packaging/README.md`, `docs/`, `wiki/`).

3. **Portability & Atypical Launch Paths:**
   - Never hardcode personal user paths (`/home/<user>`) or machine-specific library paths.
   - All bash entrypoints/scripts using `BASH_SOURCE[0]` must resolve symlinks before computing `PROJECT_ROOT`.
   - Support read-only `$PROJECT_ROOT` (XDG fallbacks via `scripts/lib.sh` and `configurator/state.py`), POSIX/Freedesktop quoting for paths with spaces/apostrophes, and multiarch Qt6 detection (`qtpaths6`/`qtpaths` + `x86_64`/`aarch64`/`lib64`/`lib`).
   - If existing user configs need automatic adjustment on upgrade, bump `MIGRATION_EPOCH` in `scripts/version-check.py`, implement the migration in `scripts/install.sh`, and add a regression test in `tests/test-versioning.py`.

4. **Mandatory Pre-Commit Quality Gate:**
   - After final edits, run `bash tests/run-all.sh` and confirm `ALL TEST SUITES PASSED` before committing/pushing.
   - Never stage unrelated local screenshots/banners/backups (`git status --short` review before `git add`).
   - For full release/audit/consistency procedures, follow `.agents/skills/release-and-qa-workflow/SKILL.md`.
