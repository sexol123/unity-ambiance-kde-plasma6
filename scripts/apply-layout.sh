#!/usr/bin/env bash
# Explicitly apply one of the two Unity Ambiance panel layouts through the
# running Plasma Shell scripting API. Backs up the current applet configuration
# first. Never called by install.sh --apply.
# SPDX-License-Identifier: MIT
set -euo pipefail
# shellcheck source=lib.sh
source "$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)/lib.sh"

usage() {
  cat <<'EOF'
Usage: apply-layout.sh unity-classic|ambiance-modern [--no-backup] [--unity-maximized] [--unity-workspaces]

WARNING: this replaces the current Plasma panels and applets using the Plasma
Shell scripting API. It is intentionally a separate, explicit operation.
Backups are stored under kde-backups/YYYY-MM-DD_HH-MM-SS/.

  --unity-maximized   For unity-classic: if Application Title Bar or Window Buttons
                      applet is installed, add it to the top panel and set
                      kwinrc [Windows] BorderlessMaximizedWindows=true.
  --unity-workspaces  Configure KWin 2x2 workspace grid + Expo Grid View and place
                      the Unity Workspace Switcher tile on the dock/panel.
EOF
}

layout=""
no_backup=0
unity_maximized=0
unity_workspaces=0
for arg in "$@"; do
  case "$arg" in
    unity-classic|classic) layout="unity-classic" ;;
    ambiance-modern|modern) layout="ambiance-modern" ;;
    --no-backup) no_backup=1 ;;
    --unity-maximized) unity_maximized=1 ;;
    --unity-workspaces) unity_workspaces=1 ;;
    -h|--help) usage; exit 0 ;;
    *) die "Unknown argument for apply-layout.sh: $arg" ;;
  esac
done
[[ -n "$layout" ]] || { usage >&2; exit 2; }

script_file="$PROJECT_ROOT/layouts/$layout/apply.js"
[[ -f "$script_file" ]] || die "Layout script missing: $script_file"
need_cmd qdbus6

if ! timeout 6 qdbus6 org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript 'print("unity-ambiance-layout-check")' >/dev/null 2>&1; then
  die "Cannot reach the Plasma Shell scripting interface (is a Plasma 6 Wayland/X11 session running?). No layout changes were made."
fi

if [[ "$no_backup" -eq 0 ]]; then
  mapfile -t layout_paths < <(config_paths_for_layout)
  backup_dir="$(create_backup "layout-$layout" "${layout_paths[@]}")"
  log "Backed up current panels to $backup_dir"
else
  backup_dir=""
fi

log "Applying layout: $layout"
# qdbus6 passes the script as one argument; preserve newlines via a file read.
# When Unity Ambiance LIM (--lim) is active in kwinrc, omit the top-panel
# global menu widget so menus live inside window titlebars without duplication.
script_text="$(cat "$script_file")"
if [[ "$layout" == "unity-classic" ]]; then
  deco_lib="$(get_ini "$XDG_CONFIG_HOME/kwinrc" org.kde.kdecoration2 library 2>/dev/null || true)"
  if [[ "$deco_lib" == "org.ambiance.unity.decoration" ]]; then
    script_text="$(printf '%s\n' "$script_text" | grep -v 'org.kde.plasma.appmenu')"
    info "LIM decoration active: omitting top-panel global menu (menus live in titlebars)"
  fi
  if [[ "$unity_maximized" -eq 1 ]]; then
    max_applet=""
    for candidate in com.github.antroids.application-title-bar org.kde.windowbuttons org.kde.plasma.windowbuttons org.kde.windowtitle; do
      if [[ -d "$XDG_DATA_HOME/plasma/plasmoids/$candidate" || -d "/usr/share/plasma/plasmoids/$candidate" ]]; then
        max_applet="$candidate"
        break
      fi
    done
    if [[ -n "$max_applet" ]]; then
      if [[ "$max_applet" == "com.github.antroids.application-title-bar" ]]; then
        max_js="var maxBar = topPanel.addWidget(\"$max_applet\"); maxBar.currentConfigGroup = [\"Appearance\"]; maxBar.writeConfig(\"overrideElementsMaximized\", \"true\"); maxBar.writeConfig(\"widgetElements\", \"windowTitle,spacer\"); maxBar.writeConfig(\"widgetElementsMaximized\", \"windowCloseButton,windowMinimizeButton,windowMaximizeButton,windowTitle\"); maxBar.writeConfig(\"widgetButtonsIconsTheme\", \"2\"); maxBar.writeConfig(\"widgetButtonsAuroraeTheme\", \"UnityAmbiance-Modern\"); maxBar.writeConfig(\"widgetButtonsMargins\", \"2\");"
        script_text="$(printf '%s\n' "$script_text" | sed "s|topPanel.addWidget(\"org.kde.plasma.panelspacer\");|${max_js}\\ntopPanel.addWidget(\"org.kde.plasma.panelspacer\");|")"
      else
        script_text="$(printf '%s\n' "$script_text" | sed "s|topPanel.addWidget(\"org.kde.plasma.panelspacer\");|topPanel.addWidget(\"$max_applet\");\\ntopPanel.addWidget(\"org.kde.plasma.panelspacer\");|")"
      fi
      set_ini "$XDG_CONFIG_HOME/kwinrc" Windows BorderlessMaximizedWindows true
      info "Unity maximized mode enabled ($max_applet + BorderlessMaximizedWindows=true)"
    else
      warn "--unity-maximized requested, but neither Application Title Bar (https://store.kde.org/p/2135509) nor Window Buttons (https://store.kde.org/p/2151931) plasmoid is installed; keeping BorderlessMaximizedWindows unchanged."
    fi
  fi
  if [[ "$unity_workspaces" -eq 1 ]]; then
    "$PROJECT_ROOT/scripts/configure-workspaces.sh" --enable --no-backup
    script_text="$(printf '%s\n' "$script_text" | sed 's|tasks.writeConfig("indicateAudioStreams", "true");|tasks.writeConfig("indicateAudioStreams", "true");\ndock.addWidget("org.ambiance.unity.workspaceswitcher");|')"
    info "Unity Workspace Switcher tile added to left dock (2x2 KWin grid)"
  fi
elif [[ "$unity_workspaces" -eq 1 ]]; then
  "$PROJECT_ROOT/scripts/configure-workspaces.sh" --enable --no-backup
  script_text="$(printf '%s\n' "$script_text" | sed 's|org.kde.plasma.pager|org.ambiance.unity.workspaceswitcher|')"
  info "Unity Workspace Switcher tile enabled on bottom panel (2x2 KWin grid)"
fi
if ! timeout 20 qdbus6 org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript "$script_text" >/dev/null 2>&1; then
  die "Plasma Shell rejected or failed to evaluate the layout script. Backup: ${backup_dir:-none}"
fi
log "Layout '$layout' submitted to Plasma Shell."
if [[ -n "$backup_dir" ]]; then
  info "Rollback panels: scripts/restore.sh $backup_dir (then re-login or restart plasmashell)"
fi
