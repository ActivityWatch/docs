Moving to a new computer
========================

You can take your whole history and your categories with you. This works between the classic app and the Tauri app, in both directions.

If you want to keep using both computers, look at :doc:`syncing` instead.

With the old computer still running
-----------------------------------

On the old computer, open ActivityWatch in your browser (http://localhost:5600):

1. **Data** → **Export all buckets as JSON**. This file has all your recorded activity.
2. **Settings** → **Categorization** → **Export**. Your categories are not part of the first file.

Copy both files to the new computer, install ActivityWatch there, and open it:

3. **Data** → **Import buckets**, and choose the first file. A long history can take a few minutes.
4. **Settings** → **Categorization** → **Import**, choose the second file, then **Use instead of mine** and **Save**.

Other settings, such as the start of the day, are in neither file. Set them again by hand.

The old days are listed under the name of the old computer. In the **Activity** view, click the name next to **Host** and choose **All devices** to see old and new days together.

.. note::
   If both computers have the same name, the classic app refuses the first file because a bucket "already exists". Delete the new computer's buckets under **Data** first, then import. This removes what the new computer has recorded so far. The Tauri app adds the old events to its own.

With only the files of the old computer
---------------------------------------

If the old computer is broken but you have its disk or a backup, copy the folder of the server. :doc:`directories` lists where it is. The classic app uses ``aw-server``, the Tauri app uses ``aw-server-rust``.

1. Install the same kind of app (classic or Tauri) on the new computer, start it once, and quit it.
2. Replace the server's folder in the :ref:`data directory <data-directory>` with the old one. This removes what the new computer has recorded so far.
3. Only for the classic app on Linux: also copy ``aw-server`` in the :ref:`config directory <config-directory>`. Your categories and settings are in its ``settings.json``.
4. Start ActivityWatch.

To go from a classic folder to the Tauri app, see :doc:`migrating`.
