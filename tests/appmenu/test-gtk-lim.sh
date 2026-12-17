#!/usr/bin/env bash
# Verify scripts/gtk-lim.py and the generated Plasma env GTK_MODULES filter.
# Runs in an isolated temp directory only.
# SPDX-License-Identifier: MIT
set -euo pipefail

PROJECT_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)"
TMP="$(mktemp -d "${TMPDIR:-/tmp}/unity-ambiance-gtk-lim.XXXXXX")"
trap 'rm -rf -- "$TMP"' EXIT

PASS_COUNT=0
pass() { PASS_COUNT=$((PASS_COUNT + 1)); printf '  [ok]   %s\n' "$*"; }
fail() { printf '  [FAIL] %s\n' "$*" >&2; exit 1; }
assert_eq() { [[ "$1" == "$2" ]] || fail "expected '$2', got '$1' ($3)"; pass "$3"; }
assert_grep() { grep -qF -- "$2" "$1" || fail "expected '$2' in $1 ($3)"; pass "$3"; }
assert_not_grep() { ! grep -qF -- "$2" "$1" || fail "unexpected '$2' in $1 ($3)"; pass "$3"; }

CFG="$TMP/config"
BACKUP_GTK3="$TMP/backup-gtk3.ini"
BACKUP_GTK4="$TMP/backup-gtk4.ini"
mkdir -p "$CFG/gtk-3.0" "$CFG/gtk-4.0"

cat >"$CFG/gtk-3.0/settings.ini" <<'EOF'
[Settings]
gtk-theme-name=Yaru-dark
gtk-modules=colorreload-gtk-module:appmenu-gtk-module:appmenu-gtk3-module:window-decorations-gtk-module
EOF
cp "$CFG/gtk-3.0/settings.ini" "$BACKUP_GTK3"
printf "@import 'colors.css';\n" >"$CFG/gtk-3.0/gtk.css"

cat >"$CFG/gtk-4.0/settings.ini" <<'EOF'
[Settings]
gtk-theme-name=Yaru-dark
EOF
cp "$CFG/gtk-4.0/settings.ini" "$BACKUP_GTK4"
printf "@import 'colors.css';\n" >"$CFG/gtk-4.0/gtk.css"

python3 "$PROJECT_ROOT/scripts/gtk-lim.py" configure \
  --config-dir "$CFG" \
  --variant dark \
  --preset-dir "$PROJECT_ROOT/gtk/themes/UnityAmbiance-Dark" \
  --font "Ubuntu 10" >/dev/null

mods="$(python3 "$PROJECT_ROOT/scripts/gtk-lim.py" modules "$CFG/gtk-3.0/settings.ini")"
assert_eq "$mods" "colorreload-gtk-module:window-decorations-gtk-module" "conflicting X11 appmenu modules stripped"
assert_grep "$CFG/gtk-3.0/settings.ini" "gtk-decoration-layout=close,minimize,maximize:" "GTK3 decoration layout updated"
assert_grep "$CFG/gtk-4.0/settings.ini" "gtk-decoration-layout=close,minimize,maximize:" "GTK4 decoration layout updated"
assert_grep "$CFG/gtk-3.0/gtk.css" "unity-ambiance --lim GTK preset" "GTK3 CSS import added"
assert_grep "$CFG/gtk-4.0/gtk.css" "unity-ambiance --lim GTK preset" "GTK4 CSS import added"
assert_grep "$CFG/gtk-3.0/gtk.css" "@import 'colors.css';" "existing GTK3 CSS preserved"

python3 "$PROJECT_ROOT/scripts/gtk-lim.py" unconfigure \
  --config-dir "$CFG" \
  --backup-gtk3 "$BACKUP_GTK3" \
  --backup-gtk4 "$BACKUP_GTK4" >/dev/null

restored_mods="$(python3 "$PROJECT_ROOT/scripts/gtk-lim.py" modules "$CFG/gtk-3.0/settings.ini")"
assert_eq "$restored_mods" "colorreload-gtk-module:appmenu-gtk-module:appmenu-gtk3-module:window-decorations-gtk-module" "unconfigure restores original gtk-modules"
assert_not_grep "$CFG/gtk-3.0/gtk.css" "unity-ambiance --lim GTK preset" "unconfigure removes GTK3 preset"
assert_not_grep "$CFG/gtk-4.0/gtk.css" "unity-ambiance --lim GTK preset" "unconfigure removes GTK4 preset"
assert_grep "$CFG/gtk-3.0/gtk.css" "@import 'colors.css';" "unconfigure keeps existing GTK3 CSS"

# Verify install.sh's generated env script drops conflicting modules and only adds Wayland module when installed.
H_ENV="$TMP/home-env"
STAGE="$TMP/stage"
mkdir -p "$H_ENV/.config" "$H_ENV/.local/share" \
  "$STAGE/lib/plugins/org.kde.kdecoration3" \
  "$STAGE/lib/plugins/org.kde.kdecoration3.kcm" \
  "$STAGE/share/kwin/scripts/unity-ambiance-tiling" \
  "$STAGE/share/applications" "$STAGE/share/metainfo"
printf 'x' >"$STAGE/lib/plugins/org.kde.kdecoration3/org.ambiance.unity.decoration.so"
printf 'x' >"$STAGE/lib/plugins/org.kde.kdecoration3.kcm/unityambiancedecoration_kcm.so"
printf '{}' >"$STAGE/share/kwin/scripts/unity-ambiance-tiling/metadata.json"
printf '[Desktop Entry]\n' >"$STAGE/share/applications/unityambiancedecoration_kcm.desktop"
printf '{}' >"$STAGE/share/metainfo/unityambiancedecoration_kcm.json"

HOME="$H_ENV" XDG_CONFIG_HOME="$H_ENV/.config" XDG_DATA_HOME="$H_ENV/.local/share" \
  UNITY_AMBIANCE_SANDBOX=1 UNITY_AMBIANCE_BACKUP_ROOT="$TMP/backups" \
  UNITY_AMBIANCE_DECORATION_STAGE="$STAGE" \
  "$PROJECT_ROOT/scripts/install.sh" --lim --skip-validation >/dev/null 2>&1

env_file="$H_ENV/.config/plasma-workspace/env/unity-ambiance.sh"
[[ -f "$env_file" ]] || fail "env script not written"
out_mods="$(bash -c 'export GTK_MODULES="appmenu-gtk-module:custom-mod:appmenu-gtk3-module"; source "$1"; printf "%s" "${GTK_MODULES:-}"' _ "$env_file")"
if find /usr/lib /usr/lib64 /usr/local/lib /usr/local/lib64 -name 'libappmenu-gtk-module-wayland.so' -print -quit 2>/dev/null | grep -q .; then
  assert_eq "$out_mods" "custom-mod:appmenu-gtk-module-wayland" "env script keeps custom-mod and selects appmenu-gtk-module-wayland"
else
  assert_eq "$out_mods" "custom-mod" "env script strips X11 modules and omits missing Wayland module"
fi

printf 'GTK/AppMenu LIM tests: PASS (%d assertions)\n' "$PASS_COUNT"
