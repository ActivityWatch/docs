Watchers
========

Watchers are the parts of ActivityWatch that do all the data collecting.

ActivityWatch comes with two watchers enabled by default:

- :gh-aw:`aw-watcher-afk` - Watches for mouse & keyboard activity to detect if the user is active (by default, an inactive period of at least 3 minutes is flagged as AFK: away from keyboard).
- :gh-aw:`aw-watcher-window` - Watches the active window, its title, and its url (on Chrome-based browsers & Safari).

These default watchers are collecting some of the most important data.
But there is more to collect, so here are some other watchers that let you do so.

.. _window-watchers:

Window watchers
---------------

Watches the active window, its title, and application name.

- :gh-aw:`aw-watcher-window` - The official window watcher for Windows, macOS, and Linux (X11 only).
- :gh-aw:`aw-watcher-window-wayland` - A window and AFK watcher for Wayland compositors such as Sway, phosh and niri (not GNOME or KDE), by :gh-user:`johan-bjareholt`.
- :gh:`2e3s/awatcher` - A compiled watcher for X11 and Wayland to replace default window and AFK watchers, by :gh-user:`2e3s`. Part of ActivityWatch for Linux since ``v0.14.2``, where it starts by itself on Wayland.
- :gh:`bobvanderlinden/aw-watcher-window-hyprland` - A window watcher for Hyprland, by :gh-user:`bobvanderlinden`.

For a systemd-managed X11 setup or a GNOME/Wayland setup using the awatcher
bundle, see :doc:`systemd-autostart`.

Browser watchers
----------------

Watches properties of the active browser tab like title, URL, audible and incognito state.

- :gh-aw:`aw-watcher-web` - The official browser extension, supports Chrome, Edge, and Firefox. Install it from the `Chrome Web Store <https://chromewebstore.google.com/detail/activitywatch-web-watcher/nglaklhklhcoonedhgnpgddginnjdadi>`_ (Chrome and other Chromium-based browsers) or `Firefox Add-ons <https://addons.mozilla.org/en-US/firefox/addon/aw-watcher-web/>`_.

Editor watchers
---------------

Watches the actively edited file and associated metadata like path, language, and project name (folder name of git root)

- :gh-aw:`aw-watcher-vim` - vim extension, by :gh-user:`johan-bjareholt` and :gh-user:`ahnlabb`.
- :gh-aw:`aw-watcher-vscode` - Visual Studio Code extension, by :gh-user:`Otto-AA`.
- :gh:`pauldub/activity-watch-mode` - emacs mode forked from wakatime-mode, by :gh-user:`pauldub`.
- :gh:`OlivierMary/aw-watcher-jetbrains` - For all JetBrains editors IDEA/Goland/Android Studio/PyCharm/WebStorm/DataGrip/RubyMine/... `See compatibility/Download <https://plugins.jetbrains.com/plugin/11361-activity-watcher>`_, by :gh-user:`OlivierMary`.
- :gh:`LaggAt/ActivityWatchVS` - Visual Studio extension, by :gh-user:`LaggAt`
- :gh:`pascalwhoop/aw-idea` - (WIP) JetBrains IntelliJ IDEA/PyCharm/WebStorm/etc extension forked from wakatime, by :gh-user:`pascalwhoop`
- :gh:`kostasdizas/aw-watcher-sublime` - Sublime Text 3, by :gh-user:`kostasdizas`, and others
- :gh:`NicoWeio/aw-watcher-atom` - Atom, by :gh-user:`NicoWeio`
- :gh:`pytlus93/aw-watcher-netbeans` - NetBeans 18, by :gh-user:`pytlus93`.
- :gh:`pytlus93/aw-watcher-notepadpp` - Notepad++ plugin for Windows, by :gh-user:`pytlus93`.
- :gh:`pytlus93/aw-watcher-plsql-developer` - PL/SQL Developer plugin for Windows, by :gh-user:`pytlus93`.
- :gh:`GrimmTheShrimp/aw-watcher-obsidian` - Obsidian plugin, listed as "ActivityWatch" in Obsidian's community plugins, by :gh-user:`GrimmTheShrimp`.
- :gh:`lowitea/aw-watcher.nvim` - neovim extension, by :gh-user:`lowitea`.
- :gh:`sachk/aw-watcher-zed` - Zed extension, by :gh-user:`sachk`.

Media watchers
--------------

If you want to more accurately track media consumption.

- :gh-aw:`aw-watcher-spotify` - (Beta) Uses the Spotify Web API to get the active track.
- :gh-aw:`aw-watcher-chromecast` - (not working yet) Watches what is playing on your Chromecast device.
- :gh-aw:`aw-watcher-openvr` - (not working yet) Watches active VR applications.
- :gh:`RundownRhino/aw-watcher-mpv-sender` - (WIP) Watches mpv and reports the currently playing video.
- :gh:`2e3s/aw-watcher-media-player` - Watches the currently playing media which is reported by most players to the system.
- :gh:`0xbrayo/aw-watcher-lastfm` - Watches the currently playing track on Last.fm(supports most streaming services including Apple Music).

.. _other-watchers:

Other watchers
--------------

Other watchers to collect all kinds of data.

- :gh-aw:`aw-watcher-input` - Tracks the number of keypresses and distance that mouse is moved.
- :gh:`Alwinator/aw-watcher-table` - Monitors whether you have set your height-adjustable table to sitting or standing, by :gh-user:`Alwinator`
- :gh:`akohlbecker/aw-watcher-tmux` - A plugin for tmux that allows monitoring activity in sessions and panes, by :gh-user:`akohlbecker`
- :gh:`bcbernardo/aw-watcher-ask` - (WIP) Periodically poses questions to the user and records her answers.
- :gh:`Jeremiah-England/aw-watcher-ask-away` - Asks what you were doing when you return from an AFK break, and logs it as the AFK period, by :gh-user:`Jeremiah-England`.
- :gh:`tobixen/aw-watcher-afk-prompt` - Poses questions to the user after an AFK period.  (Fork of the inactive :gh:`Jeremiah-England/aw-watcher-ask-away`)
- :gh-aw:`aw-watcher-checkin` - (WIP) Adopted from :gh:`Jeremiah-England/aw-watcher-ask-away` with full history, by :gh-user:`Jeremiah-England`. Currently the AFK-return prompt; context-switch and long-block check-ins are planned.
- :gh:`Alwinator/aw-watcher-utilization` - Monitors CPU, RAM, disk, network, and sensor usage, by :gh-user:`Alwinator`
- :gh:`abdnh/aw-watcher-anki` - An add-on for Anki that tracks time spent reviewing cards.
- :gh:`Edwardsoen/aw-watcher-steam` - A Watcher to monitor current game being played.
- :gh:`0xbrayo/aw-watcher-ps` - Tracks time spent per game on PS5/PS4 by polling your own PlayStation Network presence, by :gh-user:`0xbrayo`.
- :gh:`RTnhN/aw-watcher-toggl` - A Watcher to import time entries from Toggl.
- :gh:`sameersismail/aw-watcher-netstatus` - Boolean online/offline monitoring.  Simple and mature project.
- :gh:`0xbrayo/aw-watcher-network-rs` - Network status watcher.  More feature-rich than aw-watcher-netstatus, includes things like WiFi SSID.
- :gh:`RTnhN/aw-watcher-buttons` - (WIP) A watcher for tracking external hardware buttons based on an Arduino used for working state.
- :gh:`0xbrayo/aw-watcher-network-rs` - A watcher for tracking network activity and wifi SSIDs, connected and broadcasting by :gh-user:`0xbrayo`
- :gh:`tobixen/aw-watcher-lid` - Watches the laptop's lid status, suspend status and power-off status.
- :gh:`pytlus93/aw-watcher-calendars` - ActivityWatch-managed Windows module that continuously syncs scheduled events from multiple iCalendar files and HTTPS feeds, by :gh-user:`pytlus93`.
- :gh:`pytlus93/aw-watcher-teams` - Infers Microsoft Teams call intervals from window controls on Windows; does not measure attention or verify attendance, by :gh-user:`pytlus93`.
- :gh:`pytlus93/aw-watcher-vpn` - Tracks VPN network context on Windows using configurable customer profiles, by :gh-user:`pytlus93`.
- :gh:`gptme/gptme-contrib` - ``aw-watcher-agent`` (``pipx install aw-watcher-agent``): logs AI coding assistant sessions (gptme, Claude Code, Codex) to your local aw-server so agent work shows up in the Timeline instead of looking like idle time. Alpha; source under ``packages/aw-watcher-agent``, by :gh-user:`TimeToBuildBob`.
- :gh:`TH3JU1C3/aw-claude-tab-title` - Adds ``[Chat]`` or ``[Code]`` to the Claude desktop app's window title on Windows, so that aw-watcher-window can tell them apart. Not a watcher itself (creates no bucket), by :gh-user:`TH3JU1C3`.

Importers
---------

.. include:: importers.rst
   :start-line: 2

Exporters
---------

- :gh:`tobixen/aw-exporter-timewarrior` - Rule-based categorization and tagging of activities, then exporting the tags to Timewarrior.  (The plan is to rename it to aw-tagger and let it support other backends, including to feed the tags back to ActivityWatch).

.. _custom-visualizations:

Custom visualizations
---------------------

Custom watchers might not be supported by the default visualizations, but ActivityWatch offers a way for watchers to provide their own visualizations. It is currently an experimental feature, but the following watchers have experimental custom visualizations:

- :gh-aw:`aw-watcher-input`
- :gh:`Alwinator/aw-watcher-utilization`
- :gh:`2e3s/aw-watcher-media-player`

.. note::

   Looking for more than just watchers? Check out the `awesome-activitywatch <https://github.com/ActivityWatch/awesome-activitywatch>`_ list for more projects related to ActivityWatch.

Custom watchers
---------------

For help on how to write your own watcher, see `examples/writing-watchers`.

Have you written one yourself? Send us a PR to have it included!
