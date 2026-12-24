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
    setAppEventFilter(false);
    m_popupMenu.reset();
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
    return out.trimmed();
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

void GlobalMenuModel::ensurePopupMenu()
{
    if (m_popupMenu) {
        return;
    }
    m_popupMenu = std::make_unique<QMenu>();
    m_popupMenu->setMouseTracking(true);
    connect(m_popupMenu.get(), &QMenu::aboutToHide,
            this, &GlobalMenuModel::onPopupAboutToHide, Qt::UniqueConnection);
}

void GlobalMenuModel::clearPopupActions()
{
    if (!m_popupMenu) {
        return;
    }
    const auto existing = m_popupMenu->actions();
    for (QAction *a : existing) {
        m_popupMenu->removeAction(a);
    }
}

void GlobalMenuModel::populatePopupFrom(QMenu *sourceMenu)
{
    if (!m_popupMenu) {
        return;
    }
    clearPopupActions();
    if (!sourceMenu) {
        return;
    }
    const auto srcActions = sourceMenu->actions();
    int added = 0;
    for (QAction *a : srcActions) {
        if (a) {
            m_popupMenu->addAction(a);
            ++added;
        }
    }
    if (added == 0) {
        // Keep a non-zero menu size while an async DBusMenu AboutToShow reply is in flight
        // so Wayland never rejects a 0x0 xdg_popup surface on first click.
        if (!m_loadingAction) {
            m_loadingAction = new QAction(QStringLiteral("…"), this);
            m_loadingAction->setEnabled(false);
        }
        m_popupMenu->addAction(m_loadingAction);
    }
}

void GlobalMenuModel::closeOpenSubMenus()
{
    if (!m_popupMenu) {
        return;
    }
    if (QAction *act = m_popupMenu->activeAction()) {
        if (QMenu *nested = act->menu(); nested && nested->isVisible()) {
            nested->hide();
        }
    }
    for (QAction *a : m_popupMenu->actions()) {
        if (a && a->menu() && a->menu()->isVisible()) {
            a->menu()->hide();
        }
    }
}

void GlobalMenuModel::setAppEventFilter(bool enable)
{
    if (m_appFilterInstalled == enable || !qApp) {
        return;
    }
    if (enable) {
        qApp->installEventFilter(this);
        m_appFilterInstalled = true;
    } else {
        qApp->removeEventFilter(this);
        m_appFilterInstalled = false;
    }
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
    if (m_currentSourceMenu && menu == m_currentSourceMenu && m_popupMenu && m_popupMenu->isVisible()) {
        populatePopupFrom(menu);
        m_popupMenu->ensurePolished();
        m_popupMenu->adjustSize();
        QPoint localAnchor;
        const QPoint pos = computePopupPos(m_parentWindow, m_currentItemRect, m_currentEdge, &localAnchor);
        m_currentAnchorLocal = localAnchor;
        m_popupMenu->setGeometry(QRect(pos, m_popupMenu->sizeHint()));
        m_popupMenu->update();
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
            // Warm-cache lazy top-level submenus in the background so first click opens populated immediately.
            if (m_importer && action->menu() && action->menu()->actions().isEmpty()) {
                m_importer->updateMenu(action->menu());
            }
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

    if (m_popupMenu && m_popupMenu->isVisible() && m_currentSourceMenu) {
        if (m_currentSourceMenu == m_menu) {
            populatePopupFrom(m_menu);
            setActiveIndex(newCount > 0 ? 0 : -1);
        } else {
            int matchedIndex = -1;
            for (int i = 0; i < newCount; ++i) {
                if (m_actions.at(i) && m_actions.at(i)->menu() == m_currentSourceMenu) {
                    matchedIndex = i;
                    break;
                }
            }
            if (matchedIndex >= 0) {
                setActiveIndex(matchedIndex);
            } else {
                closeMenu();
            }
        }
    } else if (m_activeIndex >= newCount) {
        setActiveIndex(-1);
    }

    const bool avail = (newCount > 0);
    if (m_menuAvailable != avail) {
        m_menuAvailable = avail;
        Q_EMIT menuAvailableChanged();
    }
}

QPoint GlobalMenuModel::computePopupPos(QWindow *parentWindow,
                                        const QRect &itemRect,
                                        int edge,
                                        QPoint *outLocalAnchor) const
{
    const QSize hint = m_popupMenu ? m_popupMenu->sizeHint() : QSize(180, 120);
    QPoint localAnchor(itemRect.x(), itemRect.y() + itemRect.height());
    switch (edge) {
    case EdgeBottom:
        localAnchor = QPoint(itemRect.x(), itemRect.y() - hint.height());
        break;
    case EdgeLeft:
        localAnchor = QPoint(itemRect.x() + itemRect.width(), itemRect.y());
        break;
    case EdgeRight:
        localAnchor = QPoint(itemRect.x() - hint.width(), itemRect.y());
        break;
    case EdgeTop:
    default:
        localAnchor = QPoint(itemRect.x(), itemRect.y() + itemRect.height());
        break;
    }

    const bool isWayland = QGuiApplication::platformName().startsWith(QStringLiteral("wayland"));
    QPoint globalPos;
    if (isWayland && parentWindow) {
        // On Wayland, layer-shell panels report origin (0,0) regardless of monitor offset.
        // Clamp strictly in panel-local coordinates so multi-monitor offsets never push popups off-screen.
        const int maxX = qMax(0, parentWindow->width() - hint.width());
        localAnchor.setX(qBound(0, localAnchor.x(), maxX));
        if (outLocalAnchor) {
            *outLocalAnchor = localAnchor;
        }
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
        if (outLocalAnchor) {
            *outLocalAnchor = parentWindow ? parentWindow->mapFromGlobal(globalPos) : globalPos;
        }
    }
    return globalPos;
}

void GlobalMenuModel::showOrMovePopup(QMenu *sourceMenu,
                                      QWindow *parentWindow,
                                      const QRect &itemRect,
                                      int edge,
                                      int targetIndex)
{
    if (!sourceMenu) {
        return;
    }
    ensurePopupMenu();

    const bool alreadyVisible = m_popupMenu->isVisible();
    if (alreadyVisible) {
        closeOpenSubMenus();
    }

    m_currentSourceMenu = sourceMenu;
    m_parentWindow = parentWindow;
    m_currentItemRect = itemRect;
    m_currentEdge = edge;

    // Trigger asynchronous DBusMenu refresh for dynamic items (Undo/Redo, Recent Files, etc.),
    // while populating immediately from cached actions so the popup opens synchronously.
    if (m_importer && sourceMenu != m_menu) {
        m_importer->updateMenu(sourceMenu);
    }

    populatePopupFrom(sourceMenu);
    m_popupMenu->setActiveAction(nullptr);
    m_popupMenu->ensurePolished();
    m_popupMenu->adjustSize();

    QPoint localAnchor;
    const QPoint globalPos = computePopupPos(parentWindow, itemRect, edge, &localAnchor);
    m_currentAnchorLocal = localAnchor;
    setActiveIndex(targetIndex);

    if (alreadyVisible) {
        // Single-QMenu Wayland-safe transition (KDE Bug #499525):
        // Never hide/recreate the active xdg_popup while switching between top-level menus.
        // One atomic setGeometry() triggers xdg_popup::reposition with zero grab loss,
        // zero focus flicker, and zero overlapping fade-out popups.
        m_popupMenu->setGeometry(QRect(globalPos, m_popupMenu->sizeHint()));
        m_popupMenu->update();
    } else {
        m_popupMenu->winId();
        if (parentWindow && m_popupMenu->windowHandle()) {
            m_popupMenu->windowHandle()->setTransientParent(parentWindow);
        }
        setAppEventFilter(true);
        m_popupMenu->popup(globalPos);
    }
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
        if (!switchOnly) {
            closeMenu();
        }
        return;
    }
    QAction *action = m_actions.at(index);
    if (!action || !action->isEnabled()) {
        return;
    }

    const bool popupVisible = m_popupMenu && m_popupMenu->isVisible();
    if (switchOnly && !popupVisible) {
        return;
    }

    if (popupVisible && m_activeIndex == index) {
        if (!switchOnly) {
            closeMenu();
        }
        return;
    }

    // Wayland dismisses an active popup on press before delivering press to the button;
    // avoid immediately re-opening the exact same button within 180 ms of dismissal.
    if (!switchOnly && !popupVisible && m_lastClosedIndex == index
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

    showOrMovePopup(subMenu, parentWindow, QRect(x, y, width, height), edge, index);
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
    const bool popupVisible = m_popupMenu && m_popupMenu->isVisible();
    if (popupVisible && m_currentSourceMenu == m_menu) {
        closeMenu();
        return;
    }
    if (!popupVisible && m_lastClosedIndex == -2
        && m_lastClosedTimer.isValid() && m_lastClosedTimer.elapsed() < 180) {
        m_lastClosedIndex = -1;
        return;
    }

    showOrMovePopup(m_menu, parentWindow, QRect(x, y, width, height), edge, 0);
}

void GlobalMenuModel::onPopupAboutToHide()
{
    setAppEventFilter(false);
    m_lastClosedIndex = (m_currentSourceMenu && m_currentSourceMenu == m_menu) ? -2 : m_activeIndex;
    m_lastClosedTimer.restart();
    m_currentSourceMenu = nullptr;
    clearPopupActions();
    setActiveIndex(-1);
}

void GlobalMenuModel::closeMenu()
{
    setAppEventFilter(false);
    m_currentSourceMenu = nullptr;
    if (m_popupMenu) {
        closeOpenSubMenus();
        if (m_popupMenu->isVisible()) {
            m_popupMenu->hide();
        }
        clearPopupActions();
    }
    setActiveIndex(-1);
}

bool GlobalMenuModel::eventFilter(QObject *watched, QEvent *event)
{
    if (!m_popupMenu || !m_popupMenu->isVisible()) {
        return QAbstractListModel::eventFilter(watched, event);
    }

    if (event->type() == QEvent::MouseMove && m_parentWindow) {
        const auto *me = static_cast<QMouseEvent *>(event);
        if (watched == m_parentWindow.data()) {
            const QPoint panelLocal = me->position().toPoint();
            if (panelLocal.x() >= 0 && panelLocal.x() <= m_parentWindow->width()
                && panelLocal.y() >= -4 && panelLocal.y() <= m_parentWindow->height() + 4) {
                Q_EMIT panelPointerMoved(panelLocal.x(), panelLocal.y());
            }
        } else if (watched == m_popupMenu.get()) {
            const QPoint localInPopup = me->position().toPoint();
            if (!m_popupMenu->rect().contains(localInPopup)) {
                const QPoint panelLocal = m_currentAnchorLocal + localInPopup;
                if (panelLocal.x() >= 0 && panelLocal.x() <= m_parentWindow->width()
                    && panelLocal.y() >= -4 && panelLocal.y() <= m_parentWindow->height() + 4) {
                    Q_EMIT panelPointerMoved(panelLocal.x(), panelLocal.y());
                }
            }
        } else if (auto *nestedMenu = qobject_cast<QMenu *>(watched)) {
            if (nestedMenu->isVisible()) {
                const QPoint localInNested = me->position().toPoint();
                if (!nestedMenu->rect().contains(localInNested)) {
                    const QPoint relToRoot = nestedMenu->mapToGlobal(localInNested) - m_popupMenu->mapToGlobal(QPoint(0, 0));
                    const QPoint panelLocal = m_currentAnchorLocal + relToRoot;
                    if (panelLocal.x() >= 0 && panelLocal.x() <= m_parentWindow->width()
                        && panelLocal.y() >= -4 && panelLocal.y() <= m_parentWindow->height() + 4) {
                        Q_EMIT panelPointerMoved(panelLocal.x(), panelLocal.y());
                    }
                }
            }
        }
    } else if (event->type() == QEvent::KeyPress && watched == m_popupMenu.get()) {
        if (QApplication::activePopupWidget() == m_popupMenu.get()) {
            const auto *ke = static_cast<QKeyEvent *>(event);
            if (ke->modifiers() == Qt::NoModifier) {
                const bool rtl = QGuiApplication::isRightToLeft();
                const int backKey = rtl ? Qt::Key_Right : Qt::Key_Left;
                const int forwardKey = rtl ? Qt::Key_Left : Qt::Key_Right;
                QAction *act = m_popupMenu->activeAction();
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
