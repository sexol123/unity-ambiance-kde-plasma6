cmake_minimum_required (VERSION 3.16.0)
project (unity-ambiance-decoration)

option(BUILD_TESTING "Build tests" OFF)
option(BUILD_DECORATION "Build KDecoration3 window decoration and KCM (requires Plasma 6.3+)" ON)
option(BUILD_GLOBALMENU "Build Unity Global Menu Qt6 QML plugin (Plasma 6.0+)" ON)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

add_definitions (-Wall -Werror -DQT_USE_QSTRINGBUILDER)

option(FORCE_X11 "Force compilation for X11 only" OFF)

include (FeatureSummary)
find_package (ECM 0.0.9 REQUIRED NO_MODULE)

set (CMAKE_MODULE_PATH
    ${CMAKE_MODULE_PATH}
    ${ECM_MODULE_PATH}
)

set(KDE_INSTALL_USE_QT_SYS_PATHS OFF CACHE BOOL "Install under the user-selected prefix, never system paths")
set(QT_MAJOR_VERSION 6)

include (ECMInstallIcons)
include (KDEInstallDirs)
include (KDECMakeSettings)
include (KDECompilerSettings NO_POLICY_SCOPE)

find_package(Qt6 CONFIG REQUIRED COMPONENTS
    Widgets
    DBus
    QmlIntegration
    Qml
)
include(ECMQtDeclareLoggingCategory)

add_subdirectory (src/libdbusmenuqt)

if(BUILD_DECORATION)
    find_package(KF6 REQUIRED COMPONENTS I18n)
    ki18n_install(po)
    add_subdirectory (src)
    add_subdirectory(po)
    install(DIRECTORY scripts/unity-ambiance-tiling DESTINATION ${KDE_INSTALL_DATADIR}/kwin/scripts)
endif()

if(BUILD_GLOBALMENU)
    add_subdirectory (src/globalmenu)
endif()

include(CTest)
if(BUILD_TESTING)
    add_subdirectory(tests)
endif()

feature_summary(WHAT ALL)

# CPack Debian packaging
set(CPACK_GENERATOR "DEB")
set(CPACK_PACKAGE_NAME "unity-ambiance-decoration")
set(CPACK_PACKAGE_VENDOR "Guido Iodice")
set(CPACK_PACKAGE_CONTACT "guido.iodice@gmail.com")
set(CPACK_PACKAGE_DESCRIPTION_SUMMARY "Unity Ambiance window decoration for KWin")
set(CPACK_DEBIAN_PACKAGE_MAINTAINER "Guido Iodice <guido.iodice@gmail.com>")
set(CPACK_DEBIAN_PACKAGE_SHLIBDEPS ON)
include(CPack)
