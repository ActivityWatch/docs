Syncing
=======

.. note::

    Sync works, but it is still rough in places and is not started by default. See `Limitations`_.

``aw-sync`` lets your devices share their ActivityWatch data with each other, so you can see your laptop, desktop and phone together, for example in the Activity view's device selector. It has shipped with ActivityWatch since ``v0.13.0``, and v0.14.0 is the first release where it works across desktops and Android.

How it works
------------

Sync is **local-first and bring-your-own-sync**. There is no ActivityWatch server and no account:

- ``aw-sync`` writes each device's data into its own folder inside a sync directory (``~/ActivityWatchSync`` by default).
- You move that directory between devices with any file syncing tool you already use: Syncthing, Dropbox, Google Drive, a network drive, rsync. ``aw-sync`` never sends data over the network itself.
- Each device only writes its own files, and opens the other devices' files read-only. Devices can't overwrite or corrupt each other's data, so there are no sync conflicts to resolve.
- Data from other devices is imported into your local server as ``-synced-from-`` buckets (e.g. ``aw-watcher-window_laptop-synced-from-laptop``), which you can query, merge in the Activity view, or ignore.

Setting up sync on desktop
--------------------------

1. **Share a folder.** Install `Syncthing <https://docs.syncthing.net/intro/getting-started.html>`_ on all your computers and let it keep the folder ``ActivityWatchSync`` in your home folder the same on all of them. Create the folder if it isn't there. (For Dropbox and similar programs, see :ref:`below <sync-dropbox>`.)
2. **Turn on aw-sync on every computer.** Click the ActivityWatch icon in the tray (on macOS in the menu bar), open **Modules** and click **aw-sync**. It writes your whole history into the folder, which usually takes less than a minute, and from then on every 5 minutes what is new. Leave the computer on during that first minute. aw-sync also starts by itself the next time ActivityWatch starts.
3. **Turn on importing** on every computer where you want to see the others. First wait until Syncthing says that the folder is up to date on all of them: if importing starts while the folder is only half copied, older activity can stay missing (see below). Then open aw-sync's settings, which are not in ``ActivityWatchSync`` but in a folder of their own:

   - Windows: paste ``%LOCALAPPDATA%\activitywatch\aw-sync`` into the address bar of the File Explorer, press Enter, and open ``config.toml`` with Notepad.
   - macOS and Linux: click **Open config folder** in the ActivityWatch menu in the tray, open the folder ``aw-sync``, and then ``config.toml`` with a text editor.

   In the line that starts with ``pull = false``, change ``false`` to ``true``. Leave the rest as it is, and save. Then click **aw-sync** in the **Modules** menu twice: the first click stops it, the second starts it with the new setting.
4. **Look at the result.** Open the Activity view, click the name next to **Host** and choose **All devices**. A new device shows up there after its first pass, as soon as the folder has been copied.

.. _sync-dropbox:

With Dropbox, OneDrive, Google Drive or iCloud
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

These programs only share what is in their own folder. Create the folder ``ActivityWatchSync`` in there, and let the ``ActivityWatchSync`` in your home folder be a link to it. Do this before you turn on aw-sync, and while there is no ``ActivityWatchSync`` in your home folder yet. For Dropbox, paste this line into PowerShell (Windows) or the Terminal (macOS and Linux):

.. tabs::

   .. code-tab:: powershell Windows

      New-Item -ItemType Junction -Path "$HOME\ActivityWatchSync" -Target "$HOME\Dropbox\ActivityWatchSync"

   .. code-tab:: bash macOS and Linux

      ln -s ~/Dropbox/ActivityWatchSync ~/ActivityWatchSync

A device is missing
~~~~~~~~~~~~~~~~~~~

``aw-sync status`` lists the devices in the sync folder, what each has synced, whether importing is on, and which config file it read. To run it, stop aw-sync in the **Modules** menu (otherwise it only says ``AlreadyRunning``), and paste the line for your system into PowerShell (Windows) or the Terminal (macOS and Linux):

.. tabs::

   .. code-tab:: powershell Windows

      & "$env:LOCALAPPDATA\Programs\ActivityWatch\aw-server-rust\aw-sync.exe" status

   .. code-tab:: bash macOS

      /Applications/ActivityWatch.app/Contents/Frameworks/aw-sync status

   .. code-tab:: bash Linux

      /opt/activitywatch/aw-server-rust/aw-sync status

If your system can't find the program there, look up the place :ref:`in this table <sync-program>`: it depends on the package you installed. Afterwards, turn aw-sync on again in the **Modules** menu.

Older activity of a device is missing
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

This happens when the device was switched off during its very first pass, or when the folder was imported while it was still being copied. ``aw-sync`` only looks for newer activity after that, so start over for that device:

1. On the device itself, click **aw-sync** in the **Modules** menu to stop it. In ``ActivityWatchSync``, delete the folder of this device. Its name is a long row of letters and digits; ``aw-sync status`` shows it in the line that begins with ``[own-staging``. Click **aw-sync** again: it writes the whole history once more. Wait until the folder has been copied.
2. On each computer that imports it, open **Data** in the web interface and delete the buckets of that device that have ``-synced-from-`` in their name. They are copies; the originals stay on the device. The next pass imports everything again.

Android
-------

The Android app sends your phone's activity to your computers. It can't import theirs yet. Sync is **off by default**.

1. **Open the sync settings.** In version 0.14.3 they are hard to find: swipe in from the left edge of the screen to open the menu, then choose **Sync Settings**. If the swipe takes you back instead, Android's gesture navigation got it; it is easier with the three-button navigation. In the next version, **Sync settings** is in the ☰ menu at the top right.
2. **Turn on sync and choose a folder** that a syncing tool on the phone, for example Syncthing, shares with your computers.

The screen shows when the next sync is scheduled and what each pass did. On the computers, turn on importing as described above.

Running aw-sync yourself
------------------------

You don't need this for the steps above. ``aw-sync sync`` sends this device's data, imports everyone else's, and exits. Use it for a single pass, or from a timer (cron, systemd, launchd) instead of the module in the tray menu. All options are in ``aw-sync --help`` and the `aw-sync README <https://github.com/ActivityWatch/aw-server-rust/blob/master/aw-sync/README.md>`_, for example ``--sync-dir`` for another folder.

.. warning::

    Pick **one** of the two, the module in the tray menu or ``aw-sync sync``, and use it on all your computers. They keep their data in different places inside the sync folder. ``aw-sync sync`` doesn't find computers that use the module, and when a computer goes back from the module to ``aw-sync sync``, the others may keep reading its old data.

.. _sync-program:

The program comes with ActivityWatch, but your terminal doesn't find it by its name alone. This is where it is in each package:

.. list-table::
   :header-rows: 1

   * - System
     - Classic app
     - Tauri app
   * - Windows
     - ``%LOCALAPPDATA%\Programs\ActivityWatch\aw-server-rust\aw-sync.exe``
     - ``%LOCALAPPDATA%\Programs\ActivityWatch-Tauri\aw-server-rust\aw-sync.exe``
   * - macOS
     - ``/Applications/ActivityWatch.app/Contents/Frameworks/aw-sync``
     - ``/Applications/ActivityWatch.app/Contents/Resources/aw-server-rust/aw-sync``
   * - Linux, ``.deb``, ``.rpm`` or AUR
     - ``/opt/activitywatch/aw-server-rust/aw-sync``
     - ``/usr/lib/aw-tauri/modules/aw-sync``
   * - ``.zip``
     - ``aw-server-rust/aw-sync`` in the folder you unpacked
     - the same
   * - Linux, AppImage
     - download the ``.zip`` of the same version, too, and use the program in there
     - the same

In PowerShell, write ``$env:LOCALAPPDATA`` instead of ``%LOCALAPPDATA%``, and put ``&`` and quotes around the path as shown above.

Limitations
-----------

- **Disk space.** Every device keeps a full copy of every other device's data, so with many devices it uses a lot of space. A much more compact format is in development.
- **Setup is manual.** You set up the file syncing tool yourself, and sync is not started by default.
- **Speed.** Both servers work with sync. If the web interface gets slow with the history of several computers, ``aw-server-rust`` copes better with it, see :doc:`migrating`.
- **Settings are not synced**, only activity data.
- **Up to v0.14.5, give every computer its own name.** Two computers with the same name (two fresh installs both called ``fedora``) sync, but the web interface shows only one of them in Activity, and there is no "All devices" view. The other one is visible only on the Data page.
- **Computer names without Latin letters or digits** don't work yet: the other devices can't import such a computer.
- **Deletions are not synced.** Edits made on the device that recorded an event are synced (within 7 days).
- **Synced buckets are best treated as read-only.** Local edits to ``-synced-from-`` buckets can be overwritten by later sync passes.

If you synced before v0.14.0 and see duplicate events in ``-synced-from-`` buckets, ``aw-sync dedupe --dry-run`` reports them, and ``aw-sync dedupe --bucket <bucket-id>`` removes the extra copies.

Please report problems on `GitHub <https://github.com/ActivityWatch/activitywatch/issues>`_.
