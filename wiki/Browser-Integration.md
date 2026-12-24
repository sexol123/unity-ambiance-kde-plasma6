# Browser Integration (Firefox & Chromium)

Browsers using **Client-Side Decorations (CSD)** draw their own `Close / Minimize / Maximize` buttons inside the tab bar. When maximized under Unity's `BorderlessMaximizedWindows=true` + top-panel `Application Title Bar`, those extra browser buttons sit redundantly beneath the Unity top panel.

Unity Ambiance provides **optional, strictly user-local, 100% reversible** browser integration via CLI (`--firefox-mode`, `--chromium-mode`), `scripts/configure-browsers.py`, and the **Visual Configurator** (**Panels & System → Browsers**).

---

## Firefox & Gecko Forks

Supports **Firefox**, **LibreWolf**, **Floorp**, and **Waterfox** (native, Flatpak, and Snap profiles).

| Mode | Flag | Behaviour |
|---|---|---|
| **Do not modify** *(default)* | `--firefox-mode keep` | Leaves browser profiles untouched |
| **Native Unity titlebar** *(recommended)* | `--firefox-mode ssd` | Sets `browser.tabs.inTitlebar = 0` via a marked block in `user.js`. Floating windows use the native **Unity Ambiance** KWin titlebar; maximized windows strip the titlebar cleanly so tabs sit flush beneath the 24 px Unity top bar with zero duplicate buttons. |
| **Compact floating + clean maximized** | `--firefox-mode csd-hide-max` | Keeps compact tabs-in-titlebar when floating and adds a marked `userChrome.css` rule hiding `.titlebar-buttonbox-container` ONLY when maximized or fullscreen (`toolkit.legacyUserProfileCustomizations.stylesheets = true`), preserving any existing custom `userChrome.css` rules. |
| **Revert** | `--firefox-mode restore` | Removes Unity Ambiance blocks from `user.js` and `chrome/userChrome.css` and restores tracked `prefs.js` values. |

```bash
# Native Unity titlebar (recommended)
./setup.sh --configure --firefox-mode ssd

# Compact tabs floating, hide CSD buttons when maximized/fullscreen
./setup.sh --configure --firefox-mode csd-hide-max
```

> **Note:** Restart Firefox after applying for `user.js` / `userChrome.css` changes to take effect.

---

## Chromium & Chromium-Based Browsers

Supports **Chromium**, **Google Chrome** (Stable / Beta / Unstable), **Brave**, **Vivaldi**, **Microsoft Edge**, and **Opera** (native, Flatpak, and Snap profiles).

| Mode | Flag | Behaviour |
|---|---|---|
| **Do not modify** *(default)* | `--chromium-mode keep` | Leaves browser profiles untouched |
| **System Unity titlebar** | `--chromium-mode ssd` | Sets `browser.custom_chrome_frame = false` in detected profile `Preferences` files (plus `vivaldi.window.use_native_window = true` for Vivaldi). Floating windows use Unity Ambiance KWin titlebars; maximized windows sit flush beneath the Unity top bar with zero internal CSD buttons. |
| **Revert** | `--chromium-mode restore` | Restores original `custom_chrome_frame` / `use_native_window` values from `browser-state.json`. |

```bash
# Close Chromium/Chrome first, then run:
./setup.sh --configure --chromium-mode ssd
```

> **Important:** Close running Chromium/Chrome/Brave/Edge/Vivaldi windows **before** applying, otherwise Chromium will overwrite `Preferences` with its in-memory copy when it exits.

---

## Clean Uninstall & Rollback

All tracked changes are stored in `~/.local/share/unity-ambiance/browser-state.json`.
- Revert anytime: `./setup.sh --configure --firefox-mode restore --chromium-mode restore` (or `python3 scripts/configure-browsers.py --restore-all`).
- Running `./setup.sh --uninstall` automatically reverts all browser tweaks.
