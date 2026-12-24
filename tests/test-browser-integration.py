#!/usr/bin/env python3
"""Isolated sandbox tests for scripts/configure-browsers.py (Firefox & Chromium).
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "configure-browsers.py"

passed = 0
failed = 0


def check(cond: bool, msg: str) -> None:
    global passed, failed
    if cond:
        passed += 1
        print(f"  [ok]   {msg}")
    else:
        failed += 1
        print(f"  [FAIL] {msg}")


def run_script(env: dict[str, str], *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        env=env,
        capture_output=True,
        text=True,
        check=True,
    )


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="unity-browser-test-") as td:
        home = Path(td)
        cfg = home / ".config"
        data = home / ".local/share"
        cfg.mkdir(parents=True)
        data.mkdir(parents=True)

        env = os.environ.copy()
        env["HOME"] = str(home)
        env["XDG_CONFIG_HOME"] = str(cfg)
        env["XDG_DATA_HOME"] = str(data)

        # Create mock Firefox profile in modern XDG ~/.config/mozilla/firefox (Firefox 147+/162+)
        ff_root = cfg / "mozilla/firefox"
        ff_prof = ff_root / "abcd1234.default-release"
        (ff_prof / "chrome").mkdir(parents=True)
        (ff_root / "profiles.ini").write_text(
            "[Profile0]\nName=default-release\nIsRelative=1\nPath=abcd1234.default-release\nDefault=1\n",
            encoding="utf-8",
        )
        (ff_prof / "prefs.js").write_text(
            'user_pref("browser.tabs.inTitlebar", 1);\nuser_pref("custom.user.pref", true);\n',
            encoding="utf-8",
        )
        (ff_prof / "chrome/userChrome.css").write_text("/* user custom rule */\n#nav-bar { opacity: 1; }\n", encoding="utf-8")

        # Create mock Chromium + Vivaldi profiles
        cr_prefs = cfg / "chromium/Default/Preferences"
        cr_prefs.parent.mkdir(parents=True)
        cr_prefs.write_text(json.dumps({"browser": {"custom_chrome_frame": True}, "custom": 42}), encoding="utf-8")

        viv_prefs = cfg / "vivaldi/Default/Preferences"
        viv_prefs.parent.mkdir(parents=True)
        viv_prefs.write_text(json.dumps({"browser": {}, "vivaldi": {"window": {"use_native_window": False}}}), encoding="utf-8")

        # 1. Detect
        det = json.loads(run_script(env, "--detect").stdout)
        check("Firefox" in det["firefoxApps"], "detects Firefox profile")
        check("Chromium" in det["chromiumApps"] and "Vivaldi" in det["chromiumApps"], "detects Chromium and Vivaldi profiles")
        check(det["firefoxMode"] == "keep" and det["chromiumMode"] == "keep", "initial browser modes are keep")

        # 2. Dry-run writes nothing
        run_script(env, "--firefox", "ssd", "--chromium", "ssd", "--dry-run")
        check(not (ff_prof / "user.js").exists(), "dry-run does not create user.js")
        check(json.loads(cr_prefs.read_text())["browser"]["custom_chrome_frame"] is True, "dry-run leaves Chromium Preferences untouched")

        # 3. Apply Firefox SSD + Chromium SSD
        run_script(env, "--firefox", "ssd", "--chromium", "ssd")
        ujs = (ff_prof / "user.js").read_text(encoding="utf-8")
        check('user_pref("browser.tabs.inTitlebar", 0);' in ujs, "Firefox ssd sets browser.tabs.inTitlebar=0")
        cr_data = json.loads(cr_prefs.read_text(encoding="utf-8"))
        check(cr_data["browser"]["custom_chrome_frame"] is False, "Chromium ssd sets custom_chrome_frame=false")
        check(cr_data["custom"] == 42, "Chromium unrelated Preferences keys preserved")
        viv_data = json.loads(viv_prefs.read_text(encoding="utf-8"))
        check(viv_data["vivaldi"]["window"]["use_native_window"] is True, "Vivaldi ssd enables use_native_window=true")

        # 4. Switch Firefox to csd-hide-max while preserving existing userChrome.css
        run_script(env, "--firefox", "csd-hide-max")
        ujs2 = (ff_prof / "user.js").read_text(encoding="utf-8")
        ucss = (ff_prof / "chrome/userChrome.css").read_text(encoding="utf-8")
        check('user_pref("browser.tabs.inTitlebar", 1);' in ujs2, "Firefox csd-hide-max sets browser.tabs.inTitlebar=1")
        check('user_pref("toolkit.legacyUserProfileCustomizations.stylesheets", true);' in ujs2, "Firefox csd-hide-max enables legacy stylesheets")
        check("/* user custom rule */" in ucss, "existing userChrome.css rules preserved")
        check(':root[sizemode="maximized"] .titlebar-buttonbox-container' in ucss, "userChrome.css hides maximized CSD buttons")

        # Simulate Firefox persisting pref into prefs.js before restore
        (ff_prof / "prefs.js").write_text(
            'user_pref("browser.tabs.inTitlebar", 0);\nuser_pref("toolkit.legacyUserProfileCustomizations.stylesheets", true);\nuser_pref("custom.user.pref", true);\n',
            encoding="utf-8",
        )

        # 5. Restore all cleanly
        run_script(env, "--restore-all")
        check(not (ff_prof / "user.js").exists(), "restore removes created user.js")
        ucss_after = (ff_prof / "chrome/userChrome.css").read_text(encoding="utf-8")
        check("/* user custom rule */" in ucss_after and "titlebar-buttonbox-container" not in ucss_after, "restore removes only Unity block from existing userChrome.css")
        prefs_after = (ff_prof / "prefs.js").read_text(encoding="utf-8")
        check('user_pref("browser.tabs.inTitlebar", 1);' in prefs_after, "restore reverts prefs.js browser.tabs.inTitlebar to original value")
        check('user_pref("custom.user.pref", true);' in prefs_after, "restore preserves unrelated Firefox prefs")
        cr_after = json.loads(cr_prefs.read_text(encoding="utf-8"))
        check(cr_after["browser"]["custom_chrome_frame"] is True, "restore reverts Chromium custom_chrome_frame to True")
        viv_after = json.loads(viv_prefs.read_text(encoding="utf-8"))
        check(viv_after["vivaldi"]["window"]["use_native_window"] is False, "restore reverts Vivaldi use_native_window to False")
        check(not (data / "unity-ambiance/browser-state.json").exists(), "restore removes empty browser-state.json")

        # 6. Verify window-*-symbolic.svg uses pure filled geometry (no background <circle>,
        #    no stroke=, no fill="none") so GTK3/GTK4/Firefox symbolic recoloring never hides
        #    the close X or turns maximize/restore into solid squares.
        for variant_dir in ("UnityAmbiance", "UnityAmbiance-Dark"):
            for kind in ("close", "minimize", "maximize", "restore"):
                sym = ROOT / "icons" / variant_dir / "actions/16" / f"window-{kind}-symbolic.svg"
                content = sym.read_text(encoding="utf-8")
                check("<circle" not in content, f"{variant_dir} window-{kind}-symbolic.svg has no background <circle>")
                check("stroke=" not in content and 'fill="none"' not in content, f"{variant_dir} window-{kind}-symbolic.svg uses pure filled paths (GTK-safe)")
            for arrow in ("pan-down-symbolic", "pan-end-symbolic", "go-previous-symbolic", "go-next-symbolic"):
                arr = ROOT / "icons" / variant_dir / "actions/16" / f"{arrow}.svg"
                acontent = arr.read_text(encoding="utf-8")
                check("stroke=" not in acontent and 'fill="none"' not in acontent, f"{variant_dir} {arrow}.svg uses pure filled chevron (no solid-square rect in GTK4)")
        for gtk_dir in ("UnityAmbiance", "UnityAmbiance-Dark", "UnityAmbiance-ClassicLight", "UnityAmbiance-Cream"):
            gtk3 = (ROOT / "gtk/themes" / gtk_dir / "gtk-3.0.css").read_text(encoding="utf-8")
            gtk4 = (ROOT / "gtk/themes" / gtk_dir / "gtk-4.0.css").read_text(encoding="utf-8")
            check("headerbar windowcontrols > button:hover" in gtk4 and "background-color: transparent;" in gtk4, f"{gtk_dir} gtk-4.0.css keeps outer windowcontrols button transparent on hover")
            check("window, .background {" not in gtk4 and "popover, popover.background {" in gtk4, f"{gtk_dir} gtk-4.0.css keeps popover.background transparent (no opaque outer box)")
            check("popover.menu.background > contents" in gtk4 and "scrolledwindow > viewport > stack > box" in gtk4, f"{gtk_dir} gtk-4.0.css overrides libadwaita/GTK4 popover.menu inner box padding and radius")
            check("min-height: 0;" in gtk3 and "min-height: 18px;" in gtk4, f"{gtk_dir} GTK3/GTK4 context menu items use compact vertical padding")

        # 8. Top-panel maximized Minimize/Maximize button synchronization with KWin ButtonsOnLeft.
        import importlib.util

        spec = importlib.util.spec_from_file_location("configure_top_bar", str(ROOT / "scripts/configure-top-bar.py"))
        assert spec and spec.loader
        topbar = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(topbar)
        tb_dir = home / "topbar-sync"
        tb_dir.mkdir()
        kwin_xian = tb_dir / "kwinrc-xian"
        kwin_xian.write_text("[org.kde.kdecoration2]\nButtonsOnLeft=XIAN\nButtonsOnRight=\n", encoding="utf-8")
        kwin_xai = tb_dir / "kwinrc-xai"
        kwin_xai.write_text("[org.kde.kdecoration2]\nButtonsOnLeft=XAI\nButtonsOnRight=\n", encoding="utf-8")
        app_rc = tb_dir / "appletsrc"
        app_rc.write_text(
            "[Containments][1][Applets][2]\n"
            "plugin=com.github.antroids.application-title-bar\n\n"
            "[Containments][1][Applets][2][Configuration][Appearance]\n"
            "widgetButtonsIconsTheme=0\n",
            encoding="utf-8",
        )
        topbar.configure(app_rc, tb_dir / "state.json", "UnityAmbiance-Modern", kwinrc=kwin_xian)
        rc_txt = app_rc.read_text(encoding="utf-8")
        check(
            "widgetElementsMaximized=windowCloseButton,windowMinimizeButton,windowMaximizeButton,windowTitle" in rc_txt,
            "configure-top-bar writes synced Close,Minimize,Maximize order when applet uses reversed default",
        )
        topbar.configure(app_rc, tb_dir / "state.json", "UnityAmbiance-Modern", kwinrc=kwin_xai)
        rc_txt2 = app_rc.read_text(encoding="utf-8")
        check(
            "widgetElementsMaximized=windowCloseButton,windowMaximizeButton,windowMinimizeButton,windowTitle" in rc_txt2,
            "configure-top-bar mirrors custom KWin XAI (Maximize before Minimize) order onto maximized top bar",
        )

        # 9. Optional Monochrome System Tray Icon Tweak (isolated sandbox)
        import xml.etree.ElementTree as ET

        tray_script = ROOT / "scripts" / "configure-tray-icons.py"
        tray_data = home / "tray-data"
        tray_cache = home / "tray-cache"
        tray_cache.mkdir()
        for tname in ("UnityAmbiance", "UnityAmbiance-Dark"):
            (tray_data / "icons" / tname / "status" / "22").mkdir(parents=True)
        tray_env = env.copy()
        tray_env["UNITY_AMBIANCE_SANDBOX"] = "1"
        st0 = json.loads(
            subprocess.run(
                [sys.executable, str(tray_script), "status", "--data-home", str(tray_data), "--json"],
                env=tray_env,
                capture_output=True,
                text=True,
                check=True,
            ).stdout
        )
        check(st0["enabled"] is False, "monochrome tray tweak is disabled by default (opt-in)")

        subprocess.run(
            [
                sys.executable,
                str(tray_script),
                "enable",
                "--data-home",
                str(tray_data),
                "--cache-home",
                str(tray_cache),
            ],
            env=tray_env,
            capture_output=True,
            text=True,
            check=True,
        )
        st1 = json.loads(
            subprocess.run(
                [sys.executable, str(tray_script), "status", "--data-home", str(tray_data), "--json"],
                env=tray_env,
                capture_output=True,
                text=True,
                check=True,
            ).stdout
        )
        check(st1["enabled"] is True and st1["iconCount"] >= 35, "monochrome tray tweak enables cleanly")
        for tname in ("UnityAmbiance", "UnityAmbiance-Dark"):
            for sz in ("16", "22", "24"):
                for icon_key in ("steam_tray_mono", "nvidia-settings", "discord-tray", "obs-tray"):
                    svg_p = tray_data / "icons" / tname / "status" / sz / f"{icon_key}.svg"
                    check(svg_p.is_file(), f"tray tweak generated {tname}/status/{sz}/{icon_key}.svg")
                    ET.fromstring(svg_p.read_text(encoding="utf-8"))
            check(
                not (tray_data / "icons" / tname / "apps").exists(),
                f"tray tweak leaves {tname} apps/dock icons untouched",
            )

        subprocess.run(
            [
                sys.executable,
                str(tray_script),
                "disable",
                "--data-home",
                str(tray_data),
                "--cache-home",
                str(tray_cache),
            ],
            env=tray_env,
            capture_output=True,
            text=True,
            check=True,
        )
        st2 = json.loads(
            subprocess.run(
                [sys.executable, str(tray_script), "status", "--data-home", str(tray_data), "--json"],
                env=tray_env,
                capture_output=True,
                text=True,
                check=True,
            ).stdout
        )
        check(st2["enabled"] is False, "monochrome tray tweak disables cleanly")
        check(
            not (tray_data / "icons/UnityAmbiance-Dark/status/22/steam_tray_mono.svg").exists(),
            "disable removes steam_tray_mono.svg override",
        )
        check(
            not (tray_data / "unity-ambiance/tray-icons-state.json").exists(),
            "disable removes tray-icons-state.json",
        )

    print(f"Browser integration tests: {'PASS' if failed == 0 else 'FAIL'} ({passed} assertions)")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
