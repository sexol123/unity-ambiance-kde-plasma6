/*
 * Copyright (C) 2020 Chris Holland <zrenfire@gmail.com>
 * Copyright (C) 2019 Zain Ahmad <zain.x.ahmad@gmail.com>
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
#include "MenuOverflowButton.h"
#include "Decoration.h"
#include "ApplicationMenuButton.h"


// Qt
#include <QPainter>


namespace Material
{

MenuOverflowButton::MenuOverflowButton(Decoration *decoration, const int buttonIndex, QObject *parent)
    : AppMenuButton(decoration, buttonIndex, parent)
{
    auto *decoratedClient = decoration->window();

    setVisible(decoratedClient->hasApplicationMenu());
}

MenuOverflowButton::~MenuOverflowButton()
{
}

void MenuOverflowButton::paintIcon(QPainter *painter, const QRectF &iconRect, const PixelSnapper &snapper)
{
    const auto *deco = qobject_cast<const Decoration *>(decoration());
    const bool useHamburger = !deco
        || deco->hamburgerMenu()
        || deco->overflowButtonStyle() == InternalSettings::OverflowHamburger;
    if (!useHamburger) {
        // Render crisp horizontal ellipsis ("...") when overflowing menu hits titlebar space.
        painter->save();
        painter->setRenderHint(QPainter::Antialiasing, true);
        painter->setPen(Qt::NoPen);
        painter->setBrush(foregroundColor());
        const qreal cy = iconRect.center().y();
        const qreal cx = iconRect.center().x();
        const qreal r = qBound(1.15, iconRect.height() * 0.11, 1.8);
        const qreal step = qBound(3.8, iconRect.width() * 0.28, 5.2);
        painter->drawEllipse(QPointF(cx - step, cy), r, r);
        painter->drawEllipse(QPointF(cx, cy), r, r);
        painter->drawEllipse(QPointF(cx + step, cy), r, r);
        painter->restore();
        return;
    }
    ApplicationMenuButton::paintIcon(this, painter, iconRect, snapper);
}

} // namespace Material
