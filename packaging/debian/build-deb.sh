#!/usr/bin/env bash
# Build a binary Debian package (.deb) for Unity Ambiance theme assets.
# Never uses sudo and never writes outside the project / specified output dir.
# SPDX-License-Identifier: MIT
set -euo pipefail

_self="${BASH_SOURCE[0]}"; while [[ -L "$_self" ]]; do _d="$(cd -- "$(dirname -- "$_self")" && pwd)"; _self="$(readlink -- "$_self")"; [[ "$_self" != /* ]] && _self="$_d/$_self"; done
PROJECT_ROOT="$(cd -- "$(dirname -- "$_self")/../.." && pwd)"
unset _self _d
# shellcheck source=../../scripts/lib.sh
source "$PROJECT_ROOT/scripts/lib.sh"

out_dir="$PROJECT_ROOT/packaging/dist"
while [[ $# -gt 0 ]]; do
  case "$1" in
    --out-dir)
      [[ $# -ge 2 ]] || die "--out-dir requires a directory"
      out_dir="$2"; shift 2 ;;
    -h|--help)
      cat <<'EOF'
Usage: build-deb.sh [--out-dir DIR]

Builds unity-ambiance-plasma6_<VERSION>_all.deb into DIR (default: packaging/dist).
Does not require root and does not install anything on the host.
EOF
      exit 0 ;;
    *) die "Unknown option: $1" ;;
  esac
done

need_cmd dpkg-deb

for req in \
  "$PROJECT_ROOT/colors/UnityAmbiance.colors" \
  "$PROJECT_ROOT/colors/UnityAmbiance-Dark.colors" \
  "$PROJECT_ROOT/colors/UnityAmbiance-Cream.colors" \
  "$PROJECT_ROOT/plasma/UnityAmbiance6/metadata.json" \
  "$PROJECT_ROOT/plasma/UnityAmbiance6-Dark/metadata.json" \
  "$PROJECT_ROOT/plasma/UnityAmbiance6-Classic/metadata.json" \
  "$PROJECT_ROOT/plasma/UnityAmbiance6-Classic-Dark/metadata.json" \
  "$PROJECT_ROOT/look-and-feel/org.ambiance.unity.desktop/metadata.json" \
  "$PROJECT_ROOT/look-and-feel/org.ambiance.unitydark.desktop/metadata.json" \
  "$PROJECT_ROOT/look-and-feel/org.ambiance.unityclassic.desktop/metadata.json" \
  "$PROJECT_ROOT/look-and-feel/org.ambiance.unityclassicdark.desktop/metadata.json" \
  "$PROJECT_ROOT/plasmoids/org.ambiance.unity.workspaceswitcher/metadata.json" \
  "$PROJECT_ROOT/plasmoids/org.ambiance.unity.globalmenu/metadata.json" \
  "$PROJECT_ROOT/plasmoids/org.ambiance.unity.session/metadata.json" \
  "$PROJECT_ROOT/layouts/unity-classic/metadata.json" \
  "$PROJECT_ROOT/layouts/ubuntu-modern/metadata.json" \
  "$PROJECT_ROOT/layouts/ambiance-modern/metadata.json" \
  "$PROJECT_ROOT/wallpapers/UnityAmbiance/metadata.json" \
  "$PROJECT_ROOT/wallpapers/UnityAmbiance-Dark/metadata.json" \
  "$PROJECT_ROOT/kvantum/UnityAmbiance/UnityAmbiance.kvconfig" \
  "$PROJECT_ROOT/kvantum/UnityAmbiance-Dark/UnityAmbiance-Dark.kvconfig" \
  "$PROJECT_ROOT/kvantum/UnityAmbiance-ClassicLight/UnityAmbiance-ClassicLight.kvconfig" \
  "$PROJECT_ROOT/kvantum/UnityAmbiance-Cream/UnityAmbiance-Cream.kvconfig" \
  "$PROJECT_ROOT/icons/UnityAmbiance/index.theme" \
  "$PROJECT_ROOT/icons/UnityAmbiance-Dark/index.theme" \
  "$PROJECT_ROOT/aurorae/UnityAmbiance/close.svg" \
  "$PROJECT_ROOT/aurorae/UnityAmbiance-Modern/close.svg" \
  "$PROJECT_ROOT/aurorae/UnityAmbiance-Neutral/close.svg" \
  "$PROJECT_ROOT/aurorae/UnityAmbiance-Modern-Neutral/close.svg" \
  "$PROJECT_ROOT/gtk/themes/UnityAmbiance/gtk-3.0.css" \
  "$PROJECT_ROOT/gtk/themes/UnityAmbiance-Dark/gtk-4.0.css" \
  "$PROJECT_ROOT/gtk/themes/UnityAmbiance-ClassicLight/gtk-3.0.css" \
  "$PROJECT_ROOT/gtk/themes/UnityAmbiance-ClassicLight/gtk-4.0.css" \
  "$PROJECT_ROOT/gtk/themes/UnityAmbiance-Cream/gtk-3.0.css" \
  "$PROJECT_ROOT/gtk/themes/UnityAmbiance-Cream/gtk-4.0.css" \
  "$PROJECT_ROOT/gtk/themes/UnityBreeze/gtk-3.0.css" \
  "$PROJECT_ROOT/gtk/themes/UnityBreeze/gtk-4.0.css" \
  "$PROJECT_ROOT/gtk/themes/UnityBreeze-Dark/gtk-3.0.css" \
  "$PROJECT_ROOT/gtk/themes/UnityBreeze-Dark/gtk-4.0.css" \
  "$PROJECT_ROOT/gtk/themes/UnityBreeze-ClassicLight/gtk-3.0.css" \
  "$PROJECT_ROOT/gtk/themes/UnityBreeze-ClassicLight/gtk-4.0.css"; do
  [[ -e "$req" ]] || die "Required build artifact missing: $req (run ./scripts/build.sh first)"
done

pkg_stage="$(mktemp -d "${TMPDIR:-/tmp}/unity-ambiance-deb.XXXXXX")"
trap 'rm -rf -- "$pkg_stage"' EXIT

share="$pkg_stage/usr/share"
mkdir -p \
  "$pkg_stage/DEBIAN" \
  "$share/color-schemes" \
  "$share/plasma/desktoptheme" \
  "$share/plasma/look-and-feel" \
  "$share/plasma/layout-templates" \
  "$share/plasma/plasmoids" \
  "$share/wallpapers" \
  "$share/icons" \
  "$share/aurorae/themes" \
  "$share/Kvantum" \
  "$share/unity-ambiance/gtk" \
  "$share/doc/unity-ambiance-plasma6"

cp -a -- "$PROJECT_ROOT/colors/UnityAmbiance.colors" "$share/color-schemes/"
cp -a -- "$PROJECT_ROOT/colors/UnityAmbiance-Dark.colors" "$share/color-schemes/"
cp -a -- "$PROJECT_ROOT/colors/UnityAmbiance-Cream.colors" "$share/color-schemes/"

cp -a -- "$PROJECT_ROOT/plasma/UnityAmbiance6" "$share/plasma/desktoptheme/"
cp -a -- "$PROJECT_ROOT/plasma/UnityAmbiance6-Dark" "$share/plasma/desktoptheme/"
cp -a -- "$PROJECT_ROOT/plasma/UnityAmbiance6-Classic" "$share/plasma/desktoptheme/"
cp -a -- "$PROJECT_ROOT/plasma/UnityAmbiance6-Classic-Dark" "$share/plasma/desktoptheme/"

cp -a -- "$PROJECT_ROOT/look-and-feel/org.ambiance.unity.desktop" "$share/plasma/look-and-feel/"
cp -a -- "$PROJECT_ROOT/look-and-feel/org.ambiance.unitydark.desktop" "$share/plasma/look-and-feel/"
cp -a -- "$PROJECT_ROOT/look-and-feel/org.ambiance.unityclassic.desktop" "$share/plasma/look-and-feel/"
cp -a -- "$PROJECT_ROOT/look-and-feel/org.ambiance.unityclassicdark.desktop" "$share/plasma/look-and-feel/"

cp -a -- "$PROJECT_ROOT/plasmoids/org.ambiance.unity.workspaceswitcher" "$share/plasma/plasmoids/"
cp -a -- "$PROJECT_ROOT/plasmoids/org.ambiance.unity.globalmenu" "$share/plasma/plasmoids/"
cp -a -- "$PROJECT_ROOT/plasmoids/org.ambiance.unity.session" "$share/plasma/plasmoids/"

cp -a -- "$PROJECT_ROOT/layouts/unity-classic" "$share/plasma/layout-templates/org.ambiance.unity.classic"
cp -a -- "$PROJECT_ROOT/layouts/ubuntu-modern" "$share/plasma/layout-templates/org.ambiance.ubuntu.modern"
cp -a -- "$PROJECT_ROOT/layouts/ambiance-modern" "$share/plasma/layout-templates/org.ambiance.modern"

cp -a -- "$PROJECT_ROOT/wallpapers/UnityAmbiance" "$share/wallpapers/"
cp -a -- "$PROJECT_ROOT/wallpapers/UnityAmbiance-Dark" "$share/wallpapers/"

cp -a -- "$PROJECT_ROOT/kvantum/UnityAmbiance" "$share/Kvantum/"
cp -a -- "$PROJECT_ROOT/kvantum/UnityAmbiance-Dark" "$share/Kvantum/"
cp -a -- "$PROJECT_ROOT/kvantum/UnityAmbiance-ClassicLight" "$share/Kvantum/"
cp -a -- "$PROJECT_ROOT/kvantum/UnityAmbiance-Cream" "$share/Kvantum/"

cp -a -- "$PROJECT_ROOT/icons/UnityAmbiance" "$share/icons/"
cp -a -- "$PROJECT_ROOT/icons/UnityAmbiance-Dark" "$share/icons/"

cp -a -- "$PROJECT_ROOT/aurorae/UnityAmbiance" "$share/aurorae/themes/"
cp -a -- "$PROJECT_ROOT/aurorae/UnityAmbiance-Modern" "$share/aurorae/themes/"
cp -a -- "$PROJECT_ROOT/aurorae/UnityAmbiance-Neutral" "$share/aurorae/themes/"
cp -a -- "$PROJECT_ROOT/aurorae/UnityAmbiance-Modern-Neutral" "$share/aurorae/themes/"

cp -a -- "$PROJECT_ROOT/gtk/themes/UnityAmbiance" "$share/unity-ambiance/gtk/"
cp -a -- "$PROJECT_ROOT/gtk/themes/UnityAmbiance-Dark" "$share/unity-ambiance/gtk/"
cp -a -- "$PROJECT_ROOT/gtk/themes/UnityAmbiance-ClassicLight" "$share/unity-ambiance/gtk/"
cp -a -- "$PROJECT_ROOT/gtk/themes/UnityAmbiance-Cream" "$share/unity-ambiance/gtk/"
cp -a -- "$PROJECT_ROOT/gtk/themes/UnityBreeze" "$share/unity-ambiance/gtk/"
cp -a -- "$PROJECT_ROOT/gtk/themes/UnityBreeze-Dark" "$share/unity-ambiance/gtk/"
cp -a -- "$PROJECT_ROOT/gtk/themes/UnityBreeze-ClassicLight" "$share/unity-ambiance/gtk/"

cp -a -- "$PROJECT_ROOT/README.md" "$share/doc/unity-ambiance-plasma6/README.md"
cp -a -- "$PROJECT_ROOT/LICENSE" "$share/doc/unity-ambiance-plasma6/LICENSE"
cp -a -- "$PROJECT_ROOT/THIRD_PARTY.md" "$share/doc/unity-ambiance-plasma6/THIRD_PARTY.md"
cp -a -- "$PROJECT_ROOT/kvantum/NOTICE.md" "$share/doc/unity-ambiance-plasma6/NOTICE-kvantum.md"
if [[ -f "$PROJECT_ROOT/configs/application-title-bar.cfg" ]]; then
  cp -a -- "$PROJECT_ROOT/configs/application-title-bar.cfg" "$share/doc/unity-ambiance-plasma6/application-title-bar.cfg"
fi

installed_size="$(du -sk "$pkg_stage/usr" | awk '{print $1}')"
sed "s/@VERSION@/$VERSION/g" "$PROJECT_ROOT/packaging/debian/control.in" > "$pkg_stage/DEBIAN/control"
printf 'Installed-Size: %s\n' "$installed_size" >> "$pkg_stage/DEBIAN/control"
chmod 0755 "$pkg_stage/DEBIAN"
chmod 0644 "$pkg_stage/DEBIAN/control"
find "$pkg_stage/usr" -type d -exec chmod 0755 {} +
find "$pkg_stage/usr" -type f -exec chmod 0644 {} +

mkdir -p "$out_dir"
deb_path="$out_dir/unity-ambiance-plasma6_${VERSION}_all.deb"
if dpkg-deb --help 2>&1 | grep -q -- '--root-owner-group'; then
  dpkg-deb --root-owner-group --build "$pkg_stage" "$deb_path" >/dev/null
else
  dpkg-deb --build "$pkg_stage" "$deb_path" >/dev/null
fi

log "Built Debian package: $deb_path"
