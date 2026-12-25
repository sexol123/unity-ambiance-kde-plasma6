// SPDX-License-Identifier: MIT
import QtQuick
import QtQuick.Controls as QQC2
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.kcmutils as KCM
import org.kde.kquickcontrols as KQuickControls

KCM.SimpleKCM {
    id: root

    property int cfg_tileStyle
    property alias cfg_customTileColor: customTileColorBtn.color
    property int cfg_activeHighlightStyle
    property alias cfg_customActiveColor: customActiveColorBtn.color
    property alias cfg_showWorkspaceNumbers: showNumbersCheck.checked
    property int cfg_windowPreviewMode
    property alias cfg_highlightDemandingAttention: attentionCheck.checked
    property alias cfg_showGlossHighlight: glossCheck.checked
    property alias cfg_showBorder: borderCheck.checked
    property alias cfg_highlightHoveredCell: highlightHoveredCheck.checked
    property alias cfg_tileSize: tileSizeSpin.value
    property alias cfg_cornerRadius: cornerRadiusSpin.value
    property alias cfg_cellSpacing: cellSpacingSpin.value
    property int cfg_tileOpacity
    property alias cfg_pressAnimation: pressAnimCheck.checked

    property int cfg_tileStyleDefault
    property color cfg_customTileColorDefault
    property int cfg_activeHighlightStyleDefault
    property color cfg_customActiveColorDefault
    property bool cfg_showWorkspaceNumbersDefault
    property int cfg_windowPreviewModeDefault
    property bool cfg_highlightDemandingAttentionDefault
    property bool cfg_showGlossHighlightDefault
    property bool cfg_showBorderDefault
    property bool cfg_highlightHoveredCellDefault
    property int cfg_tileSizeDefault
    property int cfg_cornerRadiusDefault
    property int cfg_cellSpacingDefault
    property int cfg_tileOpacityDefault
    property bool cfg_pressAnimationDefault

    onCfg_tileStyleChanged: {
        const idx = tileStyleCombo.indexOfValue(cfg_tileStyle);
        if (idx >= 0) tileStyleCombo.currentIndex = idx;
    }

    onCfg_activeHighlightStyleChanged: {
        const idx = activeHighlightCombo.indexOfValue(cfg_activeHighlightStyle);
        if (idx >= 0) activeHighlightCombo.currentIndex = idx;
    }

    onCfg_windowPreviewModeChanged: {
        const idx = windowPreviewCombo.indexOfValue(cfg_windowPreviewMode);
        if (idx >= 0) windowPreviewCombo.currentIndex = idx;
    }

    onCfg_tileOpacityChanged: {
        tileOpacitySlider.value = cfg_tileOpacity;
    }

    Kirigami.FormLayout {
        Kirigami.Separator {
            Kirigami.FormData.isSection: true
            Kirigami.FormData.label: i18n("Style & Colors")
        }

        QQC2.ComboBox {
            id: tileStyleCombo
            Kirigami.FormData.label: i18n("Tile style:")
            textRole: "text"
            valueRole: "value"
            model: [
                { text: i18n("Classic Unity Aubergine"), value: 0 },
                { text: i18n("Dark Graphite (Ambiance)"), value: 1 },
                { text: i18n("Modern Flat"), value: 2 },
                { text: i18n("Transparent (cells only)"), value: 3 },
                { text: i18n("Custom color"), value: 4 },
                { text: i18n("System / KDE Breeze (Auto)"), value: 5 }
            ]
            Component.onCompleted: currentIndex = Math.max(0, indexOfValue(cfg_tileStyle))
            onActivated: cfg_tileStyle = currentValue
        }

        KQuickControls.ColorButton {
            id: customTileColorBtn
            Kirigami.FormData.label: i18n("Custom tile color:")
            dialogTitle: i18n("Choose Tile Color")
            showAlphaChannel: false
            visible: cfg_tileStyle === 4
        }

        QQC2.ComboBox {
            id: activeHighlightCombo
            Kirigami.FormData.label: i18n("Active workspace:")
            textRole: "text"
            valueRole: "value"
            model: [
                { text: i18n("System accent color"), value: 0 },
                { text: i18n("Ubuntu Orange (#DD4814)"), value: 1 },
                { text: i18n("Neutral Graphite (no accent)"), value: 2 },
                { text: i18n("Custom color"), value: 3 }
            ]
            Component.onCompleted: currentIndex = Math.max(0, indexOfValue(cfg_activeHighlightStyle))
            onActivated: cfg_activeHighlightStyle = currentValue
        }

        KQuickControls.ColorButton {
            id: customActiveColorBtn
            Kirigami.FormData.label: i18n("Custom active color:")
            dialogTitle: i18n("Choose Active Workspace Color")
            showAlphaChannel: false
            visible: cfg_activeHighlightStyle === 3
        }

        RowLayout {
            Kirigami.FormData.label: i18n("Tile opacity:")
            visible: cfg_tileStyle !== 3
            spacing: Kirigami.Units.smallSpacing

            QQC2.Slider {
                id: tileOpacitySlider
                from: 20
                to: 100
                stepSize: 5
                snapMode: QQC2.Slider.SnapAlways
                value: root.cfg_tileOpacity
                onMoved: root.cfg_tileOpacity = Math.round(value)
                Layout.minimumWidth: Kirigami.Units.gridUnit * 8
            }

            QQC2.Label {
                text: Math.round(tileOpacitySlider.value) + "%"
                Layout.minimumWidth: Kirigami.Units.gridUnit * 2.5
            }
        }

        QQC2.CheckBox {
            id: glossCheck
            Kirigami.FormData.label: i18n("Surface effects:")
            text: i18n("Show Unity 7 glossy top sheen")
            enabled: cfg_tileStyle !== 2 && cfg_tileStyle !== 3 && cfg_tileStyle !== 5
        }

        QQC2.CheckBox {
            id: borderCheck
            text: i18n("Show outer tile border")
            enabled: cfg_tileStyle !== 3
        }

        QQC2.CheckBox {
            id: pressAnimCheck
            text: i18n("Animate tile on click")
        }

        QQC2.CheckBox {
            id: highlightHoveredCheck
            text: i18n("Highlight hovered workspace square")
        }

        QQC2.Label {
            text: i18n("When disabled, individual workspace squares do not highlight on hover.")
            font: Kirigami.Theme.smallFont
            opacity: 0.75
            wrapMode: Text.WordWrap
            Layout.fillWidth: true
        }

        Kirigami.Separator {
            Kirigami.FormData.isSection: true
            Kirigami.FormData.label: i18n("Workspace Indicators")
        }

        QQC2.ComboBox {
            id: windowPreviewCombo
            Kirigami.FormData.label: i18n("Window preview:")
            textRole: "text"
            valueRole: "value"
            model: [
                { text: i18n("None (clean quadrants)"), value: 0 },
                { text: i18n("Live window indicators"), value: 1 },
                { text: i18n("Classic static miniature"), value: 2 }
            ]
            Component.onCompleted: currentIndex = Math.max(0, indexOfValue(cfg_windowPreviewMode))
            onActivated: cfg_windowPreviewMode = currentValue
        }

        QQC2.CheckBox {
            id: showNumbersCheck
            Kirigami.FormData.label: i18n("Labels:")
            text: i18n("Show workspace numbers (1, 2, 3, 4)")
        }

        QQC2.CheckBox {
            id: attentionCheck
            text: i18n("Highlight workspaces with urgent windows")
        }

        Kirigami.Separator {
            Kirigami.FormData.isSection: true
            Kirigami.FormData.label: i18n("Geometry")
        }

        QQC2.SpinBox {
            id: tileSizeSpin
            Kirigami.FormData.label: i18n("Tile size:")
            from: 0
            to: 64
            stepSize: 2
            editable: true
            leftPadding: 8
            Layout.minimumWidth: Kirigami.Units.gridUnit * 7
            textFromValue: function(value, locale) {
                return value === 0 ? i18n("Auto") : value + " px";
            }
            valueFromText: function(text, locale) {
                const n = parseInt(text, 10);
                return isNaN(n) ? 0 : Math.max(0, Math.min(64, n));
            }
        }

        QQC2.SpinBox {
            id: cornerRadiusSpin
            Kirigami.FormData.label: i18n("Corner radius:")
            from: -1
            to: 24
            editable: true
            leftPadding: 8
            Layout.minimumWidth: Kirigami.Units.gridUnit * 7
            textFromValue: function(value, locale) {
                return value < 0 ? i18n("Auto") : value + " px";
            }
            valueFromText: function(text, locale) {
                if (text.trim().toLowerCase().indexOf("auto") === 0) return -1;
                const n = parseInt(text, 10);
                return isNaN(n) ? -1 : Math.max(-1, Math.min(24, n));
            }
        }

        QQC2.SpinBox {
            id: cellSpacingSpin
            Kirigami.FormData.label: i18n("Cell spacing:")
            from: 0
            to: 6
            leftPadding: 8
            Layout.minimumWidth: Kirigami.Units.gridUnit * 7
            textFromValue: function(value, locale) {
                return value + " px";
            }
            valueFromText: function(text, locale) {
                const n = parseInt(text, 10);
                return isNaN(n) ? 2 : Math.max(0, Math.min(6, n));
            }
        }
    }
}
