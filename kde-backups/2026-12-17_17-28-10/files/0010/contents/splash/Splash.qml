/*
    Unity Ambiance for KDE Plasma 6 — splash screen
    SPDX-License-Identifier: MIT
    Original QML implementation; does not copy Breeze Splash.qml.
*/
import QtQuick
import org.kde.kirigami as Kirigami

Rectangle {
    id: root
    color: "#1d2227"

    property int stage

    onStageChanged: {
        if (stage == 2) {
            introAnimation.running = true;
        } else if (stage == 5) {
            introAnimation.target = busyIndicator;
            introAnimation.from = 1;
            introAnimation.to = 0;
            introAnimation.running = true;
        }
    }

    Image {
        id: background
        anchors.fill: parent
        asynchronous: true
        fillMode: Image.PreserveAspectCrop
        source: "images/splash-background.png"
    }

    Item {
        id: content
        anchors.fill: parent
        opacity: 0

        Column {
            anchors.centerIn: parent
            spacing: Kirigami.Units.largeSpacing

            Image {
                id: logo
                anchors.horizontalCenter: parent.horizontalCenter
                readonly property real size: Kirigami.Units.gridUnit * 7
                asynchronous: true
                source: "images/logo.svg"
                sourceSize.width: size
                sourceSize.height: size
            }

            Text {
                anchors.horizontalCenter: parent.horizontalCenter
                color: "#ffffff"
                font.family: "Noto Sans"
                font.pixelSize: Kirigami.Units.gridUnit * 1.6
                font.weight: Font.DemiBold
                text: i18ndc("unity-ambiance", "@title", "Unity Ambiance")
                Accessible.name: text
                Accessible.role: Accessible.StaticText
                textFormat: Text.PlainText
            }

            Text {
                anchors.horizontalCenter: parent.horizontalCenter
                color: "#d6d2c9"
                font.family: "Noto Sans"
                font.pixelSize: Kirigami.Units.gridUnit * 0.85
                text: i18ndc("unity-ambiance", "@info", "KDE Plasma 6")
                Accessible.name: text
                Accessible.role: Accessible.StaticText
                textFormat: Text.PlainText
            }
        }

        Image {
            id: busyIndicator
            anchors.horizontalCenter: parent.horizontalCenter
            y: parent.height * 0.72
            asynchronous: true
            source: "images/busywidget.svg"
            sourceSize.height: Kirigami.Units.gridUnit * 2
            sourceSize.width: Kirigami.Units.gridUnit * 2
            RotationAnimator on rotation {
                from: 0
                to: 360
                duration: 2000
                loops: Animation.Infinite
                running: Kirigami.Units.longDuration > 1
            }
        }

        Text {
            anchors {
                bottom: parent.bottom
                horizontalCenter: parent.horizontalCenter
                bottomMargin: Kirigami.Units.gridUnit
            }
            color: "#d6d2c9"
            font.family: "Noto Sans"
            font.pixelSize: Kirigami.Units.gridUnit * 0.7
            text: i18ndc("unity-ambiance", "@info", "Graphite · Aubergine · Ubuntu Orange")
            Accessible.name: text
            Accessible.role: Accessible.StaticText
            textFormat: Text.PlainText
        }
    }

    OpacityAnimator {
        id: introAnimation
        running: false
        target: content
        from: 0
        to: 1
        duration: Kirigami.Units.veryLongDuration * 2
        easing.type: Easing.InOutQuad
    }
}
