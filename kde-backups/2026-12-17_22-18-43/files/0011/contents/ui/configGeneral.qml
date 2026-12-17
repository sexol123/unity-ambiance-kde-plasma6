// SPDX-License-Identifier: MIT
import QtQuick
import QtQuick.Controls as QQC2
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.kcmutils as KCM

KCM.SimpleKCM {
    property alias cfg_clickOpensExpo: clickOpensExpoCheck.checked
    property alias cfg_scrollSwitchesWorkspace: scrollSwitchesCheck.checked

    Kirigami.FormLayout {
        QQC2.CheckBox {
            id: clickOpensExpoCheck
            Kirigami.FormData.label: i18n("Left click:")
            text: i18n("Open 2x2 Workspace Grid View (Expo) like Unity 7")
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
