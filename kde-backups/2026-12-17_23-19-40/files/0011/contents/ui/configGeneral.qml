// SPDX-License-Identifier: MIT
import QtQuick
import QtQuick.Controls as QQC2
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.kcmutils as KCM

KCM.SimpleKCM {
    property alias cfg_clickOpensExpo: clickOpensExpoCheck.checked
    property alias cfg_scrollSwitchesWorkspace: scrollSwitchesCheck.checked
    property int cfg_expoMode
    property bool cfg_clickOpensExpoDefault
    property bool cfg_scrollSwitchesWorkspaceDefault
    property int cfg_expoModeDefault

    Kirigami.FormLayout {
        QQC2.CheckBox {
            id: clickOpensExpoCheck
            Kirigami.FormData.label: i18n("Left click:")
            text: i18n("Open 2x2 Workspace Grid View (Expo) like Unity 7")
        }

        QQC2.ComboBox {
            id: expoModeCombo
            Kirigami.FormData.label: i18n("Expo view:")
            enabled: clickOpensExpoCheck.checked
            textRole: "text"
            valueRole: "value"
            model: [
                { text: i18n("Grid View — workspaces in a grid (Unity-like)"), value: 0 },
                { text: i18n("Overview — workspaces bar and windows"), value: 1 },
                { text: i18n("Present Windows — current workspace"), value: 2 },
                { text: i18n("Present Windows — all workspaces"), value: 3 }
            ]
            Component.onCompleted: currentIndex = Math.max(0, indexOfValue(cfg_expoMode))
            onActivated: cfg_expoMode = currentValue
        }

        QQC2.Label {
            text: i18n("When unchecked, left-clicking a quadrant switches directly to that workspace. Middle-clicking a quadrant always switches directly.")
            font: Kirigami.Theme.smallFont
            opacity: 0.75
            wrapMode: Text.WordWrap
            Layout.fillWidth: true
        }

        QQC2.CheckBox {
            id: scrollSwitchesCheck
            Kirigami.FormData.label: i18n("Mouse wheel:")
            text: i18n("Cycle through workspaces on scroll")
        }
    }
}
