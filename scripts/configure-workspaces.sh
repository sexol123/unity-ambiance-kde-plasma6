#!/usr/bin/env bash
# Configure KWin virtual desktops for the Unity 7 2x2 workspace grid and Expo.
# User-level only: edits ~/.config/kwinrc with full backup and rollback support.
# SPDX-License-Identifier: MIT
set -euo pipefail
# shellcheck source=lib.sh
_self="${BASH_SOURCE[0]}"; while [[ -L "$_self" ]]; do _d="$(cd -- "$(dirname -- "$_self")" && pwd)"; _self="$(readlink -- "$_self")"; [[ "$_self" != /* ]] && _self="$_d/$_self"; done
source "$(cd -- "$(dirname -- "$_self")" && pwd)/lib.sh"; unset _self _d

usage() {
  cat <<'EOF'
Usage: configure-workspaces.sh [options]

Configures KWin virtual desktops to match Ubuntu Unity 7's 2x2 workspace grid
(4 virtual desktops in 2 rows) and enables KWin's Grid View (Expo) and Slide
desktop-switching animations.

Options:
  --enable          Enable Unity 2x2 workspace grid (default)
  --disable         Restore previous KWin virtual desktop settings
  --desktops N      Total number of virtual desktops (default: 4)
  --rows R          Number of rows in the virtual desktop grid (default: 2)
  --no-backup       Skip backup creation (used when caller already backed up)
  -h, --help        Show this help.
EOF
}

mode="enable"
desktops=4
rows=2
do_backup=1

while [[ $# -gt 0 ]]; do
  case "$1" in
    --enable) mode="enable"; shift ;;
    --disable) mode="disable"; shift ;;
    --desktops)
      [[ $# -ge 2 ]] || die "--desktops requires an integer"
      desktops="$2"; shift 2 ;;
    --rows)
      [[ $# -ge 2 ]] || die "--rows requires an integer"
      rows="$2"; shift 2 ;;
    --no-backup) do_backup=0; shift ;;
    -h|--help) usage; exit 0 ;;
    *) die "Unknown argument: $1" ;;
  esac
done

[[ "$desktops" =~ ^[1-9][0-9]*$ ]] || die "--desktops must be a positive integer (got: $desktops)"
[[ "$rows" =~ ^[1-9][0-9]*$ ]] || die "--rows must be a positive integer (got: $rows)"

kwinrc="$XDG_CONFIG_HOME/kwinrc"
kd_kwinrc="$XDG_CONFIG_HOME/kdedefaults/kwinrc"
state_file="$STATE_DIR/workspaces-prev.json"

if [[ "$do_backup" -eq 1 ]]; then
  backup_dir="$(create_backup "configure-workspaces-${mode}" "$kwinrc" "$kd_kwinrc")"
  log "Backed up KWin configuration to $backup_dir"
fi

mkdir -p "$XDG_CONFIG_HOME" "$STATE_DIR"

if [[ "$mode" == "enable" ]]; then
  if [[ ! -f "$state_file" ]]; then
    prev_num="$(get_ini "$kwinrc" "Desktops" "Number" || true)"
    prev_rows="$(get_ini "$kwinrc" "Desktops" "Rows" || true)"
    prev_overview="$(get_ini "$kwinrc" "Plugins" "overviewEnabled" || true)"
    prev_grid="$(get_ini "$kwinrc" "Plugins" "gridviewEnabled" || true)"
    prev_slide="$(get_ini "$kwinrc" "Plugins" "slideEnabled" || true)"
    python_cmd - "$state_file" "$prev_num" "$prev_rows" "$prev_overview" "$prev_grid" "$prev_slide" <<'PY'
import json, sys
from pathlib import Path
out, num, rows, overview, grid, slide = sys.argv[1:7]
Path(out).write_text(json.dumps({
    "Number": num,
    "Rows": rows,
    "overviewEnabled": overview,
    "gridviewEnabled": grid,
    "slideEnabled": slide,
}, indent=2) + "\n", encoding="utf-8")
PY
  fi

  set_ini "$kwinrc" "Desktops" "Number" "$desktops"
  set_ini "$kwinrc" "Desktops" "Rows" "$rows"
  set_ini "$kwinrc" "Plugins" "overviewEnabled" "true"
  set_ini "$kwinrc" "Plugins" "gridviewEnabled" "true"
  set_ini "$kwinrc" "Plugins" "slideEnabled" "true"

  if [[ -d "$XDG_CONFIG_HOME/kdedefaults" ]]; then
    set_ini "$kd_kwinrc" "Desktops" "Number" "$desktops"
    set_ini "$kd_kwinrc" "Desktops" "Rows" "$rows"
  fi

  info "Unity workspaces configured: ${desktops} virtual desktops (${rows} rows, $(( (desktops + rows - 1) / rows )) columns), KWin Grid View + Slide enabled"
else
  if [[ -f "$state_file" ]]; then
    restore_vals="$(python_cmd - "$state_file" <<'PY'
import json, sys
d = json.loads(open(sys.argv[1], encoding="utf-8").read())
for k in ("Number", "Rows", "overviewEnabled", "gridviewEnabled", "slideEnabled"):
    print(d.get(k) or "")
PY
)"
    {
      IFS= read -r r_num || true
      IFS= read -r r_rows || true
      IFS= read -r r_overview || true
      IFS= read -r r_grid || true
      IFS= read -r r_slide || true
    } <<<"$restore_vals"

    if [[ -n "$r_num" ]]; then
      set_ini "$kwinrc" "Desktops" "Number" "$r_num"
      [[ -f "$kd_kwinrc" ]] && set_ini "$kd_kwinrc" "Desktops" "Number" "$r_num"
    else
      python_cmd "$PROJECT_ROOT/scripts/kde-config-merge.py" unset "$kwinrc" "Desktops" "Number"
      [[ -f "$kd_kwinrc" ]] && python_cmd "$PROJECT_ROOT/scripts/kde-config-merge.py" unset "$kd_kwinrc" "Desktops" "Number"
    fi
    if [[ -n "$r_rows" ]]; then
      set_ini "$kwinrc" "Desktops" "Rows" "$r_rows"
      [[ -f "$kd_kwinrc" ]] && set_ini "$kd_kwinrc" "Desktops" "Rows" "$r_rows"
    else
      python_cmd "$PROJECT_ROOT/scripts/kde-config-merge.py" unset "$kwinrc" "Desktops" "Rows"
      [[ -f "$kd_kwinrc" ]] && python_cmd "$PROJECT_ROOT/scripts/kde-config-merge.py" unset "$kd_kwinrc" "Desktops" "Rows"
    fi
    if [[ -n "$r_overview" ]]; then
      set_ini "$kwinrc" "Plugins" "overviewEnabled" "$r_overview"
    else
      python_cmd "$PROJECT_ROOT/scripts/kde-config-merge.py" unset "$kwinrc" "Plugins" "overviewEnabled"
    fi
    if [[ -n "$r_grid" ]]; then
      set_ini "$kwinrc" "Plugins" "gridviewEnabled" "$r_grid"
    else
      python_cmd "$PROJECT_ROOT/scripts/kde-config-merge.py" unset "$kwinrc" "Plugins" "gridviewEnabled"
    fi
    if [[ -n "$r_slide" ]]; then
      set_ini "$kwinrc" "Plugins" "slideEnabled" "$r_slide"
    else
      python_cmd "$PROJECT_ROOT/scripts/kde-config-merge.py" unset "$kwinrc" "Plugins" "slideEnabled"
    fi
    rm -f -- "$state_file"
    info "Restored previous KWin virtual desktop configuration"
  else
    info "No recorded workspace override state to restore"
  fi
fi

if ! is_sandbox; then
  qdbus_bin="$(detect_qdbus || true)"
  if [[ -n "$qdbus_bin" ]]; then
    "$qdbus_bin" org.kde.KWin /KWin reconfigure >/dev/null 2>&1 || true
  fi
fi
