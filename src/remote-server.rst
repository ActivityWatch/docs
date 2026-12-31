Remote server
=============

Some users ask us if they can run the ActivityWatch server on a separate machine and have other machines report to it, resulting in data from multiple devices on a single ActivityWatch instance.

While this is technically possible, it is **not supported** and **strongly discouraged**.

There are two common reasons why users wish to do this:

- You are a single user with multiple devices, and want all your data in one place.

  - Use :doc:`syncing` for that. It works without a central server.

- You have employees or team members you wish to monitor.

  - We strongly wish that people **don't use a remote ActivityWatch server** for this purpose (for security & privacy reasons), and as such will not help or otherwise support people doing so.
  - There are other ways to solve the same problem in a privacy-preserving manner, as you can read about in :issue:`233`.

There are several reasons why we won't support and strongly discourage this:

- It is **not secure**.

  - The API is unauthenticated by default, so exposing the server on the network will let *anyone* on the network read, write, or delete **all data**. aw-server-rust supports an opt-in API key (see :doc:`security`), but it is sent in plain text along with everything else.
  - There is no HTTPS support, so all data would be sent unencrypted.

- We want ActivityWatch to be **user-first**: something people use of their own will, not something forced on them by others (bosses, colleagues).

- It is not what we designed it for, future updates is likely to break whatever setup you have in unexpected ways.

- We're not interested in volunteering our time to support for-profit companies.


But then how do I get all my data in one place?
-----------------------------------------------

Your options are:

- Using the :doc:`syncing` feature (recommended)
- Manually export & import buckets
- Find other time tracking software that's more suitable for your usecase
- Keep reading...


I know what I'm doing, how can I set it up anyway?
--------------------------------------------------

.. note:: This is intentionally incomplete documentation, you're expected to figure the rest out yourself (and if you can't, you probably shouldn't try).

SSH tunnel
^^^^^^^^^^

If you against these warnings decide to run a remote server that watchers report to, there is **only one** somewhat secure way of doing it: Use an SSH tunnel.

The benefits of using an SSH tunnel is that you don't need to expose aw-server directly to the network, and you don't need to change any of the default watcher configuration (although you do need to disable autostarting aw-server in aw-qt, if you use it).

You can set up an SSH tunnel to the remote machine running SSH and aw-server with: :code:`ssh -L 127.0.0.1:5600:localhost:5600 <remote server IP>`

Known issues:

- Not possible with ActivityWatch for Android, as it does not use the REST API to report events.
- You can't have web watchers from multiple machines stored on the same server (non-unique bucket IDs, no hostname/device ID set)

The dashboard behind nginx
^^^^^^^^^^^^^^^^^^^^^^^^^^

If you only want to open your own dashboard from another device, you don't have to open the server to the network. Leave it on ``localhost`` and let nginx on the same machine add what it lacks: HTTPS and a password.

.. code-block:: nginx

    server {
        listen 443 ssl;
        server_name aw.example.com;
        ssl_certificate     /path/to/cert.pem;
        ssl_certificate_key /path/to/key.pem;

        location / {
            auth_basic           "ActivityWatch";
            auth_basic_user_file /path/to/aw.htpasswd;
            proxy_pass           http://127.0.0.1:5600;
        }
    }

Don't leave out the password: without it, anyone who finds the address can read, change and delete all your data.

With aw-server-rust (which the Tauri version uses), also add the address at the top of ``aw-server-rust/config.toml`` and restart ActivityWatch. If the file already has a ``cors`` line, add the address to its list instead of writing a second line. Without the address the pages open but show no data::

    cors = ["https://aw.example.com"]    # with the port, if it isn't 443

If you have set an API key (see :doc:`security`), nginx has to send it, or the pages open but show no data. Add this line below ``proxy_pass``, with your key:

.. code-block:: nginx

    proxy_set_header Authorization "Bearer your-secret-key-here";

Use a name of its own, as above. Under a path, such as ``https://example.com/activitywatch/``, the dashboard is a blank page in v0.14.6 and earlier.

Opening the server to the network
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. warning:: This is unsafe! (unless you *really* know what you are doing)

If you decide to not heed our warning, you can open the server to the network by setting the following :doc:`configuration`:

For aw-server-python, ``aw-server/aw-server.toml``::

    [server]
    host = "0.0.0.0"      # or the IP address of your network interface of choice
    # leave other settings as-is

The web UI at ``http://<remote IP>:5600`` works without changing ``cors_origins``. If you have ``cors_origins = "*"`` from an earlier version of this page, remove it: it lets every website you visit read your ActivityWatch data.

For aw-server-rust, ``aw-server-rust/config.toml`` (top-level keys, no ``[server]`` section)::

    address = "0.0.0.0"                   # or the IP address of your network interface of choice
    cors = ["http://<remote IP>:5600"]    # exact allowed origins
    # leave other settings as-is

To then redirect events from local watchers to that server, you can use the following client configuration:

aw-client.toml::

    [server]
    hostname = "<remote IP>"
    # leave other settings as-is

Previous discussions
--------------------

Links to discussions on the topic:

- `"Multiple instance Activitywatch remote server setup for time tracking" <https://web.archive.org/web/2024/https://wsdookadr.github.io/posts/p6/>`_ by :gh-user:`wsdookadr`
- https://forum.activitywatch.net/t/activitywatch-as-employee-monitoring-software/499/2
- https://forum.activitywatch.net/t/oauth2-or-pretty-much-any-authentication/75/6

There is more written about this in issues, on the forum, and on the Discord server. Use the search, Luke.
