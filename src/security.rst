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
- ``aw-server`` (Python) supports it since v0.14.1, with ``api_key`` under ``[server.auth]`` in ``aw-server/aw-server.toml``. The watchers look for the key only in ``aw-server-rust/config.toml``, so in v0.14.5 they fail with ``401`` and record nothing unless you put the same key there too, under ``[auth]``.
- Every client must send the key. ``aw-sync`` reads it from the server config automatically, and ``aw-client-rust`` accepts one via ``AwClient::new_with_api_key``, but other clients and watchers may not support it yet and will fail with ``401`` once it's enabled.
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

