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

1. **Share a folder.** Let a file syncing tool such as Syncthing or Dropbox keep the folder ``ActivityWatchSync`` in your home folder the same on all your computers. Create the folder if it isn't there.
2. **Turn on aw-sync on every computer.** Click the ActivityWatch icon in the tray (on macOS in the menu bar), open **Modules** and click **aw-sync**. It now writes this computer's data into the folder every 5 minutes. It also starts by itself the next time ActivityWatch starts.
3. **Wait until your syncing tool has copied the folder**, then turn on importing on every computer where you want to see the others. (If importing starts while the folder is only half copied, older activity can stay missing, see below.) When ``aw-sync`` first started, it created a ``config.toml`` in its settings folder (not in ``ActivityWatchSync``):

   - Linux: ``~/.config/activitywatch/aw-sync/``
   - macOS: ``~/Library/Application Support/activitywatch/aw-sync/``
   - Windows: ``%LOCALAPPDATA%\activitywatch\aw-sync\``

   Set ``pull`` to ``true`` in it:

   .. code-block:: toml

      [daemon]
      pull = true

   Then click **aw-sync** in the **Modules** menu twice: the first click stops it, the second starts it with the new setting.
4. **Look at the result.** Open the Activity view, click the name next to **Host** and choose **All devices**. A new device shows up there after its first pass, as soon as your syncing tool has copied the folder.

.. note::

    Use ``aw-server-rust`` (the server in the Tauri app, also bundled with the classic app) for syncing. It handles large amounts of synced data better. See :doc:`migrating` to switch.

A device is missing
~~~~~~~~~~~~~~~~~~~

Run ``aw-sync status`` in a terminal (see below for where to find the program). It lists the devices found in the sync folder, what each has synced, whether importing is on, and which config file it read.

Older activity of a device is missing
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

This happens when the device was switched off during its very first pass, or when the folder was imported while it was still being copied. ``aw-sync`` only looks for newer activity after that, so start over for that device:

1. On the device itself, click **aw-sync** in the **Modules** menu to stop it, delete the device's folder inside ``ActivityWatchSync`` (``aw-sync status`` marks it as ``own-staging``), and click **aw-sync** again. It writes the whole history once more. Wait until your syncing tool has copied it.
2. On each computer that imports it, open **Data** in the web interface and delete the buckets of that device that have ``-synced-from-`` in their name. They are copies; the originals stay on the device. The next pass imports everything again.

Running aw-sync yourself
~~~~~~~~~~~~~~~~~~~~~~~~

``aw-sync sync`` sends this device's data, imports everyone else's, and exits. Use it for a single pass, or from a timer (cron, systemd, launchd) instead of the module in the tray menu. All options are in ``aw-sync --help`` and the `aw-sync README <https://github.com/ActivityWatch/aw-server-rust/blob/master/aw-sync/README.md>`_, for example ``--sync-dir`` for another folder.

The program comes with ActivityWatch, but your terminal doesn't find it by its name alone. Type the full path:

.. tabs::

   .. code-tab:: powershell Windows

      & "$env:LOCALAPPDATA\Programs\ActivityWatch\aw-server-rust\aw-sync.exe" status

   .. code-tab:: bash macOS

      /Applications/ActivityWatch.app/Contents/Frameworks/aw-sync status

   .. code-tab:: bash Linux

      /opt/activitywatch/aw-server-rust/aw-sync status

That is for the classic app; on Linux, installed from the ``.deb`` package. This is where the program is in each package:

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
   * - Linux, ``.deb``
     - ``/opt/activitywatch/aw-server-rust/aw-sync``
     - ``/usr/lib/aw-tauri/modules/aw-sync``
   * - ``.zip``
     - ``aw-server-rust/aw-sync`` in the folder you unpacked
     - the same

.. warning::

    Pick **one** of the two, the module in the tray menu or ``aw-sync sync``, and use it on all your computers. They keep their data in different places inside the sync folder. ``aw-sync sync`` doesn't find computers that use the module, and when a computer goes back from the module to ``aw-sync sync``, the others may keep reading its old data.

Android
-------

The Android app sends your phone's activity to your computers. It can't import theirs yet. Sync is **off by default**.

1. **Open the sync settings.** In version 0.14.3 they are hard to find: swipe in from the left edge of the screen to open the menu, then choose **Sync Settings**. If the swipe takes you back instead, Android's gesture navigation got it; it is easier with the three-button navigation. In the next version, **Sync settings** is in the ☰ menu at the top right.
2. **Turn on sync and choose a folder** that a syncing tool on the phone, for example Syncthing, shares with your computers.

The screen shows when the next sync is scheduled and what each pass did. On the computers, turn on importing as described above.

Limitations
-----------

- **Disk space.** Every device keeps a full copy of every other device's data, so with many devices it uses a lot of space. A much more compact format is in development.
- **Setup is manual.** You set up the file syncing tool yourself, and sync is not started by default.
- **Settings are not synced**, only activity data.
- **Computer names without Latin letters or digits** don't work yet: the other devices can't import such a computer.
- **Deletions are not synced.** Edits made on the device that recorded an event are synced (within 7 days).
- **Synced buckets are best treated as read-only.** Local edits to ``-synced-from-`` buckets can be overwritten by later sync passes.

If you synced before v0.14.0 and see duplicate events in ``-synced-from-`` buckets, ``aw-sync dedupe --dry-run`` reports them, and ``aw-sync dedupe --bucket <bucket-id>`` removes the extra copies.

Please report problems on `GitHub <https://github.com/ActivityWatch/activitywatch/issues>`_.
