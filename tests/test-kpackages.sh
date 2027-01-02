#!/usr/bin/env bash
# Install all KPackage artifacts with kpackagetool6 into isolated XDG dirs and
# assert metadata/installed tree. Never touches the real user's directories.
# SPDX-License-Identifier: MIT
set -euo pipefail

PROJECT_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
TMP="$(mktemp -d "${TMPDIR:-/tmp}/unity-ambiance-kpackages.XXXXXX")"
cleanup() { rm -rf -- "$TMP"; }
trap cleanup EXIT

mkdir -p "$TMP/home" "$TMP/config" "$TMP/data"
PASS=0
pass() { PASS=$((PASS + 1)); printf '  [ok]   %s\n' "$*"; }
fail() { printf '  [FAIL] %s\n' "$*" >&2; exit 1; }

if ! command -v kpackagetool6 >/dev/null 2>&1; then
  printf 'SKIP: kpackagetool6 not installed\n'
  exit 0
fi

install_pkg() {
  local type="$1" rel="$2"
  if HOME="$TMP/home" XDG_CONFIG_HOME="$TMP/config" XDG_DATA_HOME="$TMP/data" \
      kpackagetool6 --type "$type" --install "$PROJECT_ROOT/$rel" >"$TMP/out.log" 2>&1; then
    pass "installed $type $rel"
  else
    cat "$TMP/out.log" >&2
    fail "kpackagetool6 --install failed for $type $rel"
  fi
}

echo "== kpackagetool6 isolated package installs =="
install_pkg Plasma/Theme plasma/UnityAmbiance6
install_pkg Plasma/Theme plasma/UnityAmbiance6-Dark
install_pkg Plasma/Theme plasma/UnityAmbiance6-Classic
install_pkg Plasma/Theme plasma/UnityAmbiance6-Classic-Dark
install_pkg Plasma/LookAndFeel look-and-feel/org.ambiance.unity.desktop
install_pkg Plasma/LookAndFeel look-and-feel/org.ambiance.unitydark.desktop
install_pkg Plasma/LookAndFeel look-and-feel/org.ambiance.unityclassic.desktop
install_pkg Plasma/LookAndFeel look-and-feel/org.ambiance.unityclassicdark.desktop
install_pkg Plasma/Applet plasmoids/org.ambiance.unity.workspaceswitcher
install_pkg Plasma/Applet plasmoids/org.ambiance.unity.globalmenu
install_pkg Plasma/Applet plasmoids/org.ambiance.unity.session
install_pkg Plasma/LayoutTemplate layouts/unity-classic
install_pkg Plasma/LayoutTemplate layouts/ubuntu-modern
install_pkg Plasma/LayoutTemplate layouts/ambiance-modern

[[ -f "$TMP/data/plasma/desktoptheme/UnityAmbiance6/metadata.json" ]] || fail "light style not installed"
pass "light Plasma style installed in user data dir"
[[ -f "$TMP/data/plasma/desktoptheme/UnityAmbiance6-Dark/metadata.json" ]] || fail "dark style not installed"
pass "dark Plasma style installed in user data dir"
[[ "$(find "$TMP/data/plasma/desktoptheme/UnityAmbiance6-Dark" -name '*.svgz' | wc -l)" == "56" ]] || fail "installed dark style does not have 56 SVGZ files"
pass "installed Plasma style has complete 56 SVGZ set"
[[ -f "$TMP/data/plasma/look-and-feel/org.ambiance.unity.desktop/contents/defaults" ]] || fail "light global theme not installed"
pass "light Global Theme installed in user data dir"
[[ -f "$TMP/data/plasma/look-and-feel/org.ambiance.unitydark.desktop/contents/splash/Splash.qml" ]] || fail "dark global theme splash missing"
pass "dark Global Theme splash installed"
[[ -f "$TMP/data/plasma/layout-templates/org.ambiance.unity.classic/contents/layout.js" ]] || fail "unity classic layout not installed"
pass "Unity Classic layout template installed"
[[ -f "$TMP/data/plasma/layout-templates/org.ambiance.ubuntu.modern/contents/layout.js" ]] || fail "ubuntu modern layout not installed"
pass "Ubuntu 26.10 Modern layout template installed"
[[ -f "$TMP/data/plasma/layout-templates/org.ambiance.modern/contents/layout.js" ]] || fail "ambiance modern layout not installed"
pass "Ambiance Modern layout template installed"

[[ -f "$TMP/data/plasma/plasmoids/org.ambiance.unity.workspaceswitcher/contents/ui/main.qml" ]] || fail "Unity Workspace Switcher applet not installed"
pass "Unity Workspace Switcher applet installed in user data dir"
[[ -f "$TMP/data/plasma/plasmoids/org.ambiance.unity.globalmenu/contents/ui/main.qml" ]] || fail "Unity Global Menu applet not installed"
pass "Unity Global Menu applet installed in user data dir"
[[ -f "$TMP/data/plasma/plasmoids/org.ambiance.unity.session/contents/ui/main.qml" ]] || fail "Unity Session Indicator applet not installed"
pass "Unity Session Indicator applet installed in user data dir"

# Confirm kpackagetool6 accepts installed packages via --show with fresh HOME.
for spec in \
  "Plasma/Theme:$TMP/data/plasma/desktoptheme/UnityAmbiance6" \
  "Plasma/Theme:$TMP/data/plasma/desktoptheme/UnityAmbiance6-Dark" \
  "Plasma/Theme:$TMP/data/plasma/desktoptheme/UnityAmbiance6-Classic" \
  "Plasma/Theme:$TMP/data/plasma/desktoptheme/UnityAmbiance6-Classic-Dark" \
  "Plasma/LookAndFeel:$TMP/data/plasma/look-and-feel/org.ambiance.unity.desktop" \
  "Plasma/LookAndFeel:$TMP/data/plasma/look-and-feel/org.ambiance.unitydark.desktop" \
  "Plasma/LookAndFeel:$TMP/data/plasma/look-and-feel/org.ambiance.unityclassic.desktop" \
  "Plasma/LookAndFeel:$TMP/data/plasma/look-and-feel/org.ambiance.unityclassicdark.desktop" \
  "Plasma/Applet:$TMP/data/plasma/plasmoids/org.ambiance.unity.workspaceswitcher" \
  "Plasma/Applet:$TMP/data/plasma/plasmoids/org.ambiance.unity.globalmenu" \
  "Plasma/Applet:$TMP/data/plasma/plasmoids/org.ambiance.unity.session" \
  "Plasma/LayoutTemplate:$TMP/data/plasma/layout-templates/org.ambiance.unity.classic" \
  "Plasma/LayoutTemplate:$TMP/data/plasma/layout-templates/org.ambiance.ubuntu.modern" \
  "Plasma/LayoutTemplate:$TMP/data/plasma/layout-templates/org.ambiance.modern"; do
  type="${spec%%:*}"; path="${spec#*:}"
  HOME="$TMP/home" XDG_CONFIG_HOME="$TMP/config" XDG_DATA_HOME="$TMP/data" \
    kpackagetool6 --type "$type" --show "$path" >/dev/null 2>&1 || fail "installed package rejected by --show: $spec"
  pass "installed package accepted by --show: $type $(basename "$path")"
done

# Ensure no real user paths were touched by this test (heuristic: the real HOME
# must not contain our temp marker; simply confirm TMP is outside real HOME).
case "$TMP" in
  "$HOME"/*) fail "sandbox temp dir unexpectedly inside real HOME";;
esac
pass "test used isolated temp directories only"

printf 'kpackage tests: PASS (%d assertions)\n' "$PASS"
