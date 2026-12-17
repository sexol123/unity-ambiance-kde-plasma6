# Testing — Unity Ambiance for KDE Plasma 6

This document records tests that exist, what was actually run, and what
remains for live acceptance. No test during Phase 2 development modified the
live user desktop, the legacy UnityAmbiance theme, system KvAmbiance, system
Material Decoration or system files.

## 1. Test commands

```bash
# Run all automated test suites in sequence
./tests/run-all.sh

# Full static/project validation (read-only)
./scripts/validate.sh

# Component & integration suites
python3 ./tests/plasma/test-plasma-theme.py
python3 ./tests/kvantum/test-kvantum.py
./tests/appmenu/test-gtk-lim.sh
./tests/decoration/test-decoration.sh
./tests/integration/test-setup-and-packaging.sh

# Isolated sandbox lifecycle test (temp HOME, stubbed Plasma helpers)
./tests/test-install-sandbox.sh

# kpackagetool6 package install test into isolated XDG dirs
./tests/test-kpackages.sh

# Read-only environment/component compatibility report
./scripts/compatibility-check.sh

# Regenerate all artifacts (only when tokens/generators are edited)
./scripts/build.sh
```

`validate.sh --quick` skips full documentation/forbidden-file checks and is
used by `install.sh`. `validate.sh --no-packages` skips `kpackagetool6`.

## 2. Automated checks implemented

### `scripts/validate.sh`

1. `bash -n` syntax for all `scripts/*.sh`.
2. `python3 -m py_compile` for all `scripts/*.py` (bytecode cache removed
   afterwards).
3. `scripts/contrast-check.py` (regenerates `docs/contrast-report.md`; must
   report 0 failures).
4. `scripts/validate-project.py`:
   - token files exist/parse, required colour tokens present and valid
     `#RRGGBB`;
   - both `.colors` files: ASCII KConfig, all required groups and keys,
     `R,G,B` values, effect keys, colour scheme name, `[WM]` keys;
   - both Plasma Styles: metadata, `plasmarc`, `colors`, exactly 56 SVGZ,
     every contract file exists, gzip/XML parse, unique IDs, all contract IDs
     present, `current-color-scheme` present, no Breeze references/system
     paths; regression checks that every painted primitive resolves an
     explicit or inherited fill, `ViewHover`/`ButtonHover` resolve to neutral
     alternate tokens, 144 task state tile groups exist with no stroked
     focus/hover boxes and orange indicator stripes on focus/attention/
     progress;
   - Kvantum: `.kvconfig`/`.svg` exist, required sections/keys, attribution
     text, SVG XML parse and non-trivial size, `NOTICE.md`;
   - Global Themes: metadata/structure, defaults consistency with tokens,
     colour scheme copy SHA-256 equal to `colors/`, splash/preview/wallpaper/
     layout files exist, image dimensions (wallpapers 1920×1080, 2560×1440,
     3840×2160; previews 600×337, 1920×1080, 300×169);
   - wallpapers/splash assets and layout metadata/scripts;
   - script safety checks (no sudo/doas invocation, no
     `plasma-apply-lookandfeel` call in install/apply, `--lim` guard, files
     present, Kvantum config path is uppercase `Kvantum/kvantum.kvconfig` in
     apply/lib/uninstall and sandbox tests);
   - full mode: required docs exist, forbidden runtime/config files
     (`kdeglobals`, `kwinrc`, `plasmarc`, `.env`, SSH keys, databases) absent,
     no file > 8 MiB.
5. XML/JSON well-formedness across source SVGs, QML dirs, kvantum, all JSON.
6. `kpackagetool6 --type ... --show` for both Plasma Styles, both Global
   Themes and both Layout Templates.
7. Reference hash integrity (`tests/fixtures/reference-hashes.json`):
   - legacy `~/.local/share/plasma/desktoptheme/UnityAmbiance` directory
     (117 files, SHA-256 per file) unchanged — skipped only when
     `UNITY_AMBIANCE_SANDBOX=1` for temp HOME tests;
   - system `/usr/share/Kvantum/KvAmbiance` directory (2 files, SHA-256)
     unchanged.
8. Mutation guard: no `sudo`/`doas` invocations and no scripts targeting the
   legacy theme path for modification.

### `tests/test-install-sandbox.sh`

Creates a temporary HOME/XDG tree with sentinel `kdeglobals`, `plasmarc`,
`kvantum.kvconfig`, `ksplashrc`, `kcminputrc`, `appletsrc` and legacy
`desktoptheme/UnityAmbiance` files, plus stub `plasma-apply-*` (returning
failure to force config fallback) and `qdbus6` (logging calls). It runs:

1. `install.sh --lim` → expected failure, explains Phase 3, creates no backups
   and installs nothing.
2. `install.sh --apply light` (validation enabled):
   - installs all packages (56 SVGZ, Kvantum, Global Themes, layouts,
     wallpapers), manifest exists;
   - config keys checked (ColorScheme, widgetStyle, Icons, LookAndFeelPackage,
     plasmarc Theme/Wallpaper, Kvantum theme, splash, cursor);
   - uppercase `~/.config/Kvantum/kvantum.kvconfig` updated and lowercase
     `~/.config/kvantum` is absent;
   - unrelated `CustomUserKey` preserved;
   - panel appletsrc sentinel unchanged and no qdbus6 layout-check call
     (negative no-layout proof);
   - pre-install backup manifest includes appletsrc; legacy sentinel intact.
3. `restore.sh <pre-install-backup> --dry-run` → plan only, no removals;
   `restore.sh <pre-install-backup>` → installed dirs/state removed,
   pre-existing colour scheme restored, kdeglobals/widgetStyle/Kvantum/splash
   restored, panels and legacy intact.
4. `install.sh --apply dark --layout unity-classic --skip-validation`:
   - dark config selection verified across schemes/styles/Kvantum/splash/
     wallpaper;
   - qdbus6 called for layout and Unity Classic script submitted; layout backup
     action `layout-unity-classic` verified;
   - `uninstall.sh --dry-run` leaves state; `uninstall.sh` removes dark
     packages/state, restores pre-existing colour scheme, reverts touched
     config keys (including removing `plasmarc Wallpaper Image` which was
     absent before), preserves unrelated key, legacy theme and backups.
5. `backup.sh --action custom-test <file>` → manifest action/entry/kind
   verified.

## 3. Actual test results (2026-12-17, Full Suite: Phase 2 + Phase 3 LIM + Phase 4 Packaging)

| Check | Result |
|---|---|
| `./scripts/build.sh` | PASS — regenerated contrast report, colour schemes, dark-shell Plasma Styles, Kvantum themes, wallpapers/splash/previews, Global Themes, GTK presets. |
| `./scripts/validate.sh` | PASS — full mode, `validate-project.py` 2475 checks PASS. |
| `scripts/contrast-check.py` | PASS — 36 configured pairs, 0 failures. |
| `tests/plasma/test-plasma-theme.py` | PASS — 32 assertions (dark-shell `plasma/*/colors`, 16×16 `group-expander-*`, dark `plasmoidheading` footer, `timer`/`plot-background`, panel colours). |
| `tests/kvantum/test-kvantum.py` | PASS — 12 assertions (SVG border/contrast fixes, ≥ 4.5:1 text contrast, GPL attribution). |
| `tests/appmenu/test-gtk-lim.sh` | PASS — 11 assertions (`gtk-lim.py` configure/unconfigure, `unity-ambiance.sh` `GTK_MODULES` conflict filter). |
| `tests/test-kpackages.sh` | PASS — 20 assertions (all 6 Plasma packages install and pass `--show` in isolated XDG dirs). |
| `tests/test-install-sandbox.sh` | PASS — 133 assertions (`--lim`, `ButtonsOnLeft=XIAN`, `dock.height=64`, LIM/AppMenu layout de-duplication, light/dark apply, restore, uninstall, custom backup). |
| `tests/decoration/test-decoration.sh` | PASS — CTest 18 passed, 0 failed, 1 skipped (`tabletreply` Wayland-only under `offscreen`). |
| `tests/integration/test-setup-and-packaging.sh` | PASS — 18 assertions (`setup.sh --help/--print-deps`, `build-deb.sh` `.deb` metadata and contents). |
| `scripts/compatibility-check.sh` | PASS — 0 warnings, 0 critical failures on host. |
| Live visual/scaling/multi-monitor tests | In progress — automated build/sandbox/CTest suites pass; live verification of `./setup.sh --apply dark --layout unity-classic --lim` (and Light) after session re-login remains a manual acceptance step below. |

Note: `validate.sh` final full run after all documentation is written is the
authoritative pass; record any later changes here as they happen. The fixed
tree is already installed and applied Dark; to re-check or switch variants run
`./scripts/apply-theme.sh dark|light` (or `./scripts/install.sh --apply ...`),
then re-login/restart Qt apps so Kvantum reloads, and repeat the checklist
below. If `kdeglobals [KDE] widgetStyle` reverts to `Breeze` after a session
restart, re-run apply or choose Kvantum in System Settings before judging
Kvantum rendering. Pre-existing Material Decoration
(`ActiveBorderUsesAccent=true`) can draw an orange active-window outline
independently of this theme; the current Dark spot-check showed no outline,
but the external setting remains untouched; see `docs/troubleshooting.md`.

## 4. Manual live acceptance checklist (to be performed with backups)

Before running: `./scripts/compatibility-check.sh`; ensure backups /
`kde-backups/` writable; confirm current configs and legacy theme hashes are
recorded (`./scripts/validate.sh`).

1. `./scripts/install.sh --apply light`; re-login/restart as needed.
   - Verify colours (window `#F2F1F0`, dark headers/panels, orange accents),
     Plasma Style (panels, popups, dialogs, buttons, checkboxes, radio,
     switches, tabs, scrollbars, sliders, tooltips, calendar, system tray,
     notifications, OSD).
   - Verify Kvantum-styled Qt app (if plugin installed) and icon/cursor theme;
     verify wallpaper applied; verify panel layout and KWin decoration
     unchanged.
2. Switch to dark with `./scripts/apply-theme.sh dark` or
   `./scripts/install.sh --apply dark`; repeat checks with dark palette.
3. Test scaling 100/125/150/200% and resolutions 1920×1080, 2560×1440,
   3840×2160; test panel sizes, long titles, large menus, active/inactive
   window switching, multi-monitor, dialogs/tooltips/OSD, splash, lockscreen.
4. Explicitly test `./scripts/install.sh --layout unity-classic` and
   `ambiance-modern`; verify backup exists, panels match spec, rollback with
   `restore.sh` works and re-login restores panels.
5. Verify `./scripts/restore.sh <install-backup>` and `./scripts/uninstall.sh`
   on live user tree roll back configs/packages while legacy theme, system
   files and unrelated user data remain untouched.

Record actual outcomes in this file and update `implementation-status.md`
statuses (use `Verified` only after live checks pass).
