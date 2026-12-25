/*
 * Copyright (C) 2026 Guido Iodice <guido[dot]iodice[at]gmail[dot]com>
 * Copyright (C) 2020 Chris Holland <zrenfire@gmail.com>
 * Copyright (C) 2016 Kai Uwe Broulik <kde@privat.broulik.de>
 * Copyright (C) 2014 by Hugo Pereira Da Costa <hugo.pereira@free.fr>
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 2 of the License, or
 * (at your option) any later version.
 *
 * This program is distributed in the hope that it will be useful,
 * but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 * GNU General Public License for more details.
 *
 * You should have received a copy of the GNU General Public License
 * along with this program. If not, see <http://www.gnu.org/licenses/>.
 */

// own
#include "AppMenuButton.h"
#include "Decoration.h"
#include "AppMenuButtonGroup.h"

// QT
#include <QApplication>

// KF
#include <KColorUtils>

// KDecoration3
#include <KDecoration3/DecoratedWindow>


namespace Material
{

namespace
{

QColor resolveMenuHighlight(const KDecoration3::DecoratedWindow *client)
{
    QColor hl = client ? client->palette().color(QPalette::Highlight) : QColor();
    if (!hl.isValid() || hl.alpha() == 0) {
        hl = qApp->palette().color(QPalette::Highlight);
    }
    if (!hl.isValid() || hl.alpha() == 0) {
        return QColor(QStringLiteral("#DD4814"));
    }
    if (hl.lightness() > 168) {
        hl = hl.darker(122);
    }
    return hl;
}

} // namespace

AppMenuButton::AppMenuButton(Decoration *decoration, const int buttonIndex, QObject *parent)
    : Button(KDecoration3::DecorationButtonType::Custom, decoration, parent)
    , m_buttonIndex(buttonIndex)
{
    setCheckable(true);

    connect(this, &AppMenuButton::clicked,
        this, &AppMenuButton::trigger);

    const auto *buttonGroup = qobject_cast<AppMenuButtonGroup *>(parent);
    if (buttonGroup) {
        setOpacity(buttonGroup->opacity());
    }
}

int AppMenuButton::buttonIndex() const
{
    return m_buttonIndex;
}

QColor AppMenuButton::backgroundColor() const
{
    const auto *buttonGroup = qobject_cast<AppMenuButtonGroup *>(parent());
    if (buttonGroup
        && buttonGroup->isMenuOpen()
        && buttonGroup->currentIndex() != m_buttonIndex
    ) {
        return Qt::transparent;
    }

    auto *deco = qobject_cast<Decoration *>(decoration());
    if (!deco) {
        return {};
    }

    if (deco->m_internalSettings->useSystemColors()) {
        auto *decoratedClient = deco->window();
        if (this->isChecked()) {
            return resolveMenuHighlight(decoratedClient);
        }
        if (this->isHovered()) {
            const bool lightHeader = deco->isLightCreamTitleBar()
                || deco->titleBarOpaqueBackgroundColor().lightness() >= 128;
            const QColor hoveredColor = lightHeader
                ? QColor(45, 42, 38, 28)
                : QColor(255, 255, 255, 34);
            QColor normalColor = hoveredColor;
            normalColor.setAlphaF(0.0);
            return KColorUtils::mix(normalColor, hoveredColor, transitionValue());
        }
    }

    return Button::backgroundColor();
}

QColor AppMenuButton::foregroundColor() const
{
    const auto *buttonGroup = qobject_cast<AppMenuButtonGroup *>(parent());
    const auto *deco = qobject_cast<Decoration *>(decoration());
    if (!deco) {
        return {};
    }

    if (buttonGroup
        && buttonGroup->isMenuOpen()
        && buttonGroup->currentIndex() != m_buttonIndex
    ) {
        return KColorUtils::mix(
            deco->titleBarBackgroundColor(),
            deco->titleBarForegroundColor(),
            0.82);
    }

    if (deco->m_internalSettings->useSystemColors() && this->isChecked()) {
        return QColor(QStringLiteral("#FFFFFF"));
    }

    return Button::foregroundColor();
}

void AppMenuButton::trigger()
{
    // qCDebug(category) << "AppMenuButton::trigger" << m_buttonIndex;

    auto *buttonGroup = qobject_cast<AppMenuButtonGroup *>(parent());
    if (!buttonGroup) {
        return;
    }

    buttonGroup->trigger(m_buttonIndex);
}

} // namespace Material
