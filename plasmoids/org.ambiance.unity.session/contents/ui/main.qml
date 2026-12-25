// SPDX-License-Identifier: MIT
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.kirigami as Kirigami
import org.kde.coreaddons as KCoreAddons
import org.kde.plasma.private.sessions as Sessions
import org.kde.plasma.plasma5support as P5Support

PlasmoidItem {
    id: root

    preferredRepresentation: compactRepresentation

    property int execCounter: 0

    KCoreAddons.KUser {
        id: currentUser
    }

    Sessions.SessionManagement {
        id: sm
    }

    P5Support.DataSource {
        id: runner
        engine: "executable"
        onNewData: (sourceName, data) => {
            disconnectSource(sourceName);
        }
    }

    readonly property string userDisplayName: {
        const fn = String(currentUser.fullName || "").trim();
        if (fn.length > 0) return fn;
        const ln = String(currentUser.loginName || "").trim();
        return ln.length > 0 ? ln : i18n("Session User");
    }

    readonly property int confirmMode: Plasmoid.configuration.confirmPrompts
        ? Sessions.SessionManagement.ForcePrompt
        : Sessions.SessionManagement.Skip

    function runShell(cmd) {
        root.execCounter += 1;
        runner.connectSource("sh -c '" + cmd + "' # " + root.execCounter);
    }

    function openAboutComputer() {
        root.expanded = false;
        runShell("if command -v kinfocenter >/dev/null 2>&1; then nohup kinfocenter >/dev/null 2>&1 & elif command -v systemsettings >/dev/null 2>&1; then nohup systemsettings kcm_about-distro >/dev/null 2>&1 & fi");
    }

    function openHelp() {
        root.expanded = false;
        runShell("if command -v khelpcenter >/dev/null 2>&1; then nohup khelpcenter >/dev/null 2>&1 & else nohup xdg-open https://docs.kde.org >/dev/null 2>&1 & fi");
    }

    function openUnityConfigurator() {
        root.expanded = false;
        runShell("if command -v gtk-launch >/dev/null 2>&1 && [ -f \"${XDG_DATA_HOME:-$HOME/.local/share}/applications/unity-ambiance-configurator.desktop\" ]; then nohup gtk-launch unity-ambiance-configurator >/dev/null 2>&1 & elif command -v unity-ambiance-configurator >/dev/null 2>&1; then nohup unity-ambiance-configurator >/dev/null 2>&1 & fi");
    }

    function openSystemSettings() {
        root.expanded = false;
        runShell("if command -v systemsettings >/dev/null 2>&1; then nohup systemsettings >/dev/null 2>&1 & fi");
    }

    function triggerUserAction() {
        root.expanded = false;
        if (sm.canSwitchUser) {
            sm.switchUser();
        } else {
            runShell("if command -v systemsettings >/dev/null 2>&1; then nohup systemsettings kcm_users >/dev/null 2>&1 & fi");
        }
    }

    function triggerLock() {
        root.expanded = false;
        if (sm.canLock) {
            sm.lock();
        } else {
            runShell("loginctl lock-session >/dev/null 2>&1 || true");
        }
    }

    function triggerLogout() {
        root.expanded = false;
        sm.requestLogout(root.confirmMode);
    }

    function triggerSuspend() {
        root.expanded = false;
        if (sm.canSuspend) {
            sm.suspend();
        }
    }

    function triggerReboot() {
        root.expanded = false;
        sm.requestReboot(root.confirmMode);
    }

    function triggerShutdown() {
        root.expanded = false;
        sm.requestShutdown(root.confirmMode);
    }

    Plasmoid.contextualActions: [
        PlasmaCore.Action {
            text: i18n("About This Computer")
            icon.name: "help-about"
            onTriggered: root.openAboutComputer()
        },
        PlasmaCore.Action {
            text: i18n("System Settings...")
            icon.name: "preferences-system"
            onTriggered: root.openSystemSettings()
        },
        PlasmaCore.Action {
            text: i18n("Lock Screen")
            icon.name: "system-lock-screen"
            enabled: sm.canLock
            onTriggered: root.triggerLock()
        },
        PlasmaCore.Action {
            text: i18n("Log Out...")
            icon.name: "system-log-out"
            enabled: sm.canLogout
            onTriggered: root.triggerLogout()
        },
        PlasmaCore.Action {
            text: i18n("Shut Down...")
            icon.name: "system-shutdown"
            enabled: sm.canShutdown
            onTriggered: root.triggerShutdown()
        }
    ]

    compactRepresentation: Item {
        id: compactBtn

        readonly property bool verticalPanel: Plasmoid.formFactor === PlasmaCore.Types.Vertical
        readonly property bool showLabel: Plasmoid.configuration.showUserNameInPanel && !verticalPanel
        readonly property color bgColor: Kirigami.Theme.backgroundColor
        readonly property bool isDarkPanel: (bgColor.r * 0.299 + bgColor.g * 0.587 + bgColor.b * 0.114) < 0.5

        Layout.fillHeight: !verticalPanel
        Layout.fillWidth: verticalPanel
        Layout.minimumWidth: showLabel ? Math.max(30, compactRow.implicitWidth + 12) : (verticalPanel ? -1 : Math.max(24, height + 4))
        Layout.preferredWidth: Layout.minimumWidth
        Layout.minimumHeight: verticalPanel ? Math.max(24, width) : 20
        Layout.preferredHeight: verticalPanel ? Layout.minimumHeight : -1

        Rectangle {
            anchors.fill: parent
            radius: 3
            color: {
                if (root.expanded) {
                    return compactBtn.isDarkPanel ? Qt.rgba(1, 1, 1, 0.10) : Qt.rgba(0, 0, 0, 0.08);
                }
                if (compactMouse.containsMouse) {
                    return compactBtn.isDarkPanel ? Qt.rgba(1, 1, 1, 0.12) : Qt.rgba(0, 0, 0, 0.07);
                }
                return "transparent";
            }
        }

        // Classic Unity 7 accent edge indicator bar when the menu is open
        Rectangle {
            visible: root.expanded
            readonly property bool isBottom: Plasmoid.location === PlasmaCore.Types.BottomEdge
            readonly property bool isLeft: Plasmoid.location === PlasmaCore.Types.LeftEdge
            readonly property bool isRight: Plasmoid.location === PlasmaCore.Types.RightEdge
            anchors.left: isRight ? undefined : parent.left
            anchors.right: isLeft ? undefined : parent.right
            anchors.top: isBottom ? parent.top : (isLeft || isRight ? parent.top : undefined)
            anchors.bottom: (isBottom || isLeft || isRight) ? (isLeft || isRight ? parent.bottom : undefined) : parent.bottom
            width: (isLeft || isRight) ? 2 : undefined
            height: (isLeft || isRight) ? undefined : 2
            color: Kirigami.Theme.highlightColor
        }

        RowLayout {
            id: compactRow
            anchors.centerIn: parent
            spacing: 5

            Kirigami.Icon {
                id: powerIcon
                Layout.preferredWidth: Math.min(18, Math.max(14, compactBtn.height - 6))
                Layout.preferredHeight: Layout.preferredWidth
                source: "system-shutdown-symbolic"
                fallback: "system-shutdown"
                isMask: true
                color: Kirigami.Theme.textColor
            }

            Text {
                visible: compactBtn.showLabel
                text: root.userDisplayName
                color: Kirigami.Theme.textColor
                font: Kirigami.Theme.defaultFont
                elide: Text.ElideRight
                Layout.maximumWidth: 140
            }
        }

        PlasmaCore.ToolTipArea {
            anchors.fill: parent
            mainText: i18n("Session & Power — %1", root.userDisplayName)
            subText: i18n("Click for About, Settings, Lock, Log Out, Suspend & Shut Down")

            MouseArea {
                id: compactMouse
                anchors.fill: parent
                hoverEnabled: true
                onClicked: root.expanded = !root.expanded
            }
        }
    }

    component SessionMenuItem: Rectangle {
        id: itemRoot
        property string label: ""
        property string iconSource: ""
        property string badgeColor: ""
        property bool itemEnabled: true
        property bool useMaskIcon: true
        signal triggered()

        Layout.fillWidth: true
        implicitHeight: 28
        radius: 4
        color: (itemEnabled && rowMouse.containsMouse) ? Kirigami.Theme.highlightColor : "transparent"
        opacity: itemEnabled ? 1.0 : 0.45

        RowLayout {
            anchors.fill: parent
            anchors.leftMargin: 10
            anchors.rightMargin: 10
            spacing: 8

            Item {
                Layout.preferredWidth: 16
                Layout.preferredHeight: 16

                Rectangle {
                    visible: itemRoot.badgeColor.length > 0
                    anchors.fill: parent
                    radius: width / 2
                    color: itemRoot.badgeColor.length > 0 ? itemRoot.badgeColor : "transparent"
                }

                Kirigami.Icon {
                    anchors.centerIn: parent
                    width: itemRoot.badgeColor.length > 0 ? 12 : 16
                    height: width
                    visible: itemRoot.iconSource.length > 0
                    source: itemRoot.iconSource
                    isMask: itemRoot.useMaskIcon && itemRoot.badgeColor.length === 0
                    color: (itemRoot.itemEnabled && rowMouse.containsMouse)
                        ? Kirigami.Theme.highlightedTextColor
                        : (itemRoot.badgeColor.length > 0 ? "#FFFFFF" : Kirigami.Theme.textColor)
                }
            }

            Text {
                Layout.fillWidth: true
                text: itemRoot.label
                font: Kirigami.Theme.defaultFont
                color: (itemRoot.itemEnabled && rowMouse.containsMouse)
                    ? Kirigami.Theme.highlightedTextColor
                    : Kirigami.Theme.textColor
                elide: Text.ElideRight
            }
        }

        MouseArea {
            id: rowMouse
            anchors.fill: parent
            hoverEnabled: true
            enabled: itemRoot.itemEnabled
            onClicked: itemRoot.triggered()
        }
    }

    component SessionDivider: Rectangle {
        Layout.fillWidth: true
        Layout.leftMargin: 6
        Layout.rightMargin: 6
        Layout.topMargin: 3
        Layout.bottomMargin: 3
        implicitHeight: 1
        color: Qt.rgba(Kirigami.Theme.textColor.r, Kirigami.Theme.textColor.g, Kirigami.Theme.textColor.b, 0.14)
    }

    fullRepresentation: Item {
        id: menuRoot

        Kirigami.Theme.inherit: false
        Kirigami.Theme.colorSet: Kirigami.Theme.Window

        implicitWidth: 232
        implicitHeight: menuCol.implicitHeight + 12

        readonly property bool hasSystemGroup: Plasmoid.configuration.showAboutComputer
            || Plasmoid.configuration.showHelpItem
            || Plasmoid.configuration.showConfiguratorItem
        readonly property bool hasSettingsGroup: Plasmoid.configuration.showSystemSettings
        readonly property bool hasSessionGroup: Plasmoid.configuration.showUserEntry
            || Plasmoid.configuration.showLockScreen
            || sm.canLogout

        ColumnLayout {
            id: menuCol
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.top: parent.top
            anchors.margins: 6
            spacing: 1

            SessionMenuItem {
                visible: Plasmoid.configuration.showAboutComputer
                label: i18n("About This Computer")
                iconSource: "help-about-symbolic"
                onTriggered: root.openAboutComputer()
            }

            SessionMenuItem {
                visible: Plasmoid.configuration.showHelpItem
                label: i18n("Desktop Help...")
                iconSource: "help-contents-symbolic"
                onTriggered: root.openHelp()
            }

            SessionMenuItem {
                visible: Plasmoid.configuration.showConfiguratorItem
                label: i18n("Unity Configurator...")
                iconSource: "preferences-desktop-theme-symbolic"
                onTriggered: root.openUnityConfigurator()
            }

            SessionDivider {
                visible: menuRoot.hasSystemGroup && menuRoot.hasSettingsGroup
            }

            SessionMenuItem {
                visible: Plasmoid.configuration.showSystemSettings
                label: i18n("System Settings...")
                iconSource: "preferences-system-symbolic"
                onTriggered: root.openSystemSettings()
            }

            SessionDivider {
                visible: (menuRoot.hasSystemGroup || menuRoot.hasSettingsGroup) && menuRoot.hasSessionGroup
            }

            SessionMenuItem {
                visible: Plasmoid.configuration.showUserEntry
                label: root.userDisplayName
                iconSource: String(currentUser.faceIconUrl || "").length > 0
                    ? String(currentUser.faceIconUrl)
                    : "user-identity"
                badgeColor: String(currentUser.faceIconUrl || "").length > 0 ? "" : "#2C87D6"
                useMaskIcon: String(currentUser.faceIconUrl || "").length === 0
                onTriggered: root.triggerUserAction()
            }

            SessionMenuItem {
                visible: Plasmoid.configuration.showLockScreen
                label: i18n("Lock Screen")
                iconSource: "system-lock-screen-symbolic"
                itemEnabled: sm.canLock
                onTriggered: root.triggerLock()
            }

            SessionMenuItem {
                visible: sm.canLogout
                label: i18n("Log Out...")
                iconSource: "system-log-out-symbolic"
                itemEnabled: sm.canLogout
                onTriggered: root.triggerLogout()
            }

            SessionDivider {
                visible: menuRoot.hasSessionGroup || menuRoot.hasSystemGroup || menuRoot.hasSettingsGroup
            }

            SessionMenuItem {
                visible: Plasmoid.configuration.showSuspend && sm.canSuspend
                label: i18n("Suspend")
                iconSource: "system-suspend-symbolic"
                itemEnabled: sm.canSuspend
                onTriggered: root.triggerSuspend()
            }

            SessionMenuItem {
                visible: Plasmoid.configuration.showRestart && sm.canReboot
                label: i18n("Restart...")
                iconSource: "system-reboot-symbolic"
                itemEnabled: sm.canReboot
                onTriggered: root.triggerReboot()
            }

            SessionMenuItem {
                visible: sm.canShutdown
                label: i18n("Shut Down...")
                iconSource: "system-shutdown-symbolic"
                itemEnabled: sm.canShutdown
                onTriggered: root.triggerShutdown()
            }
        }
    }
}
