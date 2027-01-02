FAQ
===

General
-------

What is ActivityWatch?
~~~~~~~~~~~~~~~~~~~~~~

ActivityWatch is a free, open-source, automated time tracker that runs on your computer and monitors which applications and websites you use. It works on Windows, macOS, Linux, and Android. Unlike cloud-based time trackers, all data is stored locally on your device for maximum privacy.

Is ActivityWatch really free?
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Yes. ActivityWatch is completely free and open-source software, licensed under the MPL-2.0 license. There are no premium tiers, no usage limits, and no ads. It is developed and maintained by volunteers and community contributors.

What platforms does ActivityWatch support?
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

ActivityWatch runs on **Windows**, **macOS**, **Linux**, and **Android**. Browser extensions are available for Chrome, Firefox, and Edge to track your web activity. macOS version and architecture support varies by release, so if you need a specific macOS build check the `downloads page <https://activitywatch.net/downloads/>`_ or the `GitHub release assets <https://github.com/ActivityWatch/activitywatch/releases>`_.

Does ActivityWatch track my data privately?
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Yes. ActivityWatch follows a `local-first <https://www.inkandswitch.com/local-first.html>`_ approach — all your time tracking data is stored on your own device and is never sent to any server. You have full control over your data and can export, delete, or back it up at any time.

Where is my data stored?
~~~~~~~~~~~~~~~~~~~~~~~~

All your data is stored in a SQLite database in the :ref:`data directory <data-directory>`. Nothing is sent to any cloud service.

How does ActivityWatch compare to RescueTime?
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

ActivityWatch is a privacy-first, open-source alternative to RescueTime. Key differences:

- **Data storage**: ActivityWatch keeps everything local on your device, while RescueTime sends data to their cloud servers.
- **Platform support**: ActivityWatch supports Linux (which RescueTime dropped support for around 2021), plus Windows, macOS, and Android.
- **Price**: ActivityWatch is completely free. RescueTime charges $12/month for their premium tier.
- **Extensibility**: ActivityWatch lets you write custom watchers and integrations. RescueTime is a closed system.
- **Data access**: All your ActivityWatch data is always accessible. RescueTime's free tier limits how far back you can see.

For a detailed comparison, see the `ActivityWatch vs RescueTime <https://activitywatch.net/blog/activitywatch-vs-rescuetime/>`_ blog post and the `general time tracker comparison <https://activitywatch.net/blog/comparing-time-trackers/>`_.

Can I extend ActivityWatch with custom tracking?
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Yes! ActivityWatch has a modular architecture built around "watchers" — small programs that track different things and report to a local server. You can write your own watchers using the REST API. The community has built watchers for VS Code, JetBrains IDEs, Spotify, and more. See the :doc:`examples` for how to interact with ActivityWatch programmatically.

Can I use ActivityWatch to monitor other people?
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Please don't. ActivityWatch is made for the person whose time it records. It is something people use of their own will and with their full knowledge, not something others force on them. We don't support setups that watch employees; :doc:`remote-server` gives the reasons. If your team wants to share how it spends its time, each person should decide what to pass on: :issue:`233` collects ideas for that.


Technical
---------

How do I interpret the raw data?
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

First, familiarize yourself with the `data model <buckets-and-events>`. After that, you might want to have a look at the `Examples`.

How can I use ActivityWatch with my own code?
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

See the `Examples` for different ways to use ActivityWatch programmatically.

.. _how-does-aw-know-when-im-afk:

How does ActivityWatch know when I am AFK?
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

On Windows and macOS, we use functionality offered by those platforms to give us the
time since last input.

On Linux, we monitor all mouse and keyboard activity to calculate the time
since last input. We do not store what that activity was, just that it happened.

Using this data (seconds since last input) we check if more than 3 minutes have passed without any input. If that is the case, we assume that you've been AFK since the last input was received. You'll be assumed to be active again on next input.

If the browser watcher is running, the user will also by default be considered to not be AFK when the active browser tab has sound playing from it. This helps when the user for example watches a video or is in a video/audio meeting.

Can I change when ActivityWatch marks me as AFK?
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Yes. The default AFK timeout is 3 minutes. To change it, open the ActivityWatch tray menu, choose the option to open the config folder, then edit ``aw-watcher-afk/aw-watcher-afk.toml``. Set ``timeout`` to the number of seconds without keyboard or mouse activity before ActivityWatch should mark you as AFK.
For example, ``timeout = 300`` marks you as AFK after 5 minutes.

If the setting is commented out, remove the leading ``#`` before saving.
After saving the file, restart ActivityWatch or ``aw-watcher-afk`` for the change to take effect.

If idle or locked-screen time is still counted as active time, first check that ``aw-watcher-afk`` is running and that the Timeline view shows an ``afk`` period while you are away.
See :doc:`configuration` for the related ``aw-watcher-afk`` options.

.. _less-time-than-worked:

Why does ActivityWatch show less time than I spent at work?
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Usually because of short pauses. The Activity page, including the Category Sunburst, leaves out the time you were away, and every stretch of more than 3 minutes without keyboard or mouse input counts as away, from its first second (see :ref:`how-does-aw-know-when-im-afk`). Reading on paper, a phone call or a talk with a colleague adds up over a day.

To see how much time you were away:

1. On the Activity page, open the **⋮** menu next to the periods, choose **exact times**, and enter when you started and finished.
2. Note the **Time active**.
3. Open **Filters** and untick **Exclude inactive time**. The **Time active** now includes the time you were away while the computer was on. The difference is your time away. Time when the computer was asleep or switched off is in neither number.

To count short pauses as work, but not your lunch break:

1. Open **Tools → Work Report**.
2. Under **Categories**, add everything that should count. Only *Work* is selected at first, so add *Uncategorized* and the others if you want the whole day.
3. Set **Break Time** to a length between your short pauses and your real breaks, for example 10 minutes. Pauses up to that length count as work, longer ones don't.
4. Click **Calculate Work Time**. You get one line per day.

.. _wrong-time-zone:

Why does ActivityWatch show the wrong time, or yesterday's activity as today?
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Your browser is probably hiding your time zone. ActivityWatch shows times in the time zone that the browser reports. LibreWolf reports UTC to every page, and so does Firefox when ``privacy.resistFingerprinting`` is on. The hours are then shifted, and each day begins and ends at the wrong moment. What was recorded is correct.

You can let pages on ``localhost`` and ``127.0.0.1`` see your time zone. This includes ActivityWatch and any other pages served on those hosts, regardless of port. The exception disables Resist Fingerprinting protections for those hosts, not just time-zone hiding. Unrelated remote websites remain protected:

1. Type ``about:config`` in the address bar and press Enter. If a warning appears, accept it.
2. Search for ``privacy.resistFingerprinting.exemptedDomains`` and click the pencil next to it.
3. Replace the text with ``localhost,127.0.0.1`` and click the check mark. If you had entered websites of your own there, keep them and add these two, separated by commas.
4. Reload the ActivityWatch page.

If the time is still wrong, check the time zone of your computer. A browser extension that changes the time zone has the same effect; turn it off for ``localhost``.

.. _macos-permissions:

What macOS permissions does ActivityWatch need?
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The core install asks for as little as possible:

- **Control of other apps**: ``aw-watcher-window`` needs this permission to read the title of whichever window is in front, so window titles are not recorded without it.
  macOS prompts for it on first run. Grant it under *System Settings → Privacy & Security*, in the list for your macOS version:

  - macOS 27.3 or later: *System & App Protection Override* (`Apple's explanation <https://support.apple.com/en-us/149699>`__)
  - macOS 27.0 to 27.2: *Device Control and Data Access*
  - earlier versions: *Accessibility*

- **Screen Recording**: not used. The window watcher does not capture your screen.
- **Full Disk Access**: not used by ActivityWatch or any of its bundled watchers.

The one exception is the optional, separately installed `aw-import-screentime <https://github.com/ActivityWatch/aw-import-screentime>`_ importer, which reads Apple's Screen Time data store and therefore needs Full Disk Access for the terminal or app that runs it.
Apple has said that future macOS versions will only grant Full Disk Access with "very explicit user action", so expect an extra confirmation step there.
You can revoke the permission again at any time in *System Settings → Privacy & Security → Full Disk Access*.

.. _antivirus-warning:

Why does Windows or my antivirus say that ActivityWatch is a virus?
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

It is most likely a false alarm. The Windows programs are not signed yet, and they check which window is in front and whether you are using the mouse and keyboard. Antivirus programs often treat that combination as suspicious. A name that ends in ``!ml``, such as ``Trojan:Win32/Wacatac.B!ml`` from Microsoft Defender, means that a machine-learning model made a guess, not that a known virus was found.

Before you run a flagged file, check that your download is the one we published:

1. Download ActivityWatch only from our `releases on GitHub <https://github.com/ActivityWatch/activitywatch/releases>`__, and keep the installer or zip file.
2. If the antivirus has removed the download itself, restore it first (see below), but don't open it yet.
3. In PowerShell, in the folder with the download, run this with the name of your file::

       Get-FileHash .\activitywatch-v0.14.6-windows-x86_64-setup.exe

4. Compare the result with the ``sha256`` value next to the same file on the release page, under *Assets*. Capital and small letters don't matter. If the values differ, delete the file without opening it. Old releases have no such value; download the latest one instead.

To restore a file in Microsoft Defender, open *Windows Security → Virus & threat protection → Protection history*, select the entry and choose *Restore*. The check above covers your download, not programs that were already installed. If Defender took one of those, such as ``aw-qt.exe``, don't restore it: install ActivityWatch again from a download you have checked, and restore the program only if Defender takes it from that new installation. On a work computer, ask your IT department.

You can also `report the false alarm to Microsoft <https://www.microsoft.com/en-us/wdsi/filesubmission>`__, or to the maker of your antivirus program. A new release can set off the warning again. Signing the Windows programs should make this rarer; :issue:`632` tracks that.

.. _wayland:

Why is the active window logged as "unknown" when using Wayland?
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The Wayland protocol does not have a notion of an active window, and it is unlikely to ever have.
Wayland is also developed with security in mind, so access should be handed out on an app-by-app basis.
This is a good idea, any application shouldn't just give that privacy-sensitive information away freely.

Unfortunately, in Wayland compositors like Gnome's Mutter there is no way at all to get the current window, this leaves the window watcher completely disabled in Wayland.

*Solutions:*

- Switch to using X11.
- Try an alternative AFK and window :ref:`watcher <window-watchers>` which supports Wayland.
- Try the experimental Tauri distribution (starting with ``v0.14``), which bundles `awatcher <https://github.com/2e3s/awatcher>`_ on Linux for Wayland support. See :doc:`getting-started`.
- Use the classic Linux distribution from ``v0.14.2`` onwards. It bundles `awatcher <https://github.com/2e3s/awatcher>`_ as ``aw-awatcher``, and on a Wayland session ``aw-qt`` automatically starts it in place of ``aw-watcher-window`` and ``aw-watcher-afk``. Compositor support follows `awatcher's supported environments <https://github.com/2e3s/awatcher#supported-environments>`_: wlroots compositors such as Sway and Hyprland work out of the box, KDE uses a built-in KWin script, and GNOME needs the `Focused Window D-Bus <https://extensions.gnome.org/extension/5592/focused-window-d-bus/>`_ extension for active-window tracking.

You can see the general status of the ability of `getting the active window in Wayland on StackOverflow <https://stackoverflow.com/questions/45465016/how-do-i-get-the-active-window-on-gnome-wayland>`_ or follow `the issue for ActivityWatch tracking the problem <https://github.com/ActivityWatch/activitywatch/issues/92>`_.

How accurate is ActivityWatch?
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The design of ActivityWatch is that it consists of multiple watchers which report different types of activities.
Each watcher has its own flaws in accuracy for different reasons.
An example is the window watcher, which could be reporting that the user's activity is on a certain window, while the user is looking at another window and not the one that is currently in focus.
Another example, but for the AFK watcher would be that the user might be engaged in something on the computer without using the mouse or keyboard (see :ref:`How does ActivityWatch know when I am AFK? <how-does-aw-know-when-im-afk>`).
These examples are not a comprehensive list of all flaws in the accuracy of these watchers.

The data that ActivityWatch collects and the stats it can present can only be seen as an estimate.
The accuracy will vary depending on use-case and depending on what data you are looking at.
Even if the tracking was perfect, what should be considered being "active" is subjective.

What happens if it is down or crashes?
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

ActivityWatch consists of several processes running independently, so one thing crashing will have limited impact on the rest of the system.

If the server crashes or is unavailable, watchers which use the `heartbeat <heartbeats>` queue will queue heartbeats until the server becomes available.

If a watcher crashes, its bucket will simply remain untouched until it is restarted.

.. _port-already-in-use:

The server fails to start: "Address already in use" or "Port 5600 is in use"
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

This error usually means an ActivityWatch instance is already running — for example from a previous session that was not shut down cleanly, or because ActivityWatch launched automatically at login while you were starting it manually.

**Check if ActivityWatch is already running:**

Open ``http://localhost:5600`` in your browser. If the ActivityWatch web interface loads, the server is already running and you can use it as-is. You can also close the duplicate launch.

**If the web interface does not load**, another program has taken port 5600.
Find it with the appropriate command for your operating system:

* **Linux:** ``ss -ltnp | grep :5600`` or ``lsof -i :5600``
* **macOS:** ``lsof -i :5600``
* **Windows (Command Prompt):** ``netstat -ano | findstr :5600``

Once you identify the process, stop it and start ActivityWatch again.

.. note::
   As of aw-server-rust 0.14, the server detects when another ActivityWatch
   instance is already listening on the port and prints a clearer message
   instead of a generic ``Address already in use`` error.

.. _windows-reserved-port:

Windows: the port is reserved by Hyper-V, WSL, or Docker
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

On Windows the port can be unavailable even when ``netstat -ano | findstr :5600``
shows nothing listening, and the server exits immediately at startup (the tray
reports that it crashed). Windows keeps ranges of TCP ports as *excluded port
ranges*; applications that try to bind them receive `error 10013 (WSAEACCES)
<https://learn.microsoft.com/en-us/troubleshoot/windows-server/networking/error-10013-wsaeacces-is-returned>`__,
"An attempt was made to access a socket in a way forbidden by its access
permissions", instead of the usual "address already in use". These ranges are
commonly created by the Windows NAT service (WinNAT), which is used by Hyper-V,
WSL2, and Docker.

Check whether 5600 falls into an excluded range, in an administrator terminal:

.. code-block:: shell

   netsh interface ipv4 show excludedportrange protocol=tcp

If 5600 is inside one of the listed ranges, one workaround is to add it to the
administered exclusions and restart WinNAT:

.. code-block:: shell

   net stop winnat
   netsh interface ipv4 add excludedportrange protocol=tcp startport=5600 numberofports=1 store=persistent
   net start winnat

Stopping WinNAT briefly interrupts container and WSL networking; starting it
again restores it. ``store=persistent`` keeps the exclusion across reboots (see
the `netsh interface documentation
<https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/netsh-interface>`__).
Afterwards, 5600 should appear in the exclusion list marked with ``*`` (an
administered exclusion), and ActivityWatch should start normally. If the
problem returns after a Windows update, re-run the check above.

See `ActivityWatch/activitywatch#571
<https://github.com/ActivityWatch/activitywatch/issues/571>`__ for the
original report and discussion.

.. _the-server-fails-to-start-database-disk-image-is-malformed:
.. _recovering-a-corrupted-database:

ActivityWatch says "database disk image is malformed"
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

You see this in the log when the server doesn't start, or in a red box in the web UI. The SQLite database was damaged, usually by a crash or power loss mid-write. You can usually rebuild it with the ``sqlite3`` command-line tool. The steps use ``sqlite.db``, the file of the Tauri version and of ``aw-server-rust``. In the classic version it is ``peewee-sqlite.v2.db`` in the folder ``aw-server``, and the table in step 5 is called ``eventmodel``.

1. Quit ActivityWatch completely (including the tray icon), so nothing writes to the database.
2. Open the :ref:`data directory <data-directory>` and back up ``sqlite.db`` together with any ``sqlite.db-wal`` and ``sqlite.db-shm`` files next to it.
3. Note the schema version of the original database::

       sqlite3 sqlite.db 'PRAGMA user_version;'

4. Reclaim anything still sitting in the write-ahead log, then rebuild into a new file::

       sqlite3 sqlite.db 'PRAGMA wal_checkpoint(TRUNCATE);'
       sqlite3 sqlite.db .recover | sqlite3 restored.db

   ``.recover`` reads only the main database file and does not apply uncheckpointed frames from ``sqlite.db-wal``. Without the checkpoint, heartbeats committed just before the crash but never checkpointed would be silently dropped. If the checkpoint itself errors because the file is malformed, those WAL-only events cannot be recovered; the rest of the file still can.

   ``.recover`` salvages more from a badly damaged file than ``.dump``. Some ``sqlite3`` builds lack it and print ``no such table: sqlite_dbpage``; in that case delete ``restored.db`` and repeat this step with the program from `sqlite.org <https://sqlite.org/download.html>`__ ("Precompiled Binaries", ``sqlite-tools``), which has it. On Linux and macOS you can also use ``.dump``::

       sqlite3 sqlite.db .dump | sed 's/^ROLLBACK;.*/COMMIT;/' | sqlite3 restored.db

   The ``sed`` part is needed: after an error, ``.dump`` ends with ``ROLLBACK``, which would undo everything and leave ``restored.db`` empty.

   On Windows, use the program from sqlite.org and go through a file instead of ``|``, because PowerShell can change letters like ``å`` on the way::

       sqlite3 sqlite.db ".output recovered.sql" ".recover"
       sqlite3 restored.db ".read recovered.sql"

5. Check that your events are in the new file. This prints how many there are::

       sqlite3 restored.db 'SELECT count(*) FROM events;'

   If it prints ``0`` or ``no such table``, the rebuild failed. Keep the original file.

   Then check that ActivityWatch can show them. This prints how many events belong to a bucket that is missing::

       sqlite3 restored.db "SELECT count(*) FROM events WHERE bucketrow NOT IN (SELECT id FROM buckets);"

   It should print ``0``. If it doesn't, the list of buckets was on a damaged page, and ActivityWatch would start without an error but not show those events.

   There is an exception in the classic Python server: automatic recovery can already have put the events into placeholder buckets named ``recovered-N``, with client ``sqlite-recover`` and unknown type and hostname. Then the missing-bucket count can be ``0`` even though Activity reports cannot find the original history. These placeholders retain salvaged event contents, not the original bucket identities. The copy commands below fill missing bucket rows; ``INSERT OR IGNORE`` cannot replace existing placeholders. If you have these placeholders, keep the current database and its ``.corrupt-*`` copies and ask for help before continuing. Do not replace placeholder rows or merge them with new watcher buckets on your own.

   If you have an older backup from this exact database's history, called ``backup.db`` here, take the list from there before you start ActivityWatch, and check again. A database from another installation is not interchangeable, even with matching bucket names or hostname: the internal numeric IDs can refer to different buckets, assigning recovered events to the wrong history. Do not copy bucket rows when you cannot establish that the backup belongs to the same database history::

       sqlite3 restored.db "ATTACH 'backup.db' AS old;" "INSERT OR IGNORE INTO buckets SELECT * FROM old.buckets;"

   If it complains about the number of columns, the copy is from an older version. Then name the columns that every version has::

       sqlite3 restored.db "ATTACH 'backup.db' AS old;" "INSERT OR IGNORE INTO buckets (id, name, type, client, hostname, created) SELECT id, name, type, client, hostname, created FROM old.buckets;"

   Without an older copy, or if the number still isn't ``0`` because the copy is older than some buckets, keep both ``restored.db`` and the original file: the events are still in them. In the classic version, use ``eventmodel``, ``bucket_id``, ``key`` and ``bucketmodel`` instead of ``events``, ``bucketrow``, ``id`` and ``buckets``. If you have to name the columns there, use exactly ``key, id, created, name, type, client, hostname`` in both places.

   For bucket rows restored from an older backup, metadata reflects that older backup. The explicit-column fallback above does not restore custom metadata in omitted columns. A partial backup may not describe buckets created after it; it cannot establish the identities of those events. Keep the originals even if some history becomes visible again.

6. ``.dump`` does not copy the schema version. Check it on the new file with ``sqlite3 restored.db 'PRAGMA user_version;'``, and if it prints ``0``, set it to the number from step 3::

       sqlite3 restored.db 'PRAGMA user_version = N;'

   Without this, aw-server-rust releases before the fix in `aw-server-rust#776 <https://github.com/ActivityWatch/aw-server-rust/pull/776>`_ re-run every migration on startup and crash with a duplicate-column error. Newer releases infer the version and log a warning, but setting it is harmless.

7. Move the damaged ``sqlite.db`` (and its ``-wal``/``-shm`` files) out of the way, rename ``restored.db`` to ``sqlite.db``, and start ActivityWatch again.

Recovery can be incomplete. A missing-bucket count of ``0`` or a successful ``PRAGMA integrity_check`` does not prove that events have the right bucket identities or that all history was recovered. After restarting, check the expected bucket names, hosts and historical date ranges before treating the result as recovered. Retain the original files and backups while anything is uncertain. Background and reports: `aw-server#89 <https://github.com/ActivityWatch/aw-server/issues/89>`_.

..
    What happens when my computer is off or asleep?
    ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

    If your computer is off or asleep, watchers will usually record nothing. i.e. one events ending (:code:`timestamp + duration`) will not match up with the following event's beginning (:code:`timestamp`).

Some events have 0 duration. What does this mean?
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

`Watchers` most commonly use a polling method called `heartbeats` in order to store information on the server.
Heartbeats are received regularly with some data, and when two consecutive heartbeats have identical data, they get merged and the duration of the new one becomes the time difference between the previous two.
Sometimes, a single heartbeat doesn't get a following event with identical data. It is then impossible to know the exact duration of that event, so the assumption about when it really started/ended will be postponed until the analysis stage (usually handled with :py:func:`flooding <aw_transform.flood>`).

The assumption could be made to consider all zero-duration events actually have a duration equal to the time of the next event, but all such assumptions are left to the analysis stage.
