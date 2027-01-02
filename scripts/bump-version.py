#!/usr/bin/env python3
"""Single-command version synchronizer and checker for Unity Ambiance for KDE Plasma 6.

Usage:
  python3 scripts/bump-version.py --check        # Verify all files match VERSION
  python3 scripts/bump-version.py 1.5.4          # Update VERSION, metadata.json, fallbacks & docs
  python3 scripts/bump-version.py 1.5.4 --dry-run
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Callable

ROOT = Path(__file__).resolve().parent.parent
SKIP_PARTS = {".git", "build", "stage", "kde-backups", "dist", "__pycache__"}
SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?$")


# (relative_path, compiled_regex_with_prefix_and_suffix_groups, label)
# Each regex matches `(prefix)(version)(suffix)` so only group(2) holds the version string.
PATTERN_SPECS: list[tuple[str, re.Pattern[str], str]] = [
    ("scripts/lib.sh", re.compile(r'(\nelse\s*\n\s*VERSION=")([^"]+)(")'), "lib.sh fallback"),
    ("configurator/state.py", re.compile(r'("repoVersion":\s*")([^"]+)(")'), "state.py fallback"),
    ("configurator/ui/index.html", re.compile(r'(<span id="versionBadge"[^>]*>v)([^<]+)(</span>)'), "index.html badge"),
    ("configurator/ui/app.js", re.compile(r'(vb\.textContent\s*=\s*`v\$\{vi\.repoVersion\s*\|\|\s*")([^"]+)("\}\$\{sha\}`)'), "app.js fallback"),
    (
        "window-decoration/material-decoration/CMakeLists.txt",
        re.compile(r'(set\(UNITY_AMBIANCE_VERSION\s+")([^"]+)("\))'),
        "CMakeLists.txt fallback",
    ),
    (
        "scripts/generate-assets.py",
        re.compile(r'(\(ROOT / "VERSION"\)\.read_text[^\n]*else\s+")([^"]+)(")'),
        "generate-assets.py fallback",
    ),
    (
        "scripts/generate-icon-themes.py",
        re.compile(r'(\(ROOT / "VERSION"\)\.read_text[^\n]*else\s+")([^"]+)(")'),
        "generate-icon-themes.py fallback",
    ),
    (
        "scripts/generate-look-and-feel.py",
        re.compile(r'(\(ROOT / "VERSION"\)\.read_text[^\n]*else\s+")([^"]+)(")'),
        "generate-look-and-feel.py fallback",
    ),
    (
        "scripts/generate-plasma-styles.py",
        re.compile(r'(\(ROOT / "VERSION"\)\.read_text[^\n]*else\s+")([^"]+)(")'),
        "generate-plasma-styles.py fallback",
    ),
    ("docs/implementation-status.md", re.compile(r"(Release\s+`)([^`]+)(`)"), "docs/implementation-status.md"),
    ("docs/installation.md", re.compile(r"(unity-ambiance-plasma6_)([0-9][^_\s]+)(_all\.deb)"), "docs/installation.md deb"),
    ("packaging/README.md", re.compile(r"(unity-ambiance-plasma6_)([0-9][^_\s]+)(_all\.deb)"), "packaging/README.md deb"),
    ("wiki/Home.md", re.compile(r"(\*\*Unity Ambiance for KDE Plasma 6\*\*\s+\(`v)([^`]+)(`\))"), "wiki/Home.md header"),
    ("wiki/Installation.md", re.compile(r"(unity-ambiance-plasma6_)([0-9][^_\s]+)(_all\.deb)"), "wiki/Installation.md deb"),
    (
        "packaging/flatpak/io.github.sexol123.UnityAmbianceConfigurator.metainfo.xml",
        re.compile(r'(<releases>\s*<release version=")([^"]+)(")'),
        "Flatpak AppStream metainfo release",
    ),
    (
        "README.md",
        re.compile(r"(UnityAmbianceConfigurator-)([0-9][^-\s]+)(-x86_64\.flatpak)"),
        "README.md flatpak bundle version",
    ),
]


def _iter_metadata_files(root: Path) -> list[Path]:
    out: list[Path] = []
    for p in sorted(root.rglob("metadata.json")):
        if any(part in SKIP_PARTS for part in p.parts):
            continue
        out.append(p)
    return out


def read_repo_version(root: Path) -> str:
    vf = root / "VERSION"
    if not vf.is_file():
        raise FileNotFoundError(f"VERSION file not found: {vf}")
    return vf.read_text(encoding="utf-8").strip()


def check_versions(root: Path) -> list[str]:
    expected = read_repo_version(root)
    mismatches: list[str] = []
    if not SEMVER_RE.match(expected):
        mismatches.append(f"VERSION invalid: {expected!r}")

    for mp in _iter_metadata_files(root):
        try:
            data = json.loads(mp.read_text(encoding="utf-8"))
        except Exception as exc:
            mismatches.append(f"{mp.relative_to(root)}: invalid JSON ({exc})")
            continue
        ver = data.get("KPlugin", {}).get("Version")
        if ver is not None and ver != expected:
            mismatches.append(f"{mp.relative_to(root)}: KPlugin.Version={ver!r} != {expected!r}")

    for rel, pat, label in PATTERN_SPECS:
        fp = root / rel
        if not fp.is_file():
            mismatches.append(f"{rel}: file missing ({label})")
            continue
        txt = fp.read_text(encoding="utf-8")
        matches = list(pat.finditer(txt))
        if not matches:
            mismatches.append(f"{rel}: version pattern not found ({label})")
            continue
        for m in matches:
            if m.group(2) != expected:
                mismatches.append(f"{rel}: {label}={m.group(2)!r} != {expected!r}")

    return mismatches


def bump_versions(root: Path, new_version: str, *, dry_run: bool = False) -> list[Path]:
    if not SEMVER_RE.match(new_version):
        raise ValueError(f"Invalid SemVer version: {new_version!r} (expected X.Y.Z)")

    changed: list[Path] = []
    vf = root / "VERSION"
    if not vf.is_file() or vf.read_text(encoding="utf-8").strip() != new_version:
        changed.append(vf)
        if not dry_run:
            vf.write_text(f"{new_version}\n", encoding="utf-8")

    for mp in _iter_metadata_files(root):
        txt = mp.read_text(encoding="utf-8")
        data = json.loads(txt)
        cur = data.get("KPlugin", {}).get("Version")
        if cur and cur != new_version:
            new_txt = re.sub(
                r'("Version"\s*:\s*")[^"]+(")',
                lambda m: f"{m.group(1)}{new_version}{m.group(2)}",
                txt,
                count=1,
            )
            changed.append(mp)
            if not dry_run:
                mp.write_text(new_txt, encoding="utf-8")

    for rel, pat, _label in PATTERN_SPECS:
        fp = root / rel
        if not fp.is_file():
            continue
        txt = fp.read_text(encoding="utf-8")
        sub_fn: Callable[[re.Match[str]], str] = lambda m: f"{m.group(1)}{new_version}{m.group(3)}"
        new_txt, count = pat.subn(sub_fn, txt)
        if count and new_txt != txt:
            changed.append(fp)
            if not dry_run:
                fp.write_text(new_txt, encoding="utf-8")

    return changed


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check or bump Unity Ambiance version across the repo.")
    parser.add_argument("version", nargs="?", help="New semantic version (e.g. 1.5.4)")
    parser.add_argument("--check", action="store_true", help="Verify all tracked version locations match VERSION")
    parser.add_argument("--dry-run", action="store_true", help="Preview files that would change without writing")
    parser.add_argument("--root", type=Path, default=ROOT, help="Repository root (default: auto)")
    args = parser.parse_args(argv)

    root = args.root.resolve()
    if args.check:
        mismatches = check_versions(root)
        if mismatches:
            for m in mismatches:
                print(f"MISMATCH: {m}", file=sys.stderr)
            return 1
        print(f"bump-version --check: OK (VERSION={read_repo_version(root)}, {len(_iter_metadata_files(root))} metadata.json + {len(PATTERN_SPECS)} synced references)")
        return 0

    if not args.version:
        parser.error("provide a target version (e.g. 1.5.4) or pass --check")

    changed = bump_versions(root, args.version.strip(), dry_run=args.dry_run)
    prefix = "[dry-run] " if args.dry_run else ""
    for p in changed:
        print(f"{prefix}updated {p.relative_to(root)}")
    print(f"{prefix}version -> {args.version.strip()} ({len(changed)} file(s)); update CHANGELOG.md with release notes if releasing.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
