// Explicit layout application script for Unity Classic.
// Removes the current panels after a backup has been made by apply-layout.sh.
while (panels().length > 0) {
    panels()[0].remove();
}

var topPanel = new Panel;
topPanel.location = "top";
topPanel.height = 24;
topPanel.lengthMode = "fill";
topPanel.addWidget("org.kde.plasma.kickerdash");
topPanel.addWidget("org.kde.plasma.appmenu");
topPanel.addWidget("org.kde.plasma.panelspacer");
topPanel.addWidget("org.kde.plasma.systemtray");
topPanel.addWidget("org.kde.plasma.digitalclock");

var dock = new Panel;
dock.location = "left";
dock.width = 64;
dock.alignment = "center";
dock.lengthMode = "fill";
dock.addWidget("org.kde.plasma.icontasks");
