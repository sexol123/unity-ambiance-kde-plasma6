# Packaging — Unity Ambiance for KDE Plasma 6

## 1. Cross-distro one-command user install & Visual Configurator

For end users on **Debian KDE, Ubuntu/Kubuntu, KDE neon, PikaOS, Fedora KDE,
Arch Linux/EndeavourOS/CachyOS/Manjaro KDE, openSUSE Tumbleweed/Slowroll/Leap**,
and **atomic/immutable OSes (Kinoite, Bazzite, SteamOS)**, launch either the
Visual Configurator GUI (`./unity-ambiance-configurator` / `./setup.sh --gui`)
or the root [`setup.sh`](../setup.sh) CLI script:

```bash
# Visual Configurator GUI (20 presets, 10 European locales, live preview)
./unity-ambiance-configurator

# Install runtime + LIM build dependencies and apply Dark + Unity Classic + LIM
./setup.sh --install-deps --apply dark --layout unity-classic --unity-maximized --unity-workspaces --lim

# Print dependency command without installing system packages
./setup.sh --print-deps --lim
```

## 2. Theme Debian package (`unity-ambiance-plasma6_*_all.deb`)

Build the architecture-independent `.deb` containing the colour schemes, Plasma 6
Styles, Global Themes, layout templates, wallpapers, Kvantum themes, and
documentation:

```bash
./packaging/debian/build-deb.sh
# Output: packaging/dist/unity-ambiance-plasma6_1.5.4_all.deb
```

## 3. LIM Window Decoration & Unity Global Menu package (`unity-ambiance-decoration`)

The forked KDecoration3 + Unity Global Menu CMake project
(`window-decoration/material-decoration`) includes CPack Debian packaging
support and a standalone `--globalmenu-only` mode for Plasma 6.0–6.2:

```bash
./scripts/build-decoration.sh
cmake --build window-decoration/build --target package

# Standalone Unity Global Menu QML plugin only (Plasma 6.0+, ECM + Qt6 only)
./scripts/build-decoration.sh --globalmenu-only
```

## 4. Flatpak package (`UnityAmbianceConfigurator-*.flatpak`) & GitHub Actions CI

The Visual Configurator and full runtime bundle can also be packaged and
distributed as a Flatpak (`io.github.sexol123.UnityAmbianceConfigurator`) using
[packaging/flatpak/io.github.sexol123.UnityAmbianceConfigurator.yml](flatpak/io.github.sexol123.UnityAmbianceConfigurator.yml):

```bash
# Build local OSTree repo and single-file .flatpak bundle (requires org.kde.Sdk 6.10)
flatpak-builder --force-clean --user --repo=flatpak-repo build-dir \
  packaging/flatpak/io.github.sexol123.UnityAmbianceConfigurator.yml
flatpak build-bundle flatpak-repo UnityAmbianceConfigurator.flatpak \
  io.github.sexol123.UnityAmbianceConfigurator \
  --runtime-repo=https://flathub.org/repo/flathub.flatpakrepo
```

Automated builds & distribution live in
[`.github/workflows/flatpak.yml`](../.github/workflows/flatpak.yml):
- Every push to `main`/`dev`/`feat/*` and pull request validates metadata, builds
  the `.flatpak` bundle + OSTree repo + `.deb`, smoke-tests the installed Flatpak
  container, and uploads workflow artifacts.
- Pushing a version tag (`v*`) or triggering `workflow_dispatch` (`create_release=true`)
  publishes a GitHub Release with `UnityAmbianceConfigurator-<version>-x86_64.flatpak`,
  `unity-ambiance-plasma6_<version>_all.deb`, `.flatpakrepo`, and `SHA256SUMS.txt`.
- Setting repository variable `ENABLE_FLATPAK_PAGES=true` also deploys the
  OSTree repository to GitHub Pages.
