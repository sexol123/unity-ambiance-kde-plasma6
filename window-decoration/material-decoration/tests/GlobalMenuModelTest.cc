// SPDX-License-Identifier: GPL-2.0-or-later

#include <QTest>
#include <QQmlComponent>
#include <QQmlEngine>

#include "../src/globalmenu/GlobalMenuModel.h"

class GlobalMenuModelTest : public QObject
{
    Q_OBJECT

private Q_SLOTS:
    void stripMnemonicHandlesEscapedAndSingleAmpersands()
    {
        QCOMPARE(UnityGlobalMenu::GlobalMenuModel::stripMnemonic(QStringLiteral("&File  ")),
                 QStringLiteral("File"));
        QCOMPARE(UnityGlobalMenu::GlobalMenuModel::stripMnemonic(QStringLiteral("&Bookmarks  ")),
                 QStringLiteral("Bookmarks"));
        QCOMPARE(UnityGlobalMenu::GlobalMenuModel::stripMnemonic(QStringLiteral("Search && &Replace")),
                 QStringLiteral("Search & Replace"));
        QCOMPARE(UnityGlobalMenu::GlobalMenuModel::stripMnemonic(QStringLiteral("Plain")),
                 QStringLiteral("Plain"));
    }

    void emptyStateAndSafeGuards()
    {
        UnityGlobalMenu::GlobalMenuModel model;
        model.setRegisterView(false);
        QCOMPARE(model.rowCount(), 0);
        QCOMPARE(model.menuAvailable(), false);
        QCOMPARE(model.activeIndex(), -1);

        // Out-of-bounds operations must remain safe no-ops.
        model.openMenu(-1, nullptr, 0, 0, 10, 10, 3, false);
        model.openMenu(5, nullptr, 0, 0, 10, 10, 3, false);
        model.openFullMenu(nullptr, 0, 0, 10, 10, 3);
        model.closeMenu();
        QCOMPARE(model.activeIndex(), -1);
    }

    void qmlPluginLoadsAndExposesGlobalMenuModel()
    {
        QQmlEngine engine;
        engine.addImportPath(QStringLiteral(UNITY_GLOBALMENU_QML_IMPORT_DIR));
        QQmlComponent component(&engine);
        component.setData(
            "import QtQuick\n"
            "import org.ambiance.unity.globalmenu 1.0 as UnityMenu\n"
            "QtObject {\n"
            "    property var m: UnityMenu.GlobalMenuModel { registerView: false }\n"
            "}\n",
            QUrl(QStringLiteral("qrc:/test.qml")));
        QVERIFY2(component.isReady(), qPrintable(component.errorString()));
        std::unique_ptr<QObject> obj(component.create());
        QVERIFY(obj != nullptr);
        QObject *m = obj->property("m").value<QObject *>();
        QVERIFY(m != nullptr);
        QCOMPARE(m->property("count").toInt(), 0);
        QCOMPARE(m->property("menuAvailable").toBool(), false);
    }
};

QTEST_MAIN(GlobalMenuModelTest)
#include "GlobalMenuModelTest.moc"
