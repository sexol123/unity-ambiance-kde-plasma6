# Appearance & Customization

Every visual option can be set via `./unity-ambiance-configurator` (with live preview) or CLI flags (`./setup.sh --configure ...`).

---

## 1. Colour Variants & Plasma 6 Style Editions

- **4 Coordinated Variants (`--apply dark|light|light-classic|cream`):**
  - **Dark (`UnityAmbiance-Dark`):** warm graphite & aubergine surfaces, dark menus, light typography, Ubuntu orange accents.
  - **Light (`UnityAmbiance`):** warm light windows (`#F2F1F0`), authentic dark graphite headers & top bar (`#3C3B37`), and clean **light** context/dropdown menus.
  - **Light Classic (`UnityAmbiance-ClassicLight`):** authentic Ubuntu 16.04 hybrid — warm light windows paired with dark headers and **dark** context/dropdown menus.
  - **Pure Light Cream (`UnityAmbiance-Cream`):** Radiance-inspired all-light warm cream titlebars (`#EFECE4`), light windows (`#F7F4EE`), crisp dark glyphs, and matching light menus across KWin, Kvantum, and GTK.
- **Plasma 6 Style Editions (`--style flat|classic|legacy`):**
  - `flat` *(default)* — `UnityAmbiance6[-Dark]`: clean flat Unity 7.4+ panels, smooth 3-stop gradient shadows, micro-pip grouped task expanders.
  - `classic` — `UnityAmbiance6-Classic[-Dark]`: native 52×52 3D backlit glossy Launcher tiles (`hint-stretch-borders` + `userSpaceOnUse` gradients), inward white active triangle indicators, smoky aubergine glass panels.
  - `legacy` — selects a pre-existing user `UnityAmbiance` Plasma Style unmodified.

---

## 2. Window Decorations & Button Styles

Installing with `--lim` (Plasma 6.3+) provides **two distinct KDecoration3 plugins** (zero duplication):
1. **Unity Ambiance (`org.ambiance.unity.decoration`):** accented Close button following KDE AccentColor / Ubuntu Orange, plus top-panel drag clamp so windows cannot slide permanently underneath the top bar.
2. **Unity Ambiance Neutral (`org.ambiance.unity.neutral.decoration`):** accent-free monochrome graphite Close button (`--no-button-accent`).

Both support switching button shape in KCM or CLI (`--button-style modern|unity7`):
- `modern`: crisp flat Ubuntu Yaru circular controls.
- `unity7`: classic matte bevelled Unity 7 circular controls.

Matching **Aurorae** top-panel themes (`UnityAmbiance`, `-Modern`, `-Neutral`, `-Modern-Neutral`) are installed automatically for `Application Title Bar` and Plasma 6.0–6.2 fallback.

---

## 3. Dynamic Accent Colours (`--accent`)

```bash
./setup.sh --configure --accent aubergine
./setup.sh --configure --accent "#1E78D6"
./setup.sh --configure --accent default   # restore Ubuntu Orange (#E95420 / #DD4814)
```

Supported presets: `default` / `orange`, `aubergine`, `purple`, `blue`, `teal`, `green`, `red`, `amber`, `pink`, or any `#RRGGBB`. Automatically updates KDE `AccentColor`, Kvantum, GTK3/GTK4 CSS, `FollowsColorScheme` icons, Plasma SVGs, and KWin Close button.

---

## 4. Context Menu Density (`--menu-density`) & UI Font Policy (`--font-mode`)

Control both vertical padding of context/dropdown menus (across Kvantum `[MenuItem]` and GTK3/GTK4) and whether Unity Ambiance modifies your system fonts:

```bash
# Comfortable Breeze-like menu spacing (5 px padding — default)
./setup.sh --configure --menu-density comfortable

# Classic compact Ubuntu Unity 7 / KvAmbiance menu spacing (2 px padding)
./setup.sh --configure --menu-density compact

# Spacious / HiDPI menu spacing (8 px padding)
./setup.sh --configure --menu-density spacious

# Keep your existing KDE & GTK fonts completely untouched
./setup.sh --configure --font-mode keep   # (alias: --keep-fonts)

# Switch explicitly between Ubuntu 10 pt and Noto Sans 10 pt
./setup.sh --configure --font-mode ubuntu
./setup.sh --configure --font-mode noto
```

Restart open Qt/GTK apps (e.g. Dolphin) if needed — `apply-theme.sh` also broadcasts KDE's D-Bus `KGlobalSettings::StyleChanged` signal so running Qt6 apps reload updated Kvantum SVGs/margins automatically. Kvantum context menus hide empty unchecked checkbox/radio outlines (`opacity:0`) for a clean modern look matching Breeze/KvYaru.

---

## 5. Unity 2×2 Workspace Switcher (Expo)

Enable the classic 2×2 virtual desktop grid (`--unity-workspaces`) and right-click the **Unity Workspace Switcher** (`org.ambiance.unity.workspaceswitcher`) dock tile → **Configure** to customize:
- Tile style, size, opacity, gloss highlight, and border
- Workspace numbers & live window preview mode
- Mouse-wheel workspace switching & wrap-around
- Middle-click action, hover tooltip & window count, press animation

---

## 6. GTK3, GTK4 / libadwaita & Flatpak

- Dedicated, parser-clean `gtk-3.0.css`, `gtk-4.0.css`, and `neutral-buttons.css` across all 4 variants are applied automatically during `--apply` (opt-out: `--no-gtk`), with transparent GTK4 `popover.background` and compact libadwaita context menus.
- Pure filled monochrome `window-{close,minimize,maximize,restore}-symbolic.svg`, chevron, and search symbolic glyphs ensure crisp icons in GTK3, GTK4/libadwaita, and Firefox with zero solid-square recoloring artifacts.
- **Flatpak GTK apps:**
  ```bash
  ./setup.sh --flatpak-gtk     # grant read-only access to ~/.config/gtk-{3.0,4.0}
  ./setup.sh --unflatpak-gtk   # revert anytime
  ```
