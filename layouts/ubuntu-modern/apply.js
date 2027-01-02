// Explicit layout application script for Ubuntu 26.10 Modern.
// Removes the current panels after a backup has been made by apply-layout.sh.
while (panels().length > 0) {
    panels()[0].remove();
}

var topPanel = new Panel;
topPanel.location = "top";
topPanel.height = 26;
topPanel.floating = false;
topPanel.hiding = "none";
topPanel.lengthMode = "fill";
// __UBUNTU_ACTIVITIES_SLOT__
var pager = topPanel.addWidget("org.kde.plasma.pager");
pager.currentConfigGroup = ["General"];
pager.writeConfig("displayedText", "None");
pager.writeConfig("showOnlyCurrentScreen", "true");
// __UNITY_TITLEBAR_SLOT__
// __UBUNTU_APPMENU_SLOT__
topPanel.addWidget("org.kde.plasma.panelspacer");
var clock = topPanel.addWidget("org.kde.plasma.digitalclock");
clock.currentConfigGroup = ["Appearance"];
clock.writeConfig("dateDisplayFormat", "BesideTime");
clock.writeConfig("showSeconds", "Never");
topPanel.addWidget("org.kde.plasma.panelspacer");
topPanel.addWidget("org.kde.plasma.systemtray");

var dock = new Panel;
dock.location = "left";
dock.height = 56;
dock.floating = false;
dock.hiding = "none";
dock.alignment = "top";
dock.lengthMode = "fill";

var tasks = dock.addWidget("org.kde.plasma.icontasks");
tasks.currentConfigGroup = ["General"];
tasks.writeConfig("iconSpacing", "1");
tasks.writeConfig("maxStripes", "1");
tasks.writeConfig("groupingStrategy", "1");
tasks.writeConfig("indicateAudioStreams", "true");
// __UBUNTU_DOCK_WS_SLOT__

var dash = dock.addWidget("org.kde.plasma.kickerdash");
dash.currentConfigGroup = ["General"];
dash.writeConfig("icon", "view-app-grid-symbolic");
