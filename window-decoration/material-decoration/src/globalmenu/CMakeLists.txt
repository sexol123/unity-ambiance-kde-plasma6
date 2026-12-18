add_library(unityglobalmenuplugin MODULE
    GlobalMenuModel.cc
    GlobalMenuModel.h
    GlobalMenuPlugin.cc
    GlobalMenuPlugin.h
)

set_target_properties(unityglobalmenuplugin PROPERTIES
    AUTOMOC ON
    PREFIX "lib"
    LIBRARY_OUTPUT_DIRECTORY "${CMAKE_CURRENT_BINARY_DIR}/org/ambiance/unity/globalmenu"
)

target_include_directories(unityglobalmenuplugin PRIVATE
    ${CMAKE_CURRENT_SOURCE_DIR}/../libdbusmenuqt
)

target_link_libraries(unityglobalmenuplugin PRIVATE
    dbusmenuqt
    Qt6::Core
    Qt6::Gui
    Qt6::Widgets
    Qt6::DBus
    Qt6::Qml
)

configure_file(qmldir "${CMAKE_CURRENT_BINARY_DIR}/org/ambiance/unity/globalmenu/qmldir" COPYONLY)

install(TARGETS unityglobalmenuplugin
        DESTINATION ${KDE_INSTALL_QMLDIR}/org/ambiance/unity/globalmenu)
install(FILES qmldir
        DESTINATION ${KDE_INSTALL_QMLDIR}/org/ambiance/unity/globalmenu)
