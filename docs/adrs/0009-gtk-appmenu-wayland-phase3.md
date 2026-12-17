# ADR 0009 — GTK3 AppMenu Wayland integration for Phase 3

- Status: Accepted (Implemented in Phase 3)
- Date: 2026-12-17
- Context: To show GTK3 application menus in the KDE titlebar/LIM on Wayland,
  the project can reuse `/home/serhii/appmenu-gtk-module-wayland` (LGPLv3,
  commit `1e7a12e`, GTK3-only experimental module). The system already has
  `libappmenu-gtk-module-wayland.so`, `/etc/profile.d/appmenu-gtk-module-wayland.sh`
  and schema `org.appmenu.gtk-module.wayland`, plus distro X11
  `appmenu-gtk3-module` (`libappmenu-gtk-module.so`, schema
  `org.appmenu.gtk-module`). `GTK_MODULES=appmenu-gtk-module-wayland` and
  `~/.config/gtk-3.0/settings.ini` `gtk-modules=appmenu-gtk-module` conflict.

## Decision (for Phase 3)

- Reuse the existing implementation rather than rewriting it. Do not modify
  distro packages or `/etc/profile.d` scripts with sudo.
- Resolve the duplicate-module conflict explicitly at user/session level:
  audit `gtk-3.0/settings.ini`, environment (`GTK_MODULES`,
  `UBUNTU_MENUPROXY`) and choose a single active GTK3 module; back up config
  before any change. Prefer user-level/session integration (e.g. user systemd
  environment/service or explicit wrapper) documented and tested.
- Activate only through the explicit Phase 3 `--lim` path (or documented
  manual steps), with rollback; Phase 2 does not touch GTK config or AppMenu
  environment.
- Test GTK3 Wayland test applications for menu export to the forked
  decoration/DBusMenu; document that GTK4 and Flatpak AppMenu are not
  implemented or verified (no GTK4 module and flatpak is absent; source has no
  GTK4 implementation). Do not claim support without actual tests.

## Implementation status

- `scripts/install.sh --lim` writes `~/.config/plasma-workspace/env/unity-ambiance.sh`
  to strip conflicting X11 `appmenu-gtk-module`/`appmenu-gtk3-module` entries
  from `GTK_MODULES` and enable `appmenu-gtk-module-wayland` when
  `libappmenu-gtk-module-wayland.so` is present on the host.
- `scripts/gtk-lim.py` cleans conflicting `gtk-modules` entries in
  `~/.config/gtk-3.0/settings.ini` with rollback on `restore.sh`/`uninstall.sh`.
- GTK4 and Flatpak AppMenu remain out of scope (unsupported upstream).
