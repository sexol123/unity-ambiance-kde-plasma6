// SPDX-License-Identifier: GPL-2.0-or-later
#pragma once

#include <QAbstractListModel>
#include <QDBusServiceWatcher>
#include <QElapsedTimer>
#include <QList>
#include <QMenu>
#include <QPoint>
#include <QPointer>
#include <QRect>
#include <QString>
#include <QWindow>
#include <memory>

class DBusMenuImporter;
class QAction;

namespace UnityGlobalMenu
{

class GlobalMenuModel : public QAbstractListModel
{
    Q_OBJECT
    Q_PROPERTY(QString serviceName READ serviceName WRITE setServiceName NOTIFY serviceNameChanged)
    Q_PROPERTY(QString objectPath READ objectPath WRITE setObjectPath NOTIFY objectPathChanged)
    Q_PROPERTY(bool menuAvailable READ menuAvailable NOTIFY menuAvailableChanged)
    Q_PROPERTY(int activeIndex READ activeIndex NOTIFY activeIndexChanged)
    Q_PROPERTY(int count READ rowCount NOTIFY countChanged)
    Q_PROPERTY(bool registerView READ registerView WRITE setRegisterView NOTIFY registerViewChanged)

public:
    enum Roles {
        TextRole = Qt::DisplayRole,
        RawTextRole = Qt::UserRole + 1,
        EnabledRole,
        HasMenuRole,
    };
    Q_ENUM(Roles)

    explicit GlobalMenuModel(QObject *parent = nullptr);
    ~GlobalMenuModel() override;

    int rowCount(const QModelIndex &parent = QModelIndex()) const override;
    QVariant data(const QModelIndex &index, int role = Qt::DisplayRole) const override;
    QHash<int, QByteArray> roleNames() const override;

    QString serviceName() const;
    void setServiceName(const QString &serviceName);

    QString objectPath() const;
    void setObjectPath(const QString &objectPath);

    bool menuAvailable() const;
    int activeIndex() const;

    bool registerView() const;
    void setRegisterView(bool enable);

    Q_INVOKABLE void setApplicationMenu(const QString &serviceName, const QString &objectPath);
    Q_INVOKABLE void clearMenu();
    Q_INVOKABLE void openMenu(int index,
                              QWindow *parentWindow,
                              int x,
                              int y,
                              int width,
                              int height,
                              int edge = 3,
                              bool switchOnly = false);
    Q_INVOKABLE void openFullMenu(QWindow *parentWindow,
                                  int x,
                                  int y,
                                  int width,
                                  int height,
                                  int edge = 3);
    Q_INVOKABLE void closeMenu();

    static QString stripMnemonic(const QString &text);

Q_SIGNALS:
    void serviceNameChanged();
    void objectPathChanged();
    void menuAvailableChanged();
    void activeIndexChanged();
    void countChanged();
    void registerViewChanged();
    void panelPointerMoved(int winX, int winY);
    void requestStepMenu(int delta);

protected:
    bool eventFilter(QObject *watched, QEvent *event) override;

private Q_SLOTS:
    void onMenuUpdated(QMenu *menu);
    void onServiceUnregistered(const QString &serviceName);
    void onPopupAboutToHide();
    void scheduleRebuild();
    void rebuildActions();

private:
    void reconnectImporter();
    void updateViewRegistration(bool shouldRegister);
    void setActiveIndex(int index);
    void ensurePopupMenu();
    void clearPopupActions();
    void populatePopupFrom(QMenu *sourceMenu);
    void closeOpenSubMenus();
    QPoint computePopupPos(QWindow *parentWindow, const QRect &itemRect, int edge, QPoint *outLocalAnchor) const;
    void showOrMovePopup(QMenu *sourceMenu,
                         QWindow *parentWindow,
                         const QRect &itemRect,
                         int edge,
                         int targetIndex);
    void setAppEventFilter(bool enable);

    QString m_serviceName;
    QString m_objectPath;
    QPointer<DBusMenuImporter> m_importer;
    QPointer<QMenu> m_menu;
    std::unique_ptr<QMenu> m_popupMenu;
    QPointer<QAction> m_loadingAction;
    QPointer<QMenu> m_currentSourceMenu;
    QPointer<QWindow> m_parentWindow;
    QRect m_currentItemRect;
    QPoint m_currentAnchorLocal;
    int m_currentEdge = 3;
    QList<QPointer<QAction>> m_actions;
    QDBusServiceWatcher *m_serviceWatcher = nullptr;
    int m_activeIndex = -1;
    int m_lastClosedIndex = -1;
    QElapsedTimer m_lastClosedTimer;
    bool m_menuAvailable = false;
    bool m_rebuildPending = false;
    bool m_appFilterInstalled = false;
    bool m_registerView = true;
    bool m_viewRegistered = false;
};

} // namespace UnityGlobalMenu
