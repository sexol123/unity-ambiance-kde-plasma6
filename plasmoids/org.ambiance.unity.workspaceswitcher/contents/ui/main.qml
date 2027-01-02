// SPDX-License-Identifier: MIT
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.kirigami as Kirigami
import org.kde.taskmanager as TaskManager
import org.kde.plasma.plasma5support as P5Support

PlasmoidItem {
    id: root

    preferredRepresentation: fullRepresentation

    readonly property bool verticalPanel: Plasmoid.formFactor === PlasmaCore.Types.Vertical
    readonly property bool horizontalPanel: Plasmoid.formFactor === PlasmaCore.Types.Horizontal

    readonly property int desktopCount: Math.max(1, vdi.numberOfDesktops)
    readonly property int gridRows: {
        const count = desktopCount;
        const overrideRows = Plasmoid.configuration.customGridRows;
        if (overrideRows > 0) {
            return Math.max(1, Math.min(count, overrideRows));
        }
        const reported = vdi.desktopLayoutRows;
        if (reported > 0) {
            return Math.max(1, Math.min(count, reported));
        }
        return count >= 4 ? 2 : 1;
    }
    readonly property int gridCols: Math.max(1, Math.ceil(desktopCount / gridRows))
    readonly property bool isPillStrip: horizontalPanel && gridRows === 1 && desktopCount > 1
    readonly property int pillStripDotSize: Math.max(6, Math.min(7, Math.round((Math.max(22, height) - 4) * 0.27)))
    readonly property int pillStripActiveWidth: Math.round(pillStripDotSize * 3.8)
    readonly property int pillStripGap: Math.max(5, Math.round(pillStripDotSize * 0.85))
    readonly property int pillStripPreferredWidth: Math.max(
        Math.max(28, height),
        pillStripActiveWidth + (desktopCount - 1) * (pillStripDotSize + pillStripGap) + 20
    )
    readonly property real horizontalGridAspect: Math.min(2.4, Math.max(1.0, (gridCols / gridRows) * 1.15))

    Layout.fillWidth: verticalPanel
    Layout.fillHeight: horizontalPanel
    Layout.preferredWidth: horizontalPanel
        ? (isPillStrip ? pillStripPreferredWidth : Math.round(Math.max(24, height) * horizontalGridAspect))
        : Kirigami.Units.iconSizes.large
    Layout.preferredHeight: verticalPanel ? width : Kirigami.Units.iconSizes.large
    Layout.minimumWidth: horizontalPanel
        ? (isPillStrip ? Math.max(44, pillStripPreferredWidth - 4) : Math.max(24, Math.round((Math.max(20, height) - 2) * horizontalGridAspect)))
        : 28
    Layout.minimumHeight: verticalPanel ? Math.max(20, width - 2) : 28
    implicitWidth: isPillStrip ? pillStripPreferredWidth : 48
    implicitHeight: 48

    property int wheelDeltaAccumulator: 0
    property int hoveredQuadrant: -1
    property int execCounter: 0

    // Per-desktop window counts, urgency flags, and window preview items computed from a single root TasksModel.
    property var desktopWindowCounts: ({})
    property var desktopUrgentFlags: ({})
    property var desktopWindowsMap: ({})
    property int currentDesktopWindowCount: 0

    TaskManager.VirtualDesktopInfo {
        id: vdi
        onDesktopIdsChanged: statsTimer.restart()
        onCurrentDesktopChanged: statsTimer.restart()
        onNumberOfDesktopsChanged: statsTimer.restart()
    }

    // Use ONE root TasksModel (never instantiate TasksModel inside a Repeater)
    // to avoid Wayland libtaskmanager model churn and crashes on reload/config edits.
    TaskManager.TasksModel {
        id: allTasks
        filterByVirtualDesktop: false
        filterByCurrentVirtualDesktop: false
        filterHidden: true
        groupMode: TaskManager.TasksModel.GroupDisabled
        sortMode: TaskManager.TasksModel.SortDisabled

        onCountChanged: statsTimer.restart()
        onDataChanged: statsTimer.restart()
        onRowsInserted: statsTimer.restart()
        onRowsRemoved: statsTimer.restart()
        onModelReset: statsTimer.restart()
    }

    Timer {
        id: statsTimer
        interval: 60
        repeat: false
        onTriggered: root.refreshWindowStats()
    }

    function refreshWindowStats() {
        const counts = {};
        const urgent = {};
        const winMap = {};
        const ids = vdi.desktopIds;
        if (!ids || ids.length === 0) {
            root.desktopWindowCounts = counts;
            root.desktopUrgentFlags = urgent;
            root.desktopWindowsMap = winMap;
            root.currentDesktopWindowCount = 0;
            return;
        }
        for (let d = 0; d < ids.length; ++d) {
            const key = String(ids[d]);
            counts[key] = 0;
            urgent[key] = false;
            winMap[key] = [];
        }
        const total = allTasks.count;
        for (let i = 0; i < total; ++i) {
            const idx = allTasks.index(i, 0);
            if (!idx.valid) {
                continue;
            }
            const isWin = allTasks.data(idx, TaskManager.AbstractTasksModel.IsWindow);
            if (!isWin) {
                continue;
            }
            const onAll = Boolean(allTasks.data(idx, TaskManager.AbstractTasksModel.IsOnAllVirtualDesktops));
            const demanding = Boolean(allTasks.data(idx, TaskManager.AbstractTasksModel.IsDemandingAttention));
            const rawTitle = String(allTasks.data(idx, Qt.DisplayRole) || allTasks.data(idx, TaskManager.AbstractTasksModel.AppName) || "");
            const appName = String(allTasks.data(idx, TaskManager.AbstractTasksModel.AppName) || "");
            const iconVal = allTasks.data(idx, Qt.DecorationRole);
            const isActiveWin = Boolean(allTasks.data(idx, TaskManager.AbstractTasksModel.IsActive));
            const isMinWin = Boolean(allTasks.data(idx, TaskManager.AbstractTasksModel.IsMinimized));
            const geom = allTasks.data(idx, TaskManager.AbstractTasksModel.Geometry);
            const sgeom = allTasks.data(idx, TaskManager.AbstractTasksModel.ScreenGeometry);

            let hasGeom = false;
            let rx = 0.08, ry = 0.08, rw = 0.72, rh = 0.72;
            if (geom && sgeom && sgeom.width > 0 && sgeom.height > 0 && geom.width > 0 && geom.height > 0) {
                hasGeom = true;
                rx = Math.max(0.0, Math.min(0.92, (geom.x - sgeom.x) / sgeom.width));
                ry = Math.max(0.0, Math.min(0.90, (geom.y - sgeom.y) / sgeom.height));
                rw = Math.max(0.14, Math.min(1.0 - rx, geom.width / sgeom.width));
                rh = Math.max(0.14, Math.min(1.0 - ry, geom.height / sgeom.height));
            }

            const winEntry = {
                title: rawTitle || appName || i18n("Window"),
                appName: appName,
                icon: iconVal,
                hasGeom: hasGeom,
                rx: rx,
                ry: ry,
                rw: rw,
                rh: rh,
                active: isActiveWin,
                minimized: isMinWin
            };

            if (onAll) {
                for (let d = 0; d < ids.length; ++d) {
                    const key = String(ids[d]);
                    counts[key] = (counts[key] || 0) + 1;
                    winMap[key].push(winEntry);
                    if (demanding) urgent[key] = true;
                }
            } else {
                const vds = allTasks.data(idx, TaskManager.AbstractTasksModel.VirtualDesktops);
                if (vds && vds.length !== undefined) {
                    for (let j = 0; j < vds.length; ++j) {
                        const key = String(vds[j]);
                        if (counts[key] !== undefined) {
                            counts[key] += 1;
                            winMap[key].push(winEntry);
                            if (demanding) urgent[key] = true;
                        }
                    }
                }
            }
        }
        root.desktopWindowCounts = counts;
        root.desktopUrgentFlags = urgent;
        root.desktopWindowsMap = winMap;
        const curKey = String(vdi.currentDesktop);
        root.currentDesktopWindowCount = counts[curKey] !== undefined ? counts[curKey] : 0;
    }

    function windowCountForIndex(idx) {
        const ids = vdi.desktopIds;
        if (!ids || idx < 0 || idx >= ids.length) return 0;
        const key = String(ids[idx]);
        return root.desktopWindowCounts[key] || 0;
    }

    function windowsForIndex(idx) {
        const ids = vdi.desktopIds;
        if (!ids || idx < 0 || idx >= ids.length) return [];
        const key = String(ids[idx]);
        return root.desktopWindowsMap[key] || [];
    }

    function desktopNameForIndex(idx) {
        const names = vdi.desktopNames;
        if (names && idx >= 0 && idx < names.length && names[idx]) {
            return names[idx];
        }
        return i18n("Workspace %1", idx + 1);
    }

    function isUrgentForIndex(idx) {
        const ids = vdi.desktopIds;
        if (!ids || idx < 0 || idx >= ids.length) return false;
        const key = String(ids[idx]);
        return Boolean(root.desktopUrgentFlags[key]);
    }

    Component.onCompleted: statsTimer.restart()

    P5Support.DataSource {
        id: runner
        engine: "executable"
        onNewData: (sourceName, data) => {
            disconnectSource(sourceName);
        }
    }

    readonly property int currentIndex: {
        const ids = vdi.desktopIds;
        const cur = vdi.currentDesktop;
        if (!ids || ids.length === 0) {
            return 0;
        }
        for (let i = 0; i < ids.length; ++i) {
            if (ids[i] === cur) {
                return i;
            }
        }
        return 0;
    }

    readonly property string currentDesktopName: {
        const names = vdi.desktopNames;
        const idx = currentIndex;
        if (names && idx >= 0 && idx < names.length && names[idx]) {
            return names[idx];
        }
        return i18n("Workspace %1", idx + 1);
    }

    readonly property int tileStyle: Plasmoid.configuration.tileStyle
    readonly property bool isTransparentTile: tileStyle === 3
    readonly property bool isFlatTile: tileStyle === 2 || tileStyle === 5
    readonly property bool isSystemBreezeTile: tileStyle === 5
    readonly property real tileBgAlpha: isTransparentTile ? 0.0 : Math.max(0.2, Math.min(1.0, Plasmoid.configuration.tileOpacity / 100.0))
    readonly property color safeCustomTileColor: Plasmoid.configuration.customTileColor ? Plasmoid.configuration.customTileColor : "#301A2D"
    readonly property color safeCustomActiveColor: Plasmoid.configuration.customActiveColor ? Plasmoid.configuration.customActiveColor : "#DD4814"
    readonly property color panelBgColor: Kirigami.Theme.backgroundColor
    readonly property bool isDarkPanelBg: (panelBgColor.r * 0.299 + panelBgColor.g * 0.587 + panelBgColor.b * 0.114) < 0.5
    readonly property bool isLightTile: {
        if (isSystemBreezeTile) return !isDarkPanelBg;
        if (tileStyle === 4) return (safeCustomTileColor.r * 0.299 + safeCustomTileColor.g * 0.587 + safeCustomTileColor.b * 0.114) >= 0.5;
        if (isTransparentTile) return !isDarkPanelBg;
        return false;
    }

    readonly property color activeCellColor: {
        switch (Plasmoid.configuration.activeHighlightStyle) {
        case 1:
            return "#DD4814";
        case 2:
            return "#7C7972";
        case 3:
            return safeCustomActiveColor;
        default:
            return Kirigami.Theme.highlightColor;
        }
    }

    readonly property color inactiveCellColor: {
        switch (tileStyle) {
        case 1:
            return "#3B3A36";
        case 2:
            return "#383733";
        case 3:
            return isDarkPanelBg ? Qt.rgba(1, 1, 1, 0.16) : Qt.rgba(0, 0, 0, 0.14);
        case 4:
            return isLightTile ? Qt.darker(safeCustomTileColor, 1.16) : Qt.lighter(safeCustomTileColor, 1.32);
        case 5:
            return isDarkPanelBg ? "#3D434B" : "#B8C0C8";
        default:
            return "#463042";
        }
    }

    readonly property color hoveredCellColor: {
        switch (tileStyle) {
        case 1:
            return "#52504A";
        case 2:
            return "#4E4D47";
        case 3:
            return isDarkPanelBg ? Qt.rgba(1, 1, 1, 0.30) : Qt.rgba(0, 0, 0, 0.24);
        case 4:
            return isLightTile ? Qt.darker(safeCustomTileColor, 1.28) : Qt.lighter(safeCustomTileColor, 1.60);
        case 5:
            return isDarkPanelBg ? "#4D545E" : "#A2ADB9";
        default:
            return "#5F435A";
        }
    }

    function invokeKWinShortcut(shortcutName, fallbackShortcut) {
        root.execCounter += 1;
        const fb = fallbackShortcut || "Overview";
        const cmd = "sh -c '"
            + "Q=$(command -v qdbus6 || command -v qdbus-qt6 || command -v qdbus || true); "
            + "[ -n \"$Q\" ] || exit 0; "
            + "N=$(\"$Q\" org.kde.kglobalaccel /component/kwin org.kde.kglobalaccel.Component.shortcutNames 2>/dev/null || true); "
            + "S=\"" + shortcutName + "\"; "
            + "if ! printf \"%s\\n\" \"$N\" | grep -Fxq \"$S\"; then S=\"" + fb + "\"; fi; "
            + "\"$Q\" org.kde.kglobalaccel /component/kwin org.kde.kglobalaccel.Component.invokeShortcut \"$S\" >/dev/null 2>&1"
            + "' # " + root.execCounter;
        runner.connectSource(cmd);
    }

    function triggerShowDesktop() {
        invokeKWinShortcut("Show Desktop", "Overview");
    }

    function triggerExpoMode(mode) {
        if (mode === 4) {
            triggerShowDesktop();
            return;
        }
        const shortcuts = ["Grid View", "Overview", "Expose", "ExposeAll"];
        const wanted = shortcuts[Math.max(0, Math.min(shortcuts.length - 1, mode))];
        invokeKWinShortcut(wanted, "Overview");
    }

    function triggerExpo() {
        triggerExpoMode(Plasmoid.configuration.expoMode);
    }

    function triggerMiddleClick(targetIdx) {
        switch (Plasmoid.configuration.middleClickAction) {
        case 0:
            activateWorkspace(targetIdx);
            break;
        case 1:
            invokeKWinShortcut("Overview", "Grid View");
            break;
        case 2:
            invokeKWinShortcut("Grid View", "Overview");
            break;
        case 3:
            invokeKWinShortcut("ExposeAll", "Overview");
            break;
        case 4:
            invokeKWinShortcut("Expose", "Overview");
            break;
        case 5:
            activateWorkspace((root.currentIndex + 1) % root.desktopCount);
            break;
        case 6:
            triggerShowDesktop();
            break;
        case 7:
        default:
            break;
        }
    }

    function activateWorkspace(idx) {
        const ids = vdi.desktopIds;
        if (ids && idx >= 0 && idx < ids.length) {
            root.execCounter += 1;
            runner.connectSource("sh -c 'Q=$(command -v qdbus6 || command -v qdbus-qt6 || command -v qdbus); "
                + "[ -n \"$Q\" ] && \"$Q\" org.kde.KWin /KWin org.kde.KWin.setCurrentDesktop "
                + (idx + 1) + " >/dev/null 2>&1' # " + root.execCounter);
        }
    }

    Plasmoid.contextualActions: [
        PlasmaCore.Action {
            text: i18n("Open Workspace Grid (Expo)")
            icon.name: "preferences-desktop-virtual"
            onTriggered: root.invokeKWinShortcut("Grid View", "Overview")
        },
        PlasmaCore.Action {
            text: i18n("Open Overview")
            icon.name: "view-grid"
            onTriggered: root.invokeKWinShortcut("Overview", "Grid View")
        },
        PlasmaCore.Action {
            text: i18n("Present Windows (All Workspaces)")
            icon.name: "window-duplicate"
            onTriggered: root.invokeKWinShortcut("ExposeAll", "Overview")
        },
        PlasmaCore.Action {
            text: i18n("Next Workspace")
            icon.name: "go-next"
            enabled: root.desktopCount > 1
            onTriggered: root.activateWorkspace((root.currentIndex + 1) % root.desktopCount)
        },
        PlasmaCore.Action {
            text: i18n("Previous Workspace")
            icon.name: "go-previous"
            enabled: root.desktopCount > 1
            onTriggered: root.activateWorkspace((root.currentIndex - 1 + root.desktopCount) % root.desktopCount)
        }
    ]

    fullRepresentation: Item {
        id: container

        readonly property int tileSpan: {
            const avail = root.horizontalPanel ? height : Math.min(width, height);
            const pad = root.horizontalPanel ? 4 : 10;
            const autoSpan = Math.min(46, Math.max(18, Math.round(avail - pad)));
            const custom = Plasmoid.configuration.tileSize;
            if (custom > 0) {
                return Math.min(Math.max(18, Math.round(avail - 2)), custom);
            }
            return autoSpan;
        }
        readonly property int tileHeight: root.isPillStrip
            ? Math.max(16, Math.min(24, tileSpan))
            : tileSpan
        readonly property int tileWidth: root.isPillStrip
            ? Math.max(tileHeight + 10, Math.min(Math.max(24, width - 4), root.pillStripPreferredWidth - 6))
            : (root.horizontalPanel ? Math.min(Math.max(tileSpan, width - 4), Math.round(tileSpan * root.horizontalGridAspect)) : tileSpan)

        function quadrantAtContainer(cx, cy) {
            if (root.isPillStrip && pillRow.width > 0) {
                const ptPill = container.mapToItem(pillRow, cx, cy);
                let bestIdx = root.currentIndex;
                let bestDist = 1e9;
                for (let i = 0; i < pillRepeater.count; ++i) {
                    const item = pillRepeater.itemAt(i);
                    if (!item) continue;
                    const mid = item.x + item.width * 0.5;
                    const dist = Math.abs(ptPill.x - mid);
                    if (dist < bestDist) {
                        bestDist = dist;
                        bestIdx = i;
                    }
                }
                return Math.max(0, Math.min(root.desktopCount - 1, bestIdx));
            }
            if (gridContainer.width <= 0 || gridContainer.height <= 0) {
                return root.currentIndex;
            }
            const pt = container.mapToItem(gridContainer, cx, cy);
            const gx = Math.max(0, Math.min(gridContainer.width - 1, pt.x));
            const gy = Math.max(0, Math.min(gridContainer.height - 1, pt.y));
            const col = Math.min(root.gridCols - 1, Math.floor((gx / gridContainer.width) * root.gridCols));
            const row = Math.min(root.gridRows - 1, Math.floor((gy / gridContainer.height) * root.gridRows));
            return Math.min(root.desktopCount - 1, row * root.gridCols + col);
        }

        PlasmaCore.ToolTipArea {
            id: tooltipArea
            anchors.fill: parent
            active: Plasmoid.configuration.showTooltip

            readonly property int previewIndex: (Plasmoid.configuration.showHoverWorkspacePreview && root.hoveredQuadrant >= 0)
                ? root.hoveredQuadrant
                : root.currentIndex
            readonly property string previewName: root.desktopNameForIndex(previewIndex)
            readonly property var previewWindows: root.windowsForIndex(previewIndex)
            readonly property int previewWinCount: root.windowCountForIndex(previewIndex)

            mainText: {
                if (Plasmoid.configuration.showWindowCountInTooltip) {
                    return i18np("%2 — %1 window", "%2 — %1 windows", previewWinCount, previewName);
                }
                return i18n("Workspaces — %1", previewName);
            }
            subText: {
                let clickHint = i18n("Click quadrant to switch workspaces");
                if (Plasmoid.configuration.clickOpensExpo) {
                    const mode = Plasmoid.configuration.expoMode;
                    if (mode === 1) {
                        clickHint = i18n("Click for Overview");
                    } else if (mode === 2) {
                        clickHint = i18n("Click for Present Windows");
                    } else if (mode === 3) {
                        clickHint = i18n("Click for Present Windows (All)");
                    } else if (mode === 4) {
                        clickHint = i18n("Click to Show Desktop");
                    } else {
                        clickHint = i18n("Click for Workspace Grid (Expo)");
                    }
                }
                return Plasmoid.configuration.scrollSwitchesWorkspace
                    ? i18n("%1 • Scroll to switch", clickHint)
                    : clickHint;
            }
            mainItem: Plasmoid.configuration.showHoverWorkspacePreview ? previewTooltipLoader.item : null

            Loader {
                id: previewTooltipLoader
                visible: false
                active: Plasmoid.configuration.showHoverWorkspacePreview
                sourceComponent: previewTooltipComponent
            }

            Component {
                id: previewTooltipComponent

                Item {
                    id: previewTooltipContent
                    visible: parent !== tooltipArea && parent !== previewTooltipLoader
                    implicitWidth: 236
                    implicitHeight: previewCol.implicitHeight + 12

                    readonly property bool isDarkTooltipBg: (
                        Kirigami.Theme.backgroundColor.r * 0.299
                        + Kirigami.Theme.backgroundColor.g * 0.587
                        + Kirigami.Theme.backgroundColor.b * 0.114
                    ) < 0.5

                    ColumnLayout {
                    id: previewCol
                    anchors.left: parent.left
                    anchors.right: parent.right
                    anchors.top: parent.top
                    anchors.margins: 6
                    spacing: 6

                    RowLayout {
                        Layout.fillWidth: true
                        spacing: 6

                        Text {
                            Layout.fillWidth: true
                            text: tooltipArea.previewName
                            color: Kirigami.Theme.textColor
                            font.bold: true
                            font.pixelSize: Kirigami.Theme.defaultFont.pixelSize
                            elide: Text.ElideRight
                        }

                        Rectangle {
                            visible: tooltipArea.previewIndex === root.currentIndex
                            color: Qt.rgba(root.activeCellColor.r, root.activeCellColor.g, root.activeCellColor.b, 0.22)
                            border.width: 1
                            border.color: root.activeCellColor
                            radius: 4
                            implicitWidth: activeLbl.implicitWidth + 10
                            implicitHeight: activeLbl.implicitHeight + 4

                            Text {
                                id: activeLbl
                                anchors.centerIn: parent
                                text: i18n("Active")
                                color: Kirigami.Theme.textColor
                                font.pixelSize: Math.max(9, Kirigami.Theme.smallFont.pixelSize)
                                font.bold: true
                            }
                        }

                        Text {
                            visible: Plasmoid.configuration.showWindowCountInTooltip
                            text: i18np("%1 win", "%1 wins", tooltipArea.previewWinCount)
                            color: Kirigami.Theme.textColor
                            opacity: 0.72
                            font.pixelSize: Math.max(9, Kirigami.Theme.smallFont.pixelSize)
                        }
                    }

                    // Mini desktop spatial preview canvas
                    Rectangle {
                        id: miniCanvas
                        Layout.fillWidth: true
                        implicitHeight: 112
                        radius: 6
                        clip: true
                        color: previewTooltipContent.isDarkTooltipBg
                            ? Qt.rgba(0.11, 0.13, 0.16, 0.92)
                            : Qt.rgba(0.84, 0.87, 0.91, 0.92)
                        border.width: 1
                        border.color: tooltipArea.previewIndex === root.currentIndex
                            ? root.activeCellColor
                            : (previewTooltipContent.isDarkTooltipBg ? Qt.rgba(1, 1, 1, 0.16) : Qt.rgba(0, 0, 0, 0.16))

                        Text {
                            visible: tooltipArea.previewWindows.length === 0
                            anchors.centerIn: parent
                            text: i18n("Empty workspace")
                            color: Kirigami.Theme.textColor
                            opacity: 0.55
                            font.pixelSize: Math.max(10, Kirigami.Theme.smallFont.pixelSize)
                        }

                        Repeater {
                            model: tooltipArea.previewWindows.slice(0, 6)

                            delegate: Rectangle {
                                required property var modelData
                                required property int index

                                readonly property real fallbackX: 0.08 + (index % 3) * 0.16
                                readonly property real fallbackY: 0.10 + Math.floor(index / 3) * 0.24
                                readonly property real useX: modelData.hasGeom ? modelData.rx : fallbackX
                                readonly property real useY: modelData.hasGeom ? modelData.ry : fallbackY
                                readonly property real useW: modelData.hasGeom ? modelData.rw : 0.56
                                readonly property real useH: modelData.hasGeom ? modelData.rh : 0.58

                                visible: !modelData.minimized
                                x: Math.round(6 + useX * (miniCanvas.width - 12))
                                y: Math.round(6 + useY * (miniCanvas.height - 12))
                                width: Math.max(24, Math.round(useW * (miniCanvas.width - 12)))
                                height: Math.max(18, Math.round(useH * (miniCanvas.height - 12)))
                                radius: 3
                                color: modelData.active
                                    ? Qt.rgba(root.activeCellColor.r, root.activeCellColor.g, root.activeCellColor.b, 0.34)
                                    : (previewTooltipContent.isDarkTooltipBg ? Qt.rgba(1, 1, 1, 0.15) : Qt.rgba(1, 1, 1, 0.85))
                                border.width: 1
                                border.color: modelData.active
                                    ? root.activeCellColor
                                    : (previewTooltipContent.isDarkTooltipBg ? Qt.rgba(1, 1, 1, 0.30) : Qt.rgba(0, 0, 0, 0.24))

                                Kirigami.Icon {
                                    anchors.centerIn: parent
                                    width: Math.min(20, Math.max(12, Math.min(parent.width, parent.height) * 0.52))
                                    height: width
                                    source: modelData.icon || "window"
                                }
                            }
                        }
                    }

                    // Compact list of up to 4 open windows on the hovered workspace
                    ColumnLayout {
                        Layout.fillWidth: true
                        spacing: 3
                        visible: tooltipArea.previewWindows.length > 0

                        Repeater {
                            model: tooltipArea.previewWindows.slice(0, 4)

                            delegate: RowLayout {
                                required property var modelData
                                Layout.fillWidth: true
                                spacing: 5

                                Kirigami.Icon {
                                    Layout.preferredWidth: 14
                                    Layout.preferredHeight: 14
                                    source: modelData.icon || "window"
                                }

                                Text {
                                    Layout.fillWidth: true
                                    text: modelData.title
                                    color: Kirigami.Theme.textColor
                                    opacity: modelData.minimized ? 0.55 : 0.92
                                    font.pixelSize: Math.max(10, Kirigami.Theme.smallFont.pixelSize)
                                    elide: Text.ElideRight
                                }
                            }
                        }

                        Text {
                            visible: tooltipArea.previewWindows.length > 4
                            text: i18n("+%1 more", tooltipArea.previewWindows.length - 4)
                            color: Kirigami.Theme.textColor
                            opacity: 0.65
                            font.pixelSize: Math.max(9, Kirigami.Theme.smallFont.pixelSize)
                        }
                    }

                        Text {
                            Layout.fillWidth: true
                            text: tooltipArea.subText
                            color: Kirigami.Theme.textColor
                            opacity: 0.65
                            font.pixelSize: Math.max(9, Kirigami.Theme.smallFont.pixelSize)
                            elide: Text.ElideRight
                        }
                    }
                }
            }

            MouseArea {
                id: mouseArea
                anchors.fill: parent
                hoverEnabled: true
                acceptedButtons: Qt.LeftButton | Qt.MiddleButton

                onPositionChanged: (mouse) => {
                    root.hoveredQuadrant = container.quadrantAtContainer(mouse.x, mouse.y);
                }
                onExited: {
                    root.hoveredQuadrant = -1;
                }
                onClicked: (mouse) => {
                    const targetIdx = container.quadrantAtContainer(mouse.x, mouse.y);
                    if (mouse.button === Qt.MiddleButton) {
                        root.triggerMiddleClick(targetIdx);
                    } else if (!Plasmoid.configuration.clickOpensExpo) {
                        root.activateWorkspace(targetIdx);
                    } else {
                        root.triggerExpo();
                    }
                }
                onWheel: (wheel) => {
                    if (!Plasmoid.configuration.scrollSwitchesWorkspace || root.desktopCount <= 1) {
                        return;
                    }
                    const delta = wheel.angleDelta.y !== 0 ? wheel.angleDelta.y : wheel.angleDelta.x;
                    root.wheelDeltaAccumulator += delta;
                    if (Math.abs(root.wheelDeltaAccumulator) >= 120) {
                        const rawStep = root.wheelDeltaAccumulator > 0 ? -1 : 1;
                        const step = Plasmoid.configuration.invertScrollDirection ? -rawStep : rawStep;
                        root.wheelDeltaAccumulator = 0;
                        let next = root.currentIndex + step;
                        if (Plasmoid.configuration.wrapAroundScroll) {
                            next = (next + root.desktopCount) % root.desktopCount;
                        } else {
                            next = Math.max(0, Math.min(root.desktopCount - 1, next));
                        }
                        if (next !== root.currentIndex) {
                            root.activateWorkspace(next);
                        }
                    }
                    wheel.accepted = true;
                }
            }
        }

        Rectangle {
            id: tile
            width: container.tileWidth
            height: container.tileHeight
            anchors.centerIn: parent
            scale: (Plasmoid.configuration.pressAnimation && mouseArea.pressed) ? 0.94 : 1.0
            radius: root.isPillStrip
                ? Math.round(height / 2)
                : (Plasmoid.configuration.cornerRadius >= 0
                    ? Math.min(Math.round(Math.min(width, height) / 2), Plasmoid.configuration.cornerRadius)
                    : Math.max(4, Math.round(Math.min(width, height) * 0.16)))
            border.width: (!root.isPillStrip && !root.isTransparentTile && Plasmoid.configuration.showBorder) ? 1 : 0
            border.color: root.isLightTile
                ? Qt.rgba(0, 0, 0, mouseArea.containsMouse ? 0.30 : 0.18)
                : Qt.rgba(1, 1, 1, mouseArea.containsMouse ? 0.44 : 0.24)
            color: root.isPillStrip
                ? (mouseArea.containsMouse
                    ? (root.isLightTile
                        ? Qt.rgba(0, 0, 0, mouseArea.pressed ? 0.16 : 0.09)
                        : Qt.rgba(1, 1, 1, mouseArea.pressed ? 0.22 : 0.13))
                    : "transparent")
                : "transparent"

            Behavior on color {
                enabled: root.isPillStrip
                ColorAnimation { duration: 110 }
            }

            Behavior on scale {
                enabled: Plasmoid.configuration.pressAnimation
                NumberAnimation { duration: 90 }
            }

            Rectangle {
                id: tileBg
                anchors.fill: parent
                radius: tile.radius
                visible: !root.isTransparentTile && !root.isPillStrip
                opacity: root.tileBgAlpha

                readonly property color topStop: {
                    switch (root.tileStyle) {
                    case 1:
                        return mouseArea.containsMouse ? "#4B4A45" : "#3E3D39";
                    case 2:
                        return mouseArea.containsMouse ? "#3C3B37" : "#302F2C";
                    case 4:
                        return mouseArea.containsMouse
                            ? Qt.lighter(root.safeCustomTileColor, 1.32)
                            : Qt.lighter(root.safeCustomTileColor, 1.18);
                    case 5:
                        return root.isDarkPanelBg
                            ? (mouseArea.containsMouse ? "#373D44" : "#2E3339")
                            : (mouseArea.containsMouse ? "#D2D9E1" : "#DCE1E7");
                    default:
                        return mouseArea.containsMouse ? "#522F4D" : "#42243E";
                    }
                }
                readonly property color midStop: {
                    switch (root.tileStyle) {
                    case 1:
                        return mouseArea.containsMouse ? "#3C3B37" : "#32312E";
                    case 2:
                        return topStop;
                    case 4:
                        return mouseArea.containsMouse
                            ? Qt.lighter(root.safeCustomTileColor, 1.12)
                            : root.safeCustomTileColor;
                    case 5:
                        return root.isDarkPanelBg
                            ? (mouseArea.containsMouse ? "#2D3238" : "#25292E")
                            : (mouseArea.containsMouse ? "#C6CFD9" : "#CFD6DE");
                    default:
                        return mouseArea.containsMouse ? "#3B2037" : "#301A2D";
                    }
                }
                readonly property color botStop: {
                    switch (root.tileStyle) {
                    case 1:
                        return mouseArea.containsMouse ? "#2F2E2B" : "#262523";
                    case 2:
                        return topStop;
                    case 4:
                        return Qt.darker(root.safeCustomTileColor, 1.25);
                    case 5:
                        return midStop;
                    default:
                        return mouseArea.containsMouse ? "#281526" : "#21101F";
                    }
                }

                gradient: Gradient {
                    GradientStop { position: 0.0; color: tileBg.topStop }
                    GradientStop { position: 0.55; color: tileBg.midStop }
                    GradientStop { position: 1.0; color: tileBg.botStop }
                }
            }

            // Ubuntu 26.10 Activities-style pill strip for 1-row horizontal panels
            Row {
                id: pillRow
                visible: root.isPillStrip
                anchors.centerIn: parent
                spacing: root.pillStripGap

                Repeater {
                    id: pillRepeater
                    model: root.desktopCount

                    delegate: Rectangle {
                        id: pillDot
                        required property int index
                        readonly property bool isCurrent: index === root.currentIndex
                        readonly property bool isHovered: Plasmoid.configuration.highlightHoveredCell && index === root.hoveredQuadrant && mouseArea.containsMouse
                        readonly property int winCount: root.windowCountForIndex(index)
                        readonly property bool urgent: Plasmoid.configuration.highlightDemandingAttention && root.isUrgentForIndex(index)

                        width: isCurrent
                            ? root.pillStripActiveWidth
                            : (isHovered ? Math.round(root.pillStripDotSize * 1.45) : root.pillStripDotSize)
                        height: root.pillStripDotSize
                        radius: height / 2
                        color: {
                            if (urgent) return "#FFD166";
                            if (isCurrent) {
                                if (Plasmoid.configuration.activeHighlightStyle === 3) return root.activeCellColor;
                                return root.isLightTile ? "#2C2C2C" : "#FFFFFF";
                            }
                            if (isHovered) return root.isLightTile ? Qt.rgba(0.14, 0.15, 0.16, 0.72) : Qt.rgba(1, 1, 1, 0.78);
                            if (winCount > 0) return root.isLightTile ? Qt.rgba(0.14, 0.15, 0.16, 0.48) : Qt.rgba(1, 1, 1, 0.56);
                            return root.isLightTile ? Qt.rgba(0.14, 0.15, 0.16, 0.26) : Qt.rgba(1, 1, 1, 0.38);
                        }
                        border.width: 0
                        border.color: "transparent"

                        Behavior on width {
                            NumberAnimation { duration: 130; easing.type: Easing.OutCubic }
                        }
                        Behavior on color {
                            ColorAnimation { duration: 120 }
                        }
                    }
                }
            }

            Item {
                id: gridContainer
                visible: !root.isPillStrip
                readonly property int pad: root.isTransparentTile ? 1 : Math.max(3, Math.round(Math.min(tile.width, tile.height) * 0.115))
                readonly property int gap: Math.max(0, Math.min(6, Plasmoid.configuration.cellSpacing))
                x: pad
                y: pad
                width: Math.max(6, tile.width - pad * 2)
                height: Math.max(6, tile.height - pad * 2)

                Repeater {
                    model: root.desktopCount

                    delegate: Rectangle {
                        id: cell
                        required property int index

                        readonly property int row: Math.floor(index / root.gridCols)
                        readonly property int col: index % root.gridCols
                        readonly property real cellW: (gridContainer.width - (root.gridCols - 1) * gridContainer.gap) / root.gridCols
                        readonly property real cellH: (gridContainer.height - (root.gridRows - 1) * gridContainer.gap) / root.gridRows
                        readonly property bool isCurrent: index === root.currentIndex
                        readonly property bool isHovered: Plasmoid.configuration.highlightHoveredCell && index === root.hoveredQuadrant && mouseArea.containsMouse
                        readonly property int winCount: root.windowCountForIndex(index)
                        readonly property bool urgent: Plasmoid.configuration.highlightDemandingAttention && root.isUrgentForIndex(index)

                        x: Math.round(col * (cellW + gridContainer.gap))
                        y: Math.round(row * (cellH + gridContainer.gap))
                        width: Math.max(3, Math.round((col + 1) * (cellW + gridContainer.gap) - gridContainer.gap) - x)
                        height: Math.max(3, Math.round((row + 1) * (cellH + gridContainer.gap) - gridContainer.gap) - y)
                        radius: Math.max(1.5, Math.round(Math.min(width, height) * 0.16))

                        color: isCurrent
                            ? root.activeCellColor
                            : (isHovered ? root.hoveredCellColor : root.inactiveCellColor)
                        border.width: 1
                        border.color: urgent
                            ? "#FFD166"
                            : (isCurrent
                                ? Qt.rgba(1, 1, 1, 0.85)
                                : (root.isLightTile
                                    ? Qt.rgba(0, 0, 0, isHovered ? 0.38 : 0.18)
                                    : Qt.rgba(1, 1, 1, isHovered ? 0.34 : 0.14)))

                        // Live window indicators (mode 1) or classic static miniature (mode 2)
                        Rectangle {
                            id: primaryWinRect
                            visible: {
                                if (Plasmoid.configuration.showWorkspaceNumbers) return false;
                                if (cell.width < 8 || cell.height < 7) return false;
                                if (Plasmoid.configuration.windowPreviewMode === 2) return true;
                                if (Plasmoid.configuration.windowPreviewMode === 1) return cell.winCount >= 1;
                                return false;
                            }
                            x: Math.max(2, Math.round(cell.width * 0.16))
                            y: Math.max(2, Math.round(cell.height * 0.20))
                            width: Math.max(3, Math.round(cell.width * (cell.winCount > 1 && Plasmoid.configuration.windowPreviewMode === 1 ? 0.48 : 0.58)))
                            height: Math.max(2, Math.round(cell.height * (cell.winCount > 1 && Plasmoid.configuration.windowPreviewMode === 1 ? 0.42 : 0.48)))
                            radius: 1
                            color: cell.isCurrent
                                ? Qt.rgba(1, 1, 1, 0.44)
                                : (root.isLightTile ? Qt.rgba(0.14, 0.15, 0.16, 0.28) : Qt.rgba(1, 1, 1, 0.24))
                        }

                        // Second overlapping miniature when 2+ windows are open (live mode)
                        Rectangle {
                            visible: !Plasmoid.configuration.showWorkspaceNumbers
                                && Plasmoid.configuration.windowPreviewMode === 1
                                && cell.winCount >= 2
                                && cell.width >= 10 && cell.height >= 9
                            x: Math.round(cell.width * 0.36)
                            y: Math.round(cell.height * 0.40)
                            width: Math.max(3, Math.round(cell.width * 0.48))
                            height: Math.max(2, Math.round(cell.height * 0.42))
                            radius: 1
                            color: cell.isCurrent
                                ? Qt.rgba(1, 1, 1, 0.64)
                                : (root.isLightTile ? Qt.rgba(0.14, 0.15, 0.16, 0.44) : Qt.rgba(1, 1, 1, 0.38))
                        }

                        // Optional workspace number label (1, 2, 3, 4)
                        Text {
                            visible: Plasmoid.configuration.showWorkspaceNumbers && cell.width >= 8 && cell.height >= 8
                            anchors.centerIn: parent
                            text: String(cell.index + 1)
                            color: cell.isCurrent
                                ? "#FFFFFF"
                                : (root.isLightTile
                                    ? Qt.rgba(0.14, 0.15, 0.16, cell.winCount > 0 ? 0.92 : 0.65)
                                    : Qt.rgba(1, 1, 1, cell.winCount > 0 ? 0.90 : 0.60))
                            font.pixelSize: Math.max(7, Math.min(13, Math.round(Math.min(cell.width, cell.height) * 0.62)))
                            font.bold: cell.isCurrent
                            renderType: Text.QtRendering
                        }

                        // Urgent / demanding-attention dot
                        Rectangle {
                            visible: cell.urgent && cell.width >= 8 && cell.height >= 8
                            width: Math.max(3, Math.round(Math.min(cell.width, cell.height) * 0.24))
                            height: width
                            radius: width / 2
                            anchors.top: parent.top
                            anchors.right: parent.right
                            anchors.margins: 1.5
                            color: "#FFD166"
                        }
                    }
                }
            }

            Rectangle {
                visible: !root.isTransparentTile && !root.isFlatTile && !root.isPillStrip && Plasmoid.configuration.showGlossHighlight
                anchors.left: parent.left
                anchors.right: parent.right
                anchors.top: parent.top
                anchors.margins: 1
                height: Math.round(parent.height * 0.42)
                radius: tile.radius > 0 ? Math.max(1, tile.radius - 1) : 0
                gradient: Gradient {
                    GradientStop { position: 0.0; color: Qt.rgba(1, 1, 1, 0.13) }
                    GradientStop { position: 1.0; color: Qt.rgba(1, 1, 1, 0.0) }
                }
            }
        }
    }
}
