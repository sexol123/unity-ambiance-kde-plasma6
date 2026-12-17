#!/usr/bin/env bash
# Apply Unity Ambiance Light or Dark colours and visuals WITHOUT touching the
# Plasma panel layout or the KWin window decoration.
# SPDX-License-Identifier: MIT
set -euo pipefail
# shellcheck source=lib.sh
source "$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)/lib.sh"

usage() {
  cat <<'EOF'
Usage: apply-theme.sh light|dark [--no-backup]

Installs nothing. Applies an already-installed variant:
  - KDE colour scheme (UnityAmbiance / UnityAmbiance-Dark)
  - Plasma Style (UnityAmbiance6 / UnityAmbiance6-Dark)
  - Kvantum theme and widget style (if the Qt6 Kvantum plugin is available)
  - Ubuntu UI font keys (falling back to Noto Sans when Ubuntu is unavailable)
  - Yaru icon theme (when installed) and Yaru cursor theme
  - splash theme and Look-and-Feel package marker
  - original wallpaper, when a running Plasma session accepts it

It never calls plasma-apply-lookandfeel, never edits panel applets and never
changes KWin decoration settings.
EOF
}

variant=""
no_backup=0
for arg in "$@"; do
  case "$arg" in
    light|dark) variant="$arg" ;;
    --no-backup) no_backup=1 ;;
    -h|--help) usage; exit 0 ;;
    *) die "Unknown argument for apply-theme.sh: $arg" ;;
  esac
done
[[ -n "$variant" ]] || { usage >&2; exit 2; }

case "$variant" in
  light)
    scheme="UnityAmbiance"
    plasma_style="UnityAmbiance6"
    kvantum_theme="UnityAmbiance"
    widget_style="kvantum"
    lfe_id="org.ambiance.unity.desktop"
    wallpaper_id="UnityAmbiance"
    icons="UnityAmbiance"
    fallback_icons="Yaru"
    ;;
  dark)
    scheme="UnityAmbiance-Dark"
    plasma_style="UnityAmbiance6-Dark"
    kvantum_theme="UnityAmbiance"
    widget_style="kvantum-dark"
    lfe_id="org.ambiance.unitydark.desktop"
    wallpaper_id="UnityAmbiance-Dark"
    icons="UnityAmbiance-Dark"
    fallback_icons="Yaru-dark"
    ;;
esac

scheme_file="$XDG_DATA_HOME/color-schemes/$scheme.colors"
[[ -f "$scheme_file" ]] || die "Colour scheme not installed: $scheme_file (run install.sh first)"
[[ -d "$XDG_DATA_HOME/plasma/desktoptheme/$plasma_style" ]] || die "Plasma style not installed: $plasma_style"
[[ -d "$XDG_CONFIG_HOME/Kvantum/$kvantum_theme" ]] || die "Kvantum theme not installed: $kvantum_theme"

if [[ "$no_backup" -eq 0 ]]; then
  mapfile -t cfg_paths < <(config_paths_for_apply)
  backup_dir="$(create_backup "apply-$variant" "${cfg_paths[@]}")"
  log "Backed up configuration to $backup_dir"
else
  backup_dir=""
fi

# 1. Colour scheme: prefer the Plasma helper; fall back to merging the scheme
#    directly into kdeglobals so the operation also works without a session bus.
mkdir -p "$(dirname -- "$XDG_CONFIG_HOME/kdeglobals")"
merged=0
if command -v plasma-apply-colorscheme >/dev/null 2>&1; then
  if timeout 10 plasma-apply-colorscheme "$scheme" >/dev/null 2>&1; then
    info "Applied colour scheme via plasma-apply-colorscheme: $scheme"
  else
    warn "plasma-apply-colorscheme did not complete; merging $scheme into kdeglobals"
    "$PYTHON_BIN" "$PROJECT_ROOT/scripts/kde-config-merge.py" merge "$XDG_CONFIG_HOME/kdeglobals" "$scheme_file"
    merged=1
  fi
else
  "$PYTHON_BIN" "$PROJECT_ROOT/scripts/kde-config-merge.py" merge "$XDG_CONFIG_HOME/kdeglobals" "$scheme_file"
  merged=1
fi
if [[ "$merged" -eq 1 ]]; then
  set_ini "$XDG_CONFIG_HOME/kdeglobals" General ColorScheme "$scheme"
fi
set_ini "$XDG_CONFIG_HOME/kdeglobals" General ColorScheme "$scheme"

# 2. Plasma Style (clear stale SVG/color caches for our theme IDs before applying).
XDG_CACHE_HOME="${XDG_CACHE_HOME:-$HOME/.cache}"
rm -f -- "$XDG_CACHE_HOME/plasma_theme_${plasma_style}.kcache" "$XDG_CACHE_HOME/plasma-svgelements-${plasma_style}"* "$XDG_CACHE_HOME/icon-cache.kcache" 2>/dev/null || true
set_ini "$XDG_CONFIG_HOME/plasmarc" Theme name "$plasma_style"
if command -v plasma-apply-desktoptheme >/dev/null 2>&1; then
  if ! timeout 10 plasma-apply-desktoptheme "$plasma_style" >/dev/null 2>&1; then
    warn "plasma-apply-desktoptheme did not complete; plasmarc already updated (restart plasmashell or re-login to reload)"
  fi
fi

# 3. Kvantum (UnityAmbiance bundles both Light and UnityAmbianceDark so Qt6
#    widgetStyle=kvantum vs widgetStyle=kvantum-dark switches via System Settings).
set_ini "$XDG_CONFIG_HOME/Kvantum/kvantum.kvconfig" General theme "$kvantum_theme"
has_kvantum_plugin=0
if find /usr/lib /usr/lib64 /usr/local/lib /usr/local/lib64 -path '*qt6*styles/libkvantum.so' -print -quit 2>/dev/null | grep -q .; then
  has_kvantum_plugin=1
  set_ini "$XDG_CONFIG_HOME/kdeglobals" KDE widgetStyle "$widget_style"
  info "Kvantum theme selected: $kvantum_theme (widgetStyle=$widget_style)"
else
  warn "Qt6 Kvantum style plugin (libkvantum.so) not found; leaving widgetStyle unchanged"
fi

# 3b. Typography: Ubuntu first (Unity 7 Ambiance default), Noto Sans fallback.
if command -v fc-match >/dev/null 2>&1 && fc-match -f '%{family}' Ubuntu 2>/dev/null | grep -q 'Ubuntu'; then
  font_family="Ubuntu"
else
  font_family="Noto Sans"
  warn "Ubuntu font not detected; using Noto Sans fallback for KDE font keys"
fi
mkdir -p "$XDG_CONFIG_HOME/kdedefaults"
while IFS=$'\t' read -r font_key font_value; do
  [[ -z "$font_key" ]] && continue
  set_ini "$XDG_CONFIG_HOME/kdeglobals" General "$font_key" "$font_value"
  set_ini "$XDG_CONFIG_HOME/kdedefaults/kdeglobals" General "$font_key" "$font_value"
done < <("$PYTHON_BIN" - "$PROJECT_ROOT/design/tokens/typography.json" "$font_family" <<'PY'
import json, sys
tokens = json.load(open(sys.argv[1], encoding="utf-8"))
family = sys.argv[2]
for key in ("font", "fixed", "smallestReadableFont", "toolBarFont", "menuFont", "activeFont", "taskbarFont"):
    value = tokens["kdeKeys"][key]
    if family == "Noto Sans":
        value = value.replace("Ubuntu Mono", "Noto Sans Mono").replace("Ubuntu", "Noto Sans")
    print(f"{key}\t{value}")
PY
)
info "KDE font family: $font_family"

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
  info "Icon theme: $chosen_icons"
else
  warn "Icon theme '$icons' is not installed; keeping the current icon theme"
fi
if [[ -f "/usr/share/icons/Yaru/cursor.theme" || -f "/usr/share/icons/Yaru/index.theme" || -d "$XDG_DATA_HOME/icons/Yaru/cursors" ]]; then
  set_ini "$XDG_CONFIG_HOME/kcminputrc" Mouse cursorTheme Yaru
  set_ini "$XDG_CONFIG_HOME/kdedefaults/kcminputrc" Mouse cursorTheme Yaru
  if command -v plasma-apply-cursortheme >/dev/null 2>&1; then
    timeout 10 plasma-apply-cursortheme Yaru >/dev/null 2>&1 || warn "plasma-apply-cursortheme did not complete; kcminputrc already updated"
  fi
else
  warn "Cursor theme 'Yaru' not found; keeping the current cursor theme"
fi

# 5. Splash, Look-and-Feel marker, kdedefaults sync and wallpaper.
set_ini "$XDG_CONFIG_HOME/ksplashrc" KSplash Theme "$lfe_id"
set_ini "$XDG_CONFIG_HOME/kdedefaults/ksplashrc" KSplash Theme "$lfe_id"
set_ini "$XDG_CONFIG_HOME/kdeglobals" KDE LookAndFeelPackage "$lfe_id"
set_ini "$XDG_CONFIG_HOME/kdedefaults/kdeglobals" General ColorScheme "$scheme"
set_ini "$XDG_CONFIG_HOME/kdedefaults/plasmarc" Theme name "$plasma_style"
printf '%s\n' "$lfe_id" > "$XDG_CONFIG_HOME/kdedefaults/package"

if [[ -d "$XDG_DATA_HOME/wallpapers/$wallpaper_id" ]]; then
  if command -v plasma-apply-wallpaperimage >/dev/null 2>&1; then
    if ! timeout 12 plasma-apply-wallpaperimage "$XDG_DATA_HOME/wallpapers/$wallpaper_id" >/dev/null 2>&1; then
      warn "plasma-apply-wallpaperimage did not complete (no running Plasma session?); wallpaper package is installed but not confirmed applied"
    else
      info "Wallpaper applied: $wallpaper_id"
    fi
  fi
fi
set_ini "$XDG_CONFIG_HOME/plasmarc" Wallpaper Image "$wallpaper_id"

# Re-assert the Qt style at the end: some Plasma helpers refresh kdeglobals and
# otherwise restore Breeze/widget defaults after we selected Kvantum. Remove a
# stray legacy [General] widgetStyle override that would shadow the [KDE] key.
if [[ -f "$XDG_CONFIG_HOME/Kvantum/kvantum.kvconfig" && "$has_kvantum_plugin" -eq 1 ]]; then
  "$PYTHON_BIN" "$PROJECT_ROOT/scripts/kde-config-merge.py" unset "$XDG_CONFIG_HOME/kdeglobals" General widgetStyle 2>/dev/null || true
  set_ini "$XDG_CONFIG_HOME/kdeglobals" KDE widgetStyle "$widget_style"
  set_ini "$XDG_CONFIG_HOME/kdedefaults/kdeglobals" KDE widgetStyle "$widget_style"
fi

log "Applied Unity Ambiance ($variant). Panel layout and KWin decoration were NOT changed."
if [[ -n "$backup_dir" ]]; then
  info "Rollback: scripts/restore.sh $backup_dir"
fi
