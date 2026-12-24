Running on GNOME
================

The ``aw-qt`` tray icon works on GNOME if you install the `AppIndicator and KStatusNotifierItem Support <https://extensions.gnome.org/extension/615/appindicator-support/>`_ extension (it ships by default in some distributions such as Ubuntu). If you can't or don't want to use it, read on.

As an alternative for users of GNOME 3 and other desktop environments that don't support app trays, or simply to avoid depending on Qt, you can place two simple workaround scripts in your ActivityWatch install folder.

GNOME runs Wayland by default, and ``aw-watcher-afk`` and ``aw-watcher-window`` only work on X11 (on Wayland they record ``unknown`` windows). The scripts below therefore start ``aw-awatcher`` instead, a single watcher for both X11 and Wayland. The Tauri packages bundle it (it is ``aw-awatcher`` in ``/usr/lib/aw-tauri/modules`` after installing the ``.deb``; with the AppImage it is inside the image, and ``aw-tauri`` starts it for you, so you do not need these scripts). With the classic build, download ``aw-awatcher`` from the `awatcher releases <https://github.com/2e3s/awatcher/releases>`_ into the install folder.

:code:`start.sh`:
::

  #!/bin/bash

  cd ~/.local/opt/activitywatch         # Put your ActivityWatch install folder here


  ./aw-awatcher &                                         # window and AFK watcher for X11 and Wayland
  notify-send "ActivityWatch started"   # Optional, sends a notification when ActivityWatch is started
  ./aw-server/aw-server;



:code:`kill.sh`:
::

  #!/bin/bash
  pkill aw-
  notify-send "ActivityWatch killed"    # Optional, sends a notification when ActivityWatch is killed


Don't forget to :code:`chmod +x start.sh` and :code:`chmod +x kill.sh`.

Then you can create two desktop files for these scripts to show up among your apps. Be sure to substitute ``user`` for your own username:

:code:`~/.local/share/applications/aw-start.desktop`:
::

  [Desktop Entry]
  Name=Start ActivityWatch
  Comment=Start AW
  Exec="/home/user/.local/opt/activitywatch/start.sh"
  Hidden=false
  Terminal=false
  Type=Application
  Version=1.0
  Icon=activitywatch
  Categories=Utility;


:code:`~/.local/share/applications/aw-kill.desktop`:
::

  [Desktop Entry]
  Name=Kill ActivityWatch
  Comment=Kill AW
  Exec="/home/user/.local/opt/activitywatch/kill.sh"
  Hidden=false
  Terminal=false
  Type=Application
  Version=1.0
  Icon=activitywatch
  Categories=Utility;
