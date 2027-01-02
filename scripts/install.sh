#!/usr/bin/env bash
# Install Unity Ambiance for KDE Plasma 6 into the current user's directories.
# Never uses sudo and never touches system-wide files or the legacy UnityAmbiance theme.
# SPDX-License-Identifier: MIT
set -euo pipefail
# shellcheck source=lib.sh
_self="${BASH_SOURCE[0]}"; while [[ -L "$_self" ]]; do _d="$(cd -- "$(dirname -- "$_self")" && pwd)"; _self="$(readlink -- "$_self")"; [[ "$_self" != /* ]] && _self="$_d/$_self"; done
source "$(cd -- "$(dirname -- "$_self")" && pwd)/lib.sh"; unset _self _d

usage() {
  cat <<'EOF'
Usage: install.sh [options]

Installs (user-local only):
  - colour schemes UnityAmbiance and UnityAmbiance-Dark
  - Plasma 6 Styles:
      * Modern Flat     : UnityAmbiance6 and UnityAmbiance6-Dark
      * Classic Backlit : UnityAmbiance6-Classic and UnityAmbiance6-Classic-Dark
  - Kvantum themes UnityAmbiance and UnityAmbiance-Dark
  - Global Themes org.ambiance.unity*.desktop (Flat and Classic Backlit editions)
  - Unity 2x2 Workspace Switcher applet (org.ambiance.unity.workspaceswitcher)
  - Unity Global Menu applet (org.ambiance.unity.globalmenu)
  - Unity Session Indicator applet (org.ambiance.unity.session)
  - layout templates org.ambiance.unity.classic and org.ambiance.modern
  - wallpaper packages UnityAmbiance and UnityAmbiance-Dark
  - FollowsColorScheme icon wrapper themes UnityAmbiance and UnityAmbiance-Dark
  - Aurorae top-panel button themes (Classic, Modern, Neutral, Modern-Neutral)
  - GTK3 & GTK4/libadwaita CSS presets
  - Unity Ambiance Configurator app launcher (desktop entry)

Options:
  --apply VARIANT          Apply colours, Plasma style, Kvantum, GTK3/GTK4,
                           icons/cursor, splash and wallpaper after installation
                           (dark, light, light-classic, or cream).
                           Does NOT change panel layout or KWin decoration.
  --theme-base BASE        Base visual theme when applying (--base alias):
                           ambiance (Ubuntu Unity Ambiance, default) or
                           breeze (KDE Breeze colors, Plasma Style, icons, widgets & GTK).
  --style EDITION          Design edition when applying (--design alias):
                           flat (default), classic (3D backlit tiles & smoky glass),
                           or legacy (use pre-existing user UnityAmbiance Plasma Style).
  --button-style STYLE     Window control button style (--buttons alias):
                           auto (default: modern flat Ubuntu for --style flat,
                           Unity 7 matte for --style classic, KDE Breeze for --theme-base breeze),
                           modern (flat Ubuntu Yaru circles), unity7 (classic Unity 7 matte
                           circles), or breeze (KDE Breeze chevrons/X).
  --button-position SIDE   Window button placement: auto (default: right for
                           ubuntu-modern / ambiance-modern, left for unity-classic),
                           left (Unity XIAN), or right (Ubuntu 26.10 / KDE
                           minimize, maximize, close) (alias: --button-pos).
  --no-button-accent       Use Neutral (no accent colour) Close button: selects
                           "Unity Ambiance Neutral" decoration with --lim, sets
                           CloseButtonUsesAccent=false, Neutral Aurorae & GTK buttons
                           (alias: --neutral-buttons).
  --accent COLOR           Optional accent colour preset or #RRGGBB across KDE,
                           Kvantum, GTK and KWin Close button:
                           default|orange|aubergine|purple|blue|teal|green|red|amber|pink|#RRGGBB
  --menu-mode MODE         Configure Global Menu & LIM pairing:
                           both (default: top-panel Global Menu + LIM in titlebars),
                           unity-lim (always-on LIM in titlebars + Global Menu ONLY
                           on maximized/fullscreen windows; alias: lim-maximized, hybrid),
                           global (top-panel Global Menu only; hides LIM),
                           lim (LIM in titlebars only; omits top-panel Global Menu),
                           none (standard in-window menubars; disables both).
  --global-menu-visibility MODE
                           Top-panel Unity Global Menu visibility (--global-menu-mode):
                           always (all windows), maximized (only maximized/fullscreen),
                           hover (on top-panel hover/Alt), maximized-hover (maximized + hover/Alt).
  --lim-visibility MODE    LIM titlebar visibility behaviour:
                           hover (default Unity 7: show on hover/Alt),
                           always (always visible),
                           always-caption-hover (always visible, reveal title on hover),
                           active-only (always visible on active window only),
                           active-hover (show on hover of active window only).
  --hide-lim-maximized     Hide LIM in titlebars of maximized windows (ideal with
                           top-panel Global Menu to avoid menu duplication).
  --show-lim-maximized     Keep LIM enabled on maximized windows (default).
  --lim-hamburger          Collapse titlebar LIM into a single hamburger button.
  --no-lim-hamburger       Show horizontal LIM menu items in titlebars (default).
  --lim-overflow-hover     Open LIM overflow (...) dropdown on hover (default).
  --no-lim-overflow-hover  Require clicking LIM overflow (...) button.
  --unity-workspaces       Configure KWin 2x2 virtual desktop grid (4 desktops, 2 rows)
                           with Grid View (Expo) + Slide effects (and place the Unity
                           Workspace Switcher tile when combined with --layout).
  --layout NAME            Explicitly apply a panel layout via Plasma Shell:
                           unity-classic, ubuntu-modern, or ambiance-modern
                           (aliases: classic, ubuntu, modern). Replaces panels after backup.
  --lim                    Explicit Phase 3 activation: build (if needed) and install
                           the user-local Unity Ambiance Decoration plugin/KCM
                           (via scripts/build-decoration.sh), write the Plasma env
                           script for Qt plugin discovery, select the decoration
                           in kwinrc, resolve the GTK3 AppMenu module conflict and
                           activate the GTK CSS preset. Requires a re-login/Plasma
                           restart to load the plugin.
  --rebuild-decoration     Force rebuilding the decoration plugin before --lim.
  --no-build-decoration    With --lim, fail instead of auto-building if staging is missing.
  --unity-maximized        With --layout unity-classic, integrate Application Title Bar
                           (matching configs/application-title-bar.cfg) on the top panel
                           and enable BorderlessMaximizedWindows=true.
  --full-topbar-preset     Sync an existing Application Title Bar applet with the full
                           Unity preset from configs/application-title-bar.cfg.
  --menu-density MODE      Context & dropdown menu item padding:
                           comfortable (default, KDE Breeze-like), compact (Unity 7 /
                           KvAmbiance), or spacious (relaxed).
  --toolbar-arrows MODE    Kvantum toolbar button menu dropdown arrows:
                           subtle (default, thin 5 px tarrow), hidden (hide Back/Forward
                           delayed-popup arrows), or standard (9 px arrow).
  --font-mode MODE         UI font handling: ubuntu (default), keep (preserve existing
                           KDE/GTK fonts; alias: --keep-fonts), or noto (Noto Sans).
  --font-size PT           UI font point size (8-14, default 10).
  --font-weight WEIGHT     UI font weight: regular (default), medium, light, or bold.
  --launch-animation MODE  App launch & window animation: keep (default), none, bounce,
                           blink, or glide.
  --dock-size PX           Left dock thickness for unity-classic / ubuntu-modern (40-64).
  --firefox-mode MODE      Optional Firefox/Gecko titlebar/CSD integration:
                           keep (default), ssd (native Unity titlebar; clean maximized
                           under BorderlessMaximizedWindows), csd-hide-max (compact
                           floating tabs + hide CSD buttons when maximized/fullscreen),
                           or restore (revert overrides).
  --chromium-mode MODE     Optional Chromium/Chrome/Brave/Edge/Vivaldi/Opera integration:
                           keep (default), ssd (Use system Unity titlebar; clean
                           maximized top bar), or restore (revert overrides).
  --tray-icons[=MODE]      Opt-in system tray icon tweak: padding (default: keeps
                           original icons & colours, normalises inner margins at
                           16-32 px) or monochrome (symbolic monochrome SVGs;
                           alias: --monochrome-tray).
  --tray-padding PX        Optical margin in px on 22x22 tray slot (0-5, default 3; 0 = no padding).
  --no-tray-icons          Disable and remove optional tray icon overrides
                           (alias: --revert-tray-icons).
  --no-gtk                 Skip GTK3/GTK4 settings/CSS harmonisation during --apply.
  --skip-validation        Skip running scripts/validate.sh --quick first.
  -h, --help               Show this help.
  --version                Show version.

Backups are written to kde-backups/YYYY-MM-DD_HH-MM-SS/ with manifest.json.
Rollback: scripts/restore.sh [backup-dir]
EOF
}

apply_variant=""
theme_base="ambiance"
style_edition="flat"
button_style="auto"
button_position="auto"
explicit_button_position=0
no_button_accent=0
accent_spec=""
menu_mode="both"
explicit_menu_mode=0
global_menu_visibility=""
lim_visibility=""
hide_lim_maximized=""
lim_hamburger=""
lim_overflow_mode=""
lim_overflow_icon=""
lim_overflow_hover=""
layout_name=""
skip_validation=0
lim=0
rebuild_decoration=0
no_build_decoration=0
unity_maximized=0
unity_workspaces=0
full_topbar_preset=0
menu_density="comfortable"
toolbar_arrows="subtle"
font_mode="ubuntu"
font_size="10"
font_weight="regular"
launch_animation="keep"
dock_size="52"
explicit_dock_size=""
firefox_mode="keep"
chromium_mode="keep"
tray_icons_mode=""
tray_padding="3"
no_gtk=0
explicit_button_accent=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --apply)
      [[ $# -ge 2 && "$2" != -* ]] || die "--apply requires dark, light, light-classic, or cream"
      apply_variant="$2"; shift 2 ;;
    --apply=*)
      apply_variant="${1#*=}"; shift ;;
    --theme-base|--base)
      [[ $# -ge 2 && "$2" != -* ]] || die "$1 requires ambiance or breeze"
      theme_base="$2"; shift 2 ;;
    --theme-base=*|--base=*)
      theme_base="${1#*=}"; shift ;;
    --style|--design)
      [[ $# -ge 2 && "$2" != -* ]] || die "$1 requires flat, classic, or legacy"
      style_edition="$2"; shift 2 ;;
    --style=*|--design=*)
      style_edition="${1#*=}"; shift ;;
    --button-style|--buttons)
      [[ $# -ge 2 && "$2" != -* ]] || die "$1 requires auto, modern, unity7, or breeze"
      button_style="$2"; shift 2 ;;
    --button-style=*|--buttons=*)
      button_style="${1#*=}"; shift ;;
    --button-position|--button-pos)
      [[ $# -ge 2 && "$2" != -* ]] || die "$1 requires auto, left, or right"
      button_position="$2"; explicit_button_position=1; shift 2 ;;
    --button-position=*|--button-pos=*)
      button_position="${1#*=}"; explicit_button_position=1; shift ;;
    --no-button-accent|--neutral-buttons)
      no_button_accent=1; explicit_button_accent=1; shift ;;
    --button-accent)
      no_button_accent=0; explicit_button_accent=1; shift ;;
    --accent)
      [[ $# -ge 2 && "$2" != -* ]] || die "--accent requires a preset name or #RRGGBB"
      accent_spec="$2"; shift 2 ;;
    --accent=*)
      accent_spec="${1#*=}"; shift ;;
    --menu-mode)
      [[ $# -ge 2 && "$2" != -* ]] || die "--menu-mode requires both, unity-lim, global, lim, or none"
      menu_mode="$2"; explicit_menu_mode=1; shift 2 ;;
    --menu-mode=*)
      menu_mode="${1#*=}"; explicit_menu_mode=1; shift ;;
    --global-menu-visibility|--global-menu-mode)
      [[ $# -ge 2 && "$2" != -* ]] || die "$1 requires always, maximized, hover, or maximized-hover"
      global_menu_visibility="$2"; shift 2 ;;
    --global-menu-visibility=*|--global-menu-mode=*)
      global_menu_visibility="${1#*=}"; shift ;;
    --lim-visibility)
      [[ $# -ge 2 && "$2" != -* ]] || die "--lim-visibility requires hover, always, always-caption-hover, active-only, or active-hover"
      lim_visibility="$2"; shift 2 ;;
    --lim-visibility=*)
      lim_visibility="${1#*=}"; shift ;;
    --hide-lim-maximized) hide_lim_maximized="true"; shift ;;
    --show-lim-maximized) hide_lim_maximized="false"; shift ;;
    --lim-hamburger) lim_hamburger="true"; shift ;;
    --no-lim-hamburger) lim_hamburger="false"; shift ;;
    --lim-overflow-mode)
      [[ $# -ge 2 && "$2" != -* ]] || die "--lim-overflow-mode requires full or preserve-title"
      lim_overflow_mode="$2"; shift 2 ;;
    --lim-overflow-mode=*)
      lim_overflow_mode="${1#*=}"; shift ;;
    --lim-overflow-icon)
      [[ $# -ge 2 && "$2" != -* ]] || die "--lim-overflow-icon requires ellipsis or hamburger"
      lim_overflow_icon="$2"; shift 2 ;;
    --lim-overflow-icon=*)
      lim_overflow_icon="${1#*=}"; shift ;;
    --lim-overflow-hover) lim_overflow_hover="true"; shift ;;
    --no-lim-overflow-hover) lim_overflow_hover="false"; shift ;;
    --layout)
      [[ $# -ge 2 && "$2" != -* ]] || die "--layout requires unity-classic, ubuntu-modern, or ambiance-modern"
      layout_name="$2"; shift 2 ;;
    --layout=*)
      layout_name="${1#*=}"; shift ;;
    --skip-validation) skip_validation=1; shift ;;
    --lim) lim=1; shift ;;
    --rebuild-decoration) rebuild_decoration=1; shift ;;
    --no-build-decoration) no_build_decoration=1; shift ;;
    --unity-maximized) unity_maximized=1; shift ;;
    --unity-workspaces) unity_workspaces=1; shift ;;
    --full-topbar-preset) full_topbar_preset=1; shift ;;
    --menu-density)
      [[ $# -ge 2 && "$2" != -* ]] || die "--menu-density requires compact, comfortable, or spacious"
      menu_density="$2"; shift 2 ;;
    --menu-density=*)
      menu_density="${1#*=}"; shift ;;
    --toolbar-arrows)
      [[ $# -ge 2 && "$2" != -* ]] || die "--toolbar-arrows requires subtle, hidden, or standard"
      toolbar_arrows="$2"; shift 2 ;;
    --toolbar-arrows=*)
      toolbar_arrows="${1#*=}"; shift ;;
    --font-mode)
      [[ $# -ge 2 && "$2" != -* ]] || die "--font-mode requires ubuntu, keep, or noto"
      font_mode="$2"; shift 2 ;;
    --font-mode=*)
      font_mode="${1#*=}"; shift ;;
    --keep-fonts) font_mode="keep"; shift ;;
    --font-size)
      [[ $# -ge 2 && "$2" =~ ^[0-9]+$ ]] || die "--font-size requires an integer (8-14)"
      font_size="$2"; shift 2 ;;
    --font-size=*)
      font_size="${1#*=}"; shift ;;
    --font-weight)
      [[ $# -ge 2 && "$2" != -* ]] || die "--font-weight requires regular, medium, light, or bold"
      font_weight="$2"; shift 2 ;;
    --font-weight=*)
      font_weight="${1#*=}"; shift ;;
    --launch-animation)
      [[ $# -ge 2 && "$2" != -* ]] || die "--launch-animation requires keep, none, bounce, blink, or glide"
      launch_animation="$2"; shift 2 ;;
    --launch-animation=*)
      launch_animation="${1#*=}"; shift ;;
    --dock-size)
      [[ $# -ge 2 && "$2" =~ ^[0-9]+$ ]] || die "--dock-size requires an integer (40-64)"
      dock_size="$2"; explicit_dock_size="$2"; shift 2 ;;
    --dock-size=*)
      dock_size="${1#*=}"; explicit_dock_size="$dock_size"; shift ;;
    --firefox-mode)
      [[ $# -ge 2 && "$2" != -* ]] || die "--firefox-mode requires keep, ssd, csd-hide-max, or restore"
      firefox_mode="$2"; shift 2 ;;
    --firefox-mode=*)
      firefox_mode="${1#*=}"; shift ;;
    --chromium-mode)
      [[ $# -ge 2 && "$2" != -* ]] || die "--chromium-mode requires keep, ssd, or restore"
      chromium_mode="$2"; shift 2 ;;
    --chromium-mode=*)
      chromium_mode="${1#*=}"; shift ;;
    --tray-icons) tray_icons_mode="padding"; shift ;;
    --tray-icons=*) tray_icons_mode="${1#*=}"; shift ;;
    --monochrome-tray) tray_icons_mode="monochrome"; shift ;;
    --tray-padding)
      [[ $# -ge 2 && "$2" =~ ^[0-5]$ ]] || die "--tray-padding requires an integer (0-5)"
      tray_padding="$2"; shift 2 ;;
    --tray-padding=*)
      tray_padding="${1#*=}"
      [[ "$tray_padding" =~ ^[0-5]$ ]] || die "--tray-padding requires an integer (0-5)"
      shift ;;
    --no-tray-icons|--revert-tray-icons) tray_icons_mode="disable"; shift ;;
    --no-gtk) no_gtk=1; shift ;;
    -h|--help) usage; exit 0 ;;
    --version) printf '%s\n' "$VERSION"; exit 0 ;;
    *) die "Unknown argument: $1 (use --help)" ;;
  esac
done

if [[ "$apply_variant" == "light-pure" ]]; then
  apply_variant="cream"
fi
if [[ -n "$apply_variant" && "$apply_variant" != "light" && "$apply_variant" != "light-classic" && "$apply_variant" != "dark" && "$apply_variant" != "cream" ]]; then
  die "--apply must be 'light', 'light-classic', 'dark', or 'cream'"
fi
case "$theme_base" in
  ambiance|unity) theme_base="ambiance" ;;
  breeze|kde|kde-breeze) theme_base="breeze" ;;
  *) die "--theme-base must be 'ambiance' or 'breeze'" ;;
esac
case "$style_edition" in
  flat|modern) style_edition="flat" ;;
  classic|backlit) style_edition="classic" ;;
  legacy) style_edition="legacy" ;;
  *) die "--style must be 'flat', 'classic', or 'legacy'" ;;
esac
case "$button_style" in
  auto|modern|flat|yaru|classic|unity7|unity|breeze|kde) ;;
  *) die "--button-style must be 'auto', 'modern' (or flat), 'unity7' (or classic), or 'breeze'" ;;
esac
case "$button_position" in
  auto|left|right) ;;
  *) die "--button-position must be 'auto', 'left', or 'right'" ;;
esac
case "$menu_mode" in
  both|global|lim|none) ;;
  unity-lim|lim-maximized|hybrid)
    menu_mode="unity-lim"
    [[ -z "$lim_visibility" ]] && lim_visibility="always"
    [[ -z "$hide_lim_maximized" ]] && hide_lim_maximized="true"
    [[ -z "$global_menu_visibility" ]] && global_menu_visibility="maximized"
    ;;
  *) die "--menu-mode must be 'both', 'unity-lim', 'global', 'lim', or 'none'" ;;
esac
if [[ -n "$global_menu_visibility" ]]; then
  case "$global_menu_visibility" in
    always|maximized|hover|maximized-hover) ;;
    *) die "--global-menu-visibility must be always, maximized, hover, or maximized-hover" ;;
  esac
fi
if [[ -n "$lim_visibility" ]]; then
  case "$lim_visibility" in
    hover|always|always-caption-hover|active-only|active-hover) ;;
    *) die "--lim-visibility must be hover, always, always-caption-hover, active-only, or active-hover" ;;
  esac
fi
case "$layout_name" in
  "") ;;
  classic|unity-classic) layout_name="unity-classic" ;;
  ubuntu|ubuntu-modern) layout_name="ubuntu-modern" ;;
  modern|ambiance-modern) layout_name="ambiance-modern" ;;
  *) die "--layout must be 'unity-classic', 'ubuntu-modern', or 'ambiance-modern'" ;;
esac
case "$firefox_mode" in
  keep|ssd|csd-hide-max|restore) ;;
  *) die "--firefox-mode must be keep, ssd, csd-hide-max, or restore" ;;
esac
case "$chromium_mode" in
  keep|ssd|restore) ;;
  *) die "--chromium-mode must be keep, ssd, or restore" ;;
esac
case "$menu_density" in
  compact|comfortable|spacious) ;;
  *) die "--menu-density must be compact, comfortable, or spacious" ;;
esac
case "$toolbar_arrows" in
  subtle|hidden|standard) ;;
  *) die "--toolbar-arrows must be subtle, hidden, or standard" ;;
esac
if [[ -n "$tray_icons_mode" ]]; then
  case "$tray_icons_mode" in
    padding|monochrome|disable) ;;
    *) die "--tray-icons must be padding, monochrome, or disable (got: $tray_icons_mode)" ;;
  esac
fi
case "$font_mode" in
  ubuntu|keep|noto) ;;
  *) die "--font-mode must be ubuntu, keep, or noto" ;;
esac
[[ "$font_size" =~ ^[0-9]+$ ]] && (( font_size >= 8 && font_size <= 14 )) || die "--font-size must be 8..14 (got: $font_size)"
case "$font_weight" in
  regular|medium|light|bold) ;;
  *) die "--font-weight must be regular, medium, light, or bold (got: $font_weight)" ;;
esac
case "$launch_animation" in
  keep|none|bounce|blink|glide) ;;
  *) die "--launch-animation must be keep, none, bounce, blink, or glide (got: $launch_animation)" ;;
esac
[[ "$dock_size" =~ ^[0-9]+$ ]] && (( dock_size >= 40 && dock_size <= 64 )) || die "--dock-size must be 40..64 (got: $dock_size)"

need_cmd python3
need_cmd cp
need_cmd rm
need_cmd date

if [[ -n "$accent_spec" ]]; then
  "$PYTHON_BIN" "$PROJECT_ROOT/scripts/apply-accent.py" --check --accent "$accent_spec" >/dev/null \
    || die "Invalid --accent value: $accent_spec"
fi

required_paths=(
  "$PROJECT_ROOT/colors/UnityAmbiance.colors"
  "$PROJECT_ROOT/colors/UnityAmbiance-Dark.colors"
  "$PROJECT_ROOT/colors/UnityAmbiance-Cream.colors"
  "$PROJECT_ROOT/plasma/UnityAmbiance6/metadata.json"
  "$PROJECT_ROOT/plasma/UnityAmbiance6-Dark/metadata.json"
  "$PROJECT_ROOT/plasma/UnityAmbiance6-Classic/metadata.json"
  "$PROJECT_ROOT/plasma/UnityAmbiance6-Classic-Dark/metadata.json"
  "$PROJECT_ROOT/kvantum/UnityAmbiance/UnityAmbiance.kvconfig"
  "$PROJECT_ROOT/kvantum/UnityAmbiance-Dark/UnityAmbiance-Dark.kvconfig"
  "$PROJECT_ROOT/kvantum/UnityAmbiance-ClassicLight/UnityAmbiance-ClassicLight.kvconfig"
  "$PROJECT_ROOT/kvantum/UnityAmbiance-Cream/UnityAmbiance-Cream.kvconfig"
  "$PROJECT_ROOT/look-and-feel/org.ambiance.unity.desktop/metadata.json"
  "$PROJECT_ROOT/look-and-feel/org.ambiance.unitydark.desktop/metadata.json"
  "$PROJECT_ROOT/look-and-feel/org.ambiance.unityclassic.desktop/metadata.json"
  "$PROJECT_ROOT/look-and-feel/org.ambiance.unityclassicdark.desktop/metadata.json"
  "$PROJECT_ROOT/plasmoids/org.ambiance.unity.workspaceswitcher/metadata.json"
  "$PROJECT_ROOT/plasmoids/org.ambiance.unity.globalmenu/metadata.json"
  "$PROJECT_ROOT/plasmoids/org.ambiance.unity.session/metadata.json"
  "$PROJECT_ROOT/layouts/unity-classic/contents/layout.js"
  "$PROJECT_ROOT/layouts/ubuntu-modern/contents/layout.js"
  "$PROJECT_ROOT/layouts/ambiance-modern/contents/layout.js"
  "$PROJECT_ROOT/wallpapers/UnityAmbiance/metadata.json"
  "$PROJECT_ROOT/wallpapers/UnityAmbiance-Dark/metadata.json"
  "$PROJECT_ROOT/icons/UnityAmbiance/index.theme"
  "$PROJECT_ROOT/icons/UnityAmbiance-Dark/index.theme"
  "$PROJECT_ROOT/aurorae/UnityAmbiance/close.svg"
  "$PROJECT_ROOT/aurorae/UnityAmbiance-Modern/close.svg"
  "$PROJECT_ROOT/aurorae/UnityAmbiance-Neutral/close.svg"
  "$PROJECT_ROOT/aurorae/UnityAmbiance-Modern-Neutral/close.svg"
  "$PROJECT_ROOT/gtk/themes/UnityAmbiance/gtk-3.0.css"
  "$PROJECT_ROOT/gtk/themes/UnityAmbiance-Dark/gtk-4.0.css"
  "$PROJECT_ROOT/gtk/themes/UnityAmbiance-ClassicLight/gtk-3.0.css"
  "$PROJECT_ROOT/gtk/themes/UnityAmbiance-Cream/gtk-3.0.css"
  "$PROJECT_ROOT/gtk/themes/UnityBreeze/gtk-3.0.css"
  "$PROJECT_ROOT/gtk/themes/UnityBreeze-Dark/gtk-3.0.css"
  "$PROJECT_ROOT/gtk/themes/UnityBreeze-ClassicLight/gtk-3.0.css"
)
for p in "${required_paths[@]}"; do
  [[ -e "$p" ]] || die "Project file missing: $p (run scripts/build.sh)"
done

decoration_stage="$(default_decoration_stage_dir)"
decoration_plugin_src="$decoration_stage/lib/plugins/org.kde.kdecoration3/org.ambiance.unity.decoration.so"
decoration_neutral_src="$decoration_stage/lib/plugins/org.kde.kdecoration3/org.ambiance.unity.neutral.decoration.so"
decoration_kcm_src="$decoration_stage/lib/plugins/org.kde.kdecoration3.kcm/unityambiancedecoration_kcm.so"
globalmenu_qml_so_src="$decoration_stage/lib/qml/org/ambiance/unity/globalmenu/libunityglobalmenuplugin.so"
globalmenu_qmldir_src="$decoration_stage/lib/qml/org/ambiance/unity/globalmenu/qmldir"
decoration_tiling_src="$decoration_stage/share/kwin/scripts/unity-ambiance-tiling"
decoration_desktop_src="$decoration_stage/share/applications/unityambiancedecoration_kcm.desktop"
decoration_metainfo_src="$decoration_stage/share/metainfo/unityambiancedecoration_kcm.json"
if [[ "$lim" -eq 1 ]]; then
  stage_missing=0
  for p in "$decoration_plugin_src" "$decoration_kcm_src" "$decoration_tiling_src/metadata.json" \
           "$decoration_desktop_src" "$decoration_metainfo_src"; do
    [[ -e "$p" ]] || { stage_missing=1; break; }
  done
  if [[ "$rebuild_decoration" -eq 1 ]] || { [[ "$stage_missing" -eq 1 && "$no_build_decoration" -eq 0 ]] && ! is_sandbox; }; then
    log "Building Unity Ambiance Decoration (--lim)"
    if ! "$PROJECT_ROOT/scripts/build-decoration.sh" --stage "$decoration_stage" --skip-tests; then
      die "Failed to build decoration. On Debian/Kubuntu/Fedora/Arch/openSUSE install Qt6/KF6/KDecoration3 dev packages or run ./setup.sh --install-deps --lim."
    fi
  fi
  for p in "$decoration_plugin_src" "$decoration_kcm_src" "$decoration_tiling_src/metadata.json" \
           "$decoration_desktop_src" "$decoration_metainfo_src"; do
    [[ -e "$p" ]] || die "Decoration staging file missing: $p (run scripts/build-decoration.sh first)"
  done
fi

lim_variant="$apply_variant"
if [[ "$lim" -eq 1 && -z "$lim_variant" ]]; then
  current_scheme="$(get_ini "$XDG_CONFIG_HOME/kdeglobals" General ColorScheme 2>/dev/null || true)"
  current_tb_style="$(get_ini "$XDG_CONFIG_HOME/kdecoration_unityambiancerc" Windeco TitleBarStyle 2>/dev/null || true)"
  current_kv="$(get_ini "$XDG_CONFIG_HOME/Kvantum/kvantum.kvconfig" General theme 2>/dev/null || true)"
  case "$current_scheme" in
    UnityAmbiance-Cream)
      lim_variant="cream"
      ;;
    UnityAmbiance)
      if [[ "$current_tb_style" == "TitleBarLightCream" ]]; then
        lim_variant="cream"
      elif [[ "$current_kv" == "UnityAmbiance-ClassicLight" ]]; then
        lim_variant="light-classic"
      else
        lim_variant="light"
      fi
      ;;
    *) lim_variant="dark" ;;
  esac
fi

if [[ "$skip_validation" -eq 0 && -x "$PROJECT_ROOT/scripts/validate.sh" ]]; then
  log "Running quick validation"
  "$PROJECT_ROOT/scripts/validate.sh" --quick
fi

log "Preparing backup"
mapfile -t targets < <(managed_target_paths)
mapfile -t apply_cfg < <(config_paths_for_apply)
mapfile -t layout_cfg < <(config_paths_for_layout)
lim_targets=()
lim_cfg=()
if [[ "$lim" -eq 1 ]]; then
  mapfile -t lim_targets < <(lim_target_paths "$decoration_stage")
  mapfile -t lim_cfg < <(config_paths_for_lim)
fi
all_backup_paths=()
declare -A seen_paths=()
for p in "${targets[@]}" "$STATE_DIR" "${apply_cfg[@]}" "${layout_cfg[@]}" "${lim_targets[@]}" "${lim_cfg[@]}"; do
  [[ -z "$p" ]] && continue
  if [[ -z "${seen_paths[$p]:-}" ]]; then
    seen_paths["$p"]=1
    all_backup_paths+=("$p")
  fi
done
pre_backup="$(create_backup "install" "${all_backup_paths[@]}")"
log "Backup created: $pre_backup"

entries_tsv="$(mktemp)"
trap 'rm -f "$entries_tsv"' EXIT
: >"$entries_tsv"

install_one() {
  local src="$1" dst="$2" kind="$3"
  [[ -e "$src" ]] || die "Source missing: $src"
  local preexisting=0
  if [[ -e "$dst" || -L "$dst" ]]; then preexisting=1; fi
  rm -rf -- "$dst"
  mkdir -p "$(dirname -- "$dst")"
  cp -a -- "$src" "$dst"
  printf '%s\t%s\t%s\t%s\n' "$dst" "$kind" "$src" "$preexisting" >>"$entries_tsv"
}

log "Installing colour schemes"
install_one "$PROJECT_ROOT/colors/UnityAmbiance.colors" "$XDG_DATA_HOME/color-schemes/UnityAmbiance.colors" file
install_one "$PROJECT_ROOT/colors/UnityAmbiance-Dark.colors" "$XDG_DATA_HOME/color-schemes/UnityAmbiance-Dark.colors" file
install_one "$PROJECT_ROOT/colors/UnityAmbiance-Cream.colors" "$XDG_DATA_HOME/color-schemes/UnityAmbiance-Cream.colors" file

log "Installing Plasma 6 Styles"
install_one "$PROJECT_ROOT/plasma/UnityAmbiance6" "$XDG_DATA_HOME/plasma/desktoptheme/UnityAmbiance6" dir
install_one "$PROJECT_ROOT/plasma/UnityAmbiance6-Dark" "$XDG_DATA_HOME/plasma/desktoptheme/UnityAmbiance6-Dark" dir
install_one "$PROJECT_ROOT/plasma/UnityAmbiance6-Classic" "$XDG_DATA_HOME/plasma/desktoptheme/UnityAmbiance6-Classic" dir
install_one "$PROJECT_ROOT/plasma/UnityAmbiance6-Classic-Dark" "$XDG_DATA_HOME/plasma/desktoptheme/UnityAmbiance6-Classic-Dark" dir

log "Installing Kvantum themes"
install_one "$PROJECT_ROOT/kvantum/UnityAmbiance" "$XDG_CONFIG_HOME/Kvantum/UnityAmbiance" dir
install_one "$PROJECT_ROOT/kvantum/UnityAmbiance-Dark" "$XDG_CONFIG_HOME/Kvantum/UnityAmbiance-Dark" dir
install_one "$PROJECT_ROOT/kvantum/UnityAmbiance-ClassicLight" "$XDG_CONFIG_HOME/Kvantum/UnityAmbiance-ClassicLight" dir
install_one "$PROJECT_ROOT/kvantum/UnityAmbiance-Cream" "$XDG_CONFIG_HOME/Kvantum/UnityAmbiance-Cream" dir

log "Installing Global Themes"
install_one "$PROJECT_ROOT/look-and-feel/org.ambiance.unity.desktop" "$XDG_DATA_HOME/plasma/look-and-feel/org.ambiance.unity.desktop" dir
install_one "$PROJECT_ROOT/look-and-feel/org.ambiance.unitydark.desktop" "$XDG_DATA_HOME/plasma/look-and-feel/org.ambiance.unitydark.desktop" dir
install_one "$PROJECT_ROOT/look-and-feel/org.ambiance.unityclassic.desktop" "$XDG_DATA_HOME/plasma/look-and-feel/org.ambiance.unityclassic.desktop" dir
install_one "$PROJECT_ROOT/look-and-feel/org.ambiance.unityclassicdark.desktop" "$XDG_DATA_HOME/plasma/look-and-feel/org.ambiance.unityclassicdark.desktop" dir

log "Installing Unity Workspace Switcher, Global Menu & Session Indicator applets"
install_one "$PROJECT_ROOT/plasmoids/org.ambiance.unity.workspaceswitcher" "$XDG_DATA_HOME/plasma/plasmoids/org.ambiance.unity.workspaceswitcher" dir
install_one "$PROJECT_ROOT/plasmoids/org.ambiance.unity.globalmenu" "$XDG_DATA_HOME/plasma/plasmoids/org.ambiance.unity.globalmenu" dir
install_one "$PROJECT_ROOT/plasmoids/org.ambiance.unity.session" "$XDG_DATA_HOME/plasma/plasmoids/org.ambiance.unity.session" dir

log "Installing layout templates"
install_one "$PROJECT_ROOT/layouts/unity-classic" "$XDG_DATA_HOME/plasma/layout-templates/org.ambiance.unity.classic" dir
install_one "$PROJECT_ROOT/layouts/ubuntu-modern" "$XDG_DATA_HOME/plasma/layout-templates/org.ambiance.ubuntu.modern" dir
install_one "$PROJECT_ROOT/layouts/ambiance-modern" "$XDG_DATA_HOME/plasma/layout-templates/org.ambiance.modern" dir

log "Installing wallpaper packages"
install_one "$PROJECT_ROOT/wallpapers/UnityAmbiance" "$XDG_DATA_HOME/wallpapers/UnityAmbiance" dir
install_one "$PROJECT_ROOT/wallpapers/UnityAmbiance-Dark" "$XDG_DATA_HOME/wallpapers/UnityAmbiance-Dark" dir

log "Installing FollowsColorScheme icon wrapper themes"
install_one "$PROJECT_ROOT/icons/UnityAmbiance" "$XDG_DATA_HOME/icons/UnityAmbiance" dir
install_one "$PROJECT_ROOT/icons/UnityAmbiance-Dark" "$XDG_DATA_HOME/icons/UnityAmbiance-Dark" dir
if [[ "$tray_icons_mode" == "padding" || "$tray_icons_mode" == "monochrome" ]]; then
  log "Applying optional system tray icon tweak (mode=$tray_icons_mode, padding=${tray_padding}px)"
  "$PYTHON_BIN" "$PROJECT_ROOT/scripts/configure-tray-icons.py" enable \
    --mode "$tray_icons_mode" \
    --padding "$tray_padding" \
    --data-home "$XDG_DATA_HOME" \
    --cache-home "${XDG_CACHE_HOME:-$HOME/.cache}" || warn "Tray icon tweak reported an error"
elif [[ -z "$tray_icons_mode" && -f "$STATE_DIR/tray-icons-state.json" ]]; then
  mapfile -t _saved_tray_fields < <("$PYTHON_BIN" - "$STATE_DIR/tray-icons-state.json" <<'PY'
import json, sys
try:
    d = json.loads(open(sys.argv[1], encoding="utf-8").read())
    print(d.get("mode", "padding"))
    print(int(d.get("paddingPx", 3)))
    print(d.get("accent") or "")
except Exception:
    print("padding")
    print("3")
    print("")
PY
)
  _saved_mode="${_saved_tray_fields[0]:-padding}"
  _saved_pad="${_saved_tray_fields[1]:-3}"
  _saved_acc="${_saved_tray_fields[2]:-}"
  log "Re-applying optional system tray icon tweak (mode=$_saved_mode, padding=${_saved_pad}px)"
  _tray_enable_args=(enable --mode "$_saved_mode" --padding "$_saved_pad" --data-home "$XDG_DATA_HOME" --cache-home "${XDG_CACHE_HOME:-$HOME/.cache}")
  [[ -n "$_saved_acc" ]] && _tray_enable_args+=(--accent "$_saved_acc")
  "$PYTHON_BIN" "$PROJECT_ROOT/scripts/configure-tray-icons.py" "${_tray_enable_args[@]}" || warn "Tray icon tweak reported an error"
elif [[ "$tray_icons_mode" == "disable" ]]; then
  "$PYTHON_BIN" "$PROJECT_ROOT/scripts/configure-tray-icons.py" disable \
    --data-home "$XDG_DATA_HOME" \
    --cache-home "${XDG_CACHE_HOME:-$HOME/.cache}" || warn "Tray icon revert reported an error"
fi

log "Installing Aurorae top-panel window button themes"
install_one "$PROJECT_ROOT/aurorae/UnityAmbiance" "$XDG_DATA_HOME/aurorae/themes/UnityAmbiance" dir
install_one "$PROJECT_ROOT/aurorae/UnityAmbiance-Modern" "$XDG_DATA_HOME/aurorae/themes/UnityAmbiance-Modern" dir
install_one "$PROJECT_ROOT/aurorae/UnityAmbiance-Neutral" "$XDG_DATA_HOME/aurorae/themes/UnityAmbiance-Neutral" dir
install_one "$PROJECT_ROOT/aurorae/UnityAmbiance-Modern-Neutral" "$XDG_DATA_HOME/aurorae/themes/UnityAmbiance-Modern-Neutral" dir

log "Installing GTK3 & GTK4/libadwaita CSS presets"
install_one "$PROJECT_ROOT/gtk/themes/UnityAmbiance" "$STATE_DIR/gtk/UnityAmbiance" dir
install_one "$PROJECT_ROOT/gtk/themes/UnityAmbiance-Dark" "$STATE_DIR/gtk/UnityAmbiance-Dark" dir
if [[ -d "$PROJECT_ROOT/gtk/themes/UnityAmbiance-ClassicLight" ]]; then
  install_one "$PROJECT_ROOT/gtk/themes/UnityAmbiance-ClassicLight" "$STATE_DIR/gtk/UnityAmbiance-ClassicLight" dir
fi
if [[ -d "$PROJECT_ROOT/gtk/themes/UnityAmbiance-Cream" ]]; then
  install_one "$PROJECT_ROOT/gtk/themes/UnityAmbiance-Cream" "$STATE_DIR/gtk/UnityAmbiance-Cream" dir
fi
for breeze_gtk in UnityBreeze UnityBreeze-Dark UnityBreeze-ClassicLight; do
  if [[ -d "$PROJECT_ROOT/gtk/themes/$breeze_gtk" ]]; then
    install_one "$PROJECT_ROOT/gtk/themes/$breeze_gtk" "$STATE_DIR/gtk/$breeze_gtk" dir
  fi
done

if [[ -f "$PROJECT_ROOT/configurator/unity-ambiance-configurator.svg" ]]; then
  install_one \
    "$PROJECT_ROOT/configurator/unity-ambiance-configurator.svg" \
    "$XDG_DATA_HOME/icons/hicolor/scalable/apps/unity-ambiance-configurator.svg" \
    file
fi

if [[ -f "$PROJECT_ROOT/configurator/unity-ambiance-configurator.desktop.in" && -x "$PROJECT_ROOT/unity-ambiance-configurator" ]]; then
  cfg_desktop_tmp="$(mktemp)"
  "$PYTHON_BIN" - "$PROJECT_ROOT/configurator/unity-ambiance-configurator.desktop.in" "$PROJECT_ROOT/unity-ambiance-configurator" "$cfg_desktop_tmp" <<'PY'
import sys
from pathlib import Path
tpl, exe, out = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
if any(ch in exe for ch in (' ', '\t', '"', '\\', '$', '`', "'", '&', '|', ';', '<', '>', '(', ')')):
    exe_q = '"' + exe.replace('\\', '\\\\').replace('"', '\\"').replace('$', '\\$').replace('`', '\\`') + '"'
else:
    exe_q = exe
out.write_text(tpl.read_text(encoding='utf-8').replace('@EXEC_PATH@', exe_q), encoding='utf-8')
PY
  install_one "$cfg_desktop_tmp" "$XDG_DATA_HOME/applications/unity-ambiance-configurator.desktop" file
  rm -f -- "$cfg_desktop_tmp"
fi

# If --lim is not active and org.ambiance.unity.decoration.so is not installed
# on this host yet, preserve the user's current KWin decoration inside the
# installed Global Theme defaults so System Settings never selects a missing .so.
_sys_qt_dir="$(detect_sys_qt_plugin_dir)"
if [[ "$lim" -eq 0 && ! -f "$STATE_DIR/qt6/plugins/org.kde.kdecoration3/org.ambiance.unity.decoration.so" && ( -z "$_sys_qt_dir" || ! -f "$_sys_qt_dir/org.kde.kdecoration3/org.ambiance.unity.decoration.so" ) ]]; then
  _cur_deco_lib="$(get_ini "$XDG_CONFIG_HOME/kwinrc" org.kde.kdecoration2 library 2>/dev/null || true)"
  _cur_deco_theme="$(get_ini "$XDG_CONFIG_HOME/kwinrc" org.kde.kdecoration2 theme 2>/dev/null || true)"
  [[ -n "$_cur_deco_lib" ]] || _cur_deco_lib="org.kde.breeze"
  [[ -n "$_cur_deco_theme" ]] || _cur_deco_theme="Breeze"
  for _lnf_def in \
    "$XDG_DATA_HOME/plasma/look-and-feel/org.ambiance.unity.desktop/contents/defaults" \
    "$XDG_DATA_HOME/plasma/look-and-feel/org.ambiance.unitydark.desktop/contents/defaults" \
    "$XDG_DATA_HOME/plasma/look-and-feel/org.ambiance.unityclassic.desktop/contents/defaults" \
    "$XDG_DATA_HOME/plasma/look-and-feel/org.ambiance.unityclassicdark.desktop/contents/defaults"; do
    if [[ -f "$_lnf_def" ]]; then
      set_ini "$_lnf_def" "kwinrc][org.kde.kdecoration2" library "$_cur_deco_lib"
      set_ini "$_lnf_def" "kwinrc][org.kde.kdecoration2" theme "$_cur_deco_theme"
    fi
  done
fi

if [[ "$lim" -eq 1 ]]; then
  log "Installing Phase 3 LIM decoration assets (user-local)"
  install_one "$decoration_plugin_src" "$STATE_DIR/qt6/plugins/org.kde.kdecoration3/org.ambiance.unity.decoration.so" file
  if [[ -f "$decoration_neutral_src" ]]; then
    install_one "$decoration_neutral_src" "$STATE_DIR/qt6/plugins/org.kde.kdecoration3/org.ambiance.unity.neutral.decoration.so" file
  fi
  # Clean up legacy duplicate flat plugin if present from an older install.
  rm -f -- "$STATE_DIR/qt6/plugins/org.kde.kdecoration3/org.ambiance.unity.flat.decoration.so"

  install_one "$decoration_kcm_src" "$STATE_DIR/qt6/plugins/org.kde.kdecoration3.kcm/unityambiancedecoration_kcm.so" file
  if [[ -f "$globalmenu_qml_so_src" && -f "$globalmenu_qmldir_src" ]]; then
    install_one "$globalmenu_qml_so_src" "$STATE_DIR/qt6/qml/org/ambiance/unity/globalmenu/libunityglobalmenuplugin.so" file
    install_one "$globalmenu_qmldir_src" "$STATE_DIR/qt6/qml/org/ambiance/unity/globalmenu/qmldir" file
  fi
  install_one "$decoration_tiling_src" "$XDG_DATA_HOME/kwin/scripts/unity-ambiance-tiling" dir
  install_one "$decoration_desktop_src" "$XDG_DATA_HOME/applications/unityambiancedecoration_kcm.desktop" file
  install_one "$decoration_metainfo_src" "$XDG_DATA_HOME/metainfo/unityambiancedecoration_kcm.json" file
  if [[ -d "$decoration_stage/share/locale" ]]; then
    while IFS= read -r -d '' mo; do
      rel="${mo#"$decoration_stage/share/locale/"}"
      install_one "$mo" "$XDG_DATA_HOME/locale/$rel" file
    done < <(find "$decoration_stage/share/locale" -type f -name 'unityambiancedecoration.mo' -print0)
  fi

  # Project-owned decoration settings: install defaults only when absent so
  # user customisation is preserved on reinstall.
  resolved_kdec_btn="ButtonModernFlat"
  case "$button_style" in
    classic|unity7|unity) resolved_kdec_btn="ButtonUnityClassic" ;;
    modern|flat|yaru) resolved_kdec_btn="ButtonModernFlat" ;;
    breeze|kde) resolved_kdec_btn="ButtonBreeze" ;;
    auto)
      if [[ "$theme_base" == "breeze" ]]; then
        resolved_kdec_btn="ButtonBreeze"
      else
        [[ "$style_edition" == "flat" ]] && resolved_kdec_btn="ButtonModernFlat" || resolved_kdec_btn="ButtonUnityClassic"
      fi
      ;;
  esac
  if [[ ! -e "$XDG_CONFIG_HOME/kdecoration_unityambiancerc" ]]; then
    install_one "$PROJECT_ROOT/configs/kdecoration_unityambiancerc" "$XDG_CONFIG_HOME/kdecoration_unityambiancerc" file
  else
    if [[ -z "$(get_ini "$XDG_CONFIG_HOME/kdecoration_unityambiancerc" Windeco TitleAlignment 2>/dev/null || true)" ]]; then
      "$PYTHON_BIN" "$PROJECT_ROOT/scripts/kde-config-merge.py" merge "$XDG_CONFIG_HOME/kdecoration_unityambiancerc" "$PROJECT_ROOT/configs/kdecoration_unityambiancerc" 2>/dev/null || true
    fi
    if [[ "$(get_ini "$XDG_CONFIG_HOME/kdecoration_unityambiancerc" Windeco ShadowSize 2>/dev/null || true)" == "ShadowSmall" ]]; then
      set_ini "$XDG_CONFIG_HOME/kdecoration_unityambiancerc" Windeco ShadowSize "ShadowLarge"
      set_ini "$XDG_CONFIG_HOME/kdecoration_unityambiancerc" Windeco ShadowColor "0,0,0"
      set_ini "$XDG_CONFIG_HOME/kdecoration_unityambiancerc" Windeco ShadowStrength "255"
      set_ini "$XDG_CONFIG_HOME/kdecoration_unityambiancerc" Windeco OutlineActive "false"
    fi
  fi
  set_ini "$XDG_CONFIG_HOME/kdecoration_unityambiancerc" Windeco UnityButtonStyle "$resolved_kdec_btn"
  set_ini "$XDG_CONFIG_HOME/kdecoration_unityambiancerc" Windeco CloseButtonUsesAccent "$([[ "$no_button_accent" -eq 1 ]] && printf 'false' || printf 'true')"
  if [[ "$theme_base" == "breeze" ]]; then
    set_ini "$XDG_CONFIG_HOME/kdecoration_unityambiancerc" Windeco TitleBarStyle TitleBarSystemColors
  elif [[ "$lim_variant" == "cream" ]]; then
    set_ini "$XDG_CONFIG_HOME/kdecoration_unityambiancerc" Windeco TitleBarStyle TitleBarLightCream
  else
    set_ini "$XDG_CONFIG_HOME/kdecoration_unityambiancerc" Windeco TitleBarStyle TitleBarDarkGraphite
  fi
  [[ -n "$lim_hamburger" ]] && set_ini "$XDG_CONFIG_HOME/kdecoration_unityambiancerc" Windeco HamburgerMenu "$lim_hamburger"
  [[ "$lim_overflow_mode" == "preserve-title" ]] && set_ini "$XDG_CONFIG_HOME/kdecoration_unityambiancerc" Windeco MenuOverflowMode OverflowReserveTitle
  [[ "$lim_overflow_mode" == "full" ]] && set_ini "$XDG_CONFIG_HOME/kdecoration_unityambiancerc" Windeco MenuOverflowMode OverflowFullWidth
  [[ "$lim_overflow_icon" == "hamburger" ]] && set_ini "$XDG_CONFIG_HOME/kdecoration_unityambiancerc" Windeco OverflowButtonStyle OverflowHamburger
  [[ "$lim_overflow_icon" == "ellipsis" ]] && set_ini "$XDG_CONFIG_HOME/kdecoration_unityambiancerc" Windeco OverflowButtonStyle OverflowEllipsis
  [[ -n "$lim_overflow_hover" ]] && set_ini "$XDG_CONFIG_HOME/kdecoration_unityambiancerc" Windeco OverflowHoverEnabled "$lim_overflow_hover"

  case "$menu_mode" in
    global|none) set_ini "$XDG_CONFIG_HOME/kdecoration_unityambiancerc" Windeco HideApplicationMenu true ;;
    both|unity-lim|lim) set_ini "$XDG_CONFIG_HOME/kdecoration_unityambiancerc" Windeco HideApplicationMenu false ;;
  esac
  case "$lim_visibility" in
    hover)
      set_ini "$XDG_CONFIG_HOME/kdecoration_unityambiancerc" Windeco MenuAlwaysShow false
      set_ini "$XDG_CONFIG_HOME/kdecoration_unityambiancerc" Windeco ShowCaptionOnHover false
      set_ini "$XDG_CONFIG_HOME/kdecoration_unityambiancerc" Windeco MenuActiveWindowOnly false ;;
    always)
      set_ini "$XDG_CONFIG_HOME/kdecoration_unityambiancerc" Windeco MenuAlwaysShow true
      set_ini "$XDG_CONFIG_HOME/kdecoration_unityambiancerc" Windeco ShowCaptionOnHover false
      set_ini "$XDG_CONFIG_HOME/kdecoration_unityambiancerc" Windeco MenuActiveWindowOnly false ;;
    always-caption-hover)
      set_ini "$XDG_CONFIG_HOME/kdecoration_unityambiancerc" Windeco MenuAlwaysShow true
      set_ini "$XDG_CONFIG_HOME/kdecoration_unityambiancerc" Windeco ShowCaptionOnHover true
      set_ini "$XDG_CONFIG_HOME/kdecoration_unityambiancerc" Windeco MenuActiveWindowOnly false ;;
    active-only)
      set_ini "$XDG_CONFIG_HOME/kdecoration_unityambiancerc" Windeco MenuAlwaysShow true
      set_ini "$XDG_CONFIG_HOME/kdecoration_unityambiancerc" Windeco ShowCaptionOnHover false
      set_ini "$XDG_CONFIG_HOME/kdecoration_unityambiancerc" Windeco MenuActiveWindowOnly true ;;
    active-hover)
      set_ini "$XDG_CONFIG_HOME/kdecoration_unityambiancerc" Windeco MenuAlwaysShow false
      set_ini "$XDG_CONFIG_HOME/kdecoration_unityambiancerc" Windeco ShowCaptionOnHover false
      set_ini "$XDG_CONFIG_HOME/kdecoration_unityambiancerc" Windeco MenuActiveWindowOnly true ;;
  esac
  if [[ -n "$hide_lim_maximized" ]]; then
    set_ini "$XDG_CONFIG_HOME/kdecoration_unityambiancerc" Windeco HideMenuWhenMaximized "$hide_lim_maximized"
  fi

  log "Writing user-local Plasma environment and decoration selection"
  menuproxy_export="export UBUNTU_MENUPROXY=1"
  menuproxy_envd="UBUNTU_MENUPROXY=1"
  enable_gtk_appmenu_env=1
  if [[ "$menu_mode" == "none" ]]; then
    menuproxy_export="unset UBUNTU_MENUPROXY"
    menuproxy_envd="UBUNTU_MENUPROXY=0"
    enable_gtk_appmenu_env=0
  fi
  _qt_plugins_q="$(sh_single_quote "$STATE_DIR/qt6/plugins")"
  _qt_qml_q="$(sh_single_quote "$STATE_DIR/qt6/qml")"
  env_tmp="$(mktemp)"
  cat >"$env_tmp" <<EOF
# Managed by Unity Ambiance for KDE Plasma 6 (--lim).
# Sourced by the Plasma session before KWin/Plasma start. Removed by uninstall/restore.
if [ -n "\${ZSH_VERSION:-}" ]; then
  emulate -L sh
fi
unity_ambiance_qt_plugins=$_qt_plugins_q
case ":\${QT_PLUGIN_PATH:-}:" in
  *":\${unity_ambiance_qt_plugins}:"*) ;;
  *) export QT_PLUGIN_PATH="\${unity_ambiance_qt_plugins}\${QT_PLUGIN_PATH:+:\$QT_PLUGIN_PATH}" ;;
esac
unset unity_ambiance_qt_plugins
unity_ambiance_qt_qml=$_qt_qml_q
case ":\${QML_IMPORT_PATH:-}:" in
  *":\${unity_ambiance_qt_qml}:"*) ;;
  *) export QML_IMPORT_PATH="\${unity_ambiance_qt_qml}\${QML_IMPORT_PATH:+:\$QML_IMPORT_PATH}" ;;
esac
case ":\${QML2_IMPORT_PATH:-}:" in
  *":\${unity_ambiance_qt_qml}:"*) ;;
  *) export QML2_IMPORT_PATH="\${unity_ambiance_qt_qml}\${QML2_IMPORT_PATH:+:\$QML2_IMPORT_PATH}" ;;
esac
unset unity_ambiance_qt_qml

# Session-aware GTK3 AppMenu module wiring:
# - When menu-mode is none: strip appmenu GTK modules and leave UBUNTU_MENUPROXY unset.
# - On X11 (XDG_SESSION_TYPE=x11): keep/enable appmenu-gtk-module and drop Wayland module.
# - On Wayland (default): prefer appmenu-gtk-module-wayland and drop conflicting X11 modules.
_unity_ambiance_enable_gtk_appmenu=$enable_gtk_appmenu_env
if [ "\$_unity_ambiance_enable_gtk_appmenu" -eq 0 ]; then
  _unity_ambiance_gtk_modules=""
  _unity_ambiance_old_ifs="\$IFS"
  IFS=':'
  for _unity_ambiance_mod in \${GTK_MODULES:-}; do
    case "\$_unity_ambiance_mod" in
      ""|appmenu-gtk-module|appmenu-gtk3-module|appmenu-gtk-module-wayland) ;;
      *) _unity_ambiance_gtk_modules="\${_unity_ambiance_gtk_modules:+\$_unity_ambiance_gtk_modules:}\$_unity_ambiance_mod" ;;
    esac
  done
  IFS="\$_unity_ambiance_old_ifs"
elif [ "\${XDG_SESSION_TYPE:-}" = "x11" ]; then
  _unity_ambiance_has_x11_mod=0
  for _unity_ambiance_so in \
    /usr/lib/*/gtk-3.0/modules/libappmenu-gtk-module.so \
    /usr/lib/gtk-3.0/modules/libappmenu-gtk-module.so \
    /usr/lib64/gtk-3.0/modules/libappmenu-gtk-module.so \
    /usr/local/lib*/gtk-3.0/modules/libappmenu-gtk-module.so; do
    if [ -e "\$_unity_ambiance_so" ]; then
      _unity_ambiance_has_x11_mod=1
      break
    fi
  done
  _unity_ambiance_gtk_modules=""
  _unity_ambiance_gtk_has_x11=0
  _unity_ambiance_old_ifs="\$IFS"
  IFS=':'
  for _unity_ambiance_mod in \${GTK_MODULES:-}; do
    case "\$_unity_ambiance_mod" in
      ""|appmenu-gtk-module-wayland) ;;
      appmenu-gtk-module|appmenu-gtk3-module)
        _unity_ambiance_gtk_has_x11=1
        _unity_ambiance_gtk_modules="\${_unity_ambiance_gtk_modules:+\$_unity_ambiance_gtk_modules:}\$_unity_ambiance_mod"
        ;;
      *)
        _unity_ambiance_gtk_modules="\${_unity_ambiance_gtk_modules:+\$_unity_ambiance_gtk_modules:}\$_unity_ambiance_mod"
        ;;
    esac
  done
  IFS="\$_unity_ambiance_old_ifs"
  if [ "\$_unity_ambiance_has_x11_mod" -eq 1 ] && [ "\$_unity_ambiance_gtk_has_x11" -eq 0 ]; then
    _unity_ambiance_gtk_modules="\${_unity_ambiance_gtk_modules:+\$_unity_ambiance_gtk_modules:}appmenu-gtk-module"
  fi
else
  _unity_ambiance_has_wayland_mod=0
  for _unity_ambiance_so in \
    /usr/lib/*/gtk-3.0/modules/libappmenu-gtk-module-wayland.so \
    /usr/lib/gtk-3.0/modules/libappmenu-gtk-module-wayland.so \
    /usr/lib64/gtk-3.0/modules/libappmenu-gtk-module-wayland.so \
    /usr/local/lib*/gtk-3.0/modules/libappmenu-gtk-module-wayland.so; do
    if [ -e "\$_unity_ambiance_so" ]; then
      _unity_ambiance_has_wayland_mod=1
      break
    fi
  done
  _unity_ambiance_gtk_modules=""
  _unity_ambiance_gtk_has_wayland=0
  _unity_ambiance_old_ifs="\$IFS"
  IFS=':'
  for _unity_ambiance_mod in \${GTK_MODULES:-}; do
    case "\$_unity_ambiance_mod" in
      ""|appmenu-gtk-module|appmenu-gtk3-module) ;;
      appmenu-gtk-module-wayland)
        if [ "\$_unity_ambiance_has_wayland_mod" -eq 1 ]; then
          _unity_ambiance_gtk_has_wayland=1
          _unity_ambiance_gtk_modules="\${_unity_ambiance_gtk_modules:+\$_unity_ambiance_gtk_modules:}\$_unity_ambiance_mod"
        fi
        ;;
      *)
        _unity_ambiance_gtk_modules="\${_unity_ambiance_gtk_modules:+\$_unity_ambiance_gtk_modules:}\$_unity_ambiance_mod"
        ;;
    esac
  done
  IFS="\$_unity_ambiance_old_ifs"
  if [ "\$_unity_ambiance_has_wayland_mod" -eq 1 ] && [ "\$_unity_ambiance_gtk_has_wayland" -eq 0 ]; then
    _unity_ambiance_gtk_modules="\${_unity_ambiance_gtk_modules:+\$_unity_ambiance_gtk_modules:}appmenu-gtk-module-wayland"
  fi
fi
if [ -n "\$_unity_ambiance_gtk_modules" ]; then
  export GTK_MODULES="\$_unity_ambiance_gtk_modules"
else
  unset GTK_MODULES
fi
$menuproxy_export
unset _unity_ambiance_enable_gtk_appmenu _unity_ambiance_gtk_modules _unity_ambiance_gtk_has_wayland _unity_ambiance_has_wayland_mod _unity_ambiance_gtk_has_x11 _unity_ambiance_has_x11_mod _unity_ambiance_so _unity_ambiance_old_ifs _unity_ambiance_mod
EOF
  chmod 0755 "$env_tmp"
  install_one "$env_tmp" "$XDG_CONFIG_HOME/plasma-workspace/env/unity-ambiance.sh" file
  rm -f -- "$env_tmp"

  envd_tmp="$(mktemp)"
  cat >"$envd_tmp" <<EOF
# Managed by Unity Ambiance for KDE Plasma 6 (--lim).
QT_PLUGIN_PATH=$STATE_DIR/qt6/plugins\${QT_PLUGIN_PATH:+:\$QT_PLUGIN_PATH}
QML_IMPORT_PATH=$STATE_DIR/qt6/qml\${QML_IMPORT_PATH:+:\$QML_IMPORT_PATH}
QML2_IMPORT_PATH=$STATE_DIR/qt6/qml\${QML2_IMPORT_PATH:+:\$QML2_IMPORT_PATH}
$menuproxy_envd
EOF
  install_one "$envd_tmp" "$XDG_CONFIG_HOME/environment.d/90-unity-ambiance.conf" file
  rm -f -- "$envd_tmp"

  chosen_deco_lib="org.ambiance.unity.decoration"
  chosen_deco_theme="Unity Ambiance"
  if [[ "$no_button_accent" -eq 1 && -f "$decoration_neutral_src" ]]; then
    chosen_deco_lib="org.ambiance.unity.neutral.decoration"
    chosen_deco_theme="Unity Ambiance Neutral"
  fi
  set_ini "$XDG_CONFIG_HOME/kwinrc" org.kde.kdecoration2 library "$chosen_deco_lib"
  set_ini "$XDG_CONFIG_HOME/kwinrc" org.kde.kdecoration2 theme "$chosen_deco_theme"
  effective_btn_pos="$button_position"
  if [[ "$effective_btn_pos" == "auto" ]]; then
    if [[ "$layout_name" == "ubuntu-modern" || "$layout_name" == "ambiance-modern" ]]; then
      effective_btn_pos="right"
    elif [[ "$layout_name" == "unity-classic" ]]; then
      effective_btn_pos="left"
    else
      _cur_r="$(get_ini "$XDG_CONFIG_HOME/kwinrc" org.kde.kdecoration2 ButtonsOnRight 2>/dev/null || true)"
      _cur_l="$(get_ini "$XDG_CONFIG_HOME/kwinrc" org.kde.kdecoration2 ButtonsOnLeft 2>/dev/null || true)"
      if [[ "$_cur_r" == *[XIA]* && "$_cur_l" != *[XIA]* ]]; then
        effective_btn_pos="right"
      else
        effective_btn_pos="left"
      fi
    fi
  fi
  if [[ "$effective_btn_pos" == "right" ]]; then
    set_ini "$XDG_CONFIG_HOME/kwinrc" org.kde.kdecoration2 ButtonsOnLeft ""
    set_ini "$XDG_CONFIG_HOME/kwinrc" org.kde.kdecoration2 ButtonsOnRight "IAX"
    lim_gtk_deco_layout=":minimize,maximize,close"
  else
    set_ini "$XDG_CONFIG_HOME/kwinrc" org.kde.kdecoration2 ButtonsOnLeft "XIAN"
    set_ini "$XDG_CONFIG_HOME/kwinrc" org.kde.kdecoration2 ButtonsOnRight ""
    lim_gtk_deco_layout="close,minimize,maximize:"
  fi
  mkdir -p "$XDG_CONFIG_HOME/kdedefaults"
  set_ini "$XDG_CONFIG_HOME/kdedefaults/kwinrc" org.kde.kdecoration2 library "$chosen_deco_lib"
  set_ini "$XDG_CONFIG_HOME/kdedefaults/kwinrc" org.kde.kdecoration2 theme "$chosen_deco_theme"

  if [[ "$no_gtk" -eq 0 ]]; then
    if [[ "$theme_base" == "breeze" ]]; then
      case "$lim_variant" in
        dark) lim_gtk_folder="UnityBreeze-Dark" ;;
        light-classic) lim_gtk_folder="UnityBreeze-ClassicLight" ;;
        *) lim_gtk_folder="UnityBreeze" ;;
      esac
    else
      case "$lim_variant" in
        dark) lim_gtk_folder="UnityAmbiance-Dark" ;;
        light-classic) lim_gtk_folder="UnityAmbiance-ClassicLight" ;;
        cream) lim_gtk_folder="UnityAmbiance-Cream" ;;
        *) lim_gtk_folder="UnityAmbiance" ;;
      esac
    fi
    gtk_lim_args=(
      configure
      --config-dir "$XDG_CONFIG_HOME"
      --state-dir "$STATE_DIR"
      --variant "$lim_variant"
      --preset-dir "$STATE_DIR/gtk/$lim_gtk_folder"
      --menu-mode "$menu_mode"
      --menu-density "$menu_density"
      --decoration-layout "$lim_gtk_deco_layout"
    )
    [[ "$theme_base" == "breeze" ]] && gtk_lim_args+=(--gtk-theme Breeze)
    [[ "$font_mode" == "keep" ]] && gtk_lim_args+=(--keep-font)
    [[ "$no_button_accent" -eq 1 ]] && gtk_lim_args+=(--neutral-buttons)
    "$PYTHON_BIN" "$PROJECT_ROOT/scripts/gtk-lim.py" "${gtk_lim_args[@]}"
  fi
fi

mkdir -p "$STATE_DIR"
# Clean up legacy obsolete user-local flat plugin from older versions if present.
if [[ -f "$STATE_DIR/qt6/plugins/org.kde.kdecoration3/org.ambiance.unity.flat.decoration.so" ]]; then
  rm -f -- "$STATE_DIR/qt6/plugins/org.kde.kdecoration3/org.ambiance.unity.flat.decoration.so"
  info "Upgrade migration: removed obsolete user-local org.ambiance.unity.flat.decoration.so"
fi

upgrade_note="$("$PYTHON_BIN" - "$entries_tsv" "$INSTALL_MANIFEST" "$pre_backup" "$PROJECT_ROOT" "$VERSION" "${XDG_CACHE_HOME:-$HOME/.cache}" "$lim" <<'PY'
import datetime, importlib.util, json, os, sys
from pathlib import Path

tsv = Path(sys.argv[1])
manifest_path = Path(sys.argv[2])
pre_backup = sys.argv[3]
project_root = Path(sys.argv[4])
version = sys.argv[5]
cache_home = Path(sys.argv[6])
lim_enabled = sys.argv[7] == "1"

# Load scripts/version-check.py for consistent metadata & migration epoch.
vc = None
vc_path = project_root / "scripts" / "version-check.py"
if vc_path.is_file():
    spec = importlib.util.spec_from_file_location("unity_version_check", str(vc_path))
    if spec and spec.loader:
        vc = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(vc)

backup_manifest = json.loads((Path(pre_backup) / "manifest.json").read_text(encoding="utf-8"))
backup_by_path = {e["path"]: e for e in backup_manifest.get("entries", [])}

# Preserve original pre-install backup and original preexisting flags across re-installs
# so uninstall.sh never mistakes our own previously installed files for user files.
prev_manifest = {}
prev_targets = {}
effective_pre_backup = pre_backup
if manifest_path.is_file():
    try:
        prev_manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        prev_bp = prev_manifest.get("preInstallBackup", "")
        if prev_bp and (Path(prev_bp) / "manifest.json").is_file():
            effective_pre_backup = prev_bp
        for pt in prev_manifest.get("targets", []):
            p = pt.get("path")
            if p:
                prev_targets[p] = pt
    except Exception:
        prev_manifest = {}
        prev_targets = {}

targets = []
seen_dst = set()
for line in tsv.read_text(encoding="utf-8").splitlines():
    dst, kind, src, preexisting = line.split("\t", 3)
    seen_dst.add(dst)
    if dst in prev_targets:
        pt = prev_targets[dst]
        entry = {
            "path": dst,
            "kind": kind,
            "source": src,
            "preexisting": bool(pt.get("preexisting", False)),
        }
        if entry["preexisting"] and pt.get("backupDir"):
            entry["backupDir"] = pt.get("backupDir")
            entry["backupPath"] = pt.get("backupPath")
    else:
        entry = {
            "path": dst,
            "kind": kind,
            "source": src,
            "preexisting": preexisting == "1",
        }
        if preexisting == "1":
            be = backup_by_path.get(dst, {})
            entry["backupDir"] = pre_backup
            entry["backupPath"] = be.get("backup_path")
    targets.append(entry)

# Retain targets installed by a previous run (e.g. earlier --lim files) so uninstall cleans them too.
for p, pt in prev_targets.items():
    if p not in seen_dst:
        targets.append(pt)

prev_version = str(prev_manifest.get("version") or "")
prev_epoch = int(prev_manifest.get("migrationEpoch") or (1 if prev_manifest else 0))
prev_deco_hash = str(prev_manifest.get("decorationSourceHash") or "")
cur_epoch = int(getattr(vc, "MIGRATION_EPOCH", 2))
cur_schema = int(getattr(vc, "MANIFEST_SCHEMA_VERSION", 2))
git_commit = vc._git_out(project_root, "rev-parse", "--short", "HEAD") if vc else ""
deco_hash = vc.compute_decoration_source_hash(project_root) if vc else ""
plasma_ver = vc.detect_plasma_version() if vc else ""
qt_ver = vc.detect_qt_version() if vc else ""

# Automatic upgrade migrations when upgrading from an older version or migration epoch.
migrations_applied = []
is_upgrade = bool(prev_manifest) and (
    (prev_version and prev_version != version) or (prev_epoch < cur_epoch)
)
if is_upgrade and cache_home.is_dir():
    cleared = 0
    for pat in (
        "plasma_theme_UnityAmbiance*.kcache",
        "plasma-svgelements-UnityAmbiance*",
        "icon-cache.kcache",
    ):
        for cf in cache_home.glob(pat):
            try:
                cf.unlink()
                cleared += 1
            except OSError:
                pass
    if cleared:
        migrations_applied.append(f"cleared {cleared} stale Plasma/icon cache file(s)")
    if prev_epoch < cur_epoch:
        cfg_home = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
        if prev_epoch < 3:
            kdec_rc_path = cfg_home / "kdecoration_unityambiancerc"
            if kdec_rc_path.is_file():
                try:
                    kdec_txt = kdec_rc_path.read_text(encoding="utf-8")
                    if "OutlineActive=true" in kdec_txt and "UseCustomBorderColors=false" in kdec_txt:
                        kdec_rc_path.write_text(kdec_txt.replace("OutlineActive=true", "OutlineActive=false"), encoding="utf-8")
                        migrations_applied.append("disabled white window outline (OutlineActive=false)")
                except OSError:
                    pass
        if prev_epoch < 4:
            kdec_rc_path = cfg_home / "kdecoration_unityambiancerc"
            kdeglobals_path = cfg_home / "kdeglobals"
            is_breeze_setup = False
            for cfg_p, needle in (
                (kdec_rc_path, "UnityButtonStyle=ButtonBreeze"),
                (kdeglobals_path, "ColorScheme=Breeze"),
            ):
                if cfg_p.is_file():
                    try:
                        if needle in cfg_p.read_text(encoding="utf-8"):
                            is_breeze_setup = True
                            break
                    except OSError:
                        pass
            applets_rc = cfg_home / "plasma-org.kde.plasma.desktop-appletsrc"
            if is_breeze_setup and applets_rc.is_file():
                try:
                    lines = applets_rc.read_text(encoding="utf-8").splitlines(keepends=True)
                    titlebar_prefixes = set()
                    cur_sec = None
                    for ln in lines:
                        st = ln.strip()
                        if st.startswith("[") and st.endswith("]"):
                            cur_sec = st[1:-1]
                        elif st == "plugin=com.github.antroids.application-title-bar" and cur_sec:
                            titlebar_prefixes.add(f"{cur_sec}][Configuration][Appearance")
                    if titlebar_prefixes:
                        changed_tb = False
                        cur_sec = None
                        for idx, ln in enumerate(lines):
                            st = ln.strip()
                            if st.startswith("[") and st.endswith("]"):
                                cur_sec = st[1:-1]
                            elif cur_sec in titlebar_prefixes and st == "widgetButtonsIconsTheme=0":
                                lines[idx] = ln.replace("widgetButtonsIconsTheme=0", "widgetButtonsIconsTheme=1", 1)
                                changed_tb = True
                        if changed_tb:
                            applets_rc.write_text("".join(lines), encoding="utf-8")
                            migrations_applied.append("switched Breeze top-bar buttons to Breeze source (widgetButtonsIconsTheme=1)")
                except OSError:
                    pass
        migrations_applied.append(f"schema/migration epoch {prev_epoch} -> {cur_epoch}")

effective_deco_hash = deco_hash if lim_enabled else (prev_deco_hash or deco_hash)

manifest = {
    "schemaVersion": cur_schema,
    "project": "unity-ambiance-plasma6",
    "version": version,
    "gitCommit": git_commit or None,
    "migrationEpoch": cur_epoch,
    "decorationSourceHash": effective_deco_hash or None,
    "plasmaVersion": plasma_ver or None,
    "qtVersion": qt_ver or None,
    "installedAt": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "home": str(Path.home()),
    "projectRoot": str(project_root),
    "preInstallBackup": effective_pre_backup,
    "lastInstallBackup": pre_backup,
    "targets": targets,
}
if prev_version and prev_version != version:
    manifest["previousVersion"] = prev_version
elif prev_manifest.get("previousVersion"):
    manifest["previousVersion"] = prev_manifest["previousVersion"]

manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

if is_upgrade:
    mig_txt = f" ({'; '.join(migrations_applied)})" if migrations_applied else ""
    print(f"Upgraded Unity Ambiance: v{prev_version or '?'} -> v{version}{mig_txt}")
PY
)"
if [[ -n "$upgrade_note" ]]; then
  log "$upgrade_note"
fi
log "Installed packages to user directories (no system-wide files were modified)."

if [[ -n "$apply_variant" ]]; then
  log "Applying Unity desktop theme ($apply_variant, base=$theme_base, style=$style_edition)"
  apply_args=("$apply_variant" "--theme-base" "$theme_base" "--style" "$style_edition")
  if [[ "$button_style" != "auto" ]]; then
    apply_args+=("--button-style" "$button_style")
  elif [[ "$lim" -eq 1 ]]; then
    if [[ "$theme_base" == "breeze" ]]; then
      apply_args+=("--button-style" "breeze")
    else
      apply_args+=("--button-style" "$([[ "$style_edition" == "flat" ]] && printf modern || printf unity7)")
    fi
  fi
  if [[ "$explicit_button_position" -eq 1 || "$button_position" != "auto" ]]; then
    apply_args+=("--button-position" "$button_position")
  elif [[ "$lim" -eq 1 && -n "${effective_btn_pos:-}" ]]; then
    apply_args+=("--button-position" "$effective_btn_pos")
  elif [[ "$layout_name" == "ubuntu-modern" || "$layout_name" == "ambiance-modern" ]]; then
    apply_args+=("--button-position" "right")
  elif [[ "$layout_name" == "unity-classic" ]]; then
    apply_args+=("--button-position" "left")
  fi
  if [[ "$no_button_accent" -eq 1 ]]; then
    apply_args+=("--no-button-accent")
  elif [[ "$explicit_button_accent" -eq 1 ]]; then
    apply_args+=("--button-accent")
  fi
  if [[ -n "$accent_spec" ]]; then
    apply_args+=("--accent" "$accent_spec")
  fi
  if [[ "$explicit_menu_mode" -eq 1 || "$lim" -eq 1 ]]; then
    apply_args+=("--menu-mode" "$menu_mode")
  fi
  if [[ -n "$global_menu_visibility" ]]; then
    apply_args+=("--global-menu-visibility" "$global_menu_visibility")
  fi
  if [[ -n "$lim_visibility" ]]; then
    apply_args+=("--lim-visibility" "$lim_visibility")
  fi
  if [[ "$hide_lim_maximized" == "true" ]]; then
    apply_args+=("--hide-lim-maximized")
  elif [[ "$hide_lim_maximized" == "false" ]]; then
    apply_args+=("--show-lim-maximized")
  fi
  if [[ "$full_topbar_preset" -eq 1 ]]; then
    apply_args+=("--full-topbar-preset")
  fi
  if [[ "$no_gtk" -eq 1 ]]; then
    apply_args+=("--no-gtk")
  fi
  if [[ "$lim_hamburger" == "true" ]]; then
    apply_args+=("--lim-hamburger")
  elif [[ "$lim_hamburger" == "false" ]]; then
    apply_args+=("--no-lim-hamburger")
  fi
  if [[ -n "$lim_overflow_mode" ]]; then
    apply_args+=("--lim-overflow-mode" "$lim_overflow_mode")
  fi
  if [[ -n "$lim_overflow_icon" ]]; then
    apply_args+=("--lim-overflow-icon" "$lim_overflow_icon")
  fi
  if [[ "$lim_overflow_hover" == "true" ]]; then
    apply_args+=("--lim-overflow-hover")
  elif [[ "$lim_overflow_hover" == "false" ]]; then
    apply_args+=("--no-lim-overflow-hover")
  fi
  apply_args+=("--menu-density" "$menu_density" "--toolbar-arrows" "$toolbar_arrows" "--font-mode" "$font_mode" "--font-size" "$font_size" "--font-weight" "$font_weight" "--launch-animation" "$launch_animation" "--no-backup")
  if [[ -n "$explicit_dock_size" ]]; then
    apply_args+=("--dock-size" "$explicit_dock_size")
  fi
  if [[ "$firefox_mode" != "keep" ]]; then
    apply_args+=("--firefox-mode" "$firefox_mode")
  fi
  if [[ "$chromium_mode" != "keep" ]]; then
    apply_args+=("--chromium-mode" "$chromium_mode")
  fi
  "$PROJECT_ROOT/scripts/apply-theme.sh" "${apply_args[@]}"
elif [[ -n "$accent_spec" ]]; then
  "$PYTHON_BIN" "$PROJECT_ROOT/scripts/apply-accent.py" \
    --theme-base "$theme_base" \
    --accent "$accent_spec" \
    --project-root "$PROJECT_ROOT" \
    --config-dir "$XDG_CONFIG_HOME" \
    --state-dir "$STATE_DIR" >/dev/null
  info "Pre-tinted installed Kvantum/GTK assets with accent '$accent_spec'"
fi

if [[ -z "$apply_variant" && ( "$firefox_mode" != "keep" || "$chromium_mode" != "keep" ) ]]; then
  log "Configuring browser titlebar integration"
  "$PYTHON_BIN" "$PROJECT_ROOT/scripts/configure-browsers.py" \
    --firefox "$firefox_mode" \
    --chromium "$chromium_mode"
fi

if [[ "$unity_workspaces" -eq 1 && -z "$layout_name" ]]; then
  log "Configuring Unity 2x2 workspace grid"
  "$PROJECT_ROOT/scripts/configure-workspaces.sh" --enable --no-backup
  info "Tip: 'Unity Workspace Switcher' is installed in Add Widgets if you want to place the Unity 2x2 tile on your existing dock without resetting panels."
fi

if [[ -n "$layout_name" ]]; then
  log "Applying explicit layout: $layout_name (menu-mode=$menu_mode)"
  layout_args=("$layout_name" "--theme-base" "$theme_base" "--menu-mode" "$menu_mode")
  if [[ -n "$global_menu_visibility" ]]; then
    layout_args+=("--global-menu-visibility" "$global_menu_visibility")
  fi
  if [[ "$button_style" != "auto" ]]; then
    layout_args+=("--button-style" "$button_style")
  elif [[ "$theme_base" == "breeze" ]]; then
    layout_args+=("--button-style" "breeze")
  else
    layout_args+=("--button-style" "$([[ "$style_edition" == "flat" ]] && printf modern || printf unity7)")
  fi
  if [[ "$explicit_button_position" -eq 1 || "$button_position" != "auto" ]]; then
    layout_args+=("--button-position" "$button_position")
  fi
  if [[ "$no_button_accent" -eq 1 ]]; then
    layout_args+=("--no-button-accent")
  fi
  if [[ "$unity_maximized" -eq 1 ]]; then
    layout_args+=("--unity-maximized")
  fi
  if [[ "$unity_workspaces" -eq 1 ]]; then
    layout_args+=("--unity-workspaces")
  fi
  if [[ -n "$explicit_dock_size" ]]; then
    layout_args+=("--dock-size" "$explicit_dock_size")
  fi
  "$PROJECT_ROOT/scripts/apply-layout.sh" "${layout_args[@]}"
fi

log "Done. Pre-install backup: $pre_backup"
info "Restore with: scripts/restore.sh $pre_backup"
if [[ -z "$apply_variant" ]]; then
  info "Packages are installed but not applied. Use: scripts/install.sh --apply light|dark (or select in System Settings)."
fi
if [[ -z "$layout_name" ]]; then
  info "Panel layout was not changed. Use --layout unity-classic|ubuntu-modern|ambiance-modern only when you want to replace panels."
fi
if [[ "$lim" -eq 1 ]]; then
  sys_qt_plugins="$(detect_sys_qt_plugin_dir)"
  has_sys_plugin=0
  if [[ -n "$sys_qt_plugins" && -f "$sys_qt_plugins/org.kde.kdecoration3/org.ambiance.unity.decoration.so" ]]; then
    has_sys_plugin=1
  fi
  kwin_has_caps=0
  if command -v getcap >/dev/null 2>&1 && command -v kwin_wayland >/dev/null 2>&1; then
    if getcap "$(command -v kwin_wayland)" 2>/dev/null | grep -q 'cap_sys_nice'; then
      kwin_has_caps=1
    fi
  fi

  if [[ "$has_sys_plugin" -eq 0 && "$kwin_has_caps" -eq 1 ]] && ! is_sandbox; then
    warn "kwin_wayland has cap_sys_nice (AT_SECURE=1), so it ignores user QT_PLUGIN_PATH."
    warn "Skipped KWin reconfigure so kwinrc keeps $chosen_deco_lib."
    info "Run './setup.sh --lim' (or install the built .so files into ${sys_qt_plugins:-/usr/lib/x86_64-linux-gnu/qt6/plugins}/org.kde.kdecoration3{,.kcm}/) so KWin Wayland loads the Unity Ambiance decoration."
  else
    qdbus_bin="$(detect_qdbus || true)"
    if [[ -n "$qdbus_bin" ]] && ! is_sandbox; then
      if [[ "$menu_mode" != "none" ]]; then
        timeout 3 "$qdbus_bin" org.kde.kded6 /kded loadModule appmenu >/dev/null 2>&1 || true
      fi
      timeout 5 "$qdbus_bin" org.kde.KWin /KWin reconfigure >/dev/null 2>&1 || true
    fi
    info "LIM decoration/GTK activation applied. Re-login (or restart Plasma) if GTK/env settings need reloading."
  fi
  if find_in_lib_dirs -name 'libappmenu-gtk-module-wayland.so'; then
    info "GTK3 AppMenu: appmenu-gtk-module-wayland enabled; conflicting X11 gtk-modules entry removed from gtk-3.0/settings.ini."
  else
    info "GTK3 AppMenu: libappmenu-gtk-module-wayland.so not installed (Qt/KDE LIM works natively; install appmenu-gtk-module-wayland or pass --build-gtk-appmenu to setup.sh for GTK3 Wayland LIM)."
  fi
fi
