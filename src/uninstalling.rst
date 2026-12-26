Uninstalling
============

Uninstalling ActivityWatch should be straight forward.

If you've installed using an installer (Windows) you should be able to uninstall it like any other Windows application (through the 'Programs and Features' section in the Control Panel).

If **Start at login** is checked in the tray menu, turn it off first, otherwise the entry stays behind. Then quit ActivityWatch.

If you've installed by extracting a folder (Windows/Linux) or ``.app`` bundle (on macOS) then you can simply remove it.

If you've installed the ``.deb`` package, remove it with ``sudo apt remove activitywatch``, or ``sudo apt remove aw-tauri`` for the Tauri app.

After uninstalling, remember to remove or disable the browser extension as well.

Removing data
-------------

Simply uninstalling ActivityWatch does not remove any of the data that's been collected.

To remove the data too, make sure to remove the data directories as well (see :doc:`directories`).
