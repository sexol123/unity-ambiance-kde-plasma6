// Unity Classic layout (Unity Ambiance for KDE Plasma 6)
// 24 px dark top panel (global menu when LIM is not active, spacer, system tray,
// digital clock) and a 64 px left icon dock (Dash launcher + 48 px icon tasks).
// The layout template is never applied implicitly; use install.sh --layout unity-classic.
var dock = new Panel;
dock.location = "left";
dock.height = 64;
dock.floating = false;
dock.hiding = "normal";
dock.alignment = "top";
dock.lengthMode = "fill";

var dash = dock.addWidget("org.kde.plasma.kickerdash");
dash.currentConfigGroup = ["General"];
dash.writeConfig("icon", "start-here");

var tasks = dock.addWidget("org.kde.plasma.icontasks");
tasks.currentConfigGroup = ["General"];
tasks.writeConfig("iconSpacing", "0");
tasks.writeConfig("maxStripes", "1");
tasks.writeConfig("groupingStrategy", "1");
tasks.writeConfig("indicateAudioStreams", "true");

var topPanel = new Panel;
topPanel.location = "top";
topPanel.height = 24;
topPanel.floating = false;
topPanel.hiding = "normal";
topPanel.lengthMode = "fill";
topPanel.addWidget("org.kde.plasma.appmenu");
topPanel.addWidget("org.kde.plasma.panelspacer");
topPanel.addWidget("org.kde.plasma.systemtray");
var clock = topPanel.addWidget("org.kde.plasma.digitalclock");
clock.currentConfigGroup = ["Appearance"];
clock.writeConfig("dateDisplayFormat", "BesideTime");
clock.writeConfig("showSeconds", "Never");
