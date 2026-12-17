# CMake generated Testfile for 
# Source directory: /home/serhii/Projects/unity-ambiance-plasma6/window-decoration/material-decoration
# Build directory: /home/serhii/Projects/unity-ambiance-plasma6/window-decoration/build
# 
# This file includes the relevant testing commands required for 
# testing this directory and lists subdirectories to be tested as well.
add_test(appstreamtest "/usr/bin/cmake" "-DAPPSTREAMCLI=/usr/bin/appstreamcli" "-DINSTALL_FILES=/home/serhii/Projects/unity-ambiance-plasma6/window-decoration/build/install_manifest.txt" "-P" "/usr/share/ECM/kde-modules/appstreamtest.cmake")
set_tests_properties(appstreamtest PROPERTIES  _BACKTRACE_TRIPLES "/usr/share/ECM/kde-modules/KDECMakeSettings.cmake;177;add_test;/usr/share/ECM/kde-modules/KDECMakeSettings.cmake;195;appstreamtest;/usr/share/ECM/kde-modules/KDECMakeSettings.cmake;0;;/home/serhii/Projects/unity-ambiance-plasma6/window-decoration/material-decoration/CMakeLists.txt;26;include;/home/serhii/Projects/unity-ambiance-plasma6/window-decoration/material-decoration/CMakeLists.txt;0;")
subdirs("src/libdbusmenuqt")
subdirs("src")
subdirs("po")
subdirs("tests")
