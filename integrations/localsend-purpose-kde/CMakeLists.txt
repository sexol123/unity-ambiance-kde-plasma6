cmake_minimum_required(VERSION 3.20)

project(LocalSendPurpose LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_AUTOMOC ON)

# KDE Purpose requires a dynamically loadable plugin.
set(BUILD_SHARED_LIBS ON)

find_package(ECM REQUIRED NO_MODULE)
set(CMAKE_MODULE_PATH ${ECM_MODULE_PATH})

include(KDEInstallDirs)

find_package(Qt6 REQUIRED COMPONENTS Core)
find_package(KF6 REQUIRED COMPONENTS CoreAddons Purpose)

# Output directory required by kcoreaddons_add_plugin.
set(CMAKE_LIBRARY_OUTPUT_DIRECTORY "${CMAKE_BINARY_DIR}/lib")

kcoreaddons_add_plugin(localsendpurpose
    SOURCES localsendpurpose.cpp
    INSTALL_NAMESPACE "kf6/purpose"
)

target_link_libraries(localsendpurpose PRIVATE
    Qt6::Core
    KF6::CoreAddons
    KF6::Purpose
)
