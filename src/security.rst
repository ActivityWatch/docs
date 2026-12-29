Security
========

ActivityWatch deals with highly sensitive data, and the security of it is therefore of paramount importance. Unfortunately, we don't have a lot of resources, so things like security audits are currently out of reach for us.

We do try our best to keep security in mind. In this section of the documentation we'll outline some important security considerations, including risks and possible improvements.

.. contents::

ActivityWatch is only as secure as your system
----------------------------------------------

Some things we can't protect against. Examples are malware running on the same host and anything that can access the database file.

As an example, ActivityWatch is not secure on systems with multiple users, since the API is unauthenticated by default (see `API authentication`_ below).


API authentication
------------------

By default, the ActivityWatch API requires no authentication: any process that can reach the server (normally only processes on the same machine, since it listens on ``localhost``) can read, write, and delete all data.

``aw-server-rust`` supports **opt-in** API key authentication. To enable it, set an API key under the ``[auth]`` section of the server's ``config.toml`` (see `directories <config-directory>` for its location) and restart the server:

.. code-block:: toml

    [auth]
    api_key = "your-secret-key-here"

When an API key is set, every request to ``/api/*`` (except ``GET /api/0/info``) must include the header ``Authorization: Bearer <api_key>``, otherwise the server responds with ``401 Unauthorized``. An empty ``api_key`` leaves authentication disabled.

Things to keep in mind:

- Authentication is disabled by default on desktop, so existing setups keep working unchanged.
- ``aw-server`` (Python) supports it since v0.14.1, with ``api_key`` under ``[server.auth]`` in ``aw-server/aw-server.toml``. Put the same key into ``aw-server-rust/config.toml`` too, under ``[auth]``: up to v0.14.6 all bundled watchers look for it only there, and on Wayland ``aw-awatcher`` still does in later versions. Without it they fail with ``401`` and record nothing.
- On Windows, the bundled watchers up to v0.14.6 look for the key one folder further down than ``aw-server-rust`` does. Copy the server's ``config.toml`` to ``%LOCALAPPDATA%\activitywatch\activitywatch\aw-server-rust\config.toml`` as well, or they fail with ``401`` and record nothing.
- Every client must send the key. The bundled watchers and ``aw-sync`` read it from the server config, and ``aw-client-rust`` accepts one via ``AwClient::new_with_api_key``. The browser extension has a field "API Key" in its settings. The Python ``aw-client`` and the watchers built on it can send one to a server on another computer once you set ``api_key`` under ``[server]`` in ``aw-client/aw-client.toml``; this is not in a release yet. VS Code and Vim have a setting for it in their next version. Other clients may not support it yet and will fail with ``401``.
- The key protects the API, not the data at rest: anything that can read the config file or the database file can still access your data.
- Authentication does not make it safe to expose the server on a network. The API is served over plain HTTP, so see `remote-server` before doing so.


Shared computers and multiple users
-----------------------------------

Separate OS accounts already have separate ActivityWatch data directories. That
alone does not isolate the HTTP API: all users on a machine can normally reach
its loopback ports. A second user connecting to ``localhost:5600`` can therefore
reach the first user's server instead of their own.

There are two independent requirements:

1. **Avoid port collisions.** Give each user's server a different unused port,
   and configure that user's clients to use the same port. Ports are shared
   across OS accounts; they are not allocated separately for each login.
2. **Restrict API access.** Use a different secret API key for each user's
   ``aw-server-rust`` instance. Different ports, hostnames, bucket names, or
   instance profiles are not an access-control boundary.

For example, after stopping ActivityWatch, one user can configure port ``5601``
and another port ``5602``. In each user's own config directory, edit
``aw-server-rust/config.toml`` (top-level server settings, not ``[server]``):

.. code-block:: toml

    address = "127.0.0.1"
    port = 5601

    [auth]
    api_key = "replace-with-a-long-random-secret-unique-to-this-user"

Then edit ``aw-client/aw-client.toml`` for watchers using the Python client:

.. code-block:: toml

    [server]
    hostname = "127.0.0.1"
    port = "5601"

Use ``5602`` and a different secret for the other account. Keep the server
bound to loopback. Protect the config and data directories with OS permissions
so other ordinary users cannot read the API key or database; authentication
cannot protect a key stored in a world-readable file, or defend against an
administrator or malware running as you.

Restart with **only the intended server backend** enabled. When using ``aw-qt``,
select ``aw-server-rust`` rather than also starting ``aw-server``. Verify that
all watchers and the dashboard use the selected port; third-party watchers and
browser extensions may need separate configuration or may not support this
setup. In particular, the published browser extension (``aw-watcher-web``)
always sends to port 5600 and has no port setting
(`aw-watcher-web#79 <https://github.com/ActivityWatch/aw-watcher-web/issues/79>`_).
For any user whose instance runs on another port, browser activity either fails
to upload (with authentication enabled) or, if another user's unauthenticated
server is listening on 5600, is written into *that* user's database. Disable the
extension for those users until it supports a configurable port.
Python ``aw-client`` versions with local key discovery read the key from
the current user's Rust-server config only when the configured port matches.
Do not assume every installed client supports authentication.

A dashboard opened without a token cannot read an authenticated API. The web UI
supports an initial ``?token=`` URL parameter, stores it for that browser tab,
and removes it from the address bar. Treat such a URL as a credential: do not
share it, put it in screenshots, or assume every launcher supplies it. The
server's static dashboard assets are not themselves protected by the API key.

Before trusting the setup, check both instances: a bucket-list request with no
key or the other user's key must return ``401``; the correct key must permit
access to that instance's data. ``GET /api/0/info`` remains public, so a successful
health check does not prove either authentication or user isolation. Also check
that each watcher writes to its intended instance after login and restart.

This is a manual workaround, not automatic multiuser setup. It does not resolve
all launcher, browser-extension, or login-session behavior tracked in
:issue:`75`.


Restricting the port to one user on Linux (nftables)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

If only one account on a Linux machine should reach ActivityWatch, a firewall
rule can refuse loopback connections to port 5600 from every other user. This
works without client support for API keys, so it is useful on its own or as
defense in depth alongside `API authentication`_. The approach was contributed in
:issue:`1199`.

You need the ``nft`` command (usually the ``nftables`` package; check with
``sudo nft --version`` and install it with your distribution's package manager if
it is missing) and a directory for the rule file. Create the directory with
``sudo mkdir -p /etc/nftables.d``; some distributions do not ship it.

Find the UID of the account that should keep access with ``id -u USERNAME``
(``1000`` below), then save this as ``/etc/nftables.d/activitywatch-uid.nft``:

.. code-block:: text

    # Declare, then delete, so reloading the file never duplicates the rules.
    table inet activitywatch_uid
    delete table inet activitywatch_uid

    table inet activitywatch_uid {
        chain output {
            type filter hook output priority 0; policy accept;
            oifname "lo" ip6 daddr ::1 tcp dport 5600 counter reject with tcp reset
            oifname "lo" tcp dport 5600 meta skuid != 1000 counter reject with tcp reset
        }
    }

The first rule refuses ``[::1]:5600`` for everyone. The server listens only on
``127.0.0.1`` by default, so another user could otherwise claim that port on
``::1`` even while your server runs, and ``http://localhost:5600`` often tries
``::1`` first. Leave this rule out if you made your server listen on ``::1``. The
second rule refuses every other user. The file creates and deletes only its own
table and never runs ``flush ruleset``, so rules managed by
UFW or firewalld are left alone. Check the file's syntax without loading it with
``sudo nft -c -f /etc/nftables.d/activitywatch-uid.nft``.

The rules only match loopback traffic. They assume the server is bound to
loopback (the default); if you expose the server on another interface, they
do not restrict remote clients.

To load it at boot, create ``/etc/systemd/system/activitywatch-uid-firewall.service``.
If ``sudo sh -c 'command -v nft'`` reports a path other than ``/usr/sbin/nft``, use that path
in both ``ExecStart`` and ``ExecStop`` below:

.. code-block:: ini

    [Unit]
    Description=Restrict ActivityWatch port 5600 to one user
    After=nftables.service ufw.service firewalld.service
    Before=systemd-user-sessions.service display-manager.service

    [Service]
    Type=oneshot
    RemainAfterExit=yes
    ExecStart=/usr/sbin/nft -f /etc/nftables.d/activitywatch-uid.nft
    ExecStop=-/usr/sbin/nft delete table inet activitywatch_uid

    [Install]
    WantedBy=multi-user.target

Then run ``sudo systemctl daemon-reload`` and
``sudo systemctl enable --now activitywatch-uid-firewall.service``.

Ordering it after the firewall services means a boot-time ``flush ruleset`` runs
before the table is created, not after. Ordering it before
``systemd-user-sessions.service`` and the display manager puts the load attempt
before normal console, SSH, and graphical logins. This is ordering, not a
fail-closed dependency: a failed load does not block login, and custom services
or lingering user services can start independently. If ActivityWatch starts
from such a service, order that service after this unit too.

To verify, now and again after a reboot, check that the rules are loaded with
``sudo nft list table inet activitywatch_uid``. Then compare the two accounts:

.. code-block:: sh

    # As the allowed user: prints server info
    curl --connect-timeout 3 -sS http://127.0.0.1:5600/api/0/info
    # As another user: fails, for example with "Couldn't connect to server" (curl 8.5)
    # or "Connection reset by peer"
    sudo -u nobody curl --connect-timeout 3 -sS http://127.0.0.1:5600/api/0/info

The second rule's counter in ``nft list table`` goes up with each refused connection.
Also confirm that your watchers still write to your server after a reboot.

If ActivityWatch is installed system-wide with an autostart entry (for example
``/etc/xdg/autostart/aw-qt.desktop``), it also starts in other users' sessions.
Disable that entry and add a per-user autostart for the allowed account only;
otherwise another user's session can start a server that claims the port first
(see *Port squatting* below).

To roll back, run ``sudo systemctl disable --now activitywatch-uid-firewall.service``
(this deletes the table). If you added the optional ``include`` line to your main
nftables config (see *Firewall reloads remove the table* below), remove it first:
otherwise later firewall loads fail because the included file is gone. Then remove
the unit file and ``/etc/nftables.d/activitywatch-uid.nft``.

Limitations:

- **Port squatting.** The rules filter who can *connect*, not who can *listen*.
  If another user starts a server on ``127.0.0.1:5600`` before yours does, your watchers
  are still allowed to connect and will send your data to *their* server. Check
  who owns the port with ``sudo ss -ltnp 'sport = :5600'``. API authentication
  does not prevent this either, since a squatting server can accept any key.
- **Firewall reloads remove the table.** Other tools can rebuild the whole
  ruleset and silently delete this table. The stock ``/etc/nftables.conf`` on
  Debian starts with ``flush ruleset``, so ``systemctl restart nftables``
  or ``nft -f /etc/nftables.conf`` removes it. The unit still reports
  ``active (exited)``, and every local user can reach port 5600 again until the
  next boot. After any firewall reload, re-run
  ``sudo nft list table inet activitywatch_uid``, and restart
  ``activitywatch-uid-firewall.service`` if the table is gone. Alternatively,
  add ``include "/etc/nftables.d/activitywatch-uid.nft"`` to the distribution's
  main nftables config, after its ``flush ruleset`` line, so the reload
  re-applies it.
- **Same-user processes.** Any process running under the allowed UID, including
  malware, keeps full access.
- **Root.** Root is refused by the rules but can delete the table at any time.
- **Port changes.** If you move the server off 5600, update both rules to match.
- **Data at rest.** The rules protect the API only. Keep your home directory
  private (for example ``chmod 700 ~``) so other users cannot read the database
  or config files directly.


Deleting sensitive data
-----------------------

Some data may wish to be deleted/filtered/redacted, or simply never logged at all. Making this easy should be one of the most basic privacy features we can add.

This is actually :issue:`1` in the ActivityWatch repository. See `filtering data` for details.


Encrypting data
---------------

Encrypting data at rest minimizes the amount of sensitive data that would be leaked if the database file is copied or stolen.

``aw-server-rust`` has opt-in support for encrypting its database with `SQLCipher <https://www.zetetic.net/sqlcipher/>`_. It is not included in release builds: you need to build ``aw-server-rust`` yourself with the ``encryption`` (or ``encryption-vendored``) Cargo feature, then provide the key with the ``AW_DB_PASSWORD`` environment variable or the ``--db-password`` flag. Prefer the environment variable, since command-line arguments may be visible in process listings.

Encryption at rest does not protect against anything that can access the running server's API.


Reproducible builds
-------------------

It's important that our builds are reproducible, such that we can ensure the integrity of a built package.

We currently lack tests for it, so we don't actually know if they are (they should be, at least some of them).


CORS configuration
------------------

CORS is configured such that origins can only be ``localhost:5600`` or match the ActivityWatch WebExtension URL for Chrome, or **any extension** on Firefox.

This is due to that on Chrome, the origin of a WebExtension is always a fixed URL. In Firefox however the URL changes for each install, in order to prevent fingerprinting which extensions are installed. It's mentioned here: :gh-aw:`aw-server-rust/issues/24#issuecomment-520802579`.

Before v0.14.0 this meant that on Firefox, a malware WebExtension could fetch the entire datastore and do what it wants with it.

Since v0.14.0, both servers restrict what those Firefox extension origins can do (:gh-aw:`aw-server/pull/166`, :gh-aw:`aw-server-rust/pull/637`). They can only:

 - read ``/api/0/info``
 - create an ``aw-watcher-web-*`` bucket
 - send heartbeats to an ``aw-watcher-web-*`` bucket

Everything else, including export, import, queries, settings and reading events, returns ``403``. Origins you allow yourself in the server's CORS configuration are not restricted this way.

What remains is that any Firefox extension can still create or write heartbeats to ``aw-watcher-web-*`` buckets. A long-term fix would be an OAuth2 authentication flow when first installing the extension (this also adds many opportunities for integrations).

More?
-----

This is an early version of this document. There might be more things mentioned in issues (search for "security").

