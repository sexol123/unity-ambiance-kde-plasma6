// SPDX-License-Identifier: GPL-2.0-or-later

#include "GlobalMenuModel.h"

#include <dbusmenuimporter.h>

#include <QAction>
#include <QApplication>
#include <QDBusConnection>
#include <QDBusConnectionInterface>
#include <QEvent>
#include <QKeyEvent>
#include <QMouseEvent>
#include <QScreen>
#include <QTimer>

namespace UnityGlobalMenu
{

namespace
{
int s_kappmenuViewRefCount = 0;

constexpr auto kAppMenuViewService = "org.kde.kappmenuview";

// Matches PlasmaCore.Types.Location enum values for panel edges.
constexpr int EdgeTop = 3;
constexpr int EdgeBottom = 4;
constexpr int EdgeLeft = 5;
constexpr int EdgeRight = 6;

class PlainDBusMenuImporter : public DBusMenuImporter
{
public:
    PlainDBusMenuImporter(const QString &service, const QString &path, QObject *parent)
        : DBusMenuImporter(service, path, parent)
    {
    }

protected:
    QMenu *createMenu(QWidget *parent) override
    {
        return new QMenu(parent);
    }
};

} // namespace

GlobalMenuModel::GlobalMenuModel(QObject *parent)
    : QAbstractListModel(parent)
    , m_serviceWatcher(new QDBusServiceWatcher(this))
{
    m_serviceWatcher->setConnection(QDBusConnection::sessionBus());
    m_serviceWatcher->setWatchMode(QDBusServiceWatcher::WatchForUnregistration);
    connect(m_serviceWatcher, &QDBusServiceWatcher::serviceUnregistered,
            this, &GlobalMenuModel::onServiceUnregistered);

    updateViewRegistration(m_registerView);
}

GlobalMenuModel::~GlobalMenuModel()
{
    closeMenu();
    if (m_importer) {
        m_importer->disconnect(this);
        m_importer->deleteLater();
        m_importer = nullptr;
    }
    updateViewRegistration(false);
}

int GlobalMenuModel::rowCount(const QModelIndex &parent) const
{
    if (parent.isValid()) {
        return 0;
    }
    return static_cast<int>(m_actions.size());
}

QVariant GlobalMenuModel::data(const QModelIndex &index, int role) const
{
    if (!index.isValid() || index.row() < 0 || index.row() >= m_actions.size()) {
        return {};
    }
    QAction *action = m_actions.at(index.row());
    if (!action) {
        return {};
    }
    switch (role) {
    case TextRole:
        return stripMnemonic(action->text());
    case RawTextRole:
        return action->text();
    case EnabledRole:
        return action->isEnabled();
    case HasMenuRole:
        return action->menu() != nullptr;
    default:
        return {};
    }
}

QHash<int, QByteArray> GlobalMenuModel::roleNames() const
{
    return {
        {TextRole, QByteArrayLiteral("text")},
        {RawTextRole, QByteArrayLiteral("rawText")},
        {EnabledRole, QByteArrayLiteral("enabled")},
        {HasMenuRole, QByteArrayLiteral("hasMenu")},
    };
}

QString GlobalMenuModel::stripMnemonic(const QString &text)
{
    QString out;
    out.reserve(text.size());
    bool amp = false;
    for (const QChar ch : text) {
        if (amp) {
            out.append(ch);
            amp = false;
        } else if (ch == QLatin1Char('&')) {
            amp = true;
        } else {
            out.append(ch);
        }
    }
    return out;
}

QString GlobalMenuModel::serviceName() const
{
    return m_serviceName;
}

void GlobalMenuModel::setServiceName(const QString &serviceName)
{
    if (m_serviceName == serviceName) {
        return;
    }
    m_serviceName = serviceName;
    Q_EMIT serviceNameChanged();
    reconnectImporter();
}

QString GlobalMenuModel::objectPath() const
{
    return m_objectPath;
}

void GlobalMenuModel::setObjectPath(const QString &objectPath)
{
    if (m_objectPath == objectPath) {
        return;
    }
    m_objectPath = objectPath;
    Q_EMIT objectPathChanged();
    reconnectImporter();
}

bool GlobalMenuModel::menuAvailable() const
{
    return m_menuAvailable;
}

int GlobalMenuModel::activeIndex() const
{
    return m_activeIndex;
}

bool GlobalMenuModel::registerView() const
{
    return m_registerView;
}

void GlobalMenuModel::setRegisterView(bool enable)
{
    if (m_registerView == enable) {
        return;
    }
    m_registerView = enable;
    updateViewRegistration(m_registerView);
    Q_EMIT registerViewChanged();
}

void GlobalMenuModel::setApplicationMenu(const QString &serviceName, const QString &objectPath)
{
    const bool serviceChanged = (m_serviceName != serviceName);
    const bool pathChanged = (m_objectPath != objectPath);
    if (!serviceChanged && !pathChanged) {
        return;
    }
    m_serviceName = serviceName;
    m_objectPath = objectPath;
    if (serviceChanged) {
        Q_EMIT serviceNameChanged();
    }
    if (pathChanged) {
        Q_EMIT objectPathChanged();
    }
    reconnectImporter();
}

void GlobalMenuModel::clearMenu()
{
    setApplicationMenu(QString(), QString());
}

void GlobalMenuModel::updateViewRegistration(bool shouldRegister)
{
    if (shouldRegister == m_viewRegistered) {
        return;
    }
    auto *iface = QDBusConnection::sessionBus().interface();
    if (!iface) {
        m_viewRegistered = false;
        return;
    }
    if (shouldRegister) {
        if (s_kappmenuViewRefCount == 0) {
            iface->registerService(QString::fromLatin1(kAppMenuViewService),
                                   QDBusConnectionInterface::QueueService);
        }
        ++s_kappmenuViewRefCount;
        m_viewRegistered = true;
    } else {
        m_viewRegistered = false;
        if (s_kappmenuViewRefCount > 0) {
            --s_kappmenuViewRefCount;
            if (s_kappmenuViewRefCount == 0) {
                iface->unregisterService(QString::fromLatin1(kAppMenuViewService));
            }
        }
    }
}

void GlobalMenuModel::setActiveIndex(int index)
{
    if (m_activeIndex == index) {
        return;
    }
    m_activeIndex = index;
    Q_EMIT activeIndexChanged();
}

void GlobalMenuModel::reconnectImporter()
{
    closeMenu();

    if (m_importer) {
        m_importer->disconnect(this);
        m_importer->deleteLater();
        m_importer = nullptr;
    }
    m_menu = nullptr;

    if (m_serviceName.isEmpty() || m_objectPath.isEmpty()) {
        m_serviceWatcher->setWatchedServices({});
        rebuildActions();
        return;
    }

    m_serviceWatcher->setWatchedServices({m_serviceName});
    m_importer = new PlainDBusMenuImporter(m_serviceName, m_objectPath, this);
    connect(m_importer, &DBusMenuImporter::menuUpdated, this, &GlobalMenuModel::onMenuUpdated);
}

void GlobalMenuModel::clearPendingSubMenu()
{
    m_pendingSubMenu = nullptr;
    m_pendingWindow = nullptr;
    m_pendingGen = 0;
}

void GlobalMenuModel::onServiceUnregistered(const QString &serviceName)
{
    if (serviceName == m_serviceName) {
        clearMenu();
    }
}

void GlobalMenuModel::onMenuUpdated(QMenu *menu)
{
    if (!m_importer) {
        return;
    }
    if (!menu || menu == m_importer->menu()) {
        m_menu = m_importer->menu();
        scheduleRebuild();
        return;
    }
    if (m_pendingSubMenu && menu == m_pendingSubMenu && m_pendingGen == m_switchGeneration && m_currentMenu == menu) {
        QPointer<QMenu> targetMenu = m_pendingSubMenu;
        QPointer<QWindow> targetWindow = m_pendingWindow;
        const int px = m_pendingX;
        const int py = m_pendingY;
        const int pw = m_pendingWidth;
        const int ph = m_pendingHeight;
        const int pedge = m_pendingEdge;
        clearPendingSubMenu();
        m_switchingMenus = false;
        positionAndPopup(targetMenu, targetWindow, px, py, pw, ph, pedge);
    }
}

void GlobalMenuModel::scheduleRebuild()
{
    if (m_rebuildPending) {
        return;
    }
    m_rebuildPending = true;
    QMetaObject::invokeMethod(this, &GlobalMenuModel::rebuildActions, Qt::QueuedConnection);
}

void GlobalMenuModel::rebuildActions()
{
    m_rebuildPending = false;

    QList<QPointer<QAction>> nextActions;
    if (m_menu) {
        const auto rawActions = m_menu->actions();
        nextActions.reserve(rawActions.size());
        for (QAction *action : rawActions) {
            if (!action || action->isSeparator() || !action->isVisible()) {
                continue;
            }
            if (stripMnemonic(action->text()).trimmed().isEmpty()) {
                continue;
            }
            connect(action, &QAction::changed, this, &GlobalMenuModel::scheduleRebuild, Qt::UniqueConnection);
            nextActions.append(action);
        }
    }

    const int oldCount = static_cast<int>(m_actions.size());
    beginResetModel();
    m_actions = std::move(nextActions);
    endResetModel();

    const int newCount = static_cast<int>(m_actions.size());
    if (oldCount != newCount) {
        Q_EMIT countChanged();
    }

    if (m_currentMenu && m_currentMenu != m_menu) {
        int matchedIndex = -1;
        for (int i = 0; i < newCount; ++i) {
            if (m_actions.at(i) && m_actions.at(i)->menu() == m_currentMenu) {
                matchedIndex = i;
                break;
            }
        }
        if (matchedIndex >= 0) {
            setActiveIndex(matchedIndex);
        } else {
            closeMenu();
        }
    } else if (m_activeIndex >= newCount) {
        setActiveIndex(newCount > 0 && m_currentMenu == m_menu ? 0 : -1);
    }

    const bool avail = (newCount > 0);
    if (m_menuAvailable != avail) {
        m_menuAvailable = avail;
        Q_EMIT menuAvailableChanged();
    }
}

void GlobalMenuModel::positionAndPopup(QMenu *menu,
                                       QWindow *parentWindow,
                                       int x,
                                       int y,
                                       int width,
                                       int height,
                                       int edge)
{
    if (!menu) {
        return;
    }

    menu->adjustSize();
    menu->winId();
    if (parentWindow && menu->windowHandle()) {
        menu->windowHandle()->setTransientParent(parentWindow);
    }

    QPoint localAnchor(x, y + height);
    const QSize hint = menu->sizeHint();
    switch (edge) {
    case EdgeBottom:
        localAnchor = QPoint(x, y - hint.height());
        break;
    case EdgeLeft:
        localAnchor = QPoint(x + width, y);
        break;
    case EdgeRight:
        localAnchor = QPoint(x - hint.width(), y);
        break;
    case EdgeTop:
    default:
        localAnchor = QPoint(x, y + height);
        break;
    }

    const bool isWayland = QGuiApplication::platformName().startsWith(QStringLiteral("wayland"));
    m_currentEdge = edge;
    QPoint globalPos;

    if (isWayland && parentWindow) {
        // On Wayland, layer-shell panels report origin (0,0) regardless of monitor offset.
        // Clamp strictly in panel-local coordinates so multi-monitor offsets never push
        // xdg_positioner popups off-screen.
        const int maxX = qMax(0, parentWindow->width() - hint.width());
        localAnchor.setX(qBound(0, localAnchor.x(), maxX));
        m_currentAnchorLocal = localAnchor;
        globalPos = parentWindow->mapToGlobal(localAnchor);
    } else {
        globalPos = parentWindow ? parentWindow->mapToGlobal(localAnchor) : localAnchor;
        if (QScreen *screen = parentWindow ? parentWindow->screen() : QGuiApplication::primaryScreen()) {
            const QRect avail = screen->geometry();
            if (globalPos.x() + hint.width() > avail.right()) {
                globalPos.setX(qMax(avail.left(), avail.right() - hint.width()));
            }
            if (globalPos.x() < avail.left()) {
                globalPos.setX(avail.left());
            }
            if (edge == EdgeBottom && globalPos.y() < avail.top()) {
                globalPos.setY(avail.top());
            }
        }
        m_currentAnchorLocal = parentWindow ? parentWindow->mapFromGlobal(globalPos) : globalPos;
    }

    menu->popup(globalPos);
}

void GlobalMenuModel::openMenu(int index,
                               QWindow *parentWindow,
                               int x,
                               int y,
                               int width,
                               int height,
                               int edge,
                               bool switchOnly)
{
    if (index < 0 || index >= m_actions.size()) {
        closeMenu();
        return;
    }
    QAction *action = m_actions.at(index);
    if (!action || !action->isEnabled()) {
        return;
    }

    if (m_activeIndex == index && m_currentMenu && m_currentMenu->isVisible()) {
        if (!switchOnly) {
            closeMenu();
        }
        return;
    }

    // Wayland dismisses an active popup on press before delivering press to the button;
    // avoid immediately re-opening the exact same button within 180 ms of dismissal.
    if (!switchOnly && !m_currentMenu && m_lastClosedIndex == index
        && m_lastClosedTimer.isValid() && m_lastClosedTimer.elapsed() < 180) {
        m_lastClosedIndex = -1;
        return;
    }

    QMenu *subMenu = action->menu();
    if (!subMenu) {
        if (!switchOnly) {
            closeMenu();
            action->trigger();
        }
        return;
    }

    const quint64 gen = ++m_switchGeneration;
    clearPendingSubMenu();
    const bool hadOpenMenu = (m_currentMenu && m_currentMenu != subMenu && m_currentMenu->isVisible());

    m_switchingMenus = true;
    if (m_currentMenu && m_currentMenu != subMenu) {
        m_currentMenu->removeEventFilter(this);
        m_currentMenu->hide();
    }
    m_currentMenu = subMenu;
    m_parentWindow = parentWindow;
    setActiveIndex(index);

    subMenu->installEventFilter(this);
    connect(subMenu, &QMenu::aboutToHide,
            this, &GlobalMenuModel::onCurrentMenuAboutToHide, Qt::UniqueConnection);

    const bool needsLazyLoad = subMenu->actions().isEmpty() && m_importer;
    if (needsLazyLoad) {
        m_pendingSubMenu = subMenu;
        m_pendingWindow = parentWindow;
        m_pendingX = x;
        m_pendingY = y;
        m_pendingWidth = width;
        m_pendingHeight = height;
        m_pendingEdge = edge;
        m_pendingGen = gen;
        m_importer->updateMenu(subMenu);

        QPointer<QMenu> targetMenu(subMenu);
        QPointer<QWindow> targetWindow(parentWindow);
        QTimer::singleShot(180, this, [this, gen, targetMenu, targetWindow, x, y, width, height, edge]() {
            if (gen != m_switchGeneration || m_pendingGen != gen) {
                return;
            }
            clearPendingSubMenu();
            if (!targetMenu || m_currentMenu != targetMenu) {
                m_switchingMenus = false;
                if (m_currentMenu == targetMenu) {
                    m_currentMenu = nullptr;
                    setActiveIndex(-1);
                }
                return;
            }
            m_switchingMenus = false;
            positionAndPopup(targetMenu, targetWindow, x, y, width, height, edge);
        });
    } else if (hadOpenMenu) {
        // Defer popup by one event-loop tick so Wayland flushes the previous
        // xdg_popup grab teardown cleanly before creating the new popup grab.
        QPointer<QMenu> targetMenu(subMenu);
        QPointer<QWindow> targetWindow(parentWindow);
        QTimer::singleShot(0, this, [this, gen, targetMenu, targetWindow, x, y, width, height, edge]() {
            if (gen != m_switchGeneration) {
                return;
            }
            if (!targetMenu || m_currentMenu != targetMenu) {
                m_switchingMenus = false;
                if (m_currentMenu == targetMenu) {
                    m_currentMenu = nullptr;
                    setActiveIndex(-1);
                }
                return;
            }
            m_switchingMenus = false;
            positionAndPopup(targetMenu, targetWindow, x, y, width, height, edge);
        });
    } else {
        positionAndPopup(subMenu, parentWindow, x, y, width, height, edge);
        m_switchingMenus = false;
    }
}

void GlobalMenuModel::openFullMenu(QWindow *parentWindow,
                                   int x,
                                   int y,
                                   int width,
                                   int height,
                                   int edge)
{
    if (!m_menu || !m_menuAvailable) {
        return;
    }
    if (m_currentMenu == m_menu && m_menu->isVisible()) {
        closeMenu();
        return;
    }
    if (!m_currentMenu && m_lastClosedIndex == -2
        && m_lastClosedTimer.isValid() && m_lastClosedTimer.elapsed() < 180) {
        m_lastClosedIndex = -1;
        return;
    }

    const quint64 gen = ++m_switchGeneration;
    clearPendingSubMenu();
    const bool hadOpenMenu = (m_currentMenu && m_currentMenu != m_menu && m_currentMenu->isVisible());

    m_switchingMenus = true;
    if (m_currentMenu && m_currentMenu != m_menu) {
        m_currentMenu->removeEventFilter(this);
        m_currentMenu->hide();
    }
    m_currentMenu = m_menu;
    m_parentWindow = parentWindow;
    setActiveIndex(0);

    connect(m_menu, &QMenu::aboutToHide,
            this, &GlobalMenuModel::onCurrentMenuAboutToHide, Qt::UniqueConnection);

    if (hadOpenMenu) {
        QPointer<QMenu> targetMenu(m_menu);
        QPointer<QWindow> targetWindow(parentWindow);
        QTimer::singleShot(0, this, [this, gen, targetMenu, targetWindow, x, y, width, height, edge]() {
            if (gen != m_switchGeneration) {
                return;
            }
            if (!targetMenu || m_currentMenu != targetMenu) {
                m_switchingMenus = false;
                if (m_currentMenu == targetMenu) {
                    m_currentMenu = nullptr;
                    setActiveIndex(-1);
                }
                return;
            }
            m_switchingMenus = false;
            positionAndPopup(targetMenu, targetWindow, x, y, width, height, edge);
        });
    } else {
        positionAndPopup(m_menu, parentWindow, x, y, width, height, edge);
        m_switchingMenus = false;
    }
}

void GlobalMenuModel::onCurrentMenuAboutToHide()
{
    auto *hiddenMenu = qobject_cast<QMenu *>(sender());
    if (hiddenMenu) {
        hiddenMenu->removeEventFilter(this);
    }
    if (m_switchingMenus) {
        return;
    }
    if (!hiddenMenu || m_currentMenu == hiddenMenu) {
        m_lastClosedIndex = (hiddenMenu && hiddenMenu == m_menu) ? -2 : m_activeIndex;
        m_lastClosedTimer.restart();
        m_currentMenu = nullptr;
        setActiveIndex(-1);
    }
}

void GlobalMenuModel::closeMenu()
{
    ++m_switchGeneration;
    clearPendingSubMenu();
    m_switchingMenus = false;
    if (m_currentMenu) {
        QMenu *menu = m_currentMenu;
        m_currentMenu = nullptr;
        menu->removeEventFilter(this);
        if (menu->isVisible()) {
            menu->hide();
        }
    }
    setActiveIndex(-1);
}

bool GlobalMenuModel::eventFilter(QObject *watched, QEvent *event)
{
    if (!m_currentMenu || watched != m_currentMenu) {
        return QAbstractListModel::eventFilter(watched, event);
    }

    if (event->type() == QEvent::MouseMove && m_parentWindow) {
        const auto *me = static_cast<QMouseEvent *>(event);
        // Wayland-safe: compute panel-local position relative to the exact popup anchor
        // rather than relying on global screen coordinates (which are 0,0 on Wayland).
        const QPoint localInPopup = me->position().toPoint();
        if (!m_currentMenu->rect().contains(localInPopup)) {
            const QPoint panelLocal = m_currentAnchorLocal + localInPopup;
            if (panelLocal.x() >= 0 && panelLocal.x() <= m_parentWindow->width()
                && panelLocal.y() >= -4 && panelLocal.y() <= m_parentWindow->height() + 4) {
                Q_EMIT panelPointerMoved(panelLocal.x(), panelLocal.y());
            }
        }
    } else if (event->type() == QEvent::KeyPress) {
        if (QApplication::activePopupWidget() == m_currentMenu) {
            const auto *ke = static_cast<QKeyEvent *>(event);
            if (ke->modifiers() == Qt::NoModifier) {
                const bool rtl = QGuiApplication::isRightToLeft();
                const int backKey = rtl ? Qt::Key_Right : Qt::Key_Left;
                const int forwardKey = rtl ? Qt::Key_Left : Qt::Key_Right;
                QAction *act = m_currentMenu->activeAction();
                if (ke->key() == backKey) {
                    Q_EMIT requestStepMenu(-1);
                    return true;
                }
                if (ke->key() == forwardKey && (!act || !act->menu() || !act->isEnabled())) {
                    Q_EMIT requestStepMenu(1);
                    return true;
                }
            }
        }
    }

    return QAbstractListModel::eventFilter(watched, event);
}

} // namespace UnityGlobalMenu
