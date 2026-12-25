// Ambiance Modern layout (Unity Ambiance for KDE Plasma 6)
// Standard KDE bottom panel with a kicker, pager, icon tasks, tray and clock.
var panel = new Panel;
panel.location = "bottom";
panel.height = 40;
panel.floating = false;
panel.hiding = "none";
panel.lengthMode = "fill";
panel.addWidget("org.kde.plasma.kickoff");
panel.addWidget("org.kde.plasma.pager");
var tasks = panel.addWidget("org.kde.plasma.icontasks");
tasks.currentConfigGroup = ["General"];
tasks.writeConfig("iconSpacing", "0");
panel.addWidget("org.kde.plasma.panelspacer");
panel.addWidget("org.kde.plasma.systemtray");
panel.addWidget("org.kde.plasma.digitalclock");
if (typeof knownWidgetTypes !== "undefined" && knownWidgetTypes.indexOf("org.ambiance.unity.session") !== -1) {
    panel.addWidget("org.ambiance.unity.session");
}
panel.addWidget("org.kde.plasma.showdesktop");
