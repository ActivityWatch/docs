Importers
=========

ActivityWatch can't track everything, so sometimes you might want to import data from another source.

If you used another time tracker before, these bring its history along. It appears on the Activity page as a device of its own:

- :gh:`TimeToBuildBob/aw-import-manictime`, imports programs, window titles and time away from `ManicTime`_ for Windows. Its tags are on the Timeline page.
- :gh:`TimeToBuildBob/aw-import-rescuetime`, imports from `RescueTime`_, to the hour. Tried with real data from files; fetching it with an API key has not been tried with a real account yet.
- :gh:`TimeToBuildBob/aw-import-toggl`, imports the detailed CSV report of `Toggl Track`_, which is part of Toggl Track's paid plans.
- :gh:`TimeToBuildBob/aw-import-clockify`, imports from `Clockify`_ with an API key. Tried with made-up entries, not with a real account yet.

Importers for other sources:

- :gh-aw:`aw-import-ical`, supports importing from ``.ical`` files or syncing with Google Calendar.
- :gh-aw:`aw-importer-smartertime`, imports from Smartertime (no longer on the Play Store). Useful for importing Android screentime data.(Note ActivityWatch also has an Android app :gh-aw:`aw-android`)
- :gh-aw:`aw-import-screentime`, imports the Screen Time of your iPhone or iPad, read on a Mac.
- :gh:`0xbrayo/aw-import-wakatime`, imports from `Wakatime`_ (For tracking time spent programming).
- :gh:`rtnhn/aw-importer-lastfm`, imports from Last.fm data export (For tracking time spent listening to music).
- :gh:`rtnhn/aw-importer-lifecycle`, imports from a `Lifecycle`_ app export (For tracking time spent in locations).
- :gh:`rtnhn/aw-importer-foqos`, imports from a `Foqos`_ export (For tracking screentime breaks from the Foqos app).


.. _ManicTime: https://www.manictime.com/
.. _RescueTime: https://www.rescuetime.com/
.. _Toggl Track: https://toggl.com/track/
.. _Clockify: https://clockify.me/
.. _Wakatime: https://wakatime.com/	
.. _Lifecycle: https://apps.apple.com/us/app/life-cycle-track-your-time/id1064955217
.. _Foqos: https://www.foqos.app/
