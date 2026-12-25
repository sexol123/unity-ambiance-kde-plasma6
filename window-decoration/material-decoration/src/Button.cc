/*
 * Copyright (C) 2025 Guido Iodice <guido[dot]iodice[at]gmail[dot]com>
 * Copyright (C) 2020 Chris Holland <zrenfire@gmail.com>
 * Copyright (C) 2018 Vlad Zagorodniy <vladzzag@gmail.com>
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
#include "BuildConfig.h"
#include "Button.h"
#include "ButtonBackground.h"
#include "LongPressAction.h"
#include "TilingController.h"
#include "Material.h"
#include "Decoration.h"

#include "AppIconButton.h"
#include "AppMenuButton.h"
#include "ApplicationMenuButton.h"
#include "OnAllDesktopsButton.h"
#include "ContextHelpButton.h"
#include "ShadeButton.h"
#include "KeepAboveButton.h"
#include "KeepBelowButton.h"
#include "CloseButton.h"
#include "MaximizeButton.h"
#include "MinimizeButton.h"

#if HAVE_EXCLUDE_FROM_CAPTURE
#include "ExcludeFromCaptureButton.h"
#endif

#include "TextButton.h"

// KDecoration
#include <KDecoration3/DecoratedWindow>
#include <KDecoration3/Decoration>
#include <KDecoration3/DecorationButton>
#include <KDecoration3/ScaleHelpers>

// KF
#include <KColorUtils>
#include <KLocalizedString>

// Qt
#include <QCoreApplication>
#include <QDebug>
#include <QHoverEvent>
#include <QMouseEvent>
#include <QPainter>
#include <QPaintEngine>
#include <QVariantAnimation>
#include <QTimer>
#include <QDBusConnection>
#include <QDBusMessage>
#include <QDBusPendingCallWatcher>
#include <QCursor>
#include <QToolTip>
#include <QScopedValueRollback>
#include <QApplication>
#include <QLinearGradient>
#include <QPainterPath>
#include <QPalette>
#include <algorithm>
#include <cmath>

#define UPDATE_GEOM() update(geometry().adjusted(-1, -1, 1, 1))


namespace Material
{

namespace
{

KDecoration3::DecorationButtonType buttonTypeFromArgs(const QVariantList &args)
{
    return args.value(0).value<KDecoration3::DecorationButtonType>();
}

Decoration *decorationFromArgs(const QVariantList &args)
{
    return args.value(1).value<Decoration *>();
}

// Unity 7 Ambiance parity: left-side close/minimize/maximize are crisp 18 px
// bevelled circles inside a dark recessed socket on a 30 px dark gradient
// titlebar. Close uses the active KDE palette Highlight accent (mapping the
// default Ubuntu orange selection shades to signature #DF4A16); Minimize and
// Maximize use warm graphite gradients with physical-pixel-snapped glyphs.
bool isUnityAmbianceCircleButton(KDecoration3::DecorationButtonType type)
{
    return type == KDecoration3::DecorationButtonType::Close
        || type == KDecoration3::DecorationButtonType::Minimize
        || type == KDecoration3::DecorationButtonType::Maximize;
}

QColor resolveCloseAccent(const Decoration *deco, bool modernFlat)
{
    const QColor fallback(modernFlat ? QStringLiteral("#E95420") : QStringLiteral("#DF4A16"));
    if (!deco || !deco->window()) {
        return fallback;
    }
    const QColor palHighlight = deco->window()->palette().color(QPalette::Highlight);
    if (!palHighlight.isValid() || palHighlight.alpha() == 0) {
        return fallback;
    }
    const QString hex = palHighlight.name(QColor::HexRgb).toLower();
    if (hex == QStringLiteral("#c23c0e")
        || hex == QStringLiteral("#dd4814")
        || hex == QStringLiteral("#e95420")) {
        return fallback;
    }
    if (palHighlight.lightness() > 175) {
        return palHighlight.darker(120);
    }
    return palHighlight;
}

void paintUnityAmbianceCircleButton(QPainter *painter, const QRectF &rect,
                                    const Decoration *deco,
                                    const PixelSnapper &snapper,
                                    KDecoration3::DecorationButtonType type,
                                    bool modernFlat,
                                    bool active, bool hovered, bool pressed, bool checked,
                                    qreal opacity)
{
    if (opacity <= 0.0 || rect.width() <= 0.0 || rect.height() <= 0.0) {
        return;
    }

    const qreal scale = snapper.localToPhysicalScale() > 0.0 ? snapper.localToPhysicalScale() : 1.0;
    const qreal px = 1.0 / scale;

    const qreal desiredDiam = deco ? deco->circleButtonDiameter() : 18.0;
    const qreal targetDiam = qBound(12.0, qMin(desiredDiam, qMin(rect.width(), rect.height()) - 3.0), 32.0);
    int physDiam = std::max(12, static_cast<int>(std::lround(targetDiam * scale)));
    if (physDiam % 2 != 0) {
        physDiam -= 1;
    }
    const qreal diameter = physDiam / scale;
    const int physLeft = static_cast<int>(std::lround((rect.center().x() - diameter / 2.0) * scale));
    const int physTop = static_cast<int>(std::lround((rect.center().y() - diameter / 2.0) * scale));
    const QRectF circleRect(physLeft / scale, physTop / scale, diameter, diameter);
    const QPointF center = circleRect.center();

    const bool useAccentClose = (type == KDecoration3::DecorationButtonType::Close)
        && (!deco || deco->useCloseAccent())
        && (active || hovered || pressed);
    const bool lightCream = deco && deco->isLightCreamTitleBar();
    QColor glyph;

    painter->save();
    painter->setOpacity(painter->opacity() * opacity);
    painter->setRenderHint(QPainter::Antialiasing, true);

    if (modernFlat) {
        // Modern Flat Ubuntu (Yaru) style: borderless flat circle pills with zero 3D bevel or ring.
        QColor fill;
        if (useAccentClose) {
            QColor base = resolveCloseAccent(deco, true);
            fill = pressed ? base.darker(115) : (hovered ? base.lighter(112) : base);
            glyph = QColor(QStringLiteral("#FFFFFF"));
        } else if (lightCream) {
            const int alpha = pressed ? 58 : (hovered ? 40 : (active ? 24 : 15));
            fill = QColor(45, 42, 38, alpha);
            glyph = (active || hovered) ? QColor(QStringLiteral("#383530")) : QColor(QStringLiteral("#7A756D"));
        } else {
            const int alpha = pressed ? 64 : (hovered ? 48 : (active ? 28 : 18));
            fill = QColor(255, 255, 255, alpha);
            glyph = (active || hovered) ? QColor(QStringLiteral("#F4F3F1")) : QColor(QStringLiteral("#BEB9B2"));
        }
        painter->setPen(Qt::NoPen);
        painter->setBrush(fill);
        painter->drawEllipse(circleRect);
    } else {
        // Authentic Unity 7.4 matte circle (no double inner white ring).
        QColor gradTop;
        QColor gradBot;
        QColor outerRing;
        if (useAccentClose) {
            QColor base = resolveCloseAccent(deco, false);
            if (pressed) {
                base = base.darker(115);
                gradTop = base.darker(106);
                gradBot = base.lighter(104);
            } else if (hovered) {
                base = base.lighter(110);
                gradTop = base.lighter(108);
                gradBot = base.darker(108);
            } else {
                gradTop = base.lighter(107);
                gradBot = base.darker(109);
            }
            outerRing = lightCream ? QColor(120, 95, 78, active ? 110 : 75) : QColor(18, 16, 15, active ? 135 : 95);
            glyph = QColor(QStringLiteral("#FFFFFF"));
        } else if (lightCream) {
            if (pressed) {
                gradTop = QColor(QStringLiteral("#CFC9BE"));
                gradBot = QColor(QStringLiteral("#DDD7CC"));
            } else if (hovered) {
                gradTop = QColor(QStringLiteral("#E5E0D6"));
                gradBot = QColor(QStringLiteral("#D6D0C4"));
            } else if (active) {
                gradTop = QColor(QStringLiteral("#E2DDD3"));
                gradBot = QColor(QStringLiteral("#D5CFC4"));
            } else {
                gradTop = QColor(QStringLiteral("#EBE7DF"));
                gradBot = QColor(QStringLiteral("#E0DBD1"));
            }
            outerRing = QColor(115, 108, 98, active ? 95 : 65);
            glyph = (active || hovered) ? QColor(QStringLiteral("#383530")) : QColor(QStringLiteral("#7A756D"));
        } else if (active) {
            if (pressed) {
                gradTop = QColor(QStringLiteral("#302F2C"));
                gradBot = QColor(QStringLiteral("#3A3935"));
            } else if (hovered) {
                gradTop = QColor(QStringLiteral("#5D5B54"));
                gradBot = QColor(QStringLiteral("#4B4A45"));
            } else {
                gradTop = QColor(QStringLiteral("#4D4C47"));
                gradBot = QColor(QStringLiteral("#3F3E3A"));
            }
            outerRing = QColor(18, 17, 16, 115);
            glyph = QColor(QStringLiteral("#EBEAE7"));
        } else {
            if (pressed) {
                gradTop = QColor(QStringLiteral("#33322F"));
                gradBot = QColor(QStringLiteral("#3B3A36"));
            } else if (hovered) {
                gradTop = QColor(QStringLiteral("#58564F"));
                gradBot = QColor(QStringLiteral("#484742"));
            } else {
                gradTop = QColor(QStringLiteral("#494843"));
                gradBot = QColor(QStringLiteral("#403F3B"));
            }
            outerRing = QColor(18, 17, 16, 72);
            glyph = hovered ? QColor(QStringLiteral("#EBEAE7")) : QColor(QStringLiteral("#BFBBAE"));
        }

        const QRectF discRect = circleRect.adjusted(0.5 * px, 0.5 * px, -0.5 * px, -0.5 * px);
        QLinearGradient discGrad(discRect.topLeft(), discRect.bottomLeft());
        discGrad.setColorAt(0.0, gradTop);
        discGrad.setColorAt(1.0, gradBot);
        painter->setPen(QPen(outerRing, px));
        painter->setBrush(discGrad);
        painter->drawEllipse(discRect);
    }

    auto evenPhys = [scale](qreal localVal, int minVal) -> int {
        int v = std::max(minVal, static_cast<int>(std::lround(localVal * scale)));
        if (v % 2 != 0) {
            v += 1;
        }
        return v;
    };

    auto makeWindowFrame = [scale](int x, int y, int w, int h, int topT, int wallT) -> QPainterPath {
        QPainterPath p;
        p.setFillRule(Qt::OddEvenFill);
        p.addRect(QRectF(x / scale, y / scale, w / scale, h / scale));
        const int innerW = w - 2 * wallT;
        const int innerH = h - topT - wallT;
        if (innerW > 0 && innerH > 0) {
            p.addRect(QRectF((x + wallT) / scale, (y + topT) / scale, innerW / scale, innerH / scale));
        }
        return p;
    };

    const qreal gScale = diameter / 18.0;

    switch (type) {
    case KDecoration3::DecorationButtonType::Close: {
        painter->setRenderHint(QPainter::Antialiasing, true);
        const qreal glyphHalf = qBound(1.8, diameter * 0.158, 4.8);
        const qreal penWidth = qBound(1.05, diameter * 0.072, 2.15);
        painter->setBrush(Qt::NoBrush);
        QPen glyphPen(glyph, penWidth, Qt::SolidLine, Qt::RoundCap, Qt::RoundJoin);
        painter->setPen(glyphPen);
        painter->drawLine(QPointF(center.x() - glyphHalf, center.y() - glyphHalf),
                          QPointF(center.x() + glyphHalf, center.y() + glyphHalf));
        painter->drawLine(QPointF(center.x() + glyphHalf, center.y() - glyphHalf),
                          QPointF(center.x() - glyphHalf, center.y() + glyphHalf));
        break;
    }
    case KDecoration3::DecorationButtonType::Minimize: {
        painter->setRenderHint(QPainter::Antialiasing, false);
        painter->setPen(Qt::NoPen);
        const int barW = evenPhys(diameter * 0.39, 5);
        const int barH = std::max(1, static_cast<int>(std::lround(1.15 * gScale * scale)));
        const int bx = physLeft + (physDiam - barW) / 2;
        const int yShift = modernFlat ? 0 : std::max(1, static_cast<int>(std::lround(1.0 * gScale * scale)));
        const int by = physTop + (physDiam - barH) / 2 + yShift;
        painter->fillRect(QRectF(bx / scale, by / scale, barW / scale, barH / scale), glyph);
        break;
    }
    case KDecoration3::DecorationButtonType::Maximize: {
        painter->setRenderHint(QPainter::Antialiasing, false);
        painter->setPen(Qt::NoPen);
        const int boxW = evenPhys(diameter * 0.39, 5);
        const int boxH = evenPhys(diameter * 0.39, 5);
        const int bx = physLeft + (physDiam - boxW) / 2;
        const int by = physTop + (physDiam - boxH) / 2;
        const int wallT = std::max(1, static_cast<int>(std::lround(1.1 * gScale * scale)));
        const int topT = modernFlat ? wallT : std::max(wallT, static_cast<int>(std::lround(1.4 * gScale * scale)));

        QPainterPath glyphPath;
        if (checked) {
            const int off = std::max(2, static_cast<int>(std::lround(2.0 * gScale * scale)));
            const int rw = std::max(4, boxW - off);
            const int rh = std::max(4, boxH - off);
            const int gap = std::max(1, static_cast<int>(std::lround(0.85 * gScale * scale)));
            QPainterPath backFrame = makeWindowFrame(bx + off, by, rw, rh, wallT, wallT);
            QPainterPath frontCutout;
            frontCutout.addRect(QRectF((bx - gap) / scale, (by + off - gap) / scale,
                                       (rw + 2 * gap) / scale, (rh + 2 * gap) / scale));
            glyphPath = backFrame.subtracted(frontCutout);
            glyphPath.addPath(makeWindowFrame(bx, by + off, rw, rh, topT, wallT));
        } else {
            glyphPath = makeWindowFrame(bx, by, boxW, boxH, topT, wallT);
        }
        painter->setBrush(glyph);
        painter->drawPath(glyphPath);
        break;
    }
    default:
        break;
    }

    painter->restore();
}

void paintBreezeButton(QPainter *painter, const QRectF &rect,
                       const Decoration *deco,
                       const PixelSnapper &snapper,
                       KDecoration3::DecorationButtonType type,
                       bool active, bool hovered, bool pressed, bool checked,
                       qreal opacity)
{
    if (opacity <= 0.0 || rect.width() <= 0.0 || rect.height() <= 0.0) {
        return;
    }

    const qreal scale = snapper.localToPhysicalScale() > 0.0 ? snapper.localToPhysicalScale() : 1.0;
    const qreal desiredDiam = deco ? deco->circleButtonDiameter() : 18.0;
    const qreal targetDiam = qBound(12.0, qMin(desiredDiam, qMin(rect.width(), rect.height()) - 3.0), 32.0);
    int physDiam = std::max(12, static_cast<int>(std::lround(targetDiam * scale)));
    if (physDiam % 2 != 0) {
        physDiam -= 1;
    }
    const qreal diameter = physDiam / scale;
    const int physLeft = static_cast<int>(std::lround((rect.center().x() - diameter / 2.0) * scale));
    const int physTop = static_cast<int>(std::lround((rect.center().y() - diameter / 2.0) * scale));
    const QRectF circleRect(physLeft / scale, physTop / scale, diameter, diameter);
    const QPointF center = circleRect.center();

    const QColor titleBg = deco ? deco->titleBarOpaqueBackgroundColor() : QColor(QStringLiteral("#31363B"));
    QColor titleFg = deco ? deco->titleBarForegroundColor() : QColor(QStringLiteral("#EFF0F1"));
    if (!titleFg.isValid()) {
        titleFg = QColor(QStringLiteral("#EFF0F1"));
    }

    QColor glyph = active ? titleFg : KColorUtils::mix(titleBg, titleFg, 0.72);
    QColor bgFill(Qt::transparent);

    const bool isClose = (type == KDecoration3::DecorationButtonType::Close);
    const bool useWarningClose = isClose && (!deco || deco->useCloseAccent());

    if (hovered || pressed) {
        if (useWarningClose) {
            QColor warnCol;
            if (deco && deco->window()) {
                warnCol = deco->window()->color(KDecoration3::ColorGroup::Warning,
                                                KDecoration3::ColorRole::Foreground);
            }
            if (!warnCol.isValid() || warnCol.alpha() == 0) {
                warnCol = QColor(QStringLiteral("#DA4453"));
            }
            bgFill = pressed ? warnCol.darker(115) : warnCol;
            glyph = QColor(QStringLiteral("#FFFFFF"));
        } else {
            bgFill = titleFg;
            bgFill.setAlpha(pressed ? 64 : 38);
            glyph = titleFg;
        }
    }

    painter->save();
    painter->setOpacity(painter->opacity() * opacity);
    painter->setRenderHint(QPainter::Antialiasing, true);

    if (bgFill.alpha() > 0) {
        painter->setPen(Qt::NoPen);
        painter->setBrush(bgFill);
        painter->drawEllipse(circleRect);
    }

    const qreal gScale = diameter / 18.0;
    const qreal penWidth = qBound(1.05, 1.35 * gScale, 2.2);
    painter->setBrush(Qt::NoBrush);
    QPen glyphPen(glyph, penWidth, Qt::SolidLine, Qt::RoundCap, Qt::RoundJoin);
    painter->setPen(glyphPen);

    switch (type) {
    case KDecoration3::DecorationButtonType::Close: {
        const qreal r = 3.5 * gScale;
        painter->drawLine(QPointF(center.x() - r, center.y() - r),
                          QPointF(center.x() + r, center.y() + r));
        painter->drawLine(QPointF(center.x() + r, center.y() - r),
                          QPointF(center.x() - r, center.y() + r));
        break;
    }
    case KDecoration3::DecorationButtonType::Minimize: {
        const qreal hw = 4.2 * gScale;
        const qreal yTop = center.y() - 1.6 * gScale;
        const qreal yBot = center.y() + 2.4 * gScale;
        painter->drawPolyline(QVector<QPointF>{
            QPointF(center.x() - hw, yTop),
            QPointF(center.x(), yBot),
            QPointF(center.x() + hw, yTop)
        });
        break;
    }
    case KDecoration3::DecorationButtonType::Maximize: {
        if (checked) {
            const qreal r = 3.8 * gScale;
            painter->drawPolygon(QPolygonF{
                QPointF(center.x(), center.y() - r),
                QPointF(center.x() + r, center.y()),
                QPointF(center.x(), center.y() + r),
                QPointF(center.x() - r, center.y())
            });
        } else {
            const qreal hw = 4.2 * gScale;
            const qreal yTop = center.y() - 2.4 * gScale;
            const qreal yBot = center.y() + 1.6 * gScale;
            painter->drawPolyline(QVector<QPointF>{
                QPointF(center.x() - hw, yBot),
                QPointF(center.x(), yTop),
                QPointF(center.x() + hw, yBot)
            });
        }
        break;
    }
    default:
        break;
    }

    painter->restore();
}

}   
    
Button::Button(KDecoration3::DecorationButtonType type, Decoration *decoration, QObject *parent)
    : DecorationButton(type, decoration, parent)
    , m_animationEnabled(true)
    , m_animation(new QVariantAnimation(this))
    , m_opacity(1)
    , m_transitionValue(0)
    , m_padding()
    , m_isGtkButton(false)
    , m_holdTimer(new QTimer(this))
    , m_penScale(1.0)
{
    m_holdTimer->setSingleShot(true);
    connect(m_holdTimer, &QTimer::timeout, this, &Button::handleHoldTimeout);
    
    if (!decoration) {
        qWarning() << "Button created without a valid decoration";
        return;
    }


    if (QCoreApplication::applicationName() == QStringLiteral("kded6")) {
        // See: https://github.com/Zren/material-decoration/issues/22
        // kde-gtk-config has a kded module which renders the buttons to svgs for gtk.
        m_isGtkButton = true;
    }

    // Animation based on SierraBreezeEnhanced
    // https://github.com/kupiqu/SierraBreezeEnhanced/blob/master/breezebutton.cpp#L45
    // The GTK bridge needs animations disabled to render hover states. See Issue #50.
    // https://invent.kde.org/plasma/kde-gtk-config/-/blob/master/kded/kwin_bridge/dummydecorationbridge.cpp#L35
    m_animationEnabled = !m_isGtkButton && decoration->animationsEnabled();
    m_animation->setDuration(decoration->animationsDuration());
    m_animation->setStartValue(0.0);
    m_animation->setEndValue(1.0);
    m_animation->setEasingCurve(QEasingCurve::InOutCubic);
    
    
    connect(m_animation, &QVariantAnimation::valueChanged, this, [this](const QVariant &value) {
        setTransitionValue(value.toReal());
    });
    
   
    if (type == KDecoration3::DecorationButtonType::Maximize) {
        m_hoverTimer = new QTimer(this);
        m_hoverTimer->setSingleShot(true);
        connect(m_hoverTimer, &QTimer::timeout, this, [this, decoration] {
            if (isHovered() && isEnabled() && isVisible() &&
                QApplication::mouseButtons() == Qt::NoButton &&
                decoration->m_internalSettings->tilingPopupHoverEnabled()) {
                decoration->showTilingPopup(geometry(), true);
            }
        });
        connect(this, &Button::hoveredChanged, this, [this, decoration](bool hovered) {
            m_hoverTimer->stop();
            if (hovered && decoration->m_internalSettings->tilingPopupHoverEnabled()) {
                // The base button has already requested its tooltip on this signal.
                decoration->requestHideToolTip();
                if (!isPressed()) m_hoverTimer->start(decoration->m_internalSettings->tilingPopupHoverDelay());
            }
        });
        connect(this, &Button::pressedChanged, this, [this] {
            if (isPressed()) m_hoverTimer->stop();
        });
        connect(decoration, &Decoration::tilingPopupUnavailable, this, [this](const QString &message) {
            if (m_longPressToolTipSuspended) m_longPressWarning = message;
        });
        connect(decoration, &Decoration::tilingPopupVisibilityChanged, this, &Button::setTilingPopupOpen);
        setTilingPopupOpen(decoration->isTilingPopupVisible());
        connect(decoration->window(), &KDecoration3::DecoratedWindow::maximizeableChanged,
                this, [this](bool maximizeable) {
            if (!maximizeable) cancelLongPress();
        });
    }

    if (type == KDecoration3::DecorationButtonType::Minimize ||
        type == KDecoration3::DecorationButtonType::Maximize ||
        type == KDecoration3::DecorationButtonType::Close) {
        m_toolTipTimer = new QTimer(this);
        m_toolTipTimer->setSingleShot(true);
        connect(m_toolTipTimer, &QTimer::timeout, this, &Button::refreshLongPressToolTip);
        connect(this, &Button::hoveredChanged, this, [this](bool hovered) {
            if (hovered && !m_restoringHover) {
                m_longPressToolTipSuspended = false;
                m_longPressWarning.clear();
            }
            m_toolTipText.clear();
            ++m_toolTipGeneration;
            // Another button's leave event can hide the tooltip later in the
            // same dispatch. Refresh after the group's hover events finish.
            if (hovered) m_toolTipTimer->start(0);
            else refreshLongPressToolTip();
        });
        connect(this, &Button::pressedChanged, this, &Button::refreshLongPressToolTip);
        connect(this, &Button::checkedChanged, this, &Button::refreshLongPressToolTip);
        connect(this, &Button::enabledChanged, this, &Button::refreshLongPressToolTip);
        connect(this, &Button::visibilityChanged, this, &Button::refreshLongPressToolTip);
    }

    connect(this, &Button::hoveredChanged, this, &Button::updateAnimationState);
    connect(this, &Button::hoveredChanged, this, [this](bool hovered) {
        if (!hovered && this->type() == KDecoration3::DecorationButtonType::Maximize) {
            m_holdTimer->stop();
        }
    });

    
    connect(this, &Button::transitionValueChanged, this, [this]() {
        UPDATE_GEOM();
    });
    
    connect(this, &Button::opacityChanged, this, [this]() {
        UPDATE_GEOM();
    });
    
    connect(this, &Button::checkedChanged, this, [this]() {
        UPDATE_GEOM();
    }); 
    
    
    connect(this, &Button::pressedChanged, this, [this]() {
        const auto *deco = qobject_cast<Decoration *>(this->decoration());
        if (deco && deco->m_internalSettings->longPressEnabled() &&
            (this->type() == KDecoration3::DecorationButtonType::Close ||
            this->type() == KDecoration3::DecorationButtonType::Maximize ||
            this->type() == KDecoration3::DecorationButtonType::Minimize)) {
            if (isPressed()) {
                m_longPressTriggered = false;
                m_holdTimer->start(deco->m_internalSettings->longPressDuration());
            } else {
                m_holdTimer->stop();
            }
        }
        UPDATE_GEOM();
    }); 
    
    connect(this, &Button::enabledChanged, this, [this]() {
        UPDATE_GEOM();
    }); 
    
    connect(this, &Button::geometryChanged, this, [this, lastSize = size()](const QRectF &rect) mutable {
        const bool sizeChanged = lastSize != rect.size();
        lastSize = rect.size();
        UPDATE_GEOM();
        if (auto *deco = qobject_cast<Decoration *>(this->decoration())) {
            // Layout already handles its own moves; size changes can need another pass.
            if (!deco->m_updatingButtonsGeometry || sizeChanged) {
                deco->updateButtonsGeometryDelayed();
            }
        }
    });
    
    
    
    

    setHeight(decoration->titleBarHeight());

    auto *decoratedClient = decoration->window();

    switch (type) {
    case KDecoration3::DecorationButtonType::Menu:
        AppIconButton::init(this, decoratedClient);
        break;

    case KDecoration3::DecorationButtonType::ApplicationMenu:
        ApplicationMenuButton::init(this, decoratedClient);
        break;

    case KDecoration3::DecorationButtonType::OnAllDesktops:
        OnAllDesktopsButton::init(this, decoratedClient);
        break;

    case KDecoration3::DecorationButtonType::ContextHelp:
        ContextHelpButton::init(this, decoratedClient);
        break;

    case KDecoration3::DecorationButtonType::Shade:
        ShadeButton::init(this, decoratedClient);
        break;

    case KDecoration3::DecorationButtonType::KeepAbove:
        KeepAboveButton::init(this, decoratedClient);
        break;

    case KDecoration3::DecorationButtonType::KeepBelow:
        KeepBelowButton::init(this, decoratedClient);
        break;

    case KDecoration3::DecorationButtonType::Close:
        CloseButton::init(this, decoratedClient);
        break;

    case KDecoration3::DecorationButtonType::Maximize:
        MaximizeButton::init(this, decoratedClient);
        break;

    case KDecoration3::DecorationButtonType::Minimize:
        MinimizeButton::init(this, decoratedClient);
        break;
        
    case KDecoration3::DecorationButtonType::Spacer:
        break;    

#if HAVE_EXCLUDE_FROM_CAPTURE
    case KDecoration3::DecorationButtonType::ExcludeFromCapture:
        ExcludeFromCaptureButton::init(this, decoratedClient);
        break;
#endif

    default:
        break;
    }
}

Button::~Button()
{
}

KDecoration3::DecorationButton* Button::create(KDecoration3::DecorationButtonType type, KDecoration3::Decoration *decoration, QObject *parent)
{
    auto deco = qobject_cast<Decoration*>(decoration);
    if (!deco) {
        return nullptr;
    }

    switch (type) {
    case KDecoration3::DecorationButtonType::Menu:
    // case KDecoration3::DecorationButtonType::ApplicationMenu:
    case KDecoration3::DecorationButtonType::OnAllDesktops:
    case KDecoration3::DecorationButtonType::ContextHelp:
    case KDecoration3::DecorationButtonType::Shade:
    case KDecoration3::DecorationButtonType::KeepAbove:
    case KDecoration3::DecorationButtonType::KeepBelow:
    case KDecoration3::DecorationButtonType::Close:
    case KDecoration3::DecorationButtonType::Maximize:
    case KDecoration3::DecorationButtonType::Minimize:
    case KDecoration3::DecorationButtonType::Spacer:
#if HAVE_EXCLUDE_FROM_CAPTURE
    case KDecoration3::DecorationButtonType::ExcludeFromCapture:
#endif
        return new Button(type, deco, parent);

    default:
        return nullptr;
    }
}

Button::Button(QObject *parent, const QVariantList &args)
    : Button(buttonTypeFromArgs(args), decorationFromArgs(args), parent)
{
    if (args.size() < 2) {
        qWarning() << "Button constructor received too few arguments:" << args;
    }
}

void Button::mousePressEvent(QMouseEvent *event)
{
    // A popup can consume the release ending the previous long press. A new
    // gesture must start clean even if long-press actions were since disabled.
    m_longPressTriggered = false;
    m_longPressWarning.clear();
    ++m_pressGeneration;
    KDecoration3::DecorationButton::mousePressEvent(event);
    // Preserve KWin's separate middle/right-click maximize actions.
    if (type() == KDecoration3::DecorationButtonType::Maximize && event->button() != Qt::LeftButton) {
        m_holdTimer->stop();
    }
}

void Button::mouseReleaseEvent(QMouseEvent *event)
{
    if (m_longPressTriggered) {
        // A recognized long press consumes the click even if its action is
        // still pending or unavailable, consistently for all three buttons.
        QScopedValueRollback<bool> restoringHover(m_restoringHover, true);
        m_longPressTriggered = false;
        forceUnpress();

        // Refresh hover state, simulate a mouse HoverMove.
        const QPointF decoPos = event->position();
        QHoverEvent hoverEvent(QEvent::HoverMove, decoPos, event->globalPosition(), QPointF(-1, -1), event->modifiers());
        QCoreApplication::sendEvent(decoration(), &hoverEvent);

        // Restoring hover can request the base tooltip. Cancel that request
        // without losing an unavailable-action warning shown during the hold.
        decoration()->requestHideToolTip();
        if (!m_longPressWarning.isEmpty()) QToolTip::showText(QCursor::pos(), m_longPressWarning);
        return;
    }
    KDecoration3::DecorationButton::mouseReleaseEvent(event);
}

void Button::paint(QPainter *painter, const QRectF &repaintRegion)
{
    if (m_opacity <= 0) {
        return;
    }

    const auto *deco = qobject_cast<Decoration *>(this->decoration());
       
    if (!deco) {
        return;
    }    
    
    // Breeze GTK displays KDE's exported 50x50 SVGs at 18x18 logical pixels.
    // Align to that final grid instead of the SVG's coordinate grid.
    constexpr qreal gtkSvgCanvasWidth = 50.0;
    constexpr qreal gtkIconDisplayWidth = 18.0;
    const qreal svgPixelRatio = m_isGtkButton && painter->paintEngine()
        && painter->paintEngine()->type() == QPaintEngine::SVG
        ? gtkIconDisplayWidth / gtkSvgCanvasWidth : 0.0;
    PixelSnapper snapper(painter, svgPixelRatio);
    // Empty repaint regions mean a full paint for external button renderers.
    // The GTK SVG renderer can draw icons beyond the button geometry.
    if (!m_isGtkButton && !repaintRegion.isEmpty()) {
        const qreal scale = snapper.localToPhysicalScale();
        const qreal margin = scale > 0 ? qMax(1.0, 1.0 / scale) : 1.0;
        if (!geometry().adjusted(-margin, -margin, margin, margin).intersects(repaintRegion)) {
            return;
        }
    }

    if (!m_isGtkButton && isUnityAmbianceCircleButton(type())) {
        const bool active = deco->window() && deco->window()->isActive();
        if (deco->useBreezeButtons()) {
            paintBreezeButton(painter, geometry(), deco, snapper, type(), active,
                              isVisuallyHovered(), isPressed(), isChecked(), m_opacity);
        } else {
            const bool modernFlat = deco->useFlatButtons();
            paintUnityAmbianceCircleButton(painter, geometry(), deco, snapper, type(), modernFlat, active,
                                           isVisuallyHovered(), isPressed(), isChecked(), m_opacity);
        }
        return;
    }

    painter->save();

    // Opacity
    painter->setOpacity(m_opacity);

    // Background
    const QColor bgColor = backgroundColor();
    painter->setRenderHints(QPainter::Antialiasing, m_isRightmost || m_isLeftmost);
    painter->setPen(Qt::NoPen);
    painter->setBrush(bgColor);
    const QRectF backgroundGeometry = geometry();
    const bool roundTopLeft = m_isLeftmost && deco->leftBorderVisible();
    const bool roundTopRight = m_isRightmost && deco->rightBorderVisible();
    const bool roundedBackground = roundTopLeft || roundTopRight;
    if (bgColor.alpha() > 0 && m_opacity > 0) {
        if (qobject_cast<const AppMenuButton *>(this)) {
            painter->setRenderHint(QPainter::Antialiasing, true);
            const QRectF pillRect = backgroundGeometry.adjusted(1.0, 3.0, -1.0, -3.0);
            painter->drawRoundedRect(pillRect, 3.0, 3.0);
        } else if (roundedBackground) {
            const bool hasFrameBackground = !deco->hasNoBorders() && !deco->window()->isShaded();
            paintRoundedButtonBackground(painter, backgroundGeometry,
                hasFrameBackground ? deco->m_framePath : QPainterPath(),
                deco->m_titleBarPath, deco->borderColor(), deco->titleBarBackgroundColor(), bgColor, m_opacity);
        } else {
            painter->fillRect(backgroundGeometry, bgColor);
        }
    }

    // Foreground.
    painter->setRenderHint(QPainter::Antialiasing, true);
    painter->setBrush(Qt::NoBrush);

    const QRectF contentRect = contentArea();

    // TextButton and AppIconButton are special, so we don't scale the painter
    if (auto textButton = qobject_cast<TextButton*>(this)) {
        textButton->paintIcon(painter, contentRect, snapper);
    } else if (type() == KDecoration3::DecorationButtonType::Menu) {
        AppIconButton::paintIcon(this, painter, contentRect, snapper);
    } else {
        // All further rendering is performed inside a 18x18 square
        const qreal width = contentRect.width();
        const qreal height = contentRect.height();

        //Calculate scale for button icons
        qreal size;
        if (m_isGtkButton) {
            // See: https://github.com/Zren/material-decoration/issues/22
            // kde-gtk-config has a kded5 module which renders the buttons to svgs for gtk.

            // The svgs are 50x50, located at ~/.config/gtk-3.0/assets/
            // They are usually scaled down to just 18x18 when drawn in gtk headerbars.
            // The Gtk theme already has a fairly large amount of padding, as
            // the Breeze theme doesn't currently follow fitt's law. So use different
            // scale so that the icon is not a very tiny 8px.
            size = qMin(width, height) * 1.15; // 115% for GTK
            painter->setRenderHint(QPainter::Antialiasing, false); //do not antialias gtk buttons, gtk will aliases them
        } else {
            size = qMin(width, height) * 0.6; // 60% of the Kwin Deco
        }

        // For a sharper image, we use physical-pixel-aligned positioning and scaling
        const qreal localToPhysicalScale = snapper.localToPhysicalScale();
        const qreal physicalIconSize = (localToPhysicalScale > 0.0) ? qRound(size * localToPhysicalScale) : qRound(size * snapper.dpr());
        const qreal iconLogicalSize = (localToPhysicalScale > 0.0) ? (physicalIconSize / localToPhysicalScale) : (physicalIconSize / snapper.dpr());

        // Translate to a center aligned with physical pixel grid
        const QPointF center = contentRect.center();
        const QPointF centerSnapped = snapper.snap(center);
        painter->translate(centerSnapped);

                
        // Scale by physical-aligned factor
        painter->scale(iconLogicalSize / 18.0, iconLogicalSize / 18.0);
        
        // default pen width, not snapped
        m_penScale = 1.5;
        QPen pen(foregroundColor());
        pen.setCapStyle(Qt::SquareCap);
        pen.setJoinStyle(Qt::MiterJoin);
        pen.setWidthF(PenWidth::Symbol * m_penScale);
        painter->setPen(pen);
        
        PixelSnapper iconSnapper(painter, svgPixelRatio);

        // Icons
        const QRectF iconRect(-9, -9, 18, 18);
        switch (type()) {
        // NOTE: Menu and ApplicationMenu are handled above
        case KDecoration3::DecorationButtonType::OnAllDesktops:
            OnAllDesktopsButton::paintIcon(this, painter, iconRect, iconSnapper);
            break;

        case KDecoration3::DecorationButtonType::ContextHelp:
            ContextHelpButton::paintIcon(this, painter, iconRect, iconSnapper);
            break;

        case KDecoration3::DecorationButtonType::Shade:
            ShadeButton::paintIcon(this, painter, iconRect, iconSnapper);
            break;

        case KDecoration3::DecorationButtonType::KeepAbove:
            KeepAboveButton::paintIcon(this, painter, iconRect, iconSnapper);
            break;

        case KDecoration3::DecorationButtonType::KeepBelow:
            KeepBelowButton::paintIcon(this, painter, iconRect, iconSnapper);
            break;

        case KDecoration3::DecorationButtonType::Close:
            CloseButton::paintIcon(this, painter, iconRect, iconSnapper);
            break;

        case KDecoration3::DecorationButtonType::Maximize:
            MaximizeButton::paintIcon(this, painter, iconRect, iconSnapper);
            break;

        case KDecoration3::DecorationButtonType::Minimize:
            MinimizeButton::paintIcon(this, painter, iconRect, iconSnapper);
            break;
        case KDecoration3::DecorationButtonType::Spacer:  
            break;            

#if HAVE_EXCLUDE_FROM_CAPTURE
        case KDecoration3::DecorationButtonType::ExcludeFromCapture:
            ExcludeFromCaptureButton::paintIcon(this, painter, iconRect, iconSnapper);
            break;
#endif

        default:
            paintIcon(painter, iconRect, iconSnapper);
            break;
        }
    }

    painter->restore();
}

void Button::paintIcon(QPainter *painter, const QRectF &iconRect, const PixelSnapper &snapper)
{
    Q_UNUSED(painter)
    Q_UNUSED(iconRect)
    Q_UNUSED(snapper)
}

void Button::updateSize(qreal contentWidth, qreal contentHeight)
{
    const QSizeF size(
        m_padding.left() + contentWidth + m_padding.right(),
        m_padding.top() + contentHeight + m_padding.bottom()
    );
    setGeometry(QRectF(geometry().topLeft(), size));
}

void Button::setHeight(qreal buttonHeight)
{
    if (isUnityAmbianceCircleButton(type())) {
        const auto *deco = qobject_cast<Decoration *>(this->decoration());
        const qreal diam = deco ? deco->circleButtonDiameter() : 18.0;
        const qreal slotWidth = std::round(diam + qMax(6.0, diam * 0.36));
        updateSize(slotWidth, buttonHeight);
        return;
    }
    updateSize(buttonHeight * 1.1, buttonHeight);
}

void Button::setPenWidth(QPainter *painter, qreal scale, const PixelSnapper &snapper, bool snapped)
{
    QPen pen = painter->pen();
    const qreal nominalLocalWidth = PenWidth::Symbol * scale;

    if (snapped) {
        pen.setWidthF(snapper.snappedPenWidth(nominalLocalWidth));
    } else {
        pen.setWidthF(nominalLocalWidth);
    }

    painter->setPen(pen);
}

qreal Button::penScale() const
{
    return m_penScale;
}    
    
QColor Button::backgroundColor() const
{
    const auto *deco = qobject_cast<Decoration *>(this->decoration());
    if (!deco) {
        return {};
    }

    if (m_isGtkButton) {
        // Breeze GTK has huge margins around the button. It looks better
        // when we just change the fgColor on hover instead of the bgColor.
        return Qt::transparent;
    }

    const QColor titleBarBg = deco->titleBarBackgroundColor();
    const QColor titleBarFg = deco->titleBarForegroundColor();

    //--- CloseButton
    if (type() == KDecoration3::DecorationButtonType::Close) {
        auto *decoratedClient = deco->window();
        QColor hoveredColor = decoratedClient->color(
            KDecoration3::ColorGroup::Warning,
            KDecoration3::ColorRole::Foreground
        );
        QColor normalColor = hoveredColor;
        normalColor.setAlphaF(0);

        if (isPressed()) {
            if (qFuzzyCompare(m_transitionValue, 0.0)) return normalColor;
            const QColor pressedColor = decoratedClient->color(
                KDecoration3::ColorGroup::Warning,
                KDecoration3::ColorRole::Foreground
            ).lighter();
            if (qFuzzyCompare(m_transitionValue, 1.0)) return pressedColor;
            return KColorUtils::mix(normalColor, pressedColor, m_transitionValue);
        }

        if (isVisuallyHovered()) {
            if (qFuzzyCompare(m_transitionValue, 0.0)) return normalColor;
            if (!decoratedClient->isActive()) {  
                hoveredColor = KColorUtils::mix(titleBarBg, hoveredColor,0.7);
            }    
            if (qFuzzyCompare(m_transitionValue, 1.0)) return hoveredColor;
            return KColorUtils::mix(normalColor, hoveredColor, m_transitionValue); 
        }
    }

#if HAVE_EXCLUDE_FROM_CAPTURE
    //--- ExcludeFromCapture
    if (type() == KDecoration3::DecorationButtonType::ExcludeFromCapture && isChecked()) {
        auto *decoratedClient = deco->window();
        return decoratedClient->color(
            KDecoration3::ColorGroup::Warning,
            KDecoration3::ColorRole::Foreground
        );
    }
#endif

    //--- Checked
    if (isChecked() && type() != KDecoration3::DecorationButtonType::Maximize) {
        const QColor normalColor = titleBarFg;

        if (isPressed()) {
            const QColor pressedColor = KColorUtils::mix(
                titleBarBg,
                titleBarFg,
                0.7);
            return KColorUtils::mix(normalColor, pressedColor, m_transitionValue);
        }
        if (isVisuallyHovered()) {
            const QColor hoveredColor = KColorUtils::mix(
                titleBarBg,
                titleBarFg,
                0.8);
            return KColorUtils::mix(normalColor, hoveredColor, m_transitionValue);
        }
        return normalColor;
    }

    //--- Normal
    const QColor hoveredColor = KColorUtils::mix(
        titleBarBg,
        titleBarFg,
        0.2);
    QColor normalColor = QColor(hoveredColor);
    normalColor.setAlphaF(0);

    if (isPressed()) {
        if (qFuzzyCompare(m_transitionValue, 0.0)) return normalColor;
        const QColor pressedColor = KColorUtils::mix(
            titleBarBg,
            titleBarFg,
            0.3);
        if (qFuzzyCompare(m_transitionValue, 1.0)) return pressedColor;
        return KColorUtils::mix(normalColor, pressedColor, m_transitionValue);
    }
    if (isVisuallyHovered()) {
        if (qFuzzyCompare(m_transitionValue, 0.0)) return normalColor;
        if (qFuzzyCompare(m_transitionValue, 1.0)) return hoveredColor;
        return KColorUtils::mix(normalColor, hoveredColor, m_transitionValue);
    }
    return normalColor;
}

QColor Button::foregroundColor() const
{
    const auto *deco = qobject_cast<Decoration *>(this->decoration());
    if (!deco) {
        return {};
    }

    const QColor titleBarBg = deco->titleBarBackgroundColor();
    const QColor titleBarOpaqueBg = deco->titleBarOpaqueBackgroundColor();
    const QColor titleBarFg = deco->titleBarForegroundColor();
    const bool isBgDark = qGray(titleBarBg.rgb()) < 128;

    //--- Checked
    if (isChecked() && type() != KDecoration3::DecorationButtonType::Maximize) {
#if HAVE_EXCLUDE_FROM_CAPTURE
        if (type() == KDecoration3::DecorationButtonType::ExcludeFromCapture) {
            return isBgDark ? titleBarFg : titleBarOpaqueBg;
        }
#endif

        const QColor activeColor = KColorUtils::mix(
            titleBarOpaqueBg,
            titleBarFg,
            0.2);

        if (isPressed() || isVisuallyHovered()) {
            if (qFuzzyCompare(m_transitionValue, 0.0)) return activeColor;
            if (qFuzzyCompare(m_transitionValue, 1.0)) return titleBarOpaqueBg;
            return KColorUtils::mix(
                activeColor,
                titleBarOpaqueBg,
                m_transitionValue);
        }
        return activeColor;
    }

    //--- Normal
    const QColor normalColor = KColorUtils::mix(
        titleBarBg,
        titleBarFg,
        0.8);

    if (isPressed() || isVisuallyHovered()) {
        if (qFuzzyCompare(m_transitionValue, 0.0)) return normalColor;
        // Breeze GTK has huge margins around the button. It looks better
        // when we just change the fgColor on hover instead of the bgColor.
        QColor hoveredColor;
        auto *decoratedClient = deco->window();
        if (m_isGtkButton && type() == KDecoration3::DecorationButtonType::Close) {
            hoveredColor = decoratedClient->color(
                KDecoration3::ColorGroup::Warning,
                KDecoration3::ColorRole::Foreground
            );
        } else if (m_isGtkButton && (type() == KDecoration3::DecorationButtonType::Maximize || type() == KDecoration3::DecorationButtonType::Minimize)) {
            if (isBgDark) { // Dark Bg
                hoveredColor = KColorUtils::mix(titleBarFg, Qt::black, 0.5); 
            } else { // Light Bg
                hoveredColor = KColorUtils::mix(titleBarFg, Qt::white, 0.6); 
            }
        } else {
            if (type() == KDecoration3::DecorationButtonType::Close && !(decoratedClient->isActive() && isBgDark)) {
                hoveredColor = titleBarBg;
            } else {
                hoveredColor = titleBarFg;
            }
        }

        if (qFuzzyCompare(m_transitionValue, 1.0)) return hoveredColor;
        return KColorUtils::mix(
            normalColor,
            hoveredColor,
            m_transitionValue);
    }

    return normalColor;
}


QRectF Button::contentArea() const
{
    return geometry().adjusted(
        m_padding.left(),
        m_padding.top(),
        -m_padding.right(),
        -m_padding.bottom()
    );
}

bool Button::animationEnabled() const
{
    return m_animationEnabled;
}

void Button::setAnimationEnabled(bool value)
{
    if (m_animationEnabled != value) {
        m_animationEnabled = value;
        Q_EMIT animationEnabledChanged();
    }
}

int Button::animationDuration() const
{
    return m_animation->duration();
}

void Button::setAnimationDuration(int value)
{
    if (m_animation->duration() != value) {
        m_animation->setDuration(value);
        Q_EMIT animationDurationChanged();
    }
}

qreal Button::opacity() const
{
    return m_opacity;
}

void Button::setOpacity(qreal value)
{
    if (m_opacity != value) {
        m_opacity = value;
        Q_EMIT opacityChanged();
    }
}

qreal Button::transitionValue() const
{
    return m_transitionValue;
}

void Button::setTransitionValue(qreal value)
{
    if (m_transitionValue != value) {
        m_transitionValue = value;
        Q_EMIT transitionValueChanged(value);
    }
}

QMarginsF &Button::padding()
{
    return m_padding;
}

void Button::setHorzPadding(qreal value)
{
    padding().setLeft(value);
    padding().setRight(value);
}

void Button::setIsLeftmost(bool isLeftmost)
{
    m_isLeftmost = isLeftmost;
}

void Button::setIsRightmost(bool isRightmost)
{
    m_isRightmost = isRightmost;
}

bool Button::isVisuallyHovered() const
{
    return isHovered() || m_tilingPopupOpen;
}

void Button::setTilingPopupOpen(bool open)
{
    if (m_tilingPopupOpen == open) return;
    m_tilingPopupOpen = open;
    refreshLongPressToolTip();
    updateAnimationState(isHovered());
    UPDATE_GEOM();
}

void Button::updateAnimationState(bool hovered)
{
    if (m_tilingPopupOpen) {
        // Popup grabs generate hover changes even while the logical hover is
        // pinned. Restarting a completed Forward animation resets it to zero.
        m_animation->stop();
        setTransitionValue(1);
        UPDATE_GEOM();
        return;
    }
    if (m_animationEnabled) {
        if (type() == KDecoration3::DecorationButtonType::Maximize
            && ((hovered && qFuzzyCompare(m_transitionValue, 1.0)) || (!hovered && qFuzzyIsNull(m_transitionValue)))) {
            m_animation->stop();
            return;
        }
        const QAbstractAnimation::Direction dir = hovered ? QAbstractAnimation::Forward : QAbstractAnimation::Backward;
        if (m_animation->state() == QAbstractAnimation::Running && m_animation->direction() != dir) {
            m_animation->stop();
        }
        m_animation->setDirection(dir);
        if (m_animation->state() != QAbstractAnimation::Running) {
            m_animation->start();
        }
        UPDATE_GEOM();
    } else {
        setTransitionValue(1);
    }
}

void Button::cancelLongPress()
{
    m_holdTimer->stop();
    if (m_hoverTimer) m_hoverTimer->stop();
    // A script availability check may already be pending when movement starts.
    ++m_pressGeneration;
    m_longPressTriggered = false;
    m_longPressWarning.clear();
}

void Button::forceUnpress()
{
    // HACK: There is no public API to set the pressed state of a
    // KDecoration3::DecorationButton. This works around the issue by toggling
    // the enabled state, which has the side effect of resetting the
    // button's internal pressed state.
    const bool wasEnabled = isEnabled();
    setEnabled(!wasEnabled);
    setEnabled(wasEnabled);
}

QString Button::normalToolTip() const
{
    switch (type()) {
    case KDecoration3::DecorationButtonType::Minimize: return i18nd("kdecoration", "Minimize");
    case KDecoration3::DecorationButtonType::Maximize:
        return isChecked() ? i18nd("kdecoration", "Restore") : i18nd("kdecoration", "Maximize");
    case KDecoration3::DecorationButtonType::Close: return i18nd("kdecoration", "Close");
    default: return {};
    }
}

void Button::refreshLongPressToolTip()
{
    if (!m_toolTipTimer) return;
    m_toolTipTimer->stop();
    const auto generation = ++m_toolTipGeneration;
    auto *deco = qobject_cast<Decoration *>(decoration());
    if (!deco || m_isGtkButton || !isHovered() || isPressed() || !isVisible() || !isEnabled() || m_tilingPopupOpen || m_longPressToolTipSuspended) {
        m_toolTipText.clear();
        return;
    }
    if (type() == KDecoration3::DecorationButtonType::Maximize && deco->m_internalSettings->tilingPopupHoverEnabled()) {
        deco->requestHideToolTip();
        m_toolTipText.clear();
        return;
    }
    if (m_toolTipText.isEmpty()) {
        m_toolTipText = normalToolTip();
        deco->requestShowToolTip(m_toolTipText);
    }
    const auto update = [this, generation](bool available) {
        if (generation != m_toolTipGeneration || !isHovered() || isPressed() || !isVisible() || !isEnabled() || m_tilingPopupOpen || m_longPressToolTipSuspended) return;
        auto *deco = qobject_cast<Decoration *>(decoration());
        if (!deco) return;
        if (type() == KDecoration3::DecorationButtonType::Maximize && deco->m_internalSettings->tilingPopupHoverEnabled()) {
            deco->requestHideToolTip();
            m_toolTipText.clear();
            return;
        }
        QString text = normalToolTip();
        if (available && deco->m_internalSettings->longPressEnabled()) {
            switch (type()) {
            case KDecoration3::DecorationButtonType::Minimize:
                text += QLatin1Char('\n') + i18nd("unityambiancedecoration", "Press and hold to minimize other windows");
                break;
            case KDecoration3::DecorationButtonType::Maximize:
                text += QLatin1Char('\n') + i18nd("unityambiancedecoration", "Press and hold to show snapping zones");
                break;
            case KDecoration3::DecorationButtonType::Close:
                text += QLatin1Char('\n') + i18nd("unityambiancedecoration", "Press and hold to minimize to the notification area");
                break;
            default: break;
            }
        }
        if (text != m_toolTipText) {
            m_toolTipText = text;
            deco->requestShowToolTip(text);
        }
        // Refresh only while hovered, without restarting an unchanged tooltip.
        m_toolTipTimer->start(2000);
    };
    if (!deco->m_internalSettings->longPressEnabled()) {
        update(false);
    } else if (type() == KDecoration3::DecorationButtonType::Minimize) {
        checkLongPressAction(this, QStringLiteral("minimizeAllOthersActiveScreen"), QStringLiteral("minimizeall"), update);
    } else if (type() == KDecoration3::DecorationButtonType::Close) {
        checkLongPressAction(this, QStringLiteral("Minimize to tray"), QStringLiteral("com.github.luisbocanegra.minimize2tray"), update);
    } else {
        update(tilingScriptAvailable() && canTileWindow(deco));
    }
}

void Button::handleHoldTimeout()
{
    if (type() == KDecoration3::DecorationButtonType::Maximize && (!isPressed() || !isHovered())) return;
    m_longPressTriggered = true;
    m_longPressToolTipSuspended = true;
    refreshLongPressToolTip();
    switch (type()) {
    case KDecoration3::DecorationButtonType::Close:
        onCloseHold();
        break;
    case KDecoration3::DecorationButtonType::Maximize:
        onMaximizeHold();
        break;
    case KDecoration3::DecorationButtonType::Minimize:
        onMinimizeHold();
        break;
    default:
        break;
    }
}

void Button::invokeLongPressAction(const QString &shortcut, const QString &script, const QString &unavailableMessage)
{
    const auto generation = m_pressGeneration;
    checkLongPressAction(this, shortcut, script, [this, shortcut, unavailableMessage, generation](bool available) {
        if (generation != m_pressGeneration) return;
        if (!available) {
            m_longPressWarning = unavailableMessage;
            QToolTip::showText(QCursor::pos(), unavailableMessage);
            return;
        }
        // These shortcuts act on the active window. Do not affect another
        // window if focus changed while the asynchronous check was pending.
        auto *deco = qobject_cast<Decoration *>(decoration());
        if (!deco || !deco->window() || !deco->window()->isActive()) return;
        auto message = QDBusMessage::createMethodCall(QStringLiteral("org.kde.kglobalaccel"), QStringLiteral("/component/kwin"),
                                                    QStringLiteral("org.kde.kglobalaccel.Component"), QStringLiteral("invokeShortcut"));
        message << shortcut;
        auto *watcher = new QDBusPendingCallWatcher(QDBusConnection::sessionBus().asyncCall(message, 1500), this);
        connect(watcher, &QDBusPendingCallWatcher::finished, this, [this, generation, unavailableMessage](QDBusPendingCallWatcher *call) {
            if (generation == m_pressGeneration && call->reply().type() == QDBusMessage::ErrorMessage) {
                m_longPressWarning = unavailableMessage;
                QToolTip::showText(QCursor::pos(), unavailableMessage);
            }
            call->deleteLater();
        });
    });
}

void Button::onCloseHold()
{
    invokeLongPressAction(QStringLiteral("Minimize to tray"), QStringLiteral("com.github.luisbocanegra.minimize2tray"),
                         i18nd("unityambiancedecoration", "Install kwin-minimize2tray and enable Minimize to Tray in System Settings > Window Management > KWin Scripts."));
}

void Button::onMinimizeHold()
{
    invokeLongPressAction(QStringLiteral("minimizeAllOthersActiveScreen"), {},
                         i18nd("unityambiancedecoration", "The action to minimize all other windows is unavailable. It requires Plasma 6.6 or later."));
}

void Button::onMaximizeHold()
{
    auto *deco = qobject_cast<Decoration *>(decoration());
    if (!deco || !deco->showTilingPopup(geometry())) {
        // Preserve the normal click if this host cannot perform native tiling.
        m_longPressTriggered = false;
        m_longPressToolTipSuspended = false;
    } else {
        // The popup takes the mouse grab, so the release may never reach us.
        forceUnpress();
    }
}

} // namespace Material
