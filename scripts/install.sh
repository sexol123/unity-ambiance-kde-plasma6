#!/usr/bin/env bash
# Install Unity Ambiance for KDE Plasma 6 into the current user's directories.
# Never uses sudo and never touches system-wide files or the legacy UnityAmbiance theme.
# SPDX-License-Identifier: MIT
set -euo pipefail
# shellcheck source=lib.sh
source "$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)/lib.sh"

usage() {
  cat <<'EOF'
Usage: install.sh [options]

Installs (user-local only):
  - colour schemes UnityAmbiance and UnityAmbiance-Dark
  - Plasma 6 Styles UnityAmbiance6 and UnityAmbiance6-Dark
  - Kvantum themes UnityAmbiance and UnityAmbiance-Dark
  - Global Themes org.ambiance.unity.desktop and org.ambiance.unitydark.desktop
  - layout templates org.ambiance.unity.classic and org.ambiance.modern
  - wallpaper packages UnityAmbiance and UnityAmbiance-Dark

Options:
  --apply light|dark       Apply colours, Plasma style, Kvantum, icons/cursor,
                           splash and wallpaper after installation.
                           Does NOT change panel layout or KWin decoration.
  --layout NAME            Explicitly apply a panel layout via Plasma Shell:
                           unity-classic or ambiance-modern (alias classic/modern).
                           This replaces current panels and applets after a backup.
  --lim                    Explicit Phase 3 activation: build (if needed) and install
                           the user-local Unity Ambiance Decoration plugin/KCM
                           (via scripts/build-decoration.sh), write the Plasma env
                           script for Qt plugin discovery, select the decoration
                           in kwinrc, resolve the GTK3 AppMenu module conflict and
                           activate the optional GTK CSS preset. Requires a
                           re-login/Plasma restart to load the plugin. Never
                           modifies system directories or the system Material
                           decoration.
  --rebuild-decoration     Force rebuilding the decoration plugin before --lim.
  --no-build-decoration    With --lim, fail instead of auto-building if staging is missing.
  --unity-maximized        With --layout unity-classic, integrate a maximized-window
                           titlebar buttons plasmoid (store.kde.org/p/2135509 or
                           2151931) when installed and set BorderlessMaximizedWindows.
  --skip-validation        Skip running scripts/validate.sh --quick first.
  -h, --help               Show this help.
  --version                Show version.

Backups are written to kde-backups/YYYY-MM-DD_HH-MM-SS/ with manifest.json.
Rollback: scripts/restore.sh [backup-dir]
EOF
}

apply_variant=""
layout_name=""
skip_validation=0
lim=0
rebuild_decoration=0
no_build_decoration=0
unity_maximized=0
while [[ $# -gt 0 ]]; do
  case "$1" in
    --apply)
      [[ $# -ge 2 && "$2" != -* ]] || die "--apply requires light or dark"
      apply_variant="$2"; shift 2 ;;
    --apply=*)
      apply_variant="${1#*=}"; shift ;;
    --layout)
      [[ $# -ge 2 && "$2" != -* ]] || die "--layout requires unity-classic or ambiance-modern"
      layout_name="$2"; shift 2 ;;
    --layout=*)
      layout_name="${1#*=}"; shift ;;
    --skip-validation) skip_validation=1; shift ;;
    --lim) lim=1; shift ;;
    --rebuild-decoration) rebuild_decoration=1; shift ;;
    --no-build-decoration) no_build_decoration=1; shift ;;
    --unity-maximized) unity_maximized=1; shift ;;
    -h|--help) usage; exit 0 ;;
    --version) printf '%s\n' "$VERSION"; exit 0 ;;
    *) die "Unknown argument: $1 (use --help)" ;;
  esac
done

if [[ -n "$apply_variant" && "$apply_variant" != "light" && "$apply_variant" != "dark" ]]; then
  die "--apply must be 'light' or 'dark'"
fi
case "$layout_name" in
  "") ;;
  classic|unity-classic) layout_name="unity-classic" ;;
  modern|ambiance-modern) layout_name="ambiance-modern" ;;
  *) die "--layout must be 'unity-classic' (or classic) or 'ambiance-modern' (or modern)" ;;
esac

need_cmd python3
need_cmd cp
need_cmd rm
need_cmd date

required_paths=(
  "$PROJECT_ROOT/colors/UnityAmbiance.colors"
  "$PROJECT_ROOT/colors/UnityAmbiance-Dark.colors"
  "$PROJECT_ROOT/plasma/UnityAmbiance6/metadata.json"
  "$PROJECT_ROOT/plasma/UnityAmbiance6-Dark/metadata.json"
  "$PROJECT_ROOT/kvantum/UnityAmbiance/UnityAmbiance.kvconfig"
  "$PROJECT_ROOT/kvantum/UnityAmbiance-Dark/UnityAmbiance-Dark.kvconfig"
  "$PROJECT_ROOT/look-and-feel/org.ambiance.unity.desktop/metadata.json"
  "$PROJECT_ROOT/look-and-feel/org.ambiance.unitydark.desktop/metadata.json"
  "$PROJECT_ROOT/layouts/unity-classic/contents/layout.js"
  "$PROJECT_ROOT/layouts/ambiance-modern/contents/layout.js"
  "$PROJECT_ROOT/wallpapers/UnityAmbiance/metadata.json"
  "$PROJECT_ROOT/wallpapers/UnityAmbiance-Dark/metadata.json"
  "$PROJECT_ROOT/icons/UnityAmbiance/index.theme"
  "$PROJECT_ROOT/icons/UnityAmbiance-Dark/index.theme"
)
for p in "${required_paths[@]}"; do
  [[ -e "$p" ]] || die "Project file missing: $p (run scripts/build.sh)"
done

decoration_stage="${UNITY_AMBIANCE_DECORATION_STAGE:-$PROJECT_ROOT/window-decoration/stage}"
decoration_plugin_src="$decoration_stage/lib/plugins/org.kde.kdecoration3/org.ambiance.unity.decoration.so"
decoration_kcm_src="$decoration_stage/lib/plugins/org.kde.kdecoration3.kcm/unityambiancedecoration_kcm.so"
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
      die "Failed to build decoration. On Debian/Kubuntu/Fedora/Arch install Qt6/KF6/KDecoration3 dev packages or run ./setup.sh --install-deps."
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
  case "$current_scheme" in
    UnityAmbiance) lim_variant="light" ;;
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
# De-duplicate while preserving order.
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

log "Installing Plasma 6 Styles"
install_one "$PROJECT_ROOT/plasma/UnityAmbiance6" "$XDG_DATA_HOME/plasma/desktoptheme/UnityAmbiance6" dir
install_one "$PROJECT_ROOT/plasma/UnityAmbiance6-Dark" "$XDG_DATA_HOME/plasma/desktoptheme/UnityAmbiance6-Dark" dir

log "Installing Kvantum themes"
install_one "$PROJECT_ROOT/kvantum/UnityAmbiance" "$XDG_CONFIG_HOME/Kvantum/UnityAmbiance" dir
install_one "$PROJECT_ROOT/kvantum/UnityAmbiance-Dark" "$XDG_CONFIG_HOME/Kvantum/UnityAmbiance-Dark" dir

log "Installing Global Themes"
install_one "$PROJECT_ROOT/look-and-feel/org.ambiance.unity.desktop" "$XDG_DATA_HOME/plasma/look-and-feel/org.ambiance.unity.desktop" dir
install_one "$PROJECT_ROOT/look-and-feel/org.ambiance.unitydark.desktop" "$XDG_DATA_HOME/plasma/look-and-feel/org.ambiance.unitydark.desktop" dir

log "Installing layout templates"
install_one "$PROJECT_ROOT/layouts/unity-classic" "$XDG_DATA_HOME/plasma/layout-templates/org.ambiance.unity.classic" dir
install_one "$PROJECT_ROOT/layouts/ambiance-modern" "$XDG_DATA_HOME/plasma/layout-templates/org.ambiance.modern" dir

log "Installing wallpaper packages"
install_one "$PROJECT_ROOT/wallpapers/UnityAmbiance" "$XDG_DATA_HOME/wallpapers/UnityAmbiance" dir
install_one "$PROJECT_ROOT/wallpapers/UnityAmbiance-Dark" "$XDG_DATA_HOME/wallpapers/UnityAmbiance-Dark" dir

log "Installing FollowsColorScheme icon wrapper themes"
install_one "$PROJECT_ROOT/icons/UnityAmbiance" "$XDG_DATA_HOME/icons/UnityAmbiance" dir
install_one "$PROJECT_ROOT/icons/UnityAmbiance-Dark" "$XDG_DATA_HOME/icons/UnityAmbiance-Dark" dir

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
    "$XDG_DATA_HOME/plasma/look-and-feel/org.ambiance.unitydark.desktop/contents/defaults"; do
    if [[ -f "$_lnf_def" ]]; then
      set_ini "$_lnf_def" "kwinrc][org.kde.kdecoration2" library "$_cur_deco_lib"
      set_ini "$_lnf_def" "kwinrc][org.kde.kdecoration2" theme "$_cur_deco_theme"
    fi
  done
fi

if [[ "$lim" -eq 1 ]]; then
  log "Installing Phase 3 LIM decoration assets (user-local)"
  install_one "$decoration_plugin_src" "$STATE_DIR/qt6/plugins/org.kde.kdecoration3/org.ambiance.unity.decoration.so" file
  install_one "$decoration_kcm_src" "$STATE_DIR/qt6/plugins/org.kde.kdecoration3.kcm/unityambiancedecoration_kcm.so" file
  install_one "$decoration_tiling_src" "$XDG_DATA_HOME/kwin/scripts/unity-ambiance-tiling" dir
  install_one "$decoration_desktop_src" "$XDG_DATA_HOME/applications/unityambiancedecoration_kcm.desktop" file
  install_one "$decoration_metainfo_src" "$XDG_DATA_HOME/metainfo/unityambiancedecoration_kcm.json" file
  if [[ -d "$decoration_stage/share/locale" ]]; then
    while IFS= read -r -d '' mo; do
      rel="${mo#"$decoration_stage/share/locale/"}"
      install_one "$mo" "$XDG_DATA_HOME/locale/$rel" file
    done < <(find "$decoration_stage/share/locale" -type f -name 'unityambiancedecoration.mo' -print0)
  fi

  log "Installing optional GTK CSS presets"
  install_one "$PROJECT_ROOT/gtk/themes/UnityAmbiance" "$STATE_DIR/gtk/UnityAmbiance" dir
  install_one "$PROJECT_ROOT/gtk/themes/UnityAmbiance-Dark" "$STATE_DIR/gtk/UnityAmbiance-Dark" dir

  # Project-owned decoration settings: install defaults only when absent so
  # user customisation is preserved on reinstall.
  if [[ ! -e "$XDG_CONFIG_HOME/kdecoration_unityambiancerc" ]]; then
    install_one "$PROJECT_ROOT/configs/kdecoration_unityambiancerc" "$XDG_CONFIG_HOME/kdecoration_unityambiancerc" file
  elif [[ "$(get_ini "$XDG_CONFIG_HOME/kdecoration_unityambiancerc" Windeco ShadowSize 2>/dev/null || true)" == "ShadowSmall" ]]; then
    set_ini "$XDG_CONFIG_HOME/kdecoration_unityambiancerc" Windeco ShadowSize "ShadowLarge"
    set_ini "$XDG_CONFIG_HOME/kdecoration_unityambiancerc" Windeco ShadowColor "0,0,0"
    set_ini "$XDG_CONFIG_HOME/kdecoration_unityambiancerc" Windeco ShadowStrength "255"
    set_ini "$XDG_CONFIG_HOME/kdecoration_unityambiancerc" Windeco OutlineActive "true"
  fi

  log "Writing user-local Plasma environment and decoration selection"
  env_tmp="$(mktemp)"
  cat >"$env_tmp" <<EOF
# Managed by Unity Ambiance for KDE Plasma 6 (--lim).
# Sourced by the Plasma session before KWin/Plasma start. Removed by uninstall/restore.
unity_ambiance_qt_plugins='$STATE_DIR/qt6/plugins'
case ":\${QT_PLUGIN_PATH:-}:" in
  *":\${unity_ambiance_qt_plugins}:"*) ;;
  *) export QT_PLUGIN_PATH="\${unity_ambiance_qt_plugins}\${QT_PLUGIN_PATH:+:\$QT_PLUGIN_PATH}" ;;
esac
unset unity_ambiance_qt_plugins

# Prefer the Wayland GTK3 AppMenu module when installed; drop conflicting X11 module names.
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
if [ -n "\$_unity_ambiance_gtk_modules" ]; then
  export GTK_MODULES="\$_unity_ambiance_gtk_modules"
else
  unset GTK_MODULES
fi
export UBUNTU_MENUPROXY=1
unset _unity_ambiance_gtk_modules _unity_ambiance_gtk_has_wayland _unity_ambiance_has_wayland_mod _unity_ambiance_so _unity_ambiance_old_ifs _unity_ambiance_mod
EOF
  chmod 0755 "$env_tmp"
  install_one "$env_tmp" "$XDG_CONFIG_HOME/plasma-workspace/env/unity-ambiance.sh" file
  rm -f -- "$env_tmp"

  envd_tmp="$(mktemp)"
  cat >"$envd_tmp" <<EOF
# Managed by Unity Ambiance for KDE Plasma 6 (--lim).
QT_PLUGIN_PATH=$STATE_DIR/qt6/plugins:\${QT_PLUGIN_PATH}
UBUNTU_MENUPROXY=1
EOF
  install_one "$envd_tmp" "$XDG_CONFIG_HOME/environment.d/90-unity-ambiance.conf" file
  rm -f -- "$envd_tmp"

  set_ini "$XDG_CONFIG_HOME/kwinrc" org.kde.kdecoration2 library "org.ambiance.unity.decoration"
  set_ini "$XDG_CONFIG_HOME/kwinrc" org.kde.kdecoration2 theme "Unity Ambiance"
  set_ini "$XDG_CONFIG_HOME/kwinrc" org.kde.kdecoration2 ButtonsOnLeft "XIAN"
  set_ini "$XDG_CONFIG_HOME/kwinrc" org.kde.kdecoration2 ButtonsOnRight ""
  mkdir -p "$XDG_CONFIG_HOME/kdedefaults"
  set_ini "$XDG_CONFIG_HOME/kdedefaults/kwinrc" org.kde.kdecoration2 library "org.ambiance.unity.decoration"
  set_ini "$XDG_CONFIG_HOME/kdedefaults/kwinrc" org.kde.kdecoration2 theme "Unity Ambiance"

  "$PYTHON_BIN" "$PROJECT_ROOT/scripts/gtk-lim.py" configure \
    --config-dir "$XDG_CONFIG_HOME" \
    --variant "$lim_variant" \
    --preset-dir "$STATE_DIR/gtk/$([[ "$lim_variant" == "dark" ]] && printf UnityAmbiance-Dark || printf UnityAmbiance)"
fi

mkdir -p "$STATE_DIR"
"$PYTHON_BIN" - "$entries_tsv" "$INSTALL_MANIFEST" "$pre_backup" "$PROJECT_ROOT" "$VERSION" <<'PY'
import datetime, json, sys
from pathlib import Path
tsv, manifest_path, pre_backup, project_root, version = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], sys.argv[4], sys.argv[5]
backup_manifest = json.loads((Path(pre_backup) / "manifest.json").read_text(encoding="utf-8"))
backup_by_path = {e["path"]: e for e in backup_manifest.get("entries", [])}
targets = []
for line in tsv.read_text(encoding="utf-8").splitlines():
    dst, kind, src, preexisting = line.split("\t", 3)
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
manifest = {
    "schemaVersion": 1,
    "project": "unity-ambiance-plasma6",
    "version": version,
    "installedAt": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "home": str(Path.home()),
    "preInstallBackup": pre_backup,
    "targets": targets,
}
manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
PY
log "Installed packages to user directories (no system-wide files were modified)."

if [[ -n "$apply_variant" ]]; then
  log "Applying Unity Ambiance ($apply_variant)"
  "$PROJECT_ROOT/scripts/apply-theme.sh" "$apply_variant"
fi

if [[ -n "$layout_name" ]]; then
  log "Applying explicit layout: $layout_name"
  layout_args=("$layout_name")
  if [[ "$unity_maximized" -eq 1 ]]; then
    layout_args+=("--unity-maximized")
  fi
  "$PROJECT_ROOT/scripts/apply-layout.sh" "${layout_args[@]}"
fi

log "Done. Pre-install backup: $pre_backup"
info "Restore with: scripts/restore.sh $pre_backup"
if [[ -z "$apply_variant" ]]; then
  info "Packages are installed but not applied. Use: scripts/install.sh --apply light|dark (or select in System Settings)."
fi
if [[ -z "$layout_name" ]]; then
  info "Panel layout was not changed. Use --layout unity-classic|ambiance-modern only when you want to replace panels."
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
    warn "Skipped KWin reconfigure so kwinrc keeps org.ambiance.unity.decoration."
    info "Run './setup.sh --lim' (or install the two built .so files into ${sys_qt_plugins:-/usr/lib/x86_64-linux-gnu/qt6/plugins}/org.kde.kdecoration3{,.kcm}/) so KWin Wayland loads the Unity Ambiance decoration."
  else
    if command -v qdbus6 >/dev/null 2>&1 && ! is_sandbox; then
      timeout 5 qdbus6 org.kde.KWin /KWin reconfigure >/dev/null 2>&1 || true
    fi
    info "LIM decoration/GTK activation applied. Re-login (or restart Plasma) if GTK/env settings need reloading."
  fi
  if find /usr/lib /usr/lib64 /usr/local/lib /usr/local/lib64 -name 'libappmenu-gtk-module-wayland.so' -print -quit 2>/dev/null | grep -q .; then
    info "GTK3 AppMenu: appmenu-gtk-module-wayland enabled; conflicting X11 gtk-modules entry removed from gtk-3.0/settings.ini."
  else
    info "GTK3 AppMenu: libappmenu-gtk-module-wayland.so not installed (Qt/KDE LIM works natively; install appmenu-gtk-module-wayland or pass --build-gtk-appmenu to setup.sh for GTK3 Wayland LIM)."
  fi
fi
