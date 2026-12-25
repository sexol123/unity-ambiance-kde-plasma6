#!/usr/bin/env bash
# Integration check for cross-distro setup.sh and Debian .deb packaging.
# Never modifies live user directories or system files.
# SPDX-License-Identifier: MIT
set -euo pipefail

PROJECT_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)"
TMP="$(mktemp -d "${TMPDIR:-/tmp}/unity-ambiance-pkg-test.XXXXXX")"
trap 'rm -rf -- "$TMP"' EXIT

PASS_COUNT=0
pass() { PASS_COUNT=$((PASS_COUNT + 1)); printf '  [ok]   %s\n' "$*"; }
fail() { printf '  [FAIL] %s\n' "$*" >&2; exit 1; }

bash -n "$PROJECT_ROOT/setup.sh"
pass "bash -n setup.sh"

help_txt="$("$PROJECT_ROOT/setup.sh" --help)"
grep -qF -- "--install-yaru-icons" <<<"$help_txt" || fail "setup.sh --help missing --install-yaru-icons"
pass "setup.sh --help"

deps_theme="$("$PROJECT_ROOT/setup.sh" --print-deps)"
[[ -n "$deps_theme" ]] || fail "setup.sh --print-deps returned empty output"
pass "setup.sh --print-deps"

deps_lim="$("$PROJECT_ROOT/setup.sh" --print-deps --lim)"
[[ -n "$deps_lim" ]] || fail "setup.sh --print-deps --lim returned empty output"
pass "setup.sh --print-deps --lim"

deps_hum="$("$PROJECT_ROOT/setup.sh" --print-deps --install-humanity-icons)"
grep -qF "humanity-icon-theme" <<<"$deps_hum" || fail "setup.sh --print-deps --install-humanity-icons missing humanity-icon-theme"
pass "setup.sh --print-deps --install-humanity-icons"

"$PROJECT_ROOT/setup.sh" --doctor >/dev/null
pass "setup.sh --doctor"

"$PROJECT_ROOT/packaging/debian/build-deb.sh" --out-dir "$TMP" >/dev/null
deb_file="$(find "$TMP" -maxdepth 1 -name 'unity-ambiance-plasma6_*_all.deb' | head -n1)"
[[ -f "$deb_file" ]] || fail "Debian package was not produced"
pass "build-deb.sh produced $(basename "$deb_file")"

info="$(dpkg-deb --info "$deb_file")"
grep -qF "Package: unity-ambiance-plasma6" <<<"$info" || fail "deb metadata missing Package name"
pass "dpkg-deb --info verified"

contents="$(dpkg-deb --contents "$deb_file")"
for expected in \
  "usr/share/color-schemes/UnityAmbiance.colors" \
  "usr/share/color-schemes/UnityAmbiance-Dark.colors" \
  "usr/share/plasma/desktoptheme/UnityAmbiance6/metadata.json" \
  "usr/share/plasma/desktoptheme/UnityAmbiance6-Dark/metadata.json" \
  "usr/share/plasma/desktoptheme/UnityAmbiance6-Classic/metadata.json" \
  "usr/share/plasma/desktoptheme/UnityAmbiance6-Classic-Dark/metadata.json" \
  "usr/share/plasma/look-and-feel/org.ambiance.unity.desktop/metadata.json" \
  "usr/share/plasma/look-and-feel/org.ambiance.unitydark.desktop/metadata.json" \
  "usr/share/plasma/look-and-feel/org.ambiance.unityclassic.desktop/metadata.json" \
  "usr/share/plasma/look-and-feel/org.ambiance.unityclassicdark.desktop/metadata.json" \
  "usr/share/plasma/plasmoids/org.ambiance.unity.workspaceswitcher/metadata.json" \
  "usr/share/plasma/plasmoids/org.ambiance.unity.globalmenu/metadata.json" \
  "usr/share/plasma/plasmoids/org.ambiance.unity.session/metadata.json" \
  "usr/share/plasma/layout-templates/org.ambiance.unity.classic/metadata.json" \
  "usr/share/plasma/layout-templates/org.ambiance.modern/metadata.json" \
  "usr/share/wallpapers/UnityAmbiance/metadata.json" \
  "usr/share/wallpapers/UnityAmbiance-Dark/metadata.json" \
  "usr/share/icons/UnityAmbiance/index.theme" \
  "usr/share/icons/UnityAmbiance-Dark/index.theme" \
  "usr/share/aurorae/themes/UnityAmbiance/close.svg" \
  "usr/share/aurorae/themes/UnityAmbiance-Modern/close.svg" \
  "usr/share/aurorae/themes/UnityAmbiance-Neutral/close.svg" \
  "usr/share/aurorae/themes/UnityAmbiance-Modern-Neutral/close.svg" \
  "usr/share/unity-ambiance/gtk/UnityAmbiance/gtk-3.0.css" \
  "usr/share/unity-ambiance/gtk/UnityAmbiance-Dark/gtk-4.0.css" \
  "usr/share/unity-ambiance/gtk/UnityAmbiance-Cream/gtk-3.0.css" \
  "usr/share/unity-ambiance/gtk/UnityAmbiance-Cream/gtk-4.0.css" \
  "usr/share/unity-ambiance/gtk/UnityBreeze/gtk-3.0.css" \
  "usr/share/unity-ambiance/gtk/UnityBreeze/gtk-4.0.css" \
  "usr/share/unity-ambiance/gtk/UnityBreeze-Dark/gtk-3.0.css" \
  "usr/share/unity-ambiance/gtk/UnityBreeze-Dark/gtk-4.0.css" \
  "usr/share/unity-ambiance/gtk/UnityBreeze-ClassicLight/gtk-3.0.css" \
  "usr/share/unity-ambiance/gtk/UnityBreeze-ClassicLight/gtk-4.0.css" \
  "usr/share/doc/unity-ambiance-plasma6/THIRD_PARTY.md" \
  "usr/share/doc/unity-ambiance-plasma6/application-title-bar.cfg" \
  "usr/share/plasma/look-and-feel/org.ambiance.unitydark.desktop/contents/colors" \
  "usr/share/Kvantum/UnityAmbiance/UnityAmbiance.kvconfig" \
  "usr/share/Kvantum/UnityAmbiance/UnityAmbianceDark.kvconfig" \
  "usr/share/Kvantum/UnityAmbiance-Dark/UnityAmbiance-Dark.kvconfig"; do
  grep -qF "$expected" <<<"$contents" || fail "deb missing $expected"
  pass "deb contains $expected"
done

# Verify script-free KDE System Settings Global Theme round-trip switching in an isolated HOME.
if command -v plasma-apply-lookandfeel >/dev/null 2>&1; then
  LNF_HOME="$TMP/lnf-home"
  mkdir -p "$LNF_HOME/.config" "$LNF_HOME/.local/share/plasma/look-and-feel" "$LNF_HOME/.local/share/color-schemes" "$LNF_HOME/.local/share/plasma/desktoptheme"
  cp -a "$PROJECT_ROOT/look-and-feel/"* "$LNF_HOME/.local/share/plasma/look-and-feel/"
  cp -a "$PROJECT_ROOT/colors/"*.colors "$LNF_HOME/.local/share/color-schemes/"
  cp -a "$PROJECT_ROOT/plasma/"* "$LNF_HOME/.local/share/plasma/desktoptheme/"
  HOME="$LNF_HOME" XDG_CONFIG_HOME="$LNF_HOME/.config" XDG_DATA_HOME="$LNF_HOME/.local/share" QT_QPA_PLATFORM=offscreen \
    plasma-apply-lookandfeel -a org.ambiance.unitydark.desktop >/dev/null 2>&1
  grep -qF "[Colors:Window]" "$LNF_HOME/.config/kdeglobals" || fail "LookAndFeel dark failed to apply colour scheme without script"
  grep -qF "widgetStyle=kvantum-dark" "$LNF_HOME/.config/kdedefaults/kdeglobals" || fail "LookAndFeel dark failed to set widgetStyle=kvantum-dark"
  pass "System Settings Global Theme applies UnityAmbiance-Dark colours and kvantum-dark without scripts"
  HOME="$LNF_HOME" XDG_CONFIG_HOME="$LNF_HOME/.config" XDG_DATA_HOME="$LNF_HOME/.local/share" QT_QPA_PLATFORM=offscreen \
    plasma-apply-lookandfeel -a org.ambiance.unity.desktop >/dev/null 2>&1
  grep -qF "widgetStyle=kvantum" "$LNF_HOME/.config/kdedefaults/kdeglobals" || fail "LookAndFeel light failed to switch widgetStyle=kvantum"
  pass "System Settings Global Theme switches cleanly between Dark (kvantum-dark) and Light (kvantum)"
fi

printf 'Setup & packaging integration tests: PASS (%d assertions)\n' "$PASS_COUNT"
