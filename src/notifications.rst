Notifications
=============

ActivityWatch can show notifications when your tracked time reaches a limit or
goal you choose. Notifications are optional. Start with one reminder that helps
you make a decision, then adjust it to fit your day.

.. note::

   Availability depends on your installed version and desktop package. Older
   versions may lack the Notifications settings, tray control, or running-status
   indicator described here. See :doc:`updating` if a control is missing.

Choose a useful first reminder
------------------------------

Before setting a limit, review a typical week in the Activity view. Check that
your categorization rules put the activities you care about in the right
category. Use that week as a starting point for choosing a realistic limit;
ActivityWatch does not choose one for you.

Pick one category and one threshold to begin with. For example, you might want
a reminder after 30 minutes in ``Media > Social Media`` so you can decide
whether to continue. Choose your own time and purpose. A reminder is useful
when it prompts a decision you wanted to make, rather than becoming another
notification to dismiss.

Enable and configure notifications
----------------------------------

1. Open **Settings > Notifications** in the ActivityWatch web interface.
2. Switch **Enable notifications** on.
3. Use **Add alert**, then fill in its fields:

   * **Label:** a name that will help you recognize the reminder.
   * **Category:** the category name from your categorization rules. Use
     ``Parent > Child`` for a subcategory, such as ``Media > Social Media``.
     Use ``All`` for total tracked time.
   * **Thresholds:** positive whole minutes. Start with one number, such as
     ``30``. You can enter several separated by commas, such as ``30, 60``;
     each threshold can trigger a notification as accumulated time crosses it.
     The minutes count the category's total active time today. The count starts
     again at the **Start of day** set in **Settings** (04:00 by default).
   * **Type:** choose **Warning (exceeded limit)** for a limit or
     **Goal (reached target)** for a target you want to reach.

4. Remove any other alerts you do not want, then select **Save**.

Alerts are checked periodically, so a notification may not appear at the exact
second a threshold is reached. The notification informs you; you decide what
to do next.

Start or stop desktop notifications
-----------------------------------

On desktop, **Save** stores your settings. It does not itself start or stop the
notification module.

To start immediately, use **Enable notifications** in ActivityWatch's tray
menu. Alternatively, save the enabled setting and restart ActivityWatch. Use
the tray control to stop desktop notifications immediately. Saving a disabled
setting prevents them from starting with ActivityWatch next time.

The **Desktop notifications** switches control hourly check-ins, new-day
greetings, server status notifications, and productivity scores. Enable only
the ones you want. Restart the notification module after saving changes to
these desktop options; restarting ActivityWatch also does this.

Android posts its own notifications and does not use this desktop module or
its tray control.

Check whether the desktop module is running
-------------------------------------------

Versions with a running-status indicator show it below the enabled setting.
The indicator updates periodically while you have this page open:

* **Running:** the notification module has reported activity recently.
* **Not reported in the last 30 seconds:** it has reported before, but its
  latest report is stale. Start it from the tray or restart ActivityWatch.
* **Not reported to this server yet:** no report is available. Saving the
  enabled setting alone does not start the module; use the tray control or
  restart ActivityWatch.

This status describes reports received by the ActivityWatch server you are
viewing. It does not confirm that your operating system displayed a
notification. If the status is running but you see no alerts, check your
operating system's notification settings and that your chosen category is
accumulating time. Android does not show this desktop running-status indicator.

Keep the reminders useful
-------------------------

After a few days, review whether the reminder helped you act on your intention.
If you repeatedly dismiss it, change the threshold, choose a more relevant
category, or remove the alert. You can also turn off the extra desktop
notification types to reduce interruptions.

An alert you no longer need is safe to remove. You can continue reviewing your
activity without notifications and add a reminder again when you have a clear
use for it.
