find_package (KDecoration3 REQUIRED)

if (KDecoration3_VERSION VERSION_GREATER_EQUAL "6.6.0")
    set(HAVE_EXCLUDE_FROM_CAPTURE ON)
else()
    set(HAVE_EXCLUDE_FROM_CAPTURE OFF)
endif()

if (KDecoration3_VERSION VERSION_GREATER_EQUAL "6.8.0")
    set(HAVE_KDEC_STYLES ON)
else()
    set(HAVE_KDEC_STYLES OFF)
endif()

find_package (Qt6 REQUIRED COMPONENTS
    Core
    Gui
    QmlIntegration
    # GuiTools
)

find_package (KF6 REQUIRED COMPONENTS
    Config
    ConfigWidgets
    CoreAddons
    GuiAddons
    I18n
    IconThemes
    WindowSystem
    WidgetsAddons
    #KCMUtils
)

if(FORCE_X11)
    set(HAVE_WAYLAND OFF)
    find_package(X11 REQUIRED)
    find_package(XCB MODULE REQUIRED COMPONENTS XCB)
    set(HAVE_X11 ON)
    set(X11_LIBRARIES XCB::XCB)
    message(STATUS "Forcing X11 support, disabling Wayland")
else()
    set(HAVE_WAYLAND ON)
    find_package(X11 QUIET)
    find_package(XCB MODULE QUIET COMPONENTS XCB)

    if(X11_FOUND AND XCB_FOUND)
        set(HAVE_X11 ON)
        set(X11_LIBRARIES XCB::XCB)
        message(STATUS "Building with X11 support")
    else()
        set(HAVE_X11 OFF)
        message(STATUS "Building without X11 support")
    endif()
endif()

set(HAVE_WAYLAND_KEYSTATE OFF)
if(HAVE_WAYLAND)
    find_package(Wayland QUIET COMPONENTS Client)
    find_package(WaylandScanner QUIET)
    find_package(PlasmaWaylandProtocols 1.15 CONFIG QUIET)
    if(Wayland_FOUND AND WaylandScanner_FOUND AND PlasmaWaylandProtocols_FOUND)
        set(HAVE_WAYLAND_KEYSTATE ON)
    else()
        message(STATUS "Wayland Alt key monitoring disabled: optional dependencies unavailable")
    endif()
endif()

#set(HAVE_KDecoration3_5_25 ON)


configure_file(BuildConfig.h.cmake ${CMAKE_CURRENT_BINARY_DIR}/BuildConfig.h)

set (decoration_common_SRCS
    AltKeyMonitor.cc
    AppMenuModel.cc
    MenuMnemonics.cc
    AppMenuSearch.cc
    AppMenuSearchMatching.cc
    NavigableMenu.cc
    AppMenuButton.cc
    AppMenuButtonGroup.cc
    BoxShadowHelper.cc
    Button.cc
    ButtonBackground.cc
    Decoration.cc
    MenuOverflowButton.cc
    PixelSnapper.cc
    SearchButton.cc
    TextButton.cc
    DrawHelper.cc
    TilingPopup.cc
    TilingZoneButton.cc
    LongPressAction.cc
    TilingController.cc
    WindowState.cc
    WindowStateScope.cc
)

if(HAVE_WAYLAND_KEYSTATE)
    ecm_add_wayland_client_protocol(keystate_SRCS
        PROTOCOL ${PLASMA_WAYLAND_PROTOCOLS_DIR}/keystate.xml
        BASENAME unity-ambiance-keystate
        PRIVATE_CODE)
    add_library(unityambiance_keystate OBJECT ${keystate_SRCS})
    set_target_properties(unityambiance_keystate PROPERTIES POSITION_INDEPENDENT_CODE ON)
    target_include_directories(unityambiance_keystate PUBLIC ${CMAKE_CURRENT_BINARY_DIR})
    target_link_libraries(unityambiance_keystate PUBLIC Wayland::Client)
endif()

kconfig_add_kcfg_files(decoration_common_SRCS
    InternalSettings.kcfgc
)

add_library(unityambiancedecoration_common OBJECT
    ${decoration_common_SRCS}
)
set_target_properties(unityambiancedecoration_common PROPERTIES
    AUTOMOC ON
    POSITION_INDEPENDENT_CODE ON
)
target_include_directories(unityambiancedecoration_common PUBLIC ${CMAKE_CURRENT_BINARY_DIR})
if(HAVE_WAYLAND_KEYSTATE)
    target_link_libraries(unityambiancedecoration_common PUBLIC unityambiance_keystate)
endif()
target_link_libraries(unityambiancedecoration_common
    PUBLIC
        dbusmenuqt
        unityambiancedecoration_core
        Qt6::Core
        Qt6::Gui
        Qt6::DBus
        Qt6::Qml
        KF6::ConfigCore
        KF6::ConfigGui
        KF6::ConfigWidgets
        KF6::CoreAddons
        KF6::I18n
        KF6::GuiAddons
        KF6::IconThemes
        KF6::WindowSystem
        KF6::WidgetsAddons
        ${X11_LIBRARIES}
        KDecoration3::KDecoration
)

add_library (unityambiancedecoration MODULE
    plugin.cc
    $<TARGET_OBJECTS:unityambiancedecoration_common>
)
set_target_properties(unityambiancedecoration PROPERTIES AUTOMOC ON OUTPUT_NAME "org.ambiance.unity.decoration")
target_include_directories(unityambiancedecoration PRIVATE ${CMAKE_CURRENT_BINARY_DIR})
target_link_libraries (unityambiancedecoration PUBLIC unityambiancedecoration_common)
if(HAVE_WAYLAND_KEYSTATE)
    target_link_libraries(unityambiancedecoration PRIVATE unityambiance_keystate)
endif()

add_library (unityambiancedecoration_neutral MODULE
    plugin_neutral.cc
    $<TARGET_OBJECTS:unityambiancedecoration_common>
)
set_target_properties(unityambiancedecoration_neutral PROPERTIES AUTOMOC ON OUTPUT_NAME "org.ambiance.unity.neutral.decoration")
target_include_directories(unityambiancedecoration_neutral PRIVATE ${CMAKE_CURRENT_BINARY_DIR})
target_link_libraries (unityambiancedecoration_neutral PUBLIC unityambiancedecoration_common)
if(HAVE_WAYLAND_KEYSTATE)
    target_link_libraries(unityambiancedecoration_neutral PRIVATE unityambiance_keystate)
endif()

# Core library with shared code (e.g., settings)
set(core_SRCS
    ExceptionList.cc
    SettingsProvider.cc
)
kconfig_add_kcfg_files(core_SRCS InternalSettings.kcfgc)
add_library(unityambiancedecoration_core STATIC ${core_SRCS})
target_link_libraries(unityambiancedecoration_core PUBLIC
    Qt6::Core
    Qt6::Gui
    Qt6::DBus
    KF6::ConfigCore
    KF6::ConfigGui
    KF6::ConfigWidgets
    KDecoration3::KDecoration
)

set_property(TARGET unityambiancedecoration_core PROPERTY POSITION_INDEPENDENT_CODE ON)

include(KDEInstallDirs)
install(TARGETS unityambiancedecoration unityambiancedecoration_neutral
        DESTINATION ${KDE_INSTALL_PLUGINDIR}/org.kde.kdecoration3)
        
add_subdirectory(kcm)
add_subdirectory(globalmenu)

