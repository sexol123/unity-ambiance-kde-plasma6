#!/usr/bin/env bash
# Validate the Unity Ambiance for KDE Plasma 6 project tree.
# Read-only: never installs, applies or changes system/user configuration.
# SPDX-License-Identifier: MIT
set -euo pipefail
_self="${BASH_SOURCE[0]}"; while [[ -L "$_self" ]]; do _d="$(cd -- "$(dirname -- "$_self")" && pwd)"; _self="$(readlink -- "$_self")"; [[ "$_self" != /* ]] && _self="$_d/$_self"; done
source "$(cd -- "$(dirname -- "$_self")" && pwd)/lib.sh"; unset _self _d

usage() {
  cat <<'EOF'
Usage: validate.sh [--quick] [--no-packages] [--strict-refs]

  --quick        Skip full documentation/forbidden-file checks (used by install.sh)
  --no-packages  Skip kpackagetool6 package metadata checks
  --strict-refs  Fail if host legacy/system reference paths are absent or differ

Checks performed:
  - shell syntax (bash -n) for all scripts
  - Python syntax for all generator/helper scripts
  - contrast token checks (scripts/contrast-check.py)
  - structural validation of tokens, colour schemes, Plasma Styles,
    Kvantum themes, Global Themes, wallpapers, layouts and script safety
    (scripts/validate-project.py)
  - kpackagetool6 metadata checks for Plasma Styles, Global Themes,
    Layout Templates and Wallpaper packages (when available)
  - legacy/system reference files are unchanged relative to recorded hashes
EOF
}

quick=0
check_packages=1
strict_refs=0
for arg in "$@"; do
  case "$arg" in
    --quick) quick=1 ;;
    --no-packages) check_packages=0 ;;
    --strict-refs) strict_refs=1 ;;
    -h|--help) usage; exit 0 ;;
    *) die "Unknown option: $arg" ;;
  esac
done

failures=0
pass() { printf '  [ok]   %s\n' "$*"; }
fail() { printf '  [FAIL] %s\n' "$*" >&2; failures=$((failures + 1)); }

log "1/7 Shell and Python syntax"
for sh in "$PROJECT_ROOT"/scripts/*.sh; do
  if bash -n "$sh"; then pass "bash -n $(basename "$sh")"; else fail "bash -n $(basename "$sh")"; fi
done
for extra_sh in "$PROJECT_ROOT/setup.sh" "$PROJECT_ROOT/unity-ambiance-configurator" "$PROJECT_ROOT/configurator/askpass.sh" "$PROJECT_ROOT/packaging/debian/build-deb.sh" "$PROJECT_ROOT/packaging/flatpak/flatpak-launcher.sh"; do
  if [[ -f "$extra_sh" ]]; then
    if bash -n "$extra_sh"; then pass "bash -n ${extra_sh#"$PROJECT_ROOT"/}"; else fail "bash -n ${extra_sh#"$PROJECT_ROOT"/}"; fi
  fi
done
for py in "$PROJECT_ROOT"/scripts/*.py "$PROJECT_ROOT"/configurator/*.py; do
  if "$PYTHON_BIN" -m py_compile "$py" 2>/dev/null; then
    pass "py_compile ${py#"$PROJECT_ROOT"/}"
  else
    fail "py_compile ${py#"$PROJECT_ROOT"/}"
  fi
done
# Remove bytecode cache produced by py_compile inside the project.
rm -rf -- "$PROJECT_ROOT/scripts/__pycache__" "$PROJECT_ROOT/configurator/__pycache__"

log "2/7 Contrast checks"
contrast_log="$(mktemp)"
if "$PYTHON_BIN" "$PROJECT_ROOT/scripts/contrast-check.py" >"$contrast_log" 2>&1; then
  pass "contrast-check.py (0 failures in design/tokens/colors.json)"
else
  cat "$contrast_log" >&2 || true
  fail "contrast-check.py reported failures"
fi
rm -f "$contrast_log"

log "3/7 Project structure, tokens and artifact checks"
if [[ "$quick" -eq 1 ]]; then
  if "$PYTHON_BIN" "$PROJECT_ROOT/scripts/validate-project.py" --quick; then
    pass "validate-project.py --quick"
  else
    fail "validate-project.py --quick"
  fi
else
  if "$PYTHON_BIN" "$PROJECT_ROOT/scripts/validate-project.py"; then
    pass "validate-project.py"
  else
    fail "validate-project.py"
  fi
fi

log "4/7 XML/JSON well-formedness for source SVGs and metadata"
xml_ok=1
while IFS= read -r -d '' f; do
  if ! "$PYTHON_BIN" - "$f" <<'PY' 2>/dev/null
import sys, xml.etree.ElementTree as ET
ET.parse(sys.argv[1])
PY
  then
    fail "XML parse: ${f#"$PROJECT_ROOT"/}"
    xml_ok=0
  fi
done < <(find "$PROJECT_ROOT/design/svg" "$PROJECT_ROOT/splash" "$PROJECT_ROOT/kvantum" -type f \( -name '*.svg' \) -print0 2>/dev/null)
[[ "$xml_ok" -eq 1 ]] && pass "source SVG/XML files parse"

json_ok=1
while IFS= read -r -d '' f; do
  if ! "$PYTHON_BIN" -c 'import json,sys; json.load(open(sys.argv[1], encoding="utf-8"))' "$f" 2>/dev/null; then
    fail "JSON parse: ${f#"$PROJECT_ROOT"/}"
    json_ok=0
  fi
done < <(find "$PROJECT_ROOT" \
  \( -path "$PROJECT_ROOT/kde-backups" -o -path "$PROJECT_ROOT/window-decoration/build" -o -path "$PROJECT_ROOT/window-decoration/stage" -o -path "$PROJECT_ROOT/packaging/dist" \) -prune \
  -o -type f \( -name '*.json' -o -name '*.webmanifest' \) -print0)
[[ "$json_ok" -eq 1 ]] && pass "JSON files parse"

log "5/7 kpackagetool6 package checks"
if [[ "$check_packages" -eq 1 ]] && command -v kpackagetool6 >/dev/null 2>&1; then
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
      pass "kpackagetool6 $ptype $(basename "$ppath")"
    else
      fail "kpackagetool6 rejected $ptype $(basename "$ppath")"
    fi
  done
elif [[ "$check_packages" -eq 0 ]]; then
  info "kpackagetool6 checks skipped (--no-packages)"
else
  info "kpackagetool6 not installed; package checks skipped"
fi
if [[ -f "$PROJECT_ROOT/.github/workflows/flatpak.yml" ]]; then
  pass "GitHub Actions Flatpak workflow present"
else
  fail "missing GitHub Actions Flatpak workflow"
fi
if command -v appstreamcli >/dev/null 2>&1; then
  if appstreamcli validate --no-net "$PROJECT_ROOT/packaging/flatpak/io.github.sexol123.UnityAmbianceConfigurator.metainfo.xml" >/dev/null 2>&1; then
    pass "appstreamcli validates Flatpak metainfo"
  else
    fail "appstreamcli rejected Flatpak metainfo"
  fi
fi
if command -v desktop-file-validate >/dev/null 2>&1; then
  if desktop-file-validate "$PROJECT_ROOT/packaging/flatpak/io.github.sexol123.UnityAmbianceConfigurator.desktop" >/dev/null 2>&1; then
    pass "desktop-file-validate passes Flatpak .desktop"
  else
    fail "desktop-file-validate rejected Flatpak .desktop"
  fi
fi

log "6/7 Legacy and system reference integrity"
if [[ -f "$PROJECT_ROOT/tests/fixtures/reference-hashes.json" ]]; then
  if "$PYTHON_BIN" - "$PROJECT_ROOT" "$PROJECT_ROOT/tests/fixtures/reference-hashes.json" "$strict_refs" <<'PY'
import hashlib, json, os, sys
from pathlib import Path
root = Path(sys.argv[1])
sandbox = bool(os.environ.get("UNITY_AMBIANCE_SANDBOX"))
strict = sys.argv[3] == "1"
data = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))

os_id = ""
os_release = Path("/etc/os-release")
if os_release.is_file():
    for line in os_release.read_text(encoding="utf-8", errors="ignore").splitlines():
        if line.startswith("ID="):
            os_id = line.split("=", 1)[1].strip().strip('"').lower()
            break

def digest_dir(p: Path) -> dict[str, str]:
    out = {}
    if not p.exists():
        return out
    for f in sorted(p.rglob("*")):
        if f.is_file():
            out[str(f.relative_to(p))] = hashlib.sha256(f.read_bytes()).hexdigest()
    return out
errors = []
notes = []
home = Path.home()
# Check configured paths relative to root markers.
for group, paths in data.items():
    for path_str, expected in paths.items():
        if sandbox and path_str.startswith("{HOME}"):
            # In an isolated sandbox HOME is temporary; the live legacy theme is out of scope.
            continue
        p = Path(path_str.replace("{HOME}", str(home)))
        if expected is None:
            if p.exists():
                errors.append(f"{path_str}: path should not exist yet")
            continue
        if not strict:
            if path_str.startswith("{HOME}") and not p.exists():
                notes.append(f"{path_str}: not present on this host (skipped)")
                continue
            if path_str.startswith("/usr/") and (not p.exists() or os_id != "pika"):
                notes.append(f"{path_str}: host package baseline differs or absent (skipped on {os_id or 'unknown'})")
                continue
        if expected.get("type") == "dir":
            actual = digest_dir(p)
            if actual != expected["files"]:
                missing = sorted(set(expected["files"]) - set(actual))
                changed = sorted(k for k in expected["files"] if k in actual and actual[k] != expected["files"][k])
                errors.append(f"{path_str}: directory differs (missing={missing[:3]}, changed={changed[:3]})")
        else:
            if not p.is_file():
                errors.append(f"{path_str}: missing")
            else:
                h = hashlib.sha256(p.read_bytes()).hexdigest()
                if h != expected["sha256"]:
                    errors.append(f"{path_str}: sha256 differs")
for n in notes:
    print(f"    info: {n}")
if errors:
    for e in errors: print(e, file=sys.stderr)
    sys.exit(1)
PY
  then
    pass "legacy UnityAmbiance and system KvAmbiance/Kvantum files unchanged"
  else
    fail "legacy or system reference files changed"
  fi
else
  info "No reference-hashes.json fixture; skipping reference integrity check"
fi

log "7/7 Project-owned mutation guard"
# Ensure no script references shellcheck-style dangerous patterns.
if grep -RnE '^[[:space:]]*(sudo|doas)[[:space:]]' "$PROJECT_ROOT/scripts" --include='*.sh' >/dev/null 2>&1; then
  fail "scripts contain sudo/doas invocation"
else
  pass "no sudo/doas in scripts"
fi
if grep -Rn 'desktoptheme/UnityAmbiance"' "$PROJECT_ROOT/scripts" --include='*.sh' --exclude='validate.sh' --exclude='compatibility-check.sh' >/dev/null 2>&1; then
  fail "scripts reference legacy UnityAmbiance theme path directly"
else
  pass "legacy ~/.local/share/plasma/desktoptheme/UnityAmbiance not targeted"
fi

if [[ "$failures" -ne 0 ]]; then
  printf '\nvalidate.sh: FAILED (%d failure(s))\n' "$failures" >&2
  exit 1
fi
printf '\nvalidate.sh: PASSED\n'
