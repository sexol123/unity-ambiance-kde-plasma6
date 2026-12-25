// SPDX-License-Identifier: GPL-2.0-or-later
import QtQuick
import QtQuick.Controls as QQC2
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.kcmutils as KCM

KCM.SimpleKCM {
    id: page

    property alias cfg_visibilityMode: visibilityModeCombo.currentIndex
    property alias cfg_compactView: compactViewCheck.checked
    property alias cfg_allScreens: allScreensCheck.checked
    property alias cfg_includeFullscreen: includeFullscreenCheck.checked
    property alias cfg_hideWhenEmpty: hideWhenEmptyCheck.checked
    property alias cfg_hoverHint: hoverHintCheck.checked
    property alias cfg_fontBold: fontBoldCheck.checked
    property alias cfg_fontSizeDelta: fontSizeDeltaSpin.value
    property alias cfg_itemPadding: itemPaddingSpin.value
    property alias cfg_fadeAnimation: fadeAnimationCheck.checked

    property int cfg_visibilityModeDefault
    property bool cfg_compactViewDefault
    property bool cfg_allScreensDefault
    property bool cfg_includeFullscreenDefault
    property bool cfg_hideWhenEmptyDefault
    property bool cfg_hoverHintDefault
    property bool cfg_fontBoldDefault
    property int cfg_fontSizeDeltaDefault
    property int cfg_itemPaddingDefault
    property bool cfg_fadeAnimationDefault

    Kirigami.FormLayout {
        anchors.left: parent.left
        anchors.right: parent.right

        Kirigami.Separator {
            Kirigami.FormData.isSection: true
            Kirigami.FormData.label: i18n("Visibility & LIM Pairing")
        }

        QQC2.ComboBox {
            id: visibilityModeCombo
            Kirigami.FormData.label: i18n("Show global menu:")
            model: [
                i18n("Always (all windows)"),
                i18n("Only for maximized / fullscreen windows (pairs with always-on LIM)"),
                i18n("Only on top-panel hover or Alt key"),
                i18n("Maximized windows only + hover or Alt key")
            ]
        }

        QQC2.Label {
            Layout.fillWidth: true
            wrapMode: Text.WordWrap
            font: Kirigami.Theme.smallFont
            opacity: 0.78
            text: {
                switch (visibilityModeCombo.currentIndex) {
                case 1:
                    return i18n("Unmaximized windows keep their menu in the window titlebar (LIM) with zero duplication; maximized windows seamlessly show the menu in the top panel.");
                case 2:
                    return i18n("Menu stays hidden until you hover the menu area on the top panel or hold the Alt key.");
                case 3:
                    return i18n("Classic Unity 7 hybrid: unmaximized windows use LIM in their titlebar; maximized windows reveal the menu in the top panel on hover or Alt.");
                default:
                    return i18n("Always display the active application's menu bar in the top panel.");
                }
            }
        }

        QQC2.CheckBox {
            id: includeFullscreenCheck
            visible: visibilityModeCombo.currentIndex === 1 || visibilityModeCombo.currentIndex === 3
            text: i18n("Also include fullscreen windows")
        }

        QQC2.CheckBox {
            id: hoverHintCheck
            visible: visibilityModeCombo.currentIndex === 2 || visibilityModeCombo.currentIndex === 3
            text: i18n("Show subtle indicator while hidden (before hover)")
        }

        QQC2.CheckBox {
            id: hideWhenEmptyCheck
            text: i18n("Collapse to zero width when hidden or unavailable")
        }

        QQC2.CheckBox {
            id: allScreensCheck
            text: i18n("Show menus for windows on all screens")
        }

        Kirigami.Separator {
            Kirigami.FormData.isSection: true
            Kirigami.FormData.label: i18n("Appearance")
        }

        QQC2.CheckBox {
            id: compactViewCheck
            text: i18n("Compact view (single menu button)")
        }

        QQC2.CheckBox {
            id: fontBoldCheck
            enabled: !compactViewCheck.checked
            text: i18n("Bold menu labels")
        }

        QQC2.SpinBox {
            id: fontSizeDeltaSpin
            Kirigami.FormData.label: i18n("Font size adjustment (px):")
            enabled: !compactViewCheck.checked
            from: -2
            to: 4
            leftPadding: 8
            Layout.minimumWidth: Kirigami.Units.gridUnit * 6
        }

        QQC2.SpinBox {
            id: itemPaddingSpin
            Kirigami.FormData.label: i18n("Horizontal item padding (px):")
            enabled: !compactViewCheck.checked
            from: 3
            to: 14
            leftPadding: 8
            Layout.minimumWidth: Kirigami.Units.gridUnit * 6
        }

        QQC2.CheckBox {
            id: fadeAnimationCheck
            text: i18n("Smooth fade transition")
        }
    }
}
