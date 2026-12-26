#!/usr/bin/env bash
# Restore files from a timed backup created by install.sh/backup.sh.
# Only paths recorded in the backup manifest.json are touched.
# SPDX-License-Identifier: MIT
set -euo pipefail
# shellcheck source=lib.sh
_self="${BASH_SOURCE[0]}"; while [[ -L "$_self" ]]; do _d="$(cd -- "$(dirname -- "$_self")" && pwd)"; _self="$(readlink -- "$_self")"; [[ "$_self" != /* ]] && _self="$_d/$_self"; done
source "$(cd -- "$(dirname -- "$_self")" && pwd)/lib.sh"; unset _self _d

usage() {
  cat <<'EOF'
Usage: restore.sh [BACKUP_DIR] [--dry-run] [--list]

Restores the exact files recorded in BACKUP_DIR/manifest.json. Paths that did
not exist when the backup was made are removed only if they appear in that
manifest. No unrelated files are deleted.

With no BACKUP_DIR, the most recent backup under kde-backups/ is used.

  --dry-run   Show planned actions without changing files
  --list      List available backups and exit
EOF
}

backup_dir=""
dry_run=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --dry-run) dry_run="--dry-run"; shift ;;
    --list)
      if [[ -d "$BACKUP_ROOT" ]]; then
        find "$BACKUP_ROOT" -mindepth 1 -maxdepth 1 -type d -name '20??-??-??_??-??-??*' -printf '%f\n' | sort -r
      fi
      exit 0 ;;
    -h|--help) usage; exit 0 ;;
    --*) die "Unknown option: $1" ;;
    *)
      [[ -z "$backup_dir" ]] || die "Only one backup directory may be given"
      backup_dir="$1"; shift ;;
  esac
done

if [[ -z "$backup_dir" ]]; then
  backup_dir="$(latest_backup_dir || true)"
  [[ -n "$backup_dir" ]] || die "No backups found under $BACKUP_ROOT"
elif [[ ! -d "$backup_dir" && -d "$BACKUP_ROOT/$backup_dir" ]]; then
  backup_dir="$BACKUP_ROOT/$backup_dir"
fi
[[ -f "$backup_dir/manifest.json" ]] || die "Backup manifest not found: $backup_dir/manifest.json"

"$PYTHON_BIN" - "$backup_dir/manifest.json" <<'PY'
import json, sys
m = json.load(open(sys.argv[1], encoding="utf-8"))
print(f"==> Backup: {sys.argv[1]}")
print(f"    Action : {m.get('action')}")
print(f"    Created: {m.get('createdAt')}")
print(f"    Entries: {len(m.get('entries', []))}")
PY

if [[ -n "$dry_run" ]]; then
  log "Dry run — no files will be modified"
fi
# Before restoring files (which may remove/revert $STATE_DIR state files), revert
# external state (dconf/gsettings button-layout and browser overrides) if present.
if [[ -z "$dry_run" ]]; then
  if [[ -f "$STATE_DIR/browser-state.json" && -f "$PROJECT_ROOT/scripts/configure-browsers.py" ]]; then
    "$PYTHON_BIN" "$PROJECT_ROOT/scripts/configure-browsers.py" --restore-all >/dev/null 2>&1 || true
  fi
  if [[ -f "$STATE_DIR/tray-icons-state.json" && -f "$PROJECT_ROOT/scripts/configure-tray-icons.py" ]]; then
    "$PYTHON_BIN" "$PROJECT_ROOT/scripts/configure-tray-icons.py" disable \
      --data-home "$XDG_DATA_HOME" --cache-home "${XDG_CACHE_HOME:-$HOME/.cache}" >/dev/null 2>&1 || true
  fi
  if [[ -f "$STATE_DIR/localsend-purpose-state.json" && -f "$PROJECT_ROOT/scripts/configure-localsend.py" ]]; then
    "$PYTHON_BIN" "$PROJECT_ROOT/scripts/configure-localsend.py" disable \
      --home "$HOME" --data-home "$XDG_DATA_HOME" >/dev/null 2>&1 || true
  fi
  if [[ -f "$STATE_DIR/gsettings-button-layout.prev" && -f "$PROJECT_ROOT/scripts/gtk-lim.py" ]]; then
    "$PYTHON_BIN" - "$PROJECT_ROOT/scripts/gtk-lim.py" "$STATE_DIR" <<'PY' >/dev/null 2>&1 || true
import importlib.util, sys
from pathlib import Path
spec = importlib.util.spec_from_file_location("gtk_lim", sys.argv[1])
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
mod.restore_gsettings_button_layout(Path(sys.argv[2]))
PY
  fi
fi
restore_backup_dir "$backup_dir" "$dry_run"
if [[ -z "$dry_run" ]]; then
  log "Restore complete. Re-login (or restart plasmashell/Plasma apps) to reload settings."
fi
