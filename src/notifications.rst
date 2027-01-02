Notifications
=============

ActivityWatch can show notifications when your tracked time reaches a limit or
goal you choose. Notifications are optional. Start with one reminder that helps
you make a decision, then adjust it to fit your day.

.. note::

   This guide describes the released v0.14.6 desktop package. Its Notifications
   settings configure alerts, but do not start or stop the desktop module.
   Controls added in later development builds are not covered here.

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
2. Switch **Enable notifications** on. This setup uses a restart after saving,
   not the tray toggle, to start the module.
3. Use **Add alert**, then fill in its fields:

   * **Label:** a name that will help you recognize the reminder.
   * **Category:** the category name from your categorization rules. Use
     ``Parent > Child`` for a subcategory, such as ``Media > Social Media``.
     Use ``All`` for total tracked time.
   * **Thresholds:** positive whole minutes. Start with one number, such as
     ``30``. You can enter several separated by commas, such as ``30, 60``;
     each threshold can trigger a notification as accumulated time crosses it.
     The minutes count the category's total active time today. In v0.14.6,
     aw-notify's daily count resets at 04:00 local time. It does not follow
     the **Start of day** setting in the web interface.
   * **Type:** choose **Warning (exceeded limit)** for a limit or
     **Goal (reached target)** for a target you want to reach.

4. Remove any other alerts you do not want, then select **Save**.
5. After saving, restart ActivityWatch to start notifications and load your
   alerts. Do not click the tray toggle after saving the switch as on: on
   Windows and Linux this can turn notifications off instead.

Alerts are checked periodically, so a notification may not appear at the exact
second a threshold is reached. The notification informs you; you decide what
to do next.

Start or stop desktop notifications
-----------------------------------

On desktop, **Save** stores your settings. It does not itself start or stop the
notification module.

If you followed the setup steps above, you have already restarted
ActivityWatch; do not also click the tray toggle to enable notifications.

As an alternative when you have not saved the web-interface switch as on,
use **Enable notifications** in ActivityWatch's tray menu to start the module
without restarting ActivityWatch. Use the tray control to stop desktop
notifications immediately. Saving a disabled setting prevents them from
starting with ActivityWatch next time.

.. warning::

   In aw-qt on Windows and Linux, the tray menu re-reads the saved enabled
   setting when it opens. After you save the web-interface switch as on,
   clicking the tray item can turn notifications off rather than start the
   module. To enable them, use the tray item instead of the switch, or restart
   ActivityWatch after saving the switch as on.

After changing alerts and selecting **Save**, restart the notification module
for the changes to take effect. Restarting ActivityWatch also does this.

In v0.14.6, all four types are on by default: hourly check-ins, new-day
greetings, server status notifications, and productivity scores. There are
no switches for individual desktop notification types in this release's web
interface.

Android posts its own notifications and does not use this desktop module or
its tray control.

Check whether the desktop module is running
-------------------------------------------

v0.14.6 has no running-status indicator in the web interface. Saving the
enabled setting is not confirmation that the module is running. Use the tray
control as described above, or restart ActivityWatch after saving the enabled
setting. Updating to v0.14.6 does not add a running-status indicator.

If you see no alerts, check your operating system's notification settings and
that your chosen category is accumulating time. These checks do not confirm
that your operating system displayed a notification.

Keep the reminders useful
-------------------------

After a few days, review whether the reminder helped you act on your intention.
If you repeatedly dismiss it, change the threshold, choose a more relevant
category, or remove the alert. Remember to save and restart the notification
module after changing alerts.

An alert you no longer need is safe to remove. You can continue reviewing your
activity without notifications and add a reminder again when you have a clear
use for it.
