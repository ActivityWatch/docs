.. _research-edition:

Research Edition
================

The **Research Edition** is a separate build of ActivityWatch for research studies. It
records which applications participants use and for how long. The bundled window watcher
converts browser activity into categories defined by the study and discards window titles
and URLs before those events are written to disk. Data stays on the participant's computer
until they export it and send it to the study team.

This page is for researchers deciding whether it fits their study. Participants should use
the :doc:`participant instructions <participant-instructions>`.

.. note::
   *Release, export and platform status last reviewed: 2026-12-22, against
   v0.14.4-research.* Desktop builds are **prereleases**. Read the platform status below
   before planning around a platform.

What it collects
----------------

The desktop Research Edition turns on a privacy filter in ``aw-watcher-window``
(``research_enabled = true``):

- **Browsers**: each browser window is classified into a study category by matching the URL
  (where available) and otherwise the window title against the study's category map. The
  longest matching pattern wins. Windows that match nothing are stored as ``excluded``. The
  title and URL are discarded **before** the event is recorded, not at export.
- **Other applications**: the window title is discarded. The **application name is kept**.
  A variant can instead replace application names with categories by setting the optional
  ``research_app_category_map``. Unmapped apps then become ``Excluded``.
- **Away from computer**: recorded by the regular AFK watcher.
- **Export**: the participant's computer name is rewritten to ``research-participant``. The
  export of all buckets refuses to run if the Research Edition database contains unfiltered
  events, for example from a browser extension connected to port 5667.

On the ``aw-watcher-window`` path, page titles, URLs, document names and window titles
are not stored. What *is* visible in the current build: application names, including
which browser was used.

That guarantee does not cover other watchers. The Research Edition server stores whatever
is sent to it. A default install does not ship ``aw-watcher-web``, but if a participant
connects it (or any other URL-bearing watcher) to port 5667, those events keep titles and
URLs in the local database, and the export of all buckets is then **refused**. Studies
should tell participants not to add extra watchers.

There is no telemetry and no study server. The participant exports one JSON file from the
dashboard and uploads it where the study team asks.

Keeping participant and study data apart
----------------------------------------

The Research Edition has its own app identity, its own data folder and its own server port
(**5667**, against **5600** for a standard install). A participant who already uses
ActivityWatch can run both side by side, and the standard install's data is not read or
changed. The dashboard shows a **Research Edition** badge.

Data size
---------

The JSON export from a default Research Edition install is typically small. It
is an all-bucket export of filtered window events and AFK events. Each event
has a timestamp and duration; window events keep the application name and the
study category, with titles and URLs already dropped. Extra watchers connected
to port 5667 add their own buckets, and a URL-bearing one makes the export
refuse (see above). Studies that need a
firm number for a data-protection review should measure a pilot-week export.

Making a variant for your study
-------------------------------

Studies tend to want the same thing: categorized time, no raw titles or URLs, a simple
end-of-study export. A variant is therefore mostly:

1. **Category maps**: a browser map that defines which sites belong to the study's
   categories (unmatched browser windows are stored as ``excluded``). Application names
   are kept by default. To replace them with categories and mark unmapped apps as
   ``Excluded``, configure the optional ``research_app_category_map``. This is the part
   only the study can define. If you use your own category names, read
   :ref:`research-own-categories` first.
2. **A tagged build**: research builds are published as GitHub prereleases with a
   ``-research`` tag, which gives participants a stable download link you can cite in a
   methods section.
3. **A participant guide and export step**: start from the
   :doc:`participant instructions <participant-instructions>` and add your study name,
   contact details and upload location.

Ethics committees decide for themselves, but the design is built around data
minimisation: titles and URLs are not stored, nothing is sent live, and the participant
exports a single file they can inspect. Bring your committee's requirements when you get
in touch and the variant can be adjusted to them.

To request a variant, contact Erik Bjäreholt, the ActivityWatch maintainer, at
erik@bjareho.lt.

.. _research-own-categories:

Before you recruit: try one export
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Install the build and the category map exactly as a participant would, and visit one site
from each category. If you use ``research_app_category_map``, also open an app from each of
its categories. Then use **Export all buckets as JSON** and check that the file contains all
your category names.

.. warning::
   **In v0.14.4-research and earlier, a study with its own category names cannot export.**
   Those builds only accept the names of the map they ship with. Recording works, and the
   export at the end is refused. If this happens, nothing is lost: keep the database and
   contact us.

Two things to know about the file:

- **Times are in UTC, and the participant's time zone is not stored.** 23:30 in Brussels in
  winter appears as 22:30. If the time of day matters to your study, ask participants for
  their time zone and whether they travelled.
- **It does not say whose data it is.** Every participant's file has the same name and the
  same bucket names, so ask for the participant number where they upload it.

Platform status
---------------

.. list-table::
   :header-rows: 1
   :widths: 20 20 60

   * - Platform
     - Status
     - Notes
   * - Windows, macOS, Linux
     - Shipped as prereleases
     - Latest: `v0.14.4-research
       <https://github.com/ActivityWatch/activitywatch/releases/tag/v0.14.4-research>`_.
       The participant instructions cover the classic build on Windows and macOS:
       ``activitywatch-research-v0.14.4-windows-x86_64-setup.exe``,
       ``activitywatch-research-v0.14.4-macos-arm64.dmg`` (Apple Silicon) and
       ``activitywatch-research-v0.14.4-macos-x86_64.dmg`` (Intel). Files starting with
       ``activitywatch-tauri-`` are the experimental Tauri build.
   * - Android
     - In development
     - ``aw-android`` has a ``research`` build flavor with its own application ID
       (``net.activitywatch.android.research``) and port 5667, so it installs beside the
       regular app. The category filter that the desktop build has is **not** on Android
       yet, and no ``-research`` Android release has been published. See the
       :doc:`Android participant instructions <participant-instructions-android>` for the
       intended install path.
   * - iPhone and iPad
     - Planned
     - There is no iOS app. `aw-import-screentime
       <https://github.com/ActivityWatch/aw-import-screentime>`_ imports Apple's Screen Time
       data into ActivityWatch. It requires a Mac with Screen Time "Share Across Devices"
       enabled on both devices under the same Apple account, and Full Disk Access on the Mac.
       It is a standalone tool, and the research filter does not apply to that data path yet.
