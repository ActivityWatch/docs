*********
Migrating
*********

In some cases, such as in an upgrade, ActivityWatch needs to migrate data. Usually this is nothing you should have to think about, but in some cases it is useful to know what happens and what you can do when things go wrong.

Migrating to aw-server-rust
===========================

In an upcoming version, ActivityWatch will switch the default server implementation from aw-server (hereafter aw-server-python for clarity) to aw-server-rust. The reason for this is that aw-server-rust has far superior performance, and has almost full feature parity with aw-server-python (see `server comparison`).


Using aw-server-rust by default
-------------------------------

To set aw-server-rust to be automatically started instead of aw-server-python, you need to go into the `Configuration` file ``aw-qt.toml`` (located in the config :doc:`directories`) and set it to the following:

.. code-block::

    [aw-qt]
    autostart_modules = ["aw-server-rust", "aw-watcher-afk", "aw-watcher-window"]

Make sure you've uncommented the lines, as otherwise they won't be read.

Now you should be able to just restart aw-qt, wait for the initial import from aw-server-python to happen (might take a few minutes, depending on db size), and then you should be good to go!


Importing from aw-server-python
-------------------------------

On aw-server-rust startup, if no database already exists, it will automatically look for an aw-server-python database (only the default peewee datastore supported) and import it into the new database. This can cause some slowness on first startup, especially if you have a large aw-server-python database.

The automatic import only runs when the aw-server-rust database is first created. If you've ran aw-server-rust before (for example, tried it and switched back to aw-server-python), the import will not run again, and data recorded by aw-server-python since then will be missing from aw-server-rust. The server log says so on startup ("Datastore was already initialized, skipping legacy import").

The same happens if the first import is cut off, for example by a shutdown, a crash or a full disk. As of v0.14.5 the next start does not try again, and the web UI shows an empty or incomplete history without saying why. Your old database is not changed, so free up disk space if needed and run the import by hand (see `Running the import manually`_). This applies to the Tauri app too: it has no ``--import-legacy`` option of its own, but it uses the same database, so quit it and run ``aw-server-rust --import-legacy`` from the classic download.

.. _settings-and-categories-are-not-imported:

Settings and categories
^^^^^^^^^^^^^^^^^^^^^^^

As of v0.14.5 the import only carries over buckets and events. The settings of the web UI, which include your categories (the ``classes`` setting), the start of day and week, and the landing page, are not imported: aw-server-rust starts with the defaults. The server log does not mention this.

Newer development builds also import the Python server's ``settings.json`` after a successful legacy database import, but only if the Rust datastore has no settings of its own. This applies to the Tauri app when it includes that server change. It does not backfill settings in an already-migrated datastore that has its own settings. Upgrading alone will not bring those settings back, and re-running ``--import-legacy`` does not replace existing settings either.

A custom port set in ``aw-server.toml`` is not taken over either: aw-server-rust and the Tauri app listen on 5600 until you set ``port`` in their own ``config.toml`` (in the ``aw-server-rust`` or ``aw-tauri`` folder of the config :doc:`directories`). Watchers and extensions that point at your old port record nothing until then.

To restore categories deliberately, export them from the old server (Settings, "Categorization": Export), then Import on the new server. First export the new server's categories too, so you can undo the replacement. Category import is a choice to replace categories; it does not restore other settings, such as privacy filters. Reapply those separately in Settings.

Alternatively, the following Python 3 example restores only settings that are missing from the new server. Review the old ``settings.json`` first, removing any keys you do not want to restore from a copy of the file, and point ``source`` at that copy. The example uses the Linux config :doc:`directories`; adjust the path and port for your installation. It saves the new server's current settings to a private backup file in the working directory before writing anything. Existing keys, including keys whose value is ``null``, are left alone. If any category key already exists, all category keys are left alone to avoid mixing two category configurations.

Keep the new server running, but close its settings editors, including any native dashboard, and avoid other clients changing settings until the copy finishes. The API has separate reads and writes, not an atomic "write only if missing" operation. A concurrent writer could otherwise be overwritten. If a request fails, the command stops; earlier successful writes remain. Keep both the source and backup files, and check Settings afterwards. For servers with API-key authentication enabled, see :doc:`security` before making API requests.

.. code-block:: sh

    python3 - <<'PY'
    import json
    import os
    from pathlib import Path
    import tempfile
    from urllib.parse import quote
    from urllib.request import build_opener, ProxyHandler, Request

    source = Path("~/.config/activitywatch/aw-server/settings.json").expanduser()
    base = "http://127.0.0.1:5600/api/0/settings"
    http = build_opener(ProxyHandler({}))  # local settings never use an HTTP proxy
    old = json.loads(source.read_text())
    with http.open(base, timeout=10) as response:
        current = json.load(response)
    if not isinstance(old, dict) or not isinstance(current, dict):
        raise ValueError("Both settings documents must be JSON objects")
    fd, backup = tempfile.mkstemp(prefix="aw-settings-before-", suffix=".json", dir=".")
    with os.fdopen(fd, "w") as output:
        json.dump(current, output, indent=2)
    print("Current settings backed up to", backup)
    category_keys = {"classes", "category_sets", "active_set_ids"}
    keep_categories = bool(category_keys.intersection(current))
    for key, value in old.items():
        if key in current or (key in category_keys and keep_categories):
            print("Kept existing setting:", key)
            continue
        request = Request(
            base + "/" + quote(key, safe=""),
            data=json.dumps(value).encode(),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with http.open(request, timeout=10):
            pass
        print("Restored missing setting:", key)
    PY

Running the import manually
^^^^^^^^^^^^^^^^^^^^^^^^^^^

ActivityWatch v0.14.1 and newer can re-run the import explicitly. Stop the running aw-server-rust (e.g. quit aw-qt), then start it once with ``--import-legacy``:

.. code-block:: sh

    aw-server-rust --import-legacy

(The binary is named ``aw-server`` if you built aw-server-rust from source.)

The import is idempotent: buckets that already exist in aw-server-rust only get the events they're missing, so running it more than once does not create duplicates. Once it's done you can restart ActivityWatch normally.

By default the legacy database is looked up at ``<data dir>/activitywatch/aw-server/peewee-sqlite.v2.db`` (see :doc:`directories`). If yours is somewhere else, point to it with ``--legacy-dbpath``:

.. code-block:: sh

    aw-server-rust --import-legacy --legacy-dbpath /path/to/peewee-sqlite.v2.db

Setting a custom ``--dbpath`` disables the automatic import; add ``--import-legacy`` to run it anyway.

On v0.14.0 and older, which lack ``--import-legacy``, you can retrigger the import by stopping aw-server-rust, moving/removing your aw-server-rust database file, and then starting aw-server-rust again.

Another option for migrating is to use the "Export all"/"Import all" buttons under the "Raw data" menu in the web UI. This should work with all datastores in aw-server-python.

.. note::
    To import an aw-server-rust export into aw-server-python, see `Going back to aw-server-python`_.

Going back to aw-server-python
------------------------------

aw-server-python does not read the aw-server-rust database. After switching back you see your history up to the switch, and nothing recorded with aw-server-rust.

To take the newer data with you, use "Export all buckets as JSON" while aw-server-rust is running, and "Import buckets" in aw-server-python. As of v0.14.5, aw-server-python refuses the whole file if any bucket in it already exists. To import it anyway:

1. If you used aw-server-python again after an earlier try of aw-server-rust, first stop aw-server-rust, run ``aw-server-rust --import-legacy`` once (see `Running the import manually`_), start it and export again. Otherwise what aw-server-python recorded in between is missing from the export, and step 4 deletes its only copy.
2. Keep the exported file, and copy the ``aw-server`` folder of the data :doc:`directories` somewhere safe.
3. Check that the export is complete: it has every bucket you want to keep, including your history from before the switch.
4. In aw-server-python, delete the buckets that are also in the export.
5. Import the file.


Database schema migrations
==========================

Between versions aw-server-rust might run migrations that upgrade the database schema. These should always go as planned (if not, file an issue), but may mean that you can't downgrade to an older version.


.. _removed-sqlite-storage:

Moving away from the ``sqlite`` storage of aw-server-python
===========================================================

Until v0.14.5, aw-server-python could be set to ``storage = "sqlite"``. That option stopped working in v0.12.2: the server started, but every request failed and nothing was recorded. To record again, set ``storage = "peewee"`` in ``aw-server/aw-server.toml`` (see :doc:`configuration`) and restart ActivityWatch.

Events you recorded with ``sqlite`` in v0.12.1 or older are still in ``sqlite.v1.db``, in the ``aw-server`` folder of the :ref:`data directory <data-directory>`. If you never used the option with those versions, there is nothing to move. Otherwise, add them to your current history with the ``sqlite3`` command-line tool:

1. Start ActivityWatch once with ``storage = "peewee"``, then quit it.
2. Back up the ``aw-server`` folder of the data directory.
3. In that folder, save this as ``merge.sql``:

   .. code-block:: sql

       ATTACH 'sqlite.v1.db' AS old;
       BEGIN;
       INSERT INTO bucketmodel (id, created, name, type, client, hostname, datastr)
         SELECT id, created, name, type, client, hostname, datastr FROM old.buckets
         WHERE id NOT IN (SELECT id FROM bucketmodel);
       CREATE TEMP TABLE moved AS
         SELECT new.key AS bucket_id,
                strftime('%Y-%m-%d %H:%M:%S', us / 1000000, 'unixepoch')
                  || CASE WHEN us % 1000000 THEN printf('.%06d', us % 1000000) ELSE '' END
                  || '+00:00' AS timestamp,
                e.duration, e.datastr
         FROM (SELECT bucketrow, datastr, CAST(round(starttime) AS INTEGER) AS us,
                      (endtime - starttime) / 1000000.0 AS duration FROM old.events) AS e
         JOIN old.buckets AS b ON b.rowid = e.bucketrow
         JOIN bucketmodel AS new ON new.id = b.id;
       INSERT INTO eventmodel (bucket_id, timestamp, duration, datastr)
         SELECT bucket_id, timestamp, duration, datastr FROM moved
         WHERE NOT EXISTS (SELECT 1 FROM eventmodel AS e
                           WHERE e.bucket_id = moved.bucket_id AND e.timestamp = moved.timestamp);
       COMMIT;

4. Run it, then start ActivityWatch again::

       sqlite3 -bail peewee-sqlite.v2.db ".read merge.sql"

Events that are already in your current history are skipped, so running it twice does no harm. If both databases hold an event at the same time in the same bucket, the one already in your history is kept, and the old one is left out rather than added as an overlapping copy. The events in ``sqlite.v1.db`` stay where they are.
