#!/usr/bin/env python3
"""Versioning, local drift/ABI detection, migration planning, and optional GitHub update checks.

Zero third-party dependencies. Safe offline and in sandboxed CI environments.
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

# Bump when an upgrade adds automatic cleanup/cache/config migrations.
# Epoch 4 switches Breeze top-bar Application Title Bar button source from
# index 0 (Plasma icons, which add a glowing highlight to checked Maximize)
# to index 1 (implicit Breeze icons).
MIGRATION_EPOCH = 4
MANIFEST_SCHEMA_VERSION = 2
DEFAULT_GITHUB_REPO = "sexol123/unity-ambiance-kde-plasma6"
REMOTE_CACHE_TTL_SECONDS = 6 * 3600

SEMVER_RE = re.compile(
    r"^v?(?P<maj>\d+)(?:\.(?P<min>\d+))?(?:\.(?P<pat>\d+))?(?:-(?P<pre>[0-9A-Za-z.-]+))?"
)
GITHUB_REMOTE_RE = re.compile(
    r"(?:github\.com[:/])(?P<owner>[A-Za-z0-9_.-]+)/(?P<repo>[A-Za-z0-9_.-]+?)(?:\.git)?$"
)
CPP_HASH_EXTS = {".h", ".hh", ".hpp", ".c", ".cc", ".cpp", ".kcfg", ".kcfgc", ".ui"}


def parse_semver(raw: str | None) -> tuple[int, int, int, int, str]:
    """Return a sortable SemVer key (maj, min, pat, is_stable, pre).

    Stable releases sort strictly higher than pre-releases of the same triplet
    (e.g. 1.3.0-rc.1 < 1.3.0).
    """
    if not raw:
        return (0, 0, 0, 0, "")
    m = SEMVER_RE.match(raw.strip())
    if not m:
        return (0, 0, 0, 0, "")
    maj = int(m.group("maj") or 0)
    minor = int(m.group("min") or 0)
    pat = int(m.group("pat") or 0)
    pre = m.group("pre") or ""
    return (maj, minor, pat, 0 if pre else 1, pre)


def compare_versions(a: str | None, b: str | None) -> int:
    """Return -1 if a < b, 0 if equal, 1 if a > b."""
    ka, kb = parse_semver(a), parse_semver(b)
    if ka < kb:
        return -1
    if ka > kb:
        return 1
    return 0


def minor_abi(ver: str | None) -> tuple[int, int] | None:
    if not ver:
        return None
    m = re.search(r"(\d+)\.(\d+)", ver)
    if not m:
        return None
    return (int(m.group(1)), int(m.group(2)))


def read_repo_version(project_root: Path) -> str:
    vf = project_root / "VERSION"
    if vf.is_file():
        val = vf.read_text(encoding="utf-8", errors="replace").strip()
        if val:
            return val
    # Fallback: parse VERSION="..." from scripts/lib.sh
    lib = project_root / "scripts" / "lib.sh"
    if lib.is_file():
        m = re.search(r'^VERSION="([^"]+)"', lib.read_text(encoding="utf-8", errors="replace"), re.M)
        if m:
            return m.group(1).strip()
    return "0.0.0"


def _git_out(project_root: Path, *args: str) -> str:
    if not (project_root / ".git").exists() or not shutil.which("git"):
        return ""
    try:
        return subprocess.check_output(
            ["git", "-C", str(project_root), *args],
            text=True,
            stderr=subprocess.DEVNULL,
            timeout=3,
        ).strip()
    except Exception:
        return ""


def detect_github_repo(project_root: Path) -> str:
    override = os.environ.get("UNITY_AMBIANCE_UPDATE_REPO", "").strip()
    if override and "/" in override:
        return override
    url = _git_out(project_root, "remote", "get-url", "origin")
    if url:
        m = GITHUB_REMOTE_RE.search(url)
        if m:
            return f"{m.group('owner')}/{m.group('repo')}"
    return DEFAULT_GITHUB_REPO


def compute_decoration_source_hash(project_root: Path) -> str:
    """Deterministic short SHA-256 of C++ decoration & GlobalMenu QML plugin sources."""
    src_dir = project_root / "window-decoration" / "material-decoration" / "src"
    if not src_dir.is_dir():
        return ""
    h = hashlib.sha256()
    files: list[Path] = []
    for p in src_dir.rglob("*"):
        if not p.is_file():
            continue
        if p.name == "CMakeLists.txt" or p.suffix.lower() in CPP_HASH_EXTS:
            files.append(p)
    top_cmake = project_root / "window-decoration" / "material-decoration" / "CMakeLists.txt"
    if top_cmake.is_file():
        files.append(top_cmake)
    for p in sorted(files, key=lambda x: x.relative_to(project_root).as_posix()):
        rel = p.relative_to(project_root).as_posix().encode("utf-8")
        h.update(rel)
        h.update(b"\0")
        h.update(p.read_bytes())
        h.update(b"\0")
    return h.hexdigest()[:16]


def detect_plasma_version() -> str:
    for pattern_base in ("/usr/lib", "/usr/lib64"):
        base = Path(pattern_base)
        if not base.is_dir():
            continue
        for candidate in list(base.glob("libPlasma.so.6.*")) + list(base.glob("*/libPlasma.so.6.*")):
            m = re.search(r"(6\.\d+(?:\.\d+)?)", candidate.name)
            if m:
                return m.group(1)
    if shutil.which("plasmashell"):
        try:
            out = subprocess.check_output(
                ["plasmashell", "--version"], text=True, stderr=subprocess.DEVNULL, timeout=3
            )
            m = re.search(r"(\d+\.\d+(?:\.\d+)?)", out)
            if m:
                return m.group(1)
        except Exception:
            pass
    if shutil.which("dpkg-query"):
        try:
            out = subprocess.check_output(
                ["dpkg-query", "-W", "-f=${Version}\n", "plasma-workspace"],
                text=True,
                stderr=subprocess.DEVNULL,
                timeout=3,
            )
            m = re.search(r"(6\.\d+(?:\.\d+)?)", out)
            if m:
                return m.group(1)
        except Exception:
            pass
    return ""


def detect_qt_version() -> str:
    for cmd in (["qmake6", "-query", "QT_VERSION"], ["qtpaths6", "--qt-version"]):
        if shutil.which(cmd[0]):
            try:
                out = subprocess.check_output(cmd, text=True, stderr=subprocess.DEVNULL, timeout=3).strip()
                m = re.search(r"(6\.\d+(?:\.\d+)?)", out)
                if m:
                    return m.group(1)
            except Exception:
                pass
    for pattern_base in ("/usr/lib", "/usr/lib64"):
        base = Path(pattern_base)
        if not base.is_dir():
            continue
        for candidate in list(base.glob("libQt6Core.so.6.*")) + list(base.glob("*/libQt6Core.so.6.*")):
            m = re.search(r"(6\.\d+(?:\.\d+)?)", candidate.name)
            if m:
                return m.group(1)
    return ""


def _has_stale_flat_plugin(data_home: Path) -> bool:
    candidates = [
        data_home / "unity-ambiance/qt6/plugins/org.kde.kdecoration3/org.ambiance.unity.flat.decoration.so",
    ]
    for d in (
        Path("/usr/lib/x86_64-linux-gnu/qt6/plugins/org.kde.kdecoration3"),
        Path("/usr/lib/aarch64-linux-gnu/qt6/plugins/org.kde.kdecoration3"),
        Path("/usr/lib64/qt6/plugins/org.kde.kdecoration3"),
        Path("/usr/lib/qt6/plugins/org.kde.kdecoration3"),
    ):
        candidates.append(d / "org.ambiance.unity.flat.decoration.so")
    return any(p.is_file() for p in candidates)


def _has_installed_lim_plugin(data_home: Path) -> bool:
    candidates = [
        data_home / "unity-ambiance/qt6/plugins/org.kde.kdecoration3/org.ambiance.unity.decoration.so",
    ]
    for d in (
        Path("/usr/lib/x86_64-linux-gnu/qt6/plugins/org.kde.kdecoration3"),
        Path("/usr/lib/aarch64-linux-gnu/qt6/plugins/org.kde.kdecoration3"),
        Path("/usr/lib64/qt6/plugins/org.kde.kdecoration3"),
        Path("/usr/lib/qt6/plugins/org.kde.kdecoration3"),
    ):
        candidates.append(d / "org.ambiance.unity.decoration.so")
    return any(p.is_file() for p in candidates)


def read_install_manifest(data_home: Path) -> dict[str, Any]:
    manifest_path = data_home / "unity-ambiance" / "install-manifest.json"
    if not manifest_path.is_file():
        return {}
    try:
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def parse_github_release_payload(
    release_data: dict[str, Any] | None,
    tags_data: list[dict[str, Any]] | None,
    commit_data: dict[str, Any] | None,
    repo_version: str,
    repo_commit: str,
    github_repo: str,
) -> dict[str, Any]:
    """Pure parser for GitHub API payloads (easily unit-tested offline)."""
    latest_version = ""
    release_url = f"https://github.com/{github_repo}"
    release_notes = ""
    published_at = ""
    source = "none"

    if isinstance(release_data, dict) and release_data.get("tag_name"):
        latest_version = str(release_data["tag_name"]).lstrip("v").strip()
        release_url = str(release_data.get("html_url") or release_url)
        release_notes = str(release_data.get("body") or "").strip()[:600]
        published_at = str(release_data.get("published_at") or "")
        source = "release"
    elif isinstance(tags_data, list) and tags_data:
        first = tags_data[0]
        if isinstance(first, dict) and first.get("name"):
            latest_version = str(first["name"]).lstrip("v").strip()
            release_url = f"https://github.com/{github_repo}/releases/tag/{first['name']}"
            source = "tag"

    latest_commit = ""
    latest_commit_date = ""
    if isinstance(commit_data, dict):
        sha = str(commit_data.get("sha") or "")
        if sha:
            latest_commit = sha[:7]
        commit_obj = commit_data.get("commit")
        if isinstance(commit_obj, dict):
            committer = commit_obj.get("committer") or commit_obj.get("author") or {}
            if isinstance(committer, dict):
                latest_commit_date = str(committer.get("date") or "")
        if source == "none" and latest_commit:
            source = "commit"
            release_url = str(commit_data.get("html_url") or f"https://github.com/{github_repo}/commits/main")

    update_available = False
    if latest_version:
        update_available = compare_versions(latest_version, repo_version) > 0
    elif latest_commit and repo_commit:
        update_available = not (
            latest_commit.startswith(repo_commit) or repo_commit.startswith(latest_commit)
        )

    return {
        "remoteStatus": "ok" if source != "none" else "empty",
        "source": source,
        "repo": github_repo,
        "latestVersion": latest_version or None,
        "latestCommit": latest_commit or None,
        "publishedAt": published_at or latest_commit_date or None,
        "releaseUrl": release_url,
        "releaseNotes": release_notes,
        "updateAvailable": update_available,
        "checkedAt": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    }


def _http_get_json(url: str, timeout: float = 4.0) -> tuple[int, Any]:
    req = urllib.request.Request(
        url,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "unity-ambiance-plasma6-updater",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            return resp.status, json.loads(raw)
    except urllib.error.HTTPError as exc:
        return exc.code, None
    except Exception:
        return 0, None


def read_remote_cache(data_home: Path) -> dict[str, Any] | None:
    cache_path = data_home / "unity-ambiance" / "update-check-cache.json"
    if not cache_path.is_file():
        return None
    try:
        data = json.loads(cache_path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            return None
        ts = float(data.get("checkedEpoch") or 0)
        if time.time() - ts <= REMOTE_CACHE_TTL_SECONDS:
            return data
    except Exception:
        pass
    return None


def write_remote_cache(data_home: Path, payload: dict[str, Any]) -> None:
    cache_path = data_home / "unity-ambiance" / "update-check-cache.json"
    try:
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        to_write = dict(payload)
        to_write["checkedEpoch"] = time.time()
        cache_path.write_text(json.dumps(to_write, indent=2) + "\n", encoding="utf-8")
    except OSError:
        pass


def fetch_remote_update(
    project_root: Path,
    data_home: Path,
    *,
    repo_version: str,
    repo_commit: str,
    force: bool = False,
    offline: bool = False,
    github_repo: str | None = None,
) -> dict[str, Any]:
    slug = github_repo or detect_github_repo(project_root)
    if offline or os.environ.get("UNITY_AMBIANCE_SANDBOX") == "1":
        return {
            "remoteStatus": "offline",
            "source": "none",
            "repo": slug,
            "latestVersion": None,
            "latestCommit": None,
            "publishedAt": None,
            "releaseUrl": f"https://github.com/{slug}",
            "releaseNotes": "",
            "updateAvailable": False,
            "checkedAt": None,
        }

    if not force:
        cached = read_remote_cache(data_home)
        if cached and cached.get("repo") == slug:
            # Re-evaluate updateAvailable against current local repo version/commit.
            lv = cached.get("latestVersion")
            lc = cached.get("latestCommit")
            if lv:
                cached["updateAvailable"] = compare_versions(lv, repo_version) > 0
            elif lc and repo_commit:
                cached["updateAvailable"] = not (
                    str(lc).startswith(repo_commit) or repo_commit.startswith(str(lc))
                )
            cached["cached"] = True
            return cached

    base = f"https://api.github.com/repos/{slug}"
    rc_rel, rel_data = _http_get_json(f"{base}/releases/latest")
    if rc_rel == 0:
        return {
            "remoteStatus": "offline",
            "source": "none",
            "repo": slug,
            "latestVersion": None,
            "latestCommit": None,
            "publishedAt": None,
            "releaseUrl": f"https://github.com/{slug}",
            "releaseNotes": "",
            "updateAvailable": False,
            "checkedAt": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "error": "Could not reach GitHub API (offline or timeout)",
        }

    tags_data = None
    commit_data = None
    if rc_rel != 200:
        rc_tags, tags_payload = _http_get_json(f"{base}/tags?per_page=1")
        if rc_tags == 200 and isinstance(tags_payload, list):
            tags_data = tags_payload
    rc_commit, commit_payload = _http_get_json(f"{base}/commits/main")
    if rc_commit == 200 and isinstance(commit_payload, dict):
        commit_data = commit_payload

    parsed = parse_github_release_payload(
        rel_data if rc_rel == 200 else None,
        tags_data,
        commit_data,
        repo_version,
        repo_commit,
        slug,
    )
    parsed["cached"] = False
    if parsed["remoteStatus"] == "ok":
        write_remote_cache(data_home, parsed)
    return parsed


def inspect_version_state(
    project_root: Path,
    *,
    data_home: Path | None = None,
    check_remote: bool = False,
    force_remote: bool = False,
    offline: bool = False,
    github_repo: str | None = None,
    plasma_version_override: str | None = None,
    qt_version_override: str | None = None,
) -> dict[str, Any]:
    """Compute complete local version, drift, ABI, migration, and optional remote update status."""
    dh = data_home or Path(os.environ.get("XDG_DATA_HOME") or (Path.home() / ".local/share"))
    repo_version = read_repo_version(project_root)
    repo_commit = _git_out(project_root, "rev-parse", "--short", "HEAD")
    repo_branch = _git_out(project_root, "rev-parse", "--abbrev-ref", "HEAD")
    repo_commit_date = _git_out(project_root, "log", "-1", "--format=%cs")
    repo_dirty = bool(_git_out(project_root, "status", "--porcelain", "--untracked-files=no"))
    repo_deco_hash = compute_decoration_source_hash(project_root)

    cur_plasma = plasma_version_override if plasma_version_override is not None else detect_plasma_version()
    cur_qt = qt_version_override if qt_version_override is not None else detect_qt_version()
    session_type = (os.environ.get("XDG_SESSION_TYPE") or "").strip().lower()

    manifest = read_install_manifest(dh)
    installed = bool(manifest)
    inst_version = str(manifest.get("version") or "") or None
    inst_commit = str(manifest.get("gitCommit") or "") or None
    inst_at = str(manifest.get("installedAt") or "") or None
    inst_schema = int(manifest.get("schemaVersion") or 1) if installed else 0
    inst_epoch = int(manifest.get("migrationEpoch") or (1 if installed else 0))
    inst_deco_hash = str(manifest.get("decorationSourceHash") or "") or None
    inst_plasma = str(manifest.get("plasmaVersion") or "") or None
    inst_qt = str(manifest.get("qtVersion") or "") or None
    lim_installed = _has_installed_lim_plugin(dh)
    stale_flat = _has_stale_flat_plugin(dh)

    reasons: list[str] = []
    migrations: list[str] = []
    needs_deco_rebuild = False
    needs_plasma_restart = False
    needs_kwin_relogin = False

    if not installed:
        status = "not-installed"
    else:
        ver_cmp = compare_versions(repo_version, inst_version)
        if ver_cmp > 0:
            reasons.append("version_bumped")
            needs_plasma_restart = True
        elif ver_cmp == 0 and inst_commit and repo_commit and inst_commit != repo_commit:
            reasons.append("git_commit_newer")
            needs_plasma_restart = True

        if inst_epoch < MIGRATION_EPOCH:
            reasons.append("migration_pending")
            needs_plasma_restart = True
            migrations.append("clear_plasma_qml_cache")
            migrations.append("refresh_kvantum_svg_broadcast")
            if inst_schema < MANIFEST_SCHEMA_VERSION:
                migrations.append("upgrade_manifest_v2")

        if stale_flat:
            reasons.append("stale_flat_plugin")
            migrations.append("remove_legacy_flat_plugin")

        if lim_installed and repo_deco_hash:
            if not inst_deco_hash or inst_deco_hash != repo_deco_hash:
                reasons.append("cpp_sources_changed")
                needs_deco_rebuild = True
                needs_plasma_restart = True

        cur_p_abi, inst_p_abi = minor_abi(cur_plasma), minor_abi(inst_plasma)
        if lim_installed and cur_p_abi and inst_p_abi and cur_p_abi != inst_p_abi:
            reasons.append("plasma_abi_changed")
            needs_deco_rebuild = True

        cur_q_abi, inst_q_abi = minor_abi(cur_qt), minor_abi(inst_qt)
        if lim_installed and cur_q_abi and inst_q_abi and cur_q_abi != inst_q_abi:
            reasons.append("qt_abi_changed")
            needs_deco_rebuild = True

        if needs_deco_rebuild and session_type == "wayland":
            needs_kwin_relogin = True

        if "version_bumped" in reasons:
            status = "local-upgrade-available"
        elif needs_deco_rebuild:
            status = "rebuild-recommended"
        elif reasons:
            status = "reinstall-recommended"
        else:
            status = "up-to-date"

    if check_remote:
        remote = fetch_remote_update(
            project_root,
            dh,
            repo_version=repo_version,
            repo_commit=repo_commit,
            force=force_remote,
            offline=offline,
            github_repo=github_repo,
        )
    else:
        cached = read_remote_cache(dh)
        if cached:
            lv = cached.get("latestVersion")
            lc = cached.get("latestCommit")
            if lv:
                cached["updateAvailable"] = compare_versions(lv, repo_version) > 0
            elif lc and repo_commit:
                cached["updateAvailable"] = not (
                    str(lc).startswith(repo_commit) or repo_commit.startswith(str(lc))
                )
            cached["cached"] = True
            remote = cached
        else:
            remote = {
                "remoteStatus": "not-checked",
                "source": "none",
                "repo": github_repo or detect_github_repo(project_root),
                "latestVersion": None,
                "latestCommit": None,
                "publishedAt": None,
                "releaseUrl": f"https://github.com/{github_repo or detect_github_repo(project_root)}",
                "releaseNotes": "",
                "updateAvailable": False,
                "checkedAt": None,
            }

    return {
        "repoVersion": repo_version,
        "repoCommit": repo_commit or None,
        "repoBranch": repo_branch or None,
        "repoCommitDate": repo_commit_date or None,
        "repoDirty": repo_dirty,
        "repoDecorationHash": repo_deco_hash or None,
        "migrationEpoch": MIGRATION_EPOCH,
        "manifestSchemaVersion": MANIFEST_SCHEMA_VERSION,
        "installed": installed,
        "installedVersion": inst_version,
        "installedCommit": inst_commit,
        "installedAt": inst_at,
        "installedMigrationEpoch": inst_epoch,
        "installedDecorationHash": inst_deco_hash,
        "installedPlasmaVersion": inst_plasma,
        "installedQtVersion": inst_qt,
        "currentPlasmaVersion": cur_plasma or None,
        "currentQtVersion": cur_qt or None,
        "status": status,
        "upgradeAvailable": status in ("local-upgrade-available", "rebuild-recommended", "reinstall-recommended"),
        "needsDecorationRebuild": needs_deco_rebuild,
        "needsPlasmaRestart": needs_plasma_restart,
        "needsKwinRelogin": needs_kwin_relogin,
        "reasons": reasons,
        "migrations": migrations,
        "remote": remote,
    }


def _print_human(info: dict[str, Any]) -> None:
    rv = info["repoVersion"]
    rc = f" ({info['repoCommit']})" if info.get("repoCommit") else ""
    print(f"Unity Ambiance for KDE Plasma 6 — v{rv}{rc}")
    if info["installed"]:
        iv = info["installedVersion"] or "unknown"
        ic = f" ({info['installedCommit']})" if info.get("installedCommit") else ""
        print(f"  Installed version : v{iv}{ic}")
    else:
        print("  Installed version : not installed")
    if info.get("currentPlasmaVersion") or info.get("currentQtVersion"):
        print(
            f"  Runtime ABI       : Plasma {info.get('currentPlasmaVersion') or '?'} / Qt {info.get('currentQtVersion') or '?'}"
        )
    print(f"  Local status      : {info['status']}")
    if info["reasons"]:
        print(f"  Upgrade notes     : {', '.join(info['reasons'])}")
    if info["needsDecorationRebuild"]:
        print("  C++ decoration    : rebuild recommended (--rebuild-decoration / ./setup.sh --upgrade)")
    if info["migrations"]:
        print(f"  Auto migrations   : {', '.join(info['migrations'])}")

    rem = info.get("remote") or {}
    rstat = rem.get("remoteStatus")
    if rstat == "ok":
        if rem.get("latestVersion"):
            tag_desc = f"v{rem['latestVersion']} ({rem.get('source')})"
        elif rem.get("latestCommit"):
            tag_desc = f"commit {rem['latestCommit']} on main"
        else:
            tag_desc = "unknown"
        state_lbl = "NEW UPDATE AVAILABLE" if rem.get("updateAvailable") else "up to date"
        print(f"  GitHub ({rem.get('repo')}): {tag_desc} — {state_lbl}")
        if rem.get("updateAvailable") and rem.get("releaseUrl"):
            print(f"  Release / URL     : {rem['releaseUrl']}")
    elif rstat == "offline":
        print(f"  GitHub check      : offline / skipped ({rem.get('error') or 'no network'})")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Unity Ambiance version, upgrade & update checker")
    ap.add_argument("--project-root", default=str(Path(__file__).resolve().parent.parent))
    ap.add_argument("--data-home", default="")
    ap.add_argument("--json", action="store_true", help="Output machine-readable JSON")
    ap.add_argument("--remote", action="store_true", help="Query GitHub Releases/tags/commits")
    ap.add_argument("--force", action="store_true", help="Bypass 6-hour remote cache")
    ap.add_argument("--offline", action="store_true", help="Never make network requests")
    ap.add_argument("--repo", default="", help="Override GitHub owner/repo slug")
    ap.add_argument("--decoration-hash", action="store_true", help="Print C++ decoration source hash and exit")
    args = ap.parse_args(argv)

    root = Path(args.project_root).resolve()
    if args.decoration_hash:
        print(compute_decoration_source_hash(root))
        return 0

    dh = Path(args.data_home).expanduser() if args.data_home else None
    info = inspect_version_state(
        root,
        data_home=dh,
        check_remote=args.remote,
        force_remote=args.force,
        offline=args.offline,
        github_repo=args.repo or None,
    )
    if args.json:
        print(json.dumps(info, indent=2, ensure_ascii=False))
    else:
        _print_human(info)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
