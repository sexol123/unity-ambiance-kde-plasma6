#!/usr/bin/env python3
"""Sandboxed tests for versioning, local drift/ABI detection, migrations, and update checks."""
from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, str(path))
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main() -> int:
    passed = 0
    failed = 0

    def check(cond: bool, msg: str) -> None:
        nonlocal passed, failed
        if cond:
            passed += 1
            print(f"  [ok]   {msg}")
        else:
            failed += 1
            print(f"  [FAIL] {msg}", file=sys.stderr)

    vc = load_module("version_check", ROOT / "scripts/version-check.py")
    sys.path.insert(0, str(ROOT / "configurator"))
    import state as state_mod

    # 1. Single source of truth VERSION file matches scripts/lib.sh & install.sh --version
    repo_ver = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
    check(bool(repo_ver) and vc.read_repo_version(ROOT) == repo_ver, f"VERSION file readable ({repo_ver})")
    inst_ver = subprocess.check_output(
        [str(ROOT / "scripts/install.sh"), "--version"], text=True
    ).strip()
    check(inst_ver == repo_ver, f"scripts/install.sh --version matches VERSION ({inst_ver})")

    # 2. SemVer comparison rules
    check(vc.compare_versions("1.2.0", "1.3.0") == -1, "1.2.0 < 1.3.0")
    check(vc.compare_versions("1.3.0", "1.3.0") == 0, "1.3.0 == 1.3.0")
    check(vc.compare_versions("1.3.0-rc.1", "1.3.0") == -1, "1.3.0-rc.1 < 1.3.0")
    check(vc.compare_versions("v1.10.0", "1.9.9") == 1, "v1.10.0 > 1.9.9")
    check(vc.minor_abi("6.7.4") == (6, 7), "minor_abi parses 6.7.4 -> (6, 7)")

    # 3. Deterministic C++ decoration source hash
    h1 = vc.compute_decoration_source_hash(ROOT)
    h2 = vc.compute_decoration_source_hash(ROOT)
    check(len(h1) == 16 and h1 == h2, f"deterministic C++ decoration source hash ({h1})")

    # 4. Offline local drift & ABI detection
    with tempfile.TemporaryDirectory(prefix="unity-ver-test-") as td:
        tmp = Path(td)
        dh = tmp / "share"
        st_dir = dh / "unity-ambiance"
        st_dir.mkdir(parents=True)

        # 4a. Not installed yet
        info0 = vc.inspect_version_state(ROOT, data_home=dh, offline=True)
        check(info0["status"] == "not-installed" and not info0["upgradeAvailable"], "reports not-installed when manifest absent")

        # 4b. Legacy v1.2.0 schemaVersion=1 manifest + stale flat plugin
        flat_so = st_dir / "qt6/plugins/org.kde.kdecoration3/org.ambiance.unity.flat.decoration.so"
        main_so = st_dir / "qt6/plugins/org.kde.kdecoration3/org.ambiance.unity.decoration.so"
        flat_so.parent.mkdir(parents=True)
        flat_so.write_bytes(b"x")
        main_so.write_bytes(b"x")
        (st_dir / "install-manifest.json").write_text(
            json.dumps({"schemaVersion": 1, "version": "1.2.0", "targets": []}),
            encoding="utf-8",
        )
        info1 = vc.inspect_version_state(
            ROOT, data_home=dh, offline=True, plasma_version_override="6.7.4", qt_version_override="6.10.2"
        )
        check(info1["status"] == "local-upgrade-available", "detects local-upgrade-available from 1.2.0")
        check("version_bumped" in info1["reasons"], "flags version_bumped")
        check("migration_pending" in info1["reasons"], "flags migration_pending for schemaVersion=1")
        check("stale_flat_plugin" in info1["reasons"], "detects obsolete flat plugin")
        check("cpp_sources_changed" in info1["reasons"] and info1["needsDecorationRebuild"], "flags C++ rebuild when decorationSourceHash missing")

        # 4c. Same version & hash, but Plasma minor ABI upgraded (6.6 -> 6.7)
        flat_so.unlink()
        (st_dir / "install-manifest.json").write_text(
            json.dumps({
                "schemaVersion": vc.MANIFEST_SCHEMA_VERSION,
                "version": repo_ver,
                "gitCommit": info0["repoCommit"],
                "migrationEpoch": vc.MIGRATION_EPOCH,
                "decorationSourceHash": h1,
                "plasmaVersion": "6.6.2",
                "qtVersion": "6.10.2",
                "targets": [],
            }),
            encoding="utf-8",
        )
        info2 = vc.inspect_version_state(
            ROOT, data_home=dh, offline=True, plasma_version_override="6.7.4", qt_version_override="6.10.2"
        )
        check(info2["status"] == "rebuild-recommended" and info2["needsDecorationRebuild"], "detects Plasma 6.6 -> 6.7 ABI upgrade requiring decoration rebuild")
        check("plasma_abi_changed" in info2["reasons"], "flags plasma_abi_changed")

        # 4d. Everything matches -> up-to-date
        info3 = vc.inspect_version_state(
            ROOT, data_home=dh, offline=True, plasma_version_override="6.6.5", qt_version_override="6.10.3"
        )
        check(info3["status"] == "up-to-date" and not info3["upgradeAvailable"] and not info3["needsDecorationRebuild"], "reports up-to-date when version, hash & minor ABI match")

    # 5. Pure GitHub payload parser (release, tag fallback, commit fallback)
    rel_newer = vc.parse_github_release_payload(
        {"tag_name": "v1.4.0", "html_url": "https://github.com/sexol123/unity-ambiance-kde-plasma6/releases/tag/v1.4.0", "body": "Notes"},
        None,
        None,
        "1.3.0",
        "abc1234",
        "sexol123/unity-ambiance-kde-plasma6",
    )
    check(rel_newer["remoteStatus"] == "ok" and rel_newer["updateAvailable"] and rel_newer["latestVersion"] == "1.4.0", "GitHub release parser detects newer release v1.4.0")

    tag_same = vc.parse_github_release_payload(
        None,
        [{"name": "v1.3.0"}],
        {"sha": "abc1234567890", "commit": {"committer": {"date": "2026-12-24T00:00:00Z"}}},
        "1.3.0",
        "abc1234",
        "sexol123/unity-ambiance-kde-plasma6",
    )
    check(tag_same["remoteStatus"] == "ok" and not tag_same["updateAvailable"] and tag_same["source"] == "tag", "GitHub tag fallback reports up-to-date for matching tag")

    commit_newer = vc.parse_github_release_payload(
        None,
        None,
        {"sha": "deadbeef12345", "html_url": "https://github.com/sexol123/unity-ambiance-kde-plasma6/commit/deadbeef"},
        "1.3.0",
        "abc1234",
        "sexol123/unity-ambiance-kde-plasma6",
    )
    check(commit_newer["remoteStatus"] == "ok" and commit_newer["updateAvailable"] and commit_newer["source"] == "commit", "GitHub commit fallback detects newer main commit")

    # 6. Sandboxed install.sh upgrade migration (v1.2.0 -> v1.3.0 clears stale caches & writes schemaVersion=2)
    with tempfile.TemporaryDirectory(prefix="unity-upgrade-sandbox-") as td:
        tmp = Path(td)
        home = tmp / "home"
        cfg = home / ".config"
        data = home / ".local/share"
        cache = home / ".cache"
        st_dir = data / "unity-ambiance"
        (st_dir / "qt6/plugins/org.kde.kdecoration3").mkdir(parents=True)
        cfg.mkdir(parents=True)
        cache.mkdir(parents=True)

        stale_cache = cache / "plasma_theme_UnityAmbiance6-Dark.kcache"
        stale_cache.write_bytes(b"stale")
        stale_flat = st_dir / "qt6/plugins/org.kde.kdecoration3/org.ambiance.unity.flat.decoration.so"
        stale_flat.write_bytes(b"old")
        kdec_rc = cfg / "kdecoration_unityambiancerc"
        kdec_rc.write_text("[Windeco]\nUnityButtonStyle=ButtonBreeze\nOutlineActive=true\nUseCustomBorderColors=false\n", encoding="utf-8")
        applets_rc = cfg / "plasma-org.kde.plasma.desktop-appletsrc"
        applets_rc.write_text(
            "[Containments][1][Applets][2]\n"
            "plugin=com.github.antroids.application-title-bar\n\n"
            "[Containments][1][Applets][2][Configuration][Appearance]\n"
            "widgetButtonsIconsTheme=0\n",
            encoding="utf-8",
        )
        (st_dir / "install-manifest.json").write_text(
            json.dumps({"schemaVersion": 1, "version": "1.2.0", "targets": []}),
            encoding="utf-8",
        )

        env = os.environ.copy()
        env.update({
            "HOME": str(home),
            "XDG_CONFIG_HOME": str(cfg),
            "XDG_DATA_HOME": str(data),
            "XDG_CACHE_HOME": str(cache),
            "UNITY_AMBIANCE_SANDBOX": "1",
            "UNITY_AMBIANCE_BACKUP_ROOT": str(tmp / "backups"),
        })
        proc = subprocess.run(
            [str(ROOT / "scripts/install.sh"), "--skip-validation"],
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        check(proc.returncode == 0, f"sandboxed upgrade install.sh exits 0 (rc={proc.returncode})")
        check(not stale_cache.exists(), "upgrade migration cleared stale Plasma theme cache")
        check(not stale_flat.exists(), "upgrade migration removed obsolete user-local flat plugin")
        check("OutlineActive=false" in kdec_rc.read_text(encoding="utf-8"), "upgrade migration disabled default white window OutlineActive")
        check("widgetButtonsIconsTheme=1" in applets_rc.read_text(encoding="utf-8"), "upgrade migration switched Breeze top-bar buttons from Plasma (0) to Breeze (1)")
        new_mf = json.loads((st_dir / "install-manifest.json").read_text(encoding="utf-8"))
        check(new_mf.get("schemaVersion") == 2 and new_mf.get("version") == repo_ver, "install-manifest upgraded to schemaVersion=2 with current VERSION")
        check(new_mf.get("previousVersion") == "1.2.0", "install-manifest records previousVersion=1.2.0")
        check(new_mf.get("migrationEpoch") == vc.MIGRATION_EPOCH and bool(new_mf.get("decorationSourceHash")), "install-manifest records migrationEpoch and decorationSourceHash")

    # 7. Configurator state & upgrade command builder
    up_cmd = state_mod.build_command("upgrade", {"rebuildDecoration": True, "pull": True}, ROOT)
    check("--upgrade" in up_cmd and "--rebuild-decoration" in up_cmd and "--pull" in up_cmd, "build_command('upgrade') constructs validated setup.sh --upgrade argv")

    # 8. Every package metadata.json matches single-source VERSION
    stale_meta = []
    for mp in sorted(ROOT.rglob("metadata.json")):
        if any(part in mp.parts for part in ("kde-backups", "build", "stage", ".git")):
            continue
        md = json.loads(mp.read_text(encoding="utf-8"))
        mv = md.get("KPlugin", {}).get("Version")
        if mv and mv != repo_ver:
            stale_meta.append(f"{mp.relative_to(ROOT)}={mv}")
    check(not stale_meta, f"all package metadata.json files match VERSION {repo_ver} (mismatches: {stale_meta})")

    # 9. Single-command bump-version.py --check and isolated bump round-trip
    import importlib.util as _iu
    import shutil as _sh
    bv_spec = _iu.spec_from_file_location("bump_version", str(ROOT / "scripts/bump-version.py"))
    assert bv_spec and bv_spec.loader
    bv = _iu.module_from_spec(bv_spec)
    bv_spec.loader.exec_module(bv)

    live_mismatches = bv.check_versions(ROOT)
    check(not live_mismatches, f"bump-version --check passes across live repo (mismatches: {live_mismatches})")

    with tempfile.TemporaryDirectory(prefix="unity-bump-test-") as td:
        troot = Path(td)
        (troot / "VERSION").write_text(f"{repo_ver}\n", encoding="utf-8")
        sample_meta = ROOT / "plasmoids/org.ambiance.unity.session/metadata.json"
        (troot / "plasmoids/org.ambiance.unity.session").mkdir(parents=True)
        _sh.copy2(sample_meta, troot / "plasmoids/org.ambiance.unity.session/metadata.json")
        for rel, _pat, _lbl in bv.PATTERN_SPECS:
            dst = troot / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            _sh.copy2(ROOT / rel, dst)
        bv.bump_versions(troot, "9.9.9")
        tmp_mismatches = bv.check_versions(troot)
        check(
            bv.read_repo_version(troot) == "9.9.9" and not tmp_mismatches,
            f"bump-version.py updates VERSION, metadata.json, fallbacks & docs cleanly (mismatches: {tmp_mismatches})",
        )

    print(f"Versioning & upgrade tests: {'PASS' if failed == 0 else 'FAIL'} ({passed} assertions)")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
