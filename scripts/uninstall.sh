#!/usr/bin/env bash
# Remove only files installed by scripts/install.sh using its install manifest.
# Pre-existing user files that were replaced are restored from the backup.
# Never removes the legacy UnityAmbiance theme, backups, or unrelated data.
# SPDX-License-Identifier: MIT
set -euo pipefail
# shellcheck source=lib.sh
_self="${BASH_SOURCE[0]}"; while [[ -L "$_self" ]]; do _d="$(cd -- "$(dirname -- "$_self")" && pwd)"; _self="$(readlink -- "$_self")"; [[ "$_self" != /* ]] && _self="$_d/$_self"; done
source "$(cd -- "$(dirname -- "$_self")" && pwd)/lib.sh"; unset _self _d

usage() {
  cat <<'EOF'
Usage: uninstall.sh [--dry-run]

Removes the packages installed by install.sh:
  - colour schemes, Plasma Styles, Kvantum themes, Global Themes,
    layout templates, Aurorae button themes, icon wrappers, GTK presets,
    and wallpaper packages belonging to this project
  - the project state directory (~/.local/share/unity-ambiance)
If a managed destination existed before installation, its backup copy is
restored instead of being deleted.

Does not remove kde-backups/, does not touch the legacy
~/.local/share/plasma/desktoptheme/UnityAmbiance, and does not touch system
directories. KDE/GTK configuration keys pointing at the removed theme are
restored to their pre-install values where available.
EOF
}

dry_run=0
for arg in "$@"; do
  case "$arg" in
    --dry-run) dry_run=1 ;;
    -h|--help) usage; exit 0 ;;
    *) die "Unknown option: $arg" ;;
  esac
done

[[ -f "$INSTALL_MANIFEST" ]] || die "Install manifest not found: $INSTALL_MANIFEST (nothing installed by this project?)"

log "Reading install manifest: $INSTALL_MANIFEST"
"$PYTHON_BIN" - "$INSTALL_MANIFEST" "$dry_run" <<'PY'
import json, shutil, sys
from pathlib import Path
manifest_path = Path(sys.argv[1])
dry_run = sys.argv[2] == "1"
manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
for t in manifest.get("targets", []):
    path = Path(t["path"])
    if t.get("preexisting") and t.get("backupDir") and t.get("backupPath"):
        src = Path(t["backupDir"]) / t["backupPath"]
        if src.exists() or src.is_symlink():
            if dry_run:
                print(f"[dry-run] restore pre-existing {path} from {src}")
                continue
            if path.exists() or path.is_symlink():
                if path.is_dir() and not path.is_symlink():
                    shutil.rmtree(path)
                else:
                    path.unlink()
            path.parent.mkdir(parents=True, exist_ok=True)
            if src.is_dir() and not src.is_symlink():
                shutil.copytree(src, path, symlinks=True)
            else:
                shutil.copy2(src, path, follow_symlinks=False)
            print(f"restored pre-existing {path}")
            continue
    if path.exists() or path.is_symlink():
        if dry_run:
            print(f"[dry-run] remove {path}")
            continue
        if path.is_dir() and not path.is_symlink():
            shutil.rmtree(path)
        else:
            path.unlink()
        print(f"removed {path}")
PY

# Restore individual config keys to pre-install values when they still point at
# the theme being removed. Config files themselves are never deleted.
pre_backup="$(set +o pipefail; "$PYTHON_BIN" - "$INSTALL_MANIFEST" <<'PY'
import json, sys
print(json.load(open(sys.argv[1], encoding="utf-8")).get("preInstallBackup", ""))
PY
)"

restore_key_if_ours() {
  local current_file="$1" backup_file="$2" section="$3" key="$4"; shift 4
  local current old allowed
  [[ -f "$current_file" ]] || return 0
  current="$(get_ini "$current_file" "$section" "$key" 2>/dev/null || true)"
  local ours=0
  for allowed in "$@"; do
    if [[ "$current" == "$allowed" ]]; then ours=1; break; fi
  done
  [[ "$ours" -eq 1 ]] || return 0
  if [[ "$dry_run" -eq 1 ]]; then
    info "[dry-run] would restore config $section/$key in $current_file"
    return 0
  fi
  old=""
  if [[ -f "$backup_file" ]]; then
    old="$(get_ini "$backup_file" "$section" "$key" 2>/dev/null || true)"
  fi
  if [[ -n "$old" ]]; then
    set_ini "$current_file" "$section" "$key" "$old"
    info "Restored $section/$key=$old in $current_file"
  else
    "$PYTHON_BIN" "$PROJECT_ROOT/scripts/kde-config-merge.py" unset "$current_file" "$section" "$key"
    info "Removed $section/$key from $current_file (it was absent before install)"
  fi
}

restore_key_if_changed() {
  local current_file="$1" backup_file="$2" section="$3" key="$4"
  [[ -f "$current_file" ]] || return 0
  local cur_v old_v=""
  cur_v="$(get_ini "$current_file" "$section" "$key" 2>/dev/null || true)"
  [[ -n "$backup_file" && -f "$backup_file" ]] && old_v="$(get_ini "$backup_file" "$section" "$key" 2>/dev/null || true)"
  if [[ "$cur_v" != "$old_v" ]]; then
    if [[ "$dry_run" -eq 1 ]]; then
      info "[dry-run] would restore $section/$key in $current_file"
    elif [[ -n "$old_v" ]]; then
      set_ini "$current_file" "$section" "$key" "$old_v"
    else
      "$PYTHON_BIN" "$PROJECT_ROOT/scripts/kde-config-merge.py" unset "$current_file" "$section" "$key"
    fi
  fi
}

if [[ -n "$pre_backup" && -d "$pre_backup" ]]; then
  cfg_backup_for() {
    "$PYTHON_BIN" - "$pre_backup/manifest.json" "$1" <<'PY'
import json, sys
m = json.load(open(sys.argv[1], encoding="utf-8"))
for e in m.get("entries", []):
    if e["path"] == sys.argv[2] and e.get("existed") and e.get("backup_path"):
        print(str(__import__("pathlib").Path(sys.argv[1]).parent / e["backup_path"]))
        break
PY
  }
  b_kde="$(cfg_backup_for "$XDG_CONFIG_HOME/kdeglobals")"
  b_plasmarc="$(cfg_backup_for "$XDG_CONFIG_HOME/plasmarc")"
  b_kv="$(cfg_backup_for "$XDG_CONFIG_HOME/Kvantum/kvantum.kvconfig")"
  b_ksplash="$(cfg_backup_for "$XDG_CONFIG_HOME/ksplashrc")"
  b_kcminput="$(cfg_backup_for "$XDG_CONFIG_HOME/kcminputrc")"
  b_kwinrc="$(cfg_backup_for "$XDG_CONFIG_HOME/kwinrc")"
  b_klaunch="$(cfg_backup_for "$XDG_CONFIG_HOME/klaunchrc")"
  b_gtk3="$(cfg_backup_for "$XDG_CONFIG_HOME/gtk-3.0/settings.ini")"
  b_gtk4="$(cfg_backup_for "$XDG_CONFIG_HOME/gtk-4.0/settings.ini")"
  b_def_kde="$(cfg_backup_for "$XDG_CONFIG_HOME/kdedefaults/kdeglobals")"
  b_def_plasma="$(cfg_backup_for "$XDG_CONFIG_HOME/kdedefaults/plasmarc")"
  b_def_kcminput="$(cfg_backup_for "$XDG_CONFIG_HOME/kdedefaults/kcminputrc")"
  b_def_ksplash="$(cfg_backup_for "$XDG_CONFIG_HOME/kdedefaults/ksplashrc")"
  b_def_kwin="$(cfg_backup_for "$XDG_CONFIG_HOME/kdedefaults/kwinrc")"
  b_def_pkg="$(cfg_backup_for "$XDG_CONFIG_HOME/kdedefaults/package")"

  was_breeze=0
  if [[ -f "$STATE_DIR/theme-state.json" ]]; then
    was_breeze="$("$PYTHON_BIN" - "$STATE_DIR/theme-state.json" <<'PY'
import json, sys
try:
    d = json.loads(open(sys.argv[1], encoding="utf-8").read())
    print(1 if d.get("themeBase") == "breeze" else 0)
except Exception:
    print(0)
PY
)"
  fi

  if [[ "$was_breeze" -eq 1 ]]; then
    restore_key_if_ours "$XDG_CONFIG_HOME/kdeglobals" "$b_kde" General ColorScheme UnityAmbiance UnityAmbiance-Dark UnityAmbiance-Cream BreezeDark BreezeLight BreezeClassic
    restore_key_if_ours "$XDG_CONFIG_HOME/kdeglobals" "$b_kde" KDE LookAndFeelPackage org.ambiance.unity.desktop org.ambiance.unitydark.desktop org.ambiance.unityclassic.desktop org.ambiance.unityclassicdark.desktop org.kde.breeze.desktop org.kde.breezedark.desktop org.kde.breezetwilight.desktop
    restore_key_if_ours "$XDG_CONFIG_HOME/kdeglobals" "$b_kde" KDE widgetStyle kvantum kvantum-dark Breeze
    restore_key_if_ours "$XDG_CONFIG_HOME/kdeglobals" "$b_kde" Icons Theme UnityAmbiance UnityAmbiance-Dark Yaru Yaru-dark breeze breeze-dark
    restore_key_if_ours "$XDG_CONFIG_HOME/plasmarc" "$b_plasmarc" Theme name UnityAmbiance6 UnityAmbiance6-Dark UnityAmbiance6-Classic UnityAmbiance6-Classic-Dark UnityAmbiance breeze-light breeze-dark default
    restore_key_if_ours "$XDG_CONFIG_HOME/plasmarc" "$b_plasmarc" Wallpaper Image UnityAmbiance UnityAmbiance-Dark Next
    restore_key_if_ours "$XDG_CONFIG_HOME/kcminputrc" "$b_kcminput" Mouse cursorTheme Yaru breeze_cursors
    restore_key_if_ours "$XDG_CONFIG_HOME/Kvantum/kvantum.kvconfig" "$b_kv" General theme UnityAmbiance UnityAmbiance-Dark UnityAmbiance-ClassicLight UnityAmbiance-Cream
    restore_key_if_ours "$XDG_CONFIG_HOME/ksplashrc" "$b_ksplash" KSplash Theme org.ambiance.unity.desktop org.ambiance.unitydark.desktop org.ambiance.unityclassic.desktop org.ambiance.unityclassicdark.desktop org.kde.breeze.desktop org.kde.breezedark.desktop org.kde.breezetwilight.desktop
  else
    restore_key_if_ours "$XDG_CONFIG_HOME/kdeglobals" "$b_kde" General ColorScheme UnityAmbiance UnityAmbiance-Dark UnityAmbiance-Cream
    restore_key_if_ours "$XDG_CONFIG_HOME/kdeglobals" "$b_kde" KDE LookAndFeelPackage org.ambiance.unity.desktop org.ambiance.unitydark.desktop org.ambiance.unityclassic.desktop org.ambiance.unityclassicdark.desktop
    restore_key_if_ours "$XDG_CONFIG_HOME/kdeglobals" "$b_kde" KDE widgetStyle kvantum kvantum-dark
    restore_key_if_ours "$XDG_CONFIG_HOME/kdeglobals" "$b_kde" Icons Theme UnityAmbiance UnityAmbiance-Dark Yaru Yaru-dark
    restore_key_if_ours "$XDG_CONFIG_HOME/plasmarc" "$b_plasmarc" Theme name UnityAmbiance6 UnityAmbiance6-Dark UnityAmbiance6-Classic UnityAmbiance6-Classic-Dark UnityAmbiance
    restore_key_if_ours "$XDG_CONFIG_HOME/plasmarc" "$b_plasmarc" Wallpaper Image UnityAmbiance UnityAmbiance-Dark
    restore_key_if_ours "$XDG_CONFIG_HOME/kcminputrc" "$b_kcminput" Mouse cursorTheme Yaru
    restore_key_if_ours "$XDG_CONFIG_HOME/Kvantum/kvantum.kvconfig" "$b_kv" General theme UnityAmbiance UnityAmbiance-Dark UnityAmbiance-ClassicLight UnityAmbiance-Cream
    restore_key_if_ours "$XDG_CONFIG_HOME/ksplashrc" "$b_ksplash" KSplash Theme org.ambiance.unity.desktop org.ambiance.unitydark.desktop org.ambiance.unityclassic.desktop org.ambiance.unityclassicdark.desktop
  fi

  # Restore AccentColor and Ubuntu/Noto font keys if modified during apply.
  restore_key_if_changed "$XDG_CONFIG_HOME/kdeglobals" "$b_kde" General AccentColor
  restore_key_if_changed "$XDG_CONFIG_HOME/kdedefaults/kdeglobals" "$b_def_kde" General AccentColor
  for _fkey in font fixed smallestReadableFont toolBarFont menuFont activeFont taskbarFont; do
    restore_key_if_changed "$XDG_CONFIG_HOME/kdeglobals" "$b_kde" General "$_fkey"
    restore_key_if_changed "$XDG_CONFIG_HOME/kdedefaults/kdeglobals" "$b_def_kde" General "$_fkey"
  done
  restore_key_if_changed "$XDG_CONFIG_HOME/kdeglobals" "$b_kde" WM activeFont
  restore_key_if_changed "$XDG_CONFIG_HOME/kdedefaults/kdeglobals" "$b_def_kde" WM activeFont

  # Restore optional launch/window animation overrides.
  restore_key_if_changed "$XDG_CONFIG_HOME/klaunchrc" "$b_klaunch" FeedbackStyle BusyCursor
  restore_key_if_changed "$XDG_CONFIG_HOME/klaunchrc" "$b_klaunch" BusyCursorSettings Bouncing
  restore_key_if_changed "$XDG_CONFIG_HOME/klaunchrc" "$b_klaunch" BusyCursorSettings Blinking
  restore_key_if_changed "$XDG_CONFIG_HOME/kwinrc" "$b_kwinrc" Plugins scaleEnabled
  restore_key_if_changed "$XDG_CONFIG_HOME/kwinrc" "$b_kwinrc" Plugins glideEnabled

  # Phase 3 LIM keys (only restored when they still point at our plugin).
  restore_key_if_ours "$XDG_CONFIG_HOME/kwinrc" "$b_kwinrc" org.kde.kdecoration2 library org.ambiance.unity.decoration org.ambiance.unity.neutral.decoration org.ambiance.unity.flat.decoration
  restore_key_if_ours "$XDG_CONFIG_HOME/kwinrc" "$b_kwinrc" org.kde.kdecoration2 theme "Unity Ambiance" "Unity Ambiance Neutral" "Unity Ambiance Flat"
  restore_key_if_ours "$XDG_CONFIG_HOME/kwinrc" "$b_kwinrc" org.kde.kdecoration2 ButtonsOnLeft XIAN XIA ""
  restore_key_if_ours "$XDG_CONFIG_HOME/kwinrc" "$b_kwinrc" org.kde.kdecoration2 ButtonsOnRight "" IAX
  restore_key_if_ours "$XDG_CONFIG_HOME/kwinrc" "$b_kwinrc" Windows BorderlessMaximizedWindows true false
  restore_key_if_ours "$XDG_CONFIG_HOME/kwinrc" "$b_kwinrc" Windows Placement Centered

  # Sync kdedefaults rollback so System Settings Global Theme stays clean after uninstall.
  if [[ "$was_breeze" -eq 1 ]]; then
    restore_key_if_ours "$XDG_CONFIG_HOME/kdedefaults/kdeglobals" "$b_def_kde" General ColorScheme UnityAmbiance UnityAmbiance-Dark UnityAmbiance-Cream BreezeDark BreezeLight BreezeClassic
    restore_key_if_ours "$XDG_CONFIG_HOME/kdedefaults/kdeglobals" "$b_def_kde" KDE widgetStyle kvantum kvantum-dark Breeze
    restore_key_if_ours "$XDG_CONFIG_HOME/kdedefaults/kdeglobals" "$b_def_kde" Icons Theme UnityAmbiance UnityAmbiance-Dark Yaru Yaru-dark breeze breeze-dark
    restore_key_if_ours "$XDG_CONFIG_HOME/kdedefaults/plasmarc" "$b_def_plasma" Theme name UnityAmbiance6 UnityAmbiance6-Dark UnityAmbiance6-Classic UnityAmbiance6-Classic-Dark UnityAmbiance breeze-light breeze-dark default
    restore_key_if_ours "$XDG_CONFIG_HOME/kdedefaults/kcminputrc" "$b_def_kcminput" Mouse cursorTheme Yaru breeze_cursors
    restore_key_if_ours "$XDG_CONFIG_HOME/kdedefaults/ksplashrc" "$b_def_ksplash" KSplash Theme org.ambiance.unity.desktop org.ambiance.unitydark.desktop org.ambiance.unityclassic.desktop org.ambiance.unityclassicdark.desktop org.kde.breeze.desktop org.kde.breezedark.desktop org.kde.breezetwilight.desktop
  else
    restore_key_if_ours "$XDG_CONFIG_HOME/kdedefaults/kdeglobals" "$b_def_kde" General ColorScheme UnityAmbiance UnityAmbiance-Dark UnityAmbiance-Cream
    restore_key_if_ours "$XDG_CONFIG_HOME/kdedefaults/kdeglobals" "$b_def_kde" KDE widgetStyle kvantum kvantum-dark
    restore_key_if_ours "$XDG_CONFIG_HOME/kdedefaults/kdeglobals" "$b_def_kde" Icons Theme UnityAmbiance UnityAmbiance-Dark Yaru Yaru-dark
    restore_key_if_ours "$XDG_CONFIG_HOME/kdedefaults/plasmarc" "$b_def_plasma" Theme name UnityAmbiance6 UnityAmbiance6-Dark UnityAmbiance6-Classic UnityAmbiance6-Classic-Dark UnityAmbiance
    restore_key_if_ours "$XDG_CONFIG_HOME/kdedefaults/kcminputrc" "$b_def_kcminput" Mouse cursorTheme Yaru
    restore_key_if_ours "$XDG_CONFIG_HOME/kdedefaults/ksplashrc" "$b_def_ksplash" KSplash Theme org.ambiance.unity.desktop org.ambiance.unitydark.desktop org.ambiance.unityclassic.desktop org.ambiance.unityclassicdark.desktop
  fi
  restore_key_if_ours "$XDG_CONFIG_HOME/kdedefaults/kwinrc" "$b_def_kwin" org.kde.kdecoration2 library org.ambiance.unity.decoration org.ambiance.unity.neutral.decoration org.ambiance.unity.flat.decoration
  restore_key_if_ours "$XDG_CONFIG_HOME/kdedefaults/kwinrc" "$b_def_kwin" org.kde.kdecoration2 theme "Unity Ambiance" "Unity Ambiance Neutral" "Unity Ambiance Flat"

  if [[ "$dry_run" -eq 0 && -f "$XDG_CONFIG_HOME/kdedefaults/package" ]]; then
    cur_pkg="$(tr -d '[:space:]' < "$XDG_CONFIG_HOME/kdedefaults/package" 2>/dev/null || true)"
    case "$cur_pkg" in
      org.ambiance.unity.desktop|org.ambiance.unitydark.desktop|org.ambiance.unityclassic.desktop|org.ambiance.unityclassicdark.desktop|org.kde.breeze.desktop|org.kde.breezedark.desktop|org.kde.breezetwilight.desktop)
        if [[ "$cur_pkg" == org.ambiance.* || "$was_breeze" -eq 1 ]]; then
          if [[ -n "$b_def_pkg" && -f "$b_def_pkg" ]]; then
            cp -a -- "$b_def_pkg" "$XDG_CONFIG_HOME/kdedefaults/package"
          else
            rm -f -- "$XDG_CONFIG_HOME/kdedefaults/package"
          fi
        fi
        ;;
    esac
  fi

  if [[ "$dry_run" -eq 1 ]]; then
    info "[dry-run] would remove managed GTK CSS import/keys in $XDG_CONFIG_HOME/gtk-{3.0,4.0}"
  else
    "$PYTHON_BIN" "$PROJECT_ROOT/scripts/gtk-lim.py" unconfigure \
      --config-dir "$XDG_CONFIG_HOME" \
      --state-dir "$STATE_DIR" \
      --backup-gtk3 "$b_gtk3" --backup-gtk4 "$b_gtk4" || warn "GTK cleanup reported an error"
  fi
fi

for _hum_theme in Humanity Humanity-Dark Yaru Yaru-dark; do
  _hum_dir="$XDG_DATA_HOME/icons/$_hum_theme"
  if [[ -f "$_hum_dir/.unity-ambiance-managed" ]] \
     || { [[ -f "$_hum_dir/index.theme" ]] && grep -qF "Unity Ambiance user-local fallback shim" "$_hum_dir/index.theme" 2>/dev/null; }; then
    if [[ "$dry_run" -eq 1 ]]; then
      info "[dry-run] would remove user-local managed icon theme: $_hum_dir"
    else
      rm -rf -- "$_hum_dir"
      info "Removed user-local managed icon theme: $_hum_dir"
    fi
  fi
done

if [[ -f "$STATE_DIR/topbar-prev.json" ]]; then
  if [[ "$dry_run" -eq 1 ]]; then
    info "[dry-run] would restore top-panel applet configuration from $STATE_DIR/topbar-prev.json"
  else
    "$PYTHON_BIN" "$PROJECT_ROOT/scripts/configure-top-bar.py" unconfigure \
      --appletsrc "$XDG_CONFIG_HOME/plasma-org.kde.plasma.desktop-appletsrc" \
      --state-file "$STATE_DIR/topbar-prev.json" || warn "Top-bar applet rollback reported an error"
  fi
fi

if [[ -f "$STATE_DIR/workspaces-prev.json" ]]; then
  if [[ "$dry_run" -eq 1 ]]; then
    info "[dry-run] would restore KWin virtual desktop settings from $STATE_DIR/workspaces-prev.json"
  else
    "$PROJECT_ROOT/scripts/configure-workspaces.sh" --disable --no-backup || warn "Workspace rollback reported an error"
  fi
fi

if [[ -f "$STATE_DIR/browser-state.json" ]]; then
  if [[ "$dry_run" -eq 1 ]]; then
    info "[dry-run] would restore browser titlebar overrides from $STATE_DIR/browser-state.json"
  else
    "$PYTHON_BIN" "$PROJECT_ROOT/scripts/configure-browsers.py" --restore-all || warn "Browser rollback reported an error"
  fi
fi

if [[ -f "$STATE_DIR/tray-icons-state.json" ]]; then
  if [[ "$dry_run" -eq 1 ]]; then
    info "[dry-run] would remove optional monochrome tray icon overrides from $STATE_DIR/tray-icons-state.json"
  else
    "$PYTHON_BIN" "$PROJECT_ROOT/scripts/configure-tray-icons.py" disable \
      --data-home "$XDG_DATA_HOME" \
      --cache-home "${XDG_CACHE_HOME:-$HOME/.cache}" || warn "Monochrome tray icon cleanup reported an error"
  fi
fi

if [[ -f "$STATE_DIR/localsend-purpose-state.json" ]]; then
  if [[ "$dry_run" -eq 1 ]]; then
    info "[dry-run] would remove optional LocalSend KDE Purpose tweak from $STATE_DIR/localsend-purpose-state.json"
  else
    "$PYTHON_BIN" "$PROJECT_ROOT/scripts/configure-localsend.py" disable \
      --home "$HOME" \
      --data-home "$XDG_DATA_HOME" || warn "LocalSend Purpose cleanup reported an error"
  fi
fi

if [[ "$dry_run" -eq 0 ]]; then
  _cfg_alias="$XDG_DATA_HOME/applications/chrome-127.0.0.1__unity-ambiance-configurator-Default.desktop"
  if [[ -f "$_cfg_alias" ]]; then
    rm -f -- "$_cfg_alias"
    info "Removed configurator Chromium Wayland desktop alias: $_cfg_alias"
  fi
  _cfg_icon="$XDG_DATA_HOME/icons/hicolor/scalable/apps/unity-ambiance-configurator.svg"
  if [[ -f "$_cfg_icon" ]]; then
    rm -f -- "$_cfg_icon"
    info "Removed configurator app icon: $_cfg_icon"
  fi
  if [[ -f "$XDG_CONFIG_HOME/kdecoration_unityambiancerc" ]]; then
    rm -f -- "$XDG_CONFIG_HOME/kdecoration_unityambiancerc"
    info "Removed decoration config: $XDG_CONFIG_HOME/kdecoration_unityambiancerc"
  fi
  if [[ -d "$STATE_DIR" ]]; then
    rm -rf -- "$STATE_DIR"
    info "Removed project state directory: $STATE_DIR"
  fi
  qdbus_bin="$(detect_qdbus || true)"
  if [[ -n "$qdbus_bin" ]] && ! is_sandbox; then
    timeout 5 "$qdbus_bin" org.kde.KWin /KWin reconfigure >/dev/null 2>&1 || true
  fi
  _sys_qt="$(detect_sys_qt_plugin_dir)"
  if [[ -n "$_sys_qt" ]] && [[ -f "$_sys_qt/org.kde.kdecoration3/org.ambiance.unity.decoration.so" || -f "$_sys_qt/org.kde.kdecoration3/org.ambiance.unity.neutral.decoration.so" || -f "$_sys_qt/org.kde.kdecoration3/org.ambiance.unity.flat.decoration.so" ]]; then
    warn "System Qt6 LIM plugin files are still installed in $_sys_qt/org.kde.kdecoration3/."
    info "Run './setup.sh --uninstall-system-lim' (or './setup.sh --uninstall') to remove them cleanly."
  fi
  log "Uninstall complete. Backups in $BACKUP_ROOT were preserved. Re-login to reload desktop configuration."
else
  log "Dry run complete; no files were removed."
fi
