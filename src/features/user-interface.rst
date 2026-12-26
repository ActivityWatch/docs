User Interface
==============

Web Interface
-------------

ActivityWatch comes with a web interface. Open it from the tray menu with **Open Dashboard**, or at http://localhost:5600. The Tauri app shows it in a window of its own.

- **Activity**: a day, week, month or year at a glance, for one device or all of them. Top applications, window titles and :doc:`categories <categorization>`, and with the browser and editor :doc:`watchers <../watchers>` also websites and files.
- **Timeline**: everything that was recorded, in the order it happened.
- **Stopwatch**: start and stop a timer by hand, for things ActivityWatch can't see.
- **Tools**

  - **Search**: find events by their text.
  - **Category Builder**: suggests category rules for time that has no category yet.
  - **Work Report** and **Billable Hours**: working time per day for chosen categories.
  - **Query**: write your own queries, see :doc:`../examples/working-with-data`.

- **Data**: all buckets with their events. This is where you :doc:`export <exporting-data>`, import, edit and delete.
- **Settings**: start of the day and week, theme, language, categories, :ref:`privacy filters <privacy-filters>` and more.

A few pages that aren't finished, such as Trends and Alerts, only show up in the Tools menu when you turn on **Settings → Developer → Force devmode**.


Tray icon
---------

The tray icon belongs to aw-qt in the classic app and to aw-tauri in the Tauri app. In both, its menu lets you:

- open the web interface, the config folder and the log folder
- start and stop :doc:`watchers <../watchers>` and other modules under **Modules**
- turn **Start at login** on and off
- quit ActivityWatch

If a module crashes, it is started again, and you get a message if that doesn't help.
