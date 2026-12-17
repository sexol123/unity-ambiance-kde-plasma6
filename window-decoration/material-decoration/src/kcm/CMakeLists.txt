include(KDEInstallDirs)

add_definitions(-DTRANSLATION_DOMAIN="unityambiancedecoration")

find_package(Qt${QT_MAJOR_VERSION} REQUIRED COMPONENTS
    Core
    Gui
    Widgets
    UiTools
    DBus
)

find_package(KF6 REQUIRED COMPONENTS
    Config
    ConfigWidgets
    CoreAddons
    I18n
    KCMUtils
    Service
)

set(KCM_SRCS
    kcm.cpp
    DetectDialog.cc
    ExceptionDialog.cc
    ExceptionModel.cc
    ExceptionListWidget.cc
)

ki18n_wrap_ui(KCM_SRCS
    config.ui
)

add_library(unityambiancedecoration_kcm MODULE ${KCM_SRCS})

target_link_libraries(unityambiancedecoration_kcm
    PUBLIC
        unityambiancedecoration_core
        Qt::Core
        Qt::Gui
        Qt::Widgets
        Qt::UiTools
        Qt::DBus
        KF6::ConfigCore
        KF6::ConfigGui
        KF6::ConfigWidgets
        KF6::CoreAddons
        KF6::I18n
        KF6::KCMUtils
        KF6::WindowSystem
)

target_include_directories(unityambiancedecoration_kcm
    PUBLIC
        ${CMAKE_CURRENT_SOURCE_DIR}
)

install(TARGETS unityambiancedecoration_kcm DESTINATION ${KDE_INSTALL_PLUGINDIR}/org.kde.kdecoration3.kcm/)
install(FILES unityambiancedecoration_kcm.json DESTINATION ${KDE_INSTALL_METAINFODIR})
kcmutils_generate_desktop_file(unityambiancedecoration_kcm)
