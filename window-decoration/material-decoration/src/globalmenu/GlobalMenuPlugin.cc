// SPDX-License-Identifier: GPL-2.0-or-later

#include "GlobalMenuPlugin.h"
#include "GlobalMenuModel.h"

#include <QQmlEngine>

void UnityGlobalMenuPlugin::registerTypes(const char *uri)
{
    qmlRegisterType<UnityGlobalMenu::GlobalMenuModel>(uri, 1, 0, "GlobalMenuModel");
}
