.. _systemd-autostart:

***********************************
Autostart on Linux with systemd
***********************************

Linux systems that use systemd can run ActivityWatch as user services. This
avoids the tray application, keeps logs in the user journal, and restarts a
component if it fails. Do not run these services and ``aw-qt`` at the same
time: disable the existing ActivityWatch desktop autostart entry first.

The examples need the classic Linux zip (``activitywatch-v*-linux-x86_64.zip``),
extracted so that the ActivityWatch directory is at
``~/.local/opt/activitywatch``. The ``activitywatch-tauri-*`` files don't contain
``aw-server-rust`` as a separate program. Adjust the ``ExecStart`` paths if you
installed it elsewhere. Create the unit directory with::

   mkdir -p ~/.config/systemd/user

Window managers without a systemd session
=========================================

The units below start with ``graphical-session.target``. GNOME, KDE and other
desktops with systemd integration start that target at login. A window manager
started without it (plain i3, sway, bspwm and similar from ``.xinitrc`` or a
display manager) never activates the target. The services then run after
``enable --now`` but do not start at the next login, and nothing reports an
error. ``graphical-session.target`` refuses a manual start, so add a small
target that binds to it, ``~/.config/systemd/user/wm-session.target``::

   [Unit]
   Description=Window manager session
   BindsTo=graphical-session.target
   Wants=graphical-session-pre.target
   After=graphical-session-pre.target

Then start it from your window manager's startup file, after the display
variables exist. For example, in the i3 config::

   exec --no-startup-id dbus-update-activation-environment --systemd DISPLAY XAUTHORITY && systemctl --user start wm-session.target

For sway, import ``WAYLAND_DISPLAY`` instead of ``DISPLAY XAUTHORITY``. Check
the result after logging in again with
``systemctl --user is-active graphical-session.target``.

Stop the target when the window manager exits. The systemd user manager can
outlive your session (lingering is enabled, or another login such as SSH is
open). The target would then stay active, the units would keep running against
a display that is gone, and the next ``start wm-session.target`` at login would
do nothing. If you start the window manager from ``.xinitrc``, do not ``exec``
it; run it and then stop the target::

   i3
   systemctl --user stop wm-session.target

With a display manager, run the same ``systemctl --user stop wm-session.target``
from the exit binding of your window manager config, ahead of the exit command
(for i3, ``bindsym $mod+Shift+e exec "systemctl --user stop wm-session.target; i3-msg exit"``).

X11: server and default watchers
================================

The default AFK and window watchers support X11. Create
``~/.config/systemd/user/activitywatch-server.service``:

.. code-block:: ini

   [Unit]
   Description=ActivityWatch server
   Documentation=https://docs.activitywatch.net/
   After=graphical-session.target
   PartOf=graphical-session.target

   [Service]
   # aw-server-rust sends READY=1 via sd_notify, so Type=notify is correct:
   # the unit becomes active only once the HTTP server is actually listening.
   Type=notify
   # The first start can copy the old history first (see below); systemd's
   # default 90 s start timeout would kill it halfway.
   TimeoutStartSec=infinity
   ExecStart=%h/.local/opt/activitywatch/aw-server-rust/aw-server-rust
   Restart=on-failure
   RestartSec=5

   [Install]
   WantedBy=graphical-session.target

On its first start, ``aw-server-rust`` copies the history of the older Python
server (``aw-server``) into its own database, once. With years of data this can
take minutes, and the server reports itself ready only afterwards. If you go
back to the Python server for a while, the events it records there are not
copied again on their own: ``aw-server-rust --import-legacy`` repeats the copy.

Your categories and other settings are not copied. Before you switch, export
your categories in the web UI under **Settings → Categorization**, and import
them there once ``aw-server-rust`` is running. See also :doc:`migrating`.

Create ``~/.config/systemd/user/activitywatch-afk.service``:

.. code-block:: ini

   [Unit]
   Description=ActivityWatch AFK watcher
   Documentation=https://docs.activitywatch.net/
   Requires=activitywatch-server.service
   After=graphical-session.target activitywatch-server.service
   PartOf=graphical-session.target

   [Service]
   Type=simple
   ExecStart=%h/.local/opt/activitywatch/aw-watcher-afk/aw-watcher-afk
   Restart=on-failure
   RestartSec=5
   KillSignal=SIGINT

   [Install]
   WantedBy=graphical-session.target

Create ``~/.config/systemd/user/activitywatch-window.service``:

.. code-block:: ini

   [Unit]
   Description=ActivityWatch X11 window watcher
   Documentation=https://docs.activitywatch.net/
   Requires=activitywatch-server.service
   After=graphical-session.target activitywatch-server.service
   PartOf=graphical-session.target

   [Service]
   Type=simple
   ExecStart=%h/.local/opt/activitywatch/aw-watcher-window/aw-watcher-window
   Restart=on-failure
   RestartSec=5
   KillSignal=SIGINT

   [Install]
   WantedBy=graphical-session.target

Then validate and start the units::

   systemd-analyze --user verify ~/.config/systemd/user/activitywatch-*.service
   systemctl --user daemon-reload
   systemctl --user enable --now activitywatch-server.service activitywatch-afk.service activitywatch-window.service

The watchers need ``DISPLAY`` (and usually ``XAUTHORITY``) in the user manager's
environment. If they keep restarting, run the environment check described in the
GNOME/Wayland section below; it applies to X11 as well.

GNOME/Wayland: aw-awatcher
==========================

The default Linux watchers require X11. On GNOME/Wayland, install the
`Focused Window D-Bus extension <https://extensions.gnome.org/extension/5592/focused-window-d-bus/>`_
and use ``aw-awatcher`` from the ActivityWatch folder. It replaces both default
watchers and reports to the same server, so keep
``activitywatch-server.service`` from above and do not start the AFK and window
services.

Create ``~/.config/systemd/user/activitywatch-awatcher.service``:

.. code-block:: ini

   [Unit]
   Description=ActivityWatch window and AFK watcher for GNOME/Wayland
   Documentation=https://docs.activitywatch.net/
   Requires=activitywatch-server.service
   After=graphical-session.target activitywatch-server.service
   PartOf=graphical-session.target
   StartLimitIntervalSec=300
   StartLimitBurst=5

   [Service]
   Type=simple
   # Wait up to 30 seconds for the GNOME extension's D-Bus interface, then
   # exec the watcher. The wait lives in ExecStart, not ExecStartPre: a failed
   # ExecStartPre leaves the unit failed and is NOT retried by Restart=, while
   # a main-process failure is.
   ExecStart=/bin/sh -c 'i=0; while [ $$i -lt 30 ]; do /usr/bin/busctl --user introspect org.gnome.Shell /org/gnome/shell/extensions/FocusedWindow org.gnome.shell.extensions.FocusedWindow >/dev/null 2>&1 && break; i=$$((i + 1)); sleep 1; done; exec %h/.local/opt/activitywatch/aw-awatcher'
   Restart=on-failure
   RestartSec=10

   [Install]
   WantedBy=graphical-session.target

Do not hardcode ``DISPLAY`` or ``WAYLAND_DISPLAY=wayland-0``: display names
vary, and a graphical session should import the correct values into the user
manager. Check them with::

   systemctl --user show-environment | grep -E '^(DISPLAY|WAYLAND_DISPLAY|XAUTHORITY)='

If the values are missing, import the current session before starting the
service::

   dbus-update-activation-environment --systemd DISPLAY WAYLAND_DISPLAY XAUTHORITY

Then validate and start the service::

   systemd-analyze --user verify ~/.config/systemd/user/activitywatch-server.service ~/.config/systemd/user/activitywatch-awatcher.service
   systemctl --user daemon-reload
   systemctl --user enable --now activitywatch-server.service activitywatch-awatcher.service

Verify and troubleshoot
========================

The server should answer on ``127.0.0.1:5600``::

   curl --fail http://127.0.0.1:5600/api/0/info

Inspect status and logs with::

   systemctl --user status 'activitywatch-*'
   journalctl --user -u 'activitywatch-*' --boot

After changing a unit, run ``systemctl --user daemon-reload`` and restart it.
To test the X11 services without touching your normal database or server, add
``--testing --port 5660`` to their ``ExecStart`` commands temporarily.
Stop and disable a setup with::

   systemctl --user disable --now activitywatch-server.service activitywatch-afk.service activitywatch-window.service
   systemctl --user disable --now activitywatch-server.service activitywatch-awatcher.service
