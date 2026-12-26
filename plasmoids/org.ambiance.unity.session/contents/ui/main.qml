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
    property bool usersExpanded: false
    property var otherLocalUsers: []

    onExpandedChanged: {
        if (!expanded) {
            usersExpanded = false;
        } else {
            sessionsModel.reload();
            loadOtherLocalUsers();
        }
    }

    KCoreAddons.KUser {
        id: currentUser
    }

    Sessions.SessionManagement {
        id: sm
    }

    Sessions.SessionsModel {
        id: sessionsModel
        includeOwnSession: false
        includeUnusedSessions: false
    }

    P5Support.DataSource {
        id: runner
        engine: "executable"
        onNewData: (sourceName, data) => {
            disconnectSource(sourceName);
        }
    }

    P5Support.DataSource {
        id: userProbe
        engine: "executable"
        onNewData: (sourceName, data) => {
            disconnectSource(sourceName);
            const raw = String((data && data["stdout"]) || "").trim();
            if (!raw) {
                root.otherLocalUsers = [];
                return;
            }
            try {
                const parsed = JSON.parse(raw);
                if (Array.isArray(parsed)) {
                    root.otherLocalUsers = parsed;
                }
            } catch (e) {
                root.otherLocalUsers = [];
            }
        }
    }

    function toHex(str) {
        const encoded = encodeURIComponent(String(str || ""));
        let out = "";
        for (let i = 0; i < encoded.length; ++i) {
            if (encoded[i] === "%") {
                out += encoded.slice(i + 1, i + 3).toLowerCase();
                i += 2;
            } else {
                const code = encoded.charCodeAt(i);
                out += (code < 16 ? "0" : "") + code.toString(16);
            }
        }
        return out;
    }

    function runPython(pyBody, targetDataSource) {
        root.execCounter += 1;
        const ds = targetDataSource || runner;
        const cmd = "python3 -c 'exec(bytes.fromhex(\"" + toHex(pyBody) + "\").decode())' # " + root.execCounter;
        ds.connectSource(cmd);
    }

    function loadOtherLocalUsers() {
        const me = JSON.stringify(String(currentUser.loginName || ""));
        const py = "import json, os, pwd\n"
            + "from pathlib import Path\n"
            + "me = " + me + " or os.environ.get('USER', '')\n"
            + "out = []\n"
            + "for p in pwd.getpwall():\n"
            + "    if 1000 <= p.pw_uid < 65534 and p.pw_name != me:\n"
            + "        sh = p.pw_shell or ''\n"
            + "        if sh.endswith(('nologin', 'false', 'sync')):\n"
            + "            continue\n"
            + "        real = (p.pw_gecos or '').split(',')[0].strip() or p.pw_name\n"
            + "        face = Path(p.pw_dir) / '.face.icon'\n"
            + "        face2 = Path('/var/lib/AccountsService/icons') / p.pw_name\n"
            + "        icon = str(face) if face.is_file() else (str(face2) if face2.is_file() else '')\n"
            + "        out.append({'name': p.pw_name, 'realName': real, 'icon': icon})\n"
            + "print(json.dumps(out))\n";
        runPython(py, userProbe);
    }

    function switchToNamedUser(userName) {
        root.expanded = false;
        // If user already has an active session in sessionsModel, switch directly to its VT.
        for (let i = 0; i < sessionsModel.count; ++i) {
            const idx = sessionsModel.index(i, 0);
            const nm = String(sessionsModel.data(idx, Sessions.SessionsModel.NameRole) || "");
            if (nm === userName) {
                const vt = Number(sessionsModel.data(idx, Sessions.SessionsModel.VtNumberRole) || 0);
                if (vt > 0) {
                    sessionsModel.switchUser(vt, false);
                    return;
                }
            }
        }
        if (sm.canSwitchUser) {
            sm.switchUser();
        } else {
            launchDetached(
                "import shutil, subprocess\n" +
                "dt = shutil.which('dm-tool')\n" +
                "if dt: subprocess.Popen([dt, 'switch-to-user', " + JSON.stringify(userName) + "], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)\n"
            );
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

    readonly property bool showEllipses: Plasmoid.configuration.showEllipses

    function runShell(cmd) {
        root.execCounter += 1;
        runner.connectSource("sh -c '" + cmd + "' # " + root.execCounter);
    }

    function launchDetached(pyBody) {
        runPython(pyBody, runner);
    }

    function openAboutComputer() {
        root.expanded = false;
        launchDetached(
            "import shutil, subprocess\n" +
            "cmd = [shutil.which('kinfocenter')] if shutil.which('kinfocenter') else ([shutil.which('systemsettings'), 'kcm_about-distro'] if shutil.which('systemsettings') else [])\n" +
            "if cmd: subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)\n"
        );
    }

    function openHelp() {
        root.expanded = false;
        launchDetached(
            "import shutil, subprocess\n" +
            "cmd = [shutil.which('khelpcenter')] if shutil.which('khelpcenter') else ([shutil.which('xdg-open'), 'https://docs.kde.org'] if shutil.which('xdg-open') else [])\n" +
            "if cmd: subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)\n"
        );
    }

    function openUnityConfigurator() {
        root.expanded = false;
        launchDetached(
            "import json, os, shlex, shutil, subprocess\n" +
            "from pathlib import Path\n" +
            "xdg_data = Path(os.environ.get('XDG_DATA_HOME') or str(Path.home() / '.local/share'))\n" +
            "candidates = []\n" +
            "for df in (xdg_data / 'applications/unity-ambiance-configurator.desktop', Path('/usr/share/applications/unity-ambiance-configurator.desktop')):\n" +
            "    if df.is_file():\n" +
            "        for ln in df.read_text(encoding='utf-8', errors='replace').splitlines():\n" +
            "            if ln.startswith('Exec='):\n" +
            "                parts = [p for p in shlex.split(ln[5:].strip()) if p not in ('%f', '%F', '%u', '%U', '%i', '%c', '%k')]\n" +
            "                if parts:\n" +
            "                    candidates.append(parts)\n" +
            "manifest = xdg_data / 'unity-ambiance/install-manifest.json'\n" +
            "if manifest.is_file():\n" +
            "    try:\n" +
            "        pr = json.loads(manifest.read_text(encoding='utf-8')).get('projectRoot', '')\n" +
            "        if pr:\n" +
            "            candidates.append([str(Path(pr) / 'unity-ambiance-configurator')])\n" +
            "    except Exception:\n" +
            "        pass\n" +
            "wb = shutil.which('unity-ambiance-configurator')\n" +
            "if wb: candidates.append([wb])\n" +
            "for cmd in candidates:\n" +
            "    if Path(cmd[0]).is_file() or shutil.which(cmd[0]):\n" +
            "        subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)\n" +
            "        break\n"
        );
    }

    function openSystemSettings(kcm) {
        root.expanded = false;
        const arg = kcm ? JSON.stringify(kcm) : "None";
        launchDetached(
            "import shutil, subprocess\n" +
            "ss = shutil.which('systemsettings')\n" +
            "if ss:\n" +
            "    kcm = " + arg + "\n" +
            "    cmd = [ss, kcm] if kcm else [ss]\n" +
            "    subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)\n"
        );
    }

    function triggerSwitchUserDialog() {
        root.expanded = false;
        if (sm.canSwitchUser) {
            sm.switchUser();
        } else {
            openSystemSettings("kcm_users");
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
            text: root.showEllipses ? i18n("System Settings...") : i18n("System Settings")
            icon.name: "preferences-system"
            onTriggered: root.openSystemSettings("")
        },
        PlasmaCore.Action {
            text: i18n("Lock Screen")
            icon.name: "system-lock-screen"
            enabled: sm.canLock
            onTriggered: root.triggerLock()
        },
        PlasmaCore.Action {
            text: root.showEllipses ? i18n("Log Out...") : i18n("Log Out")
            icon.name: "system-log-out"
            enabled: sm.canLogout
            onTriggered: root.triggerLogout()
        },
        PlasmaCore.Action {
            text: root.showEllipses ? i18n("Shut Down...") : i18n("Shut Down")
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
        Layout.minimumWidth: showLabel ? Math.max(30, compactRow.implicitWidth + 10) : (verticalPanel ? -1 : Math.max(26, height + 2))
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
                Layout.alignment: Qt.AlignVCenter
                Layout.preferredWidth: Math.min(18, Math.max(14, Math.min(compactBtn.width, compactBtn.height) - 6))
                Layout.preferredHeight: Layout.preferredWidth
                source: Qt.resolvedUrl("../icons/power-symbolic.svg")
                fallback: "system-shutdown-symbolic"
                isMask: true
                color: Kirigami.Theme.textColor
            }

            Text {
                visible: compactBtn.showLabel
                Layout.alignment: Qt.AlignVCenter
                verticalAlignment: Text.AlignVCenter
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
        property var iconSource: ""
        property string badgeColor: ""
        property bool itemEnabled: true
        property bool useMaskIcon: true
        property bool showChevron: false
        property bool chevronExpanded: false
        property int leftPad: 6
        signal triggered()

        readonly property real naturalWidth: itemRoot.leftPad + 16 + 8 + Math.ceil(labelText.implicitWidth)
            + (itemRoot.showChevron ? (8 + 12) : 0) + 10

        Layout.fillWidth: true
        implicitWidth: naturalWidth
        implicitHeight: 25
        radius: 4
        color: (itemEnabled && rowMouse.containsMouse) ? Kirigami.Theme.highlightColor : "transparent"
        opacity: itemEnabled ? 1.0 : 0.45

        RowLayout {
            id: rowLayout
            anchors.fill: parent
            anchors.leftMargin: itemRoot.leftPad
            anchors.rightMargin: 8
            spacing: 8

            Item {
                Layout.alignment: Qt.AlignVCenter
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
                    visible: String(itemRoot.iconSource || "").length > 0
                    source: itemRoot.iconSource
                    isMask: itemRoot.useMaskIcon && itemRoot.badgeColor.length === 0
                    color: (itemRoot.itemEnabled && rowMouse.containsMouse)
                        ? Kirigami.Theme.highlightedTextColor
                        : (itemRoot.badgeColor.length > 0 ? "#FFFFFF" : Kirigami.Theme.textColor)
                }
            }

            Text {
                id: labelText
                Layout.fillWidth: true
                Layout.alignment: Qt.AlignVCenter
                verticalAlignment: Text.AlignVCenter
                text: itemRoot.label
                font: Kirigami.Theme.defaultFont
                color: (itemRoot.itemEnabled && rowMouse.containsMouse)
                    ? Kirigami.Theme.highlightedTextColor
                    : Kirigami.Theme.textColor
                elide: Text.ElideRight
            }

            Kirigami.Icon {
                visible: itemRoot.showChevron
                Layout.alignment: Qt.AlignVCenter
                Layout.preferredWidth: 12
                Layout.preferredHeight: 12
                source: itemRoot.chevronExpanded ? "go-down-symbolic" : "go-next-symbolic"
                isMask: true
                color: (itemRoot.itemEnabled && rowMouse.containsMouse)
                    ? Kirigami.Theme.highlightedTextColor
                    : Kirigami.Theme.textColor
                opacity: 0.72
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
        Layout.leftMargin: 4
        Layout.rightMargin: 4
        Layout.topMargin: 2
        Layout.bottomMargin: 2
        implicitHeight: 1
        color: Qt.rgba(Kirigami.Theme.textColor.r, Kirigami.Theme.textColor.g, Kirigami.Theme.textColor.b, 0.14)
    }

    fullRepresentation: Item {
        id: menuRoot

        Kirigami.Theme.inherit: false
        Kirigami.Theme.colorSet: Kirigami.Theme.Window

        readonly property int targetWidth: Math.max(156, Math.min(320, Math.ceil(menuCol.implicitWidth) + 2))
        readonly property int targetHeight: Math.ceil(menuCol.implicitHeight)

        implicitWidth: targetWidth
        implicitHeight: targetHeight
        Layout.minimumWidth: targetWidth
        Layout.preferredWidth: targetWidth
        Layout.maximumWidth: targetWidth
        Layout.minimumHeight: targetHeight
        Layout.preferredHeight: targetHeight
        Layout.maximumHeight: targetHeight

        readonly property bool hasSystemGroup: Plasmoid.configuration.showAboutComputer
            || Plasmoid.configuration.showHelpItem
            || Plasmoid.configuration.showConfiguratorItem
        readonly property bool hasSettingsGroup: Plasmoid.configuration.showSystemSettings
        readonly property bool hasSessionGroup: Plasmoid.configuration.showUserEntry
            || Plasmoid.configuration.showLockScreen
            || (Plasmoid.configuration.showLogout && sm.canLogout)
        readonly property bool hasPowerGroup: (Plasmoid.configuration.showSuspend && sm.canSuspend)
            || (Plasmoid.configuration.showRestart && sm.canReboot)
            || (Plasmoid.configuration.showShutdown && sm.canShutdown)

        ColumnLayout {
            id: menuCol
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.top: parent.top
            anchors.margins: 0
            spacing: 1

            SessionMenuItem {
                visible: Plasmoid.configuration.showAboutComputer
                label: i18n("About This Computer")
                iconSource: "help-about-symbolic"
                onTriggered: root.openAboutComputer()
            }

            SessionMenuItem {
                visible: Plasmoid.configuration.showHelpItem
                label: root.showEllipses ? i18n("Desktop Help...") : i18n("Desktop Help")
                iconSource: "help-contents-symbolic"
                onTriggered: root.openHelp()
            }

            SessionMenuItem {
                visible: Plasmoid.configuration.showConfiguratorItem
                label: root.showEllipses ? i18n("Unity Configurator...") : i18n("Unity Configurator")
                iconSource: Qt.resolvedUrl("../icons/configurator-symbolic.svg")
                onTriggered: root.openUnityConfigurator()
            }

            SessionDivider {
                visible: menuRoot.hasSystemGroup && menuRoot.hasSettingsGroup
            }

            SessionMenuItem {
                visible: Plasmoid.configuration.showSystemSettings
                label: root.showEllipses ? i18n("System Settings...") : i18n("System Settings")
                iconSource: "preferences-system-symbolic"
                onTriggered: root.openSystemSettings("")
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
                showChevron: true
                chevronExpanded: root.usersExpanded
                onTriggered: {
                    root.usersExpanded = !root.usersExpanded;
                    if (root.usersExpanded) {
                        sessionsModel.reload();
                    }
                }
            }

            // Expandable inline switcher listing active sessions, other local accounts & Switch User
            ColumnLayout {
                visible: Plasmoid.configuration.showUserEntry && root.usersExpanded
                Layout.fillWidth: true
                spacing: 1

                Repeater {
                    model: sessionsModel

                    delegate: SessionMenuItem {
                        required property string name
                        required property string realName
                        required property string iconName
                        required property int vtNumber
                        leftPad: 18
                        label: {
                            const r = String(realName || "").trim();
                            const n = String(name || "").trim();
                            return r.length > 0 ? r : (n.length > 0 ? n : i18n("User"));
                        }
                        iconSource: (iconName && String(iconName).length > 0)
                            ? String(iconName)
                            : "user-identity"
                        badgeColor: (iconName && String(iconName).length > 0) ? "" : "#2C87D6"
                        useMaskIcon: !(iconName && String(iconName).length > 0)
                        onTriggered: {
                            root.expanded = false;
                            sessionsModel.switchUser(vtNumber, false);
                        }
                    }
                }

                Repeater {
                    model: root.otherLocalUsers

                    delegate: SessionMenuItem {
                        required property var modelData
                        leftPad: 18
                        visible: {
                            for (let i = 0; i < sessionsModel.count; ++i) {
                                const idx = sessionsModel.index(i, 0);
                                if (String(sessionsModel.data(idx, Sessions.SessionsModel.NameRole) || "") === modelData.name) {
                                    return false;
                                }
                            }
                            return true;
                        }
                        label: modelData.realName || modelData.name
                        iconSource: modelData.icon && modelData.icon.length > 0 ? modelData.icon : "user-identity"
                        badgeColor: modelData.icon && modelData.icon.length > 0 ? "" : "#2C87D6"
                        useMaskIcon: !(modelData.icon && modelData.icon.length > 0)
                        onTriggered: root.switchToNamedUser(modelData.name)
                    }
                }

                SessionMenuItem {
                    visible: sm.canSwitchUser || sessionsModel.canSwitchUser
                    leftPad: 18
                    label: root.showEllipses ? i18n("Switch User...") : i18n("Switch User")
                    iconSource: "system-switch-user-symbolic"
                    onTriggered: root.triggerSwitchUserDialog()
                }

                SessionMenuItem {
                    leftPad: 18
                    label: root.showEllipses ? i18n("Account Settings...") : i18n("Account Settings")
                    iconSource: "preferences-system-symbolic"
                    onTriggered: root.openSystemSettings("kcm_users")
                }
            }

            SessionMenuItem {
                visible: Plasmoid.configuration.showLockScreen
                label: i18n("Lock Screen")
                iconSource: "system-lock-screen-symbolic"
                itemEnabled: sm.canLock
                onTriggered: root.triggerLock()
            }

            SessionMenuItem {
                visible: Plasmoid.configuration.showLogout && sm.canLogout
                label: root.showEllipses ? i18n("Log Out...") : i18n("Log Out")
                iconSource: Qt.resolvedUrl("../icons/logout-symbolic.svg")
                itemEnabled: sm.canLogout
                onTriggered: root.triggerLogout()
            }

            SessionDivider {
                visible: (menuRoot.hasSessionGroup || menuRoot.hasSystemGroup || menuRoot.hasSettingsGroup) && menuRoot.hasPowerGroup
            }

            SessionMenuItem {
                visible: Plasmoid.configuration.showSuspend && sm.canSuspend
                label: i18n("Suspend")
                iconSource: Qt.resolvedUrl("../icons/suspend-symbolic.svg")
                itemEnabled: sm.canSuspend
                onTriggered: root.triggerSuspend()
            }

            SessionMenuItem {
                visible: Plasmoid.configuration.showRestart && sm.canReboot
                label: root.showEllipses ? i18n("Restart...") : i18n("Restart")
                iconSource: "system-reboot-symbolic"
                itemEnabled: sm.canReboot
                onTriggered: root.triggerReboot()
            }

            SessionMenuItem {
                visible: Plasmoid.configuration.showShutdown && sm.canShutdown
                label: root.showEllipses ? i18n("Shut Down...") : i18n("Shut Down")
                iconSource: "system-shutdown-symbolic"
                itemEnabled: sm.canShutdown
                onTriggered: root.triggerShutdown()
            }
        }
    }
}
