# Global Menu & Locally Integrated Menus (LIM)

Unity Ambiance gives you complete freedom to combine **top-panel Global Menu** (`org.ambiance.unity.globalmenu` / `org.kde.plasma.appmenu`) and **window-titlebar LIM** (Locally Integrated Menu) via CLI flags, the **Visual Configurator**, or **System Settings → Window Decorations → Unity Ambiance → Menu and Search**.

---

## Menu Modes (`--menu-mode`)

| Mode | Top Panel Global Menu | Titlebar LIM | Best For |
|---|---|---|---|
| `both` *(default)* | Enabled (horizontal bar) | Enabled (hover / Alt) | Authentic Ubuntu Unity hybrid |
| **`unity-lim`** | **Maximized / fullscreen windows ONLY** (`org.ambiance.unity.globalmenu`) | **Always visible** (hidden when maximized) | **Zero menu duplication:** floating windows show LIM in their titlebar; maximized windows move the menu cleanly into the top panel |
| `both --hide-lim-maximized` | Enabled (horizontal bar) | Unmaximized windows only | Zero duplication even when maximized windows keep titlebars |
| `global` | Enabled (horizontal bar) | Hidden (`HideApplicationMenu=true`) | Classic top-panel Global Menu only; clean window titlebars |
| `lim` | Omitted from top panel | Enabled | Menus strictly inside window titlebars |
| `none` | Omitted from top panel | Disabled (`UBUNTU_MENUPROXY` off) | Standard in-window menubars |

---

## Top-Panel Global Menu Visibility (`--global-menu-visibility`)

Powered by our custom **Unity Global Menu** plasmoid (`org.ambiance.unity.globalmenu`) and decoupled Qt6 QML DBusMenu plugin (`libunityglobalmenuplugin.so`, works on **Plasma 6.0+**):

| Value | Behaviour |
|---|---|
| `always` | Always show the active window's menu bar on the top panel |
| `maximized` | Show ONLY when the active window is maximized or fullscreen (collapses to `0 px` for normal windows; auto-upgrades `org.kde.plasma.appmenu`) |
| `hover` | Hidden until the cursor hovers the top-panel menu zone or `Alt` is held |
| `maximized-hover` | Combines `maximized` + `hover` |

Switching modes via `./setup.sh --configure --menu-mode unity-lim` automatically upgrades or inserts `org.ambiance.unity.globalmenu` on the live top panel via `PlasmaShell.evaluateScript` without resetting your panel layout.

---

## Titlebar LIM Visibility (`--lim-visibility`)

| Value | Behaviour |
|---|---|
| `hover` *(default)* | Authentic Unity 7: shows window title normally; reveals menu on titlebar hover or `Alt` |
| `always` | Menu always visible in the titlebar |
| `always-caption-hover` | Menu always visible; hovering reveals the full window title when shortened |
| `active-only` | Menu always visible on the focused window; unfocused windows show only their title |
| `active-hover` | Menu reveals on hover of the focused window only |

Additional LIM flags:
- `--hide-lim-maximized` / `--show-lim-maximized`: hide titlebar LIM on maximized windows.
- `--lim-hamburger` / `--no-lim-hamburger`: collapse the entire LIM menu bar into a single compact `☰` button.
- `--lim-overflow-mode full|preserve-title`: use full titlebar width (default) or reserve space for the window title and fold extra items into the trailing overflow button.
- `--lim-overflow-icon ellipsis|hamburger`: display baseline-aligned `…` dots or a `☰` hamburger icon for overflowed items.
- `--lim-overflow-hover` / `--no-lim-overflow-hover`: open the overflow dropdown on hover + click (default) or click only.

---

## Merged Maximized Top Bar (`--unity-maximized`)

The Unity Classic 24 px top bar arranges widgets in classic Ubuntu order:
```text
[Application Title Bar (Close/Min/Max + Title)] [Unity Global Menu] [Spacer] [System Tray] [Digital Clock]
```

1. Install the Plasma 6 applet [Application Title Bar](https://store.kde.org/p/2135509) (`com.github.antroids.application-title-bar`) via **Right-click Panel → Add Widgets → Get New Widgets**.
2. Run `./setup.sh --apply dark --layout unity-classic --unity-maximized --lim` (or `--full-topbar-preset` on an existing panel).
3. The preset `configs/application-title-bar.cfg`, matching Aurorae circular SVG buttons (`UnityAmbiance`, `-Modern`, `-Neutral`, `-Modern-Neutral`), and **Minimize / Maximize button order** (matching KWin's `ButtonsOnLeft` — `Close, Minimize, Maximize` by default, or custom `XAI` if configured in KWin) are synchronized automatically both on disk and live inside `plasmashell`.
4. Top-panel **Unity Global Menu** labels automatically trim `DBusMenuImporter`'s trailing spaces so active/hovered menu items have symmetric left/right padding matching LIM.

---

## GTK3 AppMenu (Wayland & X11)

- **Wayland:** Pass `--build-gtk-appmenu` to `./setup.sh` to build [appmenu-gtk-module-wayland](https://github.com/guiodic/appmenu-gtk-module-wayland). The session env script (`~/.config/plasma-workspace/env/unity-ambiance.sh`) strips conflicting X11 `appmenu-gtk-module` entries and enables `appmenu-gtk-module-wayland` + `UBUNTU_MENUPROXY=1`.
- **X11 (`XDG_SESSION_TYPE=x11`):** `unity-ambiance.sh` automatically drops `appmenu-gtk-module-wayland` and preserves/enables X11 `appmenu-gtk-module`.
- **GTK4:** No upstream GTK4 DBusMenu module exists (visual GTK4/libadwaita CSS theming works normally).
