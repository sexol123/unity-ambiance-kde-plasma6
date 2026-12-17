// Explicit layout application script for Ambiance Modern.
// Removes the current panels after a backup has been made by apply-layout.sh.
while (panels().length > 0) {
    panels()[0].remove();
}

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
