Privacy Policy
==============

Introduction
------------

This Privacy Policy outlines how ActivityWatch treats your data. 

Even though we the developers take data privacy to the extreme, we state our policy explicitly here for transparency reasons, and to fulfill Google Play Store requirements.

Data Collected
--------------

ActivityWatch collects the following types of data:

* Local computer usage data

However, it's crucial to understand that:

* All data is stored locally on your device.
* We, the developers of ActivityWatch, do not have access to your data.
* ActivityWatch does not transmit your data to any external servers, unless you choose to use an optional feature that does so (see `Optional AI Summary`_).

Browser Extension
-----------------

The browser extension (ActivityWatch Web Watcher) records the active tab of your browser, also while another program is in front:

* its address (URL) and title, and when it was active
* whether it plays sound, whether it is in a private window, and how many tabs are open
* the name of your browser and of your computer, and a profile name if you enter one in the extension's settings
* the address of the page you came from, only if you turn on *Referrer* in the extension's settings (off by default, from version 0.7.0)

This is how ActivityWatch can show you how much time you spend on which websites. The extension uses it for nothing else, and sends it only to ActivityWatch on the same device, never to us or to anyone else. ActivityWatch keeps it there, unless you choose to use an optional feature that sends out a part of it, such as the names of the websites (see `Optional AI Summary`_).

Private windows are recorded only if you allow the extension to run in them.

The extension keeps its settings (with the API key, if you entered one) and the last recorded tab in the browser's own storage.

From version 0.7.0, you can list websites that the extension never records, or have it store only the address of the website instead of the full address of each page. Page titles are still stored. Both settings apply to the extension only: ActivityWatch's window watcher still records the title of the browser window, and on macOS also the address of the page.

The setting *Show URL in window title* (from version 0.7.0) is off by default. If you turn it on, the address becomes part of the window title. ActivityWatch's window watcher then records it, and other programs on your device can read it. In Chrome it also shows in the tab and in the browser history.

The extension's use of information follows the `Chrome Web Store User Data Policy <https://developer.chrome.com/docs/webstore/program-policies/user-data-faq>`_, including the Limited Use requirements.

Analytics
---------

ActivityWatch does not use any third-party analytics services to track your behavior.

Software Updates
----------------

ActivityWatch may perform HTTP requests to check for new releases on GitHub. This functionality can be disabled in the application settings.

Optional AI Summary
-------------------

Starting with v0.14, the web UI includes an optional AI Summary page. It does nothing unless you enter your own API key for a third-party AI provider (currently OpenAI or Anthropic) and choose to generate a summary.

When you generate a summary, a compact overview of your activity is sent from your browser directly to the provider you selected. It includes application names, browser domains, your category names, device hostnames, and time totals. Window titles, full URLs, and individual event timestamps are never included. You can also exclude uncategorized activity and categories you have marked as private.

This data is handled according to the selected provider's privacy policy. We, the developers of ActivityWatch, never receive it.

Data Protection
---------------

All data collected by ActivityWatch is stored locally on your device. However, we cannot guarantee the security of your data entirely due to the vulnerabilities inherent in any electronic storage method.

Third-party Links
-----------------

ActivityWatch may include links to third-party websites or services. We are not responsible for the privacy policies or practices of these third-party sites.
