# Migration Map — Old Unity Ambiance / References to Plasma 6 Suite

Date: 2026-12-17 (updated at end of Phase 2; originally 2026-12-16)
Purpose: map existing artefacts and contracts to the new project outputs for
the two delivery stages, without modifying any source reference.

## 1. Target identifiers and install paths

| Item | Value |
|---|---|
| Project root | `/home/serhii/Projects/unity-ambiance-plasma6` |
| Plasma Style Light / Dark | `UnityAmbiance6` / `UnityAmbiance6-Dark` |
| Colour schemes Light / Dark | `UnityAmbiance` / `UnityAmbiance-Dark` |
| Kvantum themes Light / Dark | `UnityAmbiance` / `UnityAmbiance-Dark` |
| Global Theme Light / Dark | `org.ambiance.unity.desktop` / `org.ambiance.unitydark.desktop` |
| Layout templates | `org.ambiance.unity.classic` (Unity Classic), `org.ambiance.modern` (Ambiance Modern) |
| Wallpaper packages | `UnityAmbiance` / `UnityAmbiance-Dark` |
| Splash theme IDs | same as Global Theme IDs (`org.ambiance.unity*.desktop`) |
| Installer contract | `scripts/install.sh` with `--apply light\|dark`, explicit `--layout` (plus optional `--unity-maximized`), and explicit `--lim`; `setup.sh` for distro deps & system KWin plugin install when `kwin_wayland` uses `cap_sys_nice`; backups in `kde-backups/YYYY-MM-DD_HH-MM-SS/` with `manifest.json`; `restore.sh`, `uninstall.sh` |
| Reference-only legacy theme | `~/.local/share/plasma/desktoptheme/UnityAmbiance` (never modified) |
| Reference-only system Kvantum | `/usr/share/Kvantum/KvAmbiance` (never modified) |

Notes on naming reconciliation with Phase 0: colour scheme and Kvantum theme
IDs are `UnityAmbiance` / `UnityAmbiance-Dark` (without `6`); only the Plasma
Style keeps the `6` suffix (`UnityAmbiance6` / `UnityAmbiance6-Dark`) to avoid
colliding with the legacy user Plasma theme directory named `UnityAmbiance`.
Global Themes install under `~/.local/share/plasma/look-and-feel/`; layout
templates under `~/.local/share/plasma/layout-templates/`; wallpapers under
`~/.local/share/wallpapers/`.

## 2. Artifact migration matrix

| Area | Existing source/reference | Gap or change required | Target output | Status / Stage |
|---|---|---|---|---|
| Plasma Style metadata | Old `metadata.desktop` (`X-Plasma-API=5.0`, no `metadata.json`) | KF6 `metadata.json` (`KPackageStructure: Plasma/Theme`), new IDs `UnityAmbiance6*`, version/licence/author, `X-Plasma-API=5.0` | `plasma/UnityAmbiance6*/metadata.json` | Implemented + Tested (Phase 2) |
| Plasma Style SVG contract | Old 38 widget SVGs; Breeze 6.7.4 43 widgets + dialogs/opaque/solid/translucent/weather | 56-file contract per style, semantic element IDs and view boxes; original procedural SVG from tokens, seamless 9-slice frames, explicit fills and margin hints | `plasma/UnityAmbiance6*` (56 SVGZ each) | Implemented + Tested (Phase 2 + live fix pass); Dark live pass exposed fill/seam bugs, fixed and reinstalled live; screenshot spot-check passed; full widget re-check pending |
| Plasma Style colour handling | Old SVGs mostly hard-coded; only 1 used `current-color-scheme` | Full colour-scheme class palette in every SVG; panels/tooltips deliberately graphite dark in both variants | Plasma Styles + `scripts/generate-plasma-styles.py` | Implemented + Tested (Phase 2) |
| Plasma Style dialogs/background | Old dialog background; Breeze opaque/solid/translucent | All four opacity modes with matching margins/tiling hints | `plasma/UnityAmbiance6*/{dialogs,opaque,solid,translucent}/` | Implemented + Tested (Phase 2) |
| Plasma Style colours file | Old `colors` (dark palette, no `[Colors:Header]`) | Comment-free `colors` copy matching variant scheme | `plasma/UnityAmbiance6*/colors` | Implemented + Tested (Phase 2) |
| Plasma Style icons | Old `icons/` 70 files unverified licence; Breeze 66 | Policy: no bundled icons from unverified sources; rely on installed Yaru/Yaru-dark or Breeze fallback | Icon policy docs, Global Theme defaults | Decided (ADR 0005); `icons/` empty |
| Plasma Style `plasmarc` | Old lacks; Breeze has `[Theme] name=default` | Added to both styles | `plasma/UnityAmbiance6*/plasmarc` | Implemented + Tested (Phase 2) |
| KDE colour schemes | System `KvAmbiance.colors` (no Header); old dark `colors` | Both schemes with KDE 6 sections, effects, Header/HeaderInactive, Icon/Active, WM | `colors/UnityAmbiance{,-Dark}.colors` | Implemented + Tested (Phase 2) |
| Design tokens / contrast | Starting palette in specification | Shared token files + contrast fixes (`#67635E`, `#C23C0E` selection, dark `#FF9D7A`/`#F07746`) | `design/tokens/*.json`, `docs/contrast-report.md` | Implemented + Tested (Phase 2) |
| Kvantum Light | System `KvAmbiance` (GPL-3.0+ verified, Tsu Jan) | Adapt into project-owned Light theme with token colours, attribution, user-local install | `kvantum/UnityAmbiance/` | Implemented + Tested (Phase 2); GPL-3.0+ |
| Kvantum Dark | Old dark palette reference / current user Xen | Project-owned Dark theme with dark overrides and attribution | `kvantum/UnityAmbiance-Dark/` | Implemented + Tested (Phase 2); GPL-3.0+ |
| Kvantum selection | Current user config `theme=Xen` | Installer backs up config; `--apply` selects variant in uppercase `~/.config/Kvantum/kvantum.kvconfig` (Kvantum's actual path) and sets `widgetStyle=kvantum` if Qt6 plugin present; restore/uninstall revert | `scripts/apply-theme.sh`, `lib.sh`, `restore.sh`, `uninstall.sh` | Implemented + Sandbox Tested (Phase 2 + live fix pass); live uppercase config now `UnityAmbiance-Dark`, but live `kdeglobals widgetStyle` was later rewritten to `Breeze`; live rendering pending |
| Global Themes | Old package has no Global Theme | Create two L&F packages with metadata, defaults, colourscheme copy, splash, wallpapers, previews, layout script; preserve Material Decoration in defaults | `look-and-feel/org.ambiance.unity*.desktop` | Implemented + Tested (Phase 2); packages installed and Dark Look-and-Feel marker set live; full Global Theme apply/layout run pending |
| Splash screen | Breeze Splash.qml reference only | Original QML + original logo/busy SVG + original gradient backgrounds 1080p/1440p/2160p + previews | `splash/UnityAmbiance*` and L&F `contents/splash` | Implemented + Tested (Phase 2) |
| Wallpaper | System Pika wallpaper | Original aubergine/graphite + orange geometry wallpapers at three resolutions; package metadata | `wallpapers/UnityAmbiance*` | Implemented + Tested (Phase 2) |
| Icons/cursors/fonts | Papirus-Colors, Yaru, Noto Sans available; old icons unverified | Do not bundle; Global Theme defaults request Yaru/Yaru-dark + Yaru cursor; installer checks presence and keeps current otherwise; fonts system Noto Sans with fallbacks | L&F defaults, docs | Decided (ADR 0005); logic tested in sandbox |
| GTK visual styling | Current GTK3/4 Yaru-dark + custom CSS | ADR 0010: no GTK CSS in Phase 2; inherits installed Yaru; optional tested preset later | docs only | Decided; not implemented (Phase 2 scope) |
| Layouts | Current panels: left 146 (icontasks, kickerdash), bottom 152 (systemtray, digitalclock) | Two layout templates: Unity Classic (top panel + left dock, kickerdash/icontasks/systemtray/digitalclock) and Ambiance Modern (bottom panel, kickoff/pager/icontasks/spacer/systray/clock/showdesktop); applied only via explicit `--layout` | `layouts/unity-classic`, `layouts/ambiance-modern`, `scripts/apply-layout.sh` | Implemented + Tested with stub qdbus6 (Phase 2); live layout apply pending |
| Window decoration / LIM | System Material Decoration (GPLv2, active `materialdecoration`), upstream commit `4670e7a` | Fork with project-owned plugin ID (`org.ambiance.unity.decoration`) and settings file (`kdecoration_unityambiancerc`), LIM/search/mnemonics, dark graphite Ambiance titlebar palette, user-level staging + `setup.sh` system plugin install for `cap_sys_nice` `kwin_wayland` | `window-decoration/material-decoration/` | Implemented + Tested (Phase 3/4) |
| GTK3 AppMenu Wayland | Existing custom module (LGPLv3, commit `1e7a12e`) + distro module conflict | Best-effort build via `setup.sh --build-gtk-appmenu`, resolve duplicate module/config conflict at user/session level, test GTK3 Wayland; explicit `--lim` path | `gtk/appmenu-gtk-module-wayland/` | Implemented + Tested (Phase 3/4) |
| GTK4/Flatpak AppMenu | None installed / flatpak absent | Document limitation only; no unsupported claims | docs | Blocked / Phase 3 docs only |
| Backup/restore/uninstall | No prior project tooling | Manifest backups, exact restore, safe uninstall preserving pre-existing files/legacy/backups | `scripts/` + tests | Implemented + Sandbox Tested (Phase 2) |
| Validation/compatibility | No prior tooling | Build/validate/contrast/package/reference checks, read-only compatibility report | `scripts/validate.sh`, `validate-project.py`, `compatibility-check.sh` | Implemented + Tested (Phase 2) |
| Debian packaging | None | `.deb` packaging is Phase 4 | `packaging/debian/` (reserved) | Not Started — Phase 4 |
| Documentation | Plan + Phase 0 docs | Architecture, design, components, compatibility, installation, testing, troubleshooting, ADRs, status, changelog | `README.md`, `docs/`, `CHANGELOG.md`, `CONTRIBUTING.md`, `LICENSE` | Implemented + validated (Phase 2) |

## 3. Stage boundary mapping

### Stage A — Theme (without LIM) — Phase 2 delivery

Delivered and tested statically/in sandbox:

- Shared tokens, contrast report, ADRs, SVG prototypes.
- `UnityAmbiance6` / `UnityAmbiance6-Dark` Plasma Styles with full 56-file
  contract.
- `UnityAmbiance` / `UnityAmbiance-Dark` colour schemes and Kvantum themes.
- `org.ambiance.unity.desktop` / `org.ambiance.unitydark.desktop` Global
  Themes with original splash, wallpapers, previews and layout script.
- Original wallpaper/splash assets at 3 resolutions and preview sizes.
- Layout templates Unity Classic and Ambiance Modern, applied only with
  explicit `--layout`.
- User-local installer with `--apply light|dark`, `--layout`
  (`--unity-maximized` optional), and `--lim` (`setup.sh` handles distro deps
  and `cap_sys_nice` system KWin plugin placement), manifest backups, safe
  restore/uninstall, validation and compatibility scripts.
- Documentation set and status tracking.
- Does not require or activate LIM/Material Decoration fork or change GTK
  AppMenu environment.

Live visual application/acceptance remains a manual step (Phase 4/acceptance
checklist), not yet marked Verified. Observed SVG fill/seam, orange hover/task
and Kvantum config-path issues were fixed and covered by automated checks; the
fixed tree was re-installed and applied Dark live on 2026-12-17 at 01:28 local
(all 12 installed targets hash-match this build) and a desktop screenshot
spot-check passed. The full Light/Dark, scaling, multi-monitor, popup/menu/
splash, live Kvantum rendering and restore/uninstall checklist remains
pending.

### Stage B — Theme + LIM — Phase 3 (not started)

- Forked Material Decoration plugin/KCM/settings with project-owned ID,
  user-level install, Ambiance titlebar/menu colours, preserved LIM/search/
  mnemonics/window-state features; system Material plugin/config untouched.
- `--lim` explicit activation path.
- GTK3 AppMenu Wayland integration using existing module, duplicate-module
  conflict resolution, GTK3 Wayland tests; GTK4/Flatpak documented
  limitations only unless actually tested.
- LIM acceptance tests and rollback.

## 4. Resolved Phase 1 decisions (summary)

- Project-owned decoration plugin ID/settings filename strategy: Phase 3
  (`org.ambiance.unity.decoration`, separate rc filename; ADR 0008).
- GTK CSS decision: not shipped in Phase 2; inherits installed Yaru (ADR 0010).
- AppMenu systemd user unit vs `/etc/profile.d`: Phase 3 decision (ADR 0009).
- Layout specification fixed: Unity Classic top panel 28 px + left dock 48 px;
  Ambiance Modern bottom panel 40 px (ADR 0007).
- Asset provenance: no old-theme/Breeze artwork reused; Kvantum adapted from
  GPL-3.0+ KvAmbiance with attribution; original assets from tokens (ADR
  0003–0005).
- Typography: Noto Sans with Ubuntu/DejaVu Sans fallbacks; no bundled fonts
  (ADR 0005).
