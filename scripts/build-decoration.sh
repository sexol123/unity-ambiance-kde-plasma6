#!/usr/bin/env bash
# Build the forked Unity Ambiance KDecoration3 plugin and stage its install tree.
# User-level only: compiles in the project tree and installs into a staging
# prefix; never touches system directories or the user's live configuration.
# SPDX-License-Identifier: MIT
set -euo pipefail
# shellcheck source=lib.sh
_self="${BASH_SOURCE[0]}"; while [[ -L "$_self" ]]; do _d="$(cd -- "$(dirname -- "$_self")" && pwd)"; _self="$(readlink -- "$_self")"; [[ "$_self" != /* ]] && _self="$_d/$_self"; done
source "$(cd -- "$(dirname -- "$_self")" && pwd)/lib.sh"; unset _self _d

usage() {
  cat <<'EOF'
Usage: build-decoration.sh [options]

Builds window-decoration/material-decoration (GPL-2.0-or-later fork) and
stages the files needed by install.sh --lim.

Options:
  --build-dir DIR   CMake build directory (default: window-decoration/build)
  --stage DIR       Staging prefix (default: window-decoration/stage, or
                    $UNITY_AMBIANCE_DECORATION_STAGE)
  --globalmenu-only Build only the Unity Global Menu Qt6 QML plugin (no KDecoration3;
                    works on KDE Plasma 6.0–6.2 as well as 6.3+)
  --skip-tests      Skip the upstream Qt/KDecoration unit tests
  --clean           Remove the build directory before configuring
  -h, --help        Show this help.

Requires cmake, a C++20 compiler, Qt6/KF6/KDecoration3 development packages
and Wayland/PlasmaWaylandProtocols development packages for the keystate
protocol. The installer never runs this script automatically.
EOF
}

if [[ ( -d "$PROJECT_ROOT/window-decoration/build" && -w "$PROJECT_ROOT/window-decoration/build" ) || ( ! -e "$PROJECT_ROOT/window-decoration/build" && -w "$PROJECT_ROOT/window-decoration" ) ]]; then
  build_dir="$PROJECT_ROOT/window-decoration/build"
else
  build_dir="$XDG_CACHE_HOME/unity-ambiance/decoration-build"
fi
stage_dir="$(default_decoration_stage_dir)"
run_tests=1
clean=0
globalmenu_only=0
while [[ $# -gt 0 ]]; do
  case "$1" in
    --build-dir)
      [[ $# -ge 2 ]] || die "--build-dir requires a directory"
      build_dir="$2"; shift 2 ;;
    --stage)
      [[ $# -ge 2 ]] || die "--stage requires a directory"
      stage_dir="$2"; shift 2 ;;
    --globalmenu-only) globalmenu_only=1; shift ;;
    --skip-tests) run_tests=0; shift ;;
    --clean) clean=1; shift ;;
    -h|--help) usage; exit 0 ;;
    *) die "Unknown option: $1" ;;
  esac
done

src_dir="$PROJECT_ROOT/window-decoration/material-decoration"
[[ -f "$src_dir/CMakeLists.txt" ]] || die "Decoration fork source missing: $src_dir"
need_cmd cmake

if [[ "$clean" -eq 1 ]]; then
  log "Removing build directory: $build_dir"
  rm -rf -- "$build_dir"
fi

log "Configuring Unity Ambiance Decoration"
cmake -S "$src_dir" -B "$build_dir" \
  -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_INSTALL_PREFIX="$stage_dir" \
  -DCMAKE_INSTALL_LIBDIR=lib \
  -DCMAKE_SKIP_INSTALL_RPATH=ON \
  -DKDE_INSTALL_USE_QT_SYS_PATHS=OFF \
  -DBUILD_DECORATION="$([[ "$globalmenu_only" -eq 1 ]] && printf OFF || printf ON)" \
  -DBUILD_GLOBALMENU=ON \
  -DBUILD_TESTING="$([[ "$run_tests" -eq 1 && "$globalmenu_only" -eq 0 ]] && printf ON || printf OFF)"

jobs="$(nproc 2>/dev/null || printf 2)"
log "Building Unity Ambiance Decoration"
cmake --build "$build_dir" --parallel "$jobs"

if [[ "$run_tests" -eq 1 && "$globalmenu_only" -eq 0 ]]; then
  log "Running decoration unit tests (offscreen)"
  test_home="$(mktemp -d "${TMPDIR:-/tmp}/unity-ambiance-deco-test.XXXXXX")"
  trap 'rm -rf -- "$test_home"' EXIT
  HOME="$test_home" XDG_CONFIG_HOME="$test_home/.config" XDG_DATA_HOME="$test_home/.local/share" \
    XDG_STATE_HOME="$test_home/.local/state" QT_QPA_PLATFORM=offscreen \
    ctest --test-dir "$build_dir" --output-on-failure
  rm -rf -- "$test_home"
  trap - EXIT
fi

log "Staging into $stage_dir"
rm -rf -- "$stage_dir"
cmake --install "$build_dir" --prefix "$stage_dir"

if [[ "$globalmenu_only" -eq 1 ]]; then
  required_artifacts=(
    "$stage_dir/lib/qml/org/ambiance/unity/globalmenu/libunityglobalmenuplugin.so"
    "$stage_dir/lib/qml/org/ambiance/unity/globalmenu/qmldir"
  )
else
  required_artifacts=(
    "$stage_dir/lib/plugins/org.kde.kdecoration3/org.ambiance.unity.decoration.so"
    "$stage_dir/lib/plugins/org.kde.kdecoration3/org.ambiance.unity.neutral.decoration.so"
    "$stage_dir/lib/plugins/org.kde.kdecoration3.kcm/unityambiancedecoration_kcm.so"
    "$stage_dir/lib/qml/org/ambiance/unity/globalmenu/libunityglobalmenuplugin.so"
    "$stage_dir/lib/qml/org/ambiance/unity/globalmenu/qmldir"
    "$stage_dir/share/kwin/scripts/unity-ambiance-tiling/metadata.json"
    "$stage_dir/share/applications/unityambiancedecoration_kcm.desktop"
    "$stage_dir/share/metainfo/unityambiancedecoration_kcm.json"
  )
fi
for required in "${required_artifacts[@]}"; do
  [[ -f "$required" ]] || die "Staged decoration artifact missing: $required"
done

log "Decoration staged. Install with: scripts/install.sh --apply dark --lim"
info "Staging prefix: $stage_dir"
