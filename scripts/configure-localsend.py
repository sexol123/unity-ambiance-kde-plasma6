#!/usr/bin/env python3
"""Optional opt-in LocalSend KDE Purpose ('Share -> Send with LocalSend') manager.

Builds and installs integrations/localsend-purpose-kde either user-locally into
$XDG_DATA_HOME/unity-ambiance/qt6/plugins/kf6/purpose/ (default, zero root)
or into the system Qt6 plugin directory when invoked via setup.sh.
Never touches sudo/doas and never overwrites user-crafted ~/.local/bin/localsend_app wrappers.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = PROJECT_ROOT / "integrations" / "localsend-purpose-kde"
STATE_FILENAME = "localsend-purpose-state.json"
PLUGIN_FILENAME = "liblocalsendpurpose.so"
WRAPPER_MARKER = "# Managed by Unity Ambiance (optional LocalSend Purpose tweak)"


def _default_home() -> Path:
    return Path(os.environ.get("HOME") or str(Path.home()))


def _default_data_home(home: Path) -> Path:
    xdg = os.environ.get("XDG_DATA_HOME")
    return Path(xdg) if xdg else (home / ".local" / "share")


def detect_system_qt_plugin_dir() -> Path | None:
    """Return the system Qt6 plugins directory if present on this host."""
    qtpaths = shutil.which("qtpaths6") or shutil.which("qtpaths")
    if qtpaths:
        try:
            out = subprocess.check_output([qtpaths, "--plugin-dir"], text=True, stderr=subprocess.DEVNULL).strip()
            if out and Path(out).is_dir():
                return Path(out)
        except (OSError, subprocess.CalledProcessError):
            pass
    for cand in (
        "/usr/lib/x86_64-linux-gnu/qt6/plugins",
        "/usr/lib/aarch64-linux-gnu/qt6/plugins",
        "/usr/lib64/qt6/plugins",
        "/usr/lib/qt6/plugins",
    ):
        p = Path(cand)
        if p.is_dir():
            return p
    return None


def _is_executable_file(path: Path) -> bool:
    return path.is_file() and os.access(path, os.X_OK)


def detect_localsend_binary(home: Path) -> dict[str, Any]:
    """Locate any installed LocalSend wrapper, system binary, or Flatpak app."""
    wrapper = home / ".local" / "bin" / "localsend_app"
    wrapper_exists = _is_executable_file(wrapper)

    candidates: list[tuple[str, str]] = []
    for name in ("localsend_app", "localsend"):
        found = shutil.which(name)
        if found:
            candidates.append((found, "path"))
    for fixed in ("/opt/localsend_app/localsend_app", "/usr/bin/localsend_app", "/usr/bin/localsend"):
        p = Path(fixed)
        if _is_executable_file(p) and all(c[0] != fixed for c in candidates):
            candidates.append((fixed, "system"))

    flatpak_installed = False
    for fp_dir in (
        home / ".local" / "share" / "flatpak" / "app" / "org.localsend.localsend_app",
        Path("/var/lib/flatpak/app/org.localsend.localsend_app"),
    ):
        if fp_dir.is_dir():
            flatpak_installed = True
            break

    # Underlying target binary for creating ~/.local/bin/localsend_app wrapper
    # excludes the wrapper path itself.
    underlying = ""
    for path_str, _kind in candidates:
        try:
            if Path(path_str).resolve() != wrapper.resolve():
                underlying = path_str
                break
        except OSError:
            if path_str != str(wrapper):
                underlying = path_str
                break

    detected_bin = ""
    if wrapper_exists:
        detected_bin = str(wrapper)
    elif underlying:
        detected_bin = underlying
    elif flatpak_installed:
        detected_bin = "flatpak:org.localsend.localsend_app"

    return {
        "wrapperPath": str(wrapper),
        "wrapperExists": wrapper_exists,
        "underlyingBinary": underlying,
        "flatpakInstalled": flatpak_installed,
        "detectedBinary": detected_bin,
    }


def detect_build_readiness() -> dict[str, Any]:
    """Check whether CMake, C++ compiler, ECM, and KF6::Purpose dev files exist."""
    cmake_bin = shutil.which("cmake")
    cxx_bin = shutil.which("g++") or shutil.which("clang++") or shutil.which("c++")
    has_ecm = any(
        Path(p).is_dir()
        for p in ("/usr/share/ECM/cmake", "/usr/local/share/ECM/cmake")
    )
    purpose_cmake = any(
        Path(p).exists()
        for p in (
            "/usr/lib/x86_64-linux-gnu/cmake/KF6Purpose/KF6PurposeConfig.cmake",
            "/usr/lib/aarch64-linux-gnu/cmake/KF6Purpose/KF6PurposeConfig.cmake",
            "/usr/lib64/cmake/KF6Purpose/KF6PurposeConfig.cmake",
            "/usr/lib/cmake/KF6Purpose/KF6PurposeConfig.cmake",
        )
    )
    if not purpose_cmake:
        purpose_cmake = bool(list(Path("/usr").glob("lib*/**/KF6PurposeConfig.cmake")))

    missing: list[str] = []
    if not cmake_bin:
        missing.append("cmake")
    if not cxx_bin:
        missing.append("g++")
    if not has_ecm:
        missing.append("extra-cmake-modules")
    if not purpose_cmake:
        missing.append("KF6Purpose (libkf6purpose-dev / kf6-purpose-devel)")

    return {
        "ready": not missing,
        "missing": missing,
        "sourcePresent": (SRC_DIR / "CMakeLists.txt").is_file(),
    }


def _state_path(data_home: Path) -> Path:
    return data_home / "unity-ambiance" / STATE_FILENAME


def _read_state(data_home: Path) -> dict[str, Any]:
    sp = _state_path(data_home)
    if not sp.is_file():
        return {}
    try:
        data = json.loads(sp.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def inspect_state(
    *,
    home: Path | None = None,
    data_home: Path | None = None,
    user_qt_plugin_dir: Path | None = None,
    system_qt_plugin_dir: Path | None = None,
) -> dict[str, Any]:
    """Return complete status dict for CLI --detect and the Configurator UI."""
    h = home or _default_home()
    dh = data_home or _default_data_home(h)
    u_dir = user_qt_plugin_dir or (dh / "unity-ambiance" / "qt6" / "plugins")
    s_dir = system_qt_plugin_dir if system_qt_plugin_dir is not None else detect_system_qt_plugin_dir()

    user_so = u_dir / "kf6" / "purpose" / PLUGIN_FILENAME
    sys_so = (s_dir / "kf6" / "purpose" / PLUGIN_FILENAME) if s_dir else None
    saved = _read_state(dh)
    ls_bin = detect_localsend_binary(h)
    build_info = detect_build_readiness()

    user_installed = user_so.is_file()
    sys_installed = bool(sys_so and sys_so.is_file())
    installed = user_installed or sys_installed

    scope = "none"
    if user_installed and sys_installed:
        scope = str(saved.get("scope") or "user")
    elif sys_installed:
        scope = "system"
    elif user_installed:
        scope = "user"

    return {
        "installed": installed,
        "enabled": bool(saved.get("enabled", False)) or installed,
        "scope": scope,
        "userInstalled": user_installed,
        "systemInstalled": sys_installed,
        "userPluginPath": str(user_so),
        "systemPluginPath": str(sys_so) if sys_so else "",
        "installedSystemByUnity": bool(saved.get("installedSystemByUnity", False)),
        "createdWrapper": bool(saved.get("createdWrapper", False)),
        "localSend": ls_bin,
        "build": build_info,
    }


def build_plugin(build_dir: Path | None = None, jobs: int = 0) -> Path:
    """Compile integrations/localsend-purpose-kde and return path to built .so."""
    info = detect_build_readiness()
    if not info["sourcePresent"]:
        raise RuntimeError(f"Plugin source directory missing: {SRC_DIR}")
    if not info["ready"]:
        raise RuntimeError(
            "Missing build dependencies for LocalSend KDE Purpose plugin: "
            + ", ".join(info["missing"])
        )

    if build_dir is None:
        default_build = SRC_DIR / "build"
        if os.access(SRC_DIR, os.W_OK):
            bdir = default_build
        else:
            cache_home = Path(os.environ.get("XDG_CACHE_HOME") or (_default_home() / ".cache"))
            bdir = cache_home / "unity-ambiance" / "localsend-purpose-build"
    else:
        bdir = build_dir

    bdir.mkdir(parents=True, exist_ok=True)
    cfg_cmd = [
        "cmake",
        "-S", str(SRC_DIR),
        "-B", str(bdir),
        "-DCMAKE_BUILD_TYPE=Release",
        "-DBUILD_SHARED_LIBS=ON",
    ]
    subprocess.run(cfg_cmd, check=True)
    parallel = str(jobs if jobs > 0 else (os.cpu_count() or 2))
    subprocess.run(["cmake", "--build", str(bdir), "--parallel", parallel], check=True)

    built_candidates = [
        bdir / "lib" / "kf6" / "purpose" / PLUGIN_FILENAME,
        bdir / "lib" / PLUGIN_FILENAME,
        bdir / "kf6" / "purpose" / PLUGIN_FILENAME,
        bdir / PLUGIN_FILENAME,
    ]
    for cand in built_candidates:
        if cand.is_file():
            return cand
    for match in bdir.rglob(PLUGIN_FILENAME):
        if match.is_file():
            return match
    raise RuntimeError(f"Build succeeded but {PLUGIN_FILENAME} was not produced in {bdir}")


def _refresh_sycoca() -> None:
    if os.environ.get("UNITY_AMBIANCE_SANDBOX") == "1":
        return
    kbuild = shutil.which("kbuildsycoca6") or shutil.which("kbuildsycoca5")
    if kbuild:
        try:
            subprocess.run(
                [kbuild, "--noincremental"],
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=10,
                check=False,
            )
        except Exception:
            pass


def _ensure_wrapper(home: Path, *, dry_run: bool = False) -> tuple[bool, Path]:
    """Create ~/.local/bin/localsend_app wrapper only if absent and underlying app exists.

    Returns (created_by_us, wrapper_path).
    """
    ls = detect_localsend_binary(home)
    wrapper = Path(ls["wrapperPath"])
    if ls["wrapperExists"] or wrapper.exists():
        return (False, wrapper)

    underlying = ls["underlyingBinary"]
    is_flatpak = ls["flatpakInstalled"]
    if not underlying and not is_flatpak:
        return (False, wrapper)

    if dry_run:
        return (True, wrapper)

    wrapper.parent.mkdir(parents=True, exist_ok=True)
    if underlying:
        env_line = "export GDK_BACKEND=x11\n" if underlying.startswith("/opt/localsend_app/") else ""
        content = (
            "#!/bin/sh\n"
            f"{WRAPPER_MARKER}\n"
            f"{env_line}"
            f'exec "{underlying}" "$@"\n'
        )
    else:
        content = (
            "#!/bin/sh\n"
            f"{WRAPPER_MARKER}\n"
            'exec flatpak run org.localsend.localsend_app "$@"\n'
        )
    wrapper.write_text(content, encoding="utf-8")
    mode = wrapper.stat().st_mode
    wrapper.chmod(mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return (True, wrapper)


def _prune_empty_dirs(start: Path, stop_at: Path) -> None:
    cur = start
    while cur != stop_at and cur.is_dir():
        try:
            next(cur.iterdir())
            break
        except StopIteration:
            cur.rmdir()
            cur = cur.parent


def enable_plugin(
    *,
    scope: str = "user",
    create_wrapper: bool = False,
    home: Path | None = None,
    data_home: Path | None = None,
    user_qt_plugin_dir: Path | None = None,
    system_qt_plugin_dir: Path | None = None,
    build_dir: Path | None = None,
    skip_install_copy: bool = False,
    dry_run: bool = False,
) -> dict[str, Any]:
    h = home or _default_home()
    dh = data_home or _default_data_home(h)
    u_dir = user_qt_plugin_dir or (dh / "unity-ambiance" / "qt6" / "plugins")
    s_dir = system_qt_plugin_dir if system_qt_plugin_dir is not None else detect_system_qt_plugin_dir()

    if scope not in ("user", "system"):
        raise ValueError(f"Unsupported scope: {scope}")

    target_dir = (u_dir if scope == "user" else s_dir)
    if target_dir is None:
        raise RuntimeError("Could not detect system Qt6 plugin directory")
    dest_so = target_dir / "kf6" / "purpose" / PLUGIN_FILENAME

    built_so: Path | None = None
    if not dry_run and not skip_install_copy:
        built_so = build_plugin(build_dir=build_dir)
        dest_so.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(built_so, dest_so)

    created_wrapper = False
    wrapper_path = h / ".local" / "bin" / "localsend_app"
    if create_wrapper:
        created_wrapper, wrapper_path = _ensure_wrapper(h, dry_run=dry_run)

    prev = _read_state(dh)
    new_state = {
        "enabled": True,
        "scope": scope,
        "pluginPath": str(dest_so),
        "installedSystemByUnity": (scope == "system") or bool(prev.get("installedSystemByUnity", False)),
        "createdWrapper": bool(prev.get("createdWrapper", False)) or created_wrapper,
        "wrapperPath": str(wrapper_path),
    }

    if not dry_run:
        sp = _state_path(dh)
        sp.parent.mkdir(parents=True, exist_ok=True)
        sp.write_text(json.dumps(new_state, indent=2) + "\n", encoding="utf-8")
        _refresh_sycoca()

    return {
        "action": "enable",
        "scope": scope,
        "pluginPath": str(dest_so),
        "builtPath": str(built_so) if built_so else "",
        "createdWrapper": created_wrapper,
        "wrapperPath": str(wrapper_path),
        "dryRun": dry_run,
    }


def disable_plugin(
    *,
    home: Path | None = None,
    data_home: Path | None = None,
    user_qt_plugin_dir: Path | None = None,
    system_qt_plugin_dir: Path | None = None,
    force_system: bool = False,
    dry_run: bool = False,
) -> dict[str, Any]:
    h = home or _default_home()
    dh = data_home or _default_data_home(h)
    u_dir = user_qt_plugin_dir or (dh / "unity-ambiance" / "qt6" / "plugins")
    s_dir = system_qt_plugin_dir if system_qt_plugin_dir is not None else detect_system_qt_plugin_dir()

    saved = _read_state(dh)
    removed: list[str] = []
    skipped_system: str = ""

    user_so = u_dir / "kf6" / "purpose" / PLUGIN_FILENAME
    if user_so.is_file():
        removed.append(str(user_so))
        if not dry_run:
            user_so.unlink()
            _prune_empty_dirs(user_so.parent, u_dir)

    sys_so = (s_dir / "kf6" / "purpose" / PLUGIN_FILENAME) if s_dir else None
    if sys_so and sys_so.is_file() and (saved.get("installedSystemByUnity") or force_system):
        if os.access(sys_so.parent, os.W_OK):
            removed.append(str(sys_so))
            if not dry_run:
                sys_so.unlink()
        else:
            skipped_system = str(sys_so)

    wrapper = Path(saved.get("wrapperPath") or (h / ".local" / "bin" / "localsend_app"))
    if saved.get("createdWrapper") and wrapper.is_file():
        try:
            txt = wrapper.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            txt = ""
        if WRAPPER_MARKER in txt:
            removed.append(str(wrapper))
            if not dry_run:
                wrapper.unlink()

    sp = _state_path(dh)
    if sp.is_file():
        removed.append(str(sp))
        if not dry_run and not skipped_system:
            sp.unlink()

    if not dry_run:
        _refresh_sycoca()

    return {
        "action": "disable",
        "removed": removed,
        "systemPluginNeedsElevation": skipped_system,
        "dryRun": dry_run,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Manage optional LocalSend KDE Purpose plugin.")
    parser.add_argument(
        "command",
        nargs="?",
        choices=("detect", "build", "enable", "disable", "finalize"),
        default="detect",
    )
    parser.add_argument("--detect", action="store_true", help="Print detection JSON and exit")
    parser.add_argument("--scope", choices=("user", "system"), default="user")
    parser.add_argument("--create-wrapper", action="store_true")
    parser.add_argument("--force-system", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--home", type=Path, default=None)
    parser.add_argument("--data-home", type=Path, default=None)
    parser.add_argument("--qt-plugin-dir", type=Path, default=None)
    parser.add_argument("--system-qt-plugin-dir", type=Path, default=None)
    parser.add_argument("--build-dir", type=Path, default=None)
    args = parser.parse_args(argv)

    cmd = "detect" if args.detect else args.command

    try:
        if cmd == "detect":
            res = inspect_state(
                home=args.home,
                data_home=args.data_home,
                user_qt_plugin_dir=args.qt_plugin_dir,
                system_qt_plugin_dir=args.system_qt_plugin_dir,
            )
            print(json.dumps(res, indent=2))
            return 0

        if cmd == "build":
            so_path = build_plugin(build_dir=args.build_dir)
            if args.json:
                print(json.dumps({"builtPath": str(so_path)}))
            else:
                print(str(so_path))
            return 0

        if cmd in ("enable", "finalize"):
            res = enable_plugin(
                scope=args.scope,
                create_wrapper=args.create_wrapper,
                home=args.home,
                data_home=args.data_home,
                user_qt_plugin_dir=args.qt_plugin_dir,
                system_qt_plugin_dir=args.system_qt_plugin_dir,
                build_dir=args.build_dir,
                skip_install_copy=(cmd == "finalize"),
                dry_run=args.dry_run,
            )
            if args.json:
                print(json.dumps(res, indent=2))
            else:
                print(f"localsend-purpose: enabled (scope={res['scope']}, plugin={res['pluginPath']})")
                if res["createdWrapper"]:
                    print(f"localsend-purpose: created wrapper {res['wrapperPath']}")
            return 0

        if cmd == "disable":
            res = disable_plugin(
                home=args.home,
                data_home=args.data_home,
                user_qt_plugin_dir=args.qt_plugin_dir,
                system_qt_plugin_dir=args.system_qt_plugin_dir,
                force_system=args.force_system,
                dry_run=args.dry_run,
            )
            if args.json:
                print(json.dumps(res, indent=2))
            else:
                print(f"localsend-purpose: disabled ({len(res['removed'])} item(s) removed)")
                if res["systemPluginNeedsElevation"]:
                    print(f"localsend-purpose: elevated removal required for {res['systemPluginNeedsElevation']}")
            return 0
    except Exception as exc:
        print(f"configure-localsend.py: error: {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
