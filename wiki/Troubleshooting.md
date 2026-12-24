# Troubleshooting & FAQ

Start any investigation with built-in diagnostics:
```bash
./setup.sh --doctor
```

Every install, apply, or layout operation leaves a manifest-backed backup under `kde-backups/`. Roll back anytime:
```bash
./setup.sh --restore --list
./setup.sh --restore kde-backups/<backup-dir> --dry-run
./setup.sh --restore kde-backups/<backup-dir>
```

---

## Window decoration not appearing on Wayland (`cap_sys_nice`)
On PikaOS, Debian, Fedora, Arch, and similar distros, `/usr/bin/kwin_wayland` carries `cap_sys_nice=ep` (`AT_SECURE=1`), which makes glibc/Qt6 ignore user-level `QT_PLUGIN_PATH`.
- **Fix:** Run `./setup.sh --lim` (without `sudo`; it prompts for `sudo` only to install the `.so` plugins into the system Qt6 directory), then log out and back in.

## Unity Global Menu (`--menu-mode unity-lim`) does not appear on maximized windows
1. Run `./setup.sh --doctor` to verify `org.ambiance.unity.globalmenu` and `libunityglobalmenuplugin.so` are installed.
2. Re-run `./setup.sh --configure --menu-mode unity-lim` — `apply-theme.sh` automatically upgrades or inserts `org.ambiance.unity.globalmenu` into your live top panel.
3. Reload Plasma safely with `./scripts/restart-plasma.sh` (or re-login).

## Maximized Firefox or Chromium still shows its own Close/Min/Max buttons
Firefox and Chromium use CSD by default, so KWin's `BorderlessMaximizedWindows=true` cannot remove their tab-bar buttons.
- **Fix:** Use the built-in reversible browser integration (see **[Browser Integration](Browser-Integration)**):
  ```bash
  ./setup.sh --configure --firefox-mode ssd --chromium-mode ssd
  # Or keep floating Firefox tabs-in-titlebar and hide buttons only when maximized:
  ./setup.sh --configure --firefox-mode csd-hide-max
  ```
  Restart Firefox afterwards; close Chromium/Chrome **before** applying so it does not overwrite `Preferences` on exit.

## Context menu items look too compact or fonts changed unexpectedly
- Switch menu padding anytime with `--menu-density comfortable|compact|spacious` (default is Breeze-like `comfortable` 5 px; classic Unity 7 is `compact` 2 px).
- Keep your existing system fonts untouched with `--font-mode keep` (or `--keep-fonts`).
- Restart open Qt/GTK apps (like Dolphin) to reload Kvantum `.kvconfig`.

## `Icon theme "Humanity" not found` in terminal logs
On Debian/Ubuntu/PikaOS, Yaru lists `Humanity` as a fallback parent. Silence the harmless log with:
```bash
./setup.sh --install-humanity-icons
```

## Plasma 6.0–6.2 says KDecoration3 is unavailable
C++ LIM window decorations require **KDecoration3** (Plasma 6.3+). On Plasma 6.0–6.2, `./setup.sh` automatically builds only the standalone **Unity Global Menu** (`--globalmenu-only`, requiring only `ECM` + `Qt6`) and keeps Aurorae / your existing window decoration without error.

## Plasma Shell disappeared after running `plasmashell --replace` manually
Running `plasmashell --replace` inside Konsole binds Plasma to that terminal, so closing Konsole kills Plasma. Always restart Plasma using:
```bash
./scripts/restart-plasma.sh
```
Works on both systemd and non-systemd init systems.

## Kvantum theme does not apply or Qt apps still look like Breeze
1. Verify Qt6 Kvantum (`libkvantum.so`) is installed.
2. Check uppercase `~/.config/Kvantum/kvantum.kvconfig` (`theme=UnityAmbiance` or `UnityAmbiance-Dark`) and `~/.config/kdeglobals` `[KDE] widgetStyle=kvantum` or `kvantum-dark`.
3. Restart Qt applications (or log out/in) after switching themes.

## Visual Configurator browser does not open or `sudo` prompt fails
- Open the printed URL (`http://127.0.0.1:<port>/`) manually in any browser, or launch with `--port <N>` / `--no-open`.
- Graphical privilege elevation uses `kdialog --password` (`configurator/askpass.sh`). If `kdialog` is absent, copy the generated command from the Configurator's CLI bar and run it in a terminal.
