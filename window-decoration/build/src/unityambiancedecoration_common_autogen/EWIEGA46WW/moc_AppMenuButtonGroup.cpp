/****************************************************************************
** Meta object code from reading C++ file 'AppMenuButtonGroup.h'
**
** Created by: The Qt Meta Object Compiler version 69 (Qt 6.10.2)
**
** WARNING! All changes made in this file will be lost!
*****************************************************************************/

#include "../../../../material-decoration/src/AppMenuButtonGroup.h"
#include <QtGui/qtextcursor.h>
#include <QtCore/qmetatype.h>

#include <QtCore/qtmochelpers.h>

#include <memory>


#include <QtCore/qxptype_traits.h>
#if !defined(Q_MOC_OUTPUT_REVISION)
#error "The header file 'AppMenuButtonGroup.h' doesn't include <QObject>."
#elif Q_MOC_OUTPUT_REVISION != 69
#error "This file was generated using the moc from 6.10.2. It"
#error "cannot be used with the include files from this version of Qt."
#error "(The moc has changed too much.)"
#endif

#ifndef Q_CONSTINIT
#define Q_CONSTINIT
#endif

QT_WARNING_PUSH
QT_WARNING_DISABLE_DEPRECATED
QT_WARNING_DISABLE_GCC("-Wuseless-cast")
namespace {
struct qt_meta_tag_ZN8Material18AppMenuButtonGroupE_t {};
} // unnamed namespace

template <> constexpr inline auto Material::AppMenuButtonGroup::qt_create_metaobjectdata<qt_meta_tag_ZN8Material18AppMenuButtonGroupE_t>()
{
    namespace QMC = QtMocConstants;
    QtMocHelpers::StringRefStorage qt_stringData {
        "Material::AppMenuButtonGroup",
        "menuUpdated",
        "",
        "requestActivateOverflow",
        "currentIndexChanged",
        "overflowingChanged",
        "hoveredChanged",
        "showingChanged",
        "alwaysShowChanged",
        "animationEnabledChanged",
        "animationDurationChanged",
        "opacityChanged",
        "currentIndex",
        "overflowing",
        "hovered",
        "showing",
        "alwaysShow",
        "animationEnabled",
        "animationDuration",
        "opacity"
    };

    QtMocHelpers::UintData qt_methods {
        // Signal 'menuUpdated'
        QtMocHelpers::SignalData<void()>(1, 2, QMC::AccessPublic, QMetaType::Void),
        // Signal 'requestActivateOverflow'
        QtMocHelpers::SignalData<void()>(3, 2, QMC::AccessPublic, QMetaType::Void),
        // Signal 'currentIndexChanged'
        QtMocHelpers::SignalData<void()>(4, 2, QMC::AccessPublic, QMetaType::Void),
        // Signal 'overflowingChanged'
        QtMocHelpers::SignalData<void()>(5, 2, QMC::AccessPublic, QMetaType::Void),
        // Signal 'hoveredChanged'
        QtMocHelpers::SignalData<void(bool)>(6, 2, QMC::AccessPublic, QMetaType::Void, {{
            { QMetaType::Bool, 2 },
        }}),
        // Signal 'showingChanged'
        QtMocHelpers::SignalData<void(bool)>(7, 2, QMC::AccessPublic, QMetaType::Void, {{
            { QMetaType::Bool, 2 },
        }}),
        // Signal 'alwaysShowChanged'
        QtMocHelpers::SignalData<void(bool)>(8, 2, QMC::AccessPublic, QMetaType::Void, {{
            { QMetaType::Bool, 2 },
        }}),
        // Signal 'animationEnabledChanged'
        QtMocHelpers::SignalData<void(bool)>(9, 2, QMC::AccessPublic, QMetaType::Void, {{
            { QMetaType::Bool, 2 },
        }}),
        // Signal 'animationDurationChanged'
        QtMocHelpers::SignalData<void(int)>(10, 2, QMC::AccessPublic, QMetaType::Void, {{
            { QMetaType::Int, 2 },
        }}),
        // Signal 'opacityChanged'
        QtMocHelpers::SignalData<void(qreal)>(11, 2, QMC::AccessPublic, QMetaType::Void, {{
            { QMetaType::QReal, 2 },
        }}),
    };
    QtMocHelpers::UintData qt_properties {
        // property 'currentIndex'
        QtMocHelpers::PropertyData<int>(12, QMetaType::Int, QMC::DefaultPropertyFlags | QMC::Writable | QMC::StdCppSet, 2),
        // property 'overflowing'
        QtMocHelpers::PropertyData<int>(13, QMetaType::Int, QMC::DefaultPropertyFlags | QMC::Writable | QMC::StdCppSet, 3),
        // property 'hovered'
        QtMocHelpers::PropertyData<bool>(14, QMetaType::Bool, QMC::DefaultPropertyFlags | QMC::Writable | QMC::StdCppSet, 4),
        // property 'showing'
        QtMocHelpers::PropertyData<bool>(15, QMetaType::Bool, QMC::DefaultPropertyFlags | QMC::Writable | QMC::StdCppSet, 5),
        // property 'alwaysShow'
        QtMocHelpers::PropertyData<bool>(16, QMetaType::Bool, QMC::DefaultPropertyFlags | QMC::Writable | QMC::StdCppSet, 6),
        // property 'animationEnabled'
        QtMocHelpers::PropertyData<bool>(17, QMetaType::Bool, QMC::DefaultPropertyFlags | QMC::Writable | QMC::StdCppSet, 7),
        // property 'animationDuration'
        QtMocHelpers::PropertyData<int>(18, QMetaType::Int, QMC::DefaultPropertyFlags | QMC::Writable | QMC::StdCppSet, 8),
        // property 'opacity'
        QtMocHelpers::PropertyData<qreal>(19, QMetaType::QReal, QMC::DefaultPropertyFlags | QMC::Writable | QMC::StdCppSet, 9),
    };
    QtMocHelpers::UintData qt_enums {
    };
    return QtMocHelpers::metaObjectData<AppMenuButtonGroup, qt_meta_tag_ZN8Material18AppMenuButtonGroupE_t>(QMC::MetaObjectFlag{}, qt_stringData,
            qt_methods, qt_properties, qt_enums);
}
Q_CONSTINIT const QMetaObject Material::AppMenuButtonGroup::staticMetaObject = { {
    QMetaObject::SuperData::link<KDecoration3::DecorationButtonGroup::staticMetaObject>(),
    qt_staticMetaObjectStaticContent<qt_meta_tag_ZN8Material18AppMenuButtonGroupE_t>.stringdata,
    qt_staticMetaObjectStaticContent<qt_meta_tag_ZN8Material18AppMenuButtonGroupE_t>.data,
    qt_static_metacall,
    nullptr,
    qt_staticMetaObjectRelocatingContent<qt_meta_tag_ZN8Material18AppMenuButtonGroupE_t>.metaTypes,
    nullptr
} };

void Material::AppMenuButtonGroup::qt_static_metacall(QObject *_o, QMetaObject::Call _c, int _id, void **_a)
{
    auto *_t = static_cast<AppMenuButtonGroup *>(_o);
    if (_c == QMetaObject::InvokeMetaMethod) {
        switch (_id) {
        case 0: _t->menuUpdated(); break;
        case 1: _t->requestActivateOverflow(); break;
        case 2: _t->currentIndexChanged(); break;
        case 3: _t->overflowingChanged(); break;
        case 4: _t->hoveredChanged((*reinterpret_cast<std::add_pointer_t<bool>>(_a[1]))); break;
        case 5: _t->showingChanged((*reinterpret_cast<std::add_pointer_t<bool>>(_a[1]))); break;
        case 6: _t->alwaysShowChanged((*reinterpret_cast<std::add_pointer_t<bool>>(_a[1]))); break;
        case 7: _t->animationEnabledChanged((*reinterpret_cast<std::add_pointer_t<bool>>(_a[1]))); break;
        case 8: _t->animationDurationChanged((*reinterpret_cast<std::add_pointer_t<int>>(_a[1]))); break;
        case 9: _t->opacityChanged((*reinterpret_cast<std::add_pointer_t<qreal>>(_a[1]))); break;
        default: ;
        }
    }
    if (_c == QMetaObject::IndexOfMethod) {
        if (QtMocHelpers::indexOfMethod<void (AppMenuButtonGroup::*)()>(_a, &AppMenuButtonGroup::menuUpdated, 0))
            return;
        if (QtMocHelpers::indexOfMethod<void (AppMenuButtonGroup::*)()>(_a, &AppMenuButtonGroup::requestActivateOverflow, 1))
            return;
        if (QtMocHelpers::indexOfMethod<void (AppMenuButtonGroup::*)()>(_a, &AppMenuButtonGroup::currentIndexChanged, 2))
            return;
        if (QtMocHelpers::indexOfMethod<void (AppMenuButtonGroup::*)()>(_a, &AppMenuButtonGroup::overflowingChanged, 3))
            return;
        if (QtMocHelpers::indexOfMethod<void (AppMenuButtonGroup::*)(bool )>(_a, &AppMenuButtonGroup::hoveredChanged, 4))
            return;
        if (QtMocHelpers::indexOfMethod<void (AppMenuButtonGroup::*)(bool )>(_a, &AppMenuButtonGroup::showingChanged, 5))
            return;
        if (QtMocHelpers::indexOfMethod<void (AppMenuButtonGroup::*)(bool )>(_a, &AppMenuButtonGroup::alwaysShowChanged, 6))
            return;
        if (QtMocHelpers::indexOfMethod<void (AppMenuButtonGroup::*)(bool )>(_a, &AppMenuButtonGroup::animationEnabledChanged, 7))
            return;
        if (QtMocHelpers::indexOfMethod<void (AppMenuButtonGroup::*)(int )>(_a, &AppMenuButtonGroup::animationDurationChanged, 8))
            return;
        if (QtMocHelpers::indexOfMethod<void (AppMenuButtonGroup::*)(qreal )>(_a, &AppMenuButtonGroup::opacityChanged, 9))
            return;
    }
    if (_c == QMetaObject::ReadProperty) {
        void *_v = _a[0];
        switch (_id) {
        case 0: *reinterpret_cast<int*>(_v) = _t->currentIndex(); break;
        case 1: *reinterpret_cast<int*>(_v) = _t->overflowing(); break;
        case 2: *reinterpret_cast<bool*>(_v) = _t->hovered(); break;
        case 3: *reinterpret_cast<bool*>(_v) = _t->showing(); break;
        case 4: *reinterpret_cast<bool*>(_v) = _t->alwaysShow(); break;
        case 5: *reinterpret_cast<bool*>(_v) = _t->animationEnabled(); break;
        case 6: *reinterpret_cast<int*>(_v) = _t->animationDuration(); break;
        case 7: *reinterpret_cast<qreal*>(_v) = _t->opacity(); break;
        default: break;
        }
    }
    if (_c == QMetaObject::WriteProperty) {
        void *_v = _a[0];
        switch (_id) {
        case 0: _t->setCurrentIndex(*reinterpret_cast<int*>(_v)); break;
        case 1: _t->setOverflowing(*reinterpret_cast<int*>(_v)); break;
        case 2: _t->setHovered(*reinterpret_cast<bool*>(_v)); break;
        case 3: _t->setShowing(*reinterpret_cast<bool*>(_v)); break;
        case 4: _t->setAlwaysShow(*reinterpret_cast<bool*>(_v)); break;
        case 5: _t->setAnimationEnabled(*reinterpret_cast<bool*>(_v)); break;
        case 6: _t->setAnimationDuration(*reinterpret_cast<int*>(_v)); break;
        case 7: _t->setOpacity(*reinterpret_cast<qreal*>(_v)); break;
        default: break;
        }
    }
}

const QMetaObject *Material::AppMenuButtonGroup::metaObject() const
{
    return QObject::d_ptr->metaObject ? QObject::d_ptr->dynamicMetaObject() : &staticMetaObject;
}

void *Material::AppMenuButtonGroup::qt_metacast(const char *_clname)
{
    if (!_clname) return nullptr;
    if (!strcmp(_clname, qt_staticMetaObjectStaticContent<qt_meta_tag_ZN8Material18AppMenuButtonGroupE_t>.strings))
        return static_cast<void*>(this);
    return KDecoration3::DecorationButtonGroup::qt_metacast(_clname);
}

int Material::AppMenuButtonGroup::qt_metacall(QMetaObject::Call _c, int _id, void **_a)
{
    _id = KDecoration3::DecorationButtonGroup::qt_metacall(_c, _id, _a);
    if (_id < 0)
        return _id;
    if (_c == QMetaObject::InvokeMetaMethod) {
        if (_id < 10)
            qt_static_metacall(this, _c, _id, _a);
        _id -= 10;
    }
    if (_c == QMetaObject::RegisterMethodArgumentMetaType) {
        if (_id < 10)
            *reinterpret_cast<QMetaType *>(_a[0]) = QMetaType();
        _id -= 10;
    }
    if (_c == QMetaObject::ReadProperty || _c == QMetaObject::WriteProperty
            || _c == QMetaObject::ResetProperty || _c == QMetaObject::BindableProperty
            || _c == QMetaObject::RegisterPropertyMetaType) {
        qt_static_metacall(this, _c, _id, _a);
        _id -= 8;
    }
    return _id;
}

// SIGNAL 0
void Material::AppMenuButtonGroup::menuUpdated()
{
    QMetaObject::activate(this, &staticMetaObject, 0, nullptr);
}

// SIGNAL 1
void Material::AppMenuButtonGroup::requestActivateOverflow()
{
    QMetaObject::activate(this, &staticMetaObject, 1, nullptr);
}

// SIGNAL 2
void Material::AppMenuButtonGroup::currentIndexChanged()
{
    QMetaObject::activate(this, &staticMetaObject, 2, nullptr);
}

// SIGNAL 3
void Material::AppMenuButtonGroup::overflowingChanged()
{
    QMetaObject::activate(this, &staticMetaObject, 3, nullptr);
}

// SIGNAL 4
void Material::AppMenuButtonGroup::hoveredChanged(bool _t1)
{
    QMetaObject::activate<void>(this, &staticMetaObject, 4, nullptr, _t1);
}

// SIGNAL 5
void Material::AppMenuButtonGroup::showingChanged(bool _t1)
{
    QMetaObject::activate<void>(this, &staticMetaObject, 5, nullptr, _t1);
}

// SIGNAL 6
void Material::AppMenuButtonGroup::alwaysShowChanged(bool _t1)
{
    QMetaObject::activate<void>(this, &staticMetaObject, 6, nullptr, _t1);
}

// SIGNAL 7
void Material::AppMenuButtonGroup::animationEnabledChanged(bool _t1)
{
    QMetaObject::activate<void>(this, &staticMetaObject, 7, nullptr, _t1);
}

// SIGNAL 8
void Material::AppMenuButtonGroup::animationDurationChanged(int _t1)
{
    QMetaObject::activate<void>(this, &staticMetaObject, 8, nullptr, _t1);
}

// SIGNAL 9
void Material::AppMenuButtonGroup::opacityChanged(qreal _t1)
{
    QMetaObject::activate<void>(this, &staticMetaObject, 9, nullptr, _t1);
}
QT_WARNING_POP
