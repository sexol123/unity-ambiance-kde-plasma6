# Roadmap & Future TODO — Unity Ambiance for KDE Plasma 6

Planned enhancements and research topics for upcoming releases:

1. **Unity 7 Launcher "Card-Stack / Accordion" Effect (Эффект картотеки на боковой панели):**
   - Research implementing Unity 7's iconic vertical icon folding / accordion compression on the left dock when more pinned/running apps are open than fit vertically, without breaking Plasma 6 `icontasks` drag-and-drop or Wayland hit-testing.
2. **HUD & Unity App Dashboard Analog (Fullscreen & Compact Modes):**
   - Explore a keyboard-driven **HUD** command search (reusing `AppMenuSearch` from our KDecoration3 fork via D-Bus / KRunner or a dedicated shortcut popup) and a Unity 7-inspired **App Dashboard** supporting both fullscreen and partial-screen (Ubuntu Dash-sized) modes.
3. **Right-Side Window Buttons Option (No Global Menu, Optional LIM):**
   - Add a dedicated layout/button-order mode keeping window controls on the **right** (`:minimize,maximize,close` across KWin, GTK3/GTK4, and `gsettings`) without top-panel Global Menu while still permitting titlebar LIM on the left.
