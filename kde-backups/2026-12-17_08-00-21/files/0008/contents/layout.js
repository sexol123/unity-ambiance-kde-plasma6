// Ambiance Modern layout (Unity Ambiance for KDE Plasma 6)
// Standard KDE bottom panel with a kicker, pager, icon tasks, tray and clock.
var panel = new Panel;
panel.location = "bottom";
panel.height = 40;
panel.lengthMode = "fill";
panel.addWidget("org.kde.plasma.kickoff");
panel.addWidget("org.kde.plasma.pager");
panel.addWidget("org.kde.plasma.icontasks");
panel.addWidget("org.kde.plasma.panelspacer");
panel.addWidget("org.kde.plasma.systemtray");
panel.addWidget("org.kde.plasma.digitalclock");
panel.addWidget("org.kde.plasma.showdesktop");
