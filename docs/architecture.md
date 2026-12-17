# Architecture — Unity Ambiance for KDE Plasma 6

## 1. Overview

Unity Ambiance for KDE Plasma 6 is a **data-and-generator based theme
distribution** for KDE Plasma 6. Rather than maintaining dozens of hand-edited
theme files that drift apart, the project keeps one shared design-token set and
a small set of reproducible generators that produce every installable package.
All runtime components are independent KDE/desktop artifacts with their own
metadata; the Global Theme and installer compose them.

```text
design/tokens/*.json
        │
        ├── scripts/contrast-check.py ───────────────► docs/contrast-report.md
        ├── scripts/generate-color-schemes.py ──────► colors/UnityAmbiance*.colors
        ├── scripts/generate-plasma-styles.py ──────► plasma/UnityAmbiance6{,-Dark}/
        │        (uses scripts/plasma-contract.json as structure contract)
        ├── scripts/generate-kvantum-themes.py ─────► kvantum/UnityAmbiance{,-Dark}/
        │        (reads system /usr/share/Kvantum/KvAmbiance as GPL-3.0+ base)
        ├── scripts/generate-assets.py ─────────────► wallpapers/, splash/
        └── scripts/generate-look-and-feel.py ──────► look-and-feel/org.ambiance.unity*.desktop/
                 (bundles colour scheme, splash, previews, wallpapers, layout script)
```

`scripts/build.sh` runs the pipeline in order. `scripts/validate.sh` checks
syntax, contrast, package structure, SVGZ contracts, package metadata
(`kpackagetool6`) and reference-file integrity without installing or applying
anything.

## 2. Runtime components and install locations

| Component | Installed path (user) | Selected by |
|---|---|---|
| Colour scheme | `~/.local/share/color-schemes/UnityAmbiance*.colors` | `kdeglobals [General] ColorScheme` |
| Plasma Style | `~/.local/share/plasma/desktoptheme/UnityAmbiance6*` | `plasmarc [Theme] name` |
| Kvantum theme | `~/.config/Kvantum/UnityAmbiance*` | `~/.config/Kvantum/kvantum.kvconfig [General] theme` and `kdeglobals [KDE] widgetStyle=kvantum` |
| Global Theme | `~/.local/share/plasma/look-and-feel/org.ambiance.unity*.desktop` | `kdeglobals [KDE] LookAndFeelPackage`, splash via `ksplashrc` |
| Layout templates | `~/.local/share/plasma/layout-templates/org.ambiance.*` | Plasma layout selection / explicit `apply-layout.sh` |
| Wallpaper packages | `~/.local/share/wallpapers/UnityAmbiance*` | `plasmarc [Wallpaper] Image` / `plasma-apply-wallpaperimage` |
| Splash | inside Global Theme `contents/splash` | `ksplashrc [KSplash] Theme` |
| State | `~/.local/share/unity-ambiance/install-manifest.json` | `uninstall.sh` |

No component requires root. System files are never targets. The legacy
`~/.local/share/plasma/desktoptheme/UnityAmbiance` is not a managed path and
is checked for unchanged content by validation.

## 3. Design boundaries

- **Design tokens** (`design/tokens/`) are the only source for colours,
  geometry, typography and interaction states. Generators must not introduce
  incompatible values.
- **Plasma Style** is an original procedural SVG implementation against the
  Plasma 6.7 file/element contract (`scripts/plasma-contract.json`, extracted
  from Breeze purely as structure). Breeze artwork and old UnityAmbiance
  artwork are not copied.
- **Kvantum** themes are the only GPL-derived files (adapted from
  `KvAmbiance`, GPL-3.0-or-later). They are isolated under `kvantum/` with
  `kvantum/NOTICE.md`; the rest of the project is MIT. The generator never
  writes to `/usr/share/Kvantum`.
- **Global Themes** bundle copies for KDE packaging convenience (colour
  scheme, showcase/preview images, splash, wallpaper package, layout script),
  but `install.sh` installs top-level packages individually so each can be
  updated/validated independently. Global Theme `defaults` preserves the
  installed Material Decoration (`materialdecoration` / `Material`).
- **Window decoration, LIM and GTK AppMenu** are Phase 3 and absent from the
  Phase 2 runtime. Theme application never depends on them, never calls
  `plasma-apply-lookandfeel` (which might reset layouts), and never edits
  panel applets unless `--layout` is given.

## 4. Installer lifecycle

```text
install.sh
  ├── validate.sh --quick (unless --skip-validation)
  ├── create_backup(install, targets + state + config + appletsrc)
  ├── copy packages into ~/.local/share and ~/.config/Kvantum
  ├── write ~/.local/share/unity-ambiance/install-manifest.json
  ├── if --apply light|dark: apply-theme.sh (own backup; config/helpers only)
  └── if --layout ...:       apply-layout.sh (own backup; D-Bus Plasma Shell script)
```

- `lib.sh` implements backups: `kde-backups/YYYY-MM-DD_HH-MM-SS/` with
  `files/NNNN` copies and a JSON `manifest.json` (entries record existence,
  kind, SHA-256/symlink target). `UNITY_AMBIANCE_BACKUP_ROOT` overrides the
  backup root for sandbox tests.
- `kde-config-merge.py` provides dependency-free KConfig/INI merge, get, set
  and unset helpers used by apply/restore/uninstall.
- `restore.sh` restores exactly the paths listed in a chosen backup manifest.
- `uninstall.sh` uses the install manifest: removes project targets, restores
  any pre-existing replaced files from their backup, reverts only config keys
  whose current values belong to this theme, preserves unrelated files,
  `kde-backups/` and the legacy theme.
- `compatibility-check.sh` is read-only: reports OS/session/tool versions,
  package validity via `kpackagetool6 --show`, optional components (Kvantum,
  Yaru), applet availability, legacy presence and root warning.

## 5. Repository layout (actual)

```text
README.md, LICENSE, CHANGELOG.md, CONTRIBUTING.md
design/tokens/{colors,dimensions,typography,states}.json
design/svg/{titlebar,components}-{light,dark}.svg
design/reference/README.md, design/components/README.md
colors/UnityAmbiance.colors, UnityAmbiance-Dark.colors
plasma/UnityAmbiance6/, plasma/UnityAmbiance6-Dark/
kvantum/UnityAmbiance/, kvantum/UnityAmbiance-Dark/, kvantum/NOTICE.md
look-and-feel/org.ambiance.unity.desktop/, org.ambiance.unitydark.desktop/
wallpapers/UnityAmbiance/, wallpapers/UnityAmbiance-Dark/
splash/UnityAmbiance/, splash/UnityAmbiance-Dark/
layouts/unity-classic/, layouts/ambiance-modern/
scripts/{build,validate,install,uninstall,backup,restore,compatibility-check,
         apply-theme,apply-layout,lib}.sh
scripts/{generate-*,contrast-check,validate-project,kde-config-merge}.py
scripts/plasma-contract.json
tests/test-install-sandbox.sh, tests/test-kpackages.sh, tests/fixtures/reference-hashes.json
docs/ (audit, environment, migration-map, architecture, design-system, components,
       compatibility, installation, testing, troubleshooting, contrast-report,
       implementation-status, changelog, adrs/)
window-decoration/, gtk/, icons/, cursors/, packaging/   (reserved for later phases)
```

## 6. Build requirements and reproducibility

- Build: Bash, Python 3 (stdlib; Pillow for raster assets), gzip.
- Validation: `kpackagetool6` optional for package metadata checks; bash/python
  syntax and all Python checks otherwise sufficient.
- SVGZ gzip headers use `mtime=0`; images are deterministically generated.
- No Node.js, Rust, compilers or network access are needed for Phase 2.
- Target runtime: KDE Plasma 6 (tested against 6.7.4 contract), Wayland or X11,
  user-local packages. Kvantum Manager/Qt6 Kvantum plugin and Yaru themes are
  optional enhancements detected at apply/check time.

## 7. Phase boundaries

- **Phase 2 ("Theme without LIM")**: Plasma Styles (`UnityAmbiance6*`), colour schemes, Kvantum themes, Global Themes, splash, wallpapers, layout templates, validation, backup/restore/uninstall.
- **Phase 3 ("Theme + LIM")**: forked Material Decoration with project-owned plugin ID/settings (ADR 0008), `--lim` activation (`window-decoration/`, `setup.sh` system plugin copy when `kwin_wayland` has `cap_sys_nice`), GTK3 AppMenu Wayland integration and duplicate-module conflict resolution (ADR 0009), optional GTK visual preset.
- **Phase 4 ("Packaging & Polish")**: `setup.sh` cross-distro setup, `packaging/debian/`, gradient panel/dialog shadows, Light Dolphin toolbar parity, top-panel order & single-line clock, and `--unity-maximized`.
