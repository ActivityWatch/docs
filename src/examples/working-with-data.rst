Working with ActivityWatch Data
===============================

This guide covers how to retrieve and work with your ActivityWatch data, from simple exports to advanced custom analysis.

Most users will want to start with canonical events, which provide processed, meaningful activity data using the same logic as the web UI.

If you want to use this data with an AI assistant, see :doc:`agents-and-ai` for
privacy-first workflows that aggregate and review data before model access.

.. contents:: 
   :local:


Getting Started: Canonical Events
----------------------------------

**Canonical events** are processed activity data that combine raw events from multiple sources (window tracking, AFK detection, etc.) into meaningful activity summaries. This is what the ActivityWatch web UI uses and what most users should start with.

The canonical query automatically handles:

* AFK detection from multiple sources (keyboard/mouse, audio, custom patterns)
* Multi-device activity merging with priority handling  
* Event categorization using your configured rules
* Activity summarization and time calculations

Python Implementation
~~~~~~~~~~~~~~~~~~~~~

The easiest way to get canonical events is using the Python client:

.. code-block:: python

    import socket
    from datetime import datetime, timedelta

    from aw_client import ActivityWatchClient
    from aw_client.queries import DesktopQueryParams, canonicalEvents

    # Connect to ActivityWatch (use testing=True for safety during development)
    client = ActivityWatchClient("my-analysis", testing=False)

    # Get canonical events for today
    start = datetime.now().astimezone().replace(hour=0, minute=0, second=0, microsecond=0)
    end = start + timedelta(days=1)

    # With the browser extension, a video or call in the browser counts as active time, too
    hostname = socket.gethostname()
    browsers = [
        bucket["id"]
        for bucket in client.get_buckets().values()
        if bucket["type"] == "web.tab.current" and bucket["hostname"] == hostname
    ]

    # canonicalEvents builds the query the web UI uses; the server runs it
    query = canonicalEvents(
        DesktopQueryParams(
            bid_window=f"aw-watcher-window_{hostname}",
            bid_afk=f"aw-watcher-afk_{hostname}",
            bid_browsers=browsers,
        )
    )
    events = client.query(f"{query}\nRETURN = events;", [(start, end)])[0]

    # events now contains categorized activity data with durations
    for event in events:
        print(f"{event['data']['app']}: {event['duration']:.0f} seconds")

If this stops with ``TypeError: 'NoneType' object is not iterable``, you have never saved any categories,
which version 0.5.15 of ``aw-client`` can't handle. In the web UI, go to **Settings → Categorization**, click
**Restore defaults** and then **Save**. (**Save** alone stays grey until something has changed.)

That version also doesn't know the app names of all browsers, for example Brave on Linux and macOS and Edge on Linux.
There, sound in the browser is not counted. :ref:`active-time` has a query that you can adapt to any browser.

Time Spent in a Category
~~~~~~~~~~~~~~~~~~~~~~~~

Each of these events has its category in ``$category``, as a list from the top category down, for example
``["Work", "Programming"]``. To get the total for a category with everything below it, add this to the
script above:

.. code-block:: python

    category = ["Work"]
    seconds = sum(
        event["duration"]
        for event in events
        if event["data"]["$category"][: len(category)] == category
    )
    print(f"{' > '.join(category)}: {seconds / 3600:.2f} hours")

For a subcategory, write the whole path: ``["Media", "Games"]``.

Reference Implementations
~~~~~~~~~~~~~~~~~~~~~~~~~

For more advanced usage, see the actual canonical query implementations:

* `Python canonical queries <https://github.com/ActivityWatch/aw-client/blob/master/aw_client/queries.py>`_ - Production-ready functions
* `Web UI implementation <https://github.com/ActivityWatch/aw-webui/blob/master/src/queries.ts>`_ - TypeScript version used by the interface
* `Query examples <https://github.com/ActivityWatch/aw-webui/blob/master/test/unit/__snapshots__/queriesSnapshot.test.node.ts.snap>`_ - Human-readable query snapshots


Comprehensive Examples
-----------------------

The `aw-client repository <https://github.com/ActivityWatch/aw-client/tree/master/examples>`_ contains comprehensive, safe examples for working with ActivityWatch data:

**Getting Started:**
    * `time_spent_today.py <https://github.com/ActivityWatch/aw-client/blob/master/examples/time_spent_today.py>`_ - Prints how long you were active today, since midnight
    * `load_dataframe.py <https://github.com/ActivityWatch/aw-client/blob/master/examples/load_dataframe.py>`_ - Load data into pandas for analysis

**Advanced Analysis:**
    * `working_hours.py <https://github.com/ActivityWatch/aw-client/blob/master/examples/working_hours.py>`_ - Complex analysis using canonical queries
    * `suggest_categories.py <https://github.com/ActivityWatch/aw-client/blob/master/examples/suggest_categories.py>`_ - AI-powered category suggestions

**Data Management:**
    * `redact_sensitive.py <https://github.com/ActivityWatch/aw-client/blob/master/examples/redact_sensitive.py>`_ - Safely redact sensitive data (dry-run by default)
    * `merge_buckets.py <https://github.com/ActivityWatch/aw-client/blob/master/examples/merge_buckets.py>`_ - Combine data from multiple buckets

.. note::
    These examples follow best practices including safety checks, dry-run modes, and comprehensive error handling.


Custom Queries
--------------

For specialized analysis beyond canonical events, you can write custom queries using ActivityWatch's query language.

Query Language Basics
~~~~~~~~~~~~~~~~~~~~~~

Queries use a simple scripting language for server-side data processing.
Before running this example, replace both sample bucket IDs with the full window and AFK bucket IDs
for the same device (listed on the web UI's Raw Data page).
This one gets the window events, keeps only the periods where you were not AFK,
groups them by application and sorts them by time spent:

.. code-block:: javascript

    events = query_bucket("aw-watcher-window_hostname");
    afk_events = query_bucket("aw-watcher-afk_hostname");
    not_afk = filter_keyvals(afk_events, "status", ["not-afk"]);
    events = filter_period_intersect(events, not_afk);
    events = merge_events_by_keys(events, ["app"]);
    RETURN = sort_by_duration(events);

"Not AFK" means that you used the keyboard or mouse. A video or call that you followed without touching them is
missing here, although the Activity page counts it. :ref:`active-time` shows how to include it.

.. note::
    Query statements must not contain ``//`` comments: both servers reject them with a ``400`` parse error.
    The Python aw-server accepts no comments at all, and aw-server-rust accepts only ``#`` comments.

Key Transform Functions
~~~~~~~~~~~~~~~~~~~~~~~

Common query functions include:

* ``query_bucket(bucket_id)`` - Get events from a bucket
* ``filter_keyvals(events, key, values)`` - Keep events whose value is exactly one of ``values``
* ``filter_period_intersect(events1, events2)`` - Only keep overlapping time periods
* ``merge_events_by_keys(events, keys)`` - Group events by specified keys
* ``categorize(events, categories)`` - Apply category rules
* ``sort_by_duration(events)`` - Sort by time spent

Magic Variables
~~~~~~~~~~~~~~~

* ``__CATEGORIES__`` - Your configured categorization rules. Only the web UI's Query page substitutes this
  variable. Sent to ``/api/0/query/`` directly (for example via ``aw-client``), it fails with an
  undefined-variable error, so pass the category rules to ``categorize`` yourself.
* ``find_bucket(pattern)`` - A server-side function that returns the first bucket id matching a pattern.
  With data from several computers, name the one you mean: ``find_bucket("aw-watcher-window_", "my-laptop")``.

Example that gives the time spent in each category (run it from the web UI's Query page):

.. code-block:: javascript

    events = flood(query_bucket(find_bucket("aw-watcher-window_")));
    not_afk = flood(query_bucket(find_bucket("aw-watcher-afk_")));
    not_afk = filter_keyvals(not_afk, "status", ["not-afk"]);
    events = filter_period_intersect(events, not_afk);
    events = categorize(events, __CATEGORIES__);
    events = merge_events_by_keys(events, ["$category"]);
    RETURN = sort_by_duration(events);

Each row is one category, and subcategories have rows of their own. The app and title in a row belong to
just one of its events.

To keep only some categories, use ``filter_keyvals`` **and list every subcategory**. It compares the whole
path, so ``[["Comms"]]`` alone leaves out ``Comms > Email`` without a warning:

.. code-block:: javascript

    events = flood(query_bucket(find_bucket("aw-watcher-window_")));
    not_afk = flood(query_bucket(find_bucket("aw-watcher-afk_")));
    not_afk = filter_keyvals(not_afk, "status", ["not-afk"]);
    events = filter_period_intersect(events, not_afk);
    events = categorize(events, __CATEGORIES__);
    events = filter_keyvals(events, "$category", [["Comms"], ["Comms", "IM"], ["Comms", "Email"]]);
    RETURN = sum_durations(events);

The result is a number of seconds, shown under **Raw JSON**.

.. note::
    Categorize window events, not AFK events. Category rules look at the app and the title, which
    AFK events don't have, so a query for a category finds nothing in them.

Query Examples
~~~~~~~~~~~~~~

**Minimal example** - Get events from a bucket:

.. code-block:: javascript

    events = query_bucket("my_bucket");
    RETURN = events;

**Hierarchy example** - Create app→title hierarchy:

.. code-block:: javascript

    events = query_bucket("my_bucket");
    events = merge_events_by_keys(events, ["app", "title"]);
    RETURN = events;

.. _active-time:

Active Time, as on the Activity Page
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The Activity page adds two kinds of time in which you touched neither keyboard nor mouse: when the browser in
front played sound (this needs the :doc:`browser extension </watchers>`), and when an app was in front that you
set as always active. This query does the first, for Firefox. You can run it on the web UI's Query page:

.. code-block:: javascript

    windows = flood(query_bucket(find_bucket("aw-watcher-window_")));
    active = flood(query_bucket(find_bucket("aw-watcher-afk_")));
    active = filter_keyvals(active, "status", ["not-afk"]);

    sound = flood(query_bucket(find_bucket("aw-watcher-web-firefox")));
    sound = filter_keyvals(sound, "audible", [true]);
    front = filter_keyvals_regex(windows, "app", "(?i)firefox");
    sound = filter_period_intersect(sound, front);
    active = period_union(active, sound);

    RETURN = sum_durations(active);

The result is a number of seconds. (Older versions show it only after you choose **Raw JSON** below the query.)
Music behind another window doesn't count; the two lines with ``front`` see to that.

* **Another browser:** change the bucket and the app name. For several browsers, repeat the five lines in the
  middle for each. A bucket that doesn't exist stops the query with an error, so a program has to ask
  ``/api/0/buckets/`` first. The :ref:`sample page <own-page>` below does that, and has the app names of six browsers.
* **Several computers:** if the server has data from more than one, add the computer's name to all three
  ``find_bucket`` calls, like ``find_bucket("aw-watcher-window_", "my-laptop")``. Otherwise the query can mix them.
* **Always active apps:** add these lines before ``RETURN``, with your own pattern instead of ``zoom``:

  .. code-block:: javascript

      always = filter_keyvals_regex(windows, "app", "(?i)zoom");
      active = period_union(active, always);

* **Time per app:** to get the apps instead of the total, replace the last line:

  .. code-block:: javascript

      events = filter_period_intersect(windows, active);
      events = merge_events_by_keys(events, ["app"]);
      RETURN = sort_by_duration(events);

On the Activity page a day starts at 04:00, unless you changed that in the settings. Compare the same hours.

**Practical Python example** - The `query_client.py <https://github.com/ActivityWatch/docs/blob/master/src/examples/query_client.py>`_ file demonstrates:

* Creating test buckets and data
* Writing queries with transformations  
* Using merge_events_by_keys for grouping
* Time period filtering
* Safe cleanup with testing mode

Complete Example
~~~~~~~~~~~~~~~~

Here's a complete custom query for analyzing productivity. It counts only active (not-AFK) time,
applies your categories, keeps ``Work`` with its subcategories (these are the default ones, put in your own),
and groups by application.
Because it uses ``__CATEGORIES__``, run it from the web UI's Query page:

.. code-block:: javascript

    events = flood(query_bucket(find_bucket("aw-watcher-window_")));
    not_afk = flood(query_bucket(find_bucket("aw-watcher-afk_")));
    not_afk = filter_keyvals(not_afk, "status", ["not-afk"]);
    events = filter_period_intersect(events, not_afk);
    events = categorize(events, __CATEGORIES__);
    events = filter_keyvals(events, "$category", [
        ["Work"],
        ["Work", "Programming"],
        ["Work", "Programming", "ActivityWatch"],
        ["Work", "Image"],
        ["Work", "Video"],
        ["Work", "Audio"],
        ["Work", "3D"]
    ]);
    events = merge_events_by_keys(events, ["app"]);
    RETURN = sort_by_duration(events);

For more transform functions, see the API reference for :py:mod:`aw_transform` and :py:mod:`aw_query`.
The Rust server brings its own version of them, listed in `functions.rs <https://github.com/ActivityWatch/aw-server-rust/blob/master/aw-query/src/functions.rs>`_.


Raw Events (Advanced)
----------------------

For maximum flexibility, you can work directly with raw events from buckets. This is useful for:

* Custom analysis requiring full event details
* Building your own processing pipeline  
* Using the aw-analysis library directly

.. warning::
    Working with raw events requires more care:
    
    * Always test with ``testing=True`` first
    * Back up your data before any modifications
    * Use dry-run modes for destructive operations
    * Raw events don't include AFK filtering or categorization

Basic Raw Event Access
~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: python

    from aw_client import ActivityWatchClient
    
    client = ActivityWatchClient("my-app", testing=True)  # Safe mode
    
    # Get buckets
    buckets = client.get_buckets()
    print("Available buckets:", list(buckets.keys()))
    
    # Get raw events from a bucket
    bucket_id = "aw-watcher-window_" + client.client_hostname
    events = client.get_events(bucket_id, limit=100)
    
    # Process events manually
    for event in events:
        print(f"Time: {event.timestamp}, Duration: {event.duration}")
        print(f"Data: {event.data}")


.. _change-events:

Changing Events
---------------

To change an event, get it from the server, edit it, and give it back to ``insert_event``. It still has its ``id``,
so it replaces the old one. **Export your data first**: there is no undo.

This changes a word in the titles of the last 1,000 window events:

.. code-block:: python

    from aw_client import ActivityWatchClient

    client = ActivityWatchClient("my-title-editor")
    bucket_id = "aw-watcher-window_" + client.client_hostname

    for event in client.get_events(bucket_id, limit=1000):
        title = event.data.get("title", "")
        if "Project X" in title:
            event.data["title"] = title.replace("Project X", "Work")
            client.insert_event(bucket_id, event)

If the window is still open, ActivityWatch goes on recording it with its old title. Run the script again later.

Start and Stop a Stopwatch
~~~~~~~~~~~~~~~~~~~~~~~~~~

A running stopwatch is an event with ``"running": true`` in the bucket ``aw-stopwatch``. To stop it, change that
same event: set ``running`` to ``false`` and ``duration`` to the time since it started. Sending a new event
with ``"running": false`` doesn't stop anything; it adds an entry without a label.

.. literalinclude:: stopwatch.py
    :language: python

Timers that you start this way can be stopped on the Stopwatch page, and the other way around. Reload the page
to see what the script did.

.. note::
    Give each of your programs its own name in ``ActivityWatchClient("...")``. While one is running, a second one
    with the same name stops with "Another instance is already running, quitting."

.. _own-page:

A Page of Your Own
------------------

You can build an HTML page that shows your ActivityWatch data the way you want it. Let ActivityWatch itself serve the page: then the page may ask for your data, and there is nothing to set up for CORS. Opened with a double-click or from another local server, the same page gets "blocked by CORS policy" or "Failed to fetch".

1. Make a folder, for example ``mypage``, and save this file in it as ``index.html``: :download:`index.html <mypage/index.html>`. It lists the time per app.

2. Tell the server where the folder is, in its config file (see :ref:`where to find it <config-directory>`). Write the full path, in single quotes. The folder has to exist.

   With aw-server-python, which the standard version uses, in ``aw-server/aw-server.toml``:

   .. code-block:: toml

      [server.custom_static]
      mypage = '/Users/me/mypage'

   With aw-server-rust, which the Tauri version uses, in ``aw-server-rust/config.toml``:

   .. code-block:: toml

      [custom_static]
      mypage = '/Users/me/mypage'

   On Windows the path looks like ``'C:\Users\me\mypage'``. Put the section at the end of the file: a setting such as ``port`` or ``cors`` that comes after it would count as part of it, and the server may not start. If the file already has an active line with the same ``[...]``, add yours below it instead of writing the section twice.

3. Restart ActivityWatch and open http://localhost:5600/pages/mypage/. After a change to the page, reloading it is enough.

To see the page on the dashboard, open Activity, click *Edit view*, then *Add visualization*, and choose *Custom Visualization* from the menu of the new box. Replace the watcher name with ``mypage`` and save the view. The dashboard then tells the page which computer and which day to show. The box is small, so scroll in it to see the rest of a longer page.

This is the whole file, to change as you like:

.. literalinclude:: mypage/index.html
   :language: html

If you have set an :doc:`API key </security>`, the page also has to send the header ``Authorization: Bearer <your key>``.

.. note::

   If you only want to see what another watcher recorded, such as the artists from aw-watcher-spotify, you don't need a page: add the visualization *Top Bucket Data*, and choose the bucket and the field.

.. _screenshot-page:

Look Through Screenshots of Your Day
------------------------------------

ActivityWatch takes no screenshots itself, but there are watchers that do, for example :gh:`InertialG/aw-watcher-screenshot` (Windows, macOS, Linux). They save the pictures in a folder, and the Timeline shows only the file names. This page shows the pictures of a day with a slider, and above each one the time and the window that was open.

1. Set up the watcher. For the one above, download it from its releases page, save its ``config.toml.example`` as ``config.toml`` next to it, and change these lines:

   .. code-block:: toml

      [trigger]
      interval_secs = 15          # look at the screen every 15 seconds, not less often
      # timeout_secs = 3600       # without the "#", it stops after an hour

      [cache]
      cache_dir = '/Users/me/screenshots'

      [s3]
      enabled = false             # true uploads your pictures

   Start it in that folder with ``--config config.toml``. It saves a picture when the screen has changed enough, and otherwise about one a minute (``force_interval_secs``). For an interval of more than 15 seconds, also raise ``pulse_time`` to at least four times the interval; otherwise the watcher ignores the whole file and stops after 20 seconds.

   If you have set an :doc:`API key </security>`, this doesn't work: neither the watcher nor the page below sends the key, and the watcher stops right away with "401 Unauthorized".

2. Save this file as ``index.html`` in the folder with the pictures: :download:`index.html <screenshots/index.html>`.

3. Tell ActivityWatch about the folder, as in step 2 of :ref:`own-page`, with the name ``screenshots``:

   .. code-block:: toml

      [server.custom_static]
      screenshots = '/Users/me/screenshots'

   With aw-server-rust the first line is ``[custom_static]``.

4. Restart ActivityWatch and open http://localhost:5600/pages/screenshots/. Move through the day with the mouse, or click the slider and use the arrow keys.

.. warning::
   Screenshots show everything, also passwords and other people's messages. Every program on your computer can open these pages, and if you let other devices reach ActivityWatch, so can they: an :doc:`API key </security>` doesn't protect them. This watcher never deletes a picture, so empty the folder from time to time.

Exporting Data
--------------

For simple data export, see :doc:`../features/exporting-data` which covers:

* Exporting complete buckets to JSON
* Using the web UI export feature
* Backup and restore procedures

The web UI's export feature uses canonical events by default, providing clean, processed data suitable for external analysis.


API Reference
-------------

For low-level API access, see:

* :doc:`../api/rest` - HTTP REST API documentation
* :doc:`../api/python` - Python client library API
