// SPDX-License-Identifier: MIT
import QtQuick
import QtQuick.Controls as QQC2
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.kcmutils as KCM

KCM.SimpleKCM {
    id: root

    property alias cfg_showUserNameInPanel: showUserPanelCheck.checked
    property alias cfg_showAboutComputer: showAboutCheck.checked
    property alias cfg_showHelpItem: showHelpCheck.checked
    property alias cfg_showConfiguratorItem: showConfiguratorCheck.checked
    property alias cfg_showSystemSettings: showSettingsCheck.checked
    property alias cfg_showUserEntry: showUserEntryCheck.checked
    property alias cfg_showLockScreen: showLockCheck.checked
    property alias cfg_showLogout: showLogoutCheck.checked
    property alias cfg_showSuspend: showSuspendCheck.checked
    property alias cfg_showRestart: showRestartCheck.checked
    property alias cfg_showShutdown: showShutdownCheck.checked
    property alias cfg_confirmPrompts: confirmPromptsCheck.checked
    property alias cfg_showEllipses: showEllipsesCheck.checked

    property bool cfg_showUserNameInPanelDefault
    property bool cfg_showAboutComputerDefault
    property bool cfg_showHelpItemDefault
    property bool cfg_showConfiguratorItemDefault
    property bool cfg_showSystemSettingsDefault
    property bool cfg_showUserEntryDefault
    property bool cfg_showLockScreenDefault
    property bool cfg_showLogoutDefault
    property bool cfg_showSuspendDefault
    property bool cfg_showRestartDefault
    property bool cfg_showShutdownDefault
    property bool cfg_confirmPromptsDefault
    property bool cfg_showEllipsesDefault

    Kirigami.FormLayout {
        Kirigami.Separator {
            Kirigami.FormData.isSection: true
            Kirigami.FormData.label: i18n("Panel Button")
        }

        QQC2.CheckBox {
            id: showUserPanelCheck
            Kirigami.FormData.label: i18n("Display:")
            text: i18n("Show user name next to power icon")
        }

        Kirigami.Separator {
            Kirigami.FormData.isSection: true
            Kirigami.FormData.label: i18n("Menu Items")
        }

        QQC2.CheckBox {
            id: showAboutCheck
            Kirigami.FormData.label: i18n("System:")
            text: i18n("About This Computer")
        }

        QQC2.CheckBox {
            id: showHelpCheck
            text: showEllipsesCheck.checked ? i18n("Desktop Help...") : i18n("Desktop Help")
        }

        QQC2.CheckBox {
            id: showConfiguratorCheck
            text: showEllipsesCheck.checked ? i18n("Unity Configurator...") : i18n("Unity Configurator")
        }

        QQC2.CheckBox {
            id: showSettingsCheck
            text: showEllipsesCheck.checked ? i18n("System Settings...") : i18n("System Settings")
        }

        QQC2.CheckBox {
            id: showUserEntryCheck
            Kirigami.FormData.label: i18n("Session:")
            text: i18n("Current user / Switch User row")
        }

        QQC2.CheckBox {
            id: showLockCheck
            text: i18n("Lock Screen")
        }

        QQC2.CheckBox {
            id: showLogoutCheck
            text: showEllipsesCheck.checked ? i18n("Log Out...") : i18n("Log Out")
        }

        QQC2.CheckBox {
            id: showSuspendCheck
            text: i18n("Suspend")
        }

        QQC2.CheckBox {
            id: showRestartCheck
            text: showEllipsesCheck.checked ? i18n("Restart...") : i18n("Restart")
        }

        QQC2.CheckBox {
            id: showShutdownCheck
            text: showEllipsesCheck.checked ? i18n("Shut Down...") : i18n("Shut Down")
        }

        Kirigami.Separator {
            Kirigami.FormData.isSection: true
            Kirigami.FormData.label: i18n("Behavior")
        }

        QQC2.CheckBox {
            id: confirmPromptsCheck
            Kirigami.FormData.label: i18n("Confirmation:")
            text: i18n("Prompt before Log Out, Restart, or Shut Down")
        }

        QQC2.CheckBox {
            id: showEllipsesCheck
            Kirigami.FormData.label: i18n("Labels:")
            text: i18n("Show ellipsis (...) on dialog and app menu items")
        }
    }
}
