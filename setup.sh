#!/usr/bin/env bash
# One-command cross-distro setup wrapper for Unity Ambiance for KDE Plasma 6.
# Optionally installs distro runtime/build dependencies (Debian/Kubuntu/PikaOS,
# Fedora KDE, Arch Linux KDE), installs the project-owned LIM decoration plugin
# into the system Qt6 plugin dir (required on Wayland when kwin_wayland has
# cap_sys_nice / AT_SECURE=1), and delegates user-local install to install.sh.
# SPDX-License-Identifier: MIT
set -euo pipefail

PROJECT_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"

usage() {
  cat <<'EOF'
Usage: ./setup.sh [setup options] [install.sh options...]

Examples:
  ./setup.sh --install-deps --apply dark --lim
  ./setup.sh --apply dark --style classic --unity-workspaces --lim
  ./setup.sh --apply dark --accent blue --lim
  ./setup.sh --apply dark --layout unity-classic --unity-workspaces --lim
  ./setup.sh --apply light --layout ambiance-modern
  ./setup.sh --print-deps --lim
  ./setup.sh --uninstall-system-lim

Setup options:
  --install-deps          Install required/recommended distro packages via sudo
                          (apt-get / dnf / pacman) before running scripts/install.sh.
  --print-deps            Print the dependency install command for this distro and exit.
  --no-system-lim         With --lim, skip installing the two project-owned .so files
                          into the system Qt6 plugin directory (note: kwin_wayland with
                          cap_sys_nice ignores user QT_PLUGIN_PATH).
  --uninstall-system-lim  Remove only the two project-owned Unity Ambiance .so files
                          from the system Qt6 plugin directory and exit.
  --build-gtk-appmenu     Best-effort build/install of guiodic/appmenu-gtk-module-wayland
                          if missing on the host (requires git, meson/ninja, gtk3 dev).
  -h, --help              Show this help (and install.sh options).

All other flags (--apply, --layout, --lim, --unity-maximized, --rebuild-decoration,
--skip-validation, etc.) are passed to scripts/install.sh.
EOF
}

install_deps=0
print_deps=0
no_system_lim=0
uninstall_system_lim=0
build_gtk_appmenu=0
needs_lim=0
rebuild_decoration=0
forward_args=()

for arg in "$@"; do
  case "$arg" in
    --install-deps|--deps) install_deps=1 ;;
    --print-deps) print_deps=1 ;;
    --no-system-lim) no_system_lim=1 ;;
    --uninstall-system-lim) uninstall_system_lim=1 ;;
    --build-gtk-appmenu) build_gtk_appmenu=1 ;;
    --lim)
      needs_lim=1
      forward_args+=("$arg") ;;
    --rebuild-decoration)
      rebuild_decoration=1
      forward_args+=("$arg") ;;
    -h|--help)
      usage
      printf '\n--- scripts/install.sh --help ---\n'
      "$PROJECT_ROOT/scripts/install.sh" --help
      exit 0 ;;
    *) forward_args+=("$arg") ;;
  esac
done

detect_distro_family() {
  local id="" id_like=""
  if [[ -r /etc/os-release ]]; then
    # shellcheck disable=SC1091
    id="$(. /etc/os-release && printf '%s' "${ID:-}" | tr '[:upper:]' '[:lower:]')"
    # shellcheck disable=SC1091
    id_like="$(. /etc/os-release && printf '%s' "${ID_LIKE:-}" | tr '[:upper:]' '[:lower:]')"
  fi
  case " $id $id_like " in
    *" debian "*|*" ubuntu "*|*" pika "*) printf 'debian\n' ;;
    *" fedora "*|*" rhel "*) printf 'fedora\n' ;;
    *" arch "*|*" manjaro "*|*" endeavouros "*|*" cachyos "*) printf 'arch\n' ;;
    *) printf 'unknown\n' ;;
  esac
}

detect_sys_qt_plugin_dir() {
  local dir=""
  if command -v qtpaths6 >/dev/null 2>&1; then
    dir="$(qtpaths6 --plugin-dir 2>/dev/null || true)"
  fi
  if [[ -z "$dir" ]]; then
    local d
    for d in /usr/lib/x86_64-linux-gnu/qt6/plugins /usr/lib64/qt6/plugins /usr/lib/qt6/plugins; do
      if [[ -d "$d" ]]; then
        dir="$d"
        break
      fi
    done
  fi
  printf '%s\n' "$dir"
}

family="$(detect_distro_family)"

print_cmd_for_family() {
  case "$1" in
    debian)
      if [[ "$needs_lim" -eq 1 ]]; then
        cat <<'EOF'
sudo apt-get update && sudo apt-get install -y \
  python3 python3-pil qt6-style-kvantum qt-style-kvantum-themes \
  cmake g++ extra-cmake-modules gettext \
  qt6-base-dev qt6-declarative-dev libkdecorations3-dev \
  libkf6config-dev libkf6configwidgets-dev libkf6coreaddons-dev \
  libkf6guiaddons-dev libkf6i18n-dev libkf6iconthemes-dev \
  libkf6windowsystem-dev libkf6widgetsaddons-dev libkf6kcmutils-dev \
  plasma-wayland-protocols wayland-protocols libwayland-dev && \
sudo apt-get install -y yaru-theme-icon fonts-ubuntu || true
EOF
      else
        cat <<'EOF'
sudo apt-get update && sudo apt-get install -y \
  python3 python3-pil qt6-style-kvantum qt-style-kvantum-themes && \
sudo apt-get install -y yaru-theme-icon fonts-ubuntu || true
EOF
      fi
      ;;
    fedora)
      if [[ "$needs_lim" -eq 1 ]]; then
        cat <<'EOF'
sudo dnf install -y \
  python3 python3-pillow kvantum yaru-icon-theme \
  cmake gcc-c++ extra-cmake-modules gettext \
  qt6-qtbase-devel qt6-qtdeclarative-devel kdecoration-devel \
  kf6-kconfig-devel kf6-kconfigwidgets-devel kf6-kcoreaddons-devel \
  kf6-kguiaddons-devel kf6-ki18n-devel kf6-kiconthemes-devel \
  kf6-kwindowsystem-devel kf6-kwidgetsaddons-devel kf6-kcmutils-devel \
  plasma-wayland-protocols-devel wayland-protocols-devel wayland-devel && \
sudo dnf install -y ubuntu-family-fonts || true
EOF
      else
        cat <<'EOF'
sudo dnf install -y python3 python3-pillow kvantum yaru-icon-theme && \
sudo dnf install -y ubuntu-family-fonts || true
EOF
      fi
      ;;
    arch)
      if [[ "$needs_lim" -eq 1 ]]; then
        cat <<'EOF'
sudo pacman -S --needed \
  python python-pillow kvantum ttf-ubuntu-font-family \
  cmake gcc extra-cmake-modules gettext qt6-base qt6-declarative \
  kdecoration kconfig kconfigwidgets kcoreaddons kguiaddons ki18n \
  kiconthemes kwindowsystem kwidgetsaddons kcmutils \
  plasma-wayland-protocols wayland-protocols wayland
EOF
      else
        cat <<'EOF'
sudo pacman -S --needed python python-pillow kvantum ttf-ubuntu-font-family
EOF
      fi
      ;;
    *)
      printf '# Unknown distro family. Install: Python 3, Pillow, Kvantum (Qt6), Yaru icons, Ubuntu font%s\n' \
        "$([[ "$needs_lim" -eq 1 ]] && printf ', and CMake/Qt6/KF6/KDecoration3 dev packages' || true)"
      ;;
  esac
}

if [[ "$print_deps" -eq 1 ]]; then
  print_cmd_for_family "$family"
  exit 0
fi

if [[ "$uninstall_system_lim" -eq 1 ]]; then
  sys_qt_plugins="$(detect_sys_qt_plugin_dir)"
  [[ -n "$sys_qt_plugins" ]] || { printf 'ERROR: Could not locate system Qt6 plugin directory.\n' >&2; exit 1; }
  printf '==> Removing project-owned Unity Ambiance decoration plugins from %s\n' "$sys_qt_plugins" >&2
  sudo rm -f -- \
    "$sys_qt_plugins/org.kde.kdecoration3/org.ambiance.unity.decoration.so" \
    "$sys_qt_plugins/org.kde.kdecoration3/org.ambiance.unity.flat.decoration.so" \
    "$sys_qt_plugins/org.kde.kdecoration3.kcm/unityambiancedecoration_kcm.so"
  printf '==> Done. System Material decoration was left untouched.\n' >&2
  exit 0
fi

if [[ "$install_deps" -eq 1 ]]; then
  case "$family" in
    debian)
      pkgs=(python3 python3-pil qt6-style-kvantum qt-style-kvantum-themes)
      if [[ "$needs_lim" -eq 1 ]]; then
        pkgs+=(
          cmake g++ extra-cmake-modules gettext
          qt6-base-dev qt6-declarative-dev libkdecorations3-dev
          libkf6config-dev libkf6configwidgets-dev libkf6coreaddons-dev
          libkf6guiaddons-dev libkf6i18n-dev libkf6iconthemes-dev
          libkf6windowsystem-dev libkf6widgetsaddons-dev libkf6kcmutils-dev
          plasma-wayland-protocols wayland-protocols libwayland-dev
        )
      fi
      sudo apt-get update
      sudo apt-get install -y "${pkgs[@]}"
      # Optional visual packages (fonts-ubuntu may live in non-free on stock Debian).
      sudo apt-get install -y yaru-theme-icon fonts-ubuntu 2>/dev/null || true
      ;;
    fedora)
      pkgs=(python3 python3-pillow kvantum yaru-icon-theme)
      if [[ "$needs_lim" -eq 1 ]]; then
        pkgs+=(
          cmake gcc-c++ extra-cmake-modules gettext
          qt6-qtbase-devel qt6-qtdeclarative-devel kdecoration-devel
          kf6-kconfig-devel kf6-kconfigwidgets-devel kf6-kcoreaddons-devel
          kf6-kguiaddons-devel kf6-ki18n-devel kf6-kiconthemes-devel
          kf6-kwindowsystem-devel kf6-kwidgetsaddons-devel kf6-kcmutils-devel
          plasma-wayland-protocols-devel wayland-protocols-devel wayland-devel
        )
      fi
      sudo dnf install -y "${pkgs[@]}"
      sudo dnf install -y ubuntu-family-fonts 2>/dev/null || true
      ;;
    arch)
      pkgs=(python python-pillow kvantum ttf-ubuntu-font-family)
      if [[ "$needs_lim" -eq 1 ]]; then
        pkgs+=(
          cmake gcc extra-cmake-modules gettext qt6-base qt6-declarative
          kdecoration kconfig kconfigwidgets kcoreaddons kguiaddons ki18n
          kiconthemes kwindowsystem kwidgetsaddons kcmutils
          plasma-wayland-protocols wayland-protocols wayland
        )
      fi
      sudo pacman -S --needed --noconfirm "${pkgs[@]}"
      sudo pacman -S --needed --noconfirm yaru-icon-theme 2>/dev/null || true
      ;;
    *)
      printf 'ERROR: Unsupported distribution for --install-deps. Run --print-deps to see required packages.\n' >&2
      exit 1
      ;;
  esac
fi

maybe_build_gtk_appmenu() {
  if find /usr/lib /usr/lib64 /usr/local/lib /usr/local/lib64 -name 'libappmenu-gtk-module-wayland.so' -print -quit 2>/dev/null | grep -q .; then
    return 0
  fi
  if ! command -v git >/dev/null 2>&1 || ! command -v meson >/dev/null 2>&1 || ! command -v ninja >/dev/null 2>&1; then
    printf 'WARNING: Skipping appmenu-gtk-module-wayland build (git/meson/ninja required).\n' >&2
    return 0
  fi
  local tmp_src
  tmp_src="$(mktemp -d "${TMPDIR:-/tmp}/unity-ambiance-gtk-appmenu.XXXXXX")"
  if git clone --depth 1 https://github.com/guiodic/appmenu-gtk-module-wayland.git "$tmp_src/src" >/dev/null 2>&1 \
     && meson setup "$tmp_src/build" "$tmp_src/src" --prefix=/usr/local >/dev/null 2>&1 \
     && ninja -C "$tmp_src/build" >/dev/null 2>&1; then
    sudo ninja -C "$tmp_src/build" install || printf 'WARNING: Failed to install appmenu-gtk-module-wayland.\n' >&2
  else
    printf 'WARNING: Could not build optional appmenu-gtk-module-wayland (continuing without GTK3 Wayland AppMenu).\n' >&2
  fi
  rm -rf -- "$tmp_src"
}

if [[ "$build_gtk_appmenu" -eq 1 ]] || { [[ "$install_deps" -eq 1 && "$needs_lim" -eq 1 ]]; }; then
  maybe_build_gtk_appmenu
fi

if [[ "$needs_lim" -eq 1 && "$no_system_lim" -eq 0 ]]; then
  stage_dir="${UNITY_AMBIANCE_DECORATION_STAGE:-$PROJECT_ROOT/window-decoration/stage}"
  plugin_so="$stage_dir/lib/plugins/org.kde.kdecoration3/org.ambiance.unity.decoration.so"
  kcm_so="$stage_dir/lib/plugins/org.kde.kdecoration3.kcm/unityambiancedecoration_kcm.so"
  if [[ "$rebuild_decoration" -eq 1 || ! -f "$plugin_so" || ! -f "$kcm_so" ]]; then
    "$PROJECT_ROOT/scripts/build-decoration.sh" --stage "$stage_dir" --skip-tests
    # Avoid rebuilding a second time inside install.sh.
    filtered_args=()
    for a in "${forward_args[@]}"; do
      [[ "$a" == "--rebuild-decoration" ]] && continue
      filtered_args+=("$a")
    done
    forward_args=("${filtered_args[@]}" "--no-build-decoration")
  fi
  sys_qt_plugins="$(detect_sys_qt_plugin_dir)"
  if [[ -n "$sys_qt_plugins" ]]; then
    printf '==> Installing project-owned Unity Ambiance decoration into %s (required for Wayland kwin_wayland cap_sys_nice)\n' "$sys_qt_plugins" >&2
    sudo install -Dm644 "$plugin_so" "$sys_qt_plugins/org.kde.kdecoration3/org.ambiance.unity.decoration.so"
    flat_so="$stage_dir/lib/plugins/org.kde.kdecoration3/org.ambiance.unity.flat.decoration.so"
    if [[ -f "$flat_so" ]]; then
      sudo install -Dm644 "$flat_so" "$sys_qt_plugins/org.kde.kdecoration3/org.ambiance.unity.flat.decoration.so"
    fi
    sudo install -Dm644 "$kcm_so" "$sys_qt_plugins/org.kde.kdecoration3.kcm/unityambiancedecoration_kcm.so"
  else
    printf 'WARNING: Could not detect system Qt6 plugin directory; falling back to user-local plugin path only.\n' >&2
  fi
fi

exec "$PROJECT_ROOT/scripts/install.sh" "${forward_args[@]}"
