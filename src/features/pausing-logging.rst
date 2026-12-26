Pausing logging
===============

The possibility to pause logging is a low-tech solution to filter sensitive data.
You can do it easily by unchecking the watcher module you want to pause in the tray menu, both in the classic app (aw-qt) and the Tauri app. This stops the watcher until you check it again. It also stays off after a restart, so remember to turn it back on.

So, if you for example want to pause the logging of window titles:

- Click the ActivityWatch trayicon
- Uncheck 'Modules -> aw-watcher-window'

On Linux with Wayland, and in the Tauri app on Linux, uncheck ``aw-awatcher`` instead. It records both windows and AFK status, so this pauses both.

To leave out certain windows or apps all the time, see :doc:`filtering-data`.
