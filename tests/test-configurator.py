#!/usr/bin/env python3
"""Unit and live HTTP API tests for Unity Ambiance Visual Configurator."""
from __future__ import annotations

import json
import os
import secrets
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "configurator"))

import server as server_mod  # noqa: E402
import state as state_mod  # noqa: E402

assertions = 0


def check(cond: bool, msg: str) -> None:
    global assertions
    assertions += 1
    if not cond:
        raise AssertionError(msg)
    print(f"  [ok]   {msg}")


def test_presets_and_commands() -> None:
    check(len(state_mod.PRESETS) >= 8, f"at least 8 presets defined ({len(state_mod.PRESETS)})")
    seen_ids: set[str] = set()
    for p in state_mod.PRESETS:
        pid = p["id"]
        check(pid not in seen_ids, f"unique preset id: {pid}")
        seen_ids.add(pid)
        check(bool(p.get("name_en")) and bool(p.get("name_ru")), f"bilingual names on preset {pid}")
        cmd_install = state_mod.build_command("install", p["settings"], ROOT)
        cmd_cfg = state_mod.build_command("configure", p["settings"], ROOT)
        check(cmd_install[0].endswith("/setup.sh"), f"preset {pid} install uses setup.sh")
        check("--configure" in cmd_cfg, f"preset {pid} configure passes --configure")

    # Verify unity-lim preset generates expected flags
    ul = next(p for p in state_mod.PRESETS if p["id"] == "unity-lim-hybrid")
    preview = state_mod.format_cli_preview("install", ul["settings"], ROOT)
    check("--menu-mode unity-lim" in preview, "unity-lim preset preview includes --menu-mode unity-lim")
    check("--global-menu-visibility maximized" in preview, "unity-lim preset preview includes --global-menu-visibility maximized")
    check("--lim-visibility always" in preview, "unity-lim preset preview includes --lim-visibility always")
    check("--hide-lim-maximized" in preview, "unity-lim preset preview includes --hide-lim-maximized")

    breeze_dark = next(p for p in state_mod.PRESETS if p["id"] == "breeze-unity-dark")
    breeze_preview = state_mod.format_cli_preview("install", breeze_dark["settings"], ROOT)
    check("--theme-base breeze" in breeze_preview, "breeze preset preview includes --theme-base breeze")
    check("--button-style breeze" in breeze_preview, "breeze preset preview includes --button-style breeze")

    u26 = next(p for p in state_mod.PRESETS if p["id"] == "ubuntu-2610-native")
    u26_cmd = state_mod.format_cli_preview("install", u26["settings"], ROOT)
    check("--layout ubuntu-modern" in u26_cmd and "--button-position right" in u26_cmd and "--menu-mode none" in u26_cmd, "ubuntu-2610-native preset builds right-button ubuntu-modern command")

    u26_lim = next(p for p in state_mod.PRESETS if p["id"] == "ubuntu-2610-lim-hybrid")
    u26_lim_cmd = state_mod.format_cli_preview("install", u26_lim["settings"], ROOT)
    check(
        "--layout ubuntu-modern" in u26_lim_cmd
        and "--button-position right" in u26_lim_cmd
        and "--menu-mode lim" in u26_lim_cmd
        and "--lim-visibility always" in u26_lim_cmd,
        "ubuntu-2610-lim-hybrid preset pairs ubuntu-modern right controls with always-visible titlebar LIM",
    )

    # Verify security rejection of invalid actions and path traversal
    for bad_name in ("../etc", "a/b", "..", "nonexistent-backup"):
        failed = False
        try:
            state_mod.build_command("restore", {"backupName": bad_name}, ROOT)
        except ValueError:
            failed = True
        check(failed, f"rejects invalid backupName={bad_name!r}")

    bad_action = False
    try:
        state_mod.build_command("rm -rf /", {}, ROOT)
    except ValueError:
        bad_action = True
    check(bad_action, "rejects unsupported action")

    tray_pad = state_mod.build_command("tray-icons", {"mode": "padding", "paddingPx": 3}, ROOT)
    tray_zero = state_mod.build_command("tray-icons", {"mode": "monochrome", "paddingPx": 0}, ROOT)
    tray_mono = state_mod.build_command("tray-icons", {"mode": "monochrome", "paddingPx": 4}, ROOT)
    tray_off = state_mod.build_command("no-tray-icons", {}, ROOT)
    check(
        "--tray-icons=padding" in tray_pad and "--tray-padding=3" in tray_pad
        and "--tray-icons=monochrome" in tray_zero and "--tray-padding=0" in tray_zero
        and "--tray-icons=monochrome" in tray_mono and "--tray-padding=4" in tray_mono
        and tray_off[-1] == "--no-tray-icons",
        "builds tray-icons (padding/monochrome + 0..5 paddingPx) and no-tray-icons commands",
    )

    tb_hidden = state_mod.format_cli_preview("install", {"themeBase": "ambiance", "toolbarArrows": "hidden"}, ROOT)
    check("--toolbar-arrows hidden" in tb_hidden, "includes --toolbar-arrows hidden in install preview")

    yaru_cmd = state_mod.build_command("yaru", {}, ROOT)
    check(yaru_cmd == [str(ROOT / "setup.sh"), "--install-yaru-icons"], "builds --install-yaru-icons command")

    ls_user = state_mod.build_command("localsend-on", {"scope": "user", "createWrapper": True}, ROOT)
    ls_sys = state_mod.build_command("localsend-on", {"scope": "system", "createWrapper": False}, ROOT)
    ls_off = state_mod.build_command("localsend-off", {}, ROOT)
    check(
        "--localsend-purpose=user" in ls_user and "--localsend-wrapper" in ls_user
        and "--localsend-purpose=system" in ls_sys and "--localsend-wrapper" not in ls_sys
        and ls_off[-1] == "--no-localsend-purpose",
        "builds localsend-on (user/system + wrapper) and localsend-off commands",
    )


def test_state_reader_isolated() -> None:
    with tempfile.TemporaryDirectory(prefix="unity-cfg-state-") as td:
        base = Path(td)
        cfg = base / "config"
        data = base / "data"
        bdir = base / "backups"
        cfg.mkdir()
        (data / "unity-ambiance").mkdir(parents=True)
        (data / "unity-ambiance" / "install-manifest.json").write_text('{"schemaVersion":1}\n', encoding="utf-8")
        (cfg / "kdeglobals").write_text("[General]\nColorScheme=UnityAmbiance-Dark\nAccentColor=30,120,214\n", encoding="utf-8")
        (cfg / "plasmarc").write_text("[Theme]\nname=UnityAmbiance6-Classic-Dark\n", encoding="utf-8")
        (cfg / "kwinrc").write_text(
            "[org.kde.kdecoration2]\nlibrary=org.ambiance.unity.neutral.decoration\n"
            "[Windows]\nBorderlessMaximizedWindows=true\n"
            "[Desktops]\nNumber=4\nRows=2\n",
            encoding="utf-8",
        )
        (cfg / "kdecoration_unityambiancerc").write_text(
            "[Windeco]\nUnityButtonStyle=ButtonUnityClassic\nCloseButtonUsesAccent=false\n"
            "HideApplicationMenu=false\nMenuAlwaysShow=true\nHideMenuWhenMaximized=true\n",
            encoding="utf-8",
        )
        (cfg / "plasma-org.kde.plasma.desktop-appletsrc").write_text(
            "[Containments][1][Applets][2]\nplugin=org.ambiance.unity.globalmenu\n"
            "[Containments][1][Applets][2][Configuration][Appearance]\nvisibilityMode=1\ncompactView=false\n",
            encoding="utf-8",
        )
        (bdir / "2026-12-18_11-00-00").mkdir(parents=True)
        (bdir / "2026-12-18_11-00-00" / "manifest.json").write_text(
            json.dumps({"action": "install", "createdAt": "2026-12-18T11:00:00Z", "entries": [1, 2]}),
            encoding="utf-8",
        )

        old_env = {k: os.environ.get(k) for k in ("XDG_CONFIG_HOME", "XDG_DATA_HOME", "UNITY_AMBIANCE_BACKUP_DIR")}
        try:
            os.environ["XDG_CONFIG_HOME"] = str(cfg)
            os.environ["XDG_DATA_HOME"] = str(data)
            os.environ["UNITY_AMBIANCE_BACKUP_DIR"] = str(bdir)
            st = state_mod.read_system_state(ROOT)
        finally:
            for k, v in old_env.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v

        cs = st["currentSettings"]
        check(st["installed"] is True, "detects installed manifest")
        check(st["status"]["trayIconsEnabled"] is False, "detects trayIconsEnabled=False when opt-in state absent")
        check(cs["variant"] == "dark", "detects dark variant")
        check(cs["themeBase"] == "ambiance", "detects ambiance themeBase")
        check(cs["style"] == "classic", "detects classic style")
        check(cs["buttonStyle"] == "unity7", "detects unity7 button style")
        check(cs["noButtonAccent"] is True, "detects neutral decoration / close button")
        check(cs["accent"] == "blue", "detects blue accent from RGB")
        check(cs["menuMode"] == "unity-lim", "detects unity-lim menu mode")
        check(cs["globalMenuVisibility"] == "maximized", "detects maximized global menu visibility")
        check(cs["limVisibility"] == "always", "detects always LIM visibility")
        check(cs["hideLimMaximized"] is True, "detects HideMenuWhenMaximized=true")
        check(cs["unityWorkspaces"] is True, "detects 2x2 workspace grid")
        check(len(st["backups"]) == 1 and st["backups"][0]["name"] == "2026-12-18_11-00-00", "lists timestamped backup")

        # Verify Breeze base state detection
        (cfg / "kdeglobals").write_text("[General]\nColorScheme=BreezeClassic\n[KDE]\nwidgetStyle=Breeze\n", encoding="utf-8")
        (cfg / "kdecoration_unityambiancerc").write_text("[Windeco]\nUnityButtonStyle=ButtonBreeze\nTitleBarStyle=TitleBarSystemColors\n", encoding="utf-8")
        try:
            os.environ["XDG_CONFIG_HOME"] = str(cfg)
            os.environ["XDG_DATA_HOME"] = str(data)
            st_breeze = state_mod.read_system_state(ROOT)
        finally:
            for k, v in old_env.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v
        check(st_breeze["currentSettings"]["themeBase"] == "breeze", "detects breeze themeBase from BreezeClassic/Breeze")
        check(st_breeze["currentSettings"]["variant"] == "light-classic", "detects light-classic from BreezeClassic")
        check(st_breeze["currentSettings"]["buttonStyle"] == "breeze", "detects breeze buttonStyle from ButtonBreeze")

        # Verify right-side button position detection
        (cfg / "kwinrc").write_text("[org.kde.kdecoration2]\nButtonsOnLeft=\nButtonsOnRight=IAX\n", encoding="utf-8")
        try:
            os.environ["XDG_CONFIG_HOME"] = str(cfg)
            os.environ["XDG_DATA_HOME"] = str(data)
            st_right = state_mod.read_system_state(ROOT)
        finally:
            for k, v in old_env.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v
        check(st_right["currentSettings"]["buttonPosition"] == "right", "detects buttonPosition=right from KWin ButtonsOnRight=IAX")

        # When nothing is installed yet, stock KDE Breeze should still default themeBase to ambiance for fresh install
        fresh_cfg = base / "fresh-cfg"
        fresh_data = base / "fresh-data"
        fresh_cfg.mkdir()
        fresh_data.mkdir()
        (fresh_cfg / "kdeglobals").write_text("[General]\nColorScheme=BreezeDark\n[KDE]\nwidgetStyle=Breeze\n", encoding="utf-8")
        try:
            os.environ["XDG_CONFIG_HOME"] = str(fresh_cfg)
            os.environ["XDG_DATA_HOME"] = str(fresh_data)
            st_fresh = state_mod.read_system_state(ROOT)
        finally:
            for k, v in old_env.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v
        check(st_fresh["currentSettings"]["themeBase"] == "ambiance", "uninstalled stock BreezeDark defaults themeBase to ambiance")


def test_http_api() -> None:
    token = secrets.token_urlsafe(16)
    runner = server_mod.JobRunner()
    srv_ref: dict = {}
    handler = server_mod.make_handler(token, runner, srv_ref)
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    srv_ref["server"] = httpd
    port = httpd.server_address[1]
    base_url = f"http://127.0.0.1:{port}"
    t = threading.Thread(target=httpd.serve_forever, kwargs={"poll_interval": 0.1}, daemon=True)
    t.start()

    try:
        # 1. Index HTML injects session token (both / and /unity-ambiance-configurator)
        html = urllib.request.urlopen(f"{base_url}/", timeout=5).read().decode("utf-8")
        check(token in html and "__UNITY_API_TOKEN__" not in html, "GET / serves HTML with injected session token")
        html_app = urllib.request.urlopen(f"{base_url}{server_mod.APP_URL_PATH}", timeout=5).read().decode("utf-8")
        check(token in html_app and "__UNITY_API_TOKEN__" not in html_app, "GET /unity-ambiance-configurator serves HTML for Chromium Wayland app_id matching")

        # 2. Static assets return 200
        css = urllib.request.urlopen(f"{base_url}/assets/style.css", timeout=5).read().decode("utf-8")
        i18n = urllib.request.urlopen(f"{base_url}/assets/i18n.js", timeout=5).read().decode("utf-8")
        js = urllib.request.urlopen(f"{base_url}/assets/app.js", timeout=5).read().decode("utf-8")
        fav = urllib.request.urlopen(f"{base_url}/favicon.svg", timeout=5).read().decode("utf-8")
        check(":root" in css and "desktop-stage" in css, "GET /assets/style.css serves stylesheet")
        check("<svg" in fav, "GET /favicon.svg serves configurator SVG icon")
        desktop_tpl = (ROOT / "configurator/unity-ambiance-configurator.desktop.in").read_text(encoding="utf-8")
        check(f"StartupWMClass={server_mod.APP_WM_CLASS}" in desktop_tpl, "desktop entry declares StartupWMClass for dock icon matching")
        check(
            server_mod._desktop_quote_exec(Path("/tmp/My Unity Dir/unity-ambiance-configurator"))
            == '"/tmp/My Unity Dir/unity-ambiance-configurator"'
            and server_mod._desktop_quote_exec(Path("/opt/unity/unity-ambiance-configurator"))
            == "/opt/unity/unity-ambiance-configurator",
            "desktop Exec quoting handles paths with and without spaces cleanly",
        )
        with tempfile.TemporaryDirectory(prefix="unity-ro-root-") as ro_td:
            ro_proj = Path(ro_td) / "ro-repo"
            ro_proj.mkdir()
            ro_proj.chmod(0o555)
            old_b_root = os.environ.pop("UNITY_AMBIANCE_BACKUP_ROOT", None)
            old_b_dir = os.environ.pop("UNITY_AMBIANCE_BACKUP_DIR", None)
            old_xdg_state = os.environ.get("XDG_STATE_HOME")
            os.environ["XDG_STATE_HOME"] = str(Path(ro_td) / "xdg-state")
            try:
                resolved_b = state_mod._resolve_backup_root(ro_proj)
                check(
                    resolved_b == Path(ro_td) / "xdg-state" / "unity-ambiance" / "backups",
                    "read-only project root falls back backup directory to XDG_STATE_HOME",
                )
            finally:
                ro_proj.chmod(0o755)
                if old_b_root is not None:
                    os.environ["UNITY_AMBIANCE_BACKUP_ROOT"] = old_b_root
                if old_b_dir is not None:
                    os.environ["UNITY_AMBIANCE_BACKUP_DIR"] = old_b_dir
                if old_xdg_state is None:
                    os.environ.pop("XDG_STATE_HOME", None)
                else:
                    os.environ["XDG_STATE_HOME"] = old_xdg_state
        app_cmd = server_mod.build_app_window_command("/usr/bin/chromium", "http://127.0.0.1:12345/")
        check(
            f"--class={server_mod.APP_WM_CLASS}" in app_cmd
            and any(a.startswith("--user-data-dir=") for a in app_cmd),
            "Chromium --app window sets dedicated --class and --user-data-dir for dock icon",
        )
        ff_cmd = server_mod.build_firefox_window_command("/usr/bin/firefox", "http://127.0.0.1:12345/")
        check(
            f"--class={server_mod.APP_WM_CLASS}" in ff_cmd
            and "--no-remote" in ff_cmd
            and "--profile" in ff_cmd,
            "Firefox standalone window sets dedicated --class, --no-remote, and chromeless --profile",
        )
        ff_profile_dir = Path(ff_cmd[ff_cmd.index("--profile") + 1])
        ff_user_js = (ff_profile_dir / "user.js").read_text(encoding="utf-8")
        check(
            'user_pref("toolkit.startup.max_resumed_crashes", -1);' in ff_user_js
            and 'user_pref("toolkit.startup.recent_crashes", 0);' in ff_user_js,
            "Firefox configurator profile disables Troubleshoot Mode crash prompt",
        )
        for code in ("en", "ru", "uk", "de", "fr", "es", "it", "pl", "pt", "nl"):
            check(f'code: "{code}"' in i18n, f"i18n.js defines European locale {code}")
        check("presetsBaseSwitcher" in html and "baseSwitchBreeze" in html, "Presets tab exposes Kvantum vs Breeze base switcher")
        check("loadInitialState" in js and "unity-lim" in js, "GET /assets/app.js serves frontend logic")

        # 3. API rejects requests without token
        rejected = False
        try:
            urllib.request.urlopen(f"{base_url}/api/state", timeout=5)
        except urllib.error.HTTPError as exc:
            rejected = exc.code == 403
        check(rejected, "GET /api/state without X-Unity-Token returns 403")

        # 4. API accepts valid token
        req = urllib.request.Request(f"{base_url}/api/state", headers={"X-Unity-Token": token})
        data = json.loads(urllib.request.urlopen(req, timeout=5).read().decode("utf-8"))
        check("presets" in data and "currentSettings" in data, "GET /api/state returns presets and currentSettings")
        check(data.get("setupHealth") in ("ready", "needed"), "GET /api/state reports setupHealth")
        check(bool(data.get("backupRoot")), "GET /api/state reports backupRoot full path")
        cats = {p.get("category") for p in data["presets"]}
        check(cats == {"workflow", "visual"}, "presets are categorized into workflow and visual")
        ids = {p.get("id") for p in data["presets"]}
        check("global-menu-hamburger-lim" in ids and "pure-light-cream" in ids, "new hamburger LIM and pure cream light presets exist")
        check("breeze-unity-dark" in ids and "breeze-unity-light" in ids and "breeze-twilight-classic" in ids, "KDE Breeze-based presets exist")
        check("breeze-neutral-dark" in ids and "breeze-teal-light" in ids and "breeze-ubuntu-orange" in ids, "expanded KDE Breeze preset variations exist")
        breeze_vis = [p for p in data["presets"] if p.get("category") == "visual" and (p.get("settings") or {}).get("themeBase") == "breeze"]
        check(len(breeze_vis) >= 6, f"at least 6 KDE Breeze visual variations exist ({len(breeze_vis)})")
        check("plasma" in data and "version" in data["plasma"], "GET /api/state reports detected Plasma version")
        restart_cmd = state_mod.build_command("restart-plasma", {}, ROOT)
        check(restart_cmd[0].endswith("/scripts/restart-plasma.sh"), "restart-plasma uses cross-init restart-plasma.sh")
        reload_cmd = state_mod.build_command("reload-kwin", {}, ROOT)
        check(reload_cmd[1:] == ["org.kde.KWin", "/KWin", "reconfigure"], "reload-kwin targets KWin reconfigure")
        br_cmd = state_mod.build_command("browsers", {"firefoxMode": "csd-hide-max", "chromiumMode": "ssd"}, ROOT)
        check(
            br_cmd[1].endswith("/scripts/configure-browsers.py")
            and "--firefox" in br_cmd and "csd-hide-max" in br_cmd
            and "--chromium" in br_cmd and "ssd" in br_cmd,
            "browsers action invokes configure-browsers.py with validated modes",
        )

        # 5. Preview command endpoint
        body = json.dumps({
            "action": "install",
            "settings": {
                "variant": "dark",
                "menuMode": "unity-lim",
                "globalMenuVisibility": "maximized",
                "limVisibility": "always",
                "lim": True,
                "menuDensity": "compact",
                "fontMode": "keep",
                "fontSize": 11,
                "fontWeight": "medium",
                "limHamburger": True,
                "dockSize": 48,
                "firefoxMode": "ssd",
                "chromiumMode": "ssd",
            },
        }).encode("utf-8")
        req = urllib.request.Request(
            f"{base_url}/api/preview-command",
            data=body,
            headers={"X-Unity-Token": token, "Content-Type": "application/json"},
            method="POST",
        )
        prev = json.loads(urllib.request.urlopen(req, timeout=5).read().decode("utf-8"))
        check("--menu-mode unity-lim" in prev["command"], "POST /api/preview-command returns expected CLI")
        check("--menu-density compact" in prev["command"] and "--font-mode keep" in prev["command"], "POST /api/preview-command includes menu density and font mode flags")
        check("--lim-hamburger" in prev["command"] and "--dock-size 48" in prev["command"], "POST /api/preview-command includes hamburger LIM and dock size flags")
        check("--firefox-mode ssd" in prev["command"] and "--chromium-mode ssd" in prev["command"], "POST /api/preview-command includes browser flags")

        # 6. Execute safe read-only --doctor job and stream completion
        run_body = json.dumps({"action": "doctor", "settings": {}}).encode("utf-8")
        req = urllib.request.Request(
            f"{base_url}/api/run",
            data=run_body,
            headers={"X-Unity-Token": token, "Content-Type": "application/json"},
            method="POST",
        )
        started = json.loads(urllib.request.urlopen(req, timeout=5).read().decode("utf-8"))
        job_id = started["jobId"]
        deadline = time.time() + 15
        collected: list[str] = []
        offset = 0
        final = None
        while time.time() < deadline:
            jreq = urllib.request.Request(
                f"{base_url}/api/job/{job_id}?offset={offset}",
                headers={"X-Unity-Token": token},
            )
            jdata = json.loads(urllib.request.urlopen(jreq, timeout=5).read().decode("utf-8"))
            collected.extend(jdata.get("lines", []))
            offset = jdata["offset"]
            if not jdata["running"]:
                final = jdata
                break
            time.sleep(0.15)
        check(final is not None and final["exitCode"] == 0, "POST /api/run doctor completes with exitCode 0")
        check("Unity Ambiance" in "".join(collected), "doctor job streamed output lines")

        # 6b. Version & update check API endpoints (sandboxed -> offline cleanly)
        check("versionInfo" in data and bool(data["versionInfo"].get("repoVersion")), "GET /api/state includes versionInfo")
        upd_req = urllib.request.Request(
            f"{base_url}/api/check-update",
            data=json.dumps({"force": True}).encode("utf-8"),
            headers={"X-Unity-Token": token, "Content-Type": "application/json"},
            method="POST",
        )
        upd = json.loads(urllib.request.urlopen(upd_req, timeout=5).read().decode("utf-8"))
        check(
            "versionInfo" in upd and upd["versionInfo"].get("remote", {}).get("remoteStatus") in ("offline", "ok"),
            "POST /api/check-update returns structured versionInfo",
        )

        # 7. Security: reject cross-origin / invalid Host header (DNS rebinding guard)
        try:
            bad_req = urllib.request.Request(
                f"{base_url}/api/state",
                headers={"X-Unity-Token": token, "Origin": "https://evil.example"},
            )
            urllib.request.urlopen(bad_req, timeout=5)
            check(False, "GET /api/state with foreign Origin rejected")
        except urllib.error.HTTPError as exc:
            check(exc.code == 403, "GET /api/state with foreign Origin returns 403")
    finally:
        httpd.shutdown()
        httpd.server_close()


def test_localsend_purpose_isolated() -> None:
    ls_mod = state_mod._load_localsend_module(ROOT)
    check(ls_mod is not None, "configure-localsend.py loads cleanly")
    if ls_mod is None:
        return
    with tempfile.TemporaryDirectory(prefix="unity-localsend-test-") as td:
        base = Path(td)
        fake_home = base / "home"
        fake_data = base / "data"
        fake_sys_qt = base / "sys-qt"
        fake_build = base / "build"
        (fake_home / ".local" / "bin").mkdir(parents=True)
        # Ensure pre-existing custom wrapper is never overwritten
        custom_wrapper = fake_home / ".local" / "bin" / "localsend_app"
        custom_wrapper.write_text("#!/bin/sh\necho custom-user-wrapper\n", encoding="utf-8")
        custom_wrapper.chmod(0o755)

        binfo = ls_mod.detect_build_readiness()
        check(bool(binfo.get("sourcePresent")), "integrations/localsend-purpose-kde source present")
        if binfo.get("ready"):
            old_sandbox = os.environ.get("UNITY_AMBIANCE_SANDBOX")
            os.environ["UNITY_AMBIANCE_SANDBOX"] = "1"
            try:
                res_en = ls_mod.enable_plugin(
                    scope="user",
                    create_wrapper=True,
                    home=fake_home,
                    data_home=fake_data,
                    system_qt_plugin_dir=fake_sys_qt,
                    build_dir=fake_build,
                )
            finally:
                if old_sandbox is None:
                    os.environ.pop("UNITY_AMBIANCE_SANDBOX", None)
                else:
                    os.environ["UNITY_AMBIANCE_SANDBOX"] = old_sandbox

            installed_so = fake_data / "unity-ambiance" / "qt6" / "plugins" / "kf6" / "purpose" / "liblocalsendpurpose.so"
            check(installed_so.is_file(), "built and installed liblocalsendpurpose.so user-locally")
            check(res_en["createdWrapper"] is False, "preserved pre-existing ~/.local/bin/localsend_app wrapper")
            check("custom-user-wrapper" in custom_wrapper.read_text(encoding="utf-8"), "custom wrapper contents intact")

            st = ls_mod.inspect_state(home=fake_home, data_home=fake_data, system_qt_plugin_dir=fake_sys_qt)
            check(st["userInstalled"] is True and st["scope"] == "user", "inspect_state reports userInstalled=True")

            os.environ["UNITY_AMBIANCE_SANDBOX"] = "1"
            try:
                ls_mod.disable_plugin(home=fake_home, data_home=fake_data, system_qt_plugin_dir=fake_sys_qt)
            finally:
                if old_sandbox is None:
                    os.environ.pop("UNITY_AMBIANCE_SANDBOX", None)
                else:
                    os.environ["UNITY_AMBIANCE_SANDBOX"] = old_sandbox
            check(not installed_so.exists(), "disable removes user-local liblocalsendpurpose.so")
            check(custom_wrapper.is_file(), "disable keeps user-owned wrapper")


def test_backup_deletion_safety() -> None:
    keys = ("XDG_CONFIG_HOME", "XDG_DATA_HOME", "UNITY_AMBIANCE_BACKUP_DIR")
    old_env = {k: os.environ.get(k) for k in keys}
    try:
        with tempfile.TemporaryDirectory(prefix="unity-backup-del-test-") as td:
            base = Path(td)
            cfg_home = base / "config"
            data_home = base / "data"
            backup_root = base / "backups"
            cfg_home.mkdir()
            (data_home / "unity-ambiance").mkdir(parents=True)
            backup_root.mkdir()

            os.environ["XDG_CONFIG_HOME"] = str(cfg_home)
            os.environ["XDG_DATA_HOME"] = str(data_home)
            os.environ["UNITY_AMBIANCE_BACKUP_DIR"] = str(backup_root)

            # 1. Protected pre-install baseline referenced by install-manifest.json
            protected_dir = backup_root / "20260101-000000-baseline"
            protected_dir.mkdir()
            (protected_dir / "manifest.json").write_text(
                json.dumps({"action": "install", "entries": [{"src": "kdeglobals"}]}),
                encoding="utf-8",
            )
            last_dir = backup_root / "20260101-120000-last"
            last_dir.mkdir()
            (last_dir / "manifest.json").write_text(
                json.dumps({"action": "install", "entries": [{"src": "kwinrc"}]}),
                encoding="utf-8",
            )
            entry_bp_dir = backup_root / "20260101-180000-entry"
            entry_bp_dir.mkdir()
            (entry_bp_dir / "manifest.json").write_text(
                json.dumps({"action": "install", "entries": [{"src": "gtk.css"}]}),
                encoding="utf-8",
            )
            (data_home / "unity-ambiance" / "install-manifest.json").write_text(
                json.dumps({
                    "preInstallBackup": str(protected_dir),
                    "lastInstallBackup": str(last_dir),
                    "entries": [{"dst": "/tmp/x", "backupDir": str(entry_bp_dir)}],
                }),
                encoding="utf-8",
            )

            # 2. Regular non-protected backup
            regular_dir = backup_root / "20260102-000000-regular"
            regular_dir.mkdir()
            (regular_dir / "manifest.json").write_text(
                json.dumps({"action": "reconfigure", "entries": [{"src": "kwinrc"}]}),
                encoding="utf-8",
            )

            # 3. Directory without manifest.json and symlink (must be ignored / rejected)
            nomanifest_dir = backup_root / "20260103-000000-nomanifest"
            nomanifest_dir.mkdir()
            sym_target = base / "outside-target"
            sym_target.mkdir()
            (sym_target / "manifest.json").write_text("{}", encoding="utf-8")
            sym_dir = backup_root / "20260104-000000-symlink"
            sym_dir.symlink_to(sym_target)

            listed = state_mod.read_backups(ROOT)
            by_name = {b["name"]: b for b in listed}
            check(
                set(by_name.keys()) == {"20260101-000000-baseline", "20260101-120000-last", "20260101-180000-entry", "20260102-000000-regular"},
                "read_backups ignores symlinks and directories without manifest.json",
            )
            check(by_name["20260101-000000-baseline"]["protected"] is True, "preInstallBackup is flagged protected=True")
            check(by_name["20260101-120000-last"]["protected"] is True, "lastInstallBackup is flagged protected=True")
            check(by_name["20260101-180000-entry"]["protected"] is True, "entry.backupDir is flagged protected=True")
            check(by_name["20260102-000000-regular"]["protected"] is False, "regular backup is flagged protected=False")

            # Direct state_mod.delete_backup validation checks
            for bad_name in ("../escape", "bad/name", "20260103-000000-nomanifest", "20260104-000000-symlink"):
                threw_val = False
                try:
                    state_mod.delete_backup(bad_name, ROOT)
                except ValueError:
                    threw_val = True
                check(threw_val, f"delete_backup rejects invalid/untrusted backup target: {bad_name}")
            check(sym_target.exists() and (sym_target / "manifest.json").exists(), "symlink target outside backup root untouched")

            for pname, pdir in (
                ("20260101-000000-baseline", protected_dir),
                ("20260101-120000-last", last_dir),
                ("20260101-180000-entry", entry_bp_dir),
            ):
                threw_perm = False
                try:
                    state_mod.delete_backup(pname, ROOT)
                except PermissionError:
                    threw_perm = True
                check(threw_perm and pdir.exists(), f"delete_backup refuses to delete protected backup {pname}")

            # HTTP API /api/backup/delete checks
            token = secrets.token_urlsafe(16)
            runner = server_mod.JobRunner()
            srv_ref: dict = {}
            handler = server_mod.make_handler(token, runner, srv_ref)
            httpd = ThreadingHTTPServer(("127.0.0.1", 0), handler)
            srv_ref["server"] = httpd
            port = httpd.server_address[1]
            base_url = f"http://127.0.0.1:{port}"
            t = threading.Thread(target=httpd.serve_forever, kwargs={"poll_interval": 0.1}, daemon=True)
            t.start()
            try:
                # 409 Conflict for protected baseline
                got_409 = False
                try:
                    req = urllib.request.Request(
                        f"{base_url}/api/backup/delete",
                        data=json.dumps({"backupName": "20260101-000000-baseline"}).encode("utf-8"),
                        headers={"X-Unity-Token": token, "Content-Type": "application/json"},
                        method="POST",
                    )
                    urllib.request.urlopen(req, timeout=5)
                except urllib.error.HTTPError as exc:
                    got_409 = exc.code == 409
                check(got_409 and protected_dir.exists(), "POST /api/backup/delete returns 409 for protected baseline")

                # 400 Bad Request for invalid name
                got_400 = False
                try:
                    req = urllib.request.Request(
                        f"{base_url}/api/backup/delete",
                        data=json.dumps({"backupName": "../escape"}).encode("utf-8"),
                        headers={"X-Unity-Token": token, "Content-Type": "application/json"},
                        method="POST",
                    )
                    urllib.request.urlopen(req, timeout=5)
                except urllib.error.HTTPError as exc:
                    got_400 = exc.code == 400
                check(got_400, "POST /api/backup/delete returns 400 for invalid backupName")

                # 200 OK for regular backup deletion + refreshed state
                req = urllib.request.Request(
                    f"{base_url}/api/backup/delete",
                    data=json.dumps({"backupName": "20260102-000000-regular"}).encode("utf-8"),
                    headers={"X-Unity-Token": token, "Content-Type": "application/json"},
                    method="POST",
                )
                resp = json.loads(urllib.request.urlopen(req, timeout=5).read().decode("utf-8"))
                check(resp.get("deleted") == "20260102-000000-regular", "POST /api/backup/delete returns deleted name")
                check(not regular_dir.exists(), "POST /api/backup/delete removes regular backup directory")
                rem_names = [b["name"] for b in (resp.get("state") or {}).get("backups", [])]
                check(
                    rem_names == ["20260101-180000-entry", "20260101-120000-last", "20260101-000000-baseline"],
                    "POST /api/backup/delete returns refreshed backups list",
                )
            finally:
                httpd.shutdown()
                httpd.server_close()
    finally:
        for k, v in old_env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


def test_auto_shutdown_tracker_and_heartbeat() -> None:
    tr = server_mod.ClientTracker()
    check(not tr.should_shutdown(now=1.0, uptime=1.0), "tracker does not shut down before any client connects")
    check(
        tr.should_shutdown(now=20.0, browser_proc_exited=True, uptime=16.0),
        "tracker shuts down orphan standalone server when browser exits without connecting",
    )

    tr.mark_active("tab-1", now=10.0)
    check(not tr.should_shutdown(now=12.0), "tracker stays alive while client heartbeats")
    tr.mark_closing("tab-1", now=14.0)
    check(
        not tr.should_shutdown(now=15.0, closing_grace=2.5),
        "tracker waits closing_grace so browser reload does not kill server",
    )
    tr.mark_active("tab-1-reloaded", now=15.1)
    check(
        not tr.should_shutdown(now=18.0),
        "reload heartbeat cancels pending close shutdown",
    )
    tr.mark_closing("tab-1-reloaded", now=20.0)
    check(
        not tr.should_shutdown(now=24.0, job_running=True, closing_grace=2.5),
        "tracker never shuts down while a background job is running",
    )
    check(
        tr.should_shutdown(now=23.0, job_running=False, closing_grace=2.5),
        "tracker shuts down after closing_grace once window closes and no job runs",
    )

    crash_tr = server_mod.ClientTracker()
    crash_tr.mark_active("crashed", now=10.0)
    check(
        crash_tr.should_shutdown(now=30.0, stale_timeout=18.0),
        "tracker shuts down cleanly after stale_timeout if browser crashes",
    )

    # Live HTTP /api/heartbeat endpoint check
    token = secrets.token_urlsafe(12)
    runner = server_mod.JobRunner()
    srv_ref: dict = {}
    live_tr = server_mod.ClientTracker()
    handler = server_mod.make_handler(token, runner, srv_ref, live_tr)
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    srv_ref["server"] = httpd
    port = httpd.server_address[1]
    t = threading.Thread(target=httpd.serve_forever, kwargs={"poll_interval": 0.1}, daemon=True)
    t.start()
    try:
        for state_name in ("active", "closing"):
            req = urllib.request.Request(
                f"http://127.0.0.1:{port}/api/heartbeat",
                data=json.dumps({"clientId": "live-tab", "state": state_name}).encode("utf-8"),
                headers={"X-Unity-Token": token, "Content-Type": "application/json"},
                method="POST",
            )
            res = json.loads(urllib.request.urlopen(req, timeout=5).read().decode("utf-8"))
            check(res.get("ok") is True, f"POST /api/heartbeat state={state_name} returns ok=True")
    finally:
        httpd.shutdown()
        httpd.server_close()


def test_flatpak_host_bridge() -> None:
    import shutil
    old_env = {
        k: os.environ.get(k)
        for k in ("UNITY_AMBIANCE_SANDBOX", "UNITY_AMBIANCE_FLATPAK", "PATH", "XDG_CONFIG_HOME")
    }
    try:
        os.environ["UNITY_AMBIANCE_SANDBOX"] = "1"
        os.environ["UNITY_AMBIANCE_FLATPAK"] = "1"
        check(
            not server_mod.is_flatpak_runtime() and not state_mod._is_flatpak(),
            "UNITY_AMBIANCE_SANDBOX=1 disables Flatpak detection in isolated test runs",
        )

        with tempfile.TemporaryDirectory(prefix="unity-fp-bridge-") as td:
            fake_bin = Path(td) / "bin"
            fake_bin.mkdir()
            fake_spawn = fake_bin / "flatpak-spawn"
            fake_spawn.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
            fake_spawn.chmod(0o755)

            os.environ.pop("UNITY_AMBIANCE_SANDBOX", None)
            os.environ["UNITY_AMBIANCE_FLATPAK"] = "1"
            os.environ["XDG_CONFIG_HOME"] = str(Path(td) / "host-cfg")
            os.environ["PATH"] = f"{fake_bin}:{old_env.get('PATH') or ''}"

            check(
                server_mod.is_flatpak_runtime() and state_mod._is_flatpak(),
                "UNITY_AMBIANCE_FLATPAK=1 activates Flatpak bridge outside sandbox tests",
            )
            wrapped = server_mod.wrap_host_command(
                [str(ROOT / "setup.sh"), "--configure", "--apply", "dark"],
                ROOT,
                askpass_sh=ROOT / "configurator/askpass.sh",
            )
            check(
                wrapped[0].endswith("/flatpak-spawn")
                and "--host" in wrapped
                and f"--directory={ROOT}" in wrapped
                and f"--env=XDG_CONFIG_HOME={Path(td) / 'host-cfg'}" in wrapped
                and wrapped[-4:] == [str(ROOT / "setup.sh"), "--configure", "--apply", "dark"],
                "wrap_host_command bridges JobRunner commands cleanly via flatpak-spawn --host",
            )
    finally:
        for k, v in old_env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


def main() -> int:
    test_presets_and_commands()
    test_state_reader_isolated()
    test_http_api()
    test_backup_deletion_safety()
    test_auto_shutdown_tracker_and_heartbeat()
    test_localsend_purpose_isolated()
    test_flatpak_host_bridge()
    print(f"Configurator tests: PASS ({assertions} assertions)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
