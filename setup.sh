#!/usr/bin/env bash
# Universal cross-distro setup, configuration, diagnostics, and safe uninstaller
# for Unity Ambiance for KDE Plasma 6.
#
# Supports:
#   - Debian / Ubuntu / Kubuntu / KDE neon / PikaOS / Pop!_OS (apt-get)
#   - Fedora KDE / RHEL-derivatives (dnf)
#   - Arch Linux / EndeavourOS / CachyOS / Manjaro (pacman)
#   - openSUSE Tumbleweed / Slowroll / Leap (zypper)
#   - Detects immutable/atomic systems (ostree / Kinoite / Bazzite / SteamOS)
#
# SPDX-License-Identifier: MIT
set -euo pipefail

_setup_src="${BASH_SOURCE[0]}"
while [[ -L "$_setup_src" ]]; do
  _setup_dir="$(cd -- "$(dirname -- "$_setup_src")" && pwd)"
  _setup_src="$(readlink -- "$_setup_src")"
  [[ "$_setup_src" != /* ]] && _setup_src="$_setup_dir/$_setup_src"
done
PROJECT_ROOT="$(cd -- "$(dirname -- "$_setup_src")" && pwd)"
unset _setup_src _setup_dir

usage() {
  cat <<'EOF'
Usage: ./setup.sh [command / setup options] [install.sh options...]

Running ./setup.sh with no arguments in an interactive terminal launches the
guided setup & configuration wizard. In scripts/CI, pass explicit flags.

Main workflows:
  ./setup.sh --gui                             Launch visual GUI configurator
  ./setup.sh --interactive                     Launch guided interactive wizard
  ./setup.sh --install-deps --apply dark --layout unity-classic --unity-maximized --unity-workspaces --lim
  ./setup.sh --apply dark --menu-mode unity-lim --lim
  ./setup.sh --apply dark --menu-mode both --lim-visibility hover --hide-lim-maximized --lim
  ./setup.sh --apply dark --no-button-accent --lim
  ./setup.sh --configure --apply dark --menu-mode global --accent blue
  ./setup.sh --check-update                    Check installed vs repo & GitHub version
  ./setup.sh --upgrade [--pull]                Smart upgrade preserving your current settings
  ./setup.sh --doctor                          Diagnose environment, plugins, GTK & menus
  ./setup.sh --uninstall [--dry-run]           Safe complete uninstall (user + system LIM)
  ./setup.sh --restore [--list | BACKUP_DIR]   Restore a timestamped backup

Setup options:
  --gui                   Launch the visual Unity Ambiance Configurator app.
  --interactive, -i       Run the interactive install / configure / uninstall wizard.
  --version               Show repository and installed Unity Ambiance versions and exit.
  --check-update          Compare installed version, local repo, C++/Plasma ABI, and
                          latest GitHub release/commit (aliases: --check-updates).
  --upgrade               Smart upgrade: preserves active theme/menu/LIM settings, runs
                          automatic migrations, clears stale Plasma caches, and rebuilds
                          C++ plugins automatically when C++ sources or Plasma/Qt changed.
  --pull                  With --upgrade, run 'git pull --ff-only' first (clean tree only).
  --install-deps, --deps  Install required/recommended distro packages via sudo
                          (apt-get / dnf / pacman / zypper) before installing.
  --print-deps            Print the dependency install command for this distro and exit.
  --configure             Reconfigure an existing installation (theme, accent, buttons,
                          menu mode, LIM visibility, GTK) without reinstalling packages.
  --doctor                Run compatibility & runtime configuration diagnostics and exit.
  --uninstall             Safely uninstall all user-local files/configs AND remove
                          project-owned system Qt6 LIM .so files if present.
  --uninstall-system-lim  Remove only the project-owned Unity Ambiance .so files
                          from the system Qt6 plugin directory and exit.
  --restore [ARG]         Run scripts/restore.sh (--list or a backup directory).
  --no-system-lim         With --lim, skip installing .so files into the system Qt6
                          plugin directory (note: kwin_wayland with cap_sys_nice
                          ignores user QT_PLUGIN_PATH).
  --build-gtk-appmenu     Best-effort build/install of guiodic/appmenu-gtk-module-wayland
                          if missing on the host (requires git, meson, ninja, gtk3 dev).
  --install-yaru-icons
                          Install Yaru & Yaru-dark icon/cursor themes if missing
                          (via distro package or ubuntu/yaru GitHub into ~/.local/share/icons;
                          alias: --yaru-icons). Automatically invoked by --install-deps
                          when Yaru is absent from distro repositories (e.g. Arch).
  --install-humanity-icons
                          Install optional humanity-icon-theme package via distro package
                          manager (silences Yaru's 'Icon theme "Humanity" not found' log;
                          alias: --humanity-icons). Can be run standalone or with install.
  --flatpak-gtk           Grant user-local Flatpak apps read-only access to
                          xdg-config/gtk-3.0 and xdg-config/gtk-4.0 so Flatpak GTK
                          apps adopt Unity Ambiance styling.
  --unflatpak-gtk         Revert the user-local Flatpak GTK config override.
  --tray-icons[=MODE]     Enable optional system tray icon normalisation tweak:
                          padding (default: preserves original icons & colours,
                          enforces uniform inner optical margins across 16-32 px
                          tray icons without touching dock icons) or monochrome
                          (symbolic monochrome SVGs; alias: --monochrome-tray).
  --tray-padding PX       Optical margin in px on 22x22 tray slot (0-5, default 3; 0 = no padding).
  --no-tray-icons         Revert the optional tray icon tweak
                          (alias: --revert-tray-icons).
  --localsend-purpose[=SCOPE]
                          Build and enable optional LocalSend KDE Purpose plugin
                          (Share -> Send with LocalSend in Dolphin; opt-in only).
                          SCOPE: user (default, zero root via QT_PLUGIN_PATH) or
                          system (/usr/lib/.../qt6/plugins/kf6/purpose).
  --localsend-wrapper     With --localsend-purpose, create ~/.local/bin/localsend_app
                          wrapper if missing (never overwrites existing wrapper).
  --no-localsend-purpose  Disable and remove Unity-managed LocalSend Purpose plugin
                          (alias: --revert-localsend-purpose).
  --dry-run               Preview changes when paired with --uninstall or --restore.
  --yes, -y               Non-interactive mode (accept defaults without prompting).
  -h, --help              Show this help (and scripts/install.sh options).

All theme/layout/menu/LIM/browser flags (--apply light|dark|cream, --theme-base ambiance|breeze,
--style, --button-style auto|modern|unity7|breeze, --button-position auto|left|right,
--no-button-accent, --button-accent, --accent, --menu-mode, --global-menu-visibility,
--lim-visibility, --hide-lim-maximized, --lim-hamburger, --no-lim-hamburger,
--lim-overflow-hover, --no-lim-overflow-hover, --layout, --dock-size, --lim, --unity-maximized, --unity-workspaces,
--full-topbar-preset, --menu-density, --toolbar-arrows, --font-mode, --keep-fonts, --font-size,
--font-weight, --launch-animation, --firefox-mode, --chromium-mode, --no-gtk,
--rebuild-decoration, --skip-validation)
are passed through to scripts/install.sh (or scripts/apply-theme.sh with --configure).
EOF
}

say()  { printf '==> %s\n' "$*" >&2; }
info() { printf '    %s\n' "$*" >&2; }
warn() { printf 'WARNING: %s\n' "$*" >&2; }
die()  { printf 'ERROR: %s\n' "$*" >&2; exit 1; }

detect_distro_family() {
  local id="" id_like=""
  if [[ -r /etc/os-release ]]; then
    # shellcheck disable=SC1091
    id="$(. /etc/os-release && printf '%s' "${ID:-}" | tr '[:upper:]' '[:lower:]')"
    # shellcheck disable=SC1091
    id_like="$(. /etc/os-release && printf '%s' "${ID_LIKE:-}" | tr '[:upper:]' '[:lower:]')"
  fi
  case " $id $id_like " in
    *" debian "*|*" ubuntu "*|*" pika "*|*" neon "*|*" pop "*|*" linuxmint "*|*" tuxedo "*) printf 'debian\n' ;;
    *" fedora "*|*" rhel "*|*" nobara "*|*" ultramarine "*) printf 'fedora\n' ;;
    *" arch "*|*" manjaro "*|*" endeavouros "*|*" cachyos "*|*" garuda "*) printf 'arch\n' ;;
    *" opensuse "*|*" suse "*|*" opensuse-tumbleweed "*|*" opensuse-leap "*|*" opensuse-slowroll "*) printf 'opensuse\n' ;;
    *) printf 'unknown\n' ;;
  esac
}

is_atomic_os() {
  [[ -e /run/ostree-booted ]] && return 0
  if [[ -r /etc/os-release ]] && grep -qiE '^(ID|VARIANT_ID)=(kinoite|bazzite|steamos|silverblue|aurora)' /etc/os-release 2>/dev/null; then
    return 0
  fi
  return 1
}

detect_sys_qt_plugin_dir() {
  local dir=""
  if command -v qtpaths6 >/dev/null 2>&1; then
    dir="$(qtpaths6 --plugin-dir 2>/dev/null || true)"
  fi
  if [[ -z "$dir" ]]; then
    local d
    for d in /usr/lib/x86_64-linux-gnu/qt6/plugins /usr/lib/aarch64-linux-gnu/qt6/plugins /usr/lib64/qt6/plugins /usr/lib/qt6/plugins; do
      if [[ -d "$d" ]]; then
        dir="$d"
        break
      fi
    done
  fi
  printf '%s\n' "$dir"
}

detect_sys_qt_qml_dir() {
  local dir=""
  if command -v qmake6 >/dev/null 2>&1; then
    dir="$(qmake6 -query QT_INSTALL_QML 2>/dev/null || true)"
  fi
  if [[ -z "$dir" ]]; then
    local d
    for d in /usr/lib/x86_64-linux-gnu/qt6/qml /usr/lib/aarch64-linux-gnu/qt6/qml /usr/lib64/qt6/qml /usr/lib/qt6/qml; do
      if [[ -d "$d" ]]; then
        dir="$d"
        break
      fi
    done
  fi
  printf '%s\n' "$dir"
}

check_not_root() {
  if [[ "$(id -u)" -eq 0 ]]; then
    die "Do not run ./setup.sh as root (via sudo ./setup.sh). Run as your normal user — setup.sh will prompt for sudo only when installing distro packages or system Qt6 plugins."
  fi
}

run_sudo() {
  if [[ ! -t 0 && -n "${SUDO_ASKPASS:-}" ]]; then
    sudo -A "$@"
  else
    sudo "$@"
  fi
}

print_cmd_for_family() {
  local fam="$1" with_lim="$2" with_gtk_appmenu="$3" with_humanity="${4:-0}"
  case "$fam" in
    debian)
      if [[ "$with_lim" -eq 1 ]]; then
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
        if [[ "$with_gtk_appmenu" -eq 1 ]]; then
          printf 'sudo apt-get install -y git meson ninja-build pkg-config libgtk-3-dev libdbusmenu-gtk3-dev\n'
        fi
      else
        cat <<'EOF'
sudo apt-get update && sudo apt-get install -y \
  python3 python3-pil qt6-style-kvantum qt-style-kvantum-themes && \
sudo apt-get install -y yaru-theme-icon fonts-ubuntu || true
EOF
      fi
      ;;
    fedora)
      if [[ "$with_lim" -eq 1 ]]; then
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
        if [[ "$with_gtk_appmenu" -eq 1 ]]; then
          printf 'sudo dnf install -y git meson ninja-build pkgconf-pkg-config gtk3-devel libdbusmenu-gtk3-devel\n'
        fi
      else
        cat <<'EOF'
sudo dnf install -y python3 python3-pillow kvantum yaru-icon-theme && \
sudo dnf install -y ubuntu-family-fonts || true
EOF
      fi
      ;;
    arch)
      if [[ "$with_lim" -eq 1 ]]; then
        cat <<'EOF'
sudo pacman -S --needed \
  python python-pillow kvantum ttf-ubuntu-font-family \
  cmake gcc extra-cmake-modules gettext qt6-base qt6-declarative \
  kdecoration kconfig kconfigwidgets kcoreaddons kguiaddons ki18n \
  kiconthemes kwindowsystem kwidgetsaddons kcmutils \
  plasma-wayland-protocols wayland-protocols wayland
EOF
        if [[ "$with_gtk_appmenu" -eq 1 ]]; then
          printf 'sudo pacman -S --needed git meson ninja pkgconf gtk3 libdbusmenu-gtk3\n'
        fi
      else
        cat <<'EOF'
sudo pacman -S --needed python python-pillow kvantum ttf-ubuntu-font-family
EOF
      fi
      ;;
    opensuse)
      if [[ "$with_lim" -eq 1 ]]; then
        cat <<'EOF'
sudo zypper --non-interactive install \
  python3 python3-Pillow kvantum-manager kvantum-qt6 \
  cmake gcc-c++ extra-cmake-modules gettext-tools \
  qt6-base-devel qt6-declarative-devel kdecoration6-devel \
  kf6-kconfig-devel kf6-kconfigwidgets-devel kf6-kcoreaddons-devel \
  kf6-kguiaddons-devel kf6-ki18n-devel kf6-kiconthemes-devel \
  kf6-kwindowsystem-devel kf6-kwidgetsaddons-devel kf6-kcmutils-devel \
  plasma-wayland-protocols-devel wayland-protocols-devel wayland-devel && \
sudo zypper --non-interactive install ubuntu-fonts yaru-icon-theme || true
EOF
        if [[ "$with_gtk_appmenu" -eq 1 ]]; then
          printf 'sudo zypper --non-interactive install git meson ninja pkg-config gtk3-devel libdbusmenu-gtk3-devel\n'
        fi
      else
        cat <<'EOF'
sudo zypper --non-interactive install python3 python3-Pillow kvantum-manager kvantum-qt6 && \
sudo zypper --non-interactive install ubuntu-fonts yaru-icon-theme || true
EOF
      fi
      ;;
    *)
      printf '# Unknown distro family. Install: Python 3, Pillow, Kvantum (Qt6), Yaru icons, Ubuntu font%s\n' \
        "$([[ "$with_lim" -eq 1 ]] && printf ', and CMake/Qt6/KF6/KDecoration3 dev packages' || true)"
      ;;
  esac
  if [[ "$with_humanity" -eq 1 ]]; then
    case "$fam" in
      debian) printf 'sudo apt-get install -y humanity-icon-theme\n' ;;
      fedora) printf 'sudo dnf install -y humanity-icon-theme || true\n' ;;
      arch) printf '# Arch AUR (optional): yay -S humanity-icon-theme\n' ;;
      opensuse) printf 'sudo zypper --non-interactive install humanity-icon-theme || true\n' ;;
      *) printf '# Optional: install humanity-icon-theme from your distribution repositories\n' ;;
    esac
  fi
}

install_yaru_from_github() {
  local icons_root="${XDG_DATA_HOME:-$HOME/.local/share}/icons"
  local repo_url="https://github.com/ubuntu/yaru"
  local tmp_dir="" src_dir="" installed_any=0
  tmp_dir="$(mktemp -d "${TMPDIR:-/tmp}/unity-ambiance-yaru.XXXXXX")"

  say "Downloading Ubuntu Yaru icon & cursor themes from $repo_url"
  if command -v git >/dev/null 2>&1 \
     && git clone --depth 1 --filter=blob:none --sparse "${repo_url}.git" "$tmp_dir/repo" >/dev/null 2>&1 \
     && git -C "$tmp_dir/repo" sparse-checkout set icons/Yaru icons/Yaru-dark icons/src >/dev/null 2>&1; then
    src_dir="$tmp_dir/repo"
  elif command -v curl >/dev/null 2>&1 && command -v tar >/dev/null 2>&1; then
    for _branch in master main; do
      if curl -fsSL "${repo_url}/archive/refs/heads/${_branch}.tar.gz" -o "$tmp_dir/yaru.tar.gz" 2>/dev/null \
         && tar --wildcards -xzf "$tmp_dir/yaru.tar.gz" -C "$tmp_dir" \
              '*/icons/Yaru/*' '*/icons/Yaru-dark/*' '*/icons/src/*' 2>/dev/null; then
        src_dir="$(find "$tmp_dir" -mindepth 1 -maxdepth 1 -type d -name 'yaru-*' | head -n1)"
        [[ -n "$src_dir" ]] && break
      fi
    done
  fi

  if [[ -n "$src_dir" ]]; then
    mkdir -p "$icons_root"
    local gen_idx="$src_dir/icons/src/generate-index-theme.py"
    for theme_name in Yaru Yaru-dark; do
      if [[ -d "$src_dir/icons/$theme_name" ]]; then
        local dst="$icons_root/$theme_name"
        if [[ ! -e "$dst" || -f "$dst/.unity-ambiance-managed" ]]; then
          rm -rf -- "$dst"
          cp -a -- "$src_dir/icons/$theme_name" "$dst"
          if [[ -f "$gen_idx" ]]; then
            local inherits_args=(--inherits Humanity --inherits hicolor)
            [[ "$theme_name" == "Yaru-dark" ]] && inherits_args=(--inherits Yaru --inherits Humanity --inherits hicolor)
            python3 "$gen_idx" "$theme_name" \
              "${inherits_args[@]}" \
              --exclude-directory cursors \
              --exclude-directory cursors_scalable \
              --source-dir "$dst" \
              --output-dir "$dst" \
              --output-name index.theme >/dev/null 2>&1 || true
          fi
          if [[ ! -f "$dst/index.theme" ]]; then
            python3 - "$dst" "$theme_name" <<'PY'
import configparser, sys
from pathlib import Path
dst, name = Path(sys.argv[1]), sys.argv[2]
ctx_map = {"apps": "Applications", "actions": "Actions", "categories": "Categories",
           "devices": "Devices", "emblems": "Emblems", "legacy": "Legacy",
           "mimetypes": "MimeTypes", "panel": "Status", "places": "Places",
           "status": "Status", "animations": "Animations"}
dirs = []
for p in sorted(dst.glob("*/*")):
    if not p.is_dir() or p.name.startswith("cursors") or p.parent.name.startswith("cursors"):
        continue
    if any(p.glob("*.png")) or any(p.glob("*.svg")):
        dirs.append((f"{p.parent.name}/{p.name}", p.parent.name, p.name))
cp = configparser.ConfigParser()
cp.optionxform = str
inherits = "Yaru,Humanity,hicolor" if name == "Yaru-dark" else "Humanity,hicolor"
cp["Icon Theme"] = {"Name": name, "Comment": "Ubuntu Yaru icon theme", "Inherits": inherits,
                    "Example": "folder", "Directories": ",".join(d[0] for d in dirs)}
for rel, sz_str, ctx in dirs:
    sz = sz_str.split("x")[0] if "x" in sz_str else "48"
    is_sc = sz_str.startswith("scalable")
    sec = {"Context": ctx_map.get(ctx, "Stock"), "Size": sz if sz.isdigit() else "48",
           "Type": "Scalable" if is_sc else "Fixed"}
    if is_sc:
        sec["MinSize"], sec["MaxSize"] = "8", "512"
    cp[rel] = sec
with open(dst / "index.theme", "w", encoding="utf-8") as fh:
    cp.write(fh, space_around_delimiters=False)
PY
          fi
          touch "$dst/.unity-ambiance-managed"
          if command -v gtk-update-icon-cache >/dev/null 2>&1; then
            gtk-update-icon-cache -f -t "$dst" >/dev/null 2>&1 || true
          fi
          installed_any=1
          info "Installed user-local icon theme: $dst"
        fi
      fi
    done
  fi

  rm -rf -- "$tmp_dir"
  [[ "$installed_any" -eq 1 ]]
}

install_yaru_icons() {
  local fam="$1"
  local user_idx="${XDG_DATA_HOME:-$HOME/.local/share}/icons/Yaru/index.theme"
  if [[ -f /usr/share/icons/Yaru/index.theme ]]; then
    info "Yaru icon theme is already installed (/usr/share/icons/Yaru)."
    return 0
  fi
  if [[ -f "$user_idx" ]]; then
    info "User-local Yaru icon theme is already installed ($user_idx)."
    return 0
  fi
  local pkg_installed=0
  if ! is_atomic_os && command -v sudo >/dev/null 2>&1; then
    case "$fam" in
      debian)
        if apt-cache policy yaru-theme-icon 2>/dev/null | grep -qE 'Candidate:\s*[^(\s]'; then
          say "Installing yaru-theme-icon via apt-get"
          run_sudo apt-get update && run_sudo apt-get install -y yaru-theme-icon && pkg_installed=1 || true
        fi
        ;;
      fedora)
        if dnf list --available yaru-icon-theme >/dev/null 2>&1; then
          say "Installing yaru-icon-theme via dnf"
          run_sudo dnf install -y yaru-icon-theme && pkg_installed=1 || true
        fi
        ;;
      opensuse)
        say "Installing yaru-icon-theme via zypper"
        run_sudo zypper --non-interactive install yaru-icon-theme && pkg_installed=1 || true
        ;;
    esac
  fi
  if [[ "$pkg_installed" -eq 0 && ! -f /usr/share/icons/Yaru/index.theme ]]; then
    install_yaru_from_github || warn "Could not download Yaru icon theme from GitHub (offline or missing git/curl); Breeze fallback will be used."
  fi
}

install_humanity_shim() {
  local shim_dir="${XDG_DATA_HOME:-$HOME/.local/share}/icons/Humanity"
  local shim_idx="$shim_dir/index.theme"
  mkdir -p "$shim_dir/actions/16"
  cat > "$shim_idx" <<'EOF'
[Icon Theme]
Name=Humanity
Comment=Unity Ambiance user-local fallback shim for Yaru (silences missing Humanity parent warning)
Inherits=breeze,hicolor
Hidden=true
Directories=actions/16

[actions/16]
Size=16
Context=Actions
Type=Threshold
EOF
  touch "$shim_dir/.unity-ambiance-managed"
  info "Installed user-local Humanity fallback shim at $shim_idx (silences missing Humanity warnings without root)."
}

install_humanity_from_github() {
  local icons_root="${XDG_DATA_HOME:-$HOME/.local/share}/icons"
  local repo_url="https://github.com/kuanyui/humanity-icon-theme"
  local tmp_dir="" src_dir="" installed_any=0
  tmp_dir="$(mktemp -d "${TMPDIR:-/tmp}/unity-ambiance-humanity.XXXXXX")"

  say "Downloading Ubuntu Humanity icon theme from $repo_url"
  if command -v git >/dev/null 2>&1 \
     && git clone --depth 1 "${repo_url}.git" "$tmp_dir/repo" >/dev/null 2>&1; then
    src_dir="$tmp_dir/repo"
  elif command -v curl >/dev/null 2>&1 && command -v tar >/dev/null 2>&1; then
    for _branch in master main; do
      if curl -fsSL "${repo_url}/archive/refs/heads/${_branch}.tar.gz" -o "$tmp_dir/humanity.tar.gz" 2>/dev/null \
         && tar -xzf "$tmp_dir/humanity.tar.gz" -C "$tmp_dir" 2>/dev/null; then
        src_dir="$(find "$tmp_dir" -mindepth 1 -maxdepth 1 -type d -name 'humanity-icon-theme-*' | head -n1)"
        [[ -n "$src_dir" ]] && break
      fi
    done
  fi

  if [[ -n "$src_dir" ]]; then
    mkdir -p "$icons_root"
    for theme_name in Humanity Humanity-Dark; do
      if [[ -f "$src_dir/$theme_name/index.theme" ]]; then
        local dst="$icons_root/$theme_name"
        # Replace only if absent or previously installed/managed by Unity Ambiance.
        if [[ ! -e "$dst" || -f "$dst/.unity-ambiance-managed" ]] \
           || grep -qF "Unity Ambiance user-local fallback shim" "$dst/index.theme" 2>/dev/null; then
          rm -rf -- "$dst"
          cp -a -- "$src_dir/$theme_name" "$dst"
          touch "$dst/.unity-ambiance-managed"
          if command -v gtk-update-icon-cache >/dev/null 2>&1; then
            gtk-update-icon-cache -f -t "$dst" >/dev/null 2>&1 || true
          fi
          installed_any=1
          info "Installed user-local icon theme: $dst"
        fi
      fi
    done
  fi

  rm -rf -- "$tmp_dir"
  [[ "$installed_any" -eq 1 ]]
}

install_humanity_icons() {
  local fam="$1"
  local user_idx="${XDG_DATA_HOME:-$HOME/.local/share}/icons/Humanity/index.theme"
  if [[ -f /usr/share/icons/Humanity/index.theme ]]; then
    info "Humanity icon theme is already installed (/usr/share/icons/Humanity)."
    return 0
  fi
  if [[ -f "$user_idx" ]] && ! grep -qF "Unity Ambiance user-local fallback shim" "$user_idx" 2>/dev/null; then
    info "User-local Humanity icon theme is already installed ($user_idx)."
    return 0
  fi
  local pkg_installed=0
  if ! is_atomic_os && command -v sudo >/dev/null 2>&1; then
    case "$fam" in
      debian)
        if apt-cache policy humanity-icon-theme 2>/dev/null | grep -qE 'Candidate:\s*[^(\s]'; then
          say "Installing optional humanity-icon-theme via apt-get"
          run_sudo apt-get update && run_sudo apt-get install -y humanity-icon-theme && pkg_installed=1 || true
        else
          info "Package 'humanity-icon-theme' is not available in this distro's apt repositories."
        fi
        ;;
      fedora)
        if dnf list --available humanity-icon-theme >/dev/null 2>&1; then
          say "Installing optional humanity-icon-theme via dnf"
          run_sudo dnf install -y humanity-icon-theme && pkg_installed=1 || true
        fi
        ;;
      opensuse)
        say "Installing optional humanity-icon-theme via zypper"
        run_sudo zypper --non-interactive install humanity-icon-theme && pkg_installed=1 || true
        ;;
    esac
  fi
  if [[ "$pkg_installed" -eq 0 && ! -f /usr/share/icons/Humanity/index.theme ]]; then
    if ! install_humanity_from_github; then
      warn "Could not download Humanity icon theme from GitHub (offline or missing git/curl); installing minimal fallback shim."
      install_humanity_shim
    fi
  fi
}

install_deps_for_family() {
  local fam="$1" with_lim="$2" with_gtk_appmenu="$3"
  if is_atomic_os; then
    warn "Detected an immutable/atomic OS (ostree / Kinoite / Bazzite / SteamOS)."
    warn "Automatic system package installation is skipped. Layer packages with rpm-ostree or build inside distrobox/toolbox."
    info "Reference packages:"
    print_cmd_for_family "$fam" "$with_lim" "$with_gtk_appmenu" >&2
    if [[ ! -f /usr/share/icons/Yaru/index.theme && ! -f "${XDG_DATA_HOME:-$HOME/.local/share}/icons/Yaru/index.theme" ]]; then
      install_yaru_from_github || warn "Could not download Yaru icons user-locally (continuing with Breeze fallback)."
    fi
    return 0
  fi
  command -v sudo >/dev/null 2>&1 || die "'sudo' is required for --install-deps. Run --print-deps and install packages manually."

  case "$fam" in
    debian)
      local pkgs=(python3 python3-pil qt6-style-kvantum qt-style-kvantum-themes)
      if [[ "$with_lim" -eq 1 ]]; then
        pkgs+=(
          cmake g++ extra-cmake-modules gettext
          qt6-base-dev qt6-declarative-dev libkdecorations3-dev
          libkf6config-dev libkf6configwidgets-dev libkf6coreaddons-dev
          libkf6guiaddons-dev libkf6i18n-dev libkf6iconthemes-dev
          libkf6windowsystem-dev libkf6widgetsaddons-dev libkf6kcmutils-dev
          plasma-wayland-protocols wayland-protocols libwayland-dev
        )
      fi
      if [[ "$with_gtk_appmenu" -eq 1 ]]; then
        pkgs+=(git meson ninja-build pkg-config libgtk-3-dev libdbusmenu-gtk3-dev)
      fi
      say "Installing Debian/Ubuntu/PikaOS packages via apt-get"
      run_sudo apt-get update || die "apt-get update failed (check internet connection or another running apt process)."
      run_sudo apt-get install -y "${pkgs[@]}" || die "apt-get install failed. Verify repositories and retry."
      run_sudo apt-get install -y yaru-theme-icon fonts-ubuntu 2>/dev/null || warn "Optional packages yaru-theme-icon / fonts-ubuntu unavailable (continuing with fallbacks)."
      ;;
    fedora)
      local pkgs=(python3 python3-pillow kvantum yaru-icon-theme)
      if [[ "$with_lim" -eq 1 ]]; then
        pkgs+=(
          cmake gcc-c++ extra-cmake-modules gettext
          qt6-qtbase-devel qt6-qtdeclarative-devel kdecoration-devel
          kf6-kconfig-devel kf6-kconfigwidgets-devel kf6-kcoreaddons-devel
          kf6-kguiaddons-devel kf6-ki18n-devel kf6-kiconthemes-devel
          kf6-kwindowsystem-devel kf6-kwidgetsaddons-devel kf6-kcmutils-devel
          plasma-wayland-protocols-devel wayland-protocols-devel wayland-devel
        )
      fi
      if [[ "$with_gtk_appmenu" -eq 1 ]]; then
        pkgs+=(git meson ninja-build pkgconf-pkg-config gtk3-devel libdbusmenu-gtk3-devel)
      fi
      say "Installing Fedora KDE packages via dnf"
      run_sudo dnf install -y "${pkgs[@]}" || die "dnf install failed."
      run_sudo dnf install -y ubuntu-family-fonts 2>/dev/null || warn "Optional ubuntu-family-fonts unavailable (continuing with Noto Sans fallback)."
      ;;
    arch)
      local pkgs=(python python-pillow kvantum ttf-ubuntu-font-family)
      if [[ "$with_lim" -eq 1 ]]; then
        pkgs+=(
          cmake gcc extra-cmake-modules gettext qt6-base qt6-declarative
          kdecoration kconfig kconfigwidgets kcoreaddons kguiaddons ki18n
          kiconthemes kwindowsystem kwidgetsaddons kcmutils
          plasma-wayland-protocols wayland-protocols wayland
        )
      fi
      if [[ "$with_gtk_appmenu" -eq 1 ]]; then
        pkgs+=(git meson ninja pkgconf gtk3 libdbusmenu-gtk3)
      fi
      say "Installing Arch KDE packages via pacman"
      run_sudo pacman -S --needed --noconfirm "${pkgs[@]}" || die "pacman install failed (try 'sudo pacman -Sy' first if databases are stale)."
      run_sudo pacman -S --needed --noconfirm yaru-icon-theme 2>/dev/null || warn "Optional yaru-icon-theme not in official repos (install from AUR or use included wrapper + Breeze fallback)."
      ;;
    opensuse)
      local pkgs=(python3 python3-Pillow kvantum-manager kvantum-qt6)
      if [[ "$with_lim" -eq 1 ]]; then
        pkgs+=(
          cmake gcc-c++ extra-cmake-modules gettext-tools
          qt6-base-devel qt6-declarative-devel kdecoration6-devel
          kf6-kconfig-devel kf6-kconfigwidgets-devel kf6-kcoreaddons-devel
          kf6-kguiaddons-devel kf6-ki18n-devel kf6-kiconthemes-devel
          kf6-kwindowsystem-devel kf6-kwidgetsaddons-devel kf6-kcmutils-devel
          plasma-wayland-protocols-devel wayland-protocols-devel wayland-devel
        )
      fi
      if [[ "$with_gtk_appmenu" -eq 1 ]]; then
        pkgs+=(git meson ninja pkg-config gtk3-devel libdbusmenu-gtk3-devel)
      fi
      say "Installing openSUSE KDE packages via zypper"
      run_sudo zypper --non-interactive install "${pkgs[@]}" || die "zypper install failed."
      run_sudo zypper --non-interactive install ubuntu-fonts yaru-icon-theme 2>/dev/null || warn "Optional ubuntu-fonts / yaru-icon-theme unavailable (continuing with fallbacks)."
      ;;
    *)
      die "Unsupported distribution for --install-deps. Run './setup.sh --print-deps --lim' to see required packages."
      ;;
  esac
  if [[ ! -f /usr/share/icons/Yaru/index.theme && ! -f "${XDG_DATA_HOME:-$HOME/.local/share}/icons/Yaru/index.theme" ]]; then
    info "System Yaru icon theme still absent after package install; fetching user-local Yaru from GitHub."
    install_yaru_from_github || warn "Could not download Yaru icon theme from GitHub (continuing with Breeze fallback)."
  fi
}

uninstall_system_lim_files() {
  local dry="$1"
  local sys_qt_plugins sys_qt_qml
  sys_qt_plugins="$(detect_sys_qt_plugin_dir)"
  sys_qt_qml="$(detect_sys_qt_qml_dir)"
  if [[ -z "$sys_qt_plugins" && -z "$sys_qt_qml" ]]; then
    warn "Could not locate system Qt6 plugin/QML directories; skipping system LIM cleanup."
    return 0
  fi
  local targets=()
  if [[ -n "$sys_qt_plugins" ]]; then
    targets+=(
      "$sys_qt_plugins/org.kde.kdecoration3/org.ambiance.unity.decoration.so"
      "$sys_qt_plugins/org.kde.kdecoration3/org.ambiance.unity.neutral.decoration.so"
      "$sys_qt_plugins/org.kde.kdecoration3/org.ambiance.unity.flat.decoration.so"
      "$sys_qt_plugins/org.kde.kdecoration3.kcm/unityambiancedecoration_kcm.so"
    )
  fi
  if [[ -n "$sys_qt_qml" ]]; then
    targets+=(
      "$sys_qt_qml/org/ambiance/unity/globalmenu/libunityglobalmenuplugin.so"
      "$sys_qt_qml/org/ambiance/unity/globalmenu/qmldir"
    )
  fi
  local ls_state="${XDG_DATA_HOME:-$HOME/.local/share}/unity-ambiance/localsend-purpose-state.json"
  local remove_ls=0
  if [[ -n "$sys_qt_plugins" && -f "$ls_state" ]]; then
    if python3 - "$ls_state" <<'PY' 2>/dev/null
import json, sys
from pathlib import Path
data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
sys.exit(0 if data.get("installedSystemByUnity") else 1)
PY
    then
      local sys_ls="$sys_qt_plugins/kf6/purpose/liblocalsendpurpose.so"
      if [[ -f "$sys_ls" || -L "$sys_ls" ]]; then
        targets+=("$sys_ls")
        remove_ls=1
      fi
    fi
  fi
  local existing=()
  local f
  for f in "${targets[@]}"; do
    [[ -e "$f" || -L "$f" ]] && existing+=("$f")
  done
  if [[ "${#existing[@]}" -eq 0 ]]; then
    info "No project-owned system LIM/QML/Purpose plugins present"
    return 0
  fi
  if [[ "$dry" -eq 1 ]]; then
    for f in "${existing[@]}"; do
      info "[dry-run] would remove system plugin: $f"
    done
    return 0
  fi
  if is_atomic_os; then
    warn "Atomic OS detected; cannot directly remove system Qt6 files."
    return 0
  fi
  say "Removing project-owned Unity Ambiance plugins from system Qt6 directories"
  run_sudo rm -f -- "${existing[@]}"
  if [[ -n "$sys_qt_qml" && -d "$sys_qt_qml/org/ambiance/unity/globalmenu" ]]; then
    run_sudo rmdir -p --ignore-fail-on-non-empty "$sys_qt_qml/org/ambiance/unity/globalmenu" 2>/dev/null || true
  fi
  if [[ "$remove_ls" -eq 1 ]]; then
    info "Removed Unity-managed system LocalSend Purpose plugin"
  fi
  info "System Unity Ambiance plugins removed. System Material decoration was left untouched."
}

run_doctor() {
  local rc=0
  "$PROJECT_ROOT/scripts/compatibility-check.sh" || rc=$?
  printf '\nUnity Ambiance runtime configuration check\n'
  printf '==========================================\n'
  local cfg="${XDG_CONFIG_HOME:-$HOME/.config}"
  local data="${XDG_DATA_HOME:-$HOME/.local/share}"
  local fam
  fam="$(detect_distro_family)"
  printf '  Distro family     : %s%s\n' "$fam" "$(is_atomic_os && printf ' (atomic/immutable)' || true)"

  if [[ -f "$data/unity-ambiance/install-manifest.json" ]]; then
    printf '  [ok]   Installed manifest present (%s)\n' "$data/unity-ambiance/install-manifest.json"
  else
    printf '  [info] Not installed yet (no install-manifest.json)\n'
  fi
  if [[ -f "$PROJECT_ROOT/scripts/version-check.py" ]]; then
    printf '\n'
    python3 "$PROJECT_ROOT/scripts/version-check.py" --project-root "$PROJECT_ROOT" --offline || true
    printf '\n'
  fi

  local lib="" theme="" borderless=""
  if [[ -f "$cfg/kwinrc" ]]; then
    lib="$(python3 "$PROJECT_ROOT/scripts/kde-config-merge.py" get "$cfg/kwinrc" org.kde.kdecoration2 library 2>/dev/null || true)"
    theme="$(python3 "$PROJECT_ROOT/scripts/kde-config-merge.py" get "$cfg/kwinrc" org.kde.kdecoration2 theme 2>/dev/null || true)"
    borderless="$(python3 "$PROJECT_ROOT/scripts/kde-config-merge.py" get "$cfg/kwinrc" Windows BorderlessMaximizedWindows 2>/dev/null || true)"
    printf '  [info] KWin decoration : library=%s theme=%s\n' "${lib:-unset}" "${theme:-unset}"
    printf '  [info] BorderlessMaximizedWindows=%s\n' "${borderless:-false}"
  fi

  local sys_qt sys_qml
  sys_qt="$(detect_sys_qt_plugin_dir)"
  sys_qml="$(detect_sys_qt_qml_dir)"
  if [[ -n "$sys_qt" ]]; then
    for so in org.ambiance.unity.decoration.so org.ambiance.unity.neutral.decoration.so; do
      if [[ -f "$sys_qt/org.kde.kdecoration3/$so" ]]; then
        printf '  [ok]   System plugin installed: %s/org.kde.kdecoration3/%s\n' "$sys_qt" "$so"
      fi
    done
    if [[ -f "$sys_qt/org.kde.kdecoration3/org.ambiance.unity.flat.decoration.so" ]]; then
      printf '  [warn] Legacy duplicate plugin found: %s/org.kde.kdecoration3/org.ambiance.unity.flat.decoration.so (re-run ./setup.sh --lim to replace with Neutral)\n' "$sys_qt"
    fi
  fi
  if [[ -n "$sys_qml" && -f "$sys_qml/org/ambiance/unity/globalmenu/libunityglobalmenuplugin.so" ]]; then
    printf '  [ok]   Unity Global Menu QML plugin installed: %s/org/ambiance/unity/globalmenu/libunityglobalmenuplugin.so\n' "$sys_qml"
  elif [[ -f "$data/unity-ambiance/qt6/qml/org/ambiance/unity/globalmenu/libunityglobalmenuplugin.so" ]]; then
    printf '  [ok]   Unity Global Menu QML plugin installed (user-local)\n'
  fi

  if [[ -f "$cfg/kdecoration_unityambiancerc" ]]; then
    local bs acc hide_lim hide_max active_only always_show
    bs="$(python3 "$PROJECT_ROOT/scripts/kde-config-merge.py" get "$cfg/kdecoration_unityambiancerc" Windeco UnityButtonStyle 2>/dev/null || true)"
    acc="$(python3 "$PROJECT_ROOT/scripts/kde-config-merge.py" get "$cfg/kdecoration_unityambiancerc" Windeco CloseButtonUsesAccent 2>/dev/null || true)"
    hide_lim="$(python3 "$PROJECT_ROOT/scripts/kde-config-merge.py" get "$cfg/kdecoration_unityambiancerc" Windeco HideApplicationMenu 2>/dev/null || true)"
    hide_max="$(python3 "$PROJECT_ROOT/scripts/kde-config-merge.py" get "$cfg/kdecoration_unityambiancerc" Windeco HideMenuWhenMaximized 2>/dev/null || true)"
    active_only="$(python3 "$PROJECT_ROOT/scripts/kde-config-merge.py" get "$cfg/kdecoration_unityambiancerc" Windeco MenuActiveWindowOnly 2>/dev/null || true)"
    always_show="$(python3 "$PROJECT_ROOT/scripts/kde-config-merge.py" get "$cfg/kdecoration_unityambiancerc" Windeco MenuAlwaysShow 2>/dev/null || true)"
    printf '  [info] Decoration cfg  : buttons=%s closeAccent=%s hideLIM=%s alwaysShow=%s hideMax=%s activeOnly=%s\n' \
      "${bs:-default}" "${acc:-true}" "${hide_lim:-false}" "${always_show:-false}" "${hide_max:-false}" "${active_only:-false}"
  fi

  if [[ -f "$cfg/plasma-org.kde.plasma.desktop-appletsrc" ]]; then
    local has_appmenu="no" has_unity_gm="no" has_titlebar="no"
    grep -qF 'plugin=org.kde.plasma.appmenu' "$cfg/plasma-org.kde.plasma.desktop-appletsrc" && has_appmenu="yes"
    grep -qF 'plugin=org.ambiance.unity.globalmenu' "$cfg/plasma-org.kde.plasma.desktop-appletsrc" && has_unity_gm="yes"
    grep -qF 'plugin=com.github.antroids.application-title-bar' "$cfg/plasma-org.kde.plasma.desktop-appletsrc" && has_titlebar="yes"
    printf '  [info] Top panel       : KDE Global Menu=%s, Unity Global Menu=%s, Application Title Bar=%s\n' "$has_appmenu" "$has_unity_gm" "$has_titlebar"
    if [[ "$borderless" == "true" && "$has_titlebar" == "no" ]]; then
      printf '  [warn] BorderlessMaximizedWindows=true without Application Title Bar on panel — maximized windows will have no visible close/restore buttons!\n'
    fi
  fi

  if [[ -f "$cfg/gtk-3.0/settings.ini" ]]; then
    local gmods
    gmods="$(python3 "$PROJECT_ROOT/scripts/gtk-lim.py" modules "$cfg/gtk-3.0/settings.ini" 2>/dev/null || true)"
    if [[ ":$gmods:" == *":appmenu-gtk-module:"* || ":$gmods:" == *":appmenu-gtk3-module:"* ]]; then
      printf '  [warn] gtk-3.0/settings.ini contains X11 appmenu-gtk-module (%s); on Wayland this may conflict with appmenu-gtk-module-wayland.\n' "$gmods"
    else
      printf '  [ok]   gtk-3.0/settings.ini has no conflicting X11 appmenu module\n'
    fi
  fi
  if [[ -f "$cfg/gtk-3.0/gtk.css" ]] && grep -qF "unity-ambiance" "$cfg/gtk-3.0/gtk.css"; then
    printf '  [ok]   GTK3 CSS preset active\n'
  else
    printf '  [info] GTK3 CSS preset not active\n'
  fi
  if [[ -f "$cfg/gtk-4.0/gtk.css" ]] && grep -qF "unity-ambiance" "$cfg/gtk-4.0/gtk.css"; then
    printf '  [ok]   GTK4/libadwaita CSS preset active\n'
  else
    printf '  [info] GTK4/libadwaita CSS preset not active\n'
  fi

  # Verify GTK/GNOME window button-layout consistency (no duplicate left+right buttons)
  local g3_lay="" g4_lay="" gs_lay=""
  [[ -f "$cfg/gtk-3.0/settings.ini" ]] && g3_lay="$(python3 "$PROJECT_ROOT/scripts/kde-config-merge.py" get "$cfg/gtk-3.0/settings.ini" Settings gtk-decoration-layout 2>/dev/null || true)"
  [[ -f "$cfg/gtk-4.0/settings.ini" ]] && g4_lay="$(python3 "$PROJECT_ROOT/scripts/kde-config-merge.py" get "$cfg/gtk-4.0/settings.ini" Settings gtk-decoration-layout 2>/dev/null || true)"
  if command -v gsettings >/dev/null 2>&1; then
    gs_lay="$(gsettings get org.gnome.desktop.wm.preferences button-layout 2>/dev/null | tr -d "'" || true)"
  fi
  printf '  [info] Button layouts  : gtk3=%s gtk4=%s gsettings=%s\n' "${g3_lay:-unset}" "${g4_lay:-unset}" "${gs_lay:-unset}"
  if [[ "$gs_lay" == *close*:*close* || "$g3_lay" == *close*:*close* || "$g4_lay" == *close*:*close* ]]; then
    printf '  [warn] Duplicate window buttons detected on both left and right sides! Re-run ./setup.sh --configure to normalize.\n'
  fi

  local b_summary
  b_summary="$(python3 "$PROJECT_ROOT/scripts/configure-browsers.py" --detect 2>/dev/null || true)"
  if [[ -n "$b_summary" ]]; then
    python3 - "$b_summary" <<'PY'
import json, sys
try:
    d = json.loads(sys.argv[1])
except Exception:
    raise SystemExit(0)
ff = d.get("firefoxApps") or []
cr = d.get("chromiumApps") or []
print(f"  [info] Browsers        : Firefox={', '.join(ff) if ff else 'none'} (mode={d.get('firefoxMode', 'keep')}); Chromium={', '.join(cr) if cr else 'none'} (mode={d.get('chromiumMode', 'keep')})")
PY
  fi
  return "$rc"
}

maybe_build_gtk_appmenu() {
  local _lib_dirs=() _d _found=""
  for _d in /usr/lib /usr/lib64 /usr/local/lib /usr/local/lib64; do
    [[ -d "$_d" ]] && _lib_dirs+=("$_d")
  done
  if [[ ${#_lib_dirs[@]} -gt 0 ]]; then
    _found="$(find "${_lib_dirs[@]}" -name 'libappmenu-gtk-module-wayland.so' -print -quit 2>/dev/null || true)"
  fi
  if [[ -n "$_found" ]]; then
    info "libappmenu-gtk-module-wayland.so is already installed."
    return 0
  fi
  if is_atomic_os; then
    warn "Atomic OS detected; skipping /usr/local build of appmenu-gtk-module-wayland."
    return 0
  fi
  if ! command -v git >/dev/null 2>&1 || ! command -v meson >/dev/null 2>&1 || ! command -v ninja >/dev/null 2>&1; then
    warn "Skipping appmenu-gtk-module-wayland build (git, meson, and ninja required; pass --install-deps --build-gtk-appmenu)."
    return 0
  fi
  local tmp_src
  tmp_src="$(mktemp -d "${TMPDIR:-/tmp}/unity-ambiance-gtk-appmenu.XXXXXX")"
  say "Building optional appmenu-gtk-module-wayland from GitHub"
  if git clone --depth 1 https://github.com/guiodic/appmenu-gtk-module-wayland.git "$tmp_src/src" >/dev/null 2>&1 \
     && meson setup "$tmp_src/build" "$tmp_src/src" --prefix=/usr/local >/dev/null 2>&1 \
     && ninja -C "$tmp_src/build" >/dev/null 2>&1; then
    run_sudo ninja -C "$tmp_src/build" install || warn "Failed to install appmenu-gtk-module-wayland."
  else
    warn "Could not build optional appmenu-gtk-module-wayland (continuing without GTK3 Wayland AppMenu)."
  fi
  rm -rf -- "$tmp_src"
}

run_interactive_wizard() {
  check_not_root
  printf '\n=== Unity Ambiance for KDE Plasma 6 — Setup & Configuration ===\n\n'
  printf 'Choose an action:\n'
  printf '  1) Install & apply Unity Ambiance (recommended)\n'
  printf '  2) Reconfigure existing installation (variant, accent, buttons, menu/LIM)\n'
  printf '  3) Run environment & config diagnostics (--doctor)\n'
  printf '  4) Restore a backup\n'
  printf '  5) Safely uninstall Unity Ambiance\n'
  printf '  0) Exit\n\n'
  local action=""
  read -r -p "Selection [1]: " action
  action="${action:-1}"

  case "$action" in
    0) exit 0 ;;
    3) run_doctor; exit $? ;;
    4)
      "$PROJECT_ROOT/scripts/restore.sh" --list
      local bdir=""
      read -r -p "Backup directory to restore (blank = latest, q = cancel): " bdir
      [[ "$bdir" == "q" || "$bdir" == "Q" ]] && exit 0
      if [[ -n "$bdir" ]]; then
        exec "$PROJECT_ROOT/scripts/restore.sh" "$bdir"
      else
        exec "$PROJECT_ROOT/scripts/restore.sh"
      fi
      ;;
    5)
      local confirm=""
      read -r -p "Uninstall all Unity Ambiance packages and restore previous configs? [y/N]: " confirm
      if [[ "$confirm" =~ ^[Yy]$ ]]; then
        exec "$0" --uninstall
      fi
      exit 0
      ;;
    1|2) ;;
    *) die "Invalid selection: $action" ;;
  esac

  local is_reconf=0
  [[ "$action" == "2" ]] && is_reconf=1

  local ans=""
  printf '\nBase visual theme:\n  1) Unity Ambiance (warm Ubuntu graphite, Kvantum, Yaru — default)\n  2) KDE Breeze (Breeze colors, Plasma Style, icons, widgets & GTK)\n'
  read -r -p "Theme base [1]: " ans
  local w_base="ambiance"
  [[ "${ans:-1}" == "2" ]] && w_base="breeze"

  printf '\nTheme variant:\n  1) Dark (dark headers, windows & menus — default)\n  2) Light (light windows & light menus)\n  3) Light Classic (dark headers, light windows & menus)\n  4) Pure Light Cream (all-light cream / Breeze Light)\n'
  read -r -p "Variant [1]: " ans
  local w_variant="dark"
  case "${ans:-1}" in
    2) w_variant="light" ;;
    3) w_variant="light-classic" ;;
    4) w_variant="cream" ;;
    *) w_variant="dark" ;;
  esac

  local w_style="flat"
  if [[ "$w_base" == "ambiance" ]]; then
    printf '\nPlasma Style edition:\n  1) Modern Flat (clean Unity 7.4+ flat — default)\n  2) Classic Backlit (3D backlit Launcher tiles & smoky glass)\n'
    read -r -p "Edition [1]: " ans
    [[ "$ans" == "2" ]] && w_style="classic"
  fi

  local w_btn="modern" w_no_accent=0
  if [[ "$w_base" == "breeze" ]]; then
    printf '\nWindow control buttons:\n  1) KDE Breeze (chevrons & X, red Close on hover — default)\n  2) KDE Breeze Neutral (no red Close hover)\n  3) Modern Flat (Yaru circles)\n  4) Classic Unity 7 (matte bevelled)\n'
    read -r -p "Buttons [1]: " ans
    case "${ans:-1}" in
      2) w_btn="breeze"; w_no_accent=1 ;;
      3) w_btn="modern"; w_no_accent=0 ;;
      4) w_btn="unity7"; w_no_accent=0 ;;
      *) w_btn="breeze"; w_no_accent=0 ;;
    esac
  else
    printf '\nWindow control buttons:\n  1) Modern Flat (Yaru circles) with accent Close button (default)\n  2) Modern Flat (Yaru circles) Neutral — NO accent colour\n  3) Classic Unity 7 (matte bevelled) with accent Close button\n  4) Classic Unity 7 (matte bevelled) Neutral — NO accent colour\n'
    read -r -p "Buttons [1]: " ans
    case "${ans:-1}" in
      2) w_btn="modern"; w_no_accent=1 ;;
      3) w_btn="unity7"; w_no_accent=0 ;;
      4) w_btn="unity7"; w_no_accent=1 ;;
      *) w_btn="modern"; w_no_accent=0 ;;
    esac
  fi

  printf '\nAccent colour (default/orange, aubergine, purple, blue, teal, green, red, amber, pink, or #RRGGBB):\n'
  read -r -p "Accent [default]: " ans
  local w_accent="${ans:-default}"

  printf '\nMenu mode (Global Menu in top panel vs LIM in window titlebars):\n'
  printf '  1) Both — Ubuntu Unity hybrid: Global Menu in top panel + LIM in titlebars (default)\n'
  printf '  2) Unity LIM + Maximized Global Menu (unity-lim) — LIM ALWAYS visible in titlebars;\n'
  printf '     Global Menu shown in top panel ONLY for maximized / fullscreen windows\n'
  printf '  3) Both (Smart LIM) — Global Menu in top panel + LIM hidden on maximized windows\n'
  printf '  4) Global Menu only — Top panel Global Menu only (LIM hidden in titlebars)\n'
  printf '  5) LIM only — Titlebar LIM only (no Global Menu on top panel)\n'
  printf '  6) None — Standard in-window menubars\n'
  read -r -p "Menu mode [1]: " ans
  local w_menu="both" w_hide_max=0 w_gm_vis=""
  case "${ans:-1}" in
    2) w_menu="unity-lim"; w_hide_max=1; w_gm_vis="maximized" ;;
    3) w_menu="both"; w_hide_max=1 ;;
    4) w_menu="global" ;;
    5) w_menu="lim" ;;
    6) w_menu="none" ;;
    *) w_menu="both" ;;
  esac

  if [[ "$w_menu" == "both" || "$w_menu" == "global" ]]; then
    printf '\nTop-panel Global Menu visibility:\n'
    printf '  1) Always visible for all windows (default)\n'
    printf '  2) Only for maximized / fullscreen windows (Unity Global Menu)\n'
    printf '  3) Only on top-panel hover or Alt key (Unity Global Menu)\n'
    printf '  4) Maximized windows only + hover or Alt key (Unity Global Menu)\n'
    read -r -p "Global Menu visibility [1]: " ans
    case "${ans:-1}" in
      2) w_gm_vis="maximized" ;;
      3) w_gm_vis="hover" ;;
      4) w_gm_vis="maximized-hover" ;;
      *) w_gm_vis="always" ;;
    esac
  fi

  local w_lim_vis="hover"
  if [[ "$w_menu" == "unity-lim" ]]; then
    w_lim_vis="always"
  fi
  if [[ "$w_menu" == "both" || "$w_menu" == "unity-lim" || "$w_menu" == "lim" ]]; then
    local lim_def="1"
    [[ "$w_menu" == "unity-lim" ]] && lim_def="2"
    printf '\nLIM titlebar visibility:\n'
    printf '  1) On hover / Alt key (authentic Unity 7)\n'
    printf '  2) Always visible\n'
    printf '  3) Always visible (show full window title on hover)\n'
    printf '  4) Always visible on active window only\n'
    printf '  5) On hover of active window only\n'
    read -r -p "LIM visibility [$lim_def]: " ans
    case "${ans:-$lim_def}" in
      2) w_lim_vis="always" ;;
      3) w_lim_vis="always-caption-hover" ;;
      4) w_lim_vis="active-only" ;;
      5) w_lim_vis="active-hover" ;;
      *) w_lim_vis="hover" ;;
    esac
  fi

  local w_args=(--apply "$w_variant" --theme-base "$w_base" --style "$w_style" --button-style "$w_btn" --accent "$w_accent" --menu-mode "$w_menu" --lim-visibility "$w_lim_vis")
  [[ -n "$w_gm_vis" ]] && w_args+=(--global-menu-visibility "$w_gm_vis")
  [[ "$w_no_accent" -eq 1 ]] && w_args+=(--no-button-accent)
  [[ "$w_hide_max" -eq 1 ]] && w_args+=(--hide-lim-maximized)

  if [[ "$is_reconf" -eq 1 ]]; then
    printf '\nReady to run: ./setup.sh --configure %s\n' "${w_args[*]}"
    read -r -p "Proceed? [Y/n]: " ans
    [[ -z "$ans" || "$ans" =~ ^[Yy]$ ]] || exit 0
    exec "$0" --configure "${w_args[@]}"
  fi

  local w_lim=1
  read -r -p $'\nBuild & install Unity Ambiance LIM KWin window decoration? [Y/n]: ' ans
  [[ "$ans" =~ ^[Nn]$ ]] && w_lim=0
  [[ "$w_lim" -eq 1 ]] && w_args+=(--lim)

  printf '\nPanel layout:\n'
  printf '  1) Keep existing panels (safe default; syncs existing top-bar widgets)\n'
  printf '  2) Apply Unity Classic (24 px top bar + 52 px left dock + Global Menu)\n'
  printf '  3) Apply Unity Classic + Maximized top-bar merge (BorderlessMaximizedWindows)\n'
  printf '  4) Apply Ubuntu 26.10 Modern (26 px centered-clock top bar + 56 px left dock + Right buttons)\n'
  printf '  5) Apply Ambiance Modern (40 px bottom panel)\n'
  read -r -p "Panel layout [1]: " ans
  case "${ans:-1}" in
    2) w_args+=(--layout unity-classic) ;;
    3) w_args+=(--layout unity-classic --unity-maximized) ;;
    4) w_args+=(--layout ubuntu-modern --button-position right) ;;
    5) w_args+=(--layout ambiance-modern) ;;
    *) ;;
  esac

  read -r -p "Configure Unity 2x2 workspace grid (4 desktops, 2 rows)? [Y/n]: " ans
  [[ -z "$ans" || "$ans" =~ ^[Yy]$ ]] && w_args+=(--unity-workspaces)

  read -r -p "Auto-install missing distro dependencies via sudo first? [Y/n]: " ans
  [[ -z "$ans" || "$ans" =~ ^[Yy]$ ]] && w_args=(--install-deps "${w_args[@]}")

  if [[ ! -d /usr/share/icons/Humanity ]]; then
    read -r -p "Also install optional humanity-icon-theme (silences Yaru fallback log)? [y/N]: " ans
    [[ "$ans" =~ ^[Yy]$ ]] && w_args=(--install-humanity-icons "${w_args[@]}")
  fi

  printf '\nSummary command:\n  ./setup.sh %s\n\n' "${w_args[*]}"
  read -r -p "Proceed? [Y/n]: " ans
  [[ -z "$ans" || "$ans" =~ ^[Yy]$ ]] || exit 0
  exec "$0" "${w_args[@]}"
}

# Launch interactive wizard only when invoked with no arguments on an interactive TTY.
if [[ $# -eq 0 && -t 0 && -t 1 && -z "${UNITY_AMBIANCE_SANDBOX:-}" ]]; then
  run_interactive_wizard
fi

interactive=0
install_deps=0
print_deps=0
configure_only=0
doctor=0
show_version=0
check_update=0
upgrade_mode=0
upgrade_pull=0
uninstall_all=0
no_system_lim=0
uninstall_system_lim=0
build_gtk_appmenu=0
install_yaru=0
install_humanity=0
flatpak_gtk=0
unflatpak_gtk=0
tray_icons=0
tray_icons_mode="padding"
tray_padding="3"
no_tray_icons=0
localsend_purpose=0
localsend_scope="user"
localsend_wrapper=0
no_localsend_purpose=0
restore_mode=0
restore_arg=""
dry_run=0
needs_lim=0
rebuild_decoration=0
forward_args=()

while [[ $# -gt 0 ]]; do
  arg="$1"
  case "$arg" in
    --gui)
      exec "$PROJECT_ROOT/unity-ambiance-configurator" ;;
    --interactive|-i) interactive=1; shift ;;
    --version) show_version=1; shift ;;
    --check-update|--check-updates) check_update=1; shift ;;
    --upgrade) upgrade_mode=1; shift ;;
    --pull) upgrade_pull=1; shift ;;
    --install-deps|--deps) install_deps=1; shift ;;
    --print-deps) print_deps=1; shift ;;
    --configure) configure_only=1; shift ;;
    --doctor) doctor=1; shift ;;
    --uninstall) uninstall_all=1; shift ;;
    --no-system-lim) no_system_lim=1; shift ;;
    --uninstall-system-lim) uninstall_system_lim=1; shift ;;
    --build-gtk-appmenu) build_gtk_appmenu=1; shift ;;
    --install-yaru-icons|--yaru-icons) install_yaru=1; shift ;;
    --install-humanity-icons|--humanity-icons) install_humanity=1; shift ;;
    --flatpak-gtk) flatpak_gtk=1; shift ;;
    --unflatpak-gtk) unflatpak_gtk=1; shift ;;
    --tray-icons) tray_icons=1; tray_icons_mode="padding"; shift ;;
    --tray-icons=*) tray_icons=1; tray_icons_mode="${arg#*=}"; shift ;;
    --monochrome-tray) tray_icons=1; tray_icons_mode="monochrome"; shift ;;
    --tray-padding)
      [[ $# -ge 2 && "$2" =~ ^[0-5]$ ]] || die "--tray-padding requires an integer (0-5)"
      tray_padding="$2"; shift 2 ;;
    --tray-padding=*)
      tray_padding="${arg#*=}"
      [[ "$tray_padding" =~ ^[0-5]$ ]] || die "--tray-padding requires an integer (0-5)"
      shift ;;
    --no-tray-icons|--revert-tray-icons) no_tray_icons=1; shift ;;
    --localsend-purpose) localsend_purpose=1; localsend_scope="user"; shift ;;
    --localsend-purpose=*) localsend_purpose=1; localsend_scope="${arg#*=}"; shift ;;
    --localsend-wrapper) localsend_wrapper=1; shift ;;
    --no-localsend-purpose|--revert-localsend-purpose) no_localsend_purpose=1; shift ;;
    --dry-run) dry_run=1; shift ;;
    --yes|-y) shift ;;
    --restore)
      restore_mode=1
      if [[ $# -ge 2 && "$2" != --dry-run ]]; then
        restore_arg="$2"; shift 2
      else
        shift
      fi ;;
    --lim)
      needs_lim=1
      forward_args+=("$arg"); shift ;;
    --rebuild-decoration)
      rebuild_decoration=1
      forward_args+=("$arg"); shift ;;
    -h|--help)
      usage
      printf '\n--- scripts/install.sh --help ---\n'
      "$PROJECT_ROOT/scripts/install.sh" --help
      exit 0 ;;
    *)
      forward_args+=("$arg"); shift ;;
  esac
done

family="$(detect_distro_family)"

if [[ "$show_version" -eq 1 ]]; then
  exec python3 "$PROJECT_ROOT/scripts/version-check.py" --project-root "$PROJECT_ROOT" --offline
fi

if [[ "$check_update" -eq 1 ]]; then
  exec python3 "$PROJECT_ROOT/scripts/version-check.py" --project-root "$PROJECT_ROOT" --remote --force
fi

if [[ "$upgrade_mode" -eq 1 ]]; then
  check_not_root
  if [[ "$upgrade_pull" -eq 1 ]]; then
    if [[ -d "$PROJECT_ROOT/.git" ]] && command -v git >/dev/null 2>&1; then
      if [[ -n "$(git -C "$PROJECT_ROOT" status --porcelain --untracked-files=no 2>/dev/null || true)" ]]; then
        die "Working tree has local modifications; commit or stash them before running --upgrade --pull."
      fi
      say "Fetching latest commits via git pull --ff-only"
      git -C "$PROJECT_ROOT" pull --ff-only || die "git pull --ff-only failed."
    else
      warn "--pull requested, but this directory is not a git checkout; continuing with local files."
    fi
  fi

  say "Analyzing installed version, C++ decoration hash, and Plasma/Qt ABI"
  python3 "$PROJECT_ROOT/scripts/version-check.py" --project-root "$PROJECT_ROOT" --offline
  mapfile -t upgrade_argv < <(python3 - "$PROJECT_ROOT" "$no_system_lim" "$rebuild_decoration" <<'PY'
import importlib.util, sys
from pathlib import Path

root = Path(sys.argv[1])
no_sys_lim = sys.argv[2] == "1"
force_rebuild = sys.argv[3] == "1"

sys.path.insert(0, str(root / "configurator"))
import state as state_mod

spec = importlib.util.spec_from_file_location("unity_version_check", str(root / "scripts/version-check.py"))
vc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(vc)

vinfo = vc.inspect_version_state(root, offline=True)
st = state_mod.read_system_state(root)
cur = dict(st.get("currentSettings") or {})
cur["layout"] = "keep"
cur["installDeps"] = False
cur["buildGtkAppmenu"] = False
cur["installHumanity"] = False
cur["noSystemLim"] = no_sys_lim
cur["rebuildDecoration"] = bool(force_rebuild or vinfo.get("needsDecorationRebuild"))
argv = state_mod.build_command("install", cur, root)
# Drop leading setup.sh path so setup.sh can re-exec cleanly with explicit flags.
for arg in argv[1:]:
    print(arg)
PY
  )
  say "Running smart upgrade (preserving current theme, panel layout, and menu settings)"
  info "Upgrade flags: ${upgrade_argv[*]} ${forward_args[*]}"
  exec "$0" "${upgrade_argv[@]}" "${forward_args[@]}"
fi

if [[ "$interactive" -eq 1 ]]; then
  run_interactive_wizard
fi

if [[ "$print_deps" -eq 1 ]]; then
  print_cmd_for_family "$family" "$needs_lim" "$build_gtk_appmenu" "$install_humanity"
  exit 0
fi

if [[ "$doctor" -eq 1 ]]; then
  run_doctor
  exit $?
fi

if [[ "$restore_mode" -eq 1 ]]; then
  check_not_root
  r_args=()
  [[ -n "$restore_arg" ]] && r_args+=("$restore_arg")
  [[ "$dry_run" -eq 1 ]] && r_args+=(--dry-run)
  exec "$PROJECT_ROOT/scripts/restore.sh" "${r_args[@]}"
fi

if [[ "$uninstall_system_lim" -eq 1 ]]; then
  check_not_root
  uninstall_system_lim_files "$dry_run"
  exit 0
fi

if [[ "$uninstall_all" -eq 1 ]]; then
  check_not_root
  u_args=()
  [[ "$dry_run" -eq 1 ]] && u_args+=(--dry-run)
  if [[ -f "${XDG_DATA_HOME:-$HOME/.local/share}/unity-ambiance/install-manifest.json" ]]; then
    uninstall_system_lim_files "$dry_run"
    "$PROJECT_ROOT/scripts/uninstall.sh" "${u_args[@]}"
  else
    info "No user-local install manifest found; checking system LIM plugins."
    uninstall_system_lim_files "$dry_run"
  fi
  if [[ -f "${XDG_DATA_HOME:-$HOME/.local/share}/unity-ambiance/localsend-purpose-state.json" && "$dry_run" -eq 0 ]]; then
    python3 "$PROJECT_ROOT/scripts/configure-localsend.py" disable \
      --home "$HOME" --data-home "${XDG_DATA_HOME:-$HOME/.local/share}" || true
  fi
  exit 0
fi

if [[ "$flatpak_gtk" -eq 1 ]]; then
  check_not_root
  command -v flatpak >/dev/null 2>&1 || die "flatpak command not found."
  say "Granting user-local Flatpak apps read-only access to GTK3/GTK4 Unity Ambiance configs"
  flatpak override --user --filesystem=xdg-config/gtk-3.0:ro --filesystem=xdg-config/gtk-4.0:ro
  info "Done. Revert anytime with: ./setup.sh --unflatpak-gtk"
  [[ "${#forward_args[@]}" -eq 0 && "$install_deps" -eq 0 ]] && exit 0
fi

if [[ "$unflatpak_gtk" -eq 1 ]]; then
  check_not_root
  command -v flatpak >/dev/null 2>&1 || die "flatpak command not found."
  say "Reverting user-local Flatpak GTK config overrides"
  flatpak override --user --nofilesystem=xdg-config/gtk-3.0 --nofilesystem=xdg-config/gtk-4.0
  exit 0
fi

if [[ "$tray_icons" -eq 1 && "$no_tray_icons" -eq 1 ]]; then
  die "Cannot pass both --tray-icons and --no-tray-icons."
fi

if [[ "$tray_icons" -eq 1 ]]; then
  check_not_root
  case "$tray_icons_mode" in
    padding|monochrome) ;;
    *) die "--tray-icons mode must be 'padding' or 'monochrome' (got: $tray_icons_mode)" ;;
  esac
  if [[ "${#forward_args[@]}" -eq 0 && "$install_deps" -eq 0 && "$configure_only" -eq 0 && "$install_yaru" -eq 0 && "$install_humanity" -eq 0 && "$build_gtk_appmenu" -eq 0 ]]; then
    say "Enabling optional system tray icon tweak (mode=$tray_icons_mode, padding=${tray_padding}px)"
    python3 "$PROJECT_ROOT/scripts/configure-tray-icons.py" enable \
      --mode "$tray_icons_mode" \
      --padding "$tray_padding" \
      --data-home "${XDG_DATA_HOME:-$HOME/.local/share}" \
      --cache-home "${XDG_CACHE_HOME:-$HOME/.cache}"
    info "Done. Restart Plasma (scripts/restart-plasma.sh) if active tray icons stay cached. Revert anytime with: ./setup.sh --no-tray-icons"
    exit 0
  fi
  if [[ "$configure_only" -eq 0 ]]; then
    forward_args+=("--tray-icons=$tray_icons_mode" "--tray-padding=$tray_padding")
  fi
fi

if [[ "$no_tray_icons" -eq 1 ]]; then
  check_not_root
  if [[ "${#forward_args[@]}" -eq 0 && "$install_deps" -eq 0 && "$configure_only" -eq 0 && "$install_yaru" -eq 0 && "$install_humanity" -eq 0 && "$build_gtk_appmenu" -eq 0 ]]; then
    say "Disabling optional monochrome system tray icon tweak"
    python3 "$PROJECT_ROOT/scripts/configure-tray-icons.py" disable \
      --data-home "${XDG_DATA_HOME:-$HOME/.local/share}" \
      --cache-home "${XDG_CACHE_HOME:-$HOME/.cache}"
    info "Done. Restart Plasma (scripts/restart-plasma.sh) if active tray icons stay cached."
    exit 0
  fi
  if [[ "$configure_only" -eq 0 ]]; then
    forward_args+=(--no-tray-icons)
  fi
fi

apply_localsend_purpose() {
  local ls_args=(--home "$HOME" --data-home "${XDG_DATA_HOME:-$HOME/.local/share}")
  [[ "$localsend_wrapper" -eq 1 ]] && ls_args+=(--create-wrapper)
  case "$localsend_scope" in
    user)
      say "Building & enabling LocalSend KDE Purpose plugin (user-local via QT_PLUGIN_PATH)"
      python3 "$PROJECT_ROOT/scripts/configure-localsend.py" enable --scope user "${ls_args[@]}"
      info "Restart Dolphin ('pkill dolphin') to see Share -> Send with LocalSend."
      ;;
    system)
      local sys_qt_plugins
      sys_qt_plugins="$(detect_sys_qt_plugin_dir)"
      [[ -n "$sys_qt_plugins" ]] || die "Could not detect system Qt6 plugin directory."
      if is_atomic_os; then
        warn "Atomic OS detected: falling back to user-local LocalSend Purpose install."
        python3 "$PROJECT_ROOT/scripts/configure-localsend.py" enable --scope user "${ls_args[@]}"
        return 0
      fi
      say "Building LocalSend KDE Purpose plugin and installing into $sys_qt_plugins/kf6/purpose"
      local built_so
      built_so="$(python3 "$PROJECT_ROOT/scripts/configure-localsend.py" build)"
      [[ -f "$built_so" ]] || die "Built plugin not found: $built_so"
      run_sudo install -Dm644 "$built_so" "$sys_qt_plugins/kf6/purpose/liblocalsendpurpose.so"
      python3 "$PROJECT_ROOT/scripts/configure-localsend.py" finalize --scope system --system-qt-plugin-dir "$sys_qt_plugins" "${ls_args[@]}"
      info "Restart Dolphin ('pkill dolphin') to see Share -> Send with LocalSend."
      ;;
    *)
      die "--localsend-purpose scope must be 'user' or 'system' (got: $localsend_scope)"
      ;;
  esac
}

revert_localsend_purpose() {
  say "Disabling Unity-managed LocalSend KDE Purpose tweak"
  local data="${XDG_DATA_HOME:-$HOME/.local/share}"
  local ls_state="$data/unity-ambiance/localsend-purpose-state.json"
  local sys_qt_plugins
  sys_qt_plugins="$(detect_sys_qt_plugin_dir)"
  if [[ -n "$sys_qt_plugins" && -f "$ls_state" ]]; then
    if python3 - "$ls_state" <<'PY' 2>/dev/null
import json, sys
from pathlib import Path
data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
sys.exit(0 if data.get("installedSystemByUnity") else 1)
PY
    then
      local sys_ls="$sys_qt_plugins/kf6/purpose/liblocalsendpurpose.so"
      if [[ -f "$sys_ls" && ! -w "$sys_ls" ]] && ! is_atomic_os; then
        run_sudo rm -f -- "$sys_ls"
      fi
    fi
  fi
  python3 "$PROJECT_ROOT/scripts/configure-localsend.py" disable --home "$HOME" --data-home "$data"
  info "Restart Dolphin ('pkill dolphin') to refresh Share menu."
}

if [[ "$localsend_purpose" -eq 1 && "$no_localsend_purpose" -eq 1 ]]; then
  die "Cannot pass both --localsend-purpose and --no-localsend-purpose."
fi

if [[ "$localsend_purpose" -eq 1 ]]; then
  check_not_root
  if [[ "${#forward_args[@]}" -eq 0 && "$install_deps" -eq 0 && "$configure_only" -eq 0 && "$install_yaru" -eq 0 && "$install_humanity" -eq 0 && "$build_gtk_appmenu" -eq 0 && "$tray_icons" -eq 0 && "$no_tray_icons" -eq 0 ]]; then
    apply_localsend_purpose
    exit 0
  fi
fi

if [[ "$no_localsend_purpose" -eq 1 ]]; then
  check_not_root
  if [[ "${#forward_args[@]}" -eq 0 && "$install_deps" -eq 0 && "$configure_only" -eq 0 && "$install_yaru" -eq 0 && "$install_humanity" -eq 0 && "$build_gtk_appmenu" -eq 0 && "$tray_icons" -eq 0 && "$no_tray_icons" -eq 0 ]]; then
    revert_localsend_purpose
    exit 0
  fi
fi

check_not_root

if [[ "$configure_only" -eq 1 ]]; then
  # Extract --apply variant (default dark or current scheme) and forward theme flags to apply-theme.sh.
  cfg_variant=""
  cfg_has_base=0
  cfg_accent=""
  cfg_args=()
  i=0
  while [[ "$i" -lt "${#forward_args[@]}" ]]; do
    a="${forward_args[$i]}"
    case "$a" in
      --apply)
        next_a="${forward_args[$((i + 1))]:-}"
        [[ -n "$next_a" && "$next_a" != -* ]] || die "--apply requires dark, light, light-classic, or cream"
        cfg_variant="$next_a"
        i=$((i + 2)) ;;
      --apply=*)
        cfg_variant="${a#*=}"
        i=$((i + 1)) ;;
      --accent)
        next_a="${forward_args[$((i + 1))]:-}"
        [[ -n "$next_a" && "$next_a" != -* ]] || die "--accent requires a colour name or #RRGGBB"
        cfg_accent="$next_a"
        cfg_args+=("$a" "$next_a")
        i=$((i + 2)) ;;
      --accent=*)
        cfg_accent="${a#*=}"
        cfg_args+=("$a")
        i=$((i + 1)) ;;
      --theme-base|--base)
        cfg_has_base=1
        cfg_args+=("$a" "${forward_args[$((i + 1))]:-}")
        i=$((i + 2)) ;;
      --theme-base=*|--base=*)
        cfg_has_base=1
        cfg_args+=("$a")
        i=$((i + 1)) ;;
      light|light-classic|dark|cream|light-pure)
        cfg_variant="$a"
        i=$((i + 1)) ;;
      *)
        cfg_args+=("$a")
        i=$((i + 1)) ;;
    esac
  done
  if [[ "$cfg_has_base" -eq 0 ]]; then
    cur_s="$(python3 "$PROJECT_ROOT/scripts/kde-config-merge.py" get "${XDG_CONFIG_HOME:-$HOME/.config}/kdeglobals" General ColorScheme 2>/dev/null || true)"
    cur_ws="$(python3 "$PROJECT_ROOT/scripts/kde-config-merge.py" get "${XDG_CONFIG_HOME:-$HOME/.config}/kdeglobals" KDE widgetStyle 2>/dev/null || true)"
    if [[ "$cur_s" == Breeze* || "$cur_ws" == "Breeze" ]]; then
      cfg_args=(--theme-base breeze "${cfg_args[@]}")
    fi
  fi
  if [[ -z "$cfg_variant" ]]; then
    cur_s="$(python3 "$PROJECT_ROOT/scripts/kde-config-merge.py" get "${XDG_CONFIG_HOME:-$HOME/.config}/kdeglobals" General ColorScheme 2>/dev/null || true)"
    cur_tb="$(python3 "$PROJECT_ROOT/scripts/kde-config-merge.py" get "${XDG_CONFIG_HOME:-$HOME/.config}/kdecoration_unityambiancerc" Windeco TitleBarStyle 2>/dev/null || true)"
    cur_kv="$(python3 "$PROJECT_ROOT/scripts/kde-config-merge.py" get "${XDG_CONFIG_HOME:-$HOME/.config}/Kvantum/kvantum.kvconfig" General theme 2>/dev/null || true)"
    if [[ "$cur_s" == "BreezeLight" ]]; then
      cfg_variant="light"
    elif [[ "$cur_s" == "BreezeClassic" ]]; then
      cfg_variant="light-classic"
    elif [[ "$cur_s" == "BreezeDark" ]]; then
      cfg_variant="dark"
    elif [[ "$cur_s" == "UnityAmbiance-Cream" || ( "$cur_s" == "UnityAmbiance" && "$cur_tb" == "TitleBarLightCream" ) ]]; then
      cfg_variant="cream"
    elif [[ "$cur_s" == "UnityAmbiance" && "$cur_kv" == "UnityAmbiance-ClassicLight" ]]; then
      cfg_variant="light-classic"
    elif [[ "$cur_s" == "UnityAmbiance" ]]; then
      cfg_variant="light"
    else
      cfg_variant="dark"
    fi
  fi
  "$PROJECT_ROOT/scripts/apply-theme.sh" "$cfg_variant" "${cfg_args[@]}"
  if [[ "$tray_icons" -eq 1 ]]; then
    cfg_tray_args=(enable --mode "$tray_icons_mode" --padding "$tray_padding" --data-home "${XDG_DATA_HOME:-$HOME/.local/share}" --cache-home "${XDG_CACHE_HOME:-$HOME/.cache}")
    if [[ -n "$cfg_accent" ]]; then
      cfg_tray_accent="$(python3 "$PROJECT_ROOT/scripts/apply-accent.py" --check --accent "$cfg_accent" 2>/dev/null || true)"
      if [[ -n "$cfg_tray_accent" ]]; then
        IFS=',' read -r _r _g _b <<<"$cfg_tray_accent"
        cfg_tray_args+=(--accent "$(printf '#%02X%02X%02X' "$_r" "$_g" "$_b")")
      fi
    fi
    python3 "$PROJECT_ROOT/scripts/configure-tray-icons.py" "${cfg_tray_args[@]}"
  elif [[ "$no_tray_icons" -eq 1 ]]; then
    python3 "$PROJECT_ROOT/scripts/configure-tray-icons.py" disable \
      --data-home "${XDG_DATA_HOME:-$HOME/.local/share}" \
      --cache-home "${XDG_CACHE_HOME:-$HOME/.cache}"
  fi
  if [[ "$localsend_purpose" -eq 1 ]]; then
    apply_localsend_purpose
  elif [[ "$no_localsend_purpose" -eq 1 ]]; then
    revert_localsend_purpose
  fi
  qdbus_bin="$(command -v qdbus6 2>/dev/null || command -v qdbus-qt6 2>/dev/null || command -v qdbus 2>/dev/null || true)"
  if [[ -n "$qdbus_bin" && -z "${UNITY_AMBIANCE_SANDBOX:-}" ]]; then
    timeout 5 "$qdbus_bin" org.kde.KWin /KWin reconfigure >/dev/null 2>&1 || true
  fi
  exit 0
fi

# Detect Plasma < 6.3 (no KDecoration3 ABI) BEFORE installing distro deps so
# Plasma 6.0-6.2 cleanly falls back to --globalmenu-only without failing on libkdecorations3-dev.
plasma_ver=""
plasma_has_kdec3=1
for _pf in \
  /usr/lib/*/libPlasma.so.6.* \
  /usr/lib64/libPlasma.so.6.* \
  /usr/lib/libPlasma.so.6.*; do
  if [[ -f "$_pf" ]]; then
    plasma_ver="$(basename -- "$_pf" | grep -oE '6\.[0-9]+(\.[0-9]+)?' | head -n 1 || true)"
    [[ -n "$plasma_ver" ]] && break
  fi
done
if [[ -n "$plasma_ver" ]]; then
  p_maj="${plasma_ver%%.*}"
  p_min="${plasma_ver#*.}"; p_min="${p_min%%.*}"
  if [[ "$p_maj" -eq 6 && "$p_min" -lt 3 ]]; then
    plasma_has_kdec3=0
  fi
fi

effective_deps_lim="$needs_lim"
if [[ "$needs_lim" -eq 1 && "$plasma_has_kdec3" -eq 0 ]]; then
  effective_deps_lim=0
fi

if [[ "$install_deps" -eq 1 ]]; then
  install_deps_for_family "$family" "$effective_deps_lim" "$build_gtk_appmenu"
fi

if [[ "$install_yaru" -eq 1 ]]; then
  install_yaru_icons "$family"
  if [[ "${#forward_args[@]}" -eq 0 && "$install_deps" -eq 0 && "$install_humanity" -eq 0 && "$build_gtk_appmenu" -eq 0 ]]; then
    exit 0
  fi
fi

if [[ "$install_humanity" -eq 1 ]]; then
  install_humanity_icons "$family"
  if [[ "${#forward_args[@]}" -eq 0 && "$install_deps" -eq 0 && "$build_gtk_appmenu" -eq 0 ]]; then
    exit 0
  fi
fi

if [[ "$build_gtk_appmenu" -eq 1 ]] || { [[ "$install_deps" -eq 1 && "$effective_deps_lim" -eq 1 ]]; }; then
  maybe_build_gtk_appmenu
fi

if [[ "$needs_lim" -eq 1 ]]; then
  if [[ -n "${UNITY_AMBIANCE_DECORATION_STAGE:-}" ]]; then
    stage_dir="$UNITY_AMBIANCE_DECORATION_STAGE"
  elif [[ -f "$PROJECT_ROOT/window-decoration/stage/lib/plugins/org.kde.kdecoration3/org.ambiance.unity.decoration.so" || ( -d "$PROJECT_ROOT/window-decoration" && -w "$PROJECT_ROOT/window-decoration" ) ]]; then
    stage_dir="$PROJECT_ROOT/window-decoration/stage"
  else
    stage_dir="${XDG_CACHE_HOME:-$HOME/.cache}/unity-ambiance/stage"
  fi
  export UNITY_AMBIANCE_DECORATION_STAGE="$stage_dir"
  plugin_so="$stage_dir/lib/plugins/org.kde.kdecoration3/org.ambiance.unity.decoration.so"
  neutral_so="$stage_dir/lib/plugins/org.kde.kdecoration3/org.ambiance.unity.neutral.decoration.so"
  kcm_so="$stage_dir/lib/plugins/org.kde.kdecoration3.kcm/unityambiancedecoration_kcm.so"
  gm_qml_so="$stage_dir/lib/qml/org/ambiance/unity/globalmenu/libunityglobalmenuplugin.so"
  gm_qmldir="$stage_dir/lib/qml/org/ambiance/unity/globalmenu/qmldir"

  if [[ "$plasma_has_kdec3" -eq 0 ]]; then
    warn "Detected KDE Plasma $plasma_ver (< 6.3): KDecoration3 LIM decoration requires Plasma 6.3+."
    info "Building Unity Global Menu QML plugin (--globalmenu-only) and continuing without --lim (Aurorae Unity button themes still apply)."
    if [[ ! -f "$gm_qml_so" || "$rebuild_decoration" -eq 1 ]]; then
      "$PROJECT_ROOT/scripts/build-decoration.sh" --stage "$stage_dir" --globalmenu-only --skip-tests || warn "Could not build Unity Global Menu QML plugin."
    fi
    sys_qt_qml="$(detect_sys_qt_qml_dir)"
    if [[ "$no_system_lim" -eq 0 ]] && ! is_atomic_os && [[ -n "$sys_qt_qml" && -f "$gm_qml_so" && -f "$gm_qmldir" ]] && command -v sudo >/dev/null 2>&1; then
      say "Installing Unity Global Menu QML plugin into $sys_qt_qml/org/ambiance/unity/globalmenu"
      run_sudo install -Dm644 "$gm_qml_so" "$sys_qt_qml/org/ambiance/unity/globalmenu/libunityglobalmenuplugin.so"
      run_sudo install -Dm644 "$gm_qmldir" "$sys_qt_qml/org/ambiance/unity/globalmenu/qmldir"
    elif [[ -f "$gm_qml_so" && -f "$gm_qmldir" ]]; then
      _user_qml="${XDG_DATA_HOME:-$HOME/.local/share}/unity-ambiance/qt6/qml/org/ambiance/unity/globalmenu"
      mkdir -p "$_user_qml"
      cp -a -- "$gm_qml_so" "$gm_qmldir" "$_user_qml/"
      info "Installed Unity Global Menu QML plugin user-locally into $_user_qml"
    fi
    filtered_args=()
    for a in "${forward_args[@]}"; do
      [[ "$a" == "--lim" || "$a" == "--rebuild-decoration" ]] && continue
      filtered_args+=("$a")
    done
    forward_args=("${filtered_args[@]}")
  elif [[ "$no_system_lim" -eq 0 ]]; then
    if [[ "$rebuild_decoration" -eq 1 || ! -f "$plugin_so" || ! -f "$neutral_so" || ! -f "$kcm_so" || ! -f "$gm_qml_so" ]]; then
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
    sys_qt_qml="$(detect_sys_qt_qml_dir)"
    if is_atomic_os; then
      warn "Atomic OS detected: skipping write to system plugin dir ($sys_qt_plugins); using user-local plugin path only."
    elif [[ -n "$sys_qt_plugins" ]] && command -v sudo >/dev/null 2>&1; then
      say "Installing project-owned Unity Ambiance decorations into $sys_qt_plugins (required when kwin_wayland has cap_sys_nice)"
      run_sudo install -Dm644 "$plugin_so" "$sys_qt_plugins/org.kde.kdecoration3/org.ambiance.unity.decoration.so"
      if [[ -f "$neutral_so" ]]; then
        run_sudo install -Dm644 "$neutral_so" "$sys_qt_plugins/org.kde.kdecoration3/org.ambiance.unity.neutral.decoration.so"
      fi
      # Clean up obsolete duplicate flat plugin from older versions so System Settings stays clean.
      if [[ -f "$sys_qt_plugins/org.kde.kdecoration3/org.ambiance.unity.flat.decoration.so" ]]; then
        run_sudo rm -f -- "$sys_qt_plugins/org.kde.kdecoration3/org.ambiance.unity.flat.decoration.so"
      fi
      run_sudo install -Dm644 "$kcm_so" "$sys_qt_plugins/org.kde.kdecoration3.kcm/unityambiancedecoration_kcm.so"
      if [[ -n "$sys_qt_qml" && -f "$gm_qml_so" && -f "$gm_qmldir" ]]; then
        say "Installing Unity Global Menu QML plugin into $sys_qt_qml/org/ambiance/unity/globalmenu"
        run_sudo install -Dm644 "$gm_qml_so" "$sys_qt_qml/org/ambiance/unity/globalmenu/libunityglobalmenuplugin.so"
        run_sudo install -Dm644 "$gm_qmldir" "$sys_qt_qml/org/ambiance/unity/globalmenu/qmldir"
      fi
    else
      warn "Could not install into system Qt6 plugin directory (missing dir or sudo); falling back to user-local plugin path only."
    fi
  fi
fi

if [[ "$localsend_purpose" -eq 1 ]]; then
  apply_localsend_purpose
elif [[ "$no_localsend_purpose" -eq 1 ]]; then
  revert_localsend_purpose
fi

exec "$PROJECT_ROOT/scripts/install.sh" "${forward_args[@]}"
