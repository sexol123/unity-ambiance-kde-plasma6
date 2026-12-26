#!/usr/bin/env bash
# Regenerate and build all Unity Ambiance for KDE Plasma 6 artifacts from tokens.
# SPDX-License-Identifier: MIT
set -euo pipefail
_self="${BASH_SOURCE[0]}"; while [[ -L "$_self" ]]; do _d="$(cd -- "$(dirname -- "$_self")" && pwd)"; _self="$(readlink -- "$_self")"; [[ "$_self" != /* ]] && _self="$_d/$_self"; done
source "$(cd -- "$(dirname -- "$_self")" && pwd)/lib.sh"; unset _self _d

usage() {
  cat <<'EOF'
Usage: build.sh [--clean]

Regenerates:
  - docs/contrast-report.md and colour schemes (colors/)
  - FollowsColorScheme icon wrapper themes (icons/UnityAmbiance, icons/UnityAmbiance-Dark)
  - Plasma 6 Styles (UnityAmbiance6[-Dark] and UnityAmbiance6-Classic[-Dark])
  - Kvantum themes (kvantum/UnityAmbiance, kvantum/UnityAmbiance-Dark)
  - wallpapers, splash assets and previews (wallpapers/, splash/)
  - Global Themes (look-and-feel/org.ambiance.unity*.desktop)
  - optional GTK3/GTK4 CSS presets (gtk/themes/)

Requires python3, Pillow (PIL) and gzip. Does not install anything and does
not modify system or user configuration.
EOF
}

clean=0
for arg in "$@"; do
  case "$arg" in
    --clean) clean=1 ;;
    -h|--help) usage; exit 0 ;;
    *) die "Unknown option: $arg" ;;
  esac
done

need_cmd "$PYTHON_BIN"
need_cmd gzip

if [[ "$clean" -eq 1 ]]; then
  log "Removing generated output directories"
  rm -rf -- "$PROJECT_ROOT/plasma" "$PROJECT_ROOT/look-and-feel" "$PROJECT_ROOT/kvantum/UnityAmbiance" "$PROJECT_ROOT/kvantum/UnityAmbiance-Dark"
  rm -rf -- "$PROJECT_ROOT/wallpapers" "$PROJECT_ROOT/splash/UnityAmbiance" "$PROJECT_ROOT/splash/UnityAmbiance-Dark"
  rm -rf -- "$PROJECT_ROOT/colors" "$PROJECT_ROOT/icons/UnityAmbiance" "$PROJECT_ROOT/icons/UnityAmbiance-Dark" "$PROJECT_ROOT/aurorae"
fi

mkdir -p "$PROJECT_ROOT/colors" "$PROJECT_ROOT/docs" "$PROJECT_ROOT/plasma" "$PROJECT_ROOT/look-and-feel" \
  "$PROJECT_ROOT/kvantum" "$PROJECT_ROOT/wallpapers" "$PROJECT_ROOT/splash" "$PROJECT_ROOT/icons"

log "Generating contrast report"
"$PYTHON_BIN" "$PROJECT_ROOT/scripts/contrast-check.py" --write-report "$PROJECT_ROOT/docs/contrast-report.md"

log "Generating KDE colour schemes"
"$PYTHON_BIN" "$PROJECT_ROOT/scripts/generate-color-schemes.py"

log "Generating FollowsColorScheme icon themes"
"$PYTHON_BIN" "$PROJECT_ROOT/scripts/generate-icon-themes.py"

log "Generating Plasma 6 Styles"
"$PYTHON_BIN" "$PROJECT_ROOT/scripts/generate-plasma-styles.py"

log "Generating Kvantum themes (derived from GPL-3.0+ KvAmbiance)"
"$PYTHON_BIN" "$PROJECT_ROOT/scripts/generate-kvantum-themes.py"

log "Generating wallpapers, splash assets and previews"
"$PYTHON_BIN" "$PROJECT_ROOT/scripts/generate-assets.py"

log "Generating Global Themes"
"$PYTHON_BIN" "$PROJECT_ROOT/scripts/generate-look-and-feel.py"

log "Generating optional GTK CSS presets"
"$PYTHON_BIN" "$PROJECT_ROOT/scripts/generate-gtk-themes.py"

# Normalise executable bits on scripts (source tree is not a git checkout).
find "$PROJECT_ROOT/scripts" -maxdepth 1 -type f \( -name '*.sh' -o -name '*.py' \) -exec chmod +x {} +

log "Build complete. Run scripts/validate.sh to verify."
