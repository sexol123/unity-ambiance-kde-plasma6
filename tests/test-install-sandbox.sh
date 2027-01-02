#!/usr/bin/env bash
# Isolated sandbox test for install.sh / apply-theme.sh / apply-layout.sh /
# backup.sh / restore.sh / uninstall.sh.
#
# Uses a temporary HOME/XDG tree and stub Plasma CLI tools. It never touches the
# live desktop session, system files, or the real legacy UnityAmbiance theme.
# SPDX-License-Identifier: MIT
set -euo pipefail

PROJECT_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
SANDBOX="$(mktemp -d "${TMPDIR:-/tmp}/unity-ambiance-sandbox.XXXXXX")"
KEEP_SANDBOX="${KEEP_SANDBOX:-0}"
cleanup() {
  if [[ "$KEEP_SANDBOX" != "1" ]]; then
    rm -rf -- "$SANDBOX"
  else
    printf 'Sandbox kept at %s\n' "$SANDBOX" >&2
  fi
}
trap cleanup EXIT

PASS_COUNT=0
pass() { PASS_COUNT=$((PASS_COUNT + 1)); printf '  [ok]   %s\n' "$*"; }
fail() { printf '  [FAIL] %s\n' "$*" >&2; exit 1; }

assert_file() { [[ -f "$1" ]] || fail "missing file: $1"; pass "file exists: ${1#"$SANDBOX"/}"; }
assert_dir() { [[ -d "$1" ]] || fail "missing directory: $1"; pass "directory exists: ${1#"$SANDBOX"/}"; }
assert_absent() { [[ ! -e "$1" ]] || fail "path should not exist: $1"; pass "path absent: ${1#"$SANDBOX"/}"; }
assert_eq() { [[ "$1" == "$2" ]] || fail "expected '$2', got '$1' ($3)"; pass "$3"; }
assert_grep() { grep -qF -- "$2" "$1" || fail "expected '$2' in $1"; pass "$3"; }
assert_not_grep() { ! grep -qF -- "$2" "$1" || fail "unexpected '$2' in $1"; pass "$3"; }

ini_get() {
  python3 "$PROJECT_ROOT/scripts/kde-config-merge.py" get "$1" "$2" "$3"
}

make_stubs() {
  mkdir -p "$SANDBOX/bin" "$SANDBOX/log" "$SANDBOX/decoration-stage"
  local stage="$SANDBOX/decoration-stage"
  mkdir -p "$stage/lib/plugins/org.kde.kdecoration3" \
    "$stage/lib/plugins/org.kde.kdecoration3.kcm" \
    "$stage/lib/qml/org/ambiance/unity/globalmenu" \
    "$stage/share/kwin/scripts/unity-ambiance-tiling/contents/code" \
    "$stage/share/applications" "$stage/share/metainfo" \
    "$stage/share/locale/de/LC_MESSAGES"
  printf 'fake decoration plugin\n' >"$stage/lib/plugins/org.kde.kdecoration3/org.ambiance.unity.decoration.so"
  printf 'fake neutral decoration plugin\n' >"$stage/lib/plugins/org.kde.kdecoration3/org.ambiance.unity.neutral.decoration.so"
  printf 'fake decoration kcm\n' >"$stage/lib/plugins/org.kde.kdecoration3.kcm/unityambiancedecoration_kcm.so"
  printf 'fake globalmenu qml plugin\n' >"$stage/lib/qml/org/ambiance/unity/globalmenu/libunityglobalmenuplugin.so"
  printf 'module org.ambiance.unity.globalmenu\nplugin unityglobalmenuplugin\n' >"$stage/lib/qml/org/ambiance/unity/globalmenu/qmldir"
  printf '{"KPlugin":{"Name":"Unity Ambiance Tiling"}}\n' >"$stage/share/kwin/scripts/unity-ambiance-tiling/metadata.json"
  printf '// tiling script\n' >"$stage/share/kwin/scripts/unity-ambiance-tiling/contents/code/main.js"
  printf '[Desktop Entry]\nName=Unity Ambiance Decoration\n' >"$stage/share/applications/unityambiancedecoration_kcm.desktop"
  printf '{"KPlugin":{"Name":"Unity Ambiance Decoration"}}\n' >"$stage/share/metainfo/unityambiancedecoration_kcm.json"
  printf 'fake mo\n' >"$stage/share/locale/de/LC_MESSAGES/unityambiancedecoration.mo"
  for tool in plasma-apply-colorscheme plasma-apply-desktoptheme plasma-apply-cursortheme plasma-apply-wallpaperimage; do
    cat >"$SANDBOX/bin/$tool" <<'EOF'
#!/usr/bin/env bash
printf '%s %s\n' "$(basename "$0")" "$*" >>"$STUB_LOG"
exit 1
EOF
    chmod +x "$SANDBOX/bin/$tool"
  done
  cat >"$SANDBOX/bin/qdbus6" <<'EOF'
#!/usr/bin/env bash
printf 'qdbus6 %s\n' "$*" >>"$STUB_LOG"
exit 0
EOF
  chmod +x "$SANDBOX/bin/qdbus6"
}

prepare_home() {
  local home="$1"
  mkdir -p "$home/.config/Kvantum" "$home/.config/plasma-org.kde.plasma.desktop-appletsrc.d" \
    "$home/.local/share/color-schemes" "$home/.local/share/plasma/desktoptheme/UnityAmbiance"
  cat >"$home/.config/kdeglobals" <<'EOF'
[General]
ColorScheme=BreezeDark
CustomUserKey=keep-me

[KDE]
widgetStyle=Breeze
LookAndFeelPackage=org.kde.breezedark.desktop

[Icons]
Theme=breeze-dark
EOF
  cat >"$home/.config/plasmarc" <<'EOF'
[Theme]
name=default
EOF
  cat >"$home/.config/Kvantum/kvantum.kvconfig" <<'EOF'
[General]
theme=Xen
EOF
  cat >"$home/.config/ksplashrc" <<'EOF'
[KSplash]
Engine=none
Theme=None
EOF
  cat >"$home/.config/kcminputrc" <<'EOF'
[Mouse]
cursorTheme=breeze_cursors
EOF
  cat >"$home/.config/plasma-org.kde.plasma.desktop-appletsrc" <<'EOF'
[Containments][1]
plugin=org.kde.panel
# sentinel: existing user panels
EOF
  printf 'legacy sentinel\n' >"$home/.local/share/plasma/desktoptheme/UnityAmbiance/sentinel.txt"
  printf 'preexisting light colour scheme sentinel\n' >"$home/.local/share/color-schemes/UnityAmbiance.colors"
  cat >"$home/.config/kwinrc" <<'EOF'
[org.kde.kdecoration2]
BorderSize=Normal
ButtonsOnLeft=MNE
ButtonsOnRight=HFIAX
library=materialdecoration
theme=Material
EOF
  mkdir -p "$home/.config/gtk-3.0" "$home/.config/gtk-4.0" "$home/.config/plasma-workspace/env"
  cat >"$home/.config/gtk-3.0/settings.ini" <<'EOF'
[Settings]
gtk-theme-name=Yaru-dark
gtk-icon-theme-name=kora
gtk-font-name=Noto Sans,  10
gtk-modules=colorreload-gtk-module:window-decorations-gtk-module:appmenu-gtk-module
EOF
  cat >"$home/.config/gtk-3.0/gtk.css" <<'EOF'
@import 'colors.css';
EOF
  cat >"$home/.config/gtk-4.0/settings.ini" <<'EOF'
[Settings]
gtk-theme-name=Yaru-dark
gtk-icon-theme-name=kora
gtk-font-name=Noto Sans,  10
EOF
  cat >"$home/.config/gtk-4.0/gtk.css" <<'EOF'
@import 'colors.css';
EOF
}

run_install() {
  local home="$1"; shift
  HOME="$home" XDG_CONFIG_HOME="$home/.config" XDG_DATA_HOME="$home/.local/share" \
    UNITY_AMBIANCE_SANDBOX=1 UNITY_AMBIANCE_BACKUP_ROOT="$SANDBOX/backups" \
    UNITY_AMBIANCE_DECORATION_STAGE="$SANDBOX/decoration-stage" \
    STUB_LOG="$SANDBOX/log/apply.log" PATH="$SANDBOX/bin:$PATH" \
    "$PROJECT_ROOT/scripts/install.sh" "$@"
}

run_script() {
  local home="$1" script="$2"; shift 2
  HOME="$home" XDG_CONFIG_HOME="$home/.config" XDG_DATA_HOME="$home/.local/share" \
    UNITY_AMBIANCE_SANDBOX=1 UNITY_AMBIANCE_BACKUP_ROOT="$SANDBOX/backups" \
    STUB_LOG="$SANDBOX/log/apply.log" PATH="$SANDBOX/bin:$PATH" \
    "$PROJECT_ROOT/scripts/$script" "$@"
}

make_stubs
: >"$SANDBOX/log/apply.log"

echo "== 1. Phase 3 --lim activation, config/env/GTK, rollback =="
H1="$SANDBOX/home-lim"
prepare_home "$H1"
: >"$SANDBOX/log/apply.log"
run_install "$H1" --apply dark --lim --layout unity-classic --skip-validation >"$SANDBOX/log/lim.out" 2>&1 || { cat "$SANDBOX/log/lim.out" >&2; fail "install --apply dark --lim --layout unity-classic failed"; }
pass "install.sh --apply dark --lim --layout unity-classic exited 0"
assert_file "$H1/.local/share/unity-ambiance/qt6/plugins/org.kde.kdecoration3/org.ambiance.unity.decoration.so"
assert_file "$H1/.local/share/unity-ambiance/qt6/plugins/org.kde.kdecoration3/org.ambiance.unity.neutral.decoration.so"
assert_file "$H1/.local/share/unity-ambiance/qt6/plugins/org.kde.kdecoration3.kcm/unityambiancedecoration_kcm.so"
assert_dir "$H1/.local/share/kwin/scripts/unity-ambiance-tiling"
assert_file "$H1/.local/share/applications/unityambiancedecoration_kcm.desktop"
assert_file "$H1/.local/share/metainfo/unityambiancedecoration_kcm.json"
assert_file "$H1/.local/share/locale/de/LC_MESSAGES/unityambiancedecoration.mo"
assert_dir "$H1/.local/share/unity-ambiance/gtk/UnityAmbiance-Dark"
assert_file "$H1/.config/kdecoration_unityambiancerc"
assert_eq "$(ini_get "$H1/.config/kdecoration_unityambiancerc" Windeco UseSystemColors)" "true" "decoration config UseSystemColors=true"
assert_eq "$(ini_get "$H1/.config/kdecoration_unityambiancerc" Windeco CornerRadius)" "0" "decoration config CornerRadius=0"
assert_eq "$(ini_get "$H1/.config/kdecoration_unityambiancerc" Windeco TitleAlignment)" "AlignCenterFullWidth" "decoration config title alignment"
assert_file "$H1/.config/plasma-workspace/env/unity-ambiance.sh"
if [[ -x "$H1/.config/plasma-workspace/env/unity-ambiance.sh" ]]; then
  pass "Plasma env script is executable"
else
  fail "Plasma env script is not executable"
fi
assert_file "$H1/.config/environment.d/90-unity-ambiance.conf"
assert_grep "$H1/.config/environment.d/90-unity-ambiance.conf" "qt6/plugins" "environment.d conf exports user-local Qt plugin path"
assert_grep "$H1/.config/plasma-workspace/env/unity-ambiance.sh" "qt6/plugins" "Plasma env script exports user-local Qt plugin path"
assert_eq "$(bash -c 'export HOME="$1" XDG_CONFIG_HOME="$1/.config" XDG_DATA_HOME="$1/.local/share" QT_PLUGIN_PATH="" GTK_MODULES="appmenu-gtk-module:foo"; source "$1/.config/plasma-workspace/env/unity-ambiance.sh"; printf "%s|%s|%s" "$QT_PLUGIN_PATH" "$GTK_MODULES" "$UBUNTU_MENUPROXY"' _ "$H1")" \
  "$H1/.local/share/unity-ambiance/qt6/plugins|foo:appmenu-gtk-module-wayland|1" \
  "Plasma env script prepends plugin path and normalises GTK_MODULES"
assert_eq "$(ini_get "$H1/.config/kwinrc" org.kde.kdecoration2 library)" "org.ambiance.unity.decoration" "kwinrc decoration library set"
assert_eq "$(ini_get "$H1/.config/kwinrc" org.kde.kdecoration2 theme)" "Unity Ambiance" "kwinrc decoration theme set"
assert_eq "$(ini_get "$H1/.config/kwinrc" org.kde.kdecoration2 ButtonsOnLeft)" "XIAN" "kwinrc left buttons close/minimize/maximize/appmenu"
assert_eq "$(ini_get "$H1/.config/kwinrc" org.kde.kdecoration2 BorderSize)" "Normal" "unrelated kwinrc key preserved"
assert_eq "$(ini_get "$H1/.config/kwinrc" org.kde.kdecoration2 ButtonsOnRight)" "" "kwinrc right buttons cleared"
assert_grep "$SANDBOX/log/apply.log" "dock.height = 52" "Unity Classic layout sets dock.height = 52"
assert_grep "$SANDBOX/log/apply.log" "org.ambiance.unity.globalmenu" "Default --menu-mode both retains Unity top-panel Global Menu alongside LIM"
assert_eq "$(ini_get "$H1/.config/gtk-3.0/settings.ini" Settings gtk-modules)" "colorreload-gtk-module:window-decorations-gtk-module" "GTK3 conflicting appmenu module removed"
assert_eq "$(ini_get "$H1/.config/gtk-3.0/settings.ini" Settings gtk-decoration-layout)" "close,minimize,maximize:" "GTK3 decoration layout set"
assert_eq "$(ini_get "$H1/.config/gtk-4.0/settings.ini" Settings gtk-decoration-layout)" "close,minimize,maximize:" "GTK4 decoration layout set"
assert_grep "$H1/.config/gtk-3.0/gtk.css" "unity-ambiance --lim GTK preset" "GTK3 CSS preset imported"
assert_grep "$H1/.config/gtk-3.0/gtk.css" "@import 'colors.css';" "GTK3 existing colors import preserved"
assert_grep "$H1/.config/gtk-3.0/gtk.css" "$H1/.local/share/unity-ambiance/gtk/UnityAmbiance-Dark/gtk-3.0.css" "GTK3 imports dark preset"
assert_grep "$H1/.config/gtk-4.0/gtk.css" "unity-ambiance --lim GTK preset" "GTK4 CSS preset imported"
assert_grep "$H1/.config/gtk-4.0/gtk.css" "@import 'colors.css';" "GTK4 existing colors import preserved"
assert_eq "$(ini_get "$H1/.config/kdeglobals" General ColorScheme)" "UnityAmbiance-Dark" "--lim combined with --apply dark selects dark scheme"
assert_grep "$H1/.local/share/plasma/desktoptheme/UnityAmbiance/sentinel.txt" "legacy sentinel" "legacy UnityAmbiance untouched by --lim"

lim_backup="$(python3 - "$H1/.local/share/unity-ambiance/install-manifest.json" <<'PY'
import json, sys
print(json.load(open(sys.argv[1], encoding="utf-8"))["preInstallBackup"])
PY
)"
run_script "$H1" restore.sh "$lim_backup" >"$SANDBOX/log/lim-restore.out" 2>&1 || { cat "$SANDBOX/log/lim-restore.out" >&2; fail "restore after --lim failed"; }
assert_absent "$H1/.local/share/unity-ambiance"
assert_absent "$H1/.config/plasma-workspace/env/unity-ambiance.sh"
assert_absent "$H1/.config/environment.d/90-unity-ambiance.conf"
assert_absent "$H1/.config/kdecoration_unityambiancerc"
assert_absent "$H1/.local/share/kwin/scripts/unity-ambiance-tiling"
assert_absent "$H1/.local/share/locale/de/LC_MESSAGES/unityambiancedecoration.mo"
assert_eq "$(ini_get "$H1/.config/kwinrc" org.kde.kdecoration2 library)" "materialdecoration" "restore returns kwinrc library to materialdecoration"
assert_eq "$(ini_get "$H1/.config/kwinrc" org.kde.kdecoration2 theme)" "Material" "restore returns kwinrc theme to Material"
assert_eq "$(ini_get "$H1/.config/kwinrc" org.kde.kdecoration2 ButtonsOnLeft)" "MNE" "restore returns left buttons"
assert_eq "$(ini_get "$H1/.config/kwinrc" org.kde.kdecoration2 ButtonsOnRight)" "HFIAX" "restore returns right buttons"
assert_eq "$(ini_get "$H1/.config/gtk-3.0/settings.ini" Settings gtk-modules)" "colorreload-gtk-module:window-decorations-gtk-module:appmenu-gtk-module" "restore returns original GTK3 modules"
assert_not_grep "$H1/.config/gtk-3.0/gtk.css" "unity-ambiance --lim GTK preset" "restore removes GTK3 preset import"
assert_grep "$H1/.config/gtk-3.0/gtk.css" "@import 'colors.css';" "restore keeps original GTK3 colors import"

echo "== 1b. --lim fails cleanly without staged decoration =="
HL="$SANDBOX/home-lim-missing"
prepare_home "$HL"
if HOME="$HL" XDG_CONFIG_HOME="$HL/.config" XDG_DATA_HOME="$HL/.local/share" \
    UNITY_AMBIANCE_SANDBOX=1 UNITY_AMBIANCE_BACKUP_ROOT="$SANDBOX/backups-lim-missing" \
    UNITY_AMBIANCE_DECORATION_STAGE="$SANDBOX/no-such-stage" \
    STUB_LOG="$SANDBOX/log/apply.log" PATH="$SANDBOX/bin:$PATH" \
    "$PROJECT_ROOT/scripts/install.sh" --lim --skip-validation >"$SANDBOX/log/lim-missing.out" 2>&1; then
  fail "--lim should fail when decoration staging is missing"
fi
assert_grep "$SANDBOX/log/lim-missing.out" "Decoration staging file missing" "--lim reports missing staged plugin"
assert_absent "$SANDBOX/backups-lim-missing"
assert_absent "$HL/.config/plasma-workspace/env/unity-ambiance.sh"

echo "== 2. install --apply light (config fallback, no layout) =="
H2="$SANDBOX/home-light"
prepare_home "$H2"
: >"$SANDBOX/log/apply.log"
run_install "$H2" --apply light >"$SANDBOX/log/install-light.out" 2>&1 || { cat "$SANDBOX/log/install-light.out" >&2; fail "install --apply light failed"; }
pass "install.sh --apply light exited 0"
assert_file "$H2/.local/share/color-schemes/UnityAmbiance.colors"
cmp -s "$PROJECT_ROOT/colors/UnityAmbiance.colors" "$H2/.local/share/color-schemes/UnityAmbiance.colors" || fail "light colour scheme copy differs"
pass "light colour scheme installed from project"
assert_file "$H2/.local/share/color-schemes/UnityAmbiance-Dark.colors"
assert_dir "$H2/.local/share/plasma/desktoptheme/UnityAmbiance6"
assert_dir "$H2/.local/share/plasma/desktoptheme/UnityAmbiance6-Dark"
assert_eq "$(find "$H2/.local/share/plasma/desktoptheme/UnityAmbiance6" -name '*.svgz' | wc -l)" "56" "light Plasma style has 56 SVGZ files"
assert_dir "$H2/.config/Kvantum/UnityAmbiance"
assert_dir "$H2/.local/share/plasma/look-and-feel/org.ambiance.unity.desktop"
assert_dir "$H2/.local/share/plasma/look-and-feel/org.ambiance.unitydark.desktop"
assert_dir "$H2/.local/share/plasma/layout-templates/org.ambiance.unity.classic"
assert_dir "$H2/.local/share/plasma/layout-templates/org.ambiance.modern"
assert_dir "$H2/.local/share/wallpapers/UnityAmbiance"
assert_file "$H2/.local/share/unity-ambiance/install-manifest.json"

assert_eq "$(ini_get "$H2/.config/kdeglobals" General ColorScheme)" "UnityAmbiance" "kdeglobals ColorScheme=UnityAmbiance"
assert_eq "$(ini_get "$H2/.config/kdeglobals" KDE widgetStyle)" "kvantum" "kdeglobals widgetStyle=kvantum"
assert_eq "$(ini_get "$H2/.config/kdeglobals" Icons Theme)" "UnityAmbiance" "kdeglobals Icons Theme=UnityAmbiance"
assert_file "$H2/.local/share/icons/UnityAmbiance/index.theme"
assert_grep "$H2/.local/share/icons/UnityAmbiance/index.theme" "FollowsColorScheme=true" "UnityAmbiance icon theme enables FollowsColorScheme"
assert_eq "$(ini_get "$H2/.config/kdedefaults/kdeglobals" KDE widgetStyle)" "kvantum" "kdedefaults synced widgetStyle=kvantum"
assert_eq "$(ini_get "$H2/.config/kdedefaults/plasmarc" Theme name)" "UnityAmbiance6" "kdedefaults synced Plasma style"
assert_eq "$(ini_get "$H2/.config/kdeglobals" KDE LookAndFeelPackage)" "org.ambiance.unity.desktop" "LookAndFeelPackage marker applied"
assert_grep "$H2/.config/kdeglobals" "CustomUserKey=keep-me" "unrelated kdeglobals key preserved"
assert_eq "$(ini_get "$H2/.config/plasmarc" Theme name)" "UnityAmbiance6" "plasmarc Theme=UnityAmbiance6"
assert_eq "$(ini_get "$H2/.config/plasmarc" Wallpaper Image)" "UnityAmbiance" "plasmarc Wallpaper Image=UnityAmbiance"
assert_eq "$(ini_get "$H2/.config/Kvantum/kvantum.kvconfig" General theme)" "UnityAmbiance" "Kvantum theme=UnityAmbiance"
assert_absent "$H2/.config/kvantum"
pass "lowercase kvantum config path is not created"
assert_eq "$(ini_get "$H2/.config/ksplashrc" KSplash Theme)" "org.ambiance.unity.desktop" "ksplashrc splash theme set"
assert_eq "$(ini_get "$H2/.config/kcminputrc" Mouse cursorTheme)" "Yaru" "kcminputrc cursorTheme=Yaru"

assert_grep "$H2/.config/plasma-org.kde.plasma.desktop-appletsrc" "# sentinel: existing user panels" "panel layout unchanged without --layout"
assert_not_grep "$SANDBOX/log/apply.log" "unity-ambiance-layout-check" "qdbus6 layout API not invoked without --layout"
assert_grep "$SANDBOX/log/apply.log" "plasma-apply-colorscheme UnityAmbiance" "colourscheme helper attempted before fallback"
assert_grep "$SANDBOX/log/apply.log" "plasma-apply-wallpaperimage" "wallpaper helper attempted"

pre_backup="$(python3 - "$H2/.local/share/unity-ambiance/install-manifest.json" <<'PY'
import json, sys
print(json.load(open(sys.argv[1], encoding="utf-8"))["preInstallBackup"])
PY
)"
pass "install manifest references pre-install backup"
[[ -f "$pre_backup/manifest.json" ]] || fail "pre-install backup manifest missing: $pre_backup"
assert_eq "$(python3 - "$pre_backup/manifest.json" "$H2/.config/plasma-org.kde.plasma.desktop-appletsrc" <<'PY'
import json, sys
m = json.load(open(sys.argv[1], encoding="utf-8"))
paths = {e["path"] for e in m["entries"]}
print("yes" if sys.argv[2] in paths else "no")
PY
)" "yes" "pre-install backup includes plasma appletsrc"
assert_grep "$H2/.local/share/plasma/desktoptheme/UnityAmbiance/sentinel.txt" "legacy sentinel" "legacy UnityAmbiance untouched by install"
[[ -f "$H2/.local/share/color-schemes/UnityAmbiance.colors" ]] || fail "installed colour scheme missing"

echo "== 3. restore pre-install backup (rollback) =="
run_script "$H2" restore.sh "$pre_backup" --dry-run >"$SANDBOX/log/restore-dry.out" 2>&1 || fail "restore --dry-run failed"
assert_grep "$SANDBOX/log/restore-dry.out" "restore " "restore --dry-run reports plan"
[[ -f "$H2/.local/share/plasma/desktoptheme/UnityAmbiance6/metadata.json" ]] || fail "dry-run should not remove installed files"
run_script "$H2" restore.sh "$pre_backup" >"$SANDBOX/log/restore.out" 2>&1 || { cat "$SANDBOX/log/restore.out" >&2; fail "restore failed"; }
assert_absent "$H2/.local/share/plasma/desktoptheme/UnityAmbiance6"
assert_absent "$H2/.local/share/plasma/look-and-feel/org.ambiance.unity.desktop"
assert_absent "$H2/.config/Kvantum/UnityAmbiance"
assert_absent "$H2/.local/share/unity-ambiance"
assert_grep "$H2/.local/share/color-schemes/UnityAmbiance.colors" "preexisting light colour scheme sentinel" "pre-existing colour scheme restored"
assert_eq "$(ini_get "$H2/.config/kdeglobals" General ColorScheme)" "BreezeDark" "kdeglobals restored"
assert_eq "$(ini_get "$H2/.config/kdeglobals" KDE widgetStyle)" "Breeze" "widgetStyle restored"
assert_eq "$(ini_get "$H2/.config/Kvantum/kvantum.kvconfig" General theme)" "Xen" "Kvantum theme restored to Xen"
assert_eq "$(ini_get "$H2/.config/ksplashrc" KSplash Theme)" "None" "splash theme restored to None"
assert_grep "$H2/.config/plasma-org.kde.plasma.desktop-appletsrc" "# sentinel: existing user panels" "panels untouched after restore"
assert_grep "$H2/.local/share/plasma/desktoptheme/UnityAmbiance/sentinel.txt" "legacy sentinel" "legacy UnityAmbiance still untouched after restore"

echo "== 4. install dark + explicit layout, then uninstall =="
H3="$SANDBOX/home-dark"
prepare_home "$H3"
: >"$SANDBOX/log/apply.log"
run_install "$H3" --apply dark --layout unity-classic --skip-validation >"$SANDBOX/log/install-dark.out" 2>&1 || { cat "$SANDBOX/log/install-dark.out" >&2; fail "install --apply dark --layout unity-classic failed"; }
pass "install.sh --apply dark --layout unity-classic exited 0"
assert_eq "$(ini_get "$H3/.config/kdeglobals" General ColorScheme)" "UnityAmbiance-Dark" "dark ColorScheme applied"
assert_eq "$(ini_get "$H3/.config/kdeglobals" KDE widgetStyle)" "kvantum" "dark widgetStyle=kvantum selected for live Kvantum theme reload"
assert_eq "$(ini_get "$H3/.config/kdeglobals" Icons Theme)" "UnityAmbiance-Dark" "dark FollowsColorScheme icon theme selected"
assert_eq "$(ini_get "$H3/.config/kdedefaults/kdeglobals" KDE widgetStyle)" "kvantum" "kdedefaults synced widgetStyle=kvantum"
assert_eq "$(ini_get "$H3/.config/plasmarc" Theme name)" "UnityAmbiance6-Dark" "dark Plasma style selected"
assert_eq "$(ini_get "$H3/.config/Kvantum/kvantum.kvconfig" General theme)" "UnityAmbiance-Dark" "UnityAmbiance-Dark Kvantum theme selected"
assert_eq "$(ini_get "$H3/.config/ksplashrc" KSplash Theme)" "org.ambiance.unitydark.desktop" "dark splash selected"
assert_eq "$(ini_get "$H3/.config/plasmarc" Wallpaper Image)" "UnityAmbiance-Dark" "dark wallpaper selected"
assert_grep "$SANDBOX/log/apply.log" "unity-ambiance-layout-check" "layout API called only with explicit --layout"
assert_grep "$SANDBOX/log/apply.log" 'topPanel.location = "top"' "Unity Classic layout script submitted"
assert_grep "$SANDBOX/log/apply.log" 'org.ambiance.unity.globalmenu' "Non-LIM layout retains top-panel Unity global menu"
assert_grep "$SANDBOX/log/apply.log" 'org.ambiance.unity.session' "Unity Classic layout includes Unity Session Indicator on top bar"
assert_grep "$SANDBOX/log/apply.log" 'dock.height = 52' "Non-LIM layout sets dock.height = 52"
layout_backup="$(find "$SANDBOX/backups" -mindepth 1 -maxdepth 1 -type d -name '20??-??-??_??-??-??*' -printf '%T@ %p\n' | sort -nr | head -n1 | cut -d' ' -f2-)"
[[ -f "$layout_backup/manifest.json" ]] || fail "latest backup manifest missing"
assert_eq "$(python3 - "$layout_backup/manifest.json" <<'PY'
import json, sys
print(json.load(open(sys.argv[1], encoding="utf-8"))["action"])
PY
)" "layout-unity-classic" "layout step created its own backup with action label"

run_script "$H3" uninstall.sh --dry-run >"$SANDBOX/log/uninstall-dry.out" 2>&1 || fail "uninstall --dry-run failed"
[[ -f "$H3/.local/share/unity-ambiance/install-manifest.json" ]] || fail "uninstall --dry-run must not remove state"
run_script "$H3" uninstall.sh >"$SANDBOX/log/uninstall.out" 2>&1 || { cat "$SANDBOX/log/uninstall.out" >&2; fail "uninstall failed"; }
assert_absent "$H3/.local/share/plasma/desktoptheme/UnityAmbiance6-Dark"
assert_absent "$H3/.local/share/plasma/look-and-feel/org.ambiance.unitydark.desktop"
assert_absent "$H3/.config/Kvantum/UnityAmbiance-Dark"
assert_absent "$H3/.local/share/wallpapers/UnityAmbiance-Dark"
assert_absent "$H3/.local/share/unity-ambiance"
assert_grep "$H3/.local/share/color-schemes/UnityAmbiance.colors" "preexisting light colour scheme sentinel" "pre-existing colour scheme restored by uninstall"
assert_eq "$(ini_get "$H3/.config/kdeglobals" General ColorScheme)" "BreezeDark" "uninstall restores ColorScheme key"
assert_eq "$(ini_get "$H3/.config/kdeglobals" KDE widgetStyle)" "Breeze" "uninstall restores widgetStyle key"
assert_eq "$(ini_get "$H3/.config/kdeglobals" KDE LookAndFeelPackage)" "org.kde.breezedark.desktop" "uninstall restores LookAndFeelPackage key"
assert_eq "$(ini_get "$H3/.config/kdeglobals" Icons Theme)" "breeze-dark" "uninstall restores Icons Theme key"
assert_eq "$(ini_get "$H3/.config/plasmarc" Theme name)" "default" "uninstall restores plasmarc Theme key"
assert_eq "$(ini_get "$H3/.config/plasmarc" Wallpaper Image)" "" "uninstall removes absent-before Wallpaper key"
assert_eq "$(ini_get "$H3/.config/Kvantum/kvantum.kvconfig" General theme)" "Xen" "uninstall restores Kvantum theme"
assert_eq "$(ini_get "$H3/.config/ksplashrc" KSplash Theme)" "None" "uninstall restores splash theme"
assert_eq "$(ini_get "$H3/.config/kcminputrc" Mouse cursorTheme)" "breeze_cursors" "uninstall restores cursor theme"
assert_grep "$H3/.config/kdeglobals" "CustomUserKey=keep-me" "uninstall preserves unrelated user config keys"
assert_grep "$H3/.local/share/plasma/desktoptheme/UnityAmbiance/sentinel.txt" "legacy sentinel" "uninstall leaves legacy UnityAmbiance untouched"
[[ -d "$SANDBOX/backups" ]] || fail "backups directory was removed by uninstall"
pass "uninstall preserved kde-backups/"

echo "== 4b. --lim install then uninstall.sh restore =="
H3L="$SANDBOX/home-lim-uninstall"
prepare_home "$H3L"
: >"$SANDBOX/log/apply.log"
run_install "$H3L" --apply dark --lim --skip-validation >"$SANDBOX/log/lim-uninst-in.out" 2>&1 || { cat "$SANDBOX/log/lim-uninst-in.out" >&2; fail "install --apply dark --lim for uninstall test failed"; }
run_script "$H3L" uninstall.sh >"$SANDBOX/log/lim-uninst.out" 2>&1 || { cat "$SANDBOX/log/lim-uninst.out" >&2; fail "uninstall after --lim failed"; }
assert_absent "$H3L/.local/share/unity-ambiance"
assert_absent "$H3L/.config/plasma-workspace/env/unity-ambiance.sh"
assert_absent "$H3L/.config/kdecoration_unityambiancerc"
assert_eq "$(ini_get "$H3L/.config/kwinrc" org.kde.kdecoration2 library)" "materialdecoration" "uninstall restores kwinrc library"
assert_eq "$(ini_get "$H3L/.config/kwinrc" org.kde.kdecoration2 theme)" "Material" "uninstall restores kwinrc theme"
assert_eq "$(ini_get "$H3L/.config/kwinrc" org.kde.kdecoration2 ButtonsOnLeft)" "MNE" "uninstall restores left buttons"
assert_eq "$(ini_get "$H3L/.config/kwinrc" org.kde.kdecoration2 ButtonsOnRight)" "HFIAX" "uninstall restores right buttons"
assert_not_grep "$H3L/.config/gtk-3.0/gtk.css" "unity-ambiance --lim GTK preset" "uninstall removes GTK3 preset import"
assert_grep "$H3L/.config/gtk-3.0/gtk.css" "@import 'colors.css';" "uninstall keeps original GTK3 colors import"

echo "== 5. Classic Backlit style, custom Accent colour, Unity 2x2 workspaces & Legacy style =="
H5="$SANDBOX/home-options"
prepare_home "$H5"
cat >>"$H5/.config/plasma-org.kde.plasma.desktop-appletsrc" <<'EOF'

[Containments][508][Applets][509]
immutability=1
plugin=com.github.antroids.application-title-bar

[Containments][508][Applets][509][Configuration][Appearance]
overrideElementsMaximized=true
widgetElements=windowTitle,spacer
widgetElementsMaximized=windowCloseButton,windowMaximizeButton,windowMinimizeButton,windowTitle
EOF
: >"$SANDBOX/log/apply.log"
run_install "$H5" --apply dark --style classic --button-style modern --button-position left --accent blue --unity-workspaces --lim --skip-validation >"$SANDBOX/log/options.out" 2>&1 \
  || { cat "$SANDBOX/log/options.out" >&2; fail "install --style classic --button-style modern --accent blue --unity-workspaces failed"; }
pass "install.sh --apply dark --style classic --button-style modern --accent blue --unity-workspaces exited 0"
assert_dir "$H5/.local/share/plasma/desktoptheme/UnityAmbiance6-Classic"
assert_dir "$H5/.local/share/plasma/desktoptheme/UnityAmbiance6-Classic-Dark"
assert_dir "$H5/.local/share/plasma/look-and-feel/org.ambiance.unityclassicdark.desktop"
assert_dir "$H5/.local/share/plasma/plasmoids/org.ambiance.unity.workspaceswitcher"
assert_dir "$H5/.local/share/plasma/plasmoids/org.ambiance.unity.globalmenu"
assert_dir "$H5/.local/share/plasma/plasmoids/org.ambiance.unity.session"
assert_file "$H5/.local/share/applications/unity-ambiance-configurator.desktop"
assert_file "$H5/.local/share/icons/hicolor/scalable/apps/unity-ambiance-configurator.svg"
assert_file "$H5/.local/share/unity-ambiance/qt6/qml/org/ambiance/unity/globalmenu/libunityglobalmenuplugin.so"
assert_grep "$H5/.config/plasma-workspace/env/unity-ambiance.sh" "QML_IMPORT_PATH" "env script exports QML_IMPORT_PATH"
assert_dir "$H5/.local/share/aurorae/themes/UnityAmbiance"
assert_dir "$H5/.local/share/aurorae/themes/UnityAmbiance-Modern"
assert_eq "$(ini_get "$H5/.config/plasmarc" Theme name)" "UnityAmbiance6-Classic-Dark" "--style classic selects UnityAmbiance6-Classic-Dark"
assert_eq "$(ini_get "$H5/.config/kdeglobals" KDE LookAndFeelPackage)" "org.ambiance.unityclassicdark.desktop" "--style classic selects Classic Dark Global Theme"
assert_eq "$(ini_get "$H5/.config/kdecoration_unityambiancerc" Windeco UnityButtonStyle)" "ButtonModernFlat" "--button-style modern selects ButtonModernFlat"
assert_grep "$H5/.config/plasma-org.kde.plasma.desktop-appletsrc" "widgetElementsMaximized=windowCloseButton,windowMinimizeButton,windowMaximizeButton,windowTitle" "top-panel Application Title Bar maximized button order fixed to Close,Minimize,Maximize"
assert_grep "$H5/.config/plasma-org.kde.plasma.desktop-appletsrc" "widgetButtonsAuroraeTheme=UnityAmbiance-Modern" "top-panel Application Title Bar switched to unblurred UnityAmbiance-Modern SVG buttons"
assert_eq "$(ini_get "$H5/.config/kdeglobals" General AccentColor)" "30,120,214" "--accent blue sets kdeglobals AccentColor=30,120,214"
assert_eq "$(ini_get "$H5/.config/kdedefaults/kdeglobals" General AccentColor)" "30,120,214" "--accent blue syncs kdedefaults AccentColor"
assert_grep "$H5/.config/Kvantum/UnityAmbiance/UnityAmbianceDark.kvconfig" "#1e78d6" "--accent blue re-tints Kvantum Dark config"
assert_grep "$H5/.local/share/unity-ambiance/gtk/UnityAmbiance-Dark/gtk-3.0.css" "#1e78d6" "--accent blue re-tints GTK3 Dark CSS"
assert_eq "$(ini_get "$H5/.config/kwinrc" Desktops Number)" "4" "--unity-workspaces configures 4 virtual desktops"
assert_eq "$(ini_get "$H5/.config/kwinrc" Desktops Rows)" "2" "--unity-workspaces configures 2x2 grid rows=2"
assert_eq "$(ini_get "$H5/.config/kwinrc" Plugins overviewEnabled)" "true" "--unity-workspaces enables KWin 6.7 Overview/Grid View plugin"
assert_eq "$(ini_get "$H5/.config/kwinrc" Plugins gridviewEnabled)" "true" "--unity-workspaces enables KWin Grid View"

# Switch to --style legacy (uses pre-existing ~/.local/share/plasma/desktoptheme/UnityAmbiance without modifying it)
run_script "$H5" apply-theme.sh dark --style legacy --accent orange --no-backup >"$SANDBOX/log/legacy.out" 2>&1 \
  || { cat "$SANDBOX/log/legacy.out" >&2; fail "apply-theme.sh dark --style legacy failed"; }
assert_eq "$(ini_get "$H5/.config/plasmarc" Theme name)" "UnityAmbiance" "--style legacy selects pre-existing UnityAmbiance Plasma Style"
assert_eq "$(ini_get "$H5/.config/kdeglobals" General AccentColor)" "" "--accent orange clears custom AccentColor override"
assert_grep "$H5/.local/share/plasma/desktoptheme/UnityAmbiance/sentinel.txt" "legacy sentinel" "--style legacy never modifies pre-existing UnityAmbiance directory"

# Re-apply blue accent then verify uninstall rolls back AccentColor, top-panel button order and 2x2 workspace settings
run_script "$H5" apply-theme.sh dark --style classic --accent blue --no-backup >/dev/null 2>&1
run_script "$H5" uninstall.sh >"$SANDBOX/log/options-uninst.out" 2>&1 \
  || { cat "$SANDBOX/log/options-uninst.out" >&2; fail "uninstall after --style classic/--accent/--unity-workspaces failed"; }
assert_absent "$H5/.local/share/plasma/desktoptheme/UnityAmbiance6-Classic-Dark"
assert_absent "$H5/.local/share/plasma/plasmoids/org.ambiance.unity.workspaceswitcher"
assert_absent "$H5/.local/share/plasma/plasmoids/org.ambiance.unity.globalmenu"
assert_absent "$H5/.local/share/plasma/plasmoids/org.ambiance.unity.session"
assert_absent "$H5/.local/share/applications/unity-ambiance-configurator.desktop"
assert_absent "$H5/.local/share/icons/hicolor/scalable/apps/unity-ambiance-configurator.svg"
assert_absent "$H5/.local/share/unity-ambiance/qt6/qml/org/ambiance/unity/globalmenu/libunityglobalmenuplugin.so"
assert_absent "$H5/.local/share/aurorae/themes/UnityAmbiance-Modern"
assert_grep "$H5/.config/plasma-org.kde.plasma.desktop-appletsrc" "widgetElementsMaximized=windowCloseButton,windowMaximizeButton,windowMinimizeButton,windowTitle" "uninstall restores original Application Title Bar maximized order"
assert_eq "$(ini_get "$H5/.config/kdeglobals" General AccentColor)" "" "uninstall removes AccentColor added during install"
assert_eq "$(ini_get "$H5/.config/kwinrc" Desktops Rows)" "" "uninstall restores KWin Desktops/Rows"
assert_eq "$(ini_get "$H5/.config/plasmarc" Theme name)" "default" "uninstall restores plasmarc Theme=default"
assert_grep "$H5/.local/share/plasma/desktoptheme/UnityAmbiance/sentinel.txt" "legacy sentinel" "uninstall preserves legacy UnityAmbiance after --style legacy"

echo "== 5b. Neutral buttons & Global Menu / LIM mode combinations =="
H5M="$SANDBOX/home-modes"
prepare_home "$H5M"
: >"$SANDBOX/log/apply.log"
run_install "$H5M" --apply dark --lim --no-button-accent --menu-mode lim --lim-visibility active-only --hide-lim-maximized --layout unity-classic --skip-validation >"$SANDBOX/log/modes-lim.out" 2>&1 \
  || { cat "$SANDBOX/log/modes-lim.out" >&2; fail "install --no-button-accent --menu-mode lim failed"; }
assert_eq "$(ini_get "$H5M/.config/kwinrc" org.kde.kdecoration2 library)" "org.ambiance.unity.neutral.decoration" "--no-button-accent selects neutral decoration plugin"
assert_eq "$(ini_get "$H5M/.config/kwinrc" org.kde.kdecoration2 theme)" "Unity Ambiance Neutral" "--no-button-accent selects neutral decoration theme"
assert_eq "$(ini_get "$H5M/.config/kdecoration_unityambiancerc" Windeco CloseButtonUsesAccent)" "false" "--no-button-accent sets CloseButtonUsesAccent=false"
assert_eq "$(ini_get "$H5M/.config/kdecoration_unityambiancerc" Windeco HideApplicationMenu)" "false" "--menu-mode lim keeps LIM enabled"
assert_eq "$(ini_get "$H5M/.config/kdecoration_unityambiancerc" Windeco HideMenuWhenMaximized)" "true" "--hide-lim-maximized sets HideMenuWhenMaximized=true"
assert_eq "$(ini_get "$H5M/.config/kdecoration_unityambiancerc" Windeco MenuActiveWindowOnly)" "true" "--lim-visibility active-only sets MenuActiveWindowOnly=true"
assert_eq "$(ini_get "$H5M/.config/kdecoration_unityambiancerc" Windeco MenuAlwaysShow)" "true" "--lim-visibility active-only sets MenuAlwaysShow=true"
assert_not_grep "$SANDBOX/log/apply.log" "org.kde.plasma.appmenu" "--menu-mode lim omits top-panel Global Menu"
assert_grep "$H5M/.config/gtk-3.0/gtk.css" "neutral-buttons.css" "--no-button-accent imports neutral GTK3 button override"
assert_grep "$H5M/.config/gtk-4.0/gtk.css" "neutral-buttons.css" "--no-button-accent imports neutral GTK4 button override"

# Reconfigure to Global Menu only + Light mode (verifying Light/Dark GTK switch too)
: >"$SANDBOX/log/apply.log"
run_script "$H5M" apply-theme.sh light --menu-mode global --no-backup >"$SANDBOX/log/modes-global.out" 2>&1 \
  || { cat "$SANDBOX/log/modes-global.out" >&2; fail "apply-theme.sh light --menu-mode global failed"; }
assert_eq "$(ini_get "$H5M/.config/kdecoration_unityambiancerc" Windeco HideApplicationMenu)" "true" "--menu-mode global hides titlebar LIM"
assert_eq "$(ini_get "$H5M/.config/gtk-3.0/settings.ini" Settings gtk-application-prefer-dark-theme)" "false" "apply-theme light switches GTK3 dark preference to false"
assert_grep "$H5M/.config/gtk-4.0/gtk.css" "UnityAmbiance/gtk-4.0.css" "apply-theme light switches GTK4 preset to Light"

run_script "$H5M" uninstall.sh >"$SANDBOX/log/modes-uninst.out" 2>&1 || fail "uninstall after neutral/modes failed"
assert_eq "$(ini_get "$H5M/.config/kwinrc" org.kde.kdecoration2 library)" "materialdecoration" "uninstall restores kwinrc library from neutral decoration"
assert_not_grep "$H5M/.config/gtk-3.0/gtk.css" "neutral-buttons.css" "uninstall removes neutral GTK3 override"

echo "== 5c. Unity LIM + Maximized-Only Global Menu (unity-lim) =="
H5U="$SANDBOX/home-unity-lim"
prepare_home "$H5U"
cat >>"$H5U/.config/plasma-org.kde.plasma.desktop-appletsrc" <<'EOF'

[Containments][508][Applets][510]
immutability=1
plugin=org.kde.plasma.appmenu

[Containments][508][Applets][510][Configuration][Appearance]
compactView=true
EOF
: >"$SANDBOX/log/apply.log"
run_install "$H5U" --apply dark --lim --menu-mode unity-lim --skip-validation >"$SANDBOX/log/unity-lim.out" 2>&1 \
  || { cat "$SANDBOX/log/unity-lim.out" >&2; fail "install --menu-mode unity-lim failed"; }
assert_eq "$(ini_get "$H5U/.config/kdecoration_unityambiancerc" Windeco HideApplicationMenu)" "false" "--menu-mode unity-lim keeps LIM enabled"
assert_eq "$(ini_get "$H5U/.config/kdecoration_unityambiancerc" Windeco MenuAlwaysShow)" "true" "--menu-mode unity-lim sets LIM always visible"
assert_eq "$(ini_get "$H5U/.config/kdecoration_unityambiancerc" Windeco HideMenuWhenMaximized)" "true" "--menu-mode unity-lim hides titlebar LIM when maximized"
assert_grep "$H5U/.config/plasma-org.kde.plasma.desktop-appletsrc" "plugin=org.ambiance.unity.globalmenu" "--menu-mode unity-lim upgrades appmenu slot to org.ambiance.unity.globalmenu"
assert_grep "$H5U/.config/plasma-org.kde.plasma.desktop-appletsrc" "visibilityMode=1" "--menu-mode unity-lim sets Global Menu visibilityMode=1 (maximized only)"
assert_grep "$H5U/.config/plasma-org.kde.plasma.desktop-appletsrc" "compactView=false" "--menu-mode unity-lim ensures horizontal Global Menu bar"
run_script "$H5U" uninstall.sh >"$SANDBOX/log/unity-lim-uninst.out" 2>&1 || fail "uninstall after unity-lim failed"
assert_grep "$H5U/.config/plasma-org.kde.plasma.desktop-appletsrc" "plugin=org.kde.plasma.appmenu" "uninstall restores original org.kde.plasma.appmenu plugin"
assert_grep "$H5U/.config/plasma-org.kde.plasma.desktop-appletsrc" "compactView=true" "uninstall restores original compactView=true"

echo "== 5d. KDE Breeze base (--theme-base breeze) =="
H5B="$SANDBOX/home-breeze"
prepare_home "$H5B"
cat >>"$H5B/.config/plasma-org.kde.plasma.desktop-appletsrc" <<'EOF'

[Containments][511][Applets][512]
plugin=org.kde.plasma.kickerdash

[Containments][511][Applets][512][Configuration][General]
icon=start-here

[Containments][511][Applets][513]
plugin=com.github.antroids.application-title-bar

[Containments][511][Applets][513][Configuration][Appearance]
widgetButtonsIconsTheme=2
widgetButtonsAuroraeTheme=UnityAmbiance-Modern

[Containments][511][Applets][514]
plugin=org.ambiance.unity.workspaceswitcher
EOF
: >"$SANDBOX/log/apply.log"
run_install "$H5B" --apply dark --theme-base breeze --lim --menu-mode unity-lim --skip-validation >"$SANDBOX/log/breeze.out" 2>&1 \
  || { cat "$SANDBOX/log/breeze.out" >&2; fail "install --theme-base breeze failed"; }
assert_eq "$(ini_get "$H5B/.config/kdeglobals" General ColorScheme)" "BreezeDark" "breeze dark selects BreezeDark ColorScheme"
assert_eq "$(ini_get "$H5B/.config/kdeglobals" KDE widgetStyle)" "Breeze" "breeze dark selects widgetStyle=Breeze"
assert_eq "$(ini_get "$H5B/.config/kdeglobals" Icons Theme)" "breeze-dark" "breeze dark selects breeze-dark icons"
assert_eq "$(ini_get "$H5B/.config/kcminputrc" Mouse cursorTheme)" "breeze_cursors" "breeze dark selects breeze_cursors"
assert_eq "$(ini_get "$H5B/.config/kdecoration_unityambiancerc" Windeco UnityButtonStyle)" "ButtonBreeze" "breeze base sets UnityButtonStyle=ButtonBreeze"
assert_eq "$(ini_get "$H5B/.config/kdecoration_unityambiancerc" Windeco TitleBarStyle)" "TitleBarSystemColors" "breeze base sets TitleBarStyle=TitleBarSystemColors"
assert_eq "$(ini_get "$H5B/.config/gtk-3.0/settings.ini" Settings gtk-theme-name)" "Breeze" "breeze base sets GTK3 theme Breeze"
assert_grep "$H5B/.config/gtk-3.0/gtk.css" "UnityBreeze-Dark/gtk-3.0.css" "breeze dark activates UnityBreeze-Dark GTK3 preset"
assert_grep "$H5B/.config/gtk-4.0/gtk.css" "UnityBreeze-Dark/gtk-4.0.css" "breeze dark activates UnityBreeze-Dark GTK4 preset"
assert_grep "$H5B/.config/plasma-org.kde.plasma.desktop-appletsrc" "widgetButtonsIconsTheme=1" "breeze base switches Application Title Bar to native Breeze icons"
assert_grep "$H5B/.config/plasma-org.kde.plasma.desktop-appletsrc" "icon=start-here-kde-plasma" "breeze base switches Dash icon to start-here-kde-plasma"
assert_grep "$H5B/.config/plasma-org.kde.plasma.desktop-appletsrc" "tileStyle=5" "breeze base switches Workspace Switcher to System/Breeze style"

# Switch to Breeze Twilight (light-classic) and verify BreezeClassic + light GTK
run_script "$H5B" apply-theme.sh light-classic --theme-base breeze --no-backup >"$SANDBOX/log/breeze-classic.out" 2>&1 \
  || { cat "$SANDBOX/log/breeze-classic.out" >&2; fail "apply-theme.sh light-classic --theme-base breeze failed"; }
assert_eq "$(ini_get "$H5B/.config/kdeglobals" General ColorScheme)" "BreezeClassic" "breeze light-classic selects BreezeClassic ColorScheme"
assert_eq "$(ini_get "$H5B/.config/kdeglobals" Icons Theme)" "breeze" "breeze light-classic selects breeze icons"
assert_grep "$H5B/.config/gtk-4.0/gtk.css" "UnityBreeze-ClassicLight/gtk-4.0.css" "breeze light-classic activates UnityBreeze-ClassicLight GTK4 preset"

# Switch back to Ambiance base via apply-theme.sh and verify everything switches back cleanly
run_script "$H5B" apply-theme.sh dark --theme-base ambiance --button-style auto --no-backup >"$SANDBOX/log/breeze-to-ambiance.out" 2>&1 \
  || { cat "$SANDBOX/log/breeze-to-ambiance.out" >&2; fail "switch back to --theme-base ambiance failed"; }
assert_eq "$(ini_get "$H5B/.config/kdeglobals" General ColorScheme)" "UnityAmbiance-Dark" "switching back to ambiance restores UnityAmbiance-Dark ColorScheme"
assert_eq "$(ini_get "$H5B/.config/kdecoration_unityambiancerc" Windeco UnityButtonStyle)" "ButtonModernFlat" "switching back to ambiance restores ButtonModernFlat"
assert_eq "$(ini_get "$H5B/.config/kdecoration_unityambiancerc" Windeco TitleBarStyle)" "TitleBarDarkGraphite" "switching back to ambiance restores TitleBarDarkGraphite"
assert_grep "$H5B/.config/plasma-org.kde.plasma.desktop-appletsrc" "widgetButtonsIconsTheme=2" "switching back to ambiance restores Aurorae top-bar buttons"
assert_grep "$H5B/.config/plasma-org.kde.plasma.desktop-appletsrc" "icon=start-here" "switching back to ambiance restores start-here Dash icon"
assert_grep "$H5B/.config/plasma-org.kde.plasma.desktop-appletsrc" "tileStyle=1" "switching back to ambiance flat sets Workspace Switcher to Dark Graphite"

run_script "$H5B" uninstall.sh >"$SANDBOX/log/breeze-uninst.out" 2>&1 || fail "uninstall after breeze failed"
assert_eq "$(ini_get "$H5B/.config/gtk-3.0/settings.ini" Settings gtk-theme-name)" "Yaru-dark" "uninstall restores original GTK3 theme name"

# Verify uninstall directly from active Breeze base also restores original KDE keys
H5BU="$SANDBOX/home-breeze-uninst"
prepare_home "$H5BU"
python3 "$PROJECT_ROOT/scripts/kde-config-merge.py" set "$H5BU/.config/kdeglobals" General ColorScheme Catppuccin
python3 "$PROJECT_ROOT/scripts/kde-config-merge.py" set "$H5BU/.config/kdeglobals" KDE widgetStyle Fusion
python3 "$PROJECT_ROOT/scripts/kde-config-merge.py" set "$H5BU/.config/kdeglobals" Icons Theme Papirus
python3 "$PROJECT_ROOT/scripts/kde-config-merge.py" set "$H5BU/.config/kcminputrc" Mouse cursorTheme Bibata
run_install "$H5BU" --apply dark --theme-base breeze --lim --skip-validation >"$SANDBOX/log/breeze-uninst-prep.out" 2>&1 || fail "breeze install for uninstall failed"
run_script "$H5BU" uninstall.sh >"$SANDBOX/log/breeze-uninst-direct.out" 2>&1 || fail "direct breeze uninstall failed"
assert_eq "$(ini_get "$H5BU/.config/kdeglobals" General ColorScheme)" "Catppuccin" "direct breeze uninstall restores pre-install ColorScheme"
assert_eq "$(ini_get "$H5BU/.config/kdeglobals" KDE widgetStyle)" "Fusion" "direct breeze uninstall restores pre-install widgetStyle"
assert_eq "$(ini_get "$H5BU/.config/kdeglobals" Icons Theme)" "Papirus" "direct breeze uninstall restores pre-install icon theme"
assert_eq "$(ini_get "$H5BU/.config/kcminputrc" Mouse cursorTheme)" "Bibata" "direct breeze uninstall restores pre-install cursor theme"
assert_eq "$(ini_get "$H5BU/.config/gtk-3.0/settings.ini" Settings gtk-theme-name)" "Yaru-dark" "direct breeze uninstall restores pre-install GTK3 theme name"

echo "== 5b. Ubuntu 26.10 Modern layout + right-side window controls + LIM hybrid =="
HU26="$SANDBOX/home-ubuntu26"
prepare_home "$HU26"
cat >>"$HU26/.config/plasma-org.kde.plasma.desktop-appletsrc" <<'EOF'

[Containments][1]
location=3

[Containments][1][General]
AppletOrder=99;100;101;102;103

[Containments][1][Applets][99]
plugin=org.kde.plasma.icontasks

[Containments][1][Applets][99][Configuration][General]
launchers=applications:firefox.desktop,applications:org.kde.konsole.desktop,preferred://filemanager

[Containments][1][Applets][100]
plugin=org.kde.plasma.weather

[Containments][1][Applets][100][Configuration][General]
source=bbcukmet|weather|Kyiv|1234

[Containments][1][Applets][101]
plugin=org.kde.plasma.systemtray

[Containments][1][Applets][102]
plugin=org.ambiance.unity.session

[Containments][1][Applets][103]
plugin=io.github.user.fanmonitor
EOF
run_install "$HU26" --apply dark --lim --layout ubuntu-modern --menu-mode lim --button-position auto --unity-workspaces --skip-validation \
  >"$SANDBOX/log/ubuntu26.out" 2>&1 \
  || { cat "$SANDBOX/log/ubuntu26.out" >&2; fail "install --layout ubuntu-modern --lim failed"; }
assert_eq "$(ini_get "$HU26/.config/kwinrc" org.kde.kdecoration2 ButtonsOnLeft)" "" "ubuntu-modern auto clears ButtonsOnLeft"
assert_eq "$(ini_get "$HU26/.config/kwinrc" org.kde.kdecoration2 ButtonsOnRight)" "IAX" "ubuntu-modern auto puts Minimize-Maximize-Close on right"
assert_eq "$(ini_get "$HU26/.config/kwinrc" Windows BorderlessMaximizedWindows)" "false" "ubuntu-modern disables borderless top-bar merge by default"
assert_eq "$(ini_get "$HU26/.config/kdecoration_unityambiancerc" Windeco HideApplicationMenu)" "false" "ubuntu-modern --menu-mode lim enables titlebar LIM"
assert_eq "$(python3 - "$PROJECT_ROOT" <<'PY'
import importlib.util, sys
from pathlib import Path
spec = importlib.util.spec_from_file_location("ctb", Path(sys.argv[1]) / "scripts/configure-top-bar.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
print(m.sync_button_pair("windowCloseButton,windowMaximizeButton,windowMinimizeButton,windowTitle", "windowMinimizeButton", "windowMaximizeButton", "right"))
PY
)" "windowTitle,windowMinimizeButton,windowMaximizeButton,windowCloseButton" "configure-top-bar moves windowCloseButton to right side in synchronized right layout"
assert_eq "$(ini_get "$HU26/.config/kwinrc" Windows Placement)" "Centered" "ubuntu-modern sets Centered new window placement"
assert_eq "$(ini_get "$HU26/.config/gtk-3.0/settings.ini" Settings gtk-decoration-layout)" ":minimize,maximize,close" "ubuntu-modern syncs GTK3 buttons to right"
assert_eq "$(ini_get "$HU26/.config/gtk-4.0/settings.ini" Settings gtk-decoration-layout)" ":minimize,maximize,close" "ubuntu-modern syncs GTK4 buttons to right"
assert_grep "$SANDBOX/log/apply.log" "topPanel.height = 26" "ubuntu-modern sets 26 px top panel"
assert_grep "$SANDBOX/log/apply.log" "dock.height = 56" "ubuntu-modern sets 56 px left dock"
assert_grep "$SANDBOX/log/apply.log" "view-app-grid-symbolic" "ubuntu-modern places Show Apps grid icon at dock bottom"
assert_grep "$SANDBOX/log/apply.log" "applications:firefox.desktop" "apply-layout preserves pinned taskbar launchers"
assert_grep "$SANDBOX/log/apply.log" 'tasks.writeConfig("launchers", _preservedLaunchers)' "apply-layout writes preserved launchers onto new icontasks widget"
assert_grep "$SANDBOX/log/apply.log" "org.kde.plasma.weather" "apply-layout preserves custom top-bar plasmoid plugin ID"
assert_grep "$SANDBOX/log/apply.log" "bbcukmet|weather|Kyiv|1234" "apply-layout preserves custom top-bar plasmoid settings"
assert_grep "$SANDBOX/log/apply.log" '"plugin": "io.github.user.fanmonitor"' "apply-layout preserves trailing custom fan monitor plasmoid"
assert_grep "$SANDBOX/log/apply.log" '"slot": "end"' "apply-layout records right-end slot after session indicator"
run_script "$HU26" uninstall.sh >"$SANDBOX/log/ubuntu26-uninst.out" 2>&1 || fail "uninstall after ubuntu-modern failed"
assert_eq "$(ini_get "$HU26/.config/kwinrc" org.kde.kdecoration2 ButtonsOnLeft)" "MNE" "uninstall restores left buttons after ubuntu-modern"
assert_eq "$(ini_get "$HU26/.config/kwinrc" org.kde.kdecoration2 ButtonsOnRight)" "HFIAX" "uninstall restores right buttons after ubuntu-modern"
assert_eq "$(ini_get "$HU26/.config/gtk-3.0/settings.ini" Settings gtk-decoration-layout)" "" "uninstall removes right-side GTK3 decoration layout"

echo "== 6. backup.sh custom paths =="
H4="$SANDBOX/home-backup"
prepare_home "$H4"
printf 'custom data\n' >"$H4/custom.txt"
run_script "$H4" backup.sh --action custom-test "$H4/custom.txt" >"$SANDBOX/log/backup.out" 2>&1 || fail "backup.sh failed"
bdir="$(tail -n1 "$SANDBOX/log/backup.out")"
assert_file "$bdir/manifest.json"
assert_dir "$bdir/files"
assert_eq "$(python3 - "$bdir/manifest.json" <<'PY'
import json, sys
m=json.load(open(sys.argv[1], encoding="utf-8"))
print(m["action"], len(m["entries"]), m["entries"][0]["kind"])
PY
)" "custom-test 1 file" "backup.sh manifest records custom action and file entry"

echo "== 7. Atypical paths: symlinked launcher + HOME with spaces & apostrophe =="
H7="$SANDBOX/User 'Spaced' Home"
prepare_home "$H7"
mkdir -p "$SANDBOX/symlink bin"
ln -s "$PROJECT_ROOT/setup.sh" "$SANDBOX/symlink bin/unity-setup-link"
(
  cd /tmp
  HOME="$H7" \
  XDG_CONFIG_HOME="$H7/.config" \
  XDG_DATA_HOME="$H7/.local/share" \
  XDG_CACHE_HOME="$H7/.cache" \
  XDG_STATE_HOME="$H7/.local/state" \
  UNITY_AMBIANCE_SANDBOX=1 \
  UNITY_AMBIANCE_BACKUP_ROOT="$SANDBOX/backups-atypical" \
  UNITY_AMBIANCE_DECORATION_STAGE="$SANDBOX/decoration-stage" \
  STUB_LOG="$SANDBOX/log/atyp.log" \
  PATH="$SANDBOX/bin:$PATH" \
  "$SANDBOX/symlink bin/unity-setup-link" --apply dark --lim --no-system-lim --skip-validation
) >"$SANDBOX/log/atypical.out" 2>&1 || { cat "$SANDBOX/log/atypical.out" >&2; fail "symlinked setup with spaced/quoted HOME failed"; }
assert_file "$H7/.config/plasma-workspace/env/unity-ambiance.sh"
sh -n "$H7/.config/plasma-workspace/env/unity-ambiance.sh" || fail "generated unity-ambiance.sh has invalid quoting for spaced/apostrophe HOME"
pass "generated unity-ambiance.sh passes sh -n with spaces and apostrophe in path"
assert_grep "$H7/.local/share/unity-ambiance/install-manifest.json" "\"projectRoot\"" "install-manifest records dynamic projectRoot"
run_script "$H7" uninstall.sh >"$SANDBOX/log/atypical-uninst.out" 2>&1 || fail "uninstall with spaced/apostrophe HOME failed"
assert_absent "$H7/.local/share/unity-ambiance"

echo
printf 'Sandbox integration tests: PASS (%d assertions)\n' "$PASS_COUNT"
