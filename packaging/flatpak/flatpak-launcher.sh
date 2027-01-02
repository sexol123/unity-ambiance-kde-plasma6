#!/usr/bin/env bash
# Flatpak entrypoint for Unity Ambiance Visual Configurator.
# Mirrors bundled runtime assets to a host-visible user directory so host
# scripts, Plasma tools, and native C++ LIM/GlobalMenu builds operate directly
# against the host KDE Plasma 6 session.
# SPDX-License-Identifier: MIT
set -euo pipefail

APP_SRC="/app/share/unity-ambiance"
if [[ ! -d "$APP_SRC" ]]; then
  _self="${BASH_SOURCE[0]}"
  while [[ -L "$_self" ]]; do
    _d="$(cd -- "$(dirname -- "$_self")" && pwd)"
    _self="$(readlink -- "$_self")"
    [[ "$_self" != /* ]] && _self="$_d/$_self"
  done
  APP_SRC="$(cd -- "$(dirname -- "$_self")/../.." && pwd)"
  unset _self _d
fi

if [[ -f /.flatpak-info || -n "${FLATPAK_ID:-}" ]]; then
  export UNITY_AMBIANCE_FLATPAK=1
  export XDG_CONFIG_HOME="${HOST_XDG_CONFIG_HOME:-$HOME/.config}"
  export XDG_DATA_HOME="${HOST_XDG_DATA_HOME:-$HOME/.local/share}"
  export XDG_CACHE_HOME="${HOST_XDG_CACHE_HOME:-$HOME/.cache}"
  export XDG_STATE_HOME="${HOST_XDG_STATE_HOME:-$HOME/.local/state}"

  BUNDLE_DIR="$XDG_DATA_HOME/unity-ambiance/app-bundle"
  mkdir -p "$BUNDLE_DIR"

  src_ver="$(cat "$APP_SRC/VERSION" 2>/dev/null || printf '0')"
  src_mtime="$(stat -c %Y "$APP_SRC/setup.sh" 2>/dev/null || printf '0')"
  fingerprint="${src_ver}:${src_mtime}"
  stamp_file="$BUNDLE_DIR/.flatpak-stamp"
  cur_stamp=""
  [[ -f "$stamp_file" ]] && cur_stamp="$(cat "$stamp_file" 2>/dev/null || true)"

  if [[ "$cur_stamp" != "$fingerprint" || ! -x "$BUNDLE_DIR/setup.sh" ]]; then
    for item in "$APP_SRC"/*; do
      [[ -e "$item" ]] || continue
      base="$(basename -- "$item")"
      if [[ "$base" == "window-decoration" ]]; then
        mkdir -p "$BUNDLE_DIR/window-decoration"
        for wd_item in "$item"/*; do
          [[ -e "$wd_item" ]] || continue
          wd_base="$(basename -- "$wd_item")"
          if [[ "$wd_base" != "build" && "$wd_base" != "stage" ]]; then
            rm -rf -- "$BUNDLE_DIR/window-decoration/$wd_base"
            cp -a -- "$wd_item" "$BUNDLE_DIR/window-decoration/$wd_base"
          fi
        done
      else
        rm -rf -- "$BUNDLE_DIR/$base"
        cp -a -- "$item" "$BUNDLE_DIR/$base"
      fi
    done
    printf '%s\n' "$fingerprint" >"$stamp_file"
  fi

  export UNITY_AMBIANCE_BUNDLE_ROOT="$BUNDLE_DIR"
  exec python3 "$BUNDLE_DIR/configurator/server.py" "$@"
fi

exec python3 "$APP_SRC/configurator/server.py" "$@"
