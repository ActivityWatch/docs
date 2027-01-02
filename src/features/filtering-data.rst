Filtering data
==============

ActivityWatch was born out of a frustration with the privacy issues of existing life logging solutions.
We feel that it's important that some things that are exceptionally sensitive shouldn't be logged at all.
This way the cost of data breach is bounded, and the barrier to sharing your own data will hopefully become smaller.

There is no perfect filter, since what someone considers exceptionally sensitive might not be for someone else. These are the ways to keep something out, or to get it out afterwards.

Leave out window titles or apps
-------------------------------

``aw-watcher-window`` can leave out windows before anything is stored. This works with both :doc:`servers <../server-compare>`. Open the config folder from the tray menu, then ``aw-watcher-window/aw-watcher-window.toml``, and set what you need:

.. code-block:: toml

    [aw-watcher-window]
    exclude_titles = ["private browsing", "inprivate", "my bank"]
    exclude_apps = ["KeePassXC"]

- ``exclude_titles``: a window whose title matches one of these is stored with the title ``excluded``. The app name is kept.
- ``exclude_apps``: a window of an app that matches one of these is not stored at all.
- ``exclude_title = true``: no window title is stored, only app names. The browser extension doesn't read this file: it still stores the title and address of each page, unless you turn it off or remove it.

The file already has the heading ``[aw-watcher-window]`` and these lines, with a ``#`` in front. Change them there and remove the ``#``. If a line is missing, because the file is from an older version, add it below the heading. Don't add the heading a second time: the watcher can't start with it.

Upper and lower case don't matter, and a part of the name is enough. The entries are regular expressions, so put a backslash before characters like ``+``, ``*``, ``(`` and ``)``, and use single quotes: ``exclude_apps = ['notepad\+\+']``.

Restart ActivityWatch afterwards. If it then says "Module aw-watcher-window quit unexpectedly", it can't read the file, and **no windows are recorded** until you correct it.

To leave out the lock screen, add ``loginwindow`` (macOS) or ``LockApp`` (Windows) to the same list: ``exclude_apps = ["KeePassXC", "LockApp"]``. Don't write a second ``exclude_apps`` line, the watcher can't start with that either.

On Linux with Wayland, and in the Tauri app on Linux, ``aw-awatcher`` records the windows instead and doesn't read this file; see `its own filters <https://github.com/2e3s/awatcher#filters>`_.

Hide something, but keep recording it
-------------------------------------

To keep an app out of the charts only, make a :doc:`category <categorization>` for it. Then open **Activity → Filters** and choose it under **Hide categories**. It is left out of the lists and the total time, on every day you look at, until you remove it there.

.. _privacy-filters:

Privacy filters in the web interface
------------------------------------

Under **Settings → Privacy** you can write rules that drop an event, or replace a part of it, before the server stores it. They apply to every watcher, including the browser extension. The page shows an example to start from.

.. warning::
    In v0.14.5, only ``aw-server-rust`` applies these rules: the server in the Tauri app, and the one you can :doc:`switch to <../migrating>` in the classic app. The classic app's default server, ``aw-server``, saves the rules but **still stores everything**. Use the options of ``aw-watcher-window`` above there.

The rules only affect new events. What was stored before stays until you delete it.

Private browser windows
-----------------------

Browsers don't run extensions in private windows unless you allow it, so the browser extension doesn't see them. The window watcher still records the title of the window, and that contains the title of the page. How to keep it out depends on the browser:

- **Firefox** writes "Private Browsing" into the title of a private window, in the language of the browser. **Edge** writes "[InPrivate]". Both can be excluded with ``exclude_titles`` as shown above.
- **Chrome** on Windows and Linux doesn't mark the title, so no rule can tell a private window from a normal one. ``"incognito"`` matches only the empty new tab, not the pages you open. Give the window a fixed name instead, see below.
- **Chrome on macOS**: nothing to do, ``aw-watcher-window`` recognizes private windows and stores neither the app nor the title.
- **Safari**: private windows can't be recognized.

To give private windows in Chrome a fixed name, open them from a shortcut with two options. On Windows, copy your Chrome shortcut, open its **Properties**, and add this at the end of **Target**, after a space:

.. code-block:: none

    --incognito --window-name="Private window"

On Linux, the command is ``google-chrome --incognito --window-name="Private window"``.

ActivityWatch then stores the title "Private window", whatever page is open. This works while other Chrome windows are open, too. Only that window has the name: one that you open with :kbd:`Ctrl+Shift+N` is recorded with its page titles.

To check your browser, open a page in a private window, wait a few seconds, and look at the **Timeline**.

Remove what is already stored
-----------------------------

- Open **Data** in the web interface, open the bucket, and edit or delete single events. Deleting a bucket there removes all its events.
- For many events, use the script `redact_sensitive.py <https://github.com/ActivityWatch/aw-client/blob/master/examples/redact_sensitive.py>`__. It replaces text with ``REDACTED`` and keeps the times. It needs Python and ``pip install aw-client``, and ActivityWatch has to be running. If ``pip`` answers ``externally-managed-environment``, as on newer Debian, Ubuntu and Fedora, run ``python3 -m venv aw-venv`` and ``source aw-venv/bin/activate`` first, and stay in that terminal. It asks what to look for and only shows what it would change; add ``--wet`` to make the changes. Export your data first.

To remove **all window titles and web addresses** but keep the apps and their times, first stop recording new ones: set ``exclude_title = true`` as described above, and turn off or remove the browser extension. With ``aw-awatcher``, use its own filters. Open the link to the script, download the file with the button at the top right, and go to the folder where you saved it in a terminal, for example with ``cd Downloads``. If you needed ``aw-venv`` above, use the terminal in which you activated it.

This can't be undone, so :doc:`export your data <exporting-data>` first. To see what would change, leave out ``--wet``. Then run:

.. code-block:: none

    python3 redact_sensitive.py --field title --field url --wet

Answer ``*`` (all buckets), ``regex`` and ``.`` (any text), press Enter, and answer ``y`` for each bucket. On Windows, write ``py`` instead of ``python3``. A long history takes a while: several thousand events a minute.

The old text can still be in the database file afterwards. The next section says how to remove it there, too.

.. _deleted-text-on-disk:

Remove deleted text from the disk, too
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

What you delete or replace is gone from the web interface at once. In v0.14.6 and earlier, its text can still be found in the database file with a text editor, until new events happen to overwrite it. Updating ActivityWatch doesn't remove it either. If it has to be gone:

1. Delete the events or buckets, or replace their text, as described above, then quit ActivityWatch from the tray icon.
2. Get the ``sqlite3`` program from `sqlite.org <https://sqlite.org/download.html>`__ ("Precompiled Binaries", ``sqlite-tools``).
3. In the :ref:`data directory <data-directory>`, open a terminal in the folder of your server and rewrite the database file.

   Classic version, folder ``aw-server``::

       sqlite3 peewee-sqlite.v2.db VACUUM

   Tauri version, or if you :doc:`switched <../migrating>` to ``aw-server-rust``, folder ``aw-server-rust``::

       sqlite3 sqlite.db VACUUM

   Check that the file is there first: with a wrong name or in the wrong folder, ``sqlite3`` makes a new, empty file and prints no error. On Windows, put ``sqlite3.exe`` into the same folder and write ``.\sqlite3`` instead of ``sqlite3``. Your other events stay. While it runs, it can need up to twice the size of the file as free space.
4. The watchers keep copies of what they have sent. Delete the folder ``queued`` in ``aw-client``, which is in the data directory as well. The watchers make a new one. Only what they hadn't sent yet is lost, normally a few seconds.

Exports, backups, and copies on other computers are not changed by this.

For a short break, you can also :doc:`pause logging <pausing-logging>`.
