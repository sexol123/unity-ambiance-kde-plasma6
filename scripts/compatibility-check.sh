#!/usr/bin/env bash
# Read-only compatibility and dependency report for Unity Ambiance on Plasma 6.
# SPDX-License-Identifier: MIT
set -euo pipefail
# shellcheck source=lib.sh
_self="${BASH_SOURCE[0]}"; while [[ -L "$_self" ]]; do _d="$(cd -- "$(dirname -- "$_self")" && pwd)"; _self="$(readlink -- "$_self")"; [[ "$_self" != /* ]] && _self="$_d/$_self"; done
source "$(cd -- "$(dirname -- "$_self")" && pwd)/lib.sh"; unset _self _d

quiet=0
for arg in "$@"; do
  case "$arg" in
    --quiet) quiet=1 ;;
    -h|--help) echo "Usage: compatibility-check.sh [--quiet]"; exit 0 ;;
    *) die "Unknown option: $arg" ;;
  esac
done

critical_fail=0
warn_count=0
say() { [[ "$quiet" -eq 1 ]] || printf '%s\n' "$*"; }
ok() { say "  [ok]   $*"; }
missing() { warn_count=$((warn_count + 1)); say "  [warn] $*"; }
fail() { critical_fail=1; printf '  [FAIL] %s\n' "$*" >&2; }

say "Unity Ambiance for KDE Plasma 6 — compatibility report"
say "======================================================="

say "Environment"
say "  User HOME         : $HOME"
say "  XDG_CONFIG_HOME   : $XDG_CONFIG_HOME"
say "  XDG_DATA_HOME     : $XDG_DATA_HOME"
say "  Session type      : ${XDG_SESSION_TYPE:-unknown} (WAYLAND_DISPLAY=${WAYLAND_DISPLAY:-unset})"
if [[ -r /etc/os-release ]]; then
  # shellcheck disable=SC1091
  os_name="$(. /etc/os-release && printf '%s %s' "${NAME:-Linux}" "${VERSION_ID:-}")"
  say "  Distribution      : $os_name"
fi
say "  Kernel            : $(uname -srm)"
say "  Qt (qmake6)       : $(qmake6 -query QT_VERSION 2>/dev/null || echo 'not found')"

say "Required tools"
for cmd in bash python3 cp rm find gzip; do
  if command -v "$cmd" >/dev/null 2>&1; then ok "$cmd"; else fail "$cmd not found"; fi
done

say "KDE Plasma 6 components"
if command -v plasmashell >/dev/null 2>&1; then
  plasma_ver="$(detect_plasma_version)"
  if [[ -n "$plasma_ver" ]]; then
    ok "plasmashell: found (KDE Plasma $plasma_ver)"
    if ! plasma_supports_kdecoration3; then
      say "  [info] Plasma $plasma_ver (< 6.3): full theme, Aurorae, GTK3/GTK4, workspaces & Unity Global Menu supported; --lim KDecoration3 requires Plasma 6.3+"
    fi
  elif compgen -G "/usr/lib*/libPlasma.so.6*" >/dev/null 2>&1 || compgen -G "/usr/lib/*-linux-gnu/libPlasma.so.6*" >/dev/null 2>&1 || command -v kpackagetool6 >/dev/null 2>&1; then
    ok "plasmashell: found (Plasma 6 runtime detected)"
  else
    ok "plasmashell: found"
  fi
else
  missing "plasmashell not found on PATH"
fi
if command -v kpackagetool6 >/dev/null 2>&1; then ok "kpackagetool6"; else missing "kpackagetool6 not found (needed for package validation)"; fi
for tool in plasma-apply-colorscheme plasma-apply-desktoptheme plasma-apply-cursortheme plasma-apply-wallpaperimage lookandfeeltool; do
  if command -v "$tool" >/dev/null 2>&1; then ok "$tool"; else missing "$tool not found (installer falls back to config updates where possible)"; fi
done
qdbus_bin="$(detect_qdbus || true)"
if [[ -n "$qdbus_bin" ]]; then ok "$qdbus_bin (layout application)"; else missing "qdbus6 / qdbus-qt6 not found (--layout cannot be applied without it)"; fi

say "Package validity (kpackagetool6 --show)"
if command -v kpackagetool6 >/dev/null 2>&1; then
  for spec in \
    "Plasma/Theme:$PROJECT_ROOT/plasma/UnityAmbiance6" \
    "Plasma/Theme:$PROJECT_ROOT/plasma/UnityAmbiance6-Dark" \
    "Plasma/Theme:$PROJECT_ROOT/plasma/UnityAmbiance6-Classic" \
    "Plasma/Theme:$PROJECT_ROOT/plasma/UnityAmbiance6-Classic-Dark" \
    "Plasma/LookAndFeel:$PROJECT_ROOT/look-and-feel/org.ambiance.unity.desktop" \
    "Plasma/LookAndFeel:$PROJECT_ROOT/look-and-feel/org.ambiance.unitydark.desktop" \
    "Plasma/LookAndFeel:$PROJECT_ROOT/look-and-feel/org.ambiance.unityclassic.desktop" \
    "Plasma/LookAndFeel:$PROJECT_ROOT/look-and-feel/org.ambiance.unityclassicdark.desktop" \
    "Plasma/Applet:$PROJECT_ROOT/plasmoids/org.ambiance.unity.workspaceswitcher" \
    "Plasma/Applet:$PROJECT_ROOT/plasmoids/org.ambiance.unity.globalmenu" \
    "Plasma/Applet:$PROJECT_ROOT/plasmoids/org.ambiance.unity.session" \
    "Plasma/LayoutTemplate:$PROJECT_ROOT/layouts/unity-classic" \
    "Plasma/LayoutTemplate:$PROJECT_ROOT/layouts/ubuntu-modern" \
    "Plasma/LayoutTemplate:$PROJECT_ROOT/layouts/ambiance-modern"; do
    ptype="${spec%%:*}"; ppath="${spec#*:}"
    if kpackagetool6 --type "$ptype" --show "$ppath" >/dev/null 2>&1; then
      ok "$ptype $(basename "$ppath")"
    else
      fail "kpackagetool6 rejected $ptype $ppath"
    fi
  done
fi

_find_lib() {
  local dirs=() d found=""
  for d in /usr/lib /usr/lib64 /usr/local/lib /usr/local/lib64; do
    [[ -d "$d" ]] && dirs+=("$d")
  done
  [[ ${#dirs[@]} -gt 0 ]] || return 1
  found="$(find "${dirs[@]}" "$@" -print -quit 2>/dev/null || true)"
  [[ -n "$found" ]]
}

say "Optional components (recommended)"
if command -v kvantummanager >/dev/null 2>&1; then ok "kvantummanager"; else missing "Kvantum not installed (Kvantum themes can still be installed, but Qt apps will not use them)"; fi
if _find_lib -path '*qt6*styles/libkvantum.so'; then
  ok "Qt6 Kvantum style plugin"
else
  missing "Qt6 Kvantum style plugin (libkvantum.so) not found"
fi
if [[ -d /usr/share/icons/Yaru || -f "${XDG_DATA_HOME:-$HOME/.local/share}/icons/Yaru/index.theme" ]]; then ok "Yaru icon/cursor theme available"; else missing "Yaru icon/cursor theme not found (install via ./setup.sh --install-yaru-icons or uses Breeze fallback)"; fi
if [[ -d /usr/share/icons/Yaru-dark || -f "${XDG_DATA_HOME:-$HOME/.local/share}/icons/Yaru-dark/index.theme" ]]; then ok "Yaru-dark icon theme available"; else missing "Yaru-dark icon theme not found (install via ./setup.sh --install-yaru-icons or uses Breeze fallback)"; fi
if [[ -d /usr/share/icons/Humanity || -f "${XDG_DATA_HOME:-$HOME/.local/share}/icons/Humanity/index.theme" ]]; then ok "Humanity fallback icon theme available"; else say "  [info] Optional humanity-icon-theme not installed (install via ./setup.sh --install-humanity-icons to silence Yaru fallback logs)"; fi
if command -v fc-match >/dev/null 2>&1 && fc-match -f '%{family}' Ubuntu 2>/dev/null | grep -q 'Ubuntu'; then
  ok "Ubuntu font available"
else
  missing "Ubuntu font not found (installer falls back to Noto Sans)"
fi

say "Phase 3 LIM build & GTK3 AppMenu readiness"
if command -v cmake >/dev/null 2>&1 && command -v g++ >/dev/null 2>&1; then
  ok "cmake and g++ available for --lim decoration build"
else
  missing "cmake/g++ not found (needed only for --lim decoration build)"
fi
if _find_lib -path '*cmake/KDecoration3/KDecoration3Config.cmake'; then
  ok "KDecoration3 development CMake package available"
else
  missing "KDecoration3 dev package not found (needed only for --lim decoration build)"
fi
if _find_lib -name 'libappmenu-gtk-module-wayland.so'; then
  ok "GTK3 Wayland AppMenu module (libappmenu-gtk-module-wayland.so) available"
else
  say "  [info] libappmenu-gtk-module-wayland.so not found (Qt/KDE LIM works; GTK3 Wayland LIM optional)"
fi
sys_qt_plugins=""
for _qtp in qtpaths6 qtpaths; do
  if command -v "$_qtp" >/dev/null 2>&1; then
    sys_qt_plugins="$("$_qtp" --plugin-dir 2>/dev/null || true)"
    [[ -n "$sys_qt_plugins" ]] && break
  fi
done
[[ -n "$sys_qt_plugins" ]] || for d in /usr/lib/x86_64-linux-gnu/qt6/plugins /usr/lib/aarch64-linux-gnu/qt6/plugins /usr/lib64/qt6/plugins /usr/lib/qt6/plugins /usr/lib/*/qt6/plugins; do
  [[ -d "$d" ]] && { sys_qt_plugins="$d"; break; }
done
kwin_bin="$(command -v kwin_wayland 2>/dev/null || true)"
if [[ -n "$kwin_bin" ]] && command -v getcap >/dev/null 2>&1 && getcap "$kwin_bin" 2>/dev/null | grep -q 'cap_sys_nice'; then
  if [[ -n "$sys_qt_plugins" && -f "$sys_qt_plugins/org.kde.kdecoration3/org.ambiance.unity.decoration.so" ]]; then
    ok "kwin_wayland has cap_sys_nice and system LIM plugin is installed ($sys_qt_plugins/org.kde.kdecoration3/)"
  else
    say "  [info] kwin_wayland has cap_sys_nice (AT_SECURE=1 ignores QT_PLUGIN_PATH); run ./setup.sh --lim to install LIM plugin into ${sys_qt_plugins:-/usr/lib/.../qt6/plugins}/org.kde.kdecoration3/"
  fi
fi
for max_applet in com.github.antroids.application-title-bar org.kde.windowbuttons; do
  if [[ -d "${XDG_DATA_HOME:-$HOME/.local/share}/plasma/plasmoids/$max_applet" || -d "/usr/share/plasma/plasmoids/$max_applet" ]]; then
    ok "Optional maximized-window applet available: $max_applet (supports --unity-maximized)"
  else
    say "  [info] Optional maximized-window applet not installed: $max_applet (needed only for --unity-maximized)"
  fi
done

say "Layout applets"
for applet in org.kde.plasma.kickerdash org.kde.plasma.icontasks org.kde.plasma.appmenu org.kde.plasma.systemtray org.kde.plasma.digitalclock org.kde.plasma.kickoff org.kde.plasma.pager org.kde.plasma.panelspacer org.kde.plasma.showdesktop; do
  short="${applet##*.}"
  found=0
  [[ -d "/usr/share/plasma/plasmoids/$applet" ]] && found=1
  [[ -f "/usr/lib/x86_64-linux-gnu/qt6/plugins/plasma/applets/$applet.so" ]] && found=1
  [[ -f "/usr/lib/qt6/plugins/plasma/applets/$applet.so" ]] && found=1
  [[ -f "/usr/lib64/qt6/plugins/plasma/applets/$applet.so" ]] && found=1
  compgen -G "/usr/lib/*/qt6/plugins/plasma/applets/$applet.so" >/dev/null 2>&1 && found=1
  if [[ "$found" -eq 1 ]]; then ok "$applet"; else missing "$applet not found (layout using it may show a placeholder)"; fi
done

say "Safety checks"
if [[ -d "$HOME/.local/share/plasma/desktoptheme/UnityAmbiance" ]]; then
  ok "Legacy ~/.local/share/plasma/desktoptheme/UnityAmbiance is present and will not be touched"
else
  say "  [info] Legacy UnityAmbiance theme directory is not present (nothing to preserve)."
fi
if [[ "$(id -u)" -eq 0 ]]; then
  missing "Running as root: install.sh is designed for a normal user and never uses sudo"
fi

say "Summary: $warn_count warning(s), critical failures: $critical_fail"
if [[ "$critical_fail" -ne 0 ]]; then
  exit 1
fi
exit 0
