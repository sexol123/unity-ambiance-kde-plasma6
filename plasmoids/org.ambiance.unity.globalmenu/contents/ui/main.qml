// SPDX-License-Identifier: GPL-2.0-or-later
import QtQuick
import QtQuick.Layouts
import QtQuick.Window
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.kirigami as Kirigami
import org.kde.taskmanager as TaskManager
import org.kde.plasma.private.keyboardindicator as KeyboardIndicator

PlasmoidItem {
    id: root

    preferredRepresentation: fullRepresentation
    Plasmoid.constraintHints: Plasmoid.CanFillArea

    // Dynamically instantiated org.ambiance.unity.globalmenu GlobalMenuModel
    // so the applet never crashes or shows a red error box if loaded before
    // the Qt6 QML plugin is installed or before session restart.
    property var menuModel: null
    property bool pluginAvailable: false

    property string activeServiceName: ""
    property string activeObjectPath: ""
    property bool activeIsMaximized: false
    property bool activeIsFullScreen: false
    property bool panelHovered: false
    property int barImplicitWidth: 0

    readonly property rect effectiveScreenGeometry: root.screenGeometry
    readonly property int visibilityMode: Plasmoid.configuration.visibilityMode
    readonly property bool compactView: Plasmoid.configuration.compactView
    readonly property bool maximizedOnlyMode: visibilityMode === 1 || visibilityMode === 3
    readonly property bool hoverRevealMode: visibilityMode === 2 || visibilityMode === 3
    readonly property bool menuAvailable: menuModel ? Boolean(menuModel.menuAvailable) : false
    readonly property int activeMenuIndex: menuModel ? menuModel.activeIndex : -1

    readonly property bool windowEligible: {
        if (!maximizedOnlyMode) {
            return true;
        }
        return activeIsMaximized || (Plasmoid.configuration.includeFullscreen && activeIsFullScreen);
    }

    readonly property bool showBar: pluginAvailable && menuAvailable && windowEligible
    readonly property bool revealed: !hoverRevealMode
        || panelHovered
        || altKey.pressed
        || activeMenuIndex >= 0

    Plasmoid.status: {
        if (!pluginAvailable) {
            return PlasmaCore.Types.PassiveStatus;
        }
        // Keep PassiveStatus (not HiddenStatus) when collapsed to 0 px so Plasma 6
        // never unloads or freezes layout width updates when a window maximizes.
        return showBar ? PlasmaCore.Types.ActiveStatus : PlasmaCore.Types.PassiveStatus;
    }

    readonly property bool isHorizontalPanel: Plasmoid.formFactor === PlasmaCore.Types.Horizontal
    readonly property int collapsedWidth: Plasmoid.configuration.hideWhenEmpty ? 0 : 24
    property int initSyncTries: 0

    Layout.fillHeight: isHorizontalPanel
    Layout.fillWidth: Plasmoid.formFactor === PlasmaCore.Types.Vertical
    Layout.minimumWidth: isHorizontalPanel ? (showBar ? Math.min(24, barImplicitWidth) : collapsedWidth) : 0
    Layout.preferredWidth: isHorizontalPanel ? (showBar ? Math.max(24, barImplicitWidth) : collapsedWidth) : -1
    Layout.maximumWidth: isHorizontalPanel ? (showBar ? Math.max(24, barImplicitWidth) : collapsedWidth) : Number.POSITIVE_INFINITY

    onEffectiveScreenGeometryChanged: {
        initSyncTries = 0;
        syncTimer.restart();
    }
    onVisibilityModeChanged: {
        initSyncTries = 0;
        syncTimer.restart();
    }

    onWindowEligibleChanged: {
        if (!windowEligible && menuModel) {
            menuModel.closeMenu();
        }
        syncTimer.restart();
    }

    onActiveMenuIndexChanged: {
        if (activeMenuIndex < 0) {
            syncTimer.restart();
        }
    }

    KeyboardIndicator.KeyState {
        id: altKey
        key: Qt.Key_Alt
    }

    TaskManager.VirtualDesktopInfo {
        id: virtualDesktopInfo
        onCurrentDesktopChanged: syncTimer.restart()
    }

    TaskManager.ActivityInfo {
        id: activityInfo
        onCurrentActivityChanged: syncTimer.restart()
    }

    TaskManager.TasksModel {
        id: tasksModel
        sortMode: TaskManager.TasksModel.SortDisabled
        groupMode: TaskManager.TasksModel.GroupDisabled
        filterByVirtualDesktop: Boolean(virtualDesktopInfo.currentDesktop)
        filterByActivity: Boolean(activityInfo.currentActivity)
        filterByScreen: !Plasmoid.configuration.allScreens
            && root.effectiveScreenGeometry.width > 0
            && root.effectiveScreenGeometry.height > 0
        virtualDesktop: virtualDesktopInfo.currentDesktop
        activity: activityInfo.currentActivity
        screenGeometry: root.effectiveScreenGeometry

        onActiveTaskChanged: {
            root.initSyncTries = 0;
            syncTimer.restart();
        }
        onDataChanged: syncTimer.restart()
        onRowsInserted: syncTimer.restart()
        onRowsRemoved: syncTimer.restart()
        onModelReset: syncTimer.restart()
        onCountChanged: syncTimer.restart()
    }

    Timer {
        id: syncTimer
        interval: 35
        repeat: false
        onTriggered: root.syncActiveWindow()
    }

    // Bounded safety poll right after panel creation or window state changes in case
    // TasksModel misses an initial active maximized window signal (stops after 8 ticks
    // so idle desktop / non-menu windows do not wake plasmashell indefinitely).
    Timer {
        id: initSyncPoller
        interval: 800
        repeat: true
        running: root.pluginAvailable && !root.menuAvailable && root.initSyncTries < 8
        onTriggered: {
            root.initSyncTries += 1;
            root.syncActiveWindow();
        }
    }

    function findActiveTaskIndex() {
        const idx = tasksModel.activeTask;
        if (idx && idx.valid) {
            return idx;
        }
        const total = tasksModel.count;
        for (let i = 0; i < total; ++i) {
            const rowIdx = tasksModel.index(i, 0);
            if (rowIdx && rowIdx.valid && tasksModel.data(rowIdx, TaskManager.AbstractTasksModel.IsActive)) {
                return rowIdx;
            }
        }
        return null;
    }

    function syncActiveWindow() {
        const idx = findActiveTaskIndex();
        if (!idx) {
            // Keep the currently open dropdown menu alive while focus is on the popup/panel.
            if (root.activeMenuIndex >= 0) {
                return;
            }
            root.activeServiceName = "";
            root.activeObjectPath = "";
            root.activeIsMaximized = false;
            root.activeIsFullScreen = false;
            if (root.menuModel) {
                root.menuModel.clearMenu();
            }
            return;
        }

        const svc = tasksModel.data(idx, TaskManager.AbstractTasksModel.ApplicationMenuServiceName) || "";
        const path = tasksModel.data(idx, TaskManager.AbstractTasksModel.ApplicationMenuObjectPath) || "";
        const isMax = Boolean(tasksModel.data(idx, TaskManager.AbstractTasksModel.IsMaximized));
        const isFull = Boolean(tasksModel.data(idx, TaskManager.AbstractTasksModel.IsFullScreen));

        root.activeServiceName = String(svc);
        root.activeObjectPath = String(path);
        root.activeIsMaximized = isMax;
        root.activeIsFullScreen = isFull;

        if (root.menuModel) {
            if (root.activeServiceName.length > 0 && root.activeObjectPath.length > 0) {
                root.menuModel.setApplicationMenu(root.activeServiceName, root.activeObjectPath);
            } else if (root.activeMenuIndex < 0) {
                root.menuModel.clearMenu();
            }
        }
    }

    Component.onCompleted: {
        try {
            const obj = Qt.createQmlObject(
                "import org.ambiance.unity.globalmenu 1.0; GlobalMenuModel {}",
                root,
                "UnityGlobalMenuLoader"
            );
            if (obj) {
                root.menuModel = obj;
                root.pluginAvailable = true;
            }
        } catch (err) {
            root.pluginAvailable = false;
        }
        syncTimer.restart();
    }

    fullRepresentation: Item {
        id: barRoot

        readonly property int measuredWidth: root.compactView
            ? Math.max(24, Math.round(height))
            : Math.max(24, Math.ceil(menuRow.implicitWidth))

        implicitWidth: root.showBar ? measuredWidth : root.collapsedWidth
        implicitHeight: Kirigami.Units.gridUnit

        Layout.fillHeight: root.isHorizontalPanel
        Layout.fillWidth: Plasmoid.formFactor === PlasmaCore.Types.Vertical
        Layout.minimumWidth: root.isHorizontalPanel ? (root.showBar ? Math.min(24, measuredWidth) : root.collapsedWidth) : 0
        Layout.preferredWidth: root.isHorizontalPanel ? (root.showBar ? measuredWidth : root.collapsedWidth) : -1
        Layout.maximumWidth: root.isHorizontalPanel ? (root.showBar ? measuredWidth : root.collapsedWidth) : Number.POSITIVE_INFINITY
        clip: true

        onMeasuredWidthChanged: root.barImplicitWidth = measuredWidth
        Component.onCompleted: root.barImplicitWidth = measuredWidth

        HoverHandler {
            id: panelHover
            enabled: root.showBar
            onHoveredChanged: root.panelHovered = hovered
        }

        function openButtonMenu(buttonIdx, switchOnly) {
            if (!root.menuModel || buttonIdx < 0 || buttonIdx >= buttonRepeater.count) {
                return;
            }
            const item = buttonRepeater.itemAt(buttonIdx);
            if (!item) {
                return;
            }
            const win = item.Window.window;
            if (!win) {
                return;
            }
            const pt = item.mapToItem(null, 0, 0);
            root.menuModel.openMenu(
                buttonIdx,
                win,
                Math.round(pt.x),
                Math.round(pt.y),
                Math.round(item.width),
                Math.round(item.height),
                Plasmoid.location,
                Boolean(switchOnly)
            );
        }

        function openCompactMenu() {
            if (!root.menuModel) {
                return;
            }
            const win = compactButton.Window.window;
            if (!win) {
                return;
            }
            const pt = compactButton.mapToItem(null, 0, 0);
            root.menuModel.openFullMenu(
                win,
                Math.round(pt.x),
                Math.round(pt.y),
                Math.round(compactButton.width),
                Math.round(compactButton.height),
                Plasmoid.location
            );
        }

        Connections {
            target: root.menuModel
            ignoreUnknownSignals: true

            function onPanelPointerMoved(winX, winY) {
                if (!root.showBar || root.compactView || !root.menuModel) {
                    return;
                }
                const pt = menuRow.mapFromItem(null, winX, winY);
                if (pt.y < -4 || pt.y > menuRow.height + 4) {
                    return;
                }
                for (let i = 0; i < buttonRepeater.count; ++i) {
                    const btn = buttonRepeater.itemAt(i);
                    if (btn && pt.x >= btn.x && pt.x <= btn.x + btn.width) {
                        if (i !== root.activeMenuIndex) {
                            barRoot.openButtonMenu(i, true);
                        }
                        break;
                    }
                }
            }

            function onRequestStepMenu(delta) {
                if (!root.showBar || root.compactView || !root.menuModel) {
                    return;
                }
                const count = buttonRepeater.count;
                if (count <= 1) {
                    return;
                }
                const cur = root.activeMenuIndex >= 0 ? root.activeMenuIndex : 0;
                for (let step = 1; step < count; ++step) {
                    const candidate = (cur + delta * step + count * step) % count;
                    const btn = buttonRepeater.itemAt(candidate);
                    if (btn && btn.enabled && btn.hasMenu) {
                        barRoot.openButtonMenu(candidate, true);
                        return;
                    }
                }
            }
        }

        // Subtle muted dot when hover-reveal mode is active and hoverHint is enabled
        Rectangle {
            visible: root.showBar && root.hoverRevealMode && !root.revealed && Plasmoid.configuration.hoverHint
            anchors.verticalCenter: parent.verticalCenter
            anchors.left: parent.left
            anchors.leftMargin: 6
            width: 5
            height: 5
            radius: 2.5
            color: Kirigami.Theme.textColor
            opacity: 0.42
        }

        // Compact hamburger menu button
        Rectangle {
            id: compactButton
            visible: root.showBar && root.compactView
            anchors.centerIn: parent
            width: Math.max(22, Math.min(parent.height, 28))
            height: Math.max(20, parent.height - 2)
            radius: 3
            opacity: root.revealed ? 1.0 : 0.0
            color: (root.activeMenuIndex >= 0 || compactMouse.containsMouse)
                ? Qt.rgba(Kirigami.Theme.highlightColor.r, Kirigami.Theme.highlightColor.g, Kirigami.Theme.highlightColor.b, root.activeMenuIndex >= 0 ? 0.85 : 0.35)
                : "transparent"

            Behavior on opacity {
                enabled: Plasmoid.configuration.fadeAnimation
                NumberAnimation { duration: 120 }
            }

            Kirigami.Icon {
                anchors.centerIn: parent
                width: Math.min(16, parent.width - 4)
                height: width
                source: "application-menu"
                isMask: true
                color: root.activeMenuIndex >= 0
                    ? Kirigami.Theme.highlightedTextColor
                    : Kirigami.Theme.textColor
            }

            MouseArea {
                id: compactMouse
                anchors.fill: parent
                hoverEnabled: true
                onClicked: barRoot.openCompactMenu()
            }
        }

        // Horizontal Unity-style menu bar (always kept visible in non-compact mode so implicitWidth is always measured)
        Row {
            id: menuRow
            visible: !root.compactView
            anchors.verticalCenter: parent.verticalCenter
            anchors.left: parent.left
            spacing: 0
            opacity: (root.showBar && root.revealed) ? 1.0 : 0.0

            Behavior on opacity {
                enabled: Plasmoid.configuration.fadeAnimation
                NumberAnimation { duration: 120 }
            }

            Repeater {
                id: buttonRepeater
                model: root.menuModel

                delegate: Rectangle {
                    id: menuBtn
                    required property int index
                    required property string text
                    required property bool enabled
                    required property bool hasMenu

                    readonly property bool isOpen: index === root.activeMenuIndex
                    readonly property bool isHovered: btnMouse.containsMouse

                    height: Math.max(18, barRoot.height)
                    width: Math.ceil(label.implicitWidth) + Plasmoid.configuration.itemPadding * 2
                    radius: 3
                    color: {
                        if (isOpen) {
                            return Kirigami.Theme.highlightColor;
                        }
                        if (isHovered && enabled) {
                            return Qt.rgba(
                                Kirigami.Theme.highlightColor.r,
                                Kirigami.Theme.highlightColor.g,
                                Kirigami.Theme.highlightColor.b,
                                0.32
                            );
                        }
                        return "transparent";
                    }

                    Text {
                        id: label
                        anchors.centerIn: parent
                        text: menuBtn.text.trim()
                        horizontalAlignment: Text.AlignHCenter
                        color: menuBtn.isOpen ? Kirigami.Theme.highlightedTextColor : Kirigami.Theme.textColor
                        opacity: menuBtn.enabled ? 1.0 : 0.45
                        font.family: Kirigami.Theme.defaultFont.family
                        font.pointSize: Math.max(7, (Kirigami.Theme.defaultFont.pointSize > 0
                            ? Kirigami.Theme.defaultFont.pointSize
                            : 10)
                            + Plasmoid.configuration.fontSizeDelta * 0.75)
                        font.bold: Plasmoid.configuration.fontBold
                        renderType: Text.NativeRendering
                    }

                    MouseArea {
                        id: btnMouse
                        anchors.fill: parent
                        hoverEnabled: true
                        enabled: menuBtn.enabled && root.showBar && root.revealed
                        onPressed: (mouse) => {
                            if (mouse.button === Qt.LeftButton) {
                                barRoot.openButtonMenu(menuBtn.index, false);
                            }
                        }
                        onEntered: {
                            if (root.activeMenuIndex >= 0 && root.activeMenuIndex !== menuBtn.index) {
                                barRoot.openButtonMenu(menuBtn.index, true);
                            }
                        }
                    }
                }
            }
        }
    }
}
