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
Usage: apply-layout.sh unity-classic|ubuntu-modern|ambiance-modern [options]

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
  --button-position SIDE
                       Window control side: auto (default: right for ubuntu-modern /
                       ambiance-modern, left for unity-classic), left, or right.
  --no-button-accent   Use Neutral (no accent color) top-bar maximized buttons.
  --unity-workspaces   Configure KWin 2x2 workspace grid + Expo Grid View and place
                       the Unity Workspace Switcher tile on the dock/panel.
  --dock-size PX       Left dock width for unity-classic / ubuntu-modern (40-64).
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
button_position="auto"
no_button_accent=0
dock_size="52"
explicit_dock_size=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    unity-classic|classic) layout="unity-classic"; shift ;;
    ubuntu-modern|ubuntu) layout="ubuntu-modern"; shift ;;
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
    --button-position|--button-pos)
      [[ $# -ge 2 && "$2" != -* ]] || die "$1 requires auto, left, or right"
      button_position="$2"; shift 2 ;;
    --button-position=*|--button-pos=*)
      button_position="${1#*=}"; shift ;;
    --no-button-accent|--neutral-buttons)
      no_button_accent=1; shift ;;
    --no-backup) no_backup=1; shift ;;
    --unity-maximized) unity_maximized=1; shift ;;
    --unity-workspaces) unity_workspaces=1; shift ;;
    --dock-size)
      [[ $# -ge 2 && "$2" =~ ^[0-9]+$ ]] || die "--dock-size requires an integer (40-64)"
      dock_size="$2"; explicit_dock_size=1; shift 2 ;;
    --dock-size=*)
      dock_size="${1#*=}"; explicit_dock_size=1; shift ;;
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

case "$button_position" in
  auto)
    if [[ "$layout" == "ubuntu-modern" || "$layout" == "ambiance-modern" ]]; then
      button_position="right"
    else
      button_position="left"
    fi
    ;;
  left|right) ;;
  *) die "--button-position must be auto, left, or right (got: $button_position)" ;;
esac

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
preserved_state_json='{"launchers": [], "applets": []}'
if [[ -f "$XDG_CONFIG_HOME/plasma-org.kde.plasma.desktop-appletsrc" ]]; then
  preserved_state_json="$("$PYTHON_BIN" - "$XDG_CONFIG_HOME/plasma-org.kde.plasma.desktop-appletsrc" "$STATE_DIR/pinned-launchers.json" "$STATE_DIR/preserved-applets.json" <<'PY'
import json, re, sys
from pathlib import Path

MANAGED_PLUGINS = {
    "org.kde.plasma.kickerdash",
    "org.kde.plasma.kickoff",
    "org.kde.plasma.kicker",
    "org.kde.plasma.icontasks",
    "org.kde.plasma.taskmanager",
    "org.kde.plasma.pager",
    "org.ambiance.unity.workspaceswitcher",
    "org.kde.plasma.appmenu",
    "org.ambiance.unity.globalmenu",
    "com.github.antroids.application-title-bar",
    "org.kde.windowbuttons",
    "org.kde.plasma.windowbuttons",
    "org.kde.windowtitle",
    "org.kde.plasma.panelspacer",
    "org.kde.plasma.systemtray",
    "org.kde.plasma.digitalclock",
    "org.ambiance.unity.session",
    "org.kde.plasma.showdesktop",
    "org.kde.plasma.marginsseparator",
}

appletsrc = Path(sys.argv[1])
launchers_cache = Path(sys.argv[2])
applets_cache = Path(sys.argv[3])
lines = appletsrc.read_text(encoding="utf-8", errors="replace").splitlines()

sections: dict[str, list[tuple[str, str]]] = {}
cur = ""
for raw in lines:
    st = raw.strip()
    if st.startswith("[") and st.endswith("]"):
        cur = st
        sections.setdefault(cur, [])
        continue
    if cur and "=" in raw and not st.startswith(("#", ";")):
        k, v = raw.split("=", 1)
        sections[cur].append((k.strip(), v.strip()))

def sec_dict(name: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for k, v in sections.get(name, []):
        out[k] = v
    return out

# 1. Extract pinned taskbar launchers
found_launchers: list[str] = []
task_prefixes = set()
for sname, pairs in sections.items():
    if re.match(r"^\[Containments\]\[\d+\]\[Applets\]\[\d+\]$", sname):
        if dict(pairs).get("plugin") in ("org.kde.plasma.icontasks", "org.kde.plasma.taskmanager"):
            task_prefixes.add(sname[:-1] + "][")

for suffix in ("Configuration][General]", "Configuration]"):
    if found_launchers:
        break
    for pfx in sorted(task_prefixes):
        kv = sec_dict(pfx + suffix)
        if kv.get("launchers"):
            items = [x.strip() for x in kv["launchers"].split(",") if x.strip()]
            if items:
                found_launchers = items
                break

if not found_launchers and launchers_cache.is_file():
    try:
        cached = json.loads(launchers_cache.read_text(encoding="utf-8"))
        if isinstance(cached, list) and all(isinstance(x, str) and x.strip() for x in cached):
            found_launchers = [x.strip() for x in cached]
    except Exception:
        pass
elif found_launchers:
    try:
        launchers_cache.parent.mkdir(parents=True, exist_ok=True)
        launchers_cache.write_text(json.dumps(found_launchers, indent=2) + "\n", encoding="utf-8")
    except OSError:
        pass

# 2. Extract custom user panel applets and their configuration groups
panel_locations: dict[str, str] = {}
panel_orders: dict[str, list[str]] = {}
panel_applets: dict[str, dict[str, str]] = {}

for sname in sections:
    cm = re.match(r"^\[Containments\]\[(\d+)\]$", sname)
    if cm:
        cid = cm.group(1)
        kv = sec_dict(sname)
        loc = kv.get("location", "")
        if loc in ("3", "4", "5", "6"):
            panel_locations[cid] = loc
            gen = sec_dict(f"[Containments][{cid}][General]")
            raw_ord = gen.get("AppletOrder", "")
            panel_orders[cid] = [x.strip() for x in raw_ord.split(";") if x.strip()]

for sname in sections:
    am = re.match(r"^\[Containments\]\[(\d+)\]\[Applets\]\[(\d+)\]$", sname)
    if am:
        cid, aid = am.groups()
        if cid in panel_locations:
            plug = sec_dict(sname).get("plugin", "")
            if plug:
                panel_applets.setdefault(cid, {})[aid] = plug

found_applets = []
for cid in sorted(panel_locations, key=lambda x: (panel_locations[x] != "3", int(x))):
    loc = panel_locations[cid]
    role = "dock" if loc == "5" else "bar"
    ordered_ids = list(panel_orders.get(cid, []))
    for aid in sorted(panel_applets.get(cid, {}), key=lambda a: int(a)):
        if aid not in ordered_ids:
            ordered_ids.append(aid)
    seen_spacer = False
    seen_clock = False
    seen_tray = False
    seen_session = False
    for aid in ordered_ids:
        plug = panel_applets.get(cid, {}).get(aid, "")
        if not plug:
            continue
        if plug == "org.kde.plasma.panelspacer":
            seen_spacer = True
        elif plug == "org.kde.plasma.digitalclock":
            seen_clock = True
        elif plug == "org.kde.plasma.systemtray":
            seen_tray = True
        elif plug == "org.ambiance.unity.session":
            seen_session = True
        if plug in MANAGED_PLUGINS:
            continue
        if seen_session:
            slot = "end"
        elif seen_tray:
            slot = "after_tray"
        elif seen_spacer or seen_clock:
            slot = "before_tray"
        else:
            slot = "left"
        cfg_prefix = f"[Containments][{cid}][Applets][{aid}][Configuration]"
        cfg_groups = []
        for sname, pairs in sections.items():
            if not pairs:
                continue
            if sname == cfg_prefix:
                cfg_groups.append([[], dict(pairs)])
            elif sname.startswith(cfg_prefix + "["):
                sub = sname[len(cfg_prefix) + 1:-1]
                grp_parts = sub.split("][")
                cfg_groups.append([grp_parts, dict(pairs)])
        found_applets.append({"role": role, "slot": slot, "plugin": plug, "configs": cfg_groups})

if found_applets:
    try:
        applets_cache.parent.mkdir(parents=True, exist_ok=True)
        applets_cache.write_text(json.dumps(found_applets, indent=2) + "\n", encoding="utf-8")
    except OSError:
        pass

print(json.dumps({"launchers": found_launchers, "applets": found_applets}))
PY
)"
fi

script_text="$(cat "$script_file")"
script_text="$("$PYTHON_BIN" - "$script_text" "$preserved_state_json" <<'PY'
import json, sys

script = sys.argv[1]
state = json.loads(sys.argv[2])
fallback_launchers_json = json.dumps(state.get("launchers", []))
disk_applets_json = json.dumps(state.get("applets", []))

prelude = f"""var _preservedLaunchers = [];
var _fallbackLaunchers = {fallback_launchers_json};
var _diskCustomApplets = {disk_applets_json};
var _preservedCustomApplets = [];
var _managedPanelPlugins = {{
    "org.kde.plasma.kickerdash": true,
    "org.kde.plasma.kickoff": true,
    "org.kde.plasma.kicker": true,
    "org.kde.plasma.icontasks": true,
    "org.kde.plasma.taskmanager": true,
    "org.kde.plasma.pager": true,
    "org.ambiance.unity.workspaceswitcher": true,
    "org.kde.plasma.appmenu": true,
    "org.ambiance.unity.globalmenu": true,
    "com.github.antroids.application-title-bar": true,
    "org.kde.windowbuttons": true,
    "org.kde.plasma.windowbuttons": true,
    "org.kde.windowtitle": true,
    "org.kde.plasma.panelspacer": true,
    "org.kde.plasma.systemtray": true,
    "org.kde.plasma.digitalclock": true,
    "org.ambiance.unity.session": true,
    "org.kde.plasma.showdesktop": true,
    "org.kde.plasma.marginsseparator": true
}};
(function() {{
    var diskQueue = _diskCustomApplets.slice();
    function takeDiskConfig(role, plugin) {{
        for (var i = 0; i < diskQueue.length; i++) {{
            if (diskQueue[i].plugin === plugin && diskQueue[i].role === role) {{
                return diskQueue.splice(i, 1)[0].configs || [];
            }}
        }}
        for (var j = 0; j < diskQueue.length; j++) {{
            if (diskQueue[j].plugin === plugin) {{
                return diskQueue.splice(j, 1)[0].configs || [];
            }}
        }}
        return [];
    }}

    var existingPanels = panels();
    var hasTaskWidget = false;
    var allConts = desktops().concat(existingPanels);
    for (var ci = 0; ci < allConts.length; ci++) {{
        var cont = allConts[ci];
        var widgets = (typeof cont.widgets === "function")
            ? cont.widgets()
            : (cont.widgetIds || []).map(function(id) {{ return cont.widgetById(id); }});
        for (var wi = 0; wi < widgets.length; wi++) {{
            var w = widgets[wi];
            if (!w || (w.type !== "org.kde.plasma.icontasks" && w.type !== "org.kde.plasma.taskmanager")) {{
                continue;
            }}
            hasTaskWidget = true;
            w.currentConfigGroup = new Array("General");
            var rawL = w.readConfig("launchers", "");
            var arrL = Array.isArray(rawL)
                ? rawL.map(function(x) {{ return String(x).trim(); }}).filter(function(x) {{ return x.length > 0; }})
                : String(rawL || "").split(",").map(function(x) {{ return x.trim(); }}).filter(function(x) {{ return x.length > 0; }});
            if (arrL.length > 0) {{
                _preservedLaunchers = arrL;
                break;
            }}
        }}
        if (_preservedLaunchers.length > 0) break;
    }}
    if (_preservedLaunchers.length === 0 && _fallbackLaunchers && _fallbackLaunchers.length > 0) {{
        _preservedLaunchers = _fallbackLaunchers;
    }}

    function orderedPanelWidgets(panelObj) {{
        var rawWidgets = (typeof panelObj.widgets === "function")
            ? panelObj.widgets()
            : (panelObj.widgetIds || []).map(function(id) {{ return panelObj.widgetById(id); }});
        var byId = {{}};
        var rawOrderIds = [];
        for (var i = 0; i < rawWidgets.length; i++) {{
            var ww = rawWidgets[i];
            if (!ww) continue;
            var sid = String(ww.id);
            byId[sid] = ww;
            rawOrderIds.push(sid);
        }}
        var ordIds = [];
        try {{
            panelObj.currentConfigGroup = new Array("General");
            var ordStr = String(panelObj.readConfig("AppletOrder", ""));
            if (ordStr.length > 0) {{
                ordIds = ordStr.split(";").filter(function(x) {{ return x.length > 0 && Object.prototype.hasOwnProperty.call(byId, x); }});
            }}
        }} catch (_eo) {{}}
        for (var j = 0; j < rawOrderIds.length; j++) {{
            if (ordIds.indexOf(rawOrderIds[j]) < 0) ordIds.push(rawOrderIds[j]);
        }}
        return ordIds.map(function(id) {{ return byId[id]; }});
    }}

    for (var pi = 0; pi < existingPanels.length; pi++) {{
        var p = existingPanels[pi];
        var role = (p.location === "left" || p.location === 5) ? "dock" : "bar";
        var pWidgets = orderedPanelWidgets(p);
        var seenSpacer = false;
        var seenClock = false;
        var seenTray = false;
        var seenSession = false;
        for (var k = 0; k < pWidgets.length; k++) {{
            var pw = pWidgets[k];
            if (!pw || !pw.type) continue;
            if (pw.type === "org.kde.plasma.panelspacer") seenSpacer = true;
            else if (pw.type === "org.kde.plasma.digitalclock") seenClock = true;
            else if (pw.type === "org.kde.plasma.systemtray") seenTray = true;
            else if (pw.type === "org.ambiance.unity.session") seenSession = true;
            if (_managedPanelPlugins[pw.type]) {{
                continue;
            }}
            var slot = seenSession ? "end" : (seenTray ? "after_tray" : ((seenSpacer || seenClock) ? "before_tray" : "left"));
            var cfgs = takeDiskConfig(role, pw.type);
            if (cfgs.length === 0) {{
                try {{
                    var grps = (typeof pw.configGroups !== "undefined" && Array.isArray(pw.configGroups))
                        ? pw.configGroups
                        : ["General", "Appearance"];
                    for (var gi = 0; gi < grps.length; gi++) {{
                        var gName = String(grps[gi]);
                        pw.currentConfigGroup = gName ? gName.split("/") : [];
                        var keys = (typeof pw.configKeys !== "undefined" && Array.isArray(pw.configKeys)) ? pw.configKeys : [];
                        if (keys.length > 0) {{
                            var kv = {{}};
                            for (var ki = 0; ki < keys.length; ki++) {{
                                var ck = String(keys[ki]);
                                kv[ck] = pw.readConfig(ck);
                            }}
                            cfgs.push([gName ? gName.split("/") : [], kv]);
                        }}
                    }}
                }} catch (_e) {{}}
            }}
            _preservedCustomApplets.push({{role: role, slot: slot, plugin: String(pw.type), configs: cfgs}});
        }}
    }}
    if (existingPanels.length === 0 && _diskCustomApplets.length > 0) {{
        _preservedCustomApplets = _diskCustomApplets;
    }}
}})();
"""

print(prelude + "\n" + script)
PY
)"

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
        if [[ "$button_position" == "right" ]]; then
          tb_elems_max="windowTitle,windowMinimizeButton,windowMaximizeButton,windowCloseButton"
        else
          tb_elems_max="windowCloseButton,windowMinimizeButton,windowMaximizeButton,windowTitle"
        fi
        max_js="var maxBar = topPanel.addWidget(\"com.github.antroids.application-title-bar\");
maxBar.currentConfigGroup = [\"Appearance\"];
maxBar.writeConfig(\"overrideElementsMaximized\", \"true\");
maxBar.writeConfig(\"widgetElements\", \"windowTitle,spacer\");
maxBar.writeConfig(\"widgetElementsMaximized\", \"${tb_elems_max}\");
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
  else
    set_ini "$XDG_CONFIG_HOME/kwinrc" Windows BorderlessMaximizedWindows false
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
elif [[ "$layout" == "ubuntu-modern" ]]; then
  if [[ "$explicit_dock_size" -eq 1 && "$dock_size" =~ ^[0-9]+$ ]] && (( dock_size >= 40 && dock_size <= 64 )); then
    script_text="${script_text/dock.height = 56;/dock.height = ${dock_size};}"
  fi

  # Native Ubuntu 26.10 keeps global menus out of the top bar by default ('auto'/'lim'/'none'),
  # while still supporting hybrid top-bar Global Menu when explicitly chosen ('both'/'unity-lim'/'global').
  include_global_menu=0
  if [[ "$menu_mode" == "both" || "$menu_mode" == "unity-lim" || "$menu_mode" == "global" ]]; then
    include_global_menu=1
  fi
  if [[ "$include_global_menu" -eq 1 ]]; then
    has_unity_gm=0
    if [[ -d "$XDG_DATA_HOME/plasma/plasmoids/org.ambiance.unity.globalmenu" || -d "/usr/share/plasma/plasmoids/org.ambiance.unity.globalmenu" ]]; then
      has_unity_gm=1
    fi
    if [[ "$has_unity_gm" -eq 1 ]]; then
      gm_js="var appmenu = topPanel.addWidget(\"org.ambiance.unity.globalmenu\");
appmenu.currentConfigGroup = [\"Appearance\"];
appmenu.writeConfig(\"compactView\", false);
appmenu.writeConfig(\"visibilityMode\", ${vis_code:-0});"
      info "Top-panel Global Menu enabled alongside Ubuntu 26.10 top bar (visibility=${global_menu_visibility:-always})"
    else
      gm_js="var appmenu = topPanel.addWidget(\"org.kde.plasma.appmenu\");
appmenu.currentConfigGroup = [\"Appearance\"];
appmenu.writeConfig(\"compactView\", \"false\");"
      info "Top-panel Global Menu enabled (org.kde.plasma.appmenu)"
    fi
    script_text="$("$PYTHON_BIN" -c 'import sys; print(sys.argv[1].replace("// __UBUNTU_APPMENU_SLOT__", sys.argv[2]))' "$script_text" "$gm_js")"
  else
    script_text="$("$PYTHON_BIN" -c 'import sys; print(sys.argv[1].replace("// __UBUNTU_APPMENU_SLOT__\n", "").replace("// __UBUNTU_APPMENU_SLOT__", ""))' "$script_text")"
  fi

  # Optional maximized top-bar button merge (disabled by default in native Ubuntu 26.10).
  max_js=""
  if [[ "$unity_maximized" -eq 1 ]]; then
    max_applet=""
    for candidate in com.github.antroids.application-title-bar org.kde.windowbuttons org.kde.plasma.windowbuttons org.kde.windowtitle; do
      if [[ -d "$XDG_DATA_HOME/plasma/plasmoids/$candidate" || -d "/usr/share/plasma/plasmoids/$candidate" ]]; then
        max_applet="$candidate"
        break
      fi
    done
    if [[ "$max_applet" == "com.github.antroids.application-title-bar" ]]; then
      if [[ "$topbar_btn_mode" == "breeze" || "$theme_base" == "breeze" ]]; then
        tb_icons_theme="1"
        tb_aurorae=""
      else
        tb_icons_theme="2"
        tb_aurorae="$aurorae_theme"
      fi
      if [[ "$button_position" == "right" ]]; then
        tb_elems_max="windowTitle,windowMinimizeButton,windowMaximizeButton,windowCloseButton"
      else
        tb_elems_max="windowCloseButton,windowMinimizeButton,windowMaximizeButton,windowTitle"
      fi
      max_js="var maxBar = topPanel.addWidget(\"com.github.antroids.application-title-bar\");
maxBar.currentConfigGroup = [\"Appearance\"];
maxBar.writeConfig(\"overrideElementsMaximized\", \"true\");
maxBar.writeConfig(\"widgetElements\", \"windowTitle,spacer\");
maxBar.writeConfig(\"widgetElementsMaximized\", \"${tb_elems_max}\");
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
      set_ini "$XDG_CONFIG_HOME/kwinrc" Windows BorderlessMaximizedWindows true
      info "Ubuntu 26.10 top-bar maximized window controls enabled ($tb_elems_max)"
    elif [[ -n "$max_applet" ]]; then
      max_js="topPanel.addWidget(\"${max_applet}\");"
      set_ini "$XDG_CONFIG_HOME/kwinrc" Windows BorderlessMaximizedWindows true
    else
      warn "--unity-maximized requested, but no top-bar title/buttons applet is installed; keeping BorderlessMaximizedWindows unchanged."
    fi
  else
    set_ini "$XDG_CONFIG_HOME/kwinrc" Windows BorderlessMaximizedWindows false
  fi
  if [[ -n "$max_js" ]]; then
    script_text="$("$PYTHON_BIN" -c 'import sys; print(sys.argv[1].replace("// __UNITY_TITLEBAR_SLOT__", sys.argv[2]))' "$script_text" "$max_js")"
  else
    script_text="$("$PYTHON_BIN" -c 'import sys; print(sys.argv[1].replace("// __UNITY_TITLEBAR_SLOT__\n", "").replace("// __UNITY_TITLEBAR_SLOT__", ""))' "$script_text")"
  fi

  # Top-left Activities workspace pill (1-row horizontal pills with click-to-Expo) + optional KWin 2x2 grid.
  if [[ "$unity_workspaces" -eq 1 ]]; then
    "$PROJECT_ROOT/scripts/configure-workspaces.sh" --enable --no-backup
    ws_tile_style="1"
    [[ "$theme_base" == "breeze" ]] && ws_tile_style="5"
    ws_pill_js="var ws = topPanel.addWidget(\"org.ambiance.unity.workspaceswitcher\");
ws.currentConfigGroup = [\"General\"];
ws.writeConfig(\"customGridRows\", 1);
ws.writeConfig(\"tileStyle\", ${ws_tile_style});"
    script_text="$("$PYTHON_BIN" -c 'import sys
old = """// __UBUNTU_ACTIVITIES_SLOT__
var pager = topPanel.addWidget("org.kde.plasma.pager");
pager.currentConfigGroup = ["General"];
pager.writeConfig("displayedText", "None");
pager.writeConfig("showOnlyCurrentScreen", "true");"""
print(sys.argv[1].replace(old, sys.argv[2]))' "$script_text" "$ws_pill_js")"
    info "Ubuntu 26.10 top-left Activities workspace switcher configured (horizontal pills + Expo)"
  else
    script_text="$("$PYTHON_BIN" -c 'import sys; print(sys.argv[1].replace("// __UBUNTU_ACTIVITIES_SLOT__\n", "").replace("// __UBUNTU_ACTIVITIES_SLOT__", ""))' "$script_text")"
  fi
  script_text="$("$PYTHON_BIN" -c 'import sys; print(sys.argv[1].replace("// __UBUNTU_DOCK_WS_SLOT__\n", "").replace("// __UBUNTU_DOCK_WS_SLOT__", ""))' "$script_text")"

  # Keep newly opened windows centered (Ubuntu 26.10 / GNOME default ergonomics).
  set_ini "$XDG_CONFIG_HOME/kwinrc" Windows Placement Centered

  if [[ -d "$XDG_DATA_HOME/plasma/plasmoids/org.ambiance.unity.session" || -d "/usr/share/plasma/plasmoids/org.ambiance.unity.session" ]]; then
    script_text="$("$PYTHON_BIN" -c 'import sys
s = sys.argv[1]
anchor = "topPanel.addWidget(\"org.kde.plasma.systemtray\");"
print(s.replace(anchor, anchor + "\ntopPanel.addWidget(\"org.ambiance.unity.session\");"))' "$script_text")"
    info "Unity Session Indicator added to top-right Ubuntu bar"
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
if [[ "$layout" == "ambiance-modern" ]]; then
  set_ini "$XDG_CONFIG_HOME/kwinrc" Windows BorderlessMaximizedWindows false
  if [[ -d "$XDG_DATA_HOME/plasma/plasmoids/org.ambiance.unity.session" || -d "/usr/share/plasma/plasmoids/org.ambiance.unity.session" ]]; then
    script_text="$(printf '%s\n' "$script_text" | sed 's|panel.addWidget("org.kde.plasma.showdesktop");|panel.addWidget("org.ambiance.unity.session");\npanel.addWidget("org.kde.plasma.showdesktop");|')"
    info "Unity Session Indicator added to bottom panel"
  fi
fi

script_text="${script_text}
// Restore pinned taskbar launchers & user custom panel plasmoids
if (typeof tasks !== \"undefined\" && tasks && _preservedLaunchers && _preservedLaunchers.length > 0) {
    tasks.currentConfigGroup = new Array(\"General\");
    tasks.writeConfig(\"launchers\", _preservedLaunchers);
    if (typeof tasks.reloadConfig === \"function\") {
        tasks.reloadConfig();
    }
}
(function() {
    if (!_preservedCustomApplets || _preservedCustomApplets.length === 0) return;
    var barPanel = (typeof topPanel !== \"undefined\" && topPanel) ? topPanel : ((typeof panel !== \"undefined\" && panel) ? panel : null);
    var dockPanel = (typeof dock !== \"undefined\" && dock) ? dock : barPanel;
    var slotBuckets = {left: [], before_tray: [], after_tray: [], end: []};
    var allAddedBarIds = [];
    for (var i = 0; i < _preservedCustomApplets.length; i++) {
        var spec = _preservedCustomApplets[i];
        var targetP = (spec.role === \"dock\" && dockPanel) ? dockPanel : barPanel;
        if (!targetP) continue;
        try {
            var uw = targetP.addWidget(spec.plugin);
            if (!uw) continue;
            var cfgs = spec.configs || [];
            for (var c = 0; c < cfgs.length; c++) {
                var grp = cfgs[c][0] || [];
                var kv = cfgs[c][1] || {};
                uw.currentConfigGroup = grp;
                for (var key in kv) {
                    if (Object.prototype.hasOwnProperty.call(kv, key)) {
                        uw.writeConfig(key, kv[key]);
                    }
                }
            }
            if (typeof uw.reloadConfig === \"function\") {
                uw.reloadConfig();
            }
            if (targetP === barPanel) {
                var uid = String(uw.id);
                allAddedBarIds.push(uid);
                var sl = spec.slot || \"before_tray\";
                if (!Object.prototype.hasOwnProperty.call(slotBuckets, sl)) sl = \"before_tray\";
                slotBuckets[sl].push(uid);
            }
        } catch (_err) {}
    }
    if (barPanel && allAddedBarIds.length > 0) {
        try {
            barPanel.currentConfigGroup = new Array(\"General\");
            var curIds = (typeof barPanel.widgetIds !== \"undefined\" && barPanel.widgetIds)
                ? barPanel.widgetIds.map(function(id) { return String(id); })
                : [];
            var rawOrder = String(barPanel.readConfig(\"AppletOrder\", \"\"));
            var order = rawOrder.length > 0
                ? rawOrder.split(\";\").filter(function(x) { return x.length > 0; })
                : curIds.slice();
            for (var cIdx = 0; cIdx < curIds.length; cIdx++) {
                if (order.indexOf(curIds[cIdx]) < 0) order.push(curIds[cIdx]);
            }
            order = order.filter(function(x) { return allAddedBarIds.indexOf(x) < 0; });
            var firstSpacerId = \"\";
            var trayId = \"\";
            var bWidgets = (typeof barPanel.widgets === \"function\")
                ? barPanel.widgets()
                : (barPanel.widgetIds || []).map(function(id) { return barPanel.widgetById(id); });
            for (var wi = 0; wi < bWidgets.length; wi++) {
                var bw = bWidgets[wi];
                if (!bw) continue;
                if (!firstSpacerId && bw.type === \"org.kde.plasma.panelspacer\") firstSpacerId = String(bw.id);
                if (!trayId && bw.type === \"org.kde.plasma.systemtray\") trayId = String(bw.id);
            }
            function spliceAt(idx, ids) {
                if (!ids || ids.length === 0) return;
                var pos = Math.max(0, Math.min(order.length, idx));
                Array.prototype.splice.apply(order, [pos, 0].concat(ids));
            }
            if (slotBuckets.left.length > 0) {
                var leftPos = firstSpacerId ? order.indexOf(firstSpacerId) : 0;
                if (leftPos < 0) leftPos = 0;
                spliceAt(leftPos, slotBuckets.left);
            }
            if (slotBuckets.before_tray.length > 0) {
                var btPos = trayId ? order.indexOf(trayId) : order.length;
                if (btPos < 0) btPos = order.length;
                spliceAt(btPos, slotBuckets.before_tray);
            }
            if (slotBuckets.after_tray.length > 0) {
                var atPos = trayId ? order.indexOf(trayId) : -1;
                spliceAt(atPos >= 0 ? atPos + 1 : order.length, slotBuckets.after_tray);
            }
            if (slotBuckets.end.length > 0) {
                spliceAt(order.length, slotBuckets.end);
            }
            barPanel.writeConfig(\"AppletOrder\", order.join(\";\"));
        } catch (_eOrd) {}
    }
})();"

if ! timeout 20 "$QDBUS_BIN" org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript "$script_text" >/dev/null 2>&1; then
  die "Plasma Shell rejected or failed to evaluate the layout script. Backup: ${backup_dir:-none}"
fi
log "Layout '$layout' submitted to Plasma Shell."
if [[ -n "$backup_dir" ]]; then
  info "Rollback panels: scripts/restore.sh $backup_dir (then re-login or restart plasmashell)"
fi
