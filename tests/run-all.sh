#!/usr/bin/env bash
# Unified read-only / sandboxed test runner for Unity Ambiance for KDE Plasma 6.
# SPDX-License-Identifier: MIT
set -euo pipefail

PROJECT_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"

run_step() {
  local label="$1"
  shift
  printf '\n=== %s ===\n' "$label"
  "$@"
}

run_step "1/9 Static & contract validation" "$PROJECT_ROOT/scripts/validate.sh"
run_step "2/9 Compatibility check" "$PROJECT_ROOT/scripts/compatibility-check.sh"
run_step "3/9 Plasma Style tests" python3 "$PROJECT_ROOT/tests/plasma/test-plasma-theme.py"
run_step "4/9 Kvantum theme tests" python3 "$PROJECT_ROOT/tests/kvantum/test-kvantum.py"
run_step "5/9 GTK / AppMenu LIM tests" "$PROJECT_ROOT/tests/appmenu/test-gtk-lim.sh"
run_step "6/9 kpackagetool6 isolated install tests" "$PROJECT_ROOT/tests/test-kpackages.sh"
run_step "7/9 Sandbox installer/restore/uninstall tests" "$PROJECT_ROOT/tests/test-install-sandbox.sh"
run_step "8/9 Decoration fork build & CTest suite" "$PROJECT_ROOT/tests/decoration/test-decoration.sh"
run_step "9/9 Setup & Debian packaging tests" "$PROJECT_ROOT/tests/integration/test-setup-and-packaging.sh"

printf '\nALL TEST SUITES PASSED\n'
