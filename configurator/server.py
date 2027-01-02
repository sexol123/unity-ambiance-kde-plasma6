#!/usr/bin/env python3
"""Zero-dependency visual configurator server for Unity Ambiance for KDE Plasma 6."""
from __future__ import annotations

import argparse
import json
import os
import secrets
import shutil
import signal
import subprocess
import sys
import threading
import time
import uuid
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

CONFIGURATOR_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = CONFIGURATOR_DIR.parent
UI_DIR = CONFIGURATOR_DIR / "ui"
ASKPASS_SH = CONFIGURATOR_DIR / "askpass.sh"
APP_WM_CLASS = "unity-ambiance-configurator"
APP_URL_PATH = f"/{APP_WM_CLASS}"
FLATPAK_APP_ID = "io.github.sexol123.UnityAmbianceConfigurator"
CHROMIUM_WAYLAND_APP_ID = f"chrome-127.0.0.1__{APP_WM_CLASS}-Default"
CHROMIUM_X11_WM_CLASS = f"127.0.0.1__{APP_WM_CLASS}"


def is_flatpak_runtime() -> bool:
    """Return True when executing inside a Flatpak sandbox (disabled during test sandbox runs)."""
    if os.environ.get("UNITY_AMBIANCE_SANDBOX") == "1":
        return False
    return os.environ.get("UNITY_AMBIANCE_FLATPAK") == "1" or Path("/.flatpak-info").is_file()


def wrap_host_command(
    argv: list[str],
    cwd: Path,
    *,
    askpass_sh: Path | None = None,
    extra_env: dict[str, str] | None = None,
) -> list[str]:
    """Execute a host command via flatpak-spawn --host when inside Flatpak, else return argv unchanged."""
    if not is_flatpak_runtime():
        return list(argv)
    spawn = shutil.which("flatpak-spawn")
    if not spawn:
        return list(argv)
    wrapped = [spawn, "--host", f"--directory={cwd}", "--env=PYTHONUNBUFFERED=1"]
    if askpass_sh and askpass_sh.is_file():
        wrapped.append(f"--env=SUDO_ASKPASS={askpass_sh}")
    for key in (
        "XDG_CONFIG_HOME",
        "XDG_DATA_HOME",
        "XDG_CACHE_HOME",
        "XDG_STATE_HOME",
        "UNITY_AMBIANCE_BACKUP_DIR",
        "UNITY_AMBIANCE_BACKUP_ROOT",
    ):
        val = os.environ.get(key)
        if val:
            wrapped.append(f"--env={key}={val}")
    if extra_env:
        for k, v in extra_env.items():
            wrapped.append(f"--env={k}={v}")
    wrapped.extend(argv)
    return wrapped

_FALLBACK_FAVICON_SVG = (
    '<?xml version="1.0" encoding="UTF-8"?>'
    '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">'
    '<rect x="4" y="6" width="56" height="52" rx="11" fill="#E95420"/>'
    '</svg>'
).encode("utf-8")
_ICON_SVG_PATH = CONFIGURATOR_DIR / "unity-ambiance-configurator.svg"
FAVICON_SVG = (
    _ICON_SVG_PATH.read_bytes()
    if _ICON_SVG_PATH.is_file()
    else _FALLBACK_FAVICON_SVG
)

sys.path.insert(0, str(CONFIGURATOR_DIR))
import state as state_mod  # noqa: E402


class JobRunner:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._jobs: dict[str, dict[str, Any]] = {}
        self._active_job_id: str | None = None

    def start(self, argv: list[str], cwd: Path, restart_recommended: bool = False) -> dict[str, Any]:
        with self._lock:
            if self._active_job_id:
                cur = self._jobs.get(self._active_job_id)
                if cur and cur["running"]:
                    raise RuntimeError("Another task is already running")

            job_id = uuid.uuid4().hex[:12]
            env = os.environ.copy()
            env["PYTHONUNBUFFERED"] = "1"
            if ASKPASS_SH.is_file():
                env["SUDO_ASKPASS"] = str(ASKPASS_SH)

            cmd = wrap_host_command(argv, cwd, askpass_sh=ASKPASS_SH)
            proc = subprocess.Popen(
                cmd,
                cwd=str(cwd) if not is_flatpak_runtime() else None,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",
                errors="replace",
                bufsize=1,
                env=env,
                start_new_session=True,
            )
            job = {
                "id": job_id,
                "argv": argv,
                "proc": proc,
                "lines": [f"$ {' '.join(argv)}\n"],
                "running": True,
                "exitCode": None,
                "startedAt": time.time(),
                "restartRecommended": restart_recommended,
            }
            self._jobs[job_id] = job
            self._active_job_id = job_id

        t = threading.Thread(target=self._reader_loop, args=(job_id,), daemon=True)
        t.start()
        return {"jobId": job_id, "command": " ".join(argv)}

    def _reader_loop(self, job_id: str) -> None:
        with self._lock:
            job = self._jobs[job_id]
            proc = job["proc"]
        assert proc.stdout is not None
        try:
            for line in proc.stdout:
                with self._lock:
                    job["lines"].append(line)
        finally:
            rc = proc.wait()
            with self._lock:
                job["running"] = False
                job["exitCode"] = rc
                if self._active_job_id == job_id:
                    self._active_job_id = None

    def get(self, job_id: str, offset: int = 0) -> dict[str, Any] | None:
        with self._lock:
            job = self._jobs.get(job_id)
            if not job:
                return None
            lines = job["lines"][offset:]
            return {
                "id": job["id"],
                "running": job["running"],
                "exitCode": job["exitCode"],
                "offset": offset + len(lines),
                "lines": lines,
                "restartRecommended": bool(job.get("restartRecommended", False)),
            }

    def cancel(self, job_id: str) -> bool:
        with self._lock:
            job = self._jobs.get(job_id)
            if not job or not job["running"]:
                return False
            proc = job["proc"]
        signaled = False
        try:
            os.killpg(os.getpgid(proc.pid), signal.SIGTERM)
            signaled = True
        except OSError:
            try:
                proc.terminate()
                signaled = True
            except OSError:
                pass
        if signaled:
            def _escalate(p: subprocess.Popen[str]) -> None:
                try:
                    p.wait(timeout=2.5)
                except subprocess.TimeoutExpired:
                    try:
                        os.killpg(os.getpgid(p.pid), signal.SIGKILL)
                    except OSError:
                        try:
                            p.kill()
                        except OSError:
                            pass
            threading.Thread(target=_escalate, args=(proc,), daemon=True).start()
            with self._lock:
                job["lines"].append("\n[Cancelled by user]\n")
        return signaled

    def cancel_all(self) -> None:
        with self._lock:
            running_ids = [jid for jid, j in self._jobs.items() if j.get("running")]
        for jid in running_ids:
            self.cancel(jid)

    def has_running(self) -> bool:
        with self._lock:
            return any(bool(j.get("running")) for j in self._jobs.values())


class ClientTracker:
    """Tracks active browser windows via heartbeats so the server exits when unused."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._clients: dict[str, float] = {}
        self._had_any: bool = False
        self._last_closing_at: float | None = None

    def mark_active(self, client_id: str, now: float | None = None) -> None:
        ts = time.monotonic() if now is None else now
        cid = (client_id or "default")[:64]
        with self._lock:
            self._clients[cid] = ts
            self._had_any = True
            self._last_closing_at = None

    def mark_closing(self, client_id: str, now: float | None = None) -> None:
        ts = time.monotonic() if now is None else now
        cid = (client_id or "default")[:64]
        with self._lock:
            self._clients.pop(cid, None)
            if not self._clients:
                self._last_closing_at = ts

    def should_shutdown(
        self,
        now: float | None = None,
        *,
        job_running: bool = False,
        browser_proc_exited: bool = False,
        uptime: float = 0.0,
        closing_grace: float = 2.5,
        stale_timeout: float = 18.0,
        startup_orphan_timeout: float = 15.0,
    ) -> bool:
        if job_running:
            return False
        ts = time.monotonic() if now is None else now
        with self._lock:
            expired = [cid for cid, last_seen in self._clients.items() if (ts - last_seen) > stale_timeout]
            for cid in expired:
                self._clients.pop(cid, None)
            if self._clients:
                return False
            if self._had_any:
                if self._last_closing_at is not None:
                    return (ts - self._last_closing_at) >= closing_grace
                return True
            if browser_proc_exited and uptime >= startup_orphan_timeout:
                return True
            return False


def make_handler(
    token: str,
    runner: JobRunner,
    server_ref: dict[str, Any],
    tracker: ClientTracker | None = None,
) -> type[BaseHTTPRequestHandler]:
    client_tracker = tracker if tracker is not None else ClientTracker()
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, fmt: str, *args: Any) -> None:
            # Keep terminal quiet unless verbose debugging is enabled.
            if os.environ.get("UNITY_CONFIGURATOR_DEBUG"):
                super().log_message(fmt, *args)

        def _send_security_headers(self) -> None:
            self.send_header("X-Frame-Options", "DENY")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header(
                "Content-Security-Policy",
                "default-src 'self'; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'; frame-ancestors 'none'",
            )

        def _check_host_and_origin(self, require_same_origin: bool = False) -> bool:
            host = (self.headers.get("Host") or "").strip().lower()
            srv = server_ref.get("server")
            port = srv.server_address[1] if srv is not None else None
            allowed_hosts = {"127.0.0.1", "localhost"}
            if port is not None:
                allowed_hosts.update({f"127.0.0.1:{port}", f"localhost:{port}"})
            if host and host not in allowed_hosts:
                return False
            origin = (self.headers.get("Origin") or "").strip().lower()
            if origin:
                allowed_origins = {f"http://{h}" for h in allowed_hosts}
                if origin not in allowed_origins:
                    return False
            elif require_same_origin:
                fetch_site = (self.headers.get("Sec-Fetch-Site") or "").strip().lower()
                if fetch_site and fetch_site not in ("same-origin", "none"):
                    return False
            return True

        def _send_json(self, code: int, payload: Any) -> None:
            raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Cache-Control", "no-store")
            self._send_security_headers()
            self.end_headers()
            self.wfile.write(raw)

        def _send_bytes(self, code: int, body: bytes, content_type: str) -> None:
            self.send_response(code)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self._send_security_headers()
            self.end_headers()
            self.wfile.write(body)

        def _check_token(self) -> bool:
            hdr = self.headers.get("X-Unity-Token", "")
            return secrets.compare_digest(hdr, token)

        def _read_json_body(self) -> dict[str, Any]:
            try:
                length = int(self.headers.get("Content-Length") or 0)
            except ValueError:
                return {}
            if length <= 0 or length > 262_144:
                return {}
            raw = self.rfile.read(length)
            try:
                data = json.loads(raw.decode("utf-8"))
                return data if isinstance(data, dict) else {}
            except Exception:
                return {}

        def do_GET(self) -> None:
            if not self._check_host_and_origin():
                self._send_json(HTTPStatus.FORBIDDEN, {"error": "Invalid Host header"})
                return
            parsed = urlparse(self.path)
            path = parsed.path

            if path in ("/", "/index.html", APP_URL_PATH, f"{APP_URL_PATH}/"):
                html = (UI_DIR / "index.html").read_text(encoding="utf-8")
                html = html.replace("__UNITY_API_TOKEN__", token)
                self._send_bytes(HTTPStatus.OK, html.encode("utf-8"), "text/html; charset=utf-8")
                return

            if path in ("/favicon.svg", "/favicon.ico"):
                self._send_bytes(HTTPStatus.OK, FAVICON_SVG, "image/svg+xml")
                return

            if path == "/assets/style.css":
                data = (UI_DIR / "style.css").read_bytes()
                self._send_bytes(HTTPStatus.OK, data, "text/css; charset=utf-8")
                return

            if path == "/assets/i18n.js":
                data = (UI_DIR / "i18n.js").read_bytes()
                self._send_bytes(HTTPStatus.OK, data, "application/javascript; charset=utf-8")
                return

            if path == "/assets/app.js":
                data = (UI_DIR / "app.js").read_bytes()
                self._send_bytes(HTTPStatus.OK, data, "application/javascript; charset=utf-8")
                return

            if path.startswith("/api/"):
                if not self._check_token():
                    self._send_json(HTTPStatus.FORBIDDEN, {"error": "Invalid or missing session token"})
                    return
                if path == "/api/state":
                    self._send_json(HTTPStatus.OK, state_mod.read_system_state(PROJECT_ROOT))
                    return
                if path.startswith("/api/job/"):
                    job_id = path[len("/api/job/"):].strip("/")
                    qs = parse_qs(parsed.query)
                    try:
                        offset = max(0, int((qs.get("offset") or ["0"])[0]))
                    except ValueError:
                        offset = 0
                    data = runner.get(job_id, offset)
                    if data is None:
                        self._send_json(HTTPStatus.NOT_FOUND, {"error": "Job not found"})
                        return
                    if not data["running"]:
                        data["state"] = state_mod.read_system_state(PROJECT_ROOT)
                    self._send_json(HTTPStatus.OK, data)
                    return

            self._send_json(HTTPStatus.NOT_FOUND, {"error": "Not found"})

        def do_POST(self) -> None:
            if not self._check_host_and_origin(require_same_origin=True):
                self._send_json(HTTPStatus.FORBIDDEN, {"error": "Invalid Host or Origin header"})
                return
            parsed = urlparse(self.path)
            path = parsed.path
            if not path.startswith("/api/"):
                self._send_json(HTTPStatus.NOT_FOUND, {"error": "Not found"})
                return
            if not self._check_token():
                self._send_json(HTTPStatus.FORBIDDEN, {"error": "Invalid or missing session token"})
                return

            body = self._read_json_body()

            if path == "/api/preview-command":
                action = str(body.get("action") or "install")
                payload = body.get("settings") if isinstance(body.get("settings"), dict) else body
                try:
                    cmd = state_mod.format_cli_preview(action, payload, PROJECT_ROOT)
                except ValueError as exc:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                    return
                self._send_json(HTTPStatus.OK, {"command": cmd})
                return

            if path == "/api/check-update":
                force = bool(body.get("force", True))
                vinfo = state_mod.read_version_info(PROJECT_ROOT, check_remote=True, force_remote=force)
                self._send_json(HTTPStatus.OK, {"versionInfo": vinfo})
                return

            if path == "/api/run":
                action = str(body.get("action") or "")
                payload = body.get("settings") if isinstance(body.get("settings"), dict) else body
                try:
                    argv = state_mod.build_command(action, payload, PROJECT_ROOT)
                    is_dry = bool(payload.get("dryRun"))
                    needs_restart = (
                        not is_dry
                        and action in ("install", "configure", "upgrade", "restore", "uninstall", "tray-icons", "no-tray-icons")
                    )
                    res = runner.start(argv, PROJECT_ROOT, restart_recommended=needs_restart)
                except (ValueError, RuntimeError, OSError) as exc:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                    return
                self._send_json(HTTPStatus.OK, res)
                return

            if path.startswith("/api/job/") and path.endswith("/cancel"):
                job_id = path[len("/api/job/"):-len("/cancel")].strip("/")
                ok = runner.cancel(job_id)
                self._send_json(HTTPStatus.OK, {"cancelled": ok})
                return

            if path == "/api/backup/delete":
                try:
                    res = state_mod.delete_backup(body.get("backupName"), PROJECT_ROOT)
                except PermissionError as exc:
                    self._send_json(HTTPStatus.CONFLICT, {"error": str(exc)})
                    return
                except (ValueError, OSError) as exc:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                    return
                self._send_json(HTTPStatus.OK, res)
                return

            if path == "/api/heartbeat":
                cid = str(body.get("clientId") or "default")
                cstate = str(body.get("state") or "active")
                if cstate == "closing":
                    client_tracker.mark_closing(cid)
                else:
                    client_tracker.mark_active(cid)
                self._send_json(HTTPStatus.OK, {"ok": True})
                return

            if path == "/api/shutdown":
                runner.cancel_all()
                self._send_json(HTTPStatus.OK, {"shuttingDown": True})
                srv = server_ref.get("server")
                if srv is not None:
                    threading.Thread(target=srv.shutdown, daemon=True).start()
                return

            self._send_json(HTTPStatus.NOT_FOUND, {"error": "Not found"})

    return Handler


def _desktop_quote_exec(path: Path) -> str:
    """Quote an executable path per the Freedesktop Desktop Entry Spec."""
    raw = str(path)
    if any(ch in raw for ch in (' ', '\t', '"', '\\', '$', '`', "'", '&', '|', ';', '<', '>', '(', ')')):
        escaped = raw.replace("\\", "\\\\").replace('"', '\\"').replace("$", "\\$").replace("`", "\\`")
        return f'"{escaped}"'
    return raw


def ensure_desktop_entry() -> None:
    """Ensure desktop entries exist with exact Wayland app_id & X11 StartupWMClass mappings
    so KWin/Plasma displays the Configurator icon in the dock for BOTH Chromium and Firefox.
    """
    if os.environ.get("UNITY_AMBIANCE_SANDBOX") == "1":
        return
    in_flatpak = is_flatpak_runtime()
    tpl = CONFIGURATOR_DIR / "unity-ambiance-configurator.desktop.in"
    launcher = PROJECT_ROOT / "unity-ambiance-configurator"
    if not in_flatpak and (not tpl.is_file() or not launcher.is_file()):
        return
    data_home = Path(os.environ.get("XDG_DATA_HOME") or (Path.home() / ".local/share"))
    apps_dir = data_home / "applications"
    icon_dir = data_home / "icons" / "hicolor" / "scalable" / "apps"
    icon_dst = icon_dir / f"{APP_WM_CLASS}.svg"
    dst = apps_dir / f"{APP_WM_CLASS}.desktop"
    chromium_alias = apps_dir / f"{CHROMIUM_WAYLAND_APP_ID}.desktop"
    changed = False
    icon_changed = False
    try:
        if not in_flatpak and _ICON_SVG_PATH.is_file():
            svg_bytes = _ICON_SVG_PATH.read_bytes()
            if not icon_dst.is_file() or icon_dst.read_bytes() != svg_bytes:
                icon_dir.mkdir(parents=True, exist_ok=True)
                icon_dst.write_bytes(svg_bytes)
                icon_changed = True
                changed = True

        exec_cmd = f"flatpak run {FLATPAK_APP_ID}" if in_flatpak else _desktop_quote_exec(launcher)
        icon_ref = FLATPAK_APP_ID if in_flatpak else APP_WM_CLASS
        if not in_flatpak:
            rendered = tpl.read_text(encoding="utf-8").replace("@EXEC_PATH@", exec_cmd)
            if not dst.is_file() or dst.read_text(encoding="utf-8", errors="ignore") != rendered:
                apps_dir.mkdir(parents=True, exist_ok=True)
                dst.write_text(rendered, encoding="utf-8")
                changed = True

        # Hidden alias matching Chromium Ozone Wayland's generated app_id
        # (chrome-127.0.0.1__unity-ambiance-configurator-Default) and X11 WM_CLASS
        # (127.0.0.1__unity-ambiance-configurator) without duplicating Dash entries.
        alias_content = (
            "[Desktop Entry]\n"
            "Type=Application\n"
            "Version=1.0\n"
            "Name=Unity Ambiance Configurator\n"
            f"Exec={exec_cmd}\n"
            f"Icon={icon_ref}\n"
            "Terminal=false\n"
            "NoDisplay=true\n"
            f"StartupWMClass={CHROMIUM_X11_WM_CLASS}\n"
        )
        if not chromium_alias.is_file() or chromium_alias.read_text(encoding="utf-8", errors="ignore") != alias_content:
            apps_dir.mkdir(parents=True, exist_ok=True)
            chromium_alias.write_text(alias_content, encoding="utf-8")
            changed = True
    except OSError:
        return

    if icon_changed:
        gtk_cache = shutil.which("gtk-update-icon-cache")
        hicolor_root = data_home / "icons" / "hicolor"
        if gtk_cache and hicolor_root.is_dir():
            try:
                subprocess.run(
                    [gtk_cache, "-f", "-t", str(hicolor_root)],
                    stdin=subprocess.DEVNULL,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    timeout=5,
                    check=False,
                )
            except Exception:
                pass

    if changed:
        kbuild = shutil.which("kbuildsycoca6") or shutil.which("kbuildsycoca5")
        if kbuild:
            try:
                subprocess.run(
                    [kbuild],
                    stdin=subprocess.DEVNULL,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    timeout=5,
                    check=False,
                )
            except Exception:
                pass


CHROMIUM_BROWSERS = (
    "chromium",
    "chromium-browser",
    "google-chrome",
    "google-chrome-stable",
    "brave-browser",
    "brave",
    "vivaldi",
    "vivaldi-stable",
    "microsoft-edge",
    "microsoft-edge-stable",
    "opera",
    "ungoogled-chromium",
    "thorium-browser",
)

FIREFOX_BROWSERS = (
    "firefox",
    "firefox-esr",
    "librewolf",
    "floorp",
    "waterfox",
    "zen-browser",
)


def build_app_window_command(exe: str, url: str) -> list[str]:
    """Build Chromium-family --app launch command with dedicated profile and WM_CLASS/app_id."""
    cache_home = Path(os.environ.get("XDG_CACHE_HOME") or (Path.home() / ".cache"))
    profile_dir = cache_home / f"{APP_WM_CLASS}-profile"
    try:
        prefs_file = profile_dir / "Default" / "Preferences"
        if not prefs_file.is_file():
            prefs_file.parent.mkdir(parents=True, exist_ok=True)
            prefs_file.write_text(
                json.dumps({"browser": {"custom_chrome_frame": False}}, indent=2) + "\n",
                encoding="utf-8",
            )
    except OSError:
        pass
    return [
        exe,
        f"--app={url}",
        f"--user-data-dir={profile_dir}",
        f"--class={APP_WM_CLASS}",
        f"--name={APP_WM_CLASS}",
        "--window-size=1280,840",
        "--no-first-run",
        "--no-default-browser-check",
    ]


def build_firefox_window_command(exe: str, url: str) -> list[str]:
    """Build Firefox/Gecko standalone chromeless window command with dedicated profile and WM_CLASS/app_id."""
    cache_home = Path(os.environ.get("XDG_CACHE_HOME") or (Path.home() / ".cache"))
    profile_dir = cache_home / f"{APP_WM_CLASS}-firefox-profile"
    try:
        chrome_dir = profile_dir / "chrome"
        chrome_dir.mkdir(parents=True, exist_ok=True)
        user_js = profile_dir / "user.js"
        user_js_content = (
            'user_pref("toolkit.legacyUserProfileCustomizations.stylesheets", true);\n'
            'user_pref("browser.tabs.inTitlebar", 0);\n'
            'user_pref("dom.allow_scripts_to_close_windows", true);\n'
            'user_pref("browser.shell.checkDefaultBrowser", false);\n'
            'user_pref("browser.aboutwelcome.enabled", false);\n'
            'user_pref("trailhead.firstrun.didSeeAboutWelcome", true);\n'
            'user_pref("browser.startup.homepage_override.mstone", "ignore");\n'
            'user_pref("browser.sessionstore.resume_from_crash", false);\n'
            'user_pref("browser.sessionstore.max_resumed_crashes", 0);\n'
            'user_pref("toolkit.startup.max_resumed_crashes", -1);\n'
            'user_pref("toolkit.startup.recent_crashes", 0);\n'
            'user_pref("browser.tabs.warnOnClose", false);\n'
            'user_pref("datareporting.policy.dataSubmissionPolicyBypassNotification", true);\n'
        )
        if not user_js.is_file() or user_js.read_text(encoding="utf-8", errors="ignore") != user_js_content:
            user_js.write_text(user_js_content, encoding="utf-8")
        lock_file = profile_dir / "lock"
        if not lock_file.is_symlink() and not lock_file.exists():
            (profile_dir / ".startup-incomplete").unlink(missing_ok=True)
        user_chrome = chrome_dir / "userChrome.css"
        user_chrome_content = (
            "#TabsToolbar, #nav-bar, #PersonalToolbar, #titlebar {\n"
            "  visibility: collapse !important;\n"
            "}\n"
        )
        if not user_chrome.is_file() or user_chrome.read_text(encoding="utf-8", errors="ignore") != user_chrome_content:
            user_chrome.write_text(user_chrome_content, encoding="utf-8")
    except OSError:
        pass
    return [
        exe,
        "--no-remote",
        "--profile",
        str(profile_dir),
        f"--class={APP_WM_CLASS}",
        f"--name={APP_WM_CLASS}",
        "--width",
        "1280",
        "--height",
        "840",
        "--new-window",
        url,
    ]


def open_app_window(
    url: str,
    preferred_browser: str = "auto",
    proc_out: list[subprocess.Popen[Any]] | None = None,
) -> bool:
    """Prefer a standalone chromeless window with dedicated Configurator dock icon.

    In ``auto`` mode, prefers Firefox/Gecko first because Firefox honours
    ``--class=unity-ambiance-configurator`` natively on BOTH Wayland and X11
    (guaranteeing the Configurator's own icon in Plasma's dock), then falls back
    to Chromium-family (--app) and xdg-open.
    """
    ensure_desktop_entry()
    pref = (preferred_browser or os.environ.get("UNITY_CONFIGURATOR_BROWSER") or "auto").strip().lower()

    def _which_browser(name: str) -> str | None:
        if is_flatpak_runtime():
            for prefix in ("/run/host/usr/bin", "/run/host/usr/local/bin", "/run/host/bin"):
                cand = Path(prefix) / name
                if cand.is_file() and os.access(cand, os.X_OK):
                    return f"/{'/'.join(cand.parts[3:])}"
            return None
        return shutil.which(name)

    def _try_chromium() -> bool:
        env = os.environ.copy()
        desktop_id = f"{FLATPAK_APP_ID}.desktop" if is_flatpak_runtime() else f"{APP_WM_CLASS}.desktop"
        env["CHROME_DESKTOP"] = desktop_id
        for browser in CHROMIUM_BROWSERS:
            exe = _which_browser(browser)
            if exe:
                try:
                    raw_cmd = build_app_window_command(exe, url)
                    cmd = wrap_host_command(raw_cmd, PROJECT_ROOT, extra_env={"CHROME_DESKTOP": desktop_id})
                    p = subprocess.Popen(
                        cmd,
                        stdin=subprocess.DEVNULL,
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                        env=env,
                        start_new_session=True,
                    )
                    if proc_out is not None:
                        proc_out.append(p)
                    return True
                except OSError:
                    continue
        return False

    def _try_firefox() -> bool:
        for browser in FIREFOX_BROWSERS:
            exe = _which_browser(browser)
            if exe:
                try:
                    raw_cmd = build_firefox_window_command(exe, url)
                    cmd = wrap_host_command(raw_cmd, PROJECT_ROOT)
                    p = subprocess.Popen(
                        cmd,
                        stdin=subprocess.DEVNULL,
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                        start_new_session=True,
                    )
                    if proc_out is not None:
                        proc_out.append(p)
                    return True
                except OSError:
                    continue
        return False

    if pref == "chromium":
        if _try_chromium() or _try_firefox():
            return True
    else:
        if _try_firefox() or _try_chromium():
            return True

    if is_flatpak_runtime() and shutil.which("flatpak-spawn"):
        try:
            subprocess.Popen(
                ["flatpak-spawn", "--host", "xdg-open", url],
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                start_new_session=True,
            )
            return True
        except OSError:
            pass

    if shutil.which("xdg-open"):
        try:
            subprocess.Popen(
                ["xdg-open", url],
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                start_new_session=True,
            )
            return True
        except OSError:
            pass
    try:
        return webbrowser.open(url)
    except Exception:
        return False


def main() -> int:
    ap = argparse.ArgumentParser(description="Unity Ambiance for KDE Plasma 6 — Visual Configurator")
    ap.add_argument("--port", type=int, default=0, help="Port on 127.0.0.1 (0 = auto ephemeral port)")
    ap.add_argument("--no-browser", action="store_true", help="Print URL without opening a browser window")
    ap.add_argument("--keep-alive", action="store_true", help="Keep server running even after browser window closes")
    ap.add_argument("--browser", choices=("auto", "chromium", "firefox"), default="auto", help="Preferred browser engine for standalone window")
    args = ap.parse_args()

    token = secrets.token_urlsafe(24)
    runner = JobRunner()
    tracker = ClientTracker()
    server_ref: dict[str, Any] = {}
    handler_cls = make_handler(token, runner, server_ref, tracker)
    httpd = ThreadingHTTPServer(("127.0.0.1", args.port), handler_cls)
    server_ref["server"] = httpd
    port = httpd.server_address[1]
    url = f"http://127.0.0.1:{port}{APP_URL_PATH}"

    startup_banners = {
        "ru": (
            f"Unity Ambiance Configurator запущен.\n"
            f"Перейдите по ссылке или откройте её в браузере: {url}\n"
            f"(Нажмите Ctrl+C или кнопку «Закрыть» в окне для остановки)"
        ),
        "uk": (
            f"Unity Ambiance Configurator запущено.\n"
            f"Перейдіть за посиланням або відкрийте його у браузері: {url}\n"
            f"(Натисніть Ctrl+C або кнопку «Закрити» для зупинки)"
        ),
        "de": (
            f"Unity Ambiance Konfigurator läuft.\n"
            f"Öffnen Sie diesen Link in Ihrem Browser: {url}\n"
            f"(Drücken Sie Strg+C oder klicken Sie im Fenster auf Schließen)"
        ),
        "fr": (
            f"Configurateur Unity Ambiance démarré.\n"
            f"Ouvrez ce lien dans votre navigateur : {url}\n"
            f"(Appuyez sur Ctrl+C ou cliquez sur Fermer pour arrêter)"
        ),
        "es": (
            f"Configurador Unity Ambiance en ejecución.\n"
            f"Abre este enlace en tu navegador: {url}\n"
            f"(Pulsa Ctrl+C o haz clic en Cerrar para detener)"
        ),
        "it": (
            f"Configuratore Unity Ambiance avviato.\n"
            f"Apri questo collegamento nel browser: {url}\n"
            f"(Premi Ctrl+C o fai clic su Chiudi per arrestare)"
        ),
        "pl": (
            f"Konfigurator Unity Ambiance uruchomiony.\n"
            f"Otwórz ten link w przeglądarce: {url}\n"
            f"(Naciśnij Ctrl+C lub kliknij Zamknij, aby zatrzymać)"
        ),
        "pt": (
            f"Configurador Unity Ambiance em execução.\n"
            f"Abra esta ligação no seu navegador: {url}\n"
            f"(Prima Ctrl+C ou clique em Fechar para parar)"
        ),
        "nl": (
            f"Unity Ambiance Configurator is gestart.\n"
            f"Open deze link in uw browser: {url}\n"
            f"(Druk op Ctrl+C of klik op Sluiten om te stoppen)"
        ),
        "en": (
            f"Unity Ambiance Configurator is running.\n"
            f"Open this link in your browser: {url}\n"
            f"(Press Ctrl+C or click Close in the window to stop)"
        ),
    }
    lang_env = (os.environ.get("LC_ALL") or os.environ.get("LANG") or "en").lower()
    banner_lang = "en"
    for code in startup_banners:
        if lang_env.startswith(code):
            banner_lang = code
            break
    if lang_env.startswith("be"):
        banner_lang = "ru"
    print(startup_banners[banner_lang], flush=True)
    browser_procs: list[subprocess.Popen[Any]] = []
    if not args.no_browser:
        open_app_window(url, preferred_browser=args.browser, proc_out=browser_procs)

    stop_watchdog = threading.Event()
    started_at = time.monotonic()

    def _watchdog() -> None:
        while not stop_watchdog.wait(0.5):
            proc_exited = bool(browser_procs) and all(p.poll() is not None for p in browser_procs)
            if tracker.should_shutdown(
                job_running=runner.has_running(),
                browser_proc_exited=proc_exited,
                uptime=time.monotonic() - started_at,
            ):
                httpd.shutdown()
                return

    if not args.keep_alive:
        threading.Thread(target=_watchdog, daemon=True).start()

    def _sig_handler(_sig: int, _frame: Any) -> None:
        stop_watchdog.set()
        threading.Thread(target=httpd.shutdown, daemon=True).start()

    signal.signal(signal.SIGINT, _sig_handler)
    signal.signal(signal.SIGTERM, _sig_handler)

    try:
        httpd.serve_forever(poll_interval=0.25)
    finally:
        stop_watchdog.set()
        runner.cancel_all()
        httpd.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
