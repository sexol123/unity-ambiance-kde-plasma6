# Packaging — Unity Ambiance for KDE Plasma 6

## 1. Cross-distro one-command user install

For end users on **Debian KDE, Kubuntu, PikaOS, Fedora KDE, and Arch Linux KDE**,
the root [`setup.sh`](../setup.sh) script installs dependencies (when
`--install-deps` is passed) and runs the user-local installer:

```bash
# Install runtime + LIM build dependencies and apply Dark + Unity Classic + LIM
./setup.sh --install-deps --apply dark --layout unity-classic --lim

# Print dependency command without installing system packages
./setup.sh --print-deps --lim
```

## 2. Theme Debian package (`unity-ambiance-plasma6_*_all.deb`)

Build the architecture-independent `.deb` containing the colour schemes, Plasma 6
Styles, Global Themes, layout templates, wallpapers, Kvantum themes, and
documentation:

```bash
./packaging/debian/build-deb.sh
# Output: packaging/dist/unity-ambiance-plasma6_1.0.0_all.deb
```

## 3. LIM Window Decoration Debian package (`unity-ambiance-decoration`)

The forked KDecoration3 plugin (`window-decoration/material-decoration`) includes
CPack Debian packaging support:

```bash
./scripts/build-decoration.sh
cmake --build window-decoration/build --target package
```
