# Migrating cantus v0.7.1 → v0.7.2

> **This patch release changes how `cantus tui` behaves, and breaks some code that imports from
> `cantus.tui`.** The keys work while the dashboard waits for a server. A request has 5 seconds to connect
> and receive the whole answer, and an answer of more than 1 MiB is refused. A `--poll-interval` below 0.01 is
> refused with status 2. When the token cannot be sent, or the URL, the proxy settings or the certificates cannot
> be used, or after a crash, the command exits with
> status 1; it was 0. Pins such as `~=0.7.0`, `>=0.7` and
> `cantus-agent[tui]>=0.7.1` allow this release.
>
> To stay where you are, pin the exact version: `pip install "cantus-agent[tui]==0.7.1"`, or in a uv
> environment `uv pip install "cantus-agent[tui]==0.7.1"`. 0.7.1 can print your token when it crashes, and it
> can stop reacting to keys. If you stay, follow the
> [warning about tokens](../site/tui.md#the-three-authentication-modes) and connect only to a server you
> trust.

> **Coming up:** v0.8.0 is expected to need Python 3.12 or later. 0.7.2 still supports 3.10 and 3.11. Python 3.10
> itself reached the end of its support in October 2026. If you use 3.10 or 3.11, plan the move to Python 3.12 or
> later.

If you never start `cantus tui` and never import from `cantus.tui`, of the changes at most
[I1](#the-tui-extra-names-three-more-packages-i1) concerns you. This guide is about the dashboard, except for one
paragraph below on known issues outside it; the [changelog](../../CHANGELOG.md) also has what changed for the
Discord channel.

If you only use the command, read the entries that begin with C. The others are for code that uses the
client, the app or the panes, tests included.

These risks **remain**. The [TUI page](../site/tui.md#the-three-authentication-modes) says how to avoid the first
four. What is said of the token is also true of a user name and password in `--url`.

- With an `http://` URL, a proxy that your environment or system settings name can receive your token. 0.7.2
  reads these settings at every request, so on Windows and macOS a system proxy that is turned on while the
  dashboard runs can receive it too; 0.7.1 read them once, at the start.
- Another program can receive the token when you write `localhost`, or when it takes the port after your server
  has stopped. 0.7.2 connects again for every request, so a program that starts to listen on `[::1]` while the
  dashboard runs receives it more easily than with 0.7.1.
- With an `http://` URL that has a name in it, the token goes to wherever the name leads. 0.7.2 looks the name
  up at every request, so if it leads elsewhere while the dashboard runs, the computer there gets the token.
  Write `127.0.0.1` for a server on your own computer. For another one use `https://`, which a tunnel or
  reverse proxy has to provide (keep authentication on at the server behind it), or write the IP address; the
  token still travels without encryption then, so only in a network you trust.
- A mistyped login in an `http://` address can send the token to a computer that has the user name as its name:
  when the password is a number that can be a port and `@` with the host is missing, or when the password holds
  a `/`, `?` or `#` that is not encoded. The same mistake in the address of an `http://` proxy can do the same.
- What a server sends back is shown on the screen, your token included. Connect only to a server you trust,
  and look at the screen before you share it.
- With a SOCKS proxy, the dashboard can still crash when the connection breaks, also with `socksio`
  installed. Unset the variable that names the proxy, in upper and lower case, or turn that proxy off in the
  system settings, and set `NO_PROXY` as the page says.
- On Python 3.10.0 to 3.10.6 a hostile server can still stop the keys for about 10 seconds at a time, again and
  again. Use a newer Python.
- A run with very large steps can still slow the server down for everybody: see
  [C5](#every-key-works-while-a-request-is-running-c5).

Outside the dashboard, 0.7.2 still has these known issues of 0.7.1: `h11` can stall `cantus serve` or make it
hold a lot of memory, without a token; the LINE and Discord channels read a webhook request of any size before they
check it; a message of `cantus serve` at a failed
start or a Discord connection error can hold the password from the address of a proxy; and some optional packages have known weaknesses, more of them on Python 3.10. The
[serve page](../site/protocols/serve.md) describes the first two, the changelog all of them.

If 0.7.1 has ever crashed, or a proxy, another program or another computer may have received your token, replace
the token, and a password in `--url` or in the address of a proxy as well.

## How to read this guide

Each entry is a heading ending in an ID in parentheses; the [index](#index) lists them all. C entries are
about the command, N about `IntrospectionClient`, A about `CantusTUI` and a client of your own, P about
the panes and the text helpers, and I about the installation.

An entry with a "Before" and an "After" shows five blocks: code that worked on 0.7.1, what 0.7.1 printed for it, what 0.7.2
prints for the same code, the changed code, and what 0.7.2 prints for that. When this guide was written, the
first block was run on both versions and the changed code on 0.7.2; a test checks the 0.7.2 outputs again.
Where an example ends with an error, only the last line of the error is shown. These examples need
`pip install "cantus-agent[tui]==0.7.2"` (in a uv environment `uv pip install …`) and no server. A single block of
code, as in C3, N2, A1 and A3, shows a use that no test runs.

## The command

### A failed start or a crash ends with status 1 (C1)

When `cantus tui` finds at the start that the token cannot be sent, or that the URL, the proxy settings or the
TLS certificates cannot be used, it prints one line to stderr, `cantus tui: error: …`, and draws nothing. The TUI page
[lists the four lines](../site/tui.md#when-cantus-tui-does-not-start) and their causes. A mistake that shows
up later can still end in a crash with a long report, for example a proxy with a port above 65535. In both
cases the exit status is 1, and 0.7.1 had 0. A token that can be sent but that the server refuses is no such case: the
dashboard starts and shows `401`.

| You call | 0.7.1 | 0.7.2 |
|---|---|---|
| `cantus tui` in a shell | status 0 | status 1 |
| `cantus.cli.main(["tui", …])` | returns 0 | returns 1 |
| `cantus.tui.run_tui(…)` | returns `None` | raises `SystemExit(1)` |

A script that starts the dashboard, and `set -e` in a shell, now sees the failure. Leaving with `q` is
still 0, and a missing `tui` extra gave status 1 before as well.

Some tokens that 0.7.1 took are refused at the start: one with a space or a line break at its end, an API
key with a space at its start, and one with a tab or another control character inside. Most of these could
not be sent before either.

**Before (code for v0.7.1):**

```python before
from cantus.tui import run_tui

run_tui("http://localhost:abc")
print("the dashboard was closed")
```

What v0.7.1 prints, after its crash report:

```text output
the dashboard was closed
```

What v0.7.2 prints for the same code, to stderr:

```text refused
cantus tui: error: --url is not an address that can be used; check the host and the port
```

**After (v0.7.2):**

```python after
from cantus.tui import run_tui

try:
    run_tui("http://localhost:abc")
    print("the dashboard was closed")
except SystemExit as stop:
    print("the dashboard failed with status", stop.code)
```

What v0.7.2 prints; the line `cantus tui: error: --url is not an address that can be used; check the host and the port`
still goes to stderr, as with the old code:

```text output
the dashboard failed with status 1
```

A script that catches `SystemExit` like this one goes on, and ends with status 0 itself. To pass the failure
on, do not catch it, or add `raise` as the last line of the `except` block.

The report of a crash says less than before. When the error came from the built-in client, it names the kind
of error and the places in the code, but not the library's message, because that could hold your token or a
password. It can still hold what the server has sent, and a password in `--url` that does not stand in front
of an `@`. A report also shows the variables of the functions that the error came through. The built-in client
removes the token from them, unless the server sent it back as the id of the run whose steps were asked for; a
client of your own and its HTTP library do not. Read a report before you share
it.

### The poll interval has to be at least 0.01 seconds (C2)

`--poll-interval` takes a finite number of seconds, at least 0.01. With anything else `cantus tui` prints its
usage and one line with the reason to stderr, draws nothing, and exits with status 2. In 0.7.1 a negative number
hung the dashboard, `nan` refreshed without a pause and could hang it too, and with `0` and `inf` it never refreshed by itself. Values
below 0.01 that did work are refused as well. To switch automatic refresh
off, press `p`, or give a very long interval such as `1e9`.

`CantusTUI(poll_interval=...)` and `run_tui(url, poll_interval=...)` raise `ValueError` for the same values, and
for a `bool` or anything else that is no `int` or `float`. `run_tui()` looks at the token, the URL, the proxy
settings and the certificates first: when the token cannot be sent, or one of the others cannot be used, it raises
`SystemExit(1)`.

**Before (code for v0.7.1):**

```python before
from cantus.tui.app import CantusTUI

CantusTUI(poll_interval=0)
print("built")
```

What v0.7.1 prints:

```text output
built
```

What v0.7.2 prints for the same code:

```text refused
ValueError: poll_interval has to be a finite number of seconds, at least 0.01
```

**After (v0.7.2):**

```python after
from cantus.tui.app import CantusTUI

CantusTUI(poll_interval=1e9)
print("built")
```

What v0.7.2 prints:

```text output
built
```

### A request has 5 seconds and an answer 1 MiB (C3)

- **Time.** Each request has 5 seconds to connect and to receive the whole answer. One refresh sends two
  requests, one after the other, and the steps of a run are a third. In 0.7.1 the 5 seconds were for each
  phase, such as connecting or one read, so an answer that came slowly could take without end.
- **Size.** The body of an answer may have 1 MiB (1,048,576 bytes). That number cannot be changed.
- **Compression.** The client sends `Accept-Encoding: identity` and refuses an answer whose `Content-Encoding` names
  anything else. If a tunnel or proxy compresses, turn its compression off, or, when the server is on
  your own computer, connect without it. On a computer with a proxy set, set `NO_PROXY` before that, as the
  [warning about tokens](../site/tui.md#the-three-authentication-modes) says.

What you see depends on the answer that is missing. Without `/introspection`, the lists keep what they showed
last, or stay empty after a start; without `/health`, only the version is missing; without the steps of one
run, only the Inspector differs. Health names the endpoint and the reason, for example `/introspection timed
out`; the [TUI page](../site/tui.md#when-the-server-refuses-or-sends-odd-data) explains every text. A server
whose `/introspection` is larger than 1 MiB can no longer be shown: register fewer tools, or shorten their
descriptions.

`down (server unreachable)` now means that for both requests no connection was made, the connection broke, or
what came was not proper HTTP. A compressed answer, or one that is too large or late, has a text of its own.

If your server needs more time, start the dashboard from Python. Give the client the same `auth_mode` as
before, if you use a token. With an `http://` URL set `NO_PROXY` first here as well:

<!-- guide:exempt: draws the dashboard on your terminal until you leave -->
```python
from cantus.tui.app import CantusTUI
from cantus.tui.client import IntrospectionClient

app = CantusTUI(client=IntrospectionClient("http://127.0.0.1:8765", timeout=30))
app.run()
raise SystemExit(app.return_code)
```

Each request has a connection of its own and looks the server's name up again. If the name can no longer be
found while the dashboard runs, the server shows as unreachable, where 0.7.1 went on over its open
connection.

### Long lists and texts are cut on the screen (C4)

<!-- guide:prose: only what is drawn changes, there is no code to change -->

| Pane | Draws at most | One value |
|---|---|---|
| Sessions, Tools, Queue | 1000 rows, and 50,000 characters together | 500 characters; the argument names of a tool are left out whole after that, and the list ends with `, …` |
| Dataflow, Inspector | 1000 lines, and 50,000 characters together | 500; 80 on the arrows of Dataflow and in the first line of the Inspector |
| Permissions | 50,000 characters of paths; a list that was cut ends with `, …` | 500 |
| Health | everything | 24 for the version, the auth mode and the queue depth |

A value that was cut ends with `…`, which is not counted. The reason that a server gives for refusing is different:
it ends after 120 characters, without a mark. The first lines of Permissions and of the Inspector do not count towards
the 50,000. A code such as `\x1b` counts as the four characters
you see. The title in the pane's border says what is missing: `· 12 hidden` counts rows, lines or paths, and
`· long text cut` means that nothing is hidden but a value was shortened. To read everything, ask the server
itself: the [TUI page](../site/tui.md#when-a-server-sends-a-lot) has the command.

### Every key works while a request is running (C5)

<!-- guide:prose: nothing stops working, so there is no code to change -->

- In 0.7.1 the keys waited for the answer at the start, after `r` and after you selected a run. Now they
  work, `q` included. With a server that sends very much, a key can still take a moment right after a refresh.
  `r` does nothing while a refresh is running.
- The work for an encrypted connection runs in a thread of its own, because an `https://` server or proxy
  can ask for a key exchange that takes most of a second. With an `https://` URL or an `https://`
  proxy, the other side can still keep one processor core busy and leave the dashboard without data; press
  `q` to leave.
- The time between two refreshes is counted from the start of the dashboard, not from the end of the first
  refresh. A refresh that is due while another one runs is left out.
- When you move to another run, the Inspector shows its header and `(loading…)` until the steps come. If you
  press Enter on the run that is already shown, its old steps stay until the new ones come. The header follows
  each refresh, so for a moment it can be newer than the steps.
- When a run has ended and its steps are too large or late, the dashboard no longer asks for them at each
  refresh, because each request can keep the server busy for everybody. The Inspector says so. Press Enter there,
  or select the run anew, to ask once more; `r` does not. Steps that were asked for after the run had ended stay on the screen
  when a later request is late, without a remark. A run with very large steps can still slow the server down; the
  [TUI page](../site/tui.md#when-the-server-refuses-or-sends-odd-data) says when.
- After a refresh the highlight stays on its row while that row has the same id, also when several runs share
  it; otherwise it follows the run. When the run is no longer shown, the highlight goes to the first row, and
  the Inspector follows. Without any run the Inspector shows `(no session selected)`.
- Holding `Down` in the list sends up to one request for each run it passes; there is no pause before them. The
  TUI drops those it no longer needs, but the server may finish them. On a slow server, press the key once at a
  time.

## The client

### `timeout` is for the whole request, and has to be a number (N1)

`IntrospectionClient(timeout=)` was the limit of each phase, such as connecting or one read. It is now the
time to connect and to receive the whole answer, so a value that was enough for a slow server may be too
short. It has to be a finite `int` or `float` above 0: `None`, `httpx.Timeout`, 0, infinity, `True` and a
number too large for a `float` raise `ValueError`.

**Before (code for v0.7.1):**

```python before
from cantus.tui.client import IntrospectionClient

IntrospectionClient("http://127.0.0.1:8765", timeout=None)
print("built")
```

What v0.7.1 prints:

```text output
built
```

What v0.7.2 prints for the same code:

```text refused
ValueError: timeout has to be a finite number of seconds above 0
```

**After (v0.7.2):**

```python after
from cantus.tui.client import IntrospectionClient

IntrospectionClient("http://127.0.0.1:8765", timeout=60)
print("built")
```

What v0.7.2 prints:

```text output
built
```

### `FetchResult.error` has new values (N2)

`cantus.tui.client` exports a constant for each of these three. Compare with them; do not search the text of
any other `error`, which may change.

- **`TIMED_OUT`**, `timed out`: the request was sent, and the whole answer did not come in time. `status` is
  `None`, also when the status had come and the body had not. In 0.7.1 this was `ReadTimeout: …`, or no error
  at all while the answer kept coming.
- **`TOO_LARGE`**, `response too large`: the body has more than 1 MiB. `status` is that of the answer.
- **`COMPRESSED`**, `compressed response`: the answer has a `Content-Encoding` other than `identity`, in upper or lower
  case; an empty one counts as none. `status` is that of the answer. 0.7.1 unpacked the encodings that httpx knows.

<!-- guide:exempt: needs a server that answers too slowly, and a page test may open no connection -->
```python
from cantus.tui.client import TIMED_OUT, FetchResult


def is_slow(result: FetchResult) -> bool:
    return result.error == TIMED_OUT  # 0.7.1: (result.error or "").startswith("ReadTimeout")
```

- These three come before anything the status would mean. `workflow()` gives an error for a `404` that is late,
  too large or compressed, not "no trace"; a compressed `401` does not say its reason, and a compressed
  redirect is `compressed response`.
- When no connection was made in time, `error` begins with `ConnectTimeout: `. Behind an `http://` proxy the
  proxy counts: a proxy that takes the request for an `http://` server and then stays silent gives `TIMED_OUT`,
  and one that never opens the way to an `https://` server gives `ConnectTimeout: `. A refused connection is
  still `ConnectError: …`.
- Over TLS, a request that was given up, because its time was over or because you cancelled it, can leave work
  behind that nothing can stop. The other requests of the client wait for that work, until one second after the
  request was given up. If it still goes on then, they fail with
  `ConnectError: the last TLS connection is still being worked on`, and so does every later one, at once, until it ends.
- Redirects are not followed, as before. One with an odd target no longer raises an exception and no longer
  gives `invalid run id`: it is an error with its status, such as `HTTP 302`. If an `http://` URL is
  redirected to `https://`, a token has already gone out without encryption: replace it.
- A connection that breaks, TLS included, or an answer that is not proper HTTP is an error without a `status`.
  Some of these raised an exception in 0.7.1. With a SOCKS proxy they still can. The client does not accept
  HTTP/2.
- A library's message in `error` is cut after 500 characters, and a URL with a wrong or missing scheme, if the
  constructor accepts it, gets a fixed text.

### An unusable setting raises when the client is made, and the types differ (N3)

`IntrospectionClient(...)` looks at the token, the certificates, the URL and the proxy settings, and raises
for a mistake that it can see there:

| Setting | Raises |
|---|---|
| token | `ValueError`. For a character that is not ASCII it was `UnicodeEncodeError`; for a space or line break at the end 0.7.1 raised nothing |
| URL | `httpx.InvalidURL`, also for a port above 65535, which 0.7.1 found at the first request; a `ValueError` for a host such as `xn--a` |
| proxy | `httpx.InvalidURL`, `ValueError`, or `ImportError` for a SOCKS proxy without `socksio` |
| `SSL_CERT_FILE` | an `OSError`, unless an old httpx ignores the path |

Other mistakes show at the first request: a URL such as `localhost:8765`, without `http://`, is accepted here
and then gives a `FetchResult` with an error, and a wrong `SSL_CERT_DIR` raises nothing. A method raises
`ValueError` too when the token in the environment has become unusable since; a proxy setting that has become
unusable gives a `FetchResult` with an error.

**Before (code for v0.7.1):**

```python before
import os

from cantus.tui.client import IntrospectionClient

os.environ["CANTUS_SERVE_BEARER_TOKEN"] = "通行碼"
try:
    IntrospectionClient("http://127.0.0.1:8765", auth_mode="bearer")
except UnicodeEncodeError:
    print("set the token again")
```

What v0.7.1 prints:

```text output
set the token again
```

What v0.7.2 prints for the same code:

```text refused
ValueError: CANTUS_SERVE_BEARER_TOKEN holds a character that cannot be sent in an HTTP header
```

**After (v0.7.2):**

```python after
import os

from cantus.tui.client import IntrospectionClient

os.environ["CANTUS_SERVE_BEARER_TOKEN"] = "通行碼"
try:
    IntrospectionClient("http://127.0.0.1:8765", auth_mode="bearer")
except ValueError:  # also catches the UnicodeEncodeError of 0.7.1
    print("set the token again")
```

What v0.7.2 prints:

```text output
set the token again
```

### An exception from the client says less (N4)

<!-- guide:prose: the message is gone on purpose, no code brings it back -->

An exception that leaves the client is a new one, so that a report does not show the token or password that
the first one held. It has the same type, or the nearest base type that can be made again. Its text is fixed,
or names the type and the places in the code. The library's message, `__cause__` and attributes such as
`errno`, `filename` or `request` are gone. Catch the type, and do not read the text.

An exception group is made again as well, and may have fewer members and levels than the first one. As before,
`except OSError` does not catch an `OSError` inside a group.

`repr()` of the client shows `***` for everything in front of the last `@`. A login without `@` and the host
after it, and a password in the path or after a `?`, still show. With an `@` in a path or query the host it
shows can be wrong: do not read the host from there.

### Each request has a connection of its own, and a closed client answers (N5)

After `aclose()`, a request gives a `FetchResult` with the error `client closed`; it raised `RuntimeError`.
A request that is running when the client is closed ends the same way, and `aclose()` waits half a second at
most for it. Work on a TLS connection can go on in a daemon thread for a while; it does not keep Python from
ending. If the program ends while that work still goes on, it can in rare cases crash at its very end; from v0.7.3
the `cantus tui` command avoids Python's end then, a program of your own does not. Remember in your own code that you closed a client; do not compare the text.

**Before (code for v0.7.1):**

```python before
import asyncio

from cantus.tui.client import IntrospectionClient


async def main() -> None:
    client = IntrospectionClient("http://127.0.0.1:8765")
    await client.aclose()
    try:
        await client.health()
        print("asked the server")
    except RuntimeError:
        print("already closed")


asyncio.run(main())
```

What v0.7.1 prints:

```text output
already closed
```

What v0.7.2 prints for the same code:

```text refused
asked the server
```

**After (v0.7.2):**

```python after
import asyncio

from cantus.tui.client import IntrospectionClient


async def main() -> None:
    client = IntrospectionClient("http://127.0.0.1:8765")
    await client.aclose()
    result = await client.health()
    print("asked the server" if result.ok else result.error)


asyncio.run(main())
```

What v0.7.2 prints:

```text output
client closed
```

No connection is kept for the next request, and no cookie either. The token and the proxy settings are read at
every request, no longer once: from the environment, and on Windows and macOS the proxy from the system settings
too.

**All clients of one process share the environment.** If you change `CANTUS_SERVE_BEARER_TOKEN` for a second
server while a first client with the same `auth_mode` is still in use, for example in a notebook, the first server receives the second
token at the next request. Close the first client before you change the variable, or use a process of its own for
each server.

For tests that reached inside: the private `_client` is gone, and setting it does nothing, so such a test now
opens a real connection. Give `CantusTUI(client=...)` a client of your own, or use a server on loopback.

### The client needs asyncio (N6)

<!-- guide:prose: the old way needs a package that cantus does not install -->

`IntrospectionClient` has to run under asyncio. In 0.7.1 it also happened to work under Trio, which was never
documented; now a request there raises `RuntimeError: no running event loop`. Call it from code that
`asyncio.run(...)` runs. `cantus tui` is not affected.

## The app and a client of your own

### The app starts before its first refresh is done (A1)

`CantusTUI` was ready only after its first refresh, and `await app.action_refresh()` returned when the
refresh was done. Both now return at once, and the requests run in Textual workers. A test that reads a pane
right after either has to wait for the workers.

**Before (code for v0.7.1):**

```python before
import asyncio

from cantus.tui.app import CantusTUI
from cantus.tui.client import FetchResult
from cantus.tui.widgets import SessionsPane


class OneRun:
    async def snapshot(self) -> FetchResult:
        await asyncio.sleep(1)
        return FetchResult(ok=True, data={"sessions": [{"id": "run-1"}]}, status=200)

    async def health(self) -> FetchResult:
        return FetchResult(ok=True, data={"cantus_version": "0.7.2"}, status=200)

    async def workflow(self, run_id: str) -> FetchResult:
        return FetchResult(ok=True, data={"steps": []}, status=200)

    async def aclose(self) -> None:
        pass


async def main() -> None:
    app = CantusTUI(client=OneRun())
    async with app.run_test():
        print("runs:", app.query_one(SessionsPane).row_count)


asyncio.run(main())
```

What v0.7.1 prints:

```text output
runs: 1
```

What v0.7.2 prints for the same code:

```text refused
runs: 0
```

**After (v0.7.2):**

```python after
import asyncio

from cantus.tui.app import CantusTUI
from cantus.tui.client import FetchResult
from cantus.tui.widgets import SessionsPane


class OneRun:
    async def snapshot(self) -> FetchResult:
        await asyncio.sleep(1)
        return FetchResult(ok=True, data={"sessions": [{"id": "run-1"}]}, status=200)

    async def health(self) -> FetchResult:
        return FetchResult(ok=True, data={"cantus_version": "0.7.2"}, status=200)

    async def workflow(self, run_id: str) -> FetchResult:
        return FetchResult(ok=True, data={"steps": []}, status=200)

    async def aclose(self) -> None:
        pass


async def main() -> None:
    app = CantusTUI(client=OneRun())
    async with app.run_test():
        await app.workers.wait_for_complete()
        print("runs:", app.query_one(SessionsPane).row_count)


asyncio.run(main())
```

What v0.7.2 prints:

```text output
runs: 1
```

`wait_for_complete()` waits for the workers that run at that moment. The steps of a run are asked for at the
end of a refresh, so it can return while the Inspector still shows `(loading…)`. After you move the cursor it can
raise `WorkerCancelled`, when a request that the move cancelled has not ended yet. In both cases, look for a text
that only the run you want has. `[0]`, the start of a first step, is not enough after a move: it can still be that
of the run before. `pilot` is from `async with app.run_test() as pilot:`:

<!-- guide:exempt: a part of a test, there is no old call to replace -->
```python
for _ in range(100):
    if "summary of run-2" in app.query_one(InspectorPane).body:  # what your client answers for that run
        break
    await pilot.pause(0.05)
else:
    raise AssertionError("the steps did not come")
```

In the app itself, do not wait for the workers inside a handler such as `action_refresh()`: no key works meanwhile.
To act on new data, wrap the pane's update method, for example `update_sessions()`, in `on_mount()`, as
[A4](#a-refresh-posts-no-rowhighlighted-a4) does with `show_run()`.

- `action_refresh()` does nothing while a refresh is running. The handlers of the Sessions table return at
  once, too.
- The `on_worker_state_changed` of a subclass sees the app's two workers as well, and
  `app.workers.cancel_all()` ends them. The names of their groups are not promised.
- Private methods changed: `_refresh_inspector` is gone, `_tick` is no coroutine, and `_fetch` works only
  inside a worker.

### An exception of your client arrives as `WorkerFailed` (A2)

An exception that your own client raises still ends the app, with return code 1. `run_test()` now raises
Textual's `WorkerFailed`, with the original in its `error`. If the `repr()` of the original fails, `error` is a
`RuntimeError` whose `__cause__` is the original.

**Before (code for v0.7.1):**

```python before
import asyncio

from cantus.tui.app import CantusTUI
from cantus.tui.client import FetchResult


class Broken:
    async def snapshot(self) -> FetchResult:
        raise LookupError("no canned answer")

    async def health(self) -> FetchResult:
        return FetchResult(ok=True, data={}, status=200)

    async def workflow(self, run_id: str) -> FetchResult:
        return FetchResult(ok=True, data=None, status=404)

    async def aclose(self) -> None:
        pass


async def main() -> None:
    try:
        async with CantusTUI(client=Broken()).run_test() as pilot:
            await pilot.pause()
    except LookupError as error:
        print("the client failed:", type(error).__name__)


asyncio.run(main())
```

What v0.7.1 prints:

```text output
the client failed: LookupError
```

What v0.7.2 prints for the same code:

```text refused
textual.worker.WorkerFailed: Worker raised exception: LookupError('no canned answer')
```

**After (v0.7.2):**

```python after
import asyncio

from textual.worker import WorkerFailed

from cantus.tui.app import CantusTUI
from cantus.tui.client import FetchResult


class Broken:
    async def snapshot(self) -> FetchResult:
        raise LookupError("no canned answer")

    async def health(self) -> FetchResult:
        return FetchResult(ok=True, data={}, status=200)

    async def workflow(self, run_id: str) -> FetchResult:
        return FetchResult(ok=True, data=None, status=404)

    async def aclose(self) -> None:
        pass


async def main() -> None:
    try:
        async with CantusTUI(client=Broken()).run_test() as pilot:
            await pilot.pause()
    except WorkerFailed as failed:
        print("the client failed:", type(failed.error).__name__)


asyncio.run(main())
```

What v0.7.2 prints:

```text output
the client failed: LookupError
```

In both versions Textual also prints its report to stderr, although you caught the exception. Here it ends with
`LookupError: no canned answer`. Such a report shows variables and messages, and `failed.error` has the message
too, so do not write either to a log that others read: a token can be in it.

- Raise an `Exception`. The exception behind `pytest.fail()` is not one: after it the refreshes stop and the app
  gives no sign of it. asyncio may log the traceback once the app has ended. `KeyboardInterrupt` and `SystemExit` end the program. After a `CancelledError` of its own, the next
  refresh asks again.
- Once the user has begun to leave, an exception of a call no longer ends the app: only the name of its class
  goes to Textual's log. An exception from `aclose()` still comes out of `app.run()`, in place of
  the report of a crash if there was one.
- The return code of a crash, or one that you gave to `exit()`, is no longer replaced by 0.

### Calls of your client are cancelled, and need a time limit of their own (A3)

The app cancels a call for a run's steps when another run is selected, when the same one is opened again with
Enter, and when a refresh no longer has the run. None of these cancels a refresh. When the user leaves, or the
app crashes, it cancels every call.

- Let `asyncio.CancelledError` pass. A client that raises something else when it is cancelled ends the app,
  unless the user is leaving. When the user leaves, the app waits half a second in all for calls that go on;
  a client that swallows every cancellation still holds `app.run()`.
- The app needs at most two calls at a time, one of a refresh and one for steps. Cancelled ones that have not ended
  yet come on top, and `aclose()` can be called while they run. What a cancelled call still answers is dropped.
- The app sets no time limit for your calls, and starts no other refresh before the last one has ended. Give
  each call a limit, catch the timeout, and return a result: an exception would end the app
  ([A2](#an-exception-of-your-client-arrives-as-workerfailed-a2)). With `TIMED_OUT` the panes say `timed out`, and after
  `TIMED_OUT` or `TOO_LARGE` the steps of a run that has ended are not asked for again at a refresh. Do
  the same for the errors of your HTTP library, such as a refused connection, with a text of your own in `error`:
  the report of a crash can show your token.

<!-- guide:exempt: a part of a class, there is no old call to replace -->
```python
async def snapshot(self) -> FetchResult:
    try:
        return await asyncio.wait_for(self.ask_the_server(), timeout=5)
    except asyncio.TimeoutError:
        return FetchResult(ok=False, error=TIMED_OUT)
```

On Python 3.10 and 3.11 `asyncio.wait_for()` can lose a cancellation that comes at the same moment as the answer. The
app drops what a cancelled call answers; code of your own that goes on after the call has to allow for that.

### A refresh posts no `RowHighlighted` (A4)

A refresh rebuilds the Sessions table without posting `RowHighlighted`. So a subclass no longer gets the event
for the first run after the start, nor when the selected run is gone and the highlight goes to the first row.
To follow the selected run, use `InspectorPane.show_run()`: the app calls it for each new selection, and more
than once for the same one. `run_id` is `None` without any run, and `"?"` for a run without a usable id. The example follows different
ids only: it does not notice a move between two runs with the same id.

**Before (code for v0.7.1):**

```python before
import asyncio

from cantus.tui.app import CantusTUI
from cantus.tui.client import FetchResult
from cantus.tui.widgets import SessionsPane


class OneRun:
    async def snapshot(self) -> FetchResult:
        return FetchResult(ok=True, data={"sessions": [{"id": "run-1"}]}, status=200)

    async def health(self) -> FetchResult:
        return FetchResult(ok=True, data={"cantus_version": "0.7.2"}, status=200)

    async def workflow(self, run_id: str) -> FetchResult:
        return FetchResult(ok=True, data={"steps": []}, status=200)

    async def aclose(self) -> None:
        pass


class MyTUI(CantusTUI):
    def on_mount(self) -> None:
        self.followed: list[str | None] = []

    def on_data_table_row_highlighted(self) -> None:
        self.followed.append(self.query_one(SessionsPane).current_run_id())


async def main() -> None:
    app = MyTUI(client=OneRun())
    async with app.run_test() as pilot:
        await app.workers.wait_for_complete()
        await pilot.pause()
        print("followed:", app.followed)


asyncio.run(main())
```

What v0.7.1 prints:

```text output
followed: ['run-1']
```

What v0.7.2 prints for the same code:

```text refused
followed: []
```

**After (v0.7.2):**

```python after
import asyncio

from cantus.tui.app import CantusTUI
from cantus.tui.client import FetchResult
from cantus.tui.widgets import InspectorPane


class OneRun:
    async def snapshot(self) -> FetchResult:
        return FetchResult(ok=True, data={"sessions": [{"id": "run-1"}]}, status=200)

    async def health(self) -> FetchResult:
        return FetchResult(ok=True, data={"cantus_version": "0.7.2"}, status=200)

    async def workflow(self, run_id: str) -> FetchResult:
        return FetchResult(ok=True, data={"steps": []}, status=200)

    async def aclose(self) -> None:
        pass


class MyTUI(CantusTUI):
    def on_mount(self) -> None:
        self.followed: list[str | None] = []
        inspector = self.query_one(InspectorPane)
        show_run = inspector.show_run

        def follow(run_id, session, data, problem=None) -> None:
            if self.followed[-1:] != [run_id]:  # it is called more than once for a run
                self.followed.append(run_id)
            show_run(run_id, session, data, problem)

        inspector.show_run = follow


async def main() -> None:
    app = MyTUI(client=OneRun())
    async with app.run_test() as pilot:
        await app.workers.wait_for_complete()
        await pilot.pause()
        print("followed:", app.followed)


asyncio.run(main())
```

What v0.7.2 prints:

```text output
followed: ['run-1']
```

- A key, a click or `move_cursor()` still posts the event and still selects. Several moves that the app hears of
  together send one request, for the last. An event for the same row, such as another column, sends none.
- A refresh asks for the steps of the selected run once at most, and not at all while a request for them is on
  its way. After an answer that was too large or late it asks again only if it brought a list and the run had not
  ended when that request was sent. In 0.7.1 it asked up to three times.
- `CantusTUI` now binds `enter`. In the Inspector, while the app no longer asks for the steps of a run that had
  ended, the key asks for them once more; at any other time it goes on, to a `key_enter()` of your subclass for example. A binding of your own for
  `enter` replaces it, and then the Inspector's `Press Enter to try again` is not true.
- The steps are drawn only while the cursor is still on their run. If your code moves the cursor inside
  `prevent(DataTable.RowHighlighted)`, the Inspector follows at the next refresh, `r` or Enter.

## The panes and the text helpers

### The text helpers return a limited text (P1)

`format_replay()` and `format_dataflow()` return at most 1000 lines and 50,000 characters, then a last line
such as `… 500 more not shown`. `format_step()` cuts each value after 500 characters. `format_dataflow()`
cuts the two values of an edge line after 80, and `format_inspector_header()` its source and status too. The
guide for 0.7.1 said that these helpers return the text shown on screen: that is still so, but it is no longer
the whole text. To have a line for every step, format each one:

**Before (code for v0.7.1):**

```python before
from cantus.tui.widgets import format_replay

steps = [{"index": n, "kind": "action", "type": "demo", "summary": "ok"} for n in range(1500)]
print(format_replay(steps).splitlines()[-1])
```

What v0.7.1 prints:

```text output
[1499] action :: demo :: ok
```

What v0.7.2 prints for the same code:

```text refused
… 500 more not shown
```

**After (v0.7.2):**

```python after
from cantus.tui.widgets import format_step

steps = [{"index": n, "kind": "action", "type": "demo", "summary": "ok"} for n in range(1500)]
print([format_step(step) for step in steps][-1])
```

What v0.7.2 prints:

```text output
[1499] action :: demo :: ok
```

A long value is still cut in these lines. To keep everything, for example in a file, use the data itself, such
as `json.dumps(steps)`.

### A pane sets its own title at every update (P2)

A pane writes its notices, such as `· 12 hidden`, into `border_title`, so a title that you set once is gone
after the next update. Set `BORDER_TITLE` on a subclass.

**Before (code for v0.7.1):**

```python before
import asyncio

from textual.app import App, ComposeResult

from cantus.tui.widgets import ToolsPane


class MyApp(App[None]):
    def compose(self) -> ComposeResult:
        yield ToolsPane()


async def main() -> None:
    app = MyApp()
    async with app.run_test():
        pane = app.query_one(ToolsPane)
        pane.border_title = "My tools"
        pane.update_tools([{"name": "echo"}], set())
        print(pane.border_title)


asyncio.run(main())
```

What v0.7.1 prints:

```text output
My tools
```

What v0.7.2 prints for the same code:

```text refused
Tools
```

**After (v0.7.2):**

```python after
import asyncio

from textual.app import App, ComposeResult

from cantus.tui.widgets import ToolsPane


class MyTools(ToolsPane):
    BORDER_TITLE = "My tools"


class MyApp(App[None]):
    def compose(self) -> ComposeResult:
        yield MyTools()


async def main() -> None:
    app = MyApp()
    async with app.run_test():
        pane = app.query_one(MyTools)
        pane.update_tools([{"name": "echo"}], set())
        print(pane.border_title)


asyncio.run(main())
```

What v0.7.2 prints:

```text output
My tools
```

### Panes know the drawn rows only, and all have a border (P3)

<!-- guide:prose: needs a running Textual application, and the change is what is not there -->

- `row_count` and `get_row_at()` know the drawn rows only, and `.body` of a text pane is the text as drawn.
  `current_run_id()` and `current_session()` find a run among the drawn rows, but still return its whole id and
  its whole `dict`. To find any other run, search the list that you gave to `update_sessions()`.
- When `update_sessions()` no longer draws the selected run, the cursor goes to the first row, and it cannot go
  past the last row drawn. While the row has the same id, or still has none, the cursor stays on it.
- All seven panes bring a round border of their own. In `cantus tui`, Tools, Permissions, Dataflow and
  Inspector had none, and in another app no pane had one. Such a pane is two rows and two columns smaller
  inside, so a style such as `max-height: 5` now shows three lines. Write `border: none` to get the old size;
  the notices are not drawn then.
- `CantusTUI.CSS` no longer has the borders of `#sessions`, `#queue` and `#health`. They are in the panes.
- `update_sessions()`, `update_tools()` and `update_queues()` call the pane's `mark_malformed()` for
  something that is no list, so your override of it runs there too.

### `reachable` and `show_run()` mean more (P4)

<!-- guide:prose: matters only to code that drives or overrides these panes -->

- `HealthPane.update_health(reachable=False)` now means that for both requests no connection was made, the
  connection broke, or what came was not proper HTTP. `reachable` is true when an endpoint
  answered, and also when a request was sent and timed out. This corrects T4 of the guide for 0.7.1.
- The app calls `InspectorPane.show_run()` more often: with `LOADING_TEXT`, a new constant of
  `cantus.tui.widgets`, as `problem` while the steps are on their way, and again with the same `data` when only
  the header changes. An override must not change `data` in place.
- When the steps of a run that has ended are late or too large, `problem` is a whole sentence that begins with
  `TIMED_OUT` or `TOO_LARGE`, not the constant alone. Compare with `startswith()`.
  When steps that were asked for after the run had ended are on the screen, and a later request for them is late,
  `show_run()` is not called for that answer.

## The installation

### The `tui` extra names three more packages (I1)

<!-- guide:prose: the installer resolves it, there is no code to change -->

`cantus-agent[tui]` now asks for `rich>=14.2`, `anyio>=4.16,<5` and `httpcore>=1.0.9,<2`. All three came with
Textual and httpx before. An installer upgrades an older one, or reports a conflict when another package of
yours holds it back: loosen that pin. Do not force an httpcore outside this range: the client was not tested with
one, and 1.0.9 is the first that asks for an h11 without CVE-2025-43859.

## Index

- [C1](#a-failed-start-or-a-crash-ends-with-status-1-c1): A failed start or a crash ends with status 1
- [C2](#the-poll-interval-has-to-be-at-least-001-seconds-c2): The poll interval has to be at least 0.01 seconds
- [C3](#a-request-has-5-seconds-and-an-answer-1-mib-c3): A request has 5 seconds and an answer 1 MiB
- [C4](#long-lists-and-texts-are-cut-on-the-screen-c4): Long lists and texts are cut on the screen
- [C5](#every-key-works-while-a-request-is-running-c5): Every key works while a request is running
- [N1](#timeout-is-for-the-whole-request-and-has-to-be-a-number-n1): `timeout` is for the whole request, and has to be a number
- [N2](#fetchresulterror-has-new-values-n2): `FetchResult.error` has new values
- [N3](#an-unusable-setting-raises-when-the-client-is-made-and-the-types-differ-n3): An unusable setting raises when the client is made, and the types differ
- [N4](#an-exception-from-the-client-says-less-n4): An exception from the client says less
- [N5](#each-request-has-a-connection-of-its-own-and-a-closed-client-answers-n5): Each request has a connection of its own, and a closed client answers
- [N6](#the-client-needs-asyncio-n6): The client needs asyncio
- [A1](#the-app-starts-before-its-first-refresh-is-done-a1): The app starts before its first refresh is done
- [A2](#an-exception-of-your-client-arrives-as-workerfailed-a2): An exception of your client arrives as `WorkerFailed`
- [A3](#calls-of-your-client-are-cancelled-and-need-a-time-limit-of-their-own-a3): Calls of your client are cancelled, and need a time limit of their own
- [A4](#a-refresh-posts-no-rowhighlighted-a4): A refresh posts no `RowHighlighted`
- [P1](#the-text-helpers-return-a-limited-text-p1): The text helpers return a limited text
- [P2](#a-pane-sets-its-own-title-at-every-update-p2): A pane sets its own title at every update
- [P3](#panes-know-the-drawn-rows-only-and-all-have-a-border-p3): Panes know the drawn rows only, and all have a border
- [P4](#reachable-and-show_run-mean-more-p4): `reachable` and `show_run()` mean more
- [I1](#the-tui-extra-names-three-more-packages-i1): The `tui` extra names three more packages
