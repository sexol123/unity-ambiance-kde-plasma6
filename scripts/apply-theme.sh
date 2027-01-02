#!/usr/bin/env bash
# Apply Unity Ambiance Light or Dark colours and visuals WITHOUT touching the
# Plasma panel layout or changing the KWin window decoration library.
# SPDX-License-Identifier: MIT
set -euo pipefail
# shellcheck source=lib.sh
_self="${BASH_SOURCE[0]}"; while [[ -L "$_self" ]]; do _d="$(cd -- "$(dirname -- "$_self")" && pwd)"; _self="$(readlink -- "$_self")"; [[ "$_self" != /* ]] && _self="$_d/$_self"; done
source "$(cd -- "$(dirname -- "$_self")" && pwd)/lib.sh"; unset _self _d

usage() {
  cat <<'EOF'
Usage: apply-theme.sh dark|light|light-classic|cream [options]

Installs nothing. Applies an already-installed variant:
  - KDE colour scheme (UnityAmbiance / UnityAmbiance-Dark)
  - Plasma Style edition:
      * flat (default): UnityAmbiance6 / UnityAmbiance6-Dark
      * classic       : UnityAmbiance6-Classic / UnityAmbiance6-Classic-Dark (3D backlit Launcher tiles & smoky glass)
      * legacy        : pre-existing user UnityAmbiance Plasma Style (when installed), paired with Classic design
  - Optional Accent colour (--accent default|orange|aubergine|purple|blue|teal|green|red|amber|pink|#RRGGBB)
  - Kvantum theme and widget style (if the Qt6 Kvantum plugin is available)
  - GTK3 & GTK4/libadwaita CSS preset and settings harmonisation (opt-out: --no-gtk)
  - Ubuntu UI font keys (falling back to Noto Sans when Ubuntu is unavailable)
  - FollowsColorScheme icon wrapper theme (inheriting Yaru) and Yaru cursor theme
  - splash theme and Look-and-Feel package marker
  - original wallpaper, when a running Plasma session accepts it

Options:
  --theme-base ambiance|breeze      Base visual theme: ambiance (Ubuntu Unity Ambiance,
                                    default) or breeze (KDE Breeze colors, Plasma Style,
                                    icons, cursors, widgets & GTK; alias: --base)
  --style flat|classic|legacy       Select Plasma Style / Global Theme design edition (alias: --design)
  --button-style auto|modern|unity7|breeze
                                    Window button style: modern (flat Ubuntu Yaru), unity7/classic
                                    (matte Unity 7), breeze (KDE Breeze chevrons/X), or auto
                                    (matches --theme-base and --style; default)
  --button-position auto|left|right
                                    Window button placement: auto (preserves existing KWin
                                    side; default), left (Unity XIAN), or right (Ubuntu 26.10 /
                                    KDE minimize, maximize, close) (alias: --button-pos)
  --no-button-accent                Use Neutral (no accent colour) Close button in decoration,
                                    top-panel Aurorae theme, and GTK3/GTK4 CSD (alias: --neutral-buttons)
  --accent NAME|#RRGGBB             Apply custom or preset accent colour across KDE, Kvantum and GTK
  --menu-mode MODE                  Menu configuration: both|unity-lim|global|lim|none
                                    (unity-lim: always-on LIM in titlebars + Global Menu ONLY on maximized/fullscreen)
  --global-menu-visibility MODE     Top-panel Unity Global Menu visibility (--global-menu-mode):
                                    always|maximized|hover|maximized-hover
  --lim-visibility MODE             LIM display mode in titlebars:
                                    hover|always|always-caption-hover|active-only|active-hover
  --hide-lim-maximized              Hide titlebar LIM on maximized windows (ideal with top-panel Global Menu)
  --show-lim-maximized              Allow titlebar LIM on maximized windows
  --lim-hamburger                   Collapse LIM into a single hamburger button in titlebars
  --no-lim-hamburger                Show horizontal LIM items in titlebars (default)
  --lim-overflow-hover              Open LIM overflow (...) dropdown on hover (default)
  --no-lim-overflow-hover           Require clicking LIM overflow (...) button
  --full-topbar-preset              Sync existing Application Title Bar applet with full Unity preset
  --menu-density MODE               Context & dropdown menu item padding:
                                    comfortable (default, Breeze-like), compact (Unity 7 / KvAmbiance),
                                    or spacious (touch/HiDPI relaxed)
  --toolbar-arrows MODE             Kvantum toolbar button menu dropdown arrows:
                                    subtle (default, thin 5 px tarrow), hidden (hide delayed-popup
                                    arrows on buttons like Back/Forward), or standard (9 px arrow)
  --font-mode MODE                  UI font handling: ubuntu (default), keep (preserve existing
                                    KDE/GTK fonts; alias: --keep-fonts), or noto (Noto Sans)
  --font-size PT                    UI font point size (8-14, default 10)
  --font-weight WEIGHT              UI font weight: regular (default), medium, light, or bold
  --launch-animation MODE           App launch & window animation: keep (default), none, bounce,
                                    blink, or glide
  --dock-size PX                    Sync existing left dock width (40-64 px)
  --firefox-mode MODE               Optional Firefox/Gecko titlebar/CSD mode: keep|ssd|csd-hide-max|restore
  --chromium-mode MODE              Optional Chromium/Chrome/Brave/Edge/Vivaldi mode: keep|ssd|restore
  --no-gtk                          Skip GTK3/GTK4 theme & CSS harmonisation
  --no-backup                       Skip creating a config backup

It never calls plasma-apply-lookandfeel, never removes panel applets and never
changes KWin decoration library selection.
EOF
}

variant=""
theme_base="ambiance"
style_edition="flat"
button_style="auto"
explicit_button_style=""
button_position="auto"
explicit_button_position=""
no_button_accent=0
explicit_button_accent=0
accent_spec=""
menu_mode=""
global_menu_visibility=""
lim_visibility=""
hide_lim_maximized=""
lim_hamburger=""
lim_overflow_mode=""
lim_overflow_icon=""
lim_overflow_hover=""
full_topbar_preset=0
menu_density="comfortable"
toolbar_arrows="subtle"
font_mode="ubuntu"
font_size="10"
font_weight="regular"
launch_animation="keep"
dock_size=""
firefox_mode="keep"
chromium_mode="keep"
no_gtk=0
no_backup=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    light|light-classic|dark|cream|light-pure) variant="$1"; shift ;;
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
      button_style="$2"; explicit_button_style="$2"; shift 2 ;;
    --button-style=*|--buttons=*)
      button_style="${1#*=}"; explicit_button_style="$button_style"; shift ;;
    --button-position|--button-pos)
      [[ $# -ge 2 && "$2" != -* ]] || die "$1 requires auto, left, or right"
      button_position="$2"; explicit_button_position="$2"; shift 2 ;;
    --button-position=*|--button-pos=*)
      button_position="${1#*=}"; explicit_button_position="$button_position"; shift ;;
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
      menu_mode="$2"; shift 2 ;;
    --menu-mode=*)
      menu_mode="${1#*=}"; shift ;;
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
      dock_size="$2"; shift 2 ;;
    --dock-size=*)
      dock_size="${1#*=}"; shift ;;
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
    --no-gtk) no_gtk=1; shift ;;
    --no-backup) no_backup=1; shift ;;
    -h|--help) usage; exit 0 ;;
    *) die "Unknown argument for apply-theme.sh: $1" ;;
  esac
done
[[ -n "$variant" ]] || { usage >&2; exit 2; }

case "$theme_base" in
  ambiance|unity) theme_base="ambiance" ;;
  breeze|kde|kde-breeze) theme_base="breeze" ;;
  *) die "--theme-base must be 'ambiance' or 'breeze' (got: $theme_base)" ;;
esac
case "$style_edition" in
  flat|modern) style_edition="flat" ;;
  classic|backlit) style_edition="classic" ;;
  legacy) style_edition="legacy" ;;
  *) die "--style must be 'flat', 'classic', or 'legacy' (got: $style_edition)" ;;
esac
case "$menu_density" in
  compact|comfortable|spacious) ;;
  *) die "--menu-density must be compact, comfortable, or spacious (got: $menu_density)" ;;
esac
case "$toolbar_arrows" in
  subtle|hidden|standard) ;;
  *) die "--toolbar-arrows must be subtle, hidden, or standard (got: $toolbar_arrows)" ;;
esac
case "$font_mode" in
  ubuntu|keep|noto) ;;
  *) die "--font-mode must be ubuntu, keep, or noto (got: $font_mode)" ;;
esac
[[ "$font_size" =~ ^[0-9]+$ ]] && (( font_size >= 8 && font_size <= 14 )) || die "--font-size must be 8..14 (got: $font_size)"
case "$font_weight" in
  regular|medium|light|bold) ;;
  *) die "--font-weight must be regular, medium, light, or bold (got: $font_weight)" ;;
esac
case "$button_position" in
  auto|left|right) ;;
  *) die "--button-position must be auto, left, or right (got: $button_position)" ;;
esac
case "$launch_animation" in
  keep|none|bounce|blink|glide) ;;
  *) die "--launch-animation must be keep, none, bounce, blink, or glide (got: $launch_animation)" ;;
esac
if [[ -n "$dock_size" ]]; then
  [[ "$dock_size" =~ ^[0-9]+$ ]] && (( dock_size >= 40 && dock_size <= 64 )) || die "--dock-size must be 40..64 (got: $dock_size)"
fi
if [[ "$variant" == "light-pure" ]]; then
  variant="cream"
fi

case "$button_style" in
  auto)
    if [[ "$theme_base" == "breeze" ]]; then
      resolved_button_style="breeze"
    elif [[ "$style_edition" == "flat" ]]; then
      resolved_button_style="modern"
    else
      resolved_button_style="classic"
    fi
    ;;
  modern|flat|yaru) resolved_button_style="modern" ;;
  classic|unity7|unity) resolved_button_style="classic" ;;
  breeze|kde) resolved_button_style="breeze" ;;
  *) die "--button-style must be 'auto', 'modern' (or flat), 'unity7' (or classic), or 'breeze'" ;;
esac

if [[ -n "$menu_mode" ]]; then
  case "$menu_mode" in
    both|global|lim|none) ;;
    unity-lim|lim-maximized|hybrid)
      menu_mode="unity-lim"
      [[ -z "$lim_visibility" ]] && lim_visibility="always"
      [[ -z "$hide_lim_maximized" ]] && hide_lim_maximized="true"
      [[ -z "$global_menu_visibility" ]] && global_menu_visibility="maximized"
      ;;
    *) die "--menu-mode must be both, unity-lim, global, lim, or none (got: $menu_mode)" ;;
  esac
fi

if [[ -n "$global_menu_visibility" ]]; then
  case "$global_menu_visibility" in
    always|maximized|hover|maximized-hover) ;;
    *) die "--global-menu-visibility must be always, maximized, hover, or maximized-hover (got: $global_menu_visibility)" ;;
  esac
fi

if [[ -n "$lim_overflow_mode" ]]; then
  case "$lim_overflow_mode" in
    full|preserve-title) ;;
    *) die "--lim-overflow-mode must be full or preserve-title (got: $lim_overflow_mode)" ;;
  esac
fi
if [[ -n "$lim_overflow_icon" ]]; then
  case "$lim_overflow_icon" in
    ellipsis|hamburger) ;;
    *) die "--lim-overflow-icon must be ellipsis or hamburger (got: $lim_overflow_icon)" ;;
  esac
fi
if [[ -n "$lim_visibility" ]]; then
  case "$lim_visibility" in
    hover|always|always-caption-hover|active-only|active-hover) ;;
    *) die "--lim-visibility must be hover, always, always-caption-hover, active-only, or active-hover (got: $lim_visibility)" ;;
  esac
fi

kvantum_theme=""
cursor_target="Yaru"
if [[ "$theme_base" == "breeze" ]]; then
  widget_style="Breeze"
  wallpaper_id="Next"
  cursor_target="breeze_cursors"
  case "$variant" in
    light|cream)
      scheme="BreezeLight"
      gtk_preset_name="UnityBreeze"
      icons="breeze"
      fallback_icons="breeze-dark"
      lfe_id="org.kde.breeze.desktop"
      if [[ -d "/usr/share/plasma/desktoptheme/breeze-light" || -d "$XDG_DATA_HOME/plasma/desktoptheme/breeze-light" ]]; then
        plasma_style="breeze-light"
      else
        plasma_style="default"
      fi
      ;;
    light-classic)
      scheme="BreezeClassic"
      gtk_preset_name="UnityBreeze-ClassicLight"
      icons="breeze"
      fallback_icons="breeze-dark"
      lfe_id="org.kde.breezetwilight.desktop"
      if [[ -d "/usr/share/plasma/desktoptheme/breeze-dark" || -d "$XDG_DATA_HOME/plasma/desktoptheme/breeze-dark" ]]; then
        plasma_style="breeze-dark"
      else
        plasma_style="default"
      fi
      ;;
    dark)
      scheme="BreezeDark"
      gtk_preset_name="UnityBreeze-Dark"
      icons="breeze-dark"
      fallback_icons="breeze"
      lfe_id="org.kde.breezedark.desktop"
      if [[ -d "/usr/share/plasma/desktoptheme/breeze-dark" || -d "$XDG_DATA_HOME/plasma/desktoptheme/breeze-dark" ]]; then
        plasma_style="breeze-dark"
      else
        plasma_style="default"
      fi
      ;;
  esac
else
  case "$variant" in
    light|light-classic|cream)
      if [[ "$variant" == "cream" ]]; then
        scheme="UnityAmbiance-Cream"
        kvantum_theme="UnityAmbiance-Cream"
        gtk_preset_name="UnityAmbiance-Cream"
      elif [[ "$variant" == "light-classic" ]]; then
        scheme="UnityAmbiance"
        kvantum_theme="UnityAmbiance-ClassicLight"
        gtk_preset_name="UnityAmbiance-ClassicLight"
      else
        scheme="UnityAmbiance"
        kvantum_theme="UnityAmbiance"
        gtk_preset_name="UnityAmbiance"
      fi
      widget_style="kvantum"
      wallpaper_id="UnityAmbiance"
      icons="UnityAmbiance"
      fallback_icons="Yaru"
      if [[ "$style_edition" == "flat" ]]; then
        plasma_style="UnityAmbiance6"
        lfe_id="org.ambiance.unity.desktop"
      else
        plasma_style="UnityAmbiance6-Classic"
        lfe_id="org.ambiance.unityclassic.desktop"
      fi
      ;;
    dark)
      scheme="UnityAmbiance-Dark"
      kvantum_theme="UnityAmbiance-Dark"
      widget_style="kvantum"
      wallpaper_id="UnityAmbiance-Dark"
      icons="UnityAmbiance-Dark"
      fallback_icons="Yaru-dark"
      gtk_preset_name="UnityAmbiance-Dark"
      if [[ "$style_edition" == "flat" ]]; then
        plasma_style="UnityAmbiance6-Dark"
        lfe_id="org.ambiance.unitydark.desktop"
      else
        plasma_style="UnityAmbiance6-Classic-Dark"
        lfe_id="org.ambiance.unityclassicdark.desktop"
      fi
      ;;
  esac
fi

if [[ "$theme_base" == "ambiance" && "$style_edition" == "legacy" ]]; then
  legacy_theme_id="UnityAmbiance"
  if [[ -d "$XDG_DATA_HOME/plasma/desktoptheme/$legacy_theme_id" || -d "/usr/share/plasma/desktoptheme/$legacy_theme_id" ]]; then
    plasma_style="$legacy_theme_id"
  else
    warn "Pre-existing legacy '$legacy_theme_id' Plasma Style not found; using $plasma_style instead"
  fi
fi

scheme_file=""
if [[ -f "$XDG_DATA_HOME/color-schemes/$scheme.colors" ]]; then
  scheme_file="$XDG_DATA_HOME/color-schemes/$scheme.colors"
elif [[ -f "/usr/share/color-schemes/$scheme.colors" ]]; then
  scheme_file="/usr/share/color-schemes/$scheme.colors"
fi
if [[ "$theme_base" == "ambiance" ]]; then
  [[ -n "$scheme_file" ]] || die "Colour scheme not installed: $XDG_DATA_HOME/color-schemes/$scheme.colors (run install.sh first)"
  [[ -d "$XDG_DATA_HOME/plasma/desktoptheme/$plasma_style" || -d "/usr/share/plasma/desktoptheme/$plasma_style" ]] || die "Plasma style not installed: $plasma_style"
  [[ -d "$XDG_CONFIG_HOME/Kvantum/$kvantum_theme" ]] || die "Kvantum theme not installed: $kvantum_theme"
fi

accent_rgb=""
if [[ -n "$accent_spec" ]]; then
  accent_rgb="$("$PYTHON_BIN" "$PROJECT_ROOT/scripts/apply-accent.py" --check --theme-base "$theme_base" --accent "$accent_spec")" \
    || die "Invalid --accent value: $accent_spec"
fi

if [[ "$no_backup" -eq 0 ]]; then
  mapfile -t cfg_paths < <(config_paths_for_apply)
  backup_dir="$(create_backup "apply-$variant" "${cfg_paths[@]}")"
  log "Backed up configuration to $backup_dir"
else
  backup_dir=""
fi

# Never invoke host /usr/* plasma-apply-* binaries during sandbox runs, while still
# allowing sandbox tests that inject mock plasma-apply-* helpers via PATH.
can_run_plasma_apply() {
  local bin
  bin="$(command -v "$1" 2>/dev/null || true)"
  [[ -n "$bin" ]] || return 1
  if is_sandbox && [[ "$bin" == /usr/* || "$bin" == /bin/* ]]; then
    return 1
  fi
  return 0
}

# 1. Colour scheme: prefer the Plasma helper; fall back to merging the scheme
#    directly into kdeglobals so the operation also works without a session bus.
mkdir -p "$(dirname -- "$XDG_CONFIG_HOME/kdeglobals")"
merged=0
if can_run_plasma_apply plasma-apply-colorscheme; then
  if timeout 10 plasma-apply-colorscheme "$scheme" >/dev/null 2>&1; then
    info "Applied colour scheme via plasma-apply-colorscheme: $scheme"
  elif [[ -n "$scheme_file" ]]; then
    warn "plasma-apply-colorscheme did not complete; merging $scheme into kdeglobals"
    "$PYTHON_BIN" "$PROJECT_ROOT/scripts/kde-config-merge.py" merge "$XDG_CONFIG_HOME/kdeglobals" "$scheme_file"
    merged=1
  fi
elif [[ -n "$scheme_file" ]]; then
  "$PYTHON_BIN" "$PROJECT_ROOT/scripts/kde-config-merge.py" merge "$XDG_CONFIG_HOME/kdeglobals" "$scheme_file"
  merged=1
fi
set_ini "$XDG_CONFIG_HOME/kdeglobals" General ColorScheme "$scheme"

# 1b. Optional custom / preset Accent colour (KDE AccentColor + Kvantum + GTK).
mkdir -p "$XDG_CONFIG_HOME/kdedefaults"
if [[ -n "$accent_spec" ]]; then
  accent_rgb="$("$PYTHON_BIN" "$PROJECT_ROOT/scripts/apply-accent.py" \
    --theme-base "$theme_base" \
    --accent "$accent_spec" \
    --project-root "$PROJECT_ROOT" \
    --config-dir "$XDG_CONFIG_HOME" \
    --state-dir "$STATE_DIR")"
  accent_lc="$(printf '%s' "$accent_spec" | tr '[:upper:]' '[:lower:]')"
  is_default_accent=0
  if [[ "$theme_base" == "breeze" ]]; then
    case "$accent_lc" in default|breeze|kde) is_default_accent=1 ;; esac
  else
    case "$accent_lc" in default|orange|ubuntu) is_default_accent=1 ;; esac
  fi
  if [[ "$is_default_accent" -eq 1 ]]; then
    "$PYTHON_BIN" "$PROJECT_ROOT/scripts/kde-config-merge.py" unset "$XDG_CONFIG_HOME/kdeglobals" General AccentColor 2>/dev/null || true
    "$PYTHON_BIN" "$PROJECT_ROOT/scripts/kde-config-merge.py" unset "$XDG_CONFIG_HOME/kdedefaults/kdeglobals" General AccentColor 2>/dev/null || true
    # Re-apply colour scheme after clearing AccentColor so [Colors:*] sections drop any old custom tint.
    if can_run_plasma_apply plasma-apply-colorscheme; then
      timeout 10 plasma-apply-colorscheme "$scheme" >/dev/null 2>&1 \
        || { [[ -n "$scheme_file" ]] && "$PYTHON_BIN" "$PROJECT_ROOT/scripts/kde-config-merge.py" merge "$XDG_CONFIG_HOME/kdeglobals" "$scheme_file"; }
    elif [[ -n "$scheme_file" ]]; then
      "$PYTHON_BIN" "$PROJECT_ROOT/scripts/kde-config-merge.py" merge "$XDG_CONFIG_HOME/kdeglobals" "$scheme_file"
    fi
    info "Accent colour: $([[ "$theme_base" == "breeze" ]] && printf 'Breeze Blue (default)' || printf 'Ubuntu Orange (default)')"
  else
    set_ini "$XDG_CONFIG_HOME/kdeglobals" General AccentColor "$accent_rgb"
    set_ini "$XDG_CONFIG_HOME/kdedefaults/kdeglobals" General AccentColor "$accent_rgb"
    if [[ "$merged" -eq 1 ]]; then
      set_ini "$XDG_CONFIG_HOME/kdeglobals" "Colors:Selection" BackgroundNormal "$accent_rgb"
      set_ini "$XDG_CONFIG_HOME/kdeglobals" "Colors:Button" DecorationFocus "$accent_rgb"
      set_ini "$XDG_CONFIG_HOME/kdeglobals" "Colors:Button" DecorationHover "$accent_rgb"
      set_ini "$XDG_CONFIG_HOME/kdeglobals" "Colors:View" DecorationFocus "$accent_rgb"
      set_ini "$XDG_CONFIG_HOME/kdeglobals" "Colors:View" DecorationHover "$accent_rgb"
    fi
    if can_run_plasma_apply plasma-apply-colorscheme; then
      timeout 10 plasma-apply-colorscheme --accent-color "rgb($accent_rgb)" >/dev/null 2>&1 || true
    fi
    info "Accent colour applied: $accent_spec ($accent_rgb)"
  fi
fi

# 2. Plasma Style (clear stale SVG/color caches for our theme IDs before applying).
XDG_CACHE_HOME="${XDG_CACHE_HOME:-$HOME/.cache}"
rm -f -- "$XDG_CACHE_HOME/plasma_theme_${plasma_style}.kcache" "$XDG_CACHE_HOME/plasma-svgelements-${plasma_style}"* "$XDG_CACHE_HOME/icon-cache.kcache" 2>/dev/null || true
set_ini "$XDG_CONFIG_HOME/plasmarc" Theme name "$plasma_style"
if can_run_plasma_apply plasma-apply-desktoptheme; then
  if ! timeout 10 plasma-apply-desktoptheme "$plasma_style" >/dev/null 2>&1; then
    warn "plasma-apply-desktoptheme did not complete; plasmarc already updated (restart plasmashell or re-login to reload)"
  fi
fi

# 3. Widget style: native KDE Breeze (for --theme-base breeze) or Kvantum (for Ambiance).
has_kvantum_plugin=0
if [[ "$theme_base" == "breeze" ]]; then
  "$PYTHON_BIN" "$PROJECT_ROOT/scripts/kde-config-merge.py" unset "$XDG_CONFIG_HOME/kdeglobals" General widgetStyle 2>/dev/null || true
  set_ini "$XDG_CONFIG_HOME/kdeglobals" KDE widgetStyle "$widget_style"
  set_ini "$XDG_CONFIG_HOME/kdedefaults/kdeglobals" KDE widgetStyle "$widget_style"
  info "Qt widget style selected: $widget_style (KDE Breeze)"
  if ! is_sandbox && command -v dbus-send >/dev/null 2>&1; then
    timeout 3 dbus-send --session --type=signal /KGlobalSettings org.kde.KGlobalSettings.notifyChange int32:2 int32:0 >/dev/null 2>&1 || true
  fi
else
  set_ini "$XDG_CONFIG_HOME/Kvantum/kvantum.kvconfig" General theme "$kvantum_theme"
  if find_in_lib_dirs -path '*qt6*styles/libkvantum.so'; then
    has_kvantum_plugin=1
    set_ini "$XDG_CONFIG_HOME/kdeglobals" KDE widgetStyle "$widget_style"
    info "Kvantum theme selected: $kvantum_theme (widgetStyle=$widget_style)"
  else
    warn "Qt6 Kvantum style plugin (libkvantum.so) not found; leaving widgetStyle unchanged"
  fi

  # 3a. Context & dropdown menu item density + toolbar arrows in installed Kvantum themes.
  case "$menu_density" in
    compact)     kv_mt=2; kv_ft=1 ;;
    spacious)    kv_mt=6; kv_ft=2 ;;
    *)           kv_mt=4; kv_ft=1 ;;
  esac
  case "$toolbar_arrows" in
    hidden)   kv_tb_el="none"; kv_tb_sz=0 ;;
    standard) kv_tb_el="arrow"; kv_tb_sz=9 ;;
    *)        kv_tb_el="tarrow"; kv_tb_sz=5 ;;
  esac
  for kv_file in \
    "$XDG_CONFIG_HOME/Kvantum/UnityAmbiance/UnityAmbiance.kvconfig" \
    "$XDG_CONFIG_HOME/Kvantum/UnityAmbiance/UnityAmbianceDark.kvconfig" \
    "$XDG_CONFIG_HOME/Kvantum/UnityAmbiance-Dark/UnityAmbiance-Dark.kvconfig" \
    "$XDG_CONFIG_HOME/Kvantum/UnityAmbiance-ClassicLight/UnityAmbiance-ClassicLight.kvconfig" \
    "$XDG_CONFIG_HOME/Kvantum/UnityAmbiance-Cream/UnityAmbiance-Cream.kvconfig"; do
    if [[ -f "$kv_file" ]]; then
      set_ini "$kv_file" MenuItem text.margin.top "$kv_mt"
      set_ini "$kv_file" MenuItem text.margin.bottom "$kv_mt"
      set_ini "$kv_file" MenuItem frame.top "$kv_ft"
      set_ini "$kv_file" MenuItem frame.bottom "$kv_ft"
      set_ini "$kv_file" ToolbarButton indicator.element "$kv_tb_el"
      set_ini "$kv_file" ToolbarButton indicator.size "$kv_tb_sz"
    fi
  done
  info "Context menu density: $menu_density (Kvantum MenuItem margin=${kv_mt}px); toolbar arrows: $toolbar_arrows (${kv_tb_el}/${kv_tb_sz}px)"
  # Notify running Qt6/KDE processes (including kwin_wayland and plasmashell) to
  # reload the updated Kvantum .svg/.kvconfig immediately (KGlobalSettings::StyleChanged=2).
  if [[ "$has_kvantum_plugin" -eq 1 ]] && ! is_sandbox && command -v dbus-send >/dev/null 2>&1; then
    timeout 3 dbus-send --session --type=signal /KGlobalSettings org.kde.KGlobalSettings.notifyChange int32:2 int32:0 >/dev/null 2>&1 || true
  fi
fi

# 3b. Typography: optional Ubuntu (Unity 7 default), Noto Sans, or keep user's existing fonts.
gtk_font_arg=""
if [[ "$font_mode" == "keep" ]]; then
  info "KDE/GTK fonts: kept existing user font settings (--font-mode keep)"
else
  if [[ "$font_mode" == "noto" ]]; then
    font_family="Noto Sans"
  elif command -v fc-match >/dev/null 2>&1 && fc-match -f '%{family}' Ubuntu 2>/dev/null | grep -q 'Ubuntu'; then
    font_family="Ubuntu"
  else
    font_family="Noto Sans"
    warn "Ubuntu font not detected; using Noto Sans fallback for KDE font keys"
  fi
  case "$font_weight" in
    light)  gtk_weight_lbl="Light " ;;
    medium) gtk_weight_lbl="Medium " ;;
    bold)   gtk_weight_lbl="Bold " ;;
    *)      gtk_weight_lbl="" ;;
  esac
  gtk_font_arg="${font_family} ${gtk_weight_lbl}${font_size}"
  mkdir -p "$XDG_CONFIG_HOME/kdedefaults"
  while IFS=$'\t' read -r font_key font_value; do
    [[ -z "$font_key" ]] && continue
    if [[ "$font_key" == "activeFont" ]]; then
      set_ini "$XDG_CONFIG_HOME/kdeglobals" WM "$font_key" "$font_value"
      set_ini "$XDG_CONFIG_HOME/kdedefaults/kdeglobals" WM "$font_key" "$font_value"
    fi
    set_ini "$XDG_CONFIG_HOME/kdeglobals" General "$font_key" "$font_value"
    set_ini "$XDG_CONFIG_HOME/kdedefaults/kdeglobals" General "$font_key" "$font_value"
  done < <("$PYTHON_BIN" - "$PROJECT_ROOT/design/tokens/typography.json" "$font_family" "$font_size" "$font_weight" <<'PY'
import json, sys
tokens = json.load(open(sys.argv[1], encoding="utf-8"))
family = sys.argv[2]
size_pt = int(sys.argv[3])
weight_name = sys.argv[4]
# Qt5/KDE 10-field legacy weight mapping (Qt6 auto-converts 10-field legacy weights cleanly)
w_map = {"light": "25", "regular": "50", "medium": "57", "bold": "75"}
w_code = w_map.get(weight_name, "50")
for key in ("font", "fixed", "smallestReadableFont", "toolBarFont", "menuFont", "activeFont", "taskbarFont"):
    value = tokens["kdeKeys"][key]
    if family == "Noto Sans":
        value = value.replace("Ubuntu Mono", "Noto Sans Mono").replace("Ubuntu", "Noto Sans")
    parts = value.split(",")
    if len(parts) >= 5:
        pt = max(7, size_pt - 2) if key == "smallestReadableFont" else size_pt
        parts[1] = str(pt)
        parts[4] = w_code
        value = ",".join(parts)
    print(f"{key}\t{value}")
PY
)
  info "KDE font: $font_family ${font_size}pt ($font_weight)"
fi

# 3c. Optional native KDE launch & window animation feedback.
if [[ "$launch_animation" != "keep" ]]; then
  case "$launch_animation" in
    none)
      set_ini "$XDG_CONFIG_HOME/klaunchrc" FeedbackStyle BusyCursor false
      set_ini "$XDG_CONFIG_HOME/klaunchrc" BusyCursorSettings Bouncing false
      set_ini "$XDG_CONFIG_HOME/klaunchrc" BusyCursorSettings Blinking false
      ;;
    bounce)
      set_ini "$XDG_CONFIG_HOME/klaunchrc" FeedbackStyle BusyCursor true
      set_ini "$XDG_CONFIG_HOME/klaunchrc" BusyCursorSettings Bouncing true
      set_ini "$XDG_CONFIG_HOME/klaunchrc" BusyCursorSettings Blinking false
      set_ini "$XDG_CONFIG_HOME/kwinrc" Plugins scaleEnabled true
      set_ini "$XDG_CONFIG_HOME/kwinrc" Plugins glideEnabled false
      ;;
    blink)
      set_ini "$XDG_CONFIG_HOME/klaunchrc" FeedbackStyle BusyCursor true
      set_ini "$XDG_CONFIG_HOME/klaunchrc" BusyCursorSettings Bouncing false
      set_ini "$XDG_CONFIG_HOME/klaunchrc" BusyCursorSettings Blinking true
      ;;
    glide)
      set_ini "$XDG_CONFIG_HOME/klaunchrc" FeedbackStyle BusyCursor true
      set_ini "$XDG_CONFIG_HOME/klaunchrc" BusyCursorSettings Bouncing true
      set_ini "$XDG_CONFIG_HOME/klaunchrc" BusyCursorSettings Blinking false
      set_ini "$XDG_CONFIG_HOME/kwinrc" Plugins glideEnabled true
      set_ini "$XDG_CONFIG_HOME/kwinrc" Plugins scaleEnabled false
      ;;
  esac
  info "Launch/window animation preset: $launch_animation"
fi

# 4. Icons and cursor: prefer our FollowsColorScheme wrapper theme, falling back to Yaru.
chosen_icons=""
if [[ -f "$XDG_DATA_HOME/icons/$icons/index.theme" || -f "/usr/share/icons/$icons/index.theme" ]]; then
  chosen_icons="$icons"
elif [[ -f "/usr/share/icons/$fallback_icons/index.theme" || -f "$XDG_DATA_HOME/icons/$fallback_icons/index.theme" ]]; then
  chosen_icons="$fallback_icons"
fi
if [[ -n "$chosen_icons" ]]; then
  set_ini "$XDG_CONFIG_HOME/kdeglobals" Icons Theme "$chosen_icons"
  set_ini "$XDG_CONFIG_HOME/kdedefaults/kdeglobals" Icons Theme "$chosen_icons"
  rm -f -- "$XDG_CACHE_HOME/icon-cache.kcache" "$XDG_CACHE_HOME/ksvg-elements"* 2>/dev/null || true
  if command -v dbus-send >/dev/null 2>&1 && ! is_sandbox; then
    for icon_grp in 0 1 2 3 4 5; do
      dbus-send --session --type=signal /KIconLoader org.kde.KIconLoader.iconChanged int32:"$icon_grp" >/dev/null 2>&1 || true
    done
  fi
  info "Icon theme: $chosen_icons"
else
  warn "Icon theme '$icons' is not installed; keeping the current icon theme"
fi
chosen_cursor=""
_cursor_targets=("$cursor_target")
if [[ "$cursor_target" == "Yaru" ]]; then
  _cursor_targets+=("breeze_cursors")
fi
for _cand_cur in "${_cursor_targets[@]}"; do
  if [[ -f "/usr/share/icons/$_cand_cur/cursor.theme" || -f "/usr/share/icons/$_cand_cur/index.theme" || -d "$XDG_DATA_HOME/icons/$_cand_cur/cursors" || -d "/usr/share/icons/$_cand_cur/cursors" ]]; then
    chosen_cursor="$_cand_cur"
    break
  fi
done
if [[ -n "$chosen_cursor" ]]; then
  set_ini "$XDG_CONFIG_HOME/kcminputrc" Mouse cursorTheme "$chosen_cursor"
  set_ini "$XDG_CONFIG_HOME/kdedefaults/kcminputrc" Mouse cursorTheme "$chosen_cursor"
  if can_run_plasma_apply plasma-apply-cursortheme; then
    timeout 10 plasma-apply-cursortheme "$chosen_cursor" >/dev/null 2>&1 || warn "plasma-apply-cursortheme did not complete; kcminputrc already updated"
  fi
  if [[ "$chosen_cursor" != "$cursor_target" ]]; then
    info "Cursor theme '$cursor_target' not found; using '$chosen_cursor' fallback"
  fi
else
  warn "Cursor theme '$cursor_target' not found; keeping the current cursor theme"
fi

# 5. Splash, Look-and-Feel marker, kdedefaults sync and wallpaper.
ksplash_theme="$lfe_id"
if [[ "$theme_base" == "breeze" ]]; then
  ksplash_theme="org.kde.breeze.desktop"
fi
set_ini "$XDG_CONFIG_HOME/ksplashrc" KSplash Theme "$ksplash_theme"
set_ini "$XDG_CONFIG_HOME/kdedefaults/ksplashrc" KSplash Theme "$ksplash_theme"
set_ini "$XDG_CONFIG_HOME/kdeglobals" KDE LookAndFeelPackage "$lfe_id"
set_ini "$XDG_CONFIG_HOME/kdedefaults/kdeglobals" General ColorScheme "$scheme"
set_ini "$XDG_CONFIG_HOME/kdedefaults/plasmarc" Theme name "$plasma_style"
printf '%s\n' "$lfe_id" > "$XDG_CONFIG_HOME/kdedefaults/package"

wallpaper_path=""
if [[ -d "$XDG_DATA_HOME/wallpapers/$wallpaper_id" ]]; then
  wallpaper_path="$XDG_DATA_HOME/wallpapers/$wallpaper_id"
elif [[ -d "/usr/share/wallpapers/$wallpaper_id" ]]; then
  wallpaper_path="/usr/share/wallpapers/$wallpaper_id"
fi
if [[ -n "$wallpaper_path" ]]; then
  if can_run_plasma_apply plasma-apply-wallpaperimage; then
    if ! timeout 12 plasma-apply-wallpaperimage "$wallpaper_path" >/dev/null 2>&1; then
      warn "plasma-apply-wallpaperimage did not complete (no running Plasma session?); wallpaper package is installed but not confirmed applied"
    else
      info "Wallpaper applied: $wallpaper_id"
    fi
  fi
  set_ini "$XDG_CONFIG_HOME/plasmarc" Wallpaper Image "$wallpaper_id"
elif [[ "$theme_base" == "ambiance" ]]; then
  set_ini "$XDG_CONFIG_HOME/plasmarc" Wallpaper Image "$wallpaper_id"
fi

# Re-assert the Qt style at the end: some Plasma helpers refresh kdeglobals and
# otherwise restore defaults after we selected Kvantum or Breeze.
if [[ "$theme_base" == "breeze" ]]; then
  "$PYTHON_BIN" "$PROJECT_ROOT/scripts/kde-config-merge.py" unset "$XDG_CONFIG_HOME/kdeglobals" General widgetStyle 2>/dev/null || true
  set_ini "$XDG_CONFIG_HOME/kdeglobals" KDE widgetStyle "$widget_style"
  set_ini "$XDG_CONFIG_HOME/kdedefaults/kdeglobals" KDE widgetStyle "$widget_style"
elif [[ -f "$XDG_CONFIG_HOME/Kvantum/kvantum.kvconfig" && "$has_kvantum_plugin" -eq 1 ]]; then
  "$PYTHON_BIN" "$PROJECT_ROOT/scripts/kde-config-merge.py" unset "$XDG_CONFIG_HOME/kdeglobals" General widgetStyle 2>/dev/null || true
  set_ini "$XDG_CONFIG_HOME/kdeglobals" KDE widgetStyle "$widget_style"
  set_ini "$XDG_CONFIG_HOME/kdedefaults/kdeglobals" KDE widgetStyle "$widget_style"
fi

# 6. Window button style (Modern Flat Ubuntu vs Unity 7 Matte vs KDE Breeze), Close accent,
#    LIM visibility conditions, and top-panel Application Title Bar / Global Menu sync.
case "$resolved_button_style" in
  breeze) kdec_unity_style="ButtonBreeze" ;;
  modern) kdec_unity_style="ButtonModernFlat" ;;
  *)      kdec_unity_style="ButtonUnityClassic" ;;
esac
aurorae_base="$([[ "$resolved_button_style" == "modern" ]] && printf 'UnityAmbiance-Modern' || printf 'UnityAmbiance')"
aurorae_btn_theme="$aurorae_base"
if [[ "$no_button_accent" -eq 1 ]]; then
  aurorae_btn_theme="${aurorae_base}-Neutral"
fi

if [[ -n "$explicit_button_position" && "$button_position" != "auto" ]]; then
  if [[ "$button_position" == "right" ]]; then
    set_ini "$XDG_CONFIG_HOME/kwinrc" org.kde.kdecoration2 ButtonsOnLeft ""
    set_ini "$XDG_CONFIG_HOME/kwinrc" org.kde.kdecoration2 ButtonsOnRight "IAX"
    info "Window button position: right (IAX / Minimize-Maximize-Close)"
  else
    set_ini "$XDG_CONFIG_HOME/kwinrc" org.kde.kdecoration2 ButtonsOnLeft "XIAN"
    set_ini "$XDG_CONFIG_HOME/kwinrc" org.kde.kdecoration2 ButtonsOnRight ""
    info "Window button position: left (XIAN / Close-Minimize-Maximize)"
  fi
fi

kdec_rc="$XDG_CONFIG_HOME/kdecoration_unityambiancerc"
if [[ -f "$kdec_rc" || "$theme_base" == "breeze" || -n "$explicit_button_style" || "$explicit_button_accent" -eq 1 || -n "$menu_mode" || -n "$lim_visibility" || -n "$hide_lim_maximized" || -n "$lim_hamburger" || -n "$lim_overflow_mode" || -n "$lim_overflow_icon" || -n "$lim_overflow_hover" || "$variant" == "cream" ]]; then
  if [[ ! -f "$kdec_rc" && -f "$PROJECT_ROOT/configs/kdecoration_unityambiancerc" ]]; then
    mkdir -p -- "$(dirname -- "$kdec_rc")"
    cp -a -- "$PROJECT_ROOT/configs/kdecoration_unityambiancerc" "$kdec_rc"
  fi
  if [[ -f "$kdec_rc" || -n "$explicit_button_style" || "$theme_base" == "breeze" ]]; then
    set_ini "$kdec_rc" Windeco UnityButtonStyle "$kdec_unity_style"
    info "Window button style: $resolved_button_style ($kdec_unity_style)"
  fi
  if [[ "$theme_base" == "breeze" ]]; then
    set_ini "$kdec_rc" Windeco TitleBarStyle TitleBarSystemColors
  elif [[ "$variant" == "cream" ]]; then
    set_ini "$kdec_rc" Windeco TitleBarStyle TitleBarLightCream
  else
    set_ini "$kdec_rc" Windeco TitleBarStyle TitleBarDarkGraphite
  fi
  if [[ "$explicit_button_accent" -eq 1 ]]; then
    set_ini "$kdec_rc" Windeco CloseButtonUsesAccent "$([[ "$no_button_accent" -eq 1 ]] && printf 'false' || printf 'true')"
    info "Close button accent: $([[ "$no_button_accent" -eq 1 ]] && printf 'neutral (no accent)' || printf 'accented')"
    # Also keep kwinrc + kdedefaults/kwinrc decoration library in sync when Unity Ambiance decoration is active.
    cur_kwin_lib="$(get_ini "$XDG_CONFIG_HOME/kwinrc" org.kde.kdecoration2 library 2>/dev/null || true)"
    if [[ "$cur_kwin_lib" == "org.ambiance.unity.decoration" || "$cur_kwin_lib" == "org.ambiance.unity.neutral.decoration" ]]; then
      sys_qt_plugins="$(detect_sys_qt_plugin_dir)"
      has_neutral_so=0
      if [[ -f "$STATE_DIR/qt6/plugins/org.kde.kdecoration3/org.ambiance.unity.neutral.decoration.so" ]] \
         || [[ -n "$sys_qt_plugins" && -f "$sys_qt_plugins/org.kde.kdecoration3/org.ambiance.unity.neutral.decoration.so" ]]; then
        has_neutral_so=1
      fi
      if [[ "$no_button_accent" -eq 1 && "$has_neutral_so" -eq 1 ]]; then
        set_ini "$XDG_CONFIG_HOME/kwinrc" org.kde.kdecoration2 library org.ambiance.unity.neutral.decoration
        set_ini "$XDG_CONFIG_HOME/kwinrc" org.kde.kdecoration2 theme "Unity Ambiance Neutral"
        set_ini "$XDG_CONFIG_HOME/kdedefaults/kwinrc" org.kde.kdecoration2 library org.ambiance.unity.neutral.decoration
        set_ini "$XDG_CONFIG_HOME/kdedefaults/kwinrc" org.kde.kdecoration2 theme "Unity Ambiance Neutral"
      else
        set_ini "$XDG_CONFIG_HOME/kwinrc" org.kde.kdecoration2 library org.ambiance.unity.decoration
        set_ini "$XDG_CONFIG_HOME/kwinrc" org.kde.kdecoration2 theme "Unity Ambiance"
        set_ini "$XDG_CONFIG_HOME/kdedefaults/kwinrc" org.kde.kdecoration2 library org.ambiance.unity.decoration
        set_ini "$XDG_CONFIG_HOME/kdedefaults/kwinrc" org.kde.kdecoration2 theme "Unity Ambiance"
      fi
    fi
  fi
  if [[ -n "$lim_hamburger" ]]; then
    set_ini "$kdec_rc" Windeco HamburgerMenu "$lim_hamburger"
  fi
  if [[ "$lim_overflow_mode" == "preserve-title" ]]; then
    set_ini "$kdec_rc" Windeco MenuOverflowMode OverflowReserveTitle
  elif [[ "$lim_overflow_mode" == "full" ]]; then
    set_ini "$kdec_rc" Windeco MenuOverflowMode OverflowFullWidth
  fi
  if [[ "$lim_overflow_icon" == "hamburger" ]]; then
    set_ini "$kdec_rc" Windeco OverflowButtonStyle OverflowHamburger
  elif [[ "$lim_overflow_icon" == "ellipsis" ]]; then
    set_ini "$kdec_rc" Windeco OverflowButtonStyle OverflowEllipsis
  fi
  if [[ -n "$lim_overflow_hover" ]]; then
    set_ini "$kdec_rc" Windeco OverflowHoverEnabled "$lim_overflow_hover"
  fi
  case "$menu_mode" in
    global|none)
      set_ini "$kdec_rc" Windeco HideApplicationMenu true
      ;;
    both|unity-lim|lim)
      set_ini "$kdec_rc" Windeco HideApplicationMenu false
      ;;
  esac
  case "$lim_visibility" in
    hover)
      set_ini "$kdec_rc" Windeco MenuAlwaysShow false
      set_ini "$kdec_rc" Windeco ShowCaptionOnHover false
      set_ini "$kdec_rc" Windeco MenuActiveWindowOnly false
      ;;
    always)
      set_ini "$kdec_rc" Windeco MenuAlwaysShow true
      set_ini "$kdec_rc" Windeco ShowCaptionOnHover false
      set_ini "$kdec_rc" Windeco MenuActiveWindowOnly false
      ;;
    always-caption-hover)
      set_ini "$kdec_rc" Windeco MenuAlwaysShow true
      set_ini "$kdec_rc" Windeco ShowCaptionOnHover true
      set_ini "$kdec_rc" Windeco MenuActiveWindowOnly false
      ;;
    active-only)
      set_ini "$kdec_rc" Windeco MenuAlwaysShow true
      set_ini "$kdec_rc" Windeco ShowCaptionOnHover false
      set_ini "$kdec_rc" Windeco MenuActiveWindowOnly true
      ;;
    active-hover)
      set_ini "$kdec_rc" Windeco MenuAlwaysShow false
      set_ini "$kdec_rc" Windeco ShowCaptionOnHover false
      set_ini "$kdec_rc" Windeco MenuActiveWindowOnly true
      ;;
  esac
  if [[ -n "$hide_lim_maximized" ]]; then
    set_ini "$kdec_rc" Windeco HideMenuWhenMaximized "$hide_lim_maximized"
  fi
fi

# Keep UBUNTU_MENUPROXY & GTK_MODULES toggle in existing session env scripts in sync on --configure.
if [[ -n "$menu_mode" ]]; then
  _env_sh="$XDG_CONFIG_HOME/plasma-workspace/env/unity-ambiance.sh"
  _env_d="$XDG_CONFIG_HOME/environment.d/90-unity-ambiance.conf"
  if [[ -f "$_env_sh" ]]; then
    "$PYTHON_BIN" - "$_env_sh" "$menu_mode" <<'PY'
import re, sys
from pathlib import Path
p = Path(sys.argv[1])
mode = sys.argv[2]
txt = p.read_text(encoding="utf-8")
if mode == "none":
    txt = re.sub(r"^_unity_ambiance_enable_gtk_appmenu=[01]$", "_unity_ambiance_enable_gtk_appmenu=0", txt, flags=re.M)
    txt = re.sub(r"^(export UBUNTU_MENUPROXY=1|unset UBUNTU_MENUPROXY)$", "unset UBUNTU_MENUPROXY", txt, flags=re.M)
else:
    txt = re.sub(r"^_unity_ambiance_enable_gtk_appmenu=[01]$", "_unity_ambiance_enable_gtk_appmenu=1", txt, flags=re.M)
    txt = re.sub(r"^(export UBUNTU_MENUPROXY=1|unset UBUNTU_MENUPROXY)$", "export UBUNTU_MENUPROXY=1", txt, flags=re.M)
p.write_text(txt, encoding="utf-8")
PY
  fi
  if [[ -f "$_env_d" ]]; then
    "$PYTHON_BIN" - "$_env_d" "$menu_mode" <<'PY'
import re, sys
from pathlib import Path
p = Path(sys.argv[1])
val = "0" if sys.argv[2] == "none" else "1"
txt = re.sub(r"^UBUNTU_MENUPROXY=[01]$", f"UBUNTU_MENUPROXY={val}", p.read_text(encoding="utf-8"), flags=re.M)
p.write_text(txt, encoding="utf-8")
PY
  fi
fi

# Detect active KWin window control side & Minimize/Maximize order so top-panel
# maximized buttons and GTK3/GTK4 CSD buttons stay 100% synchronized with KWin titlebars.
kwin_btn_first="windowMinimizeButton"
kwin_btn_second="windowMaximizeButton"
kwin_btn_side="left"
gtk_deco_layout="close,minimize,maximize:"
if [[ -f "$XDG_CONFIG_HOME/kwinrc" ]]; then
  kwin_left_btns="$("$PYTHON_BIN" "$PROJECT_ROOT/scripts/kde-config-merge.py" get "$XDG_CONFIG_HOME/kwinrc" org.kde.kdecoration2 ButtonsOnLeft 2>/dev/null || true)"
  kwin_right_btns="$("$PYTHON_BIN" "$PROJECT_ROOT/scripts/kde-config-merge.py" get "$XDG_CONFIG_HOME/kwinrc" org.kde.kdecoration2 ButtonsOnRight 2>/dev/null || true)"
  if [[ "$button_position" == "right" ]] || { [[ "$button_position" == "auto" ]] && [[ "$kwin_right_btns" == *[XIA]* && "$kwin_left_btns" != *[XIA]* ]]; }; then
    kwin_btn_side="right"
    gtk_deco_layout=":minimize,maximize,close"
  fi
  for _side in "$kwin_left_btns" "$kwin_right_btns"; do
    if [[ "$_side" == *I* && "$_side" == *A* ]]; then
      _pre_i="${_side%%I*}"
      _pre_a="${_side%%A*}"
      if (( ${#_pre_a} < ${#_pre_i} )); then
        kwin_btn_first="windowMaximizeButton"
        kwin_btn_second="windowMinimizeButton"
        if [[ "$kwin_btn_side" == "right" ]]; then
          gtk_deco_layout=":maximize,minimize,close"
        else
          gtk_deco_layout="close,maximize,minimize:"
        fi
      fi
      break
    fi
  done
elif [[ "$button_position" == "right" ]]; then
  kwin_btn_side="right"
  gtk_deco_layout=":minimize,maximize,close"
fi

if [[ -f "$XDG_CONFIG_HOME/plasma-org.kde.plasma.desktop-appletsrc" ]] \
   && { [[ "$menu_mode" == "both" || "$menu_mode" == "unity-lim" || "$menu_mode" == "global" || "$menu_mode" == "lim" || "$menu_mode" == "none" || -n "$global_menu_visibility" || -n "$dock_size" || -n "$explicit_button_position" ]] \
        || grep -qE 'plugin=(com\.github\.antroids\.application-title-bar|org\.kde\.plasma\.appmenu|org\.ambiance\.unity\.globalmenu|org\.kde\.plasma\.kickerdash|org\.ambiance\.unity\.workspaceswitcher)' "$XDG_CONFIG_HOME/plasma-org.kde.plasma.desktop-appletsrc" 2>/dev/null; }; then

  topbar_btn_mode="$([[ "$theme_base" == "breeze" || "$resolved_button_style" == "breeze" ]] && printf 'breeze' || printf 'aurorae')"
  topbar_dash_icon="$([[ "$theme_base" == "breeze" ]] && printf 'start-here-kde-plasma' || printf 'start-here')"
  if [[ "$theme_base" == "breeze" ]]; then
    ws_tile_style="5"
  elif [[ "$style_edition" == "classic" ]]; then
    ws_tile_style="0"
  else
    ws_tile_style="1"
  fi
  mkdir -p "$STATE_DIR"
  topbar_args=(
    configure
    --appletsrc "$XDG_CONFIG_HOME/plasma-org.kde.plasma.desktop-appletsrc"
    --state-file "$STATE_DIR/topbar-prev.json"
    --aurorae-theme "$aurorae_btn_theme"
    --buttons-theme "$topbar_btn_mode"
    --dash-icon "$topbar_dash_icon"
    --workspace-tile-style "$ws_tile_style"
    --button-position "${kwin_btn_side:-left}"
    --kwinrc "$XDG_CONFIG_HOME/kwinrc"
  )
  if [[ "$full_topbar_preset" -eq 1 ]]; then
    topbar_args+=(--full-preset)
  fi
  if [[ -n "$global_menu_visibility" ]]; then
    topbar_args+=(--global-menu-visibility "$global_menu_visibility")
  fi
  "$PYTHON_BIN" "$PROJECT_ROOT/scripts/configure-top-bar.py" "${topbar_args[@]}"
  if [[ "$topbar_btn_mode" == "breeze" ]]; then
    info "Synced top-panel applets: KDE Breeze buttons + horizontal Global Menu"
  elif [[ -n "$global_menu_visibility" ]]; then
    info "Synced top-panel applets: $aurorae_btn_theme SVG buttons + Unity Global Menu (visibility=$global_menu_visibility)"
  else
    info "Synced top-panel applets: $aurorae_btn_theme SVG buttons + horizontal Global Menu"
  fi
  # Live-sync running Plasma panel widgets so changes apply immediately without restarting plasmashell.
  qdbus_bin="$(detect_qdbus || true)"
  if ! is_sandbox && [[ -n "$qdbus_bin" ]]; then
    gm_vis_num=""
    case "$global_menu_visibility" in
      always) gm_vis_num="0" ;;
      maximized) gm_vis_num="1" ;;
      hover) gm_vis_num="2" ;;
      maximized-hover) gm_vis_num="3" ;;
    esac
    # Full Global Menu live matrix:
    # - both / unity-lim / global -> ensure org.ambiance.unity.globalmenu is on top panel with exact visibilityMode
    # - lim / none                -> remove Global Menu widget from top panel so stale menus never linger
    want_gm_action="keep"
    case "$menu_mode" in
      both|unity-lim|global) want_gm_action="ensure" ;;
      lim|none) want_gm_action="remove" ;;
      "")
        if [[ -n "$gm_vis_num" ]]; then
          want_gm_action="ensure"
        fi
        ;;
    esac
    live_js="panels().forEach(function(p){
      var widgets = p.widgets();
      var hasUnityGm = false;
      var oldAppMenuId = '';
      var titleBarId = '';"
    if [[ -n "$dock_size" && "$dock_size" =~ ^[0-9]+$ ]] && (( dock_size >= 40 && dock_size <= 64 )); then
      live_js="${live_js}
      if (p.location === 'left') { p.height = ${dock_size}; }"
    fi
    live_js="${live_js}
      widgets.forEach(function(w){
        if (w.type === 'org.ambiance.unity.globalmenu') {
          if ('${want_gm_action}' === 'remove') {
            w.remove();
            return;
          }
          hasUnityGm = true;
          w.currentConfigGroup = ['Appearance'];
          w.writeConfig('compactView', false);"
    if [[ -n "$gm_vis_num" ]]; then
      live_js="${live_js} w.writeConfig('visibilityMode', ${gm_vis_num});"
    fi
    live_js="${live_js}
        } else if (w.type === 'org.kde.plasma.kickerdash') {
          w.currentConfigGroup = ['General'];
          var curDashIcon = String(w.readConfig('icon', ''));
          if (curDashIcon !== 'view-app-grid-symbolic') {
            w.writeConfig('icon', '${topbar_dash_icon}');
          }
        } else if (w.type === 'org.ambiance.unity.workspaceswitcher') {
          w.currentConfigGroup = ['General'];
          w.writeConfig('tileStyle', ${ws_tile_style});
        } else if (w.type === 'com.github.antroids.application-title-bar') {
          titleBarId = String(w.id);
          w.currentConfigGroup = ['Appearance'];
          if ('${topbar_btn_mode}' === 'breeze') {
            w.writeConfig('widgetButtonsIconsTheme', 1);
            w.writeConfig('widgetButtonsAuroraeTheme', '');
          } else {
            w.writeConfig('widgetButtonsIconsTheme', 2);
            w.writeConfig('widgetButtonsAuroraeTheme', '${aurorae_btn_theme}');
          }
          var syncBtnList = function(raw) {
            var arr = String(raw || '').split(',').map(function(s){ return s.trim(); }).filter(function(s){ return s.length > 0; });
            var btnSet = {windowCloseButton: true, '${kwin_btn_first}': true, '${kwin_btn_second}': true};
            var nonBtns = [];
            var hasClose = arr.indexOf('windowCloseButton') >= 0;
            var hasFirst = arr.indexOf('${kwin_btn_first}') >= 0;
            var hasSecond = arr.indexOf('${kwin_btn_second}') >= 0;
            if (!hasClose && !hasFirst && !hasSecond) { return arr.join(','); }
            for (var bi = 0; bi < arr.length; bi++) {
              if (!btnSet[arr[bi]]) { nonBtns.push(arr[bi]); }
            }
            var orderedBtns = [];
            if ('${kwin_btn_side}' === 'right') {
              if (hasFirst) orderedBtns.push('${kwin_btn_first}');
              if (hasSecond) orderedBtns.push('${kwin_btn_second}');
              if (hasClose) orderedBtns.push('windowCloseButton');
              return nonBtns.concat(orderedBtns).join(',');
            }
            if (hasClose) orderedBtns.push('windowCloseButton');
            if (hasFirst) orderedBtns.push('${kwin_btn_first}');
            if (hasSecond) orderedBtns.push('${kwin_btn_second}');
            return orderedBtns.concat(nonBtns).join(',');
          };
          var curMax = String(w.readConfig('widgetElementsMaximized', ''));
          if (curMax.length > 0) {
            var fixedMax = syncBtnList(curMax);
            if (fixedMax !== curMax) { w.writeConfig('widgetElementsMaximized', fixedMax); }
          } else {
            w.writeConfig('overrideElementsMaximized', true);
            if ('${kwin_btn_side}' === 'right') {
              w.writeConfig('widgetElementsMaximized', 'windowTitle,${kwin_btn_first},${kwin_btn_second},windowCloseButton');
            } else {
              w.writeConfig('widgetElementsMaximized', 'windowCloseButton,${kwin_btn_first},${kwin_btn_second},windowTitle');
            }
          }
          var curNorm = String(w.readConfig('widgetElements', ''));
          if (curNorm.length > 0) {
            var fixedNorm = syncBtnList(curNorm);
            if (fixedNorm !== curNorm) { w.writeConfig('widgetElements', fixedNorm); }
          }
        } else if (w.type === 'org.kde.plasma.appmenu') {
          if ('${want_gm_action}' === 'remove') {
            w.remove();
            return;
          }
          oldAppMenuId = String(w.id);
        }
      });
      if ('${want_gm_action}' === 'ensure' && p.location === 'top' && !hasUnityGm) {
        widgets.forEach(function(w){
          if (w.type === 'org.kde.plasma.appmenu') { w.remove(); }
        });
        var gm = p.addWidget('org.ambiance.unity.globalmenu');
        if (gm) {
          gm.currentConfigGroup = ['Appearance'];
          gm.writeConfig('compactView', false);
          gm.writeConfig('visibilityMode', ${gm_vis_num:-0});
          p.currentConfigGroup = ['General'];
          var rawOrder = String(p.readConfig('AppletOrder', ''));
          if (rawOrder.length > 0) {
            var order = rawOrder.split(';').filter(function(x){ return x.length > 0 && x !== String(gm.id) && x !== oldAppMenuId; });
            var insertAt = 0;
            if (titleBarId.length > 0) {
              var ti = order.indexOf(titleBarId);
              if (ti >= 0) { insertAt = ti + 1; }
            } else {
              var anchorId = '';
              var firstSpacerId = '';
              p.widgets().forEach(function(pw){
                if (pw.type === 'org.ambiance.unity.workspaceswitcher' || pw.type === 'org.kde.plasma.pager' || pw.type === 'org.kde.plasma.kickerdash') {
                  anchorId = String(pw.id);
                } else if (!firstSpacerId && pw.type === 'org.kde.plasma.panelspacer') {
                  firstSpacerId = String(pw.id);
                }
              });
              if (anchorId.length > 0 && order.indexOf(anchorId) >= 0) {
                insertAt = order.indexOf(anchorId) + 1;
              } else if (firstSpacerId.length > 0 && order.indexOf(firstSpacerId) >= 0) {
                insertAt = order.indexOf(firstSpacerId);
              }
            }
            order.splice(insertAt, 0, String(gm.id));
            p.writeConfig('AppletOrder', order.join(';'));
          }
        }
      }
    });"
    timeout 6 "$qdbus_bin" org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript "$live_js" >/dev/null 2>&1 || true
  fi
fi

# 7. GTK3 & GTK4/libadwaita visual harmonisation (always stays in sync with Light/Dark).
gtk_preset_dir="$STATE_DIR/gtk/$gtk_preset_name"
if [[ "$no_gtk" -eq 0 && -d "$gtk_preset_dir" ]]; then
  gtk_args=(
    configure
    --config-dir "$XDG_CONFIG_HOME"
    --state-dir "$STATE_DIR"
    --variant "$variant"
    --preset-dir "$gtk_preset_dir"
    --keep-x11-appmenu
  )
  [[ -n "$chosen_icons" ]] && gtk_args+=(--icon-theme "$chosen_icons")
  [[ -n "$chosen_cursor" ]] && gtk_args+=(--cursor-theme "$chosen_cursor")
  [[ "$theme_base" == "breeze" ]] && gtk_args+=(--gtk-theme Breeze)
  [[ -n "$menu_mode" ]] && gtk_args+=(--menu-mode "$menu_mode")
  [[ -n "$menu_density" ]] && gtk_args+=(--menu-density "$menu_density")
  [[ -n "${gtk_deco_layout:-}" ]] && gtk_args+=(--decoration-layout "$gtk_deco_layout")
  if [[ "$font_mode" == "keep" ]]; then
    gtk_args+=(--keep-font)
  elif [[ -n "$gtk_font_arg" ]]; then
    gtk_args+=(--font "$gtk_font_arg")
  fi
  [[ "$no_button_accent" -eq 1 ]] && gtk_args+=(--neutral-buttons)
  "$PYTHON_BIN" "$PROJECT_ROOT/scripts/gtk-lim.py" "${gtk_args[@]}" >/dev/null
  info "GTK3 & GTK4/libadwaita harmonised ($variant$([[ "$no_button_accent" -eq 1 ]] && printf ', neutral buttons' || true))"
fi

# 8. Optional Firefox & Chromium-family browser titlebar/CSD integration.
if [[ "$firefox_mode" != "keep" || "$chromium_mode" != "keep" ]]; then
  "$PYTHON_BIN" "$PROJECT_ROOT/scripts/configure-browsers.py" \
    --firefox "$firefox_mode" \
    --chromium "$chromium_mode"
fi

mkdir -p "$STATE_DIR"
state_btn_pos="${kwin_btn_side:-$button_position}"
if [[ "$state_btn_pos" == "auto" ]]; then
  _r_cur="$(get_ini "$XDG_CONFIG_HOME/kwinrc" org.kde.kdecoration2 ButtonsOnRight 2>/dev/null || true)"
  _l_cur="$(get_ini "$XDG_CONFIG_HOME/kwinrc" org.kde.kdecoration2 ButtonsOnLeft 2>/dev/null || true)"
  if [[ "$_r_cur" == *[XIA]* && "$_l_cur" != *[XIA]* ]]; then
    state_btn_pos="right"
  else
    state_btn_pos="left"
  fi
fi
"$PYTHON_BIN" - "$STATE_DIR/theme-state.json" "$theme_base" "$variant" "$style_edition" "$resolved_button_style" "$state_btn_pos" <<'PY'
import json, sys
from pathlib import Path
Path(sys.argv[1]).write_text(
    json.dumps({
        "themeBase": sys.argv[2],
        "variant": sys.argv[3],
        "style": sys.argv[4],
        "buttonStyle": sys.argv[5],
        "buttonPosition": sys.argv[6],
    }, indent=2) + "\n",
    encoding="utf-8",
)
PY

if [[ -f "$STATE_DIR/tray-icons-state.json" && -f "$PROJECT_ROOT/scripts/configure-tray-icons.py" ]]; then
  _tray_refresh_args="$("$PYTHON_BIN" - "$STATE_DIR/tray-icons-state.json" "$accent_rgb" "$theme_base" <<'PY'
import json, sys
from pathlib import Path
try:
    st = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
except Exception:
    sys.exit(0)
if not st.get("enabled"):
    sys.exit(0)
mode = st.get("mode") or "padding"
pad = st.get("paddingPx", 3)
rgb = sys.argv[2].strip()
base = sys.argv[3].strip()
accent_hex = st.get("accent") or ("#3DAEE9" if base == "breeze" else "#DD4814")
if rgb:
    parts = [p.strip() for p in rgb.split(",")]
    if len(parts) == 3 and all(p.isdigit() for p in parts):
        accent_hex = "#{:02X}{:02X}{:02X}".format(*(max(0, min(255, int(p))) for p in parts))
print(f"{mode} {pad} {accent_hex}")
PY
)"
  if [[ -n "$_tray_refresh_args" ]]; then
    read -r _tr_mode _tr_pad _tr_acc <<<"$_tray_refresh_args"
    "$PYTHON_BIN" "$PROJECT_ROOT/scripts/configure-tray-icons.py" enable \
      --mode "$_tr_mode" --padding "$_tr_pad" --accent "$_tr_acc" \
      --data-home "$XDG_DATA_HOME" --cache-home "${XDG_CACHE_HOME:-$HOME/.cache}" >/dev/null 2>&1 || true
  fi
fi

# Live-reload KDE AppMenu registrar & KWin decoration when LIM/button settings changed.
_qdbus_live="$(detect_qdbus || true)"
if ! is_sandbox && [[ -n "$_qdbus_live" ]]; then
  if [[ -n "$menu_mode" && "$menu_mode" != "none" ]]; then
    timeout 3 "$_qdbus_live" org.kde.kded6 /kded loadModule appmenu >/dev/null 2>&1 || true
  fi
  if [[ -n "$explicit_button_position" || -n "$explicit_button_style" || "$explicit_button_accent" -eq 1 || -n "$menu_mode" || -n "$lim_visibility" || -n "$hide_lim_maximized" || -n "$lim_hamburger" || -n "$lim_overflow_mode" || -n "$lim_overflow_icon" || -n "$lim_overflow_hover" || "$theme_base" == "breeze" || "$variant" == "cream" ]]; then
    _cur_lib_live="$(get_ini "$XDG_CONFIG_HOME/kwinrc" org.kde.kdecoration2 library 2>/dev/null || true)"
    _skip_kwin_reconf=0
    if [[ "$_cur_lib_live" == "org.ambiance.unity.decoration" || "$_cur_lib_live" == "org.ambiance.unity.neutral.decoration" ]]; then
      _sys_qt_live="$(detect_sys_qt_plugin_dir)"
      if [[ -z "$_sys_qt_live" || ! -f "$_sys_qt_live/org.kde.kdecoration3/$_cur_lib_live.so" ]]; then
        if command -v getcap >/dev/null 2>&1 && command -v kwin_wayland >/dev/null 2>&1 && getcap "$(command -v kwin_wayland)" 2>/dev/null | grep -q 'cap_sys_nice'; then
          _skip_kwin_reconf=1
        fi
      fi
    fi
    if [[ "$_skip_kwin_reconf" -eq 0 ]]; then
      timeout 5 "$_qdbus_live" org.kde.KWin /KWin reconfigure >/dev/null 2>&1 || true
    fi
  fi
fi

info "Plasma Style selected: $plasma_style (base=$theme_base, edition=$style_edition)"
log "Applied Unity desktop theme ($variant, base=$theme_base, style=$style_edition). Panel layout and KWin decoration were NOT changed."
if [[ -n "$backup_dir" ]]; then
  info "Rollback: scripts/restore.sh $backup_dir"
fi
