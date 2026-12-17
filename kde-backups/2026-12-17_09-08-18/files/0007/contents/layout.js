// Unity Classic layout (Unity Ambiance for KDE Plasma 6)
// Top panel + left icon dock. Does NOT provide LIM/window decoration;
// window-decoration integration is Phase 3.
var topPanel = new Panel;
topPanel.location = "top";
topPanel.height = 28;
topPanel.lengthMode = "fill";
topPanel.addWidget("org.kde.plasma.kickerdash");
topPanel.addWidget("org.kde.plasma.panelspacer");
topPanel.addWidget("org.kde.plasma.digitalclock");
topPanel.addWidget("org.kde.plasma.systemtray");

var dock = new Panel;
dock.location = "left";
dock.width = 48;
dock.alignment = "center";
dock.lengthMode = "fill";
dock.addWidget("org.kde.plasma.icontasks");
