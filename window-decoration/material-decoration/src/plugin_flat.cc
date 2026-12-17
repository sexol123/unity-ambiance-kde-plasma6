/*
 * SPDX-License-Identifier: GPL-2.0-or-later
 */

#include "Decoration.h"
#include "Button.h"

#include <KPluginFactory>

namespace Material
{

class FlatDecoration : public Decoration
{
    Q_OBJECT
public:
    FlatDecoration(QObject *parent = nullptr, const QVariantList &args = QVariantList())
        : Decoration(parent, args)
    {
        m_flatVariant = true;
    }
};

} // namespace Material

K_PLUGIN_FACTORY_WITH_JSON(
    UnityAmbianceFlatDecorationFactory,
    "unityambiance_flat.json",
    registerPlugin<Material::FlatDecoration>();
    registerPlugin<Material::Button>();
);

#include "plugin_flat.moc"
