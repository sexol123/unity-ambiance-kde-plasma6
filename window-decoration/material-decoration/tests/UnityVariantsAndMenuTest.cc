// SPDX-License-Identifier: GPL-2.0-or-later
#include "DecorationTestBackend.h"

#include <KConfigGroup>
#include <KDecoration3/DecorationButton>
#include <KDecoration3/DecorationSettings>
#include <KPluginFactory>
#include <KSharedConfig>
#include <QApplication>
#include <QImage>
#include <QMenu>
#include <QPainter>
#include <QPluginLoader>
#include <QTemporaryDir>
#include <QTest>
#include <QtMath>

class UnityVariantsAndMenuTest : public QObject
{
    Q_OBJECT
    QPluginLoader m_mainLoader;
    QPluginLoader m_neutralLoader;
    KPluginFactory *m_mainFactory = nullptr;
    KPluginFactory *m_neutralFactory = nullptr;

    static std::unique_ptr<KDecoration3::Decoration> create(KPluginFactory *factory, MaterialTest::Bridge &bridge)
    {
        return std::unique_ptr<KDecoration3::Decoration>(factory->create<KDecoration3::Decoration>(nullptr,
            {QVariantMap{{QStringLiteral("bridge"), QVariant::fromValue<KDecoration3::DecorationBridge *>(&bridge)}}}));
    }

    static QColor renderCloseCenterPixel(KPluginFactory *factory, bool modernFlat, bool closeAccentSetting)
    {
        auto config = KSharedConfig::openConfig(QStringLiteral("kdecoration_unityambiancerc"));
        config->deleteGroup(QStringLiteral("Windeco"));
        auto group = config->group(QStringLiteral("Windeco"));
        group.writeEntry("AnimationsEnabled", false);
        group.writeEntry("UnityButtonStyle", modernFlat ? "ButtonModernFlat" : "ButtonUnityClassic");
        group.writeEntry("CloseButtonUsesAccent", closeAccentSetting);
        config->sync();

        MaterialTest::Bridge bridge;
        auto deco = create(factory, bridge);
        if (!deco) return {};
        deco->create();
        deco->setSettings(std::make_shared<KDecoration3::DecorationSettings>(&bridge));
        bridge.options->leftButtons = {KDecoration3::DecorationButtonType::Close};
        bridge.options->rightButtons = {};
        if (!deco->init()) return {};
        Q_EMIT deco->settings()->reconfigured();
        deco->apply(deco->nextState()->clone());
        QCoreApplication::processEvents();

        const auto buttons = deco->findChildren<KDecoration3::DecorationButton *>();
        if (buttons.isEmpty()) return {};
        auto *closeBtn = buttons.first();

        QImage image(qCeil(deco->rect().width()), qCeil(deco->rect().height()), QImage::Format_ARGB32_Premultiplied);
        image.fill(QColor(44, 43, 41));
        {
            QPainter p(&image);
            closeBtn->paint(&p, deco->rect());
        }
        // Sample inside the circle disc slightly offset from the white X glyph center.
        const QPoint pt(qRound(closeBtn->geometry().center().x()), qRound(closeBtn->geometry().center().y()) - 6);
        return image.pixelColor(pt);
    }

private slots:
    void initTestCase()
    {
        m_mainLoader.setFileName(QString::fromUtf8(UNITY_AMBIANCE_PLUGIN));
        m_mainFactory = qobject_cast<KPluginFactory *>(m_mainLoader.instance());
        QVERIFY2(m_mainFactory, qPrintable(m_mainLoader.errorString()));

        m_neutralLoader.setFileName(QString::fromUtf8(UNITY_AMBIANCE_NEUTRAL_PLUGIN));
        m_neutralFactory = qobject_cast<KPluginFactory *>(m_neutralLoader.instance());
        QVERIFY2(m_neutralFactory, qPrintable(m_neutralLoader.errorString()));
    }

    void init()
    {
        auto config = KSharedConfig::openConfig(QStringLiteral("kdecoration_unityambiancerc"));
        config->deleteGroup(QStringLiteral("Windeco"));
        QVERIFY(config->sync());
    }

    void neutralPluginRemovesAccentColor()
    {
        const QColor accented = renderCloseCenterPixel(m_mainFactory, true, true);
        const QColor neutralPlugin = renderCloseCenterPixel(m_neutralFactory, true, true);
        const QColor neutralSetting = renderCloseCenterPixel(m_mainFactory, true, false);

        QVERIFY(accented.isValid());
        QVERIFY(neutralPlugin.isValid());
        QVERIFY(neutralSetting.isValid());

        // Main plugin with default accent uses saturated orange/accent; neutral plugin uses achromatic graphite.
        QVERIFY2(accented.saturation() > 100, qPrintable(QStringLiteral("Expected accented Close button, got %1").arg(accented.name())));
        QVERIFY2(neutralPlugin.saturation() < 25, qPrintable(QStringLiteral("Expected neutral Close button, got %1").arg(neutralPlugin.name())));
        QCOMPARE(neutralPlugin, neutralSetting);
    }

    void limVisibilityConditions()
    {
        auto config = KSharedConfig::openConfig(QStringLiteral("kdecoration_unityambiancerc"));
        auto group = config->group(QStringLiteral("Windeco"));
        group.writeEntry("MenuAlwaysShow", true);
        group.writeEntry("AnimationsEnabled", false);
        group.writeEntry("SearchEnabled", false);
        group.writeEntry("HideApplicationMenu", false);
        group.writeEntry("HideMenuWhenMaximized", true);
        group.writeEntry("MenuActiveWindowOnly", true);
        QVERIFY(config->sync());

        MaterialTest::Bridge bridge;
        auto deco = create(m_mainFactory, bridge);
        QVERIFY(deco);
        bridge.client->applicationMenuAvailable = true;
        bridge.client->active = true;
        deco->create();
        deco->setSettings(std::make_shared<KDecoration3::DecorationSettings>(&bridge));
        QVERIFY(deco->init());
        Q_EMIT deco->settings()->reconfigured();
        deco->apply(deco->nextState()->clone());

        QObject *model = nullptr;
        QObject *menuGroup = nullptr;
        for (auto *obj : deco->findChildren<QObject *>()) {
            if (qstrcmp(obj->metaObject()->className(), "Material::AppMenuModel") == 0) model = obj;
            if (qstrcmp(obj->metaObject()->className(), "Material::AppMenuButtonGroup") == 0) menuGroup = obj;
        }
        QVERIFY(model);
        QVERIFY(menuGroup);

        QMenu menu;
        menu.addMenu(QStringLiteral("File"))->addAction(QStringLiteral("Open"));
        QVERIFY(QMetaObject::invokeMethod(model, "onMenuUpdated", Qt::DirectConnection, Q_ARG(QMenu *, &menu)));
        QCoreApplication::processEvents();

        // Active & unmaximized -> showing
        QCOMPARE(menuGroup->property("showing").toBool(), true);

        // Maximized with HideMenuWhenMaximized=true -> suppressed
        bridge.client->maximizedHorizontal = true;
        bridge.client->maximizedVertical = true;
        Q_EMIT deco->window()->maximizedChanged(true);
        QCoreApplication::processEvents();
        QCOMPARE(menuGroup->property("showing").toBool(), false);

        // Restore unmaximized -> showing again
        bridge.client->maximizedHorizontal = false;
        bridge.client->maximizedVertical = false;
        Q_EMIT deco->window()->maximizedChanged(false);
        QCoreApplication::processEvents();
        QCOMPARE(menuGroup->property("showing").toBool(), true);

        // Inactive with MenuActiveWindowOnly=true -> suppressed
        bridge.client->active = false;
        Q_EMIT deco->window()->activeChanged(false);
        QCoreApplication::processEvents();
        QCOMPARE(menuGroup->property("showing").toBool(), false);

        // Active again -> showing
        bridge.client->active = true;
        Q_EMIT deco->window()->activeChanged(true);
        QCoreApplication::processEvents();
        QCOMPARE(menuGroup->property("showing").toBool(), true);

        // Global HideApplicationMenu=true -> suppressed even when active & unmaximized
        group.writeEntry("HideApplicationMenu", true);
        QVERIFY(config->sync());
        Q_EMIT deco->settings()->reconfigured();
        QCoreApplication::processEvents();
        QCOMPARE(menuGroup->property("showing").toBool(), false);
    }

    void breezeSystemTitleBarAndButtons()
    {
        auto config = KSharedConfig::openConfig(QStringLiteral("kdecoration_unityambiancerc"));
        config->deleteGroup(QStringLiteral("Windeco"));
        auto group = config->group(QStringLiteral("Windeco"));
        group.writeEntry("AnimationsEnabled", false);
        group.writeEntry("UnityButtonStyle", "ButtonBreeze");
        group.writeEntry("TitleBarStyle", "TitleBarSystemColors");
        group.writeEntry("CloseButtonUsesAccent", true);
        QVERIFY(config->sync());

        MaterialTest::Bridge bridge;
        auto deco = create(m_mainFactory, bridge);
        QVERIFY(deco);
        bridge.client->colors.setColor(QPalette::Active, QPalette::Window, QColor(0x29, 0x2c, 0x30));
        bridge.client->colors.setColor(QPalette::Active, QPalette::WindowText, QColor(0xfc, 0xfc, 0xfc));
        deco->create();
        deco->setSettings(std::make_shared<KDecoration3::DecorationSettings>(&bridge));
        bridge.options->leftButtons = {KDecoration3::DecorationButtonType::Close};
        bridge.options->rightButtons = {};
        QVERIFY(deco->init());
        Q_EMIT deco->settings()->reconfigured();
        deco->apply(deco->nextState()->clone());
        QCoreApplication::processEvents();

        QImage bgImg(qCeil(deco->rect().width()), 40, QImage::Format_ARGB32_Premultiplied);
        bgImg.fill(Qt::transparent);
        {
            QPainter p(&bgImg);
            deco->paint(&p, QRectF(0, 0, deco->rect().width(), 40));
        }
        // Sample titlebar center pixel: should match Breeze system color (#292c30) rather than #353430.
        const QColor tbPx = bgImg.pixelColor(qCeil(deco->rect().width()) / 2, 16);
        QCOMPARE(tbPx, QColor(0x29, 0x2c, 0x30));

        // At rest, Breeze Close button has no filled orange circle disc behind it.
        const auto buttons = deco->findChildren<KDecoration3::DecorationButton *>();
        QVERIFY(!buttons.isEmpty());
        const auto *closeBtn = buttons.first();
        const QPoint discSample(qRound(closeBtn->geometry().center().x()), qRound(closeBtn->geometry().center().y()) - 6);
        QCOMPARE(bgImg.pixelColor(discSample), QColor(0x29, 0x2c, 0x30));
    }
};

int main(int argc, char **argv)
{
    QTemporaryDir config;
    if (!config.isValid()) return 1;
    qputenv("XDG_CONFIG_HOME", config.path().toUtf8());
    QApplication app(argc, argv);
    UnityVariantsAndMenuTest test;
    return QTest::qExec(&test, argc, argv);
}
#include "UnityVariantsAndMenuTest.moc"
