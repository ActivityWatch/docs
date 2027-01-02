Directories
===========

Where things get stored depends on the platform you're using. All paths should follow standard directories on their platforms, and to accomplish this we use `platformdirs <https://pypi.org/project/platformdirs/>`_ in Python code and the `dirs <https://crates.io/crates/dirs/>`_ crate in Rust code.

Each ActivityWatch component stores its data in a subdirectory named after itself.

The paths below use ``aw-server-rust`` as an example component.

.. note::
    On Windows, Python components (``aw-server``, ``aw-qt``, ``aw-watcher-afk``, ``aw-watcher-window``, ...) use one extra ``activitywatch`` level, e.g. ``C:\Users\<USER>\AppData\Local\activitywatch\activitywatch\aw-server`` for data and ``...\Local\activitywatch\activitywatch\Logs\aw-watcher-window`` for logs. Rust components (``aw-server-rust``, ``aw-sync``) use the paths listed below; ``aw-tauri`` follows them for its own config and data since ``v0.14.1`` (`aw-tauri#280 <https://github.com/ActivityWatch/aw-tauri/pull/280>`_).

.. note::
    ``v0.14.0`` on Windows mistakenly stored ``aw-server-rust`` data and config, and ``aw-sync`` config, under ``AppData\Roaming`` (``%APPDATA%``) instead of ``AppData\Local`` (``%LOCALAPPDATA%``). ``v0.14.1`` fixes this and migrates automatically on startup:

    - If ``AppData\Local\activitywatch\aw-server-rust`` has no database yet, the ``Roaming`` folder is copied there, verified, and the original kept as ``aw-server-rust.migrated-<date>``. Nothing is deleted or overwritten. If a Python ``aw-server`` database exists, ``aw-server-rust`` also runs the import of it that ``v0.14.0`` skipped, once.
    - If ``AppData\Local`` already has a database (you used ActivityWatch before ``v0.14.0``), it stays in use and the ``Roaming`` folder is left untouched, with a warning in the log. Events recorded while running ``v0.14.0`` are in that ``Roaming`` database and are not merged automatically.
    - If the copy cannot be completed safely, the ``Roaming`` folder keeps being used and the migration is retried on the next start.

.. note::
    These paths are pinned by tests on every platform: ``tests/test_dirs_pinned.py`` in aw-core (Python), ``test_default_paths_are_pinned`` in aw-server-rust and aw-tauri, and ``test_legacy_dbfile_path_is_pinned`` in aw-server-rust (where the Python database is looked for when migrating). If you change a path, change this page and those tests together, and add a migration for existing installs.

.. _data-directory:

Data
----

This is where the SQLite database and other persistent data is stored.

- Windows: ``C:\Users\<USER>\AppData\Local\activitywatch\aw-server-rust``
- macOS: ``~/Library/Application Support/activitywatch/aw-server-rust``
- Linux: ``~/.local/share/activitywatch/aw-server-rust``

Which folder and file hold your history depends on the server you use:

- Classic app (``aw-qt``): ``peewee-sqlite.v2.db`` in the folder ``aw-server``, unless you :doc:`switched <migrating>` to ``aw-server-rust``.
- Tauri app, and ``aw-server-rust`` in the classic app: ``sqlite.db`` in the folder ``aw-server-rust``. The Tauri app has no database of its own in the ``aw-tauri`` folder.

.. _relocating-the-database:

Changing the database location
------------------------------

``aw-server-rust`` accepts ``--dbpath <file>`` to keep its SQLite database
somewhere else, for example on an external drive that you move between
machines::

    aw-server-rust --dbpath "E:\ActivityWatchData\sqlite.db"

The value is the path of the database **file**, not of a directory, and the
folder containing it must already exist. If either is wrong, the server
cannot open the database. It keeps running anyway, but the web UI shows no data
and the log says ``Failed to create datastore``.

The flag is only available on the command line: it is not a setting in the
config file or the web UI, and ``aw-qt`` starts the server without extra
arguments. The Tauri app embeds the server and has no equivalent option. Note
also that the classic app starts ``aw-server`` (the Python server) by default,
not ``aw-server-rust``. To use ``--dbpath`` with the classic app:

1. Quit ActivityWatch.
2. Stop ``aw-qt`` from starting a server of its own, otherwise two servers
   compete for port 5600. In ``aw-qt.toml`` (in the ``aw-qt``
   :ref:`config directory <config-directory>`), remove whichever server is listed
   in ``autostart_modules``: ``aw-server``, or ``aw-server-rust`` if you have
   :doc:`switched to it <migrating>`. Make sure the lines are uncommented. With
   the default watchers this gives::

       [aw-qt]
       autostart_modules = ["aw-watcher-afk", "aw-watcher-window"]

   The tray's **Modules** menu is not enough, as it only stops a server for the
   current session.
3. Create the destination folder and bring along any existing history (see
   below).
4. Start ``aw-server-rust`` with ``--dbpath`` yourself (a ``.bat`` file or
   shortcut works well), then start ActivityWatch.

Notes:

- A shared database is **not** syncing. Only one process may write to it at a
  time, so do not run ActivityWatch on two machines against the same database
  simultaneously. Do not put it on a network share either, since SQLite's
  write-ahead log does not work over network filesystems. To combine separate
  per-machine databases, use :doc:`syncing` instead.
- Installing ActivityWatch to a different drive and leaving the default data
  directory alone keeps the database on the system drive; the data directory is
  independent of the install location.
- ``aw-server`` (the Python server) has no ``--dbpath``; it only supports
  ``--profile`` to isolate a named instance under the default data directory.

Moving existing history
~~~~~~~~~~~~~~~~~~~~~~~

``--dbpath`` only selects which file to use. It does not move any data, and a
path where no file exists yet starts as an empty database.

- If your history is in ``aw-server-rust``: with the server stopped, copy
  ``sqlite.db`` from its :ref:`data directory <data-directory>` to the new
  folder, along with ``sqlite.db-wal`` and ``sqlite.db-shm`` if they exist.
- If your history is in ``aw-server`` (Python): add ``--import-legacy``
  (``v0.14.1`` or later) the first time you start with the new file. It imports
  buckets and events from the Python database in its default location. Web UI
  settings such as categories are not imported, so first export your categories
  under **Settings** and import them again afterwards.

.. _config-directory:

Config
------

Configuration files for each component.

- Windows: ``C:\Users\<USER>\AppData\Local\activitywatch\aw-server-rust``
- macOS: ``~/Library/Application Support/activitywatch/aw-server-rust``
- Linux: ``~/.config/activitywatch/aw-server-rust``, or the path defined by the :code:`$XDG_CONFIG_HOME` environment variable.

Other components have their own config directories, e.g. ``aw-server``, ``aw-watcher-afk``, ``aw-watcher-window``. On Windows these are one folder deeper: ``C:\Users\<USER>\AppData\Local\activitywatch\activitywatch\aw-server``.

.. _logs-directory:

Logs
----

- Windows: ``C:\Users\<USER>\AppData\Local\activitywatch\Logs\aw-server-rust``
- macOS: ``~/Library/Logs/activitywatch/aw-server-rust``
- Linux: ``~/.cache/activitywatch/log/aw-server-rust``

.. _cache-directory:

Cache
-----

- Windows: ``C:\Users\<USER>\AppData\Local\activitywatch\Cache\aw-server-rust``
- macOS: ``~/Library/Caches/activitywatch/aw-server-rust``
- Linux: ``~/.cache/activitywatch/aw-server-rust``

.. _profiles:

Profiles
--------

Starting with ``v0.14``, you can run named profiles. A profile is an isolated ActivityWatch instance with its own data, config, and logs, which can run at the same time as your normal instance. The ``default`` profile is the normal install, and ``testing`` is the profile used by the ``--testing`` flag (which runs on port 5666).

To start a profile, run ``aw-qt --profile <name>``. aw-qt passes the profile on to the modules it starts through the ``AW_PROFILE`` environment variable. When starting modules separately, set ``AW_PROFILE=<name>`` for each of them; ``aw-server``, ``aw-server-rust``, and ``aw-sync`` also accept ``--profile <name>``.

For a profile other than ``default``, every directory above uses ``activitywatch-<name>`` in place of ``activitywatch``. For example, the Linux data directory for a profile named ``research`` is ``~/.local/share/activitywatch-research/aw-server-rust``.

Profile names must be lowercase letters, digits, ``-`` or ``_`` (starting with a letter or digit), and at most 32 characters.

.. note::
    A named profile uses port 5600 unless configured otherwise, which collides with your default instance. Set a different ``port`` in that profile's server and ``aw-client`` config files (see :doc:`configuration`) before running both at once.
