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
#include <QFontMetricsF>
#include <QPainter>


namespace Material
{

MenuOverflowButton::MenuOverflowButton(Decoration *decoration, const int buttonIndex, QObject *parent)
    : AppMenuButton(decoration, buttonIndex, parent)
{
    auto *decoratedClient = decoration->window();

    setVisible(decoratedClient->hasApplicationMenu());
    setHeight(decoration->titleBarHeight());
}

MenuOverflowButton::~MenuOverflowButton()
{
}

void MenuOverflowButton::setHeight(qreal buttonHeight)
{
    const auto *deco = qobject_cast<const Decoration *>(decoration());
    const bool useHamburger = !deco
        || deco->hamburgerMenu()
        || deco->overflowButtonStyle() == InternalSettings::OverflowHamburger;
    if (!useHamburger) {
        // Compact pill width matching adjacent TextButtons instead of a wide square button.
        const qreal pad = deco->m_internalSettings ? deco->m_internalSettings->menuButtonHorzPadding() : 4.0;
        const qreal dotsWidth = 10.0;
        updateSize(qMax(18.0, dotsWidth + pad * 2.0), buttonHeight);
        return;
    }
    AppMenuButton::setHeight(buttonHeight);
}

void MenuOverflowButton::paintIcon(QPainter *painter, const QRectF &iconRect, const PixelSnapper &snapper)
{
    const auto *deco = qobject_cast<const Decoration *>(decoration());
    const bool useHamburger = !deco
        || deco->hamburgerMenu()
        || deco->overflowButtonStyle() == InternalSettings::OverflowHamburger;
    if (!useHamburger) {
        // Render crisp horizontal ellipsis ("...") aligned to the baseline of adjacent menu labels.
        painter->save();
        painter->setRenderHint(QPainter::Antialiasing, true);
        painter->setPen(Qt::NoPen);
        painter->setBrush(foregroundColor());
        const QFontMetricsF fm(deco->menuFont());
        const qreal cx = iconRect.center().x();
        const qreal r = qBound(1.05, iconRect.height() * 0.085, 1.45);
        const qreal step = qBound(3.0, r * 2.75, 4.0);
        const qreal baselineY = iconRect.center().y() + (fm.ascent() - fm.descent()) * 0.5;
        const qreal cy = qMin(iconRect.bottom() - r - 1.5, baselineY - r * 0.85);
        painter->drawEllipse(QPointF(cx - step, cy), r, r);
        painter->drawEllipse(QPointF(cx, cy), r, r);
        painter->drawEllipse(QPointF(cx + step, cy), r, r);
        painter->restore();
        return;
    }
    ApplicationMenuButton::paintIcon(this, painter, iconRect, snapper);
}

} // namespace Material
