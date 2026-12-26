#!/usr/bin/env bash
# Explicitly apply one of the two Unity Ambiance panel layouts through the
# running Plasma Shell scripting API. Backs up the current applet configuration
# first. Never called by install.sh --apply.
# SPDX-License-Identifier: MIT
set -euo pipefail
# shellcheck source=lib.sh
_self="${BASH_SOURCE[0]}"; while [[ -L "$_self" ]]; do _d="$(cd -- "$(dirname -- "$_self")" && pwd)"; _self="$(readlink -- "$_self")"; [[ "$_self" != /* ]] && _self="$_d/$_self"; done
source "$(cd -- "$(dirname -- "$_self")" && pwd)/lib.sh"; unset _self _d

usage() {
  cat <<'EOF'
Usage: apply-layout.sh unity-classic|ambiance-modern [options]

WARNING: this replaces the current Plasma panels and applets using the Plasma
Shell scripting API. It is intentionally a separate, explicit operation.
Backups are stored under kde-backups/YYYY-MM-DD_HH-MM-SS/.

Options:
  --menu-mode MODE     Control top-panel Global Menu & titlebar LIM pairing:
                         both      : Global Menu in top panel + LIM in titlebars (Ubuntu Unity hybrid; default)
                         unity-lim : Always-on LIM in titlebars + Unity Global Menu ONLY on maximized/fullscreen windows
                         global    : Global Menu in top panel only (hides LIM in titlebars)
                         lim       : LIM in titlebars only (omits top-panel Global Menu)
                         none      : Standard in-window menus (no Global Menu, hides LIM)
                         auto      : Same as 'both' (keeps Ubuntu Global Menu on top panel)
  --global-menu-visibility MODE
                       Top-panel Unity Global Menu visibility:
                         always (0), maximized (1), hover (2), maximized-hover (3).
  --unity-maximized    For unity-classic: integrate Application Title Bar (or Window
                       Buttons) in the top panel BEFORE Global Menu (matching
                       configs/application-title-bar.cfg) and enable
                       kwinrc [Windows] BorderlessMaximizedWindows=true.
  --theme-base BASE    Base visual theme: ambiance (default) or breeze (alias: --base).
  --button-style STYLE Top-bar maximized button theme: modern (default), unity7/classic,
                       or breeze (native KDE Breeze buttons).
  --no-button-accent   Use Neutral (no accent color) top-bar maximized buttons.
  --unity-workspaces   Configure KWin 2x2 workspace grid + Expo Grid View and place
                       the Unity Workspace Switcher tile on the dock/panel.
  --dock-size PX       Left dock width for unity-classic (40-64, default 52).
  --no-backup          Skip creating a panel backup.
  -h, --help           Show this help.
EOF
}

layout=""
theme_base="ambiance"
no_backup=0
unity_maximized=0
unity_workspaces=0
menu_mode="auto"
global_menu_visibility=""
button_style="auto"
no_button_accent=0
dock_size="52"

while [[ $# -gt 0 ]]; do
  case "$1" in
    unity-classic|classic) layout="unity-classic"; shift ;;
    ambiance-modern|modern) layout="ambiance-modern"; shift ;;
    --theme-base|--base)
      [[ $# -ge 2 && "$2" != -* ]] || die "$1 requires ambiance or breeze"
      theme_base="$2"; shift 2 ;;
    --theme-base=*|--base=*)
      theme_base="${1#*=}"; shift ;;
    --menu-mode)
      [[ $# -ge 2 && "$2" != -* ]] || die "--menu-mode requires auto, both, unity-lim, global, lim, or none"
      menu_mode="$2"; shift 2 ;;
    --menu-mode=*)
      menu_mode="${1#*=}"; shift ;;
    --global-menu-visibility|--global-menu-mode)
      [[ $# -ge 2 && "$2" != -* ]] || die "$1 requires always, maximized, hover, or maximized-hover"
      global_menu_visibility="$2"; shift 2 ;;
    --global-menu-visibility=*|--global-menu-mode=*)
      global_menu_visibility="${1#*=}"; shift ;;
    --button-style|--buttons)
      [[ $# -ge 2 && "$2" != -* ]] || die "$1 requires auto, modern, unity7, or breeze"
      button_style="$2"; shift 2 ;;
    --button-style=*|--buttons=*)
      button_style="${1#*=}"; shift ;;
    --no-button-accent|--neutral-buttons)
      no_button_accent=1; shift ;;
    --no-backup) no_backup=1; shift ;;
    --unity-maximized) unity_maximized=1; shift ;;
    --unity-workspaces) unity_workspaces=1; shift ;;
    --dock-size)
      [[ $# -ge 2 && "$2" =~ ^[0-9]+$ ]] || die "--dock-size requires an integer (40-64)"
      dock_size="$2"; shift 2 ;;
    --dock-size=*)
      dock_size="${1#*=}"; shift ;;
    -h|--help) usage; exit 0 ;;
    *) die "Unknown argument for apply-layout.sh: $1" ;;
  esac
done
[[ -n "$layout" ]] || { usage >&2; exit 2; }
[[ "$dock_size" =~ ^[0-9]+$ ]] && (( dock_size >= 40 && dock_size <= 64 )) || die "--dock-size must be 40..64 (got: $dock_size)"

case "$menu_mode" in
  auto|both|global|lim|none) ;;
  unity-lim|lim-maximized|hybrid)
    menu_mode="unity-lim"
    [[ -z "$global_menu_visibility" ]] && global_menu_visibility="maximized"
    ;;
  *) die "--menu-mode must be auto, both, unity-lim, global, lim, or none (got: $menu_mode)" ;;
esac

vis_code=""
case "$global_menu_visibility" in
  "") ;;
  always) vis_code="0" ;;
  maximized) vis_code="1" ;;
  hover) vis_code="2" ;;
  maximized-hover) vis_code="3" ;;
  *) die "--global-menu-visibility must be always, maximized, hover, or maximized-hover (got: $global_menu_visibility)" ;;
esac

case "$theme_base" in
  ambiance|unity) theme_base="ambiance" ;;
  breeze|kde|kde-breeze) theme_base="breeze" ;;
  *) die "--theme-base must be 'ambiance' or 'breeze' (got: $theme_base)" ;;
esac

case "$button_style" in
  auto)
    if [[ "$theme_base" == "breeze" ]]; then
      button_style="breeze"
    else
      button_style="modern"
    fi
    ;;
esac

topbar_btn_mode="aurorae"
aurorae_base="UnityAmbiance-Modern"
case "$button_style" in
  modern|flat|yaru) aurorae_base="UnityAmbiance-Modern" ;;
  classic|unity7|unity) aurorae_base="UnityAmbiance" ;;
  breeze|kde) topbar_btn_mode="breeze" ;;
  *) die "--button-style must be auto, modern, unity7, or breeze (got: $button_style)" ;;
esac
aurorae_theme="$aurorae_base"
if [[ "$no_button_accent" -eq 1 ]]; then
  aurorae_theme="${aurorae_base}-Neutral"
fi

script_file="$PROJECT_ROOT/layouts/$layout/apply.js"
[[ -f "$script_file" ]] || die "Layout script missing: $script_file"
QDBUS_BIN="$(detect_qdbus || true)"
[[ -n "$QDBUS_BIN" ]] || die "Required command not found: qdbus6 (or qdbus-qt6 / qdbus)"

if ! timeout 6 "$QDBUS_BIN" org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript 'print("unity-ambiance-layout-check")' >/dev/null 2>&1; then
  die "Cannot reach the Plasma Shell scripting interface (is a Plasma 6 Wayland/X11 session running?). No layout changes were made."
fi

if [[ "$no_backup" -eq 0 ]]; then
  mapfile -t layout_paths < <(config_paths_for_layout)
  backup_dir="$(create_backup "layout-$layout" "${layout_paths[@]}")"
  log "Backed up current panels to $backup_dir"
else
  backup_dir=""
fi

log "Applying layout: $layout (menu-mode=$menu_mode)"
script_text="$(cat "$script_file")"

if [[ "$layout" == "unity-classic" ]]; then
  if [[ "$theme_base" == "breeze" ]]; then
    script_text="${script_text/dash.writeConfig(\"icon\", \"start-here\");/dash.writeConfig(\"icon\", \"start-here-kde-plasma\");}"
  fi
  if [[ "$dock_size" =~ ^[0-9]+$ ]] && (( dock_size >= 40 && dock_size <= 64 )); then
    script_text="${script_text/dock.height = 52;/dock.height = ${dock_size};}"
  fi
  # Resolve whether top-panel Global Menu should be included.
  # By default (auto / both / global) we include org.ambiance.unity.globalmenu
  # (falling back to org.kde.plasma.appmenu if not installed) so all visibility
  # modes (always, maximized, hover, maximized-hover) work consistently.
  include_global_menu=1
  if [[ "$menu_mode" == "lim" || "$menu_mode" == "none" ]]; then
    include_global_menu=0
  fi

  if [[ "$include_global_menu" -eq 0 ]]; then
    script_text="$(printf '%s\n' "$script_text" | grep -v 'org.kde.plasma.appmenu' | grep -v 'appmenu\.')"
    info "Menu mode '$menu_mode': omitting top-panel Global Menu"
  else
    has_unity_gm=0
    if [[ -d "$XDG_DATA_HOME/plasma/plasmoids/org.ambiance.unity.globalmenu" || -d "/usr/share/plasma/plasmoids/org.ambiance.unity.globalmenu" ]]; then
      has_unity_gm=1
    fi
    if [[ "$has_unity_gm" -eq 1 ]]; then
      gm_js="var appmenu = topPanel.addWidget(\"org.ambiance.unity.globalmenu\");
appmenu.currentConfigGroup = [\"Appearance\"];
appmenu.writeConfig(\"compactView\", false);
appmenu.writeConfig(\"visibilityMode\", ${vis_code:-0});"
      script_text="$("$PYTHON_BIN" -c 'import sys
old = """var appmenu = topPanel.addWidget("org.kde.plasma.appmenu");
appmenu.currentConfigGroup = ["Appearance"];
appmenu.writeConfig("compactView", "false");"""
print(sys.argv[1].replace(old, sys.argv[2]))' "$script_text" "$gm_js")"
      info "Top-panel Global Menu enabled (org.ambiance.unity.globalmenu, visibility=${global_menu_visibility:-always})"
    else
      info "Top-panel Global Menu enabled (org.kde.plasma.appmenu, horizontal Ubuntu bar)"
    fi
  fi

  # Place Application Title Bar / Window Buttons BEFORE Global Menu on the top panel
  # (matching Ubuntu Unity: [Close Min Max Title] [File Edit View ...] [Spacer] [Tray] [Clock]).
  max_applet=""
  for candidate in com.github.antroids.application-title-bar org.kde.windowbuttons org.kde.plasma.windowbuttons org.kde.windowtitle; do
    if [[ -d "$XDG_DATA_HOME/plasma/plasmoids/$candidate" || -d "/usr/share/plasma/plasmoids/$candidate" ]]; then
      max_applet="$candidate"
      break
    fi
  done

  if [[ "$unity_maximized" -eq 1 || -n "$max_applet" ]]; then
    if [[ -n "$max_applet" ]]; then
      if [[ "$max_applet" == "com.github.antroids.application-title-bar" ]]; then
        if [[ "$topbar_btn_mode" == "breeze" || "$theme_base" == "breeze" ]]; then
          tb_icons_theme="1"
          tb_aurorae=""
          tb_label="Breeze"
        else
          tb_icons_theme="2"
          tb_aurorae="$aurorae_theme"
          tb_label="$aurorae_theme"
        fi
        max_js="var maxBar = topPanel.addWidget(\"com.github.antroids.application-title-bar\");
maxBar.currentConfigGroup = [\"Appearance\"];
maxBar.writeConfig(\"overrideElementsMaximized\", \"true\");
maxBar.writeConfig(\"widgetElements\", \"windowTitle,spacer\");
maxBar.writeConfig(\"widgetElementsMaximized\", \"windowCloseButton,windowMinimizeButton,windowMaximizeButton,windowTitle\");
maxBar.writeConfig(\"widgetButtonsIconsTheme\", \"${tb_icons_theme}\");
maxBar.writeConfig(\"widgetButtonsAuroraeTheme\", \"${tb_aurorae}\");
maxBar.writeConfig(\"widgetButtonsMargins\", \"0\");
maxBar.writeConfig(\"widgetMargins\", \"1\");
maxBar.writeConfig(\"widgetSpacing\", \"0\");
maxBar.writeConfig(\"windowTitleSource\", \"2\");
maxBar.writeConfig(\"windowTitleSourceMaximized\", \"2\");
maxBar.writeConfig(\"windowTitleFontBold\", \"true\");
maxBar.writeConfig(\"windowTitleFontSize\", \"11\");
maxBar.writeConfig(\"windowTitleMarginsLeft\", \"10\");
maxBar.writeConfig(\"windowTitleMarginsRight\", \"10\");
maxBar.writeConfig(\"windowTitleUndefined\", \"Plasma\");
maxBar.writeConfig(\"windowTitleDragEnabled\", \"true\");
maxBar.writeConfig(\"windowTitleDragOnlyMaximized\", \"true\");"
      else
        tb_label="default"
        max_js="topPanel.addWidget(\"${max_applet}\");"
      fi
      script_text="$("$PYTHON_BIN" -c 'import sys; s = sys.argv[1].replace("// __UNITY_TITLEBAR_SLOT__", sys.argv[2]); print(s)' "$script_text" "$max_js")"
      if [[ "$unity_maximized" -eq 1 ]]; then
        set_ini "$XDG_CONFIG_HOME/kwinrc" Windows BorderlessMaximizedWindows true
        info "Unity maximized mode enabled ($max_applet + $tb_label + BorderlessMaximizedWindows=true)"
      else
        info "Detected $max_applet: added to top panel with $tb_label buttons"
      fi
    elif [[ "$unity_maximized" -eq 1 ]]; then
      warn "--unity-maximized requested, but neither Application Title Bar (https://store.kde.org/p/2135509) nor Window Buttons (https://store.kde.org/p/2151931) plasmoid is installed; keeping BorderlessMaximizedWindows unchanged."
    fi
  fi

  if [[ "$unity_workspaces" -eq 1 ]]; then
    "$PROJECT_ROOT/scripts/configure-workspaces.sh" --enable --no-backup
    if [[ "$theme_base" == "breeze" ]]; then
      script_text="$(printf '%s\n' "$script_text" | sed 's|tasks.writeConfig("indicateAudioStreams", "true");|tasks.writeConfig("indicateAudioStreams", "true");\nvar ws = dock.addWidget("org.ambiance.unity.workspaceswitcher"); ws.currentConfigGroup = ["General"]; ws.writeConfig("tileStyle", 5);|')"
    else
      script_text="$(printf '%s\n' "$script_text" | sed 's|tasks.writeConfig("indicateAudioStreams", "true");|tasks.writeConfig("indicateAudioStreams", "true");\ndock.addWidget("org.ambiance.unity.workspaceswitcher");|')"
    fi
    info "Unity Workspace Switcher tile added to left dock (2x2 KWin grid)"
  fi
  if [[ -d "$XDG_DATA_HOME/plasma/plasmoids/org.ambiance.unity.session" || -d "/usr/share/plasma/plasmoids/org.ambiance.unity.session" ]]; then
    script_text="${script_text}
topPanel.addWidget(\"org.ambiance.unity.session\");"
    info "Unity Session Indicator added to top panel"
  fi
elif [[ "$unity_workspaces" -eq 1 ]]; then
  "$PROJECT_ROOT/scripts/configure-workspaces.sh" --enable --no-backup
  if [[ "$theme_base" == "breeze" ]]; then
    script_text="$(printf '%s\n' "$script_text" | sed 's|panel.addWidget("org.kde.plasma.pager");|var ws = panel.addWidget("org.ambiance.unity.workspaceswitcher"); ws.currentConfigGroup = ["General"]; ws.writeConfig("tileStyle", 5);|; s|org.kde.plasma.pager|org.ambiance.unity.workspaceswitcher|')"
  else
    script_text="$(printf '%s\n' "$script_text" | sed 's|org.kde.plasma.pager|org.ambiance.unity.workspaceswitcher|')"
  fi
  info "Unity Workspace Switcher tile enabled on bottom panel (2x2 KWin grid)"
fi
if [[ "$layout" == "ambiance-modern" ]] && [[ -d "$XDG_DATA_HOME/plasma/plasmoids/org.ambiance.unity.session" || -d "/usr/share/plasma/plasmoids/org.ambiance.unity.session" ]]; then
  script_text="$(printf '%s\n' "$script_text" | sed 's|panel.addWidget("org.kde.plasma.showdesktop");|panel.addWidget("org.ambiance.unity.session");\npanel.addWidget("org.kde.plasma.showdesktop");|')"
  info "Unity Session Indicator added to bottom panel"
fi

if ! timeout 20 "$QDBUS_BIN" org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript "$script_text" >/dev/null 2>&1; then
  die "Plasma Shell rejected or failed to evaluate the layout script. Backup: ${backup_dir:-none}"
fi
log "Layout '$layout' submitted to Plasma Shell."
if [[ -n "$backup_dir" ]]; then
  info "Rollback panels: scripts/restore.sh $backup_dir (then re-login or restart plasmashell)"
fi
