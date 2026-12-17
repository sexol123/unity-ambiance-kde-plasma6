// Unity Classic layout (Unity Ambiance for KDE Plasma 6)
// 24 px dark top panel (dash, global menu, system tray, clock) and a 64 px
// left icon dock with 48 px task icons. The layout template is never applied
// implicitly; use install.sh --layout unity-classic.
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
