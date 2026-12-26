#!/usr/bin/env bash
# Create a timestamped backup with manifest.json under kde-backups/.
# SPDX-License-Identifier: MIT
set -euo pipefail
# shellcheck source=lib.sh
_self="${BASH_SOURCE[0]}"; while [[ -L "$_self" ]]; do _d="$(cd -- "$(dirname -- "$_self")" && pwd)"; _self="$(readlink -- "$_self")"; [[ "$_self" != /* ]] && _self="$_d/$_self"; done
source "$(cd -- "$(dirname -- "$_self")" && pwd)/lib.sh"; unset _self _d

usage() {
  cat <<'EOF'
Usage: backup.sh [--action NAME] [--list] [PATH...]

With no PATH arguments, backs up all Unity Ambiance managed destination paths,
KDE configuration files touched by --apply, and the Plasma panel configuration.
Custom PATH arguments are backed up as-is (with manifest.json).

  --action NAME   Label stored in manifest.json (default: manual)
  --list          List available backups and exit
EOF
}

action="manual"
list_only=0
paths=()
while [[ $# -gt 0 ]]; do
  case "$1" in
    --action)
      [[ $# -ge 2 ]] || die "--action requires a value"
      action="$2"; shift 2 ;;
    --action=*) action="${1#*=}"; shift ;;
    --list) list_only=1; shift ;;
    -h|--help) usage; exit 0 ;;
    --*) die "Unknown option: $1" ;;
    *) paths+=("$1"); shift ;;
  esac
done

if [[ "$list_only" -eq 1 ]]; then
  if [[ -d "$BACKUP_ROOT" ]]; then
    find "$BACKUP_ROOT" -mindepth 1 -maxdepth 1 -type d -name '20??-??-??_??-??-??*' -printf '%f\n' | sort -r
  fi
  exit 0
fi

if [[ ${#paths[@]} -eq 0 ]]; then
  mapfile -t managed < <(managed_target_paths)
  mapfile -t cfg < <(config_paths_for_apply)
  mapfile -t layout_cfg < <(config_paths_for_layout)
  mapfile -t lim_cfg < <(config_paths_for_lim)
  declare -A seen=()
  for p in "${managed[@]}" "${cfg[@]}" "${layout_cfg[@]}" "${lim_cfg[@]}"; do
    [[ -z "$p" ]] && continue
    if [[ -z "${seen[$p]:-}" ]]; then seen["$p"]=1; paths+=("$p"); fi
  done
fi

dir="$(create_backup "$action" "${paths[@]}")"
log "Backup created: $dir"
info "Manifest: $dir/manifest.json"
printf '%s\n' "$dir"
