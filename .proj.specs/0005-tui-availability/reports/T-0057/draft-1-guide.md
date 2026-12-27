# Migrating cantus v0.7.1 → v0.7.2

> **This patch release changes how `cantus tui` behaves, and breaks some code that imports from
> `cantus.tui`.** The keys work while the dashboard waits for a server, every request ends after 5
> seconds, and an answer of more than 1 MiB is refused. When a setting cannot be used, or after a
> crash, the command exits with status 1; it was 0. Pins such as `~=0.7.0`, `>=0.7` and `cantus-agent[tui]>=0.7.1` receive this
> release.
>
> To stay where you are, pin the exact version, with your extras:
> `pip install "cantus-agent[tui]==0.7.1"`. The crash report of 0.7.1 can show your token, and 0.7.1 can
> stop reacting to keys. If you stay, follow the
> [warning about tokens](../site/tui.md#the-three-authentication-modes) and connect only to a server you
> trust.

If you never start `cantus tui` and never import from `cantus.tui`, at most [I1](#the-tui-extra-names-three-more-packages-i1)
concerns you. This guide is about the dashboard only; the [changelog](../../CHANGELOG.md) also has what
changed for the Discord channel.
If you only use the command, read the entries that begin with C. The others are for code that uses the
client, the app or the panes, tests included.

These risks have **not** changed: with an `http://` URL, a proxy in your environment or system settings can
receive your token; another program can receive it when you write `localhost`, or when it takes the port after
your server has stopped; and what a server sends back is shown, your token included. The
[TUI page](../site/tui.md#the-three-authentication-modes) says how to avoid each of them.

## How to read this guide

Each entry is a heading ending in an ID in parentheses; the [index](#index) lists them all. C entries are
about the command, N about `IntrospectionClient`, A about `CantusTUI` and a client of your own, P about
the panes and the text helpers, and I about the installation.

An entry with code shows five blocks: code that worked on 0.7.1, what 0.7.1 printed for it, what 0.7.2
prints for the same code, the changed code, and what 0.7.2 prints for that. When this guide was written, the
first block was run on both versions and the changed code on 0.7.2; a test checks the 0.7.2 outputs again. The examples need
`pip install "cantus-agent[tui]==0.7.2"` and no server.

## The command

### A failed start or a crash ends with status 1 (C1)

When `cantus tui` finds at the start that the token, the URL, the proxy settings or the TLS certificates
cannot be used, it now prints one line that begins with `cantus tui: error:` and exits with status 1. Not
every wrong setting can be found then: a proxy with a port above 65535 still ends in a crash. After a crash
it prints a report, as before, and exits with status 1 as well. In both cases 0.7.1 exited with status 0. A script
that starts the dashboard, and `set -e` in a shell, now sees the failure. Leaving with `q` is still 0.

Tokens that 0.7.1 accepted and could not send are refused at the start: those with a space or a line
break at the end, or with `api-key` at the start. A tab or another control character inside a token is
refused too. The TUI page
[lists the four lines](../site/tui.md#when-cantus-tui-does-not-start) and their causes.

`run_tui()` returned in all these cases. Now it raises `SystemExit(1)`, and returns only when the user
leaves:

**Before (code for v0.7.1):**

```python before
from cantus.tui import run_tui

run_tui("http://localhost:abc")
print("the dashboard was closed")
```

What v0.7.1 prints (after its crash report):

```text output
the dashboard was closed
```

What v0.7.2 prints for the same code:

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

What v0.7.2 prints:

```text output
the dashboard failed with status 1
```

The report of a crash no longer has the token, the password in `--url` or that of a proxy. When the error
came from the connection, it names the kind of error and the places in the code, without the library's
message. It can still show what the server has sent, so read it before you share it.

<!-- T-0068: entry C2 goes here, about the poll interval. To be written from the
merged ticket: which values are refused (negative, nan, 0, inf), the line, status 2, and whether
run_tui and CantusTUI refuse them too. 0 and inf start on 0.7.1, so this
breaks for whoever uses them: say what to write instead. -->

### Each request has 5 seconds, each answer 1 MiB, and none may be compressed (C3)

<!-- guide:prose: these are limits of the command, there is no code to change -->

- A request ends after 5 seconds in all, connecting included. In 0.7.1 only each single read had 5
  seconds, so an answer that came slowly could take without end. Health now shows, for example,
  `/introspection timed out`; 0.7.1 called a silent endpoint `unreachable`, and said nothing about one that
  kept sending slowly.
- An answer may have 1 MiB (1,048,576 bytes). A server with very many tools, or very long descriptions,
  can no longer be shown: register fewer, or shorten them. The number cannot be changed.
- A compressed answer is refused. If a tunnel or proxy compresses, connect without it or turn its
  compression off.

If your server needs more than 5 seconds, start the dashboard from Python, with a client that has more
time: `CantusTUI(client=IntrospectionClient(url, timeout=30)).run()`, with `CantusTUI` from
`cantus.tui.app` and `IntrospectionClient` from `cantus.tui.client`. If you use a token, give the client
the same `auth_mode` as before. A crash does not change the exit status then: end the script with
`raise SystemExit(app.return_code)`, where `app` is the `CantusTUI`.

Every request now has a connection of its own and looks the server's name up again. If the name can no longer
be found while the dashboard runs, it shows the server as unreachable, where 0.7.1 went on over its open
connection. The system's proxy settings are read again as well.

`down (server unreachable)` now means that for both requests no connection was made, the connection broke, or
what came was no proper HTTP. A slow server is no longer called that. The
[TUI page](../site/tui.md#when-the-server-refuses-or-sends-odd-data) explains every text.

### Long lists and texts are cut on the screen (C4)

<!-- guide:prose: only what is drawn changes, there is no code to change -->

A pane draws its first 1000 rows or lines, and fewer when these have more than 50,000 characters together.
A value is cut after 500 characters, in some places earlier. The title in the pane's border then ends with
`· 12 hidden` or `· long text cut`. To read everything, ask the server itself: the
[TUI page](../site/tui.md#when-a-server-sends-a-lot) has the command.

### Every key works while a request is running (C5)

<!-- guide:prose: nothing stops working, so there is no code to change -->

That includes `q`. In 0.7.1 the keys waited for the answer at the start, after `r`, and after you selected
a run. `r` does nothing while a refresh is running.
When you move to another run, the Inspector shows its header and `(loading…)` until the steps come. After a
refresh the highlight stays on its row while that row has the same id, also when several runs share it;
otherwise it follows the run. When the run is no longer shown, the highlight goes to the first row, and the
Inspector shows `(loading…)` for that one.

There is no pause before the request for a run's steps: holding `Down` in the list sends up to one request
for each run it passes. The TUI drops the ones it no longer needs, but the server may finish them. On a slow
server, press the key once at a time.

## The client

### `timeout` is for the whole request, and has to be a number (N1)

`IntrospectionClient(timeout=)` was the limit of each read. It is now the time for the whole request,
connecting included, so a value that was enough for a slow server may be too short. It has to be a finite
`int` or `float` above 0: `None`, `httpx.Timeout`, 0 and infinity raise `ValueError`.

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

| Constant | `error` | When | `status` | In 0.7.1 |
|---|---|---|---|---|
| `TIMED_OUT` | `timed out` | the request was sent, to the server or to a proxy that took it, and the whole answer did not come in time, even when a status had | `None` | `ReadTimeout: …`, or no error |
| `TOO_LARGE` | `response too large` | the body has more than 1 MiB | the answer's | the answer was taken |
| `COMPRESSED` | `compressed response` | the answer has a `Content-Encoding` other than `identity` | the answer's | the answer was unpacked |

<!-- guide:exempt: needs a server that answers too slowly, and a page test may open no connection -->
```python
from cantus.tui.client import TIMED_OUT, FetchResult


def is_slow(result: FetchResult) -> bool:
    return result.error == TIMED_OUT  # 0.7.1: (result.error or "").startswith("ReadTimeout")
```

- `TOO_LARGE` and `COMPRESSED` come before the status. `workflow()` gives an error for such a `404`, not
  "no trace", and a `401` that is compressed does not say its reason. So does `TIMED_OUT` for a late `404`.
- A request that was not connected in time has an `error` that begins with `ConnectTimeout: `. A refused
  connection is still `ConnectError: …`.
- Every redirect gives `HTTP 302` (or its number) with the `status`. An odd target raised an exception in
  0.7.1, or gave `invalid run id`.
- A TLS connection that breaks, or an answer that is no proper HTTP, is an error without a `status`. Some of
  these raised an exception in 0.7.1.
- A library's message in `error` has 500 characters at most, and a URL that begins with neither `http://` nor
  `https://` gets a fixed text.

### An unusable setting raises when the client is made, and the types differ (N3)

`IntrospectionClient(...)` checks the token, the certificates, the URL and the proxy settings.

- A URL that cannot be used raises `httpx.InvalidURL`, or a `ValueError` for a host such as `xn--a`. A proxy
  setting raises one of these two or `ImportError`, and `SSL_CERT_FILE` an `OSError`. A mistake in
  `SSL_CERT_DIR` raises nothing. `except Exception` around the constructor catches them all.
- An unusable token raises `ValueError`. For a character that is not ASCII it was `UnicodeEncodeError`, and
  for a space or line break at the end nothing was raised. A method raises it too when the token in the
  environment has become unusable since.
- A port above 65535 and a host such as `xn--a` are refused here; before, the first request failed.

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

So that no report shows a token or password, an exception that leaves the client is a new one. It has the
type it had, or the nearest base type that can be made again, and a fixed text or the type and the places in
the code. The library's message, `__cause__` and attributes such as `errno`, `filename` or `request` are
gone. Catch the type, and do not read the text. An exception group stays a group, so `except OSError` does not
catch an `OSError` inside one, as before. `repr()` of the client shows `***` for a user name and
password in the URL, and for everything in front of an `@` in its path.

### Requests share nothing, and a closed client answers (N5)

After `aclose()`, a request gives a `FetchResult` with the error `client closed`; it raised `RuntimeError`.
A request that is running when the client is closed ends the same way. Keep a note of your own when you close
a client, and do not compare the text.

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

Each request also has a connection of its own, and no cookie is kept. The host name is looked up every time,
so a server whose name can no longer be found shows as unreachable at once. The token and the proxy settings
are read from the environment at every request, no longer once.

### The client needs asyncio (N6)

<!-- guide:prose: the old way needs a package that cantus does not install -->

`IntrospectionClient` has to run under asyncio. In 0.7.1 it also happened to work under Trio, which was never
documented; now a request there raises `RuntimeError: no running event loop`. Call it from code that
`asyncio.run(...)` runs. `cantus tui` is not affected.

## The app and a client of your own

### The app starts before its first refresh is done (A1)

`CantusTUI` was ready only after its first refresh, and `await app.action_refresh()` returned when the
refresh was done. Both now return at once, and the requests run in Textual workers. A test that reads a pane
right after either has to wait for the workers. `wait_for_complete()` waits for those that run at that moment.
The steps of a run are asked for at the end of a refresh, so before you read the Inspector, repeat
`await pilot.pause()` until the text you expect is there.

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

`action_refresh()` does nothing while a refresh is running. The `on_worker_state_changed` of a subclass sees
the app's two workers as well, and `app.workers.cancel_all()` ends them; the names of their groups are not
promised. The handlers of the Sessions table return at once, too. Private methods changed:
`_refresh_inspector` is gone, `_tick` is no coroutine, and `_fetch` works only inside a worker.

### An exception of your client arrives as `WorkerFailed` (A2)

An exception that your own client raises still ends the app, with return code 1. `run_test()` now raises
Textual's `WorkerFailed`, with the original in its `error`.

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
        print("the client failed:", error)


asyncio.run(main())
```

What v0.7.1 prints:

```text output
the client failed: no canned answer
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
        print("the client failed:", failed.error)


asyncio.run(main())
```

What v0.7.2 prints:

```text output
the client failed: no canned answer
```

- Raise an `Exception`. After what `pytest.fail()` raises, for example, which is no `Exception`, the refreshes
  stop without a word. `KeyboardInterrupt` and `SystemExit` end the program.
- What a call raises after the user has begun to leave goes to Textual's log, and the return code stays 0.
  An exception from `aclose()` still comes out of `app.run()`.
- The return code of a crash, or one that you gave to `exit()`, is no longer replaced by 0.

### A client of your own is cancelled, and has to end by itself (A3)

<!-- guide:prose: a duty of the client, there is no old call to replace -->

The app cancels a call for a run's steps when another run is selected, when the same one is opened again with
Enter, and when a refresh no longer has the run. A refresh is not cancelled by any of these. When the user
leaves, the app cancels every call. So two calls can run at once, and `aclose()` can be called while
one still runs. Let `asyncio.CancelledError` pass: the app waits half a second for a call that goes on, and a
client that swallows every cancellation still holds `app.run()`. A client that raises something else when it
is cancelled ends the app, unless the user is leaving.

The app sets no time limit for your calls, and starts no other refresh before the last one has ended. Give
each call a limit of its own.

### Fewer selection events and requests (A4)

<!-- guide:prose: needs a running Textual application and a subclass -->

- A refresh rebuilds the Sessions table without posting `RowHighlighted`. A subclass that used the event to
  notice a refresh has to use something else. `move_cursor()` in your code still posts it, and still selects.
- A refresh asks for the steps of the selected run at most once; it was up to three times. An event for
  the same row, such as another column, asks for nothing.
- An answer for a run is drawn only while the cursor is still on it. If your code moves the cursor inside
  `prevent()`, or inside `update_sessions()` when you call that yourself, the Inspector follows at the next
  refresh.

## The panes and the text helpers

### The text helpers return a limited text (P1)

`format_replay()` and `format_dataflow()` return at most 1000 lines and 50,000 characters, then a last line
such as `… 500 more not shown`. `format_step()` cuts each value after 500 characters. `format_dataflow()`
cuts the two values of an edge line after 80, and `format_inspector_header()` its values too. The guide for 0.7.1 said that these helpers return the text shown on
screen: that is still so, but it is no longer the whole text. For all steps, format each one:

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

- `row_count`, `get_row_at()`, `current_run_id()` and `current_session()` know the drawn rows only, and
  `.body` of a text pane is the text as drawn. To find a run in the whole list, search the list that you
  gave to `update_sessions()`.
- After `update_sessions()` the cursor is on a drawn row: a selected run after the last of them is given up for
  the first row.
- All seven panes bring a round border of their own. In `cantus tui`, Tools, Permissions, Dataflow and
  Inspector had none, and in another app no pane had one. Such a pane is two rows and two columns smaller
  inside, so a style such as `max-height: 5` now shows three lines. Write `border: none` to get the
  old size; the notices are not drawn then.
- `CantusTUI.CSS` no longer has the borders of `#sessions`, `#queue` and `#health`. They are in the panes.
- `update_sessions()`, `update_tools()` and `update_queues()` call the pane's `mark_malformed()` for
  something that is no list, so your override of it runs there too.
- `update_sessions()` keeps the cursor on its row when the row still has the same id, or still has none.

### `reachable` and `show_run()` mean more (P4)

<!-- guide:prose: matters only to code that drives or overrides these panes -->

- `HealthPane.update_health(reachable=False)` now means that for both requests no connection
  was made, the connection broke, or what came was no proper HTTP. `reachable` is true when an endpoint
  answered, and also when a request was sent and timed out. This corrects T4 of the guide for 0.7.1, which says
  that the server answered.
- The app calls `InspectorPane.show_run()` more often: with `LOADING_TEXT`, a new constant of
  `cantus.tui.widgets`, as `problem` while the steps are on their way, and again with the same `data` when only
  the header changes. An override must not change `data` in place.

## The installation

### The `tui` extra names three more packages (I1)

<!-- guide:prose: pip resolves it, there is no code to change -->

`cantus-agent[tui]` now asks for `rich>=14.2`, `anyio>=4.16,<5` and `httpcore>=1.0.9,<2`. All three came with
Textual and httpx before. An environment that holds an older one back, for example with
`anyio<4.16`, has to let it go. Do not force an httpcore outside this range: a request then fails with
`LocalProtocolError: the answer could not be checked`, or in another way.

## Index

- [C1](#a-failed-start-or-a-crash-ends-with-status-1-c1): A failed start or a crash ends with status 1
- [C3](#each-request-has-5-seconds-each-answer-1-mib-and-none-may-be-compressed-c3): Each request has 5 seconds, each answer 1 MiB, and none may be compressed
- [C4](#long-lists-and-texts-are-cut-on-the-screen-c4): Long lists and texts are cut on the screen
- [C5](#every-key-works-while-a-request-is-running-c5): Every key works while a request is running
- [N1](#timeout-is-for-the-whole-request-and-has-to-be-a-number-n1): `timeout` is for the whole request, and has to be a number
- [N2](#fetchresulterror-has-new-values-n2): `FetchResult.error` has new values
- [N3](#an-unusable-setting-raises-when-the-client-is-made-and-the-types-differ-n3): An unusable setting raises when the client is made, and the types differ
- [N4](#an-exception-from-the-client-says-less-n4): An exception from the client says less
- [N5](#requests-share-nothing-and-a-closed-client-answers-n5): Requests share nothing, and a closed client answers
- [N6](#the-client-needs-asyncio-n6): The client needs asyncio
- [A1](#the-app-starts-before-its-first-refresh-is-done-a1): The app starts before its first refresh is done
- [A2](#an-exception-of-your-client-arrives-as-workerfailed-a2): An exception of your client arrives as `WorkerFailed`
- [A3](#a-client-of-your-own-is-cancelled-and-has-to-end-by-itself-a3): A client of your own is cancelled, and has to end by itself
- [A4](#fewer-selection-events-and-requests-a4): Fewer selection events and requests
- [P1](#the-text-helpers-return-a-limited-text-p1): The text helpers return a limited text
- [P2](#a-pane-sets-its-own-title-at-every-update-p2): A pane sets its own title at every update
- [P3](#panes-know-the-drawn-rows-only-and-all-have-a-border-p3): Panes know the drawn rows only, and all have a border
- [P4](#reachable-and-show_run-mean-more-p4): `reachable` and `show_run()` mean more
- [I1](#the-tui-extra-names-three-more-packages-i1): The `tui` extra names three more packages
