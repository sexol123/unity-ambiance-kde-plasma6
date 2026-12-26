#!/usr/bin/env bash
# Shared helpers for Unity Ambiance for KDE Plasma 6 installer scripts.
# SPDX-License-Identifier: MIT
# shellcheck shell=bash

_lib_src="${BASH_SOURCE[0]}"
while [[ -L "$_lib_src" ]]; do
  _lib_dir="$(cd -- "$(dirname -- "$_lib_src")" && pwd)"
  _lib_src="$(readlink -- "$_lib_src")"
  [[ "$_lib_src" != /* ]] && _lib_src="$_lib_dir/$_lib_src"
done
PROJECT_ROOT="$(cd -- "$(dirname -- "$_lib_src")/.." && pwd)"
unset _lib_src _lib_dir
PYTHON_BIN="${PYTHON_BIN:-python3}"

: "${HOME:?HOME must be set}"
XDG_CONFIG_HOME="${XDG_CONFIG_HOME:-$HOME/.config}"
XDG_DATA_HOME="${XDG_DATA_HOME:-$HOME/.local/share}"
XDG_CACHE_HOME="${XDG_CACHE_HOME:-$HOME/.cache}"
XDG_STATE_HOME="${XDG_STATE_HOME:-$HOME/.local/state}"
if [[ -n "${UNITY_AMBIANCE_BACKUP_ROOT:-}" ]]; then
  BACKUP_ROOT="$UNITY_AMBIANCE_BACKUP_ROOT"
elif [[ -n "${UNITY_AMBIANCE_BACKUP_DIR:-}" ]]; then
  BACKUP_ROOT="$UNITY_AMBIANCE_BACKUP_DIR"
elif [[ ( -d "$PROJECT_ROOT/kde-backups" && -w "$PROJECT_ROOT/kde-backups" ) || ( ! -e "$PROJECT_ROOT/kde-backups" && -w "$PROJECT_ROOT" ) ]]; then
  BACKUP_ROOT="$PROJECT_ROOT/kde-backups"
else
  BACKUP_ROOT="$XDG_STATE_HOME/unity-ambiance/backups"
fi
STATE_DIR="$XDG_DATA_HOME/unity-ambiance"
INSTALL_MANIFEST="$STATE_DIR/install-manifest.json"

sh_single_quote() {
  local s="$1"
  printf "'%s'" "${s//\'/\'\\\'\'}"
}

default_decoration_stage_dir() {
  if [[ -n "${UNITY_AMBIANCE_DECORATION_STAGE:-}" ]]; then
    printf '%s\n' "$UNITY_AMBIANCE_DECORATION_STAGE"
  elif [[ -f "$PROJECT_ROOT/window-decoration/stage/lib/plugins/org.kde.kdecoration3/org.ambiance.unity.decoration.so" || ( -d "$PROJECT_ROOT/window-decoration" && -w "$PROJECT_ROOT/window-decoration" ) ]]; then
    printf '%s\n' "$PROJECT_ROOT/window-decoration/stage"
  else
    printf '%s\n' "$XDG_CACHE_HOME/unity-ambiance/stage"
  fi
}

if [[ -r "$PROJECT_ROOT/VERSION" ]]; then
  VERSION="$(tr -d '[:space:]' < "$PROJECT_ROOT/VERSION")"
else
  VERSION="1.5.2"
fi

log() { printf '==> %s\n' "$*" >&2; }
info() { printf '    %s\n' "$*" >&2; }
warn() { printf 'WARNING: %s\n' "$*" >&2; }
die() { printf 'ERROR: %s\n' "$*" >&2; exit 1; }

need_cmd() {
  command -v "$1" >/dev/null 2>&1 || die "Required command not found: $1"
}

python_cmd() {
  "$PYTHON_BIN" "$@"
}

is_sandbox() {
  [[ -n "${UNITY_AMBIANCE_SANDBOX:-}" ]] && return 0
  return 1
}

# Safe search across existing system library directories without failing under
# `set -o pipefail` when one directory does not exist or has unreadable subdirs.
find_in_lib_dirs() {
  local dirs=() d found=""
  for d in /usr/lib /usr/lib64 /usr/local/lib /usr/local/lib64; do
    [[ -d "$d" ]] && dirs+=("$d")
  done
  [[ ${#dirs[@]} -gt 0 ]] || return 1
  found="$(find "${dirs[@]}" "$@" -print -quit 2>/dev/null || true)"
  [[ -n "$found" ]]
}

# Paths that are managed (installed) by this project. Never includes the legacy
# ~/.local/share/plasma/desktoptheme/UnityAmbiance directory.
managed_target_paths() {
  cat <<EOF
$XDG_DATA_HOME/color-schemes/UnityAmbiance.colors
$XDG_DATA_HOME/color-schemes/UnityAmbiance-Dark.colors
$XDG_DATA_HOME/color-schemes/UnityAmbiance-Cream.colors
$XDG_DATA_HOME/plasma/desktoptheme/UnityAmbiance6
$XDG_DATA_HOME/plasma/desktoptheme/UnityAmbiance6-Dark
$XDG_DATA_HOME/plasma/desktoptheme/UnityAmbiance6-Classic
$XDG_DATA_HOME/plasma/desktoptheme/UnityAmbiance6-Classic-Dark
$XDG_DATA_HOME/plasma/look-and-feel/org.ambiance.unity.desktop
$XDG_DATA_HOME/plasma/look-and-feel/org.ambiance.unitydark.desktop
$XDG_DATA_HOME/plasma/look-and-feel/org.ambiance.unityclassic.desktop
$XDG_DATA_HOME/plasma/look-and-feel/org.ambiance.unityclassicdark.desktop
$XDG_DATA_HOME/plasma/plasmoids/org.ambiance.unity.workspaceswitcher
$XDG_DATA_HOME/plasma/plasmoids/org.ambiance.unity.globalmenu
$XDG_DATA_HOME/plasma/plasmoids/org.ambiance.unity.session
$XDG_DATA_HOME/plasma/layout-templates/org.ambiance.unity.classic
$XDG_DATA_HOME/plasma/layout-templates/org.ambiance.modern
$XDG_CONFIG_HOME/Kvantum/UnityAmbiance
$XDG_CONFIG_HOME/Kvantum/UnityAmbiance-Dark
$XDG_CONFIG_HOME/Kvantum/UnityAmbiance-ClassicLight
$XDG_CONFIG_HOME/Kvantum/UnityAmbiance-Cream
$XDG_DATA_HOME/wallpapers/UnityAmbiance
$XDG_DATA_HOME/wallpapers/UnityAmbiance-Dark
$XDG_DATA_HOME/icons/UnityAmbiance
$XDG_DATA_HOME/icons/UnityAmbiance-Dark
$XDG_DATA_HOME/aurorae/themes/UnityAmbiance
$XDG_DATA_HOME/aurorae/themes/UnityAmbiance-Modern
$XDG_DATA_HOME/aurorae/themes/UnityAmbiance-Neutral
$XDG_DATA_HOME/aurorae/themes/UnityAmbiance-Modern-Neutral
$STATE_DIR/gtk/UnityAmbiance
$STATE_DIR/gtk/UnityAmbiance-Dark
$STATE_DIR/gtk/UnityAmbiance-ClassicLight
$STATE_DIR/gtk/UnityAmbiance-Cream
$STATE_DIR/gtk/UnityBreeze
$STATE_DIR/gtk/UnityBreeze-Dark
$STATE_DIR/gtk/UnityBreeze-ClassicLight
$XDG_DATA_HOME/applications/unity-ambiance-configurator.desktop
$XDG_DATA_HOME/icons/hicolor/scalable/apps/unity-ambiance-configurator.svg
EOF
}

# Config files touched only when --apply/--layout are requested.
config_paths_for_apply() {
  cat <<EOF
$XDG_CONFIG_HOME/kdeglobals
$XDG_CONFIG_HOME/plasmarc
$XDG_CONFIG_HOME/kcminputrc
$XDG_CONFIG_HOME/ksplashrc
$XDG_CONFIG_HOME/kwinrc
$XDG_CONFIG_HOME/klaunchrc
$XDG_CONFIG_HOME/kdecoration_unityambiancerc
$XDG_CONFIG_HOME/Kvantum/kvantum.kvconfig
$XDG_CONFIG_HOME/kdedefaults/kdeglobals
$XDG_CONFIG_HOME/kdedefaults/plasmarc
$XDG_CONFIG_HOME/kdedefaults/kcminputrc
$XDG_CONFIG_HOME/kdedefaults/ksplashrc
$XDG_CONFIG_HOME/kdedefaults/kwinrc
$XDG_CONFIG_HOME/kdedefaults/package
$XDG_CONFIG_HOME/plasma-org.kde.plasma.desktop-appletsrc
$XDG_CONFIG_HOME/gtk-3.0/settings.ini
$XDG_CONFIG_HOME/gtk-3.0/gtk.css
$XDG_CONFIG_HOME/gtk-4.0/settings.ini
$XDG_CONFIG_HOME/gtk-4.0/gtk.css
EOF
}

config_paths_for_layout() {
  cat <<EOF
$XDG_CONFIG_HOME/plasma-org.kde.plasma.desktop-appletsrc
$XDG_CONFIG_HOME/plasmarc
$XDG_CONFIG_HOME/kwinrc
EOF
}

# Paths installed only by the explicit --lim Phase 3 activation path.
lim_target_paths() {
  local stage="$1"
  cat <<EOF
$STATE_DIR/qt6/plugins/org.kde.kdecoration3/org.ambiance.unity.decoration.so
$STATE_DIR/qt6/plugins/org.kde.kdecoration3/org.ambiance.unity.neutral.decoration.so
$STATE_DIR/qt6/plugins/org.kde.kdecoration3.kcm/unityambiancedecoration_kcm.so
$STATE_DIR/qt6/qml/org/ambiance/unity/globalmenu/libunityglobalmenuplugin.so
$STATE_DIR/qt6/qml/org/ambiance/unity/globalmenu/qmldir
$STATE_DIR/gtk/UnityAmbiance
$STATE_DIR/gtk/UnityAmbiance-Dark
$STATE_DIR/gtk/UnityAmbiance-ClassicLight
$STATE_DIR/gtk/UnityAmbiance-Cream
$STATE_DIR/gtk/UnityBreeze
$STATE_DIR/gtk/UnityBreeze-Dark
$STATE_DIR/gtk/UnityBreeze-ClassicLight
$XDG_DATA_HOME/kwin/scripts/unity-ambiance-tiling
$XDG_DATA_HOME/applications/unityambiancedecoration_kcm.desktop
$XDG_DATA_HOME/metainfo/unityambiancedecoration_kcm.json
$XDG_CONFIG_HOME/plasma-workspace/env/unity-ambiance.sh
$XDG_CONFIG_HOME/environment.d/90-unity-ambiance.conf
$XDG_CONFIG_HOME/kdecoration_unityambiancerc
EOF
  if [[ -d "$stage/share/locale" ]]; then
    local f rel
    while IFS= read -r -d '' f; do
      rel="${f#"$stage/share/locale/"}"
      printf '%s\n' "$XDG_DATA_HOME/locale/$rel"
    done < <(find "$stage/share/locale" -type f -name 'unityambiancedecoration.mo' -print0 2>/dev/null)
  fi
}

# Config files touched only by the explicit --lim path.
config_paths_for_lim() {
  cat <<EOF
$XDG_CONFIG_HOME/kwinrc
$XDG_CONFIG_HOME/kdedefaults/kwinrc
$XDG_CONFIG_HOME/kdecoration_unityambiancerc
$XDG_CONFIG_HOME/plasma-workspace/env/unity-ambiance.sh
$XDG_CONFIG_HOME/environment.d/90-unity-ambiance.conf
$XDG_CONFIG_HOME/gtk-3.0/settings.ini
$XDG_CONFIG_HOME/gtk-3.0/gtk.css
$XDG_CONFIG_HOME/gtk-4.0/settings.ini
$XDG_CONFIG_HOME/gtk-4.0/gtk.css
EOF
}

# create_backup <action> <path> [path...]
# Prints the backup directory path on stdout; logs on stderr.
create_backup() {
  local action="$1"
  shift
  mkdir -p "$BACKUP_ROOT"
  local stamp base dir suffix=1
  stamp="$(date +%Y-%m-%d_%H-%M-%S)"
  base="$BACKUP_ROOT/$stamp"
  dir="$base"
  while [[ -e "$dir" ]]; do
    dir="${base}_${suffix}"
    suffix=$((suffix + 1))
  done
  mkdir -p "$dir/files"
  local idx=0
  local record_file="$dir/.entries.tsv"
  : >"$record_file"
  for path in "$@"; do
    [[ -z "$path" ]] && continue
    idx=$((idx + 1))
    local rel="files/$(printf '%04d' "$idx")"
    if [[ -e "$path" || -L "$path" ]]; then
      cp -a -- "$path" "$dir/$rel"
      printf '1\t%s\t%s\n' "$path" "$rel" >>"$record_file"
    else
      printf '0\t%s\t\n' "$path" >>"$record_file"
    fi
  done
  "$PYTHON_BIN" - "$dir" "$action" "$PROJECT_ROOT" "$VERSION" <<'PY'
import datetime, hashlib, json, os, sys
from pathlib import Path
backup_dir, action, project_root, version = Path(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4]
entries = []
for line in (backup_dir / ".entries.tsv").read_text(encoding="utf-8").splitlines():
    existed, path, rel = line.split("\t", 2)
    item = {"path": path, "existed": existed == "1", "backup_path": None, "sha256": None, "kind": None}
    if existed == "1":
        src = backup_dir / rel
        item["backup_path"] = rel
        if src.is_file() and not src.is_symlink():
            item["kind"] = "file"
            h = hashlib.sha256()
            with src.open("rb") as fh:
                for chunk in iter(lambda: fh.read(1 << 20), b""):
                    h.update(chunk)
            item["sha256"] = h.hexdigest()
        elif src.is_dir():
            item["kind"] = "directory"
        elif src.is_symlink():
            item["kind"] = "symlink"
            item["link_target"] = os.readlink(src)
        else:
            item["kind"] = "other"
    entries.append(item)
manifest = {
    "schemaVersion": 1,
    "project": "unity-ambiance-plasma6",
    "projectVersion": version,
    "action": action,
    "createdAt": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "home": os.environ.get("HOME"),
    "entries": entries,
}
(backup_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
(backup_dir / ".entries.tsv").unlink()
PY
  printf '%s\n' "$dir"
}

# restore_backup_dir <backup_dir> [--dry-run]
restore_backup_dir() {
  local backup_dir="$1"
  local dry_run="${2:-}"
  [[ -f "$backup_dir/manifest.json" ]] || die "Not a backup directory (manifest.json missing): $backup_dir"
  local plan
  plan="$("$PYTHON_BIN" - "$backup_dir/manifest.json" <<'PY'
import json, sys
m = json.load(open(sys.argv[1], encoding="utf-8"))
for e in m.get("entries", []):
    print("\t".join(["1" if e.get("existed") else "0", e["path"], e.get("backup_path") or ""]))
PY
)"
  while IFS=$'\t' read -r existed path rel; do
    [[ -z "$path" ]] && continue
    if [[ "$existed" == "1" ]]; then
      if [[ "$dry_run" == "--dry-run" ]]; then
        printf 'restore %s from %s\n' "$path" "$backup_dir/$rel"
        continue
      fi
      mkdir -p "$(dirname -- "$path")"
      rm -rf -- "$path"
      cp -a -- "$backup_dir/$rel" "$path"
      info "restored $path"
    else
      if [[ "$dry_run" == "--dry-run" ]]; then
        printf 'remove  %s (did not exist before)\n' "$path"
        continue
      fi
      if [[ -e "$path" || -L "$path" ]]; then
        rm -rf -- "$path"
        info "removed $path (created after backup)"
      fi
    fi
  done <<<"$plan"
}

latest_backup_dir() {
  [[ -d "$BACKUP_ROOT" ]] || return 1
  find "$BACKUP_ROOT" -mindepth 1 -maxdepth 1 -type d -name '20??-??-??_??-??-??*' -printf '%T@\t%p\n' 2>/dev/null \
    | sort -nr | head -n 1 | cut -f2-
}

# set_ini <file> <section> <key> <value>
set_ini() {
  "$PYTHON_BIN" "$PROJECT_ROOT/scripts/kde-config-merge.py" set "$1" "$2" "$3" "$4"
}

get_ini() {
  "$PYTHON_BIN" "$PROJECT_ROOT/scripts/kde-config-merge.py" get "$1" "$2" "$3"
}

detect_sys_qt_plugin_dir() {
  local dir=""
  if command -v qtpaths6 >/dev/null 2>&1; then
    dir="$(qtpaths6 --plugin-dir 2>/dev/null || true)"
  fi
  if [[ -z "$dir" ]]; then
    local d
    for d in /usr/lib/x86_64-linux-gnu/qt6/plugins /usr/lib/aarch64-linux-gnu/qt6/plugins /usr/lib64/qt6/plugins /usr/lib/qt6/plugins; do
      if [[ -d "$d" ]]; then
        dir="$d"
        break
      fi
    done
  fi
  printf '%s\n' "$dir"
}

# Resolve Qt6 qdbus binary across Debian/Ubuntu (qdbus6), Fedora/openSUSE (qdbus-qt6), and Arch (qdbus6/qdbus).
detect_qdbus() {
  local bin
  for bin in qdbus6 qdbus-qt6 qdbus; do
    if command -v "$bin" >/dev/null 2>&1; then
      printf '%s\n' "$bin"
      return 0
    fi
  done
  return 1
}

# Print numeric Plasma version like "6.7.4" without spawning a Qt GUI process.
detect_plasma_version() {
  local f base ver=""
  for f in \
    /usr/lib/*/libPlasma.so.6.* \
    /usr/lib64/libPlasma.so.6.* \
    /usr/lib/libPlasma.so.6.* \
    /usr/lib/*/libkdecorations3.so.6.* \
    /usr/lib64/libkdecorations3.so.6.* \
    /usr/lib/libkdecorations3.so.6.*; do
    if [[ -f "$f" ]]; then
      base="$(basename -- "$f")"
      ver="$(printf '%s\n' "$base" | grep -oE '6\.[0-9]+(\.[0-9]+)?' | head -n 1 || true)"
      [[ -n "$ver" ]] && { printf '%s\n' "$ver"; return 0; }
    fi
  done
  if command -v dpkg-query >/dev/null 2>&1; then
    ver="$(dpkg-query -W -f='${Version}\n' plasma-workspace 2>/dev/null | grep -oE '[0-9]+\.[0-9]+(\.[0-9]+)?' | head -n 1 || true)"
  elif command -v rpm >/dev/null 2>&1; then
    ver="$(rpm -q --qf '%{VERSION}\n' plasma-workspace 2>/dev/null | grep -oE '[0-9]+\.[0-9]+(\.[0-9]+)?' | head -n 1 || true)"
  elif command -v pacman >/dev/null 2>&1; then
    ver="$(pacman -Q plasma-workspace 2>/dev/null | grep -oE '[0-9]+\.[0-9]+(\.[0-9]+)?' | head -n 1 || true)"
  fi
  [[ -n "$ver" ]] && printf '%s\n' "$ver"
}

# Return 0 if Plasma >= 6.3 (KDecoration3 era) or if version cannot be determined.
plasma_supports_kdecoration3() {
  local ver minor
  ver="$(detect_plasma_version)"
  [[ -z "$ver" ]] && return 0
  if [[ "${ver%%.*}" -gt 6 ]]; then return 0; fi
  if [[ "${ver%%.*}" -lt 6 ]]; then return 1; fi
  minor="${ver#*.}"
  minor="${minor%%.*}"
  [[ "$minor" -ge 3 ]]
}
