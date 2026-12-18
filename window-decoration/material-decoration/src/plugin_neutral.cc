/*
 * SPDX-License-Identifier: GPL-2.0-or-later
 */

#include "Decoration.h"
#include "Button.h"

#include <KPluginFactory>

namespace Material
{

class NeutralDecoration : public Decoration
{
    Q_OBJECT
public:
    NeutralDecoration(QObject *parent = nullptr, const QVariantList &args = QVariantList())
        : Decoration(parent, args)
    {
        m_neutralVariant = true;
    }
};

} // namespace Material

K_PLUGIN_FACTORY_WITH_JSON(
    UnityAmbianceNeutralDecorationFactory,
    "unityambiance_neutral.json",
    registerPlugin<Material::NeutralDecoration>();
    registerPlugin<Material::Button>();
);

#include "plugin_neutral.moc"
