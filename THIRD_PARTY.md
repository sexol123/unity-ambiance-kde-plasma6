# Third-Party Credits, Attribution & Licenses

**Unity Ambiance for KDE Plasma 6** builds upon and integrates with several
outstanding open-source projects. Original code, design tokens, procedural SVGs,
Plasma Styles, Global Themes, wallpapers, splash artwork, plasmoids, and the
Visual Configurator in this repository are licensed under the **MIT License**
(see [`LICENSE`](LICENSE)).

All bundled/forked third-party works retain their original authors, copyright
notices, and licenses as documented below.

---

## 1. Forked & Adapted Components Included in This Repository

### 1.1 Window Decoration & LIM (`window-decoration/material-decoration/`)
- **Upstream project:** [guiodic/material-decoration](https://github.com/guiodic/material-decoration) (forked from commit `4670e7a`)
- **License:** **GPL-2.0-or-later** (see [`window-decoration/material-decoration/LICENSE`](window-decoration/material-decoration/LICENSE))
- **Authors & Contributors:**
  - **Guido Iodice (`guiodic`)** — Plasma 6 / Wayland maintenance, menu search, tiling popup, window position restoration, KCM & modern improvements
  - **Vlad Zahorodnii (`zzag`)** — Original `material-decoration` design and implementation
  - **Chris Holland (`Zren`)** — Locally Integrated Menu (LIM) implementation ([Zren/material-decoration](https://github.com/Zren/material-decoration))
  - **nicman23** — Qt6 / Plasma 6 port
  - **Additional upstream copyright holders (per source headers):** Zain Ahmad, Kai Uwe Broulik, Chinmoy Ranjan Pradhan, Hugo Pereira Da Costa, Martin Gräßlin, and KDE Developers
- **Project modifications:** Project-owned plugin IDs (`org.ambiance.unity.decoration`, `org.ambiance.unity.neutral.decoration`), isolated config (`kdecoration_unityambiancerc`), Unity Ambiance Classic Matte & Modern Flat circular buttons, Neutral variant, top-panel drag clamp, and decoupled `src/globalmenu` Qt6 QML plugin.

### 1.2 `libdbusmenu-qt` (`window-decoration/material-decoration/src/libdbusmenuqt/`)
- **Upstream project:** `libdbusmenu-qt` (Canonical / KDE)
- **Copyright:** 2009–2010 **Canonical Ltd.** (Contributor: **Aurélien Gâteau**)
- **License:** **LGPL-2.0-or-later**
- **Usage:** Provides DBusMenu protocol importing for both the KDecoration3 LIM decoration and the standalone `Unity Global Menu` Qt6 QML plugin (`libunityglobalmenuplugin.so`).

### 1.3 Kvantum Themes (`kvantum/UnityAmbiance/`, `kvantum/UnityAmbiance-Dark/`)
- **Upstream project:** [tsujan/Kvantum](https://github.com/tsujan/Kvantum) (`KvAmbiance` theme)
- **Author & Copyright:** 2014–2026 **Pedram Pourang (Tsu Jan)** `<tsujan2000@gmail.com>`
- **License:** **GPL-3.0-or-later** (see [`kvantum/NOTICE.md`](kvantum/NOTICE.md))
- **Project modifications:** Project naming, shared Unity Ambiance Light/Dark/ClassicLight/Cream colour tokens, paired `UnityAmbianceDark` variant for seamless `kvantum` / `kvantum-dark` switching, and contrast refinements.

### 1.4 LocalSend KDE Purpose Integration (`integrations/localsend-purpose-kde/`)
- **Upstream project:** [sexol123/localsend-purpose-kde](https://github.com/sexol123/localsend-purpose-kde)
- **Copyright:** 2026 **Serhii Malieiev**
- **License:** **GPL-2.0-or-later** (see [`integrations/localsend-purpose-kde/LICENSE`](integrations/localsend-purpose-kde/LICENSE))
- **Role in Unity Ambiance:** Optional KF6 Purpose plugin (`Share -> Send with LocalSend`) built and managed opt-in via `./setup.sh --localsend-purpose` or **Apps & Integrations** in the Visual Configurator.

---

## 2. Optional External Projects Integrated or Referenced (Not Bundled)

These external projects are **not** bundled in this repository; they are
optionally installed, built from upstream, or configured by `setup.sh` /
`apply-layout.sh` when requested by the user:

| Project | Author(s) | Upstream | License | Role in Unity Ambiance |
|---|---|---|---|---|
| **appmenu-gtk-module-wayland** | **Guido Iodice (`guiodic`)** (based on `vala-panel-appmenu` / `appmenu-gtk-module` by **Konstantin Pugin (`rilian-la-te`)** & **Canonical Ltd.**) | https://github.com/guiodic/appmenu-gtk-module-wayland | LGPL-3.0-or-later | Optional GTK3 Wayland Global Menu / LIM module (`./setup.sh --build-gtk-appmenu`) |
| **Application Title Bar** (`com.github.antroids.application-title-bar`) | **antroids** | https://store.kde.org/p/2135509 | GPL-3.0 | Optional top-panel maximized window controls & title applet (paired with `configs/application-title-bar.cfg` and `aurorae/`) |
| **Window Buttons Applet** (`org.kde.windowbuttons`) | **Michail Vourlakos (`psifidotos`)** / Plasma 6 community forks | https://store.kde.org/p/2151931 | GPL-2.0-or-later | Alternative optional top-panel window buttons applet detected by `apply-layout.sh` |
| **Yaru Icon & Cursor Theme** | **Ubuntu Yaru Community / Canonical Ltd.** | https://github.com/ubuntu/yaru | CC-BY-SA-4.0 / LGPL-3.0 | Optional system icon/cursor parent referenced via `Inherits=` in `icons/UnityAmbiance*` |
| **Humanity Icon Theme** | **Canonical Ltd. / Ubuntu Artwork Team** (Git mirror by `kuanyui`) | https://github.com/kuanyui/humanity-icon-theme | GPL-2.0 | Optional Ubuntu Humanity / Humanity-Dark fallback icon themes downloaded user-locally by `./setup.sh --install-humanity-icons` when distro repositories lack `humanity-icon-theme` |
| **Ubuntu Font Family** | **Dalton Maag / Canonical Ltd.** | https://design.ubuntu.com/font | Ubuntu Font Licence 1.0 | Optional UI font selected when installed on the host |

---

## 3. Structural Contracts & Visual Inspiration

- **KDE Plasma 6 & Breeze Desktop Theme** (**KDE Visual Design Group & KDE Developers**, LGPL-2.1+ / GPL-2.0+): The Breeze Plasma 6 theme was inspected strictly as a structural contract reference (SVGZ filenames, semantic element IDs, and view boxes recorded in `scripts/plasma-contract.json`). No Breeze SVG artwork is copied into `plasma/`.
- **Ubuntu Unity 7 & Ambiance Theme** (**Canonical Ltd. & Ubuntu Design Team**): Visual and ergonomic inspiration for the Ambiance Light/Dark palette, dark graphite top bar, left launcher dock, Locally Integrated Menus, and global menu workflow.
