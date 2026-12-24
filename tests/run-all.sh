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

run_step "1/12 Static & contract validation" "$PROJECT_ROOT/scripts/validate.sh"
run_step "2/12 Compatibility check" "$PROJECT_ROOT/scripts/compatibility-check.sh"
run_step "3/12 Plasma Style tests" python3 "$PROJECT_ROOT/tests/plasma/test-plasma-theme.py"
run_step "4/12 Kvantum theme tests" python3 "$PROJECT_ROOT/tests/kvantum/test-kvantum.py"
run_step "5/12 GTK / AppMenu LIM tests" "$PROJECT_ROOT/tests/appmenu/test-gtk-lim.sh"
run_step "6/12 kpackagetool6 isolated install tests" "$PROJECT_ROOT/tests/test-kpackages.sh"
run_step "7/12 Sandbox installer/restore/uninstall tests" "$PROJECT_ROOT/tests/test-install-sandbox.sh"
run_step "8/12 Decoration fork build & CTest suite" "$PROJECT_ROOT/tests/decoration/test-decoration.sh"
run_step "9/12 Setup & Debian packaging tests" "$PROJECT_ROOT/tests/integration/test-setup-and-packaging.sh"
run_step "10/12 Visual Configurator tests" python3 "$PROJECT_ROOT/tests/test-configurator.py"
run_step "11/12 Browser integration (Firefox & Chromium) tests" python3 "$PROJECT_ROOT/tests/test-browser-integration.py"
run_step "12/12 Versioning, migrations & update check tests" python3 "$PROJECT_ROOT/tests/test-versioning.py"

printf '\nALL TEST SUITES PASSED\n'
