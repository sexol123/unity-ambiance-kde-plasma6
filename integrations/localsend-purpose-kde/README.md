# LocalSend Purpose for KDE

A KDE Purpose `Export` plugin that adds **Send with LocalSend** to Dolphin's
native **Share** menu. Select one or more local files or folders in Dolphin,
choose **Share → Send with LocalSend**, and the plugin passes the selected
paths to the LocalSend desktop application.

## Features

- Integrates with KDE Purpose and Dolphin's native Share menu.
- Passes multiple selected local paths to LocalSend.
- Uses the existing LocalSend GUI instance when it is already running, or
  starts LocalSend when it is not running (using LocalSend's desktop argument
  handling).
- Launches LocalSend asynchronously, so Dolphin does not wait for the transfer
  to finish.
- Does not implement the LocalSend network protocol itself.

## Project status

The plugin was built and tested by its author on:

- PikaOS 4 (Debian Sid base)
- KDE Plasma 6, Wayland session
- Qt 6 and KDE Frameworks 6
- LocalSend 1.19.0

The two launch scenarios were tested: passing a file to an already-running
LocalSend instance and starting LocalSend with a file when it was not running.
Other distributions, desktop environments, and LocalSend versions have not
yet been verified.

## Requirements

- KDE Plasma 6 and Dolphin
- KDE Frameworks 6: CoreAddons and Purpose
- Qt 6
- Extra CMake Modules (ECM)
- CMake 3.20 or newer
- A working LocalSend desktop installation

The current implementation expects this executable wrapper:

```text
~/.local/bin/localsend_app
```

The wrapper is used to set the environment required by the author's tested
LocalSend installation. Example for the DEB package installed under
`/opt/localsend_app`:

```sh
#!/bin/sh
export GDK_BACKEND=x11
exec /opt/localsend_app/localsend_app "$@"
```

Create the wrapper and make it executable:

```bash
mkdir -p ~/.local/bin
nano ~/.local/bin/localsend_app
chmod +x ~/.local/bin/localsend_app
```

Adjust the executable path and environment variables to match your LocalSend
installation. The plugin currently uses this fixed wrapper path; it does not
search for LocalSend automatically.

## Build dependencies

On Debian-based distributions, the following package names may be available:

```bash
sudo apt install build-essential cmake extra-cmake-modules \
  qt6-base-dev qt6-declarative-dev \
  libkf6coreaddons-dev libkf6purpose-dev
```

Package names can differ across distributions.

## Build and install

On Debian-based systems where Qt 6 plugins are installed in the multiarch
`qt6/plugins` directory, configure the plugin directory explicitly:

```bash
MULTIARCH="$(dpkg-architecture -qDEB_HOST_MULTIARCH)"
QT_PLUGIN_DIR="lib/${MULTIARCH}/qt6/plugins"

cmake -S . -B build \
  -DCMAKE_INSTALL_PREFIX=/usr \
  -DBUILD_SHARED_LIBS=ON \
  -DKDE_INSTALL_QTPLUGINDIR="${QT_PLUGIN_DIR}" \
  -DKDE_INSTALL_PLUGINDIR="${QT_PLUGIN_DIR}"

cmake --build build --parallel "$(nproc)"
sudo cmake --install build
kbuildsycoca6 --noincremental
```

Restart Dolphin:

```bash
pkill dolphin
dolphin
```

The action should appear in Dolphin under **Share → Send with LocalSend**.

If your distribution uses a different Qt plugin directory, set
`KDE_INSTALL_QTPLUGINDIR` and `KDE_INSTALL_PLUGINDIR` to the appropriate
path relative to the installation prefix.

## Uninstall

On the Debian multiarch layout used above:

```bash
MULTIARCH="$(dpkg-architecture -qDEB_HOST_MULTIARCH)"
sudo rm -f "/usr/lib/${MULTIARCH}/qt6/plugins/kf6/purpose/liblocalsendpurpose.so"
kbuildsycoca6 --noincremental
```

Restart Dolphin afterwards. If you installed to a different plugin directory,
remove `liblocalsendpurpose.so` from that directory instead.

## How it works

1. Dolphin provides the selected item URLs to KDE Purpose.
2. The plugin verifies that the selection is non-empty and contains local
   file URLs that exist on disk.
3. It converts the URLs to filesystem paths.
4. It launches `~/.local/bin/localsend_app` with those paths as separate
   command-line arguments.
5. LocalSend handles the file selection and network transfer.

## Current limitations

- Only local file URLs are accepted; remote URLs are rejected.
- The LocalSend wrapper must exist at `~/.local/bin/localsend_app` and be
  executable.
- The plugin currently reports launch/validation errors through the Purpose
  job; it does not monitor the subsequent LocalSend transfer.
- The plugin has only been verified in the environment listed above.

## License

This project is licensed under the GNU General Public License, version 2 or
(at your option) any later version. See [LICENSE](LICENSE).

Copyright (c) 2026 Serhii Malieiev.
