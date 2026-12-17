#!/usr/bin/env bash
# Decoration fork build, staging, and CTest suite verification.
# Never modifies live $HOME or system directories.
# SPDX-License-Identifier: MIT
set -euo pipefail

PROJECT_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)"
STAGE_DIR="$PROJECT_ROOT/window-decoration/stage"
BUILD_DIR="$PROJECT_ROOT/window-decoration/build"

fail() { printf 'FAIL: %s\n' "$*" >&2; exit 1; }
pass() { printf '  [ok]   %s\n' "$*"; }

if [[ ! -f "$STAGE_DIR/lib/plugins/org.kde.kdecoration3/org.ambiance.unity.decoration.so" ]] \
   || [[ ! -f "$BUILD_DIR/CTestTestfile.cmake" ]]; then
  "$PROJECT_ROOT/scripts/build-decoration.sh" --skip-tests
fi

for req in \
  "$STAGE_DIR/lib/plugins/org.kde.kdecoration3/org.ambiance.unity.decoration.so" \
  "$STAGE_DIR/lib/plugins/org.kde.kdecoration3.kcm/unityambiancedecoration_kcm.so" \
  "$STAGE_DIR/share/kwin/scripts/unity-ambiance-tiling/metadata.json" \
  "$STAGE_DIR/share/applications/unityambiancedecoration_kcm.desktop" \
  "$STAGE_DIR/share/metainfo/unityambiancedecoration_kcm.json"; do
  [[ -f "$req" ]] || fail "missing staged artifact: $req"
  pass "staged artifact exists: ${req#"$PROJECT_ROOT"/}"
done

TEST_HOME="$(mktemp -d "${TMPDIR:-/tmp}/unity-ambiance-deco-test.XXXXXX")"
trap 'rm -rf -- "$TEST_HOME"' EXIT

HOME="$TEST_HOME" \
  XDG_CONFIG_HOME="$TEST_HOME/.config" \
  XDG_DATA_HOME="$TEST_HOME/.local/share" \
  XDG_STATE_HOME="$TEST_HOME/.local/state" \
  QT_QPA_PLATFORM=offscreen \
  ctest --test-dir "$BUILD_DIR" --output-on-failure

printf 'Decoration tests: PASS\n'
