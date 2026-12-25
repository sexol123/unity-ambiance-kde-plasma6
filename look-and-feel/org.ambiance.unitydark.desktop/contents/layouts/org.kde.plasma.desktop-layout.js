// Unity Classic layout (Unity Ambiance for KDE Plasma 6)
// 24 px dark top panel (Application Title Bar when installed, Global Menu,
// spacer, system tray, digital clock) and a 64 px left icon dock (Dash launcher,
// 48 px icon tasks, and Unity 2x2 Workspace Switcher).
// The layout template is never applied implicitly; use install.sh --layout unity-classic.
var dock = new Panel;
dock.location = "left";
dock.height = 52;
dock.floating = false;
dock.hiding = "none";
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

if (typeof knownWidgetTypes !== "undefined" && knownWidgetTypes.indexOf("org.ambiance.unity.workspaceswitcher") !== -1) {
    dock.addWidget("org.ambiance.unity.workspaceswitcher");
}

var topPanel = new Panel;
topPanel.location = "top";
topPanel.height = 24;
topPanel.floating = false;
topPanel.hiding = "none";
topPanel.lengthMode = "fill";
if (typeof knownWidgetTypes !== "undefined" && knownWidgetTypes.indexOf("com.github.antroids.application-title-bar") !== -1) {
    var titleBar = topPanel.addWidget("com.github.antroids.application-title-bar");
    titleBar.currentConfigGroup = ["Appearance"];
    titleBar.writeConfig("overrideElementsMaximized", "true");
    titleBar.writeConfig("widgetElements", "windowTitle,spacer");
    titleBar.writeConfig("widgetElementsMaximized", "windowCloseButton,windowMinimizeButton,windowMaximizeButton,windowTitle");
    titleBar.writeConfig("widgetButtonsIconsTheme", "2");
    titleBar.writeConfig("widgetButtonsAuroraeTheme", "UnityAmbiance-Modern");
    titleBar.writeConfig("widgetButtonsMargins", "0");
    titleBar.writeConfig("widgetMargins", "1");
    titleBar.writeConfig("widgetSpacing", "0");
    titleBar.writeConfig("windowTitleSource", "2");
    titleBar.writeConfig("windowTitleSourceMaximized", "2");
    titleBar.writeConfig("windowTitleFontBold", "true");
    titleBar.writeConfig("windowTitleFontSize", "11");
    titleBar.writeConfig("windowTitleMarginsLeft", "10");
    titleBar.writeConfig("windowTitleMarginsRight", "10");
    titleBar.writeConfig("windowTitleUndefined", "Plasma");
    titleBar.writeConfig("windowTitleDragEnabled", "true");
    titleBar.writeConfig("windowTitleDragOnlyMaximized", "true");
}
var appmenu = topPanel.addWidget("org.kde.plasma.appmenu");
appmenu.currentConfigGroup = ["Appearance"];
appmenu.writeConfig("compactView", "false");
topPanel.addWidget("org.kde.plasma.panelspacer");
topPanel.addWidget("org.kde.plasma.systemtray");
var clock = topPanel.addWidget("org.kde.plasma.digitalclock");
clock.currentConfigGroup = ["Appearance"];
clock.writeConfig("dateDisplayFormat", "BesideTime");
clock.writeConfig("showSeconds", "Never");
if (typeof knownWidgetTypes !== "undefined" && knownWidgetTypes.indexOf("org.ambiance.unity.session") !== -1) {
    topPanel.addWidget("org.ambiance.unity.session");
}

var desktopsArray = desktopsForActivity(currentActivity());
for (var j = 0; j < desktopsArray.length; j++) {
    desktopsArray[j].wallpaperPlugin = "org.kde.image";
}
