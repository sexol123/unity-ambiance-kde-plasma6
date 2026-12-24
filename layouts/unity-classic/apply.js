// Explicit layout application script for Unity Classic.
// Removes the current panels after a backup has been made by apply-layout.sh.
while (panels().length > 0) {
    panels()[0].remove();
}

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

var topPanel = new Panel;
topPanel.location = "top";
topPanel.height = 24;
topPanel.floating = false;
topPanel.hiding = "none";
topPanel.lengthMode = "fill";
// __UNITY_TITLEBAR_SLOT__
var appmenu = topPanel.addWidget("org.kde.plasma.appmenu");
appmenu.currentConfigGroup = ["Appearance"];
appmenu.writeConfig("compactView", "false");
topPanel.addWidget("org.kde.plasma.panelspacer");
topPanel.addWidget("org.kde.plasma.systemtray");
var clock = topPanel.addWidget("org.kde.plasma.digitalclock");
clock.currentConfigGroup = ["Appearance"];
clock.writeConfig("dateDisplayFormat", "BesideTime");
clock.writeConfig("showSeconds", "Never");
