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

    Layout.fillWidth: verticalPanel
    Layout.fillHeight: horizontalPanel
    Layout.preferredWidth: horizontalPanel ? height : Kirigami.Units.iconSizes.large
    Layout.preferredHeight: verticalPanel ? width : Kirigami.Units.iconSizes.large
    Layout.minimumWidth: horizontalPanel ? Math.max(20, height - 2) : 28
    Layout.minimumHeight: verticalPanel ? Math.max(20, width - 2) : 28
    implicitWidth: 48
    implicitHeight: 48

    property int wheelDeltaAccumulator: 0
    property int hoveredQuadrant: -1
    property int execCounter: 0

    TaskManager.VirtualDesktopInfo {
        id: vdi
    }

    P5Support.DataSource {
        id: runner
        engine: "executable"
        onNewData: (sourceName, data) => {
            disconnectSource(sourceName);
        }
    }

    readonly property int desktopCount: Math.max(1, vdi.numberOfDesktops)
    readonly property int gridRows: {
        const count = desktopCount;
        const reported = vdi.desktopLayoutRows;
        if (reported > 0) {
            return Math.max(1, Math.min(count, reported));
        }
        return count >= 4 ? 2 : 1;
    }
    readonly property int gridCols: Math.max(1, Math.ceil(desktopCount / gridRows))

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

    function triggerExpo() {
        // KWin 6.7 ships Grid View (the Unity-like Expo) as a mode of the Overview effect, with its own
        // 'Grid View' global shortcut under component 'kwin'. The mode is user-configurable; falls back to 'Overview' if the shortcut is not registered.
        // A unique counter is appended so the DataSource always fires.
        root.execCounter += 1;
        // Mode -> KWin global shortcut: 0 Grid View, 1 Overview, 2 Present Windows (current), 3 Present Windows (all)
        const shortcuts = ["Grid View", "Overview", "Expose", "ExposeAll"];
        const wanted = shortcuts[Math.max(0, Math.min(shortcuts.length - 1, Plasmoid.configuration.expoMode))];
        const cmd = "sh -c '"
            + "Q=$(command -v qdbus6 || command -v qdbus || true); "
            + "[ -n \"$Q\" ] || exit 0; "
            + "N=$(\"$Q\" org.kde.kglobalaccel /component/kwin org.kde.kglobalaccel.Component.shortcutNames 2>/dev/null || true); "
            + "S=\"" + wanted + "\"; "
            + "if ! printf \"%s\\n\" \"$N\" | grep -Fxq \"$S\"; then S=Overview; fi; "
            + "\"$Q\" org.kde.kglobalaccel /component/kwin org.kde.kglobalaccel.Component.invokeShortcut \"$S\" >/dev/null 2>&1"
            + "' # " + root.execCounter;
        runner.connectSource(cmd);
    }

    function activateWorkspace(idx) {
        // VirtualDesktopInfo has no invokable requestActivate() in Plasma 6; switch via KWin D-Bus
        // (desktop numbers are 1-based).
        const ids = vdi.desktopIds;
        if (ids && idx >= 0 && idx < ids.length) {
            root.execCounter += 1;
            runner.connectSource("sh -c 'Q=$(command -v qdbus6 || command -v qdbus); "
                + "[ -n \"$Q\" ] && \"$Q\" org.kde.KWin /KWin org.kde.KWin.setCurrentDesktop "
                + (idx + 1) + " >/dev/null 2>&1' # " + root.execCounter);
        }
    }

    Plasmoid.contextualActions: [
        PlasmaCore.Action {
            text: i18n("Open Workspace Grid (Expo)")
            icon.name: "preferences-desktop-virtual"
            onTriggered: root.triggerExpo()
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
        anchors.fill: parent

        readonly property int tileSpan: {
            const avail = Math.min(width, height);
            const pad = root.horizontalPanel ? 4 : 10;
            return Math.min(46, Math.max(18, Math.round(avail - pad)));
        }

        function quadrantAtContainer(cx, cy) {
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
            anchors.fill: parent
            mainText: i18n("Workspaces — %1", root.currentDesktopName)
            subText: Plasmoid.configuration.clickOpensExpo
                ? i18n("Click for 2×2 Workspace Grid (Expo) • Middle-click quadrant or scroll to switch")
                : i18n("Click quadrant or scroll to switch workspaces")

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
                    if (mouse.button === Qt.MiddleButton || !Plasmoid.configuration.clickOpensExpo) {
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
                        const step = root.wheelDeltaAccumulator > 0 ? -1 : 1;
                        root.wheelDeltaAccumulator = 0;
                        const next = (root.currentIndex + step + root.desktopCount) % root.desktopCount;
                        root.activateWorkspace(next);
                    }
                    wheel.accepted = true;
                }
            }
        }

        Rectangle {
            id: tile
            width: container.tileSpan
            height: container.tileSpan
            anchors.centerIn: parent
            scale: mouseArea.pressed ? 0.93 : 1.0
            radius: Math.max(4, Math.round(width * 0.16))
            border.width: 1
            border.color: Qt.rgba(1, 1, 1, mouseArea.containsMouse ? 0.44 : 0.26)

            Behavior on scale {
                NumberAnimation { duration: 90 }
            }

            gradient: Gradient {
                GradientStop {
                    position: 0.0
                    color: mouseArea.containsMouse ? "#522F4D" : "#42243E"
                }
                GradientStop {
                    position: 0.55
                    color: mouseArea.containsMouse ? "#3B2037" : "#301A2D"
                }
                GradientStop {
                    position: 1.0
                    color: mouseArea.containsMouse ? "#281526" : "#21101F"
                }
            }

            Item {
                id: gridContainer
                readonly property int pad: Math.max(3, Math.round(tile.width * 0.115))
                readonly property int gap: tile.width >= 30 ? 2 : 1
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
                        readonly property bool isHovered: index === root.hoveredQuadrant && mouseArea.containsMouse

                        x: Math.round(col * (cellW + gridContainer.gap))
                        y: Math.round(row * (cellH + gridContainer.gap))
                        width: Math.max(3, Math.round((col + 1) * (cellW + gridContainer.gap) - gridContainer.gap) - x)
                        height: Math.max(3, Math.round((row + 1) * (cellH + gridContainer.gap) - gridContainer.gap) - y)
                        radius: Math.max(1.5, Math.round(Math.min(width, height) * 0.16))

                        color: isCurrent
                            ? Kirigami.Theme.highlightColor
                            : (isHovered ? "#5F435A" : "#463042")
                        border.width: 1
                        border.color: isCurrent
                            ? Qt.rgba(1, 1, 1, 0.80)
                            : Qt.rgba(1, 1, 1, isHovered ? 0.28 : 0.13)

                        Rectangle {
                            visible: cell.width >= 9 && cell.height >= 8
                            x: Math.max(2, Math.round(cell.width * 0.18))
                            y: Math.max(2, Math.round(cell.height * 0.22))
                            width: Math.max(3, Math.round(cell.width * 0.56))
                            height: Math.max(2, Math.round(cell.height * 0.48))
                            radius: 1
                            color: cell.isCurrent
                                ? Qt.rgba(1, 1, 1, 0.34)
                                : Qt.rgba(1, 1, 1, 0.14)
                        }
                    }
                }
            }

            Rectangle {
                anchors.left: parent.left
                anchors.right: parent.right
                anchors.top: parent.top
                anchors.margins: 1
                height: Math.round(parent.height * 0.42)
                radius: Math.max(3, tile.radius - 1)
                gradient: Gradient {
                    GradientStop { position: 0.0; color: Qt.rgba(1, 1, 1, 0.12) }
                    GradientStop { position: 1.0; color: Qt.rgba(1, 1, 1, 0.0) }
                }
            }
        }
    }
}
