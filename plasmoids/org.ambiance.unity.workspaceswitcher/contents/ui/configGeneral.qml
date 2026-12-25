// SPDX-License-Identifier: MIT
import QtQuick
import QtQuick.Controls as QQC2
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.kcmutils as KCM

KCM.SimpleKCM {
    id: root

    property alias cfg_clickOpensExpo: clickOpensExpoCheck.checked
    property int cfg_expoMode
    property int cfg_middleClickAction
    property alias cfg_scrollSwitchesWorkspace: scrollSwitchesCheck.checked
    property alias cfg_wrapAroundScroll: wrapAroundScrollCheck.checked
    property alias cfg_invertScrollDirection: invertScrollCheck.checked
    property alias cfg_showTooltip: showTooltipCheck.checked
    property alias cfg_showWindowCountInTooltip: showWindowCountCheck.checked
    property alias cfg_showHoverWorkspacePreview: showHoverPreviewCheck.checked
    property alias cfg_customGridRows: customGridRowsSpin.value

    property bool cfg_clickOpensExpoDefault
    property int cfg_expoModeDefault
    property int cfg_middleClickActionDefault
    property bool cfg_scrollSwitchesWorkspaceDefault
    property bool cfg_wrapAroundScrollDefault
    property bool cfg_invertScrollDirectionDefault
    property bool cfg_showTooltipDefault
    property bool cfg_showWindowCountInTooltipDefault
    property bool cfg_showHoverWorkspacePreviewDefault
    property int cfg_customGridRowsDefault

    onCfg_expoModeChanged: {
        const idx = expoModeCombo.indexOfValue(cfg_expoMode);
        if (idx >= 0) expoModeCombo.currentIndex = idx;
    }

    onCfg_middleClickActionChanged: {
        const idx = middleClickCombo.indexOfValue(cfg_middleClickAction);
        if (idx >= 0) middleClickCombo.currentIndex = idx;
    }

    Kirigami.FormLayout {
        Kirigami.Separator {
            Kirigami.FormData.isSection: true
            Kirigami.FormData.label: i18n("Mouse Actions")
        }

        QQC2.CheckBox {
            id: clickOpensExpoCheck
            Kirigami.FormData.label: i18n("Left click:")
            text: i18n("Open Workspace Grid View (Expo) like Unity 7")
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
                { text: i18n("Present Windows — all workspaces"), value: 3 },
                { text: i18n("Show Desktop"), value: 4 }
            ]
            Component.onCompleted: currentIndex = Math.max(0, indexOfValue(cfg_expoMode))
            onActivated: cfg_expoMode = currentValue
        }

        QQC2.Label {
            text: i18n("When unchecked, left-clicking a quadrant switches directly to that workspace.")
            font: Kirigami.Theme.smallFont
            opacity: 0.75
            wrapMode: Text.WordWrap
            Layout.fillWidth: true
        }

        QQC2.ComboBox {
            id: middleClickCombo
            Kirigami.FormData.label: i18n("Middle click:")
            textRole: "text"
            valueRole: "value"
            model: [
                { text: i18n("Switch directly to clicked workspace"), value: 0 },
                { text: i18n("Open Overview"), value: 1 },
                { text: i18n("Open Grid View (Expo)"), value: 2 },
                { text: i18n("Present Windows — all workspaces"), value: 3 },
                { text: i18n("Present Windows — current workspace"), value: 4 },
                { text: i18n("Next workspace"), value: 5 },
                { text: i18n("Show Desktop"), value: 6 },
                { text: i18n("Do nothing"), value: 7 }
            ]
            Component.onCompleted: currentIndex = Math.max(0, indexOfValue(cfg_middleClickAction))
            onActivated: cfg_middleClickAction = currentValue
        }

        Kirigami.Separator {
            Kirigami.FormData.isSection: true
            Kirigami.FormData.label: i18n("Mouse Wheel")
        }

        QQC2.CheckBox {
            id: scrollSwitchesCheck
            Kirigami.FormData.label: i18n("Wheel scroll:")
            text: i18n("Cycle through workspaces on scroll")
        }

        QQC2.CheckBox {
            id: wrapAroundScrollCheck
            enabled: scrollSwitchesCheck.checked
            text: i18n("Wrap around between first and last workspace")
        }

        QQC2.CheckBox {
            id: invertScrollCheck
            enabled: scrollSwitchesCheck.checked
            text: i18n("Invert scroll direction")
        }

        Kirigami.Separator {
            Kirigami.FormData.isSection: true
            Kirigami.FormData.label: i18n("Tooltip & Layout")
        }

        QQC2.CheckBox {
            id: showTooltipCheck
            Kirigami.FormData.label: i18n("Tooltip:")
            text: i18n("Show workspace tooltip on hover")
        }

        QQC2.CheckBox {
            id: showWindowCountCheck
            enabled: showTooltipCheck.checked
            text: i18n("Show open window count in tooltip")
        }

        QQC2.CheckBox {
            id: showHoverPreviewCheck
            enabled: showTooltipCheck.checked
            text: i18n("Preview hovered workspace and its open windows")
        }

        QQC2.SpinBox {
            id: customGridRowsSpin
            Kirigami.FormData.label: i18n("Grid rows override:")
            from: 0
            to: 4
            editable: false
            leftPadding: 8
            Layout.minimumWidth: Kirigami.Units.gridUnit * 7
            textFromValue: function(value, locale) {
                return value === 0 ? i18n("Auto (from KWin)") : i18np("%1 row", "%1 rows", value);
            }
            valueFromText: function(text, locale) {
                const n = parseInt(text, 10);
                return isNaN(n) ? 0 : Math.max(0, Math.min(4, n));
            }
        }
    }
}
