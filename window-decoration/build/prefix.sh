export PATH=/home/serhii/Projects/unity-ambiance-plasma6/window-decoration/stage/bin:$PATH

# LD_LIBRARY_PATH only needed if you are building without rpath
# export LD_LIBRARY_PATH=/home/serhii/Projects/unity-ambiance-plasma6/window-decoration/stage/lib:$LD_LIBRARY_PATH

export XDG_DATA_DIRS=/home/serhii/Projects/unity-ambiance-plasma6/window-decoration/stage/share:${XDG_DATA_DIRS:-/usr/local/share:/usr/share}
export XDG_CONFIG_DIRS=/home/serhii/Projects/unity-ambiance-plasma6/window-decoration/stage/etc/xdg:${XDG_CONFIG_DIRS:-/etc/xdg}

export QT_PLUGIN_PATH=/home/serhii/Projects/unity-ambiance-plasma6/window-decoration/stage/lib/plugins:$QT_PLUGIN_PATH
export QML2_IMPORT_PATH=/home/serhii/Projects/unity-ambiance-plasma6/window-decoration/stage/lib/qml:$QML2_IMPORT_PATH

export QT_QUICK_CONTROLS_STYLE_PATH=/home/serhii/Projects/unity-ambiance-plasma6/window-decoration/stage/lib/qml/QtQuick/Controls.2/:$QT_QUICK_CONTROLS_STYLE_PATH

export MANPATH=/home/serhii/Projects/unity-ambiance-plasma6/window-decoration/stage/share/man:${MANPATH:-/usr/local/share/man:/usr/share/man}

export SASL_PATH=/home/serhii/Projects/unity-ambiance-plasma6/window-decoration/stage/lib/sasl2:${SASL_PATH:-/usr/lib/sasl2}

export PYTHONPATH="/home/serhii/Projects/unity-ambiance-plasma6/window-decoration/stage/local/lib/python3.14/dist-packages":$PYTHONPATH
