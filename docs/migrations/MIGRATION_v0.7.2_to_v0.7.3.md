# Migrating cantus v0.7.2 → v0.7.3

> **This patch release changes where `cantus tui` sends your token, and breaks some commands and programs.** With a
> token, it no longer connects over `http://` to another computer unless you allow it. A teacher who watches a class
> server in the local network now writes:
>
> ```text
> cantus tui --url http://192.168.1.20:8765 --auth-mode bearer --allow-token-over-http
> ```
>
> Do that only in a network that you run yourself. With the flag, others in it can still read the token, and whoever has it
> can run every tool of the server. `https://` is better, and needs no flag. If your computer uses a proxy, read
> [C1](#a-token-goes-over-http-to-another-computer-only-with-a-flag-c1) first.

> **0.7.3 is the last version for Python 3.10 and 3.11.** v0.8.0 needs Python 3.12 or later. We recommend Python 3.13.

> **If you or your students use `MarkdownMemory`,** do not save its old files with an editor, also after the upgrade, and
> do not let a program rewrite them. If that has happened before, the upgrade does not repair it. [F1](#a-memory-file-is-read-by-stricter-rules-f1) says why, and how to change a file.

> To stay where you are, pin the exact version: `pip install "cantus-agent[tui]==0.7.2"`, or in a uv environment
> `uv pip install "cantus-agent[tui]==0.7.2"`. Pins such as `~=0.7.0` and `>=0.7` allow 0.7.3. In 0.7.2 a proxy, or
> another program on your computer, can receive your token, and the screen can show it. If you stay, follow the
> [warning about tokens](../site/tui.md#the-three-authentication-modes). `cantus serve` and the channels of 0.7.2 can also write tokens and the
> password of a proxy into errors and logs, an old `h11` with a known weakness can stay installed, and text in a stored
> answer can come back from a memory file as turns that nobody said. With FastAPI 0.170 or later, a `HEAD` can run a `GET` route
> of yours that stands behind a channel without any check. The [changelog](../../CHANGELOG.md) lists that under 安全性 (Security).

**Which entries concern you?** C: you use the command `cantus tui`. N and A: your Python code uses
`IntrospectionClient`, `CantusTUI` or `run_tui`. S: you run `cantus serve` or a channel. M: your code reads the answers
of a Gemini or Anthropic model. F: your agent keeps its memory in a `MarkdownMemory` file. I: everybody who installs. The [index](#index) lists them all, and the
[changelog](../../CHANGELOG.md) has the rest.

If you have used 0.7.2 or older with a proxy, with `localhost`, or with `http://` to another computer, somebody may
have received your token. Set a new one at the server and in the terminal of the dashboard.

## What stays a risk

0.7.3 closes several ways in which a token got out, not all. The [TUI page](../site/tui.md#the-three-authentication-modes)
says how to avoid these:

- **A server that has stopped.** A program that takes its port gets the token. cantus cannot tell a server from
  another program. Leave the dashboard before you stop or restart the server or a bot. The address of a server on another
  computer can belong to a different computer later, and a program there with the same port gets the token too: leave the
  dashboard before the server stops or leaves the network, and before your own computer goes to another network.
- **`ssh -L`.** On a computer that other people use as well, another program can hold the port at the far end and get the
  token. When `ssh` ends by itself, a program that takes the port on your own computer gets it. See
  [C5](#a-server-on-your-own-computer-is-asked-directly-c5).
- **`localhost` and `[::1]`.** With `localhost`, a program that listens on `[::1]` gets the token as long as every
  attempt of this client at `127.0.0.1` was refused, for example because the server has not started. Each new client
  begins anew, so Python code that makes a client for each request has no protection. On Windows a server that is too
  busy refuses as well, and somebody can make it busy on purpose. Write `127.0.0.1`.
- **Another program on `127.0.0.1`.** When your server listens elsewhere only, on `[::1]` or on the computer's address
  in the network, a program on `127.0.0.1` with the same port gets the token. On macOS that can happen beside a server
  on `0.0.0.0` too.
- **A proxy that opens `https://`.** Some schools and companies make you trust the certificate of their proxy. Such a proxy can read
  the token over `https://` too.
- **The flag.** With `--allow-token-over-http` everyone on the way can read the token, a proxy included, and run every
  tool with it. Nothing on the screen says that the flag is on.
- **A mistyped login.** When `@` and the host are missing after a user name and password, the user name can count as
  the host. With the flag the token goes to a computer with that name. The same mistake in the address of a proxy sends
  it what the proxy would get. Some debugging tools, which print variables, can show the password.
- **A login without a token.** A user name and password in an `http://` address are still sent without encryption, to
  a proxy too. No flag is needed for that. When you forget `@` and the host and the password is a number that can be a port, as in
  `http://user:12345`, a proxy still gets the name and the password. Do not put a password there.

- **A token that is shown.** The mask has exceptions, see [C7](#the-screen-shows--in-place-of-your-token-c7) and [C8](#a-crash-report-says-less-and-in-another-form-c8). And two dashboards in one program can
  send the token of one server to the other, see [A1](#cantustui-reads-the-token-when-it-runs-and-does-not-run-again-after-a-crash-a1).

These need something more unusual:

- A request is cancelled in the moment in which it connects, and the server stops later: then `localhost` can still
  lead to `[::1]`. With `localhost` in the address of a **proxy**, a program on `[::1]` can take the proxy's place.
- When you switch on `INFO` logging, `httpx` writes the whole address, with a password in it. `DEBUG` logging of
  `httpcore` writes the login of a SOCKS proxy. Textual's log (`TEXTUAL_LOG`) and its development tools get messages
  that are not masked.
- A common word as a token is easy to guess: whoever sees it turn into `***` knows it. Use a random token.
- A later Textual 8.x may make its crash report in another way, and then a report could show variables, the token
  among them. Textual 8.2.8 does not. Users of Python 3.10 and 3.11 may not get a repair.

**Known issues of 0.7.2 that 0.7.3 still has.**

- With a SOCKS proxy the dashboard can still crash when the connection breaks, also with `socksio` installed. From 0.7.3 on that
  concerns a server on another computer only.
- On Python 3.10.0 to 3.10.6 a hostile server can still stop the keys for about 10 seconds at a time. Use a newer Python.
- A run with very large steps can still slow the server down for everybody.
- Outside the dashboard: `h11` can stall `cantus serve` or make it hold a lot of memory, without a token; the LINE and Discord
  channels read a webhook request of any size before they check it; and some optional packages have known weaknesses, more of them on
  Python 3.10. The [serve page](../site/protocols/serve.md) describes the first two, the [changelog](../../CHANGELOG.md) all of them.
- A Discord bot can still be offline without a message, when Discord accepts the connection and then sends nothing, or asks for a new
  connection each time the bot has continued its session: start cantus again. A single event of more than 16 MiB still does not get through.
- On Colab, 4-bit Gemma E2B gave no output with the default prompt in any recorded run. 0.7.3 was not run there; stay on 0.7.1. A Tool
  that is called over HTTP still skips `validate_args`, `pre_hook` and `post_hook`.

**What was not tried.**

The command `cantus tui` with these changes was not run on Windows; there only the client was tested. Not tried
either: Linux on x86_64 (it ran on arm64), a real proxy product, two real computers, and the real proxy settings of an
operating system. Some rare cases are covered by automatic tests only, not by a run of the installed command.

## How to read this guide

Each entry is a heading ending in an ID in parentheses. An entry with a "Before" and an "After" shows five blocks: code
that worked on 0.7.2, what 0.7.2 printed for it, what 0.7.3 prints for the same code, the changed code, and what 0.7.3
prints for that. The blocks were run on both versions when this guide was written, and a test checks the 0.7.3 outputs
again. They need `pip install "cantus-agent[tui]==0.7.3"` and no server. Where an example ends with an error, only its
last line is shown. A block without a "Before" shows a use that no test runs.

## The command

### A token goes over http to another computer only with a flag (C1)

With `--auth-mode bearer` or `api-key` and an `http://` address of another computer, `cantus tui` prints one line,
draws nothing and exits with status 1. It connects to nobody. 0.7.2 sent the token without telling you.

- **Best:** use `https://`. `cantus serve` has none itself; a tunnel or a reverse proxy has to provide it. A public tunnel,
  such as Cloudflare Tunnel, makes the server reachable from the whole internet, so keep authentication on and close the tunnel after use.
- **When you run the network and the server yourself,** such as a teacher in the classroom, you can add the flag. If your computer uses a proxy,
  first add the server's address to `NO_PROXY`, or the proxy gets the token: the
  [TUI page](../site/tui.md#another-computer-over-http) says how. Use a token that you use for nothing else, and replace it after the
  class. Leave the dashboard before the server stops or leaves the network. Do not put the flag into an alias, where you forget it: in another
  network the same address can be another computer. The command:

<!-- guide:exempt: needs a server on another computer, and draws on your terminal -->
```bash
cantus tui --url http://192.168.1.20:8765 --auth-mode bearer --allow-token-over-http
```

- **When the server is on your own computer,** write `http://127.0.0.1` and the port. That needs no flag.

Your own computer is `localhost`, an address that begins with `127.` (also written `[::ffff:127.0.0.1]`), or `[::1]`. Everything else counts as another
computer, also when it leads back to yours: your computer's own address in the network, its own name, `0.0.0.0`,
`localhost.` with a dot, `x.localhost`, the short form `127.1`, `[::1%lo0]`, and a name that begins with `xn--`. Without a
token nothing changes, and neither does it with `https://`. No environment variable replaces the flag.

### With a token the address has to begin with http or https (C2)

`192.168.1.20:8765`, `localhost:8765` and `ws://…` are refused at the start, with the flag too. 0.7.2 showed
`down (server unreachable)`, or, with `ws://`, sent the token without encryption. In Python it is a `ValueError`. One mistake is
not noticed at the start: `http:/127.0.0.1:8765` with one slash has no host, so the dashboard shows
`down (server unreachable)`, and nothing is sent.

**Before (code for v0.7.2):**

```python before
import os

from cantus.tui.client import IntrospectionClient

os.environ["CANTUS_SERVE_BEARER_TOKEN"] = "an-example-token"
IntrospectionClient("server.example:8765", auth_mode="bearer")
print("built")
```

What v0.7.2 prints:

```text output
built
```

What v0.7.3 prints for the same code:

```text refused
ValueError: url has to begin with http:// or https:// when a token is used
```

**After (v0.7.3):**

```python after
import os

from cantus.tui.client import IntrospectionClient

os.environ["CANTUS_SERVE_BEARER_TOKEN"] = "an-example-token"
IntrospectionClient("https://server.example:8765", auth_mode="bearer")
print("built")
```

What v0.7.3 prints:

```text output
built
```

### A login in the address does not go with a bearer token (C3)

A user name or password in the address and a bearer token use the same header. In 0.7.2 the login replaced the token
without telling you. Now the start is refused, on every host and with the flag too. Take the login out. If something in front
of your server needs it, use `--auth-mode api-key` at the server and here: then both are sent, as before. Over `http://` to another computer, both travel without encryption. A password in a command also stays in
the history of your shell.

**Before (code for v0.7.2):**

```python before
import os

from cantus.tui.client import IntrospectionClient

os.environ["CANTUS_SERVE_BEARER_TOKEN"] = "an-example-token"
IntrospectionClient("http://student:secret@127.0.0.1:8765", auth_mode="bearer")
print("built")
```

What v0.7.2 prints:

```text output
built
```

What v0.7.3 prints for the same code:

```text refused
ValueError: url holds a user name or password, which is sent in the same header as the bearer token and would replace it; take it out of the address, or use api-key at the server and here
```

**After (v0.7.3):**

```python after
import os

from cantus.tui.client import IntrospectionClient

os.environ["CANTUS_SERVE_BEARER_TOKEN"] = "an-example-token"
IntrospectionClient("http://127.0.0.1:8765", auth_mode="bearer")
print("built")
```

What v0.7.3 prints:

```text output
built
```

### `--a` is no longer short for `--auth-mode` (C4)

Two options begin with `--a` now, so `cantus tui --a bearer` prints the usage and exits with status 2. Write the whole
name. `--allow` is taken for the new flag.

<!-- guide:exempt: draws the dashboard on your terminal until you leave -->
```bash
cantus tui --auth-mode bearer
```

### A server on your own computer is asked directly (C5)

<!-- guide:prose: the address stays the same, there is no code to change -->

For `localhost`, `127.…` and `[::1]` the dashboard no longer uses a proxy, whether it is named in the environment or in
the system settings. You need no `NO_PROXY` for that, and proxy settings that cannot be used stop nothing. For another
computer everything is as before.

If you used a proxy for your own address on purpose, such as `ssh -D` to reach a server on another machine or a debugging proxy,
it is passed over, and no option brings it back. To reach a server at the other end of `ssh`, forward its port with
`ssh -o ExitOnForwardFailure=yes -L 127.0.0.1:8765:127.0.0.1:8765 you@machine` and open `http://127.0.0.1:8765`. The option and the
first `127.0.0.1` make `ssh` stop when another program already has `127.0.0.1` with that port. Without one of them `ssh` only warns, and that
program gets your token. Do this only with a computer that nobody else uses, and keep authentication on at the server. Leave the dashboard before you close `ssh`, and at once
when Health shows `down`, because `ssh` can end by itself. The dashboard refreshes by itself, so if you are not sure whether the token was
sent, set a new one.

### `localhost` means `127.0.0.1` first (C6)

`localhost` is `127.0.0.1`, and `[::1]` only while `127.0.0.1` refuses. In 0.7.2 the operating system chose, and a program on
`[::1]` could receive the token. Once an attempt at `127.0.0.1` has ended in any other way, that client never tries
`[::1]` again: a connection, a failure or no answer in time counts.

If your server listens on `[::1]`, name it. You have to do so when another program uses `127.0.0.1` with the same port, and
when the computer gives no answer at `127.0.0.1` at all. When a server moves to `[::1]`, start the dashboard again.

<!-- guide:exempt: draws the dashboard on your terminal until you leave -->
```bash
cantus tui --url "http://[::1]:8765" --auth-mode bearer
```

In your own tests, something that catches requests for `http://localhost:…`, such as `respx`, now has to match `127.0.0.1`. The
`Host` header is still `localhost`.

On Windows a refused connection takes 2 seconds. With `localhost` and a server on `[::1]` only, each request takes about
2 seconds longer than in 0.7.2, and a `timeout` below 2 seconds never gets there. When no server runs, a refresh takes about 8 seconds
in place of 4.5; with `127.0.0.1` in the address it is about 4.

### The screen shows `***` in place of your token (C7)

<!-- guide:prose: only what is shown changes; code that compares error texts is in N4 -->

When a server sends your token back, every tab, the server's reason for refusing a request, and a crash report show `***`. That holds for a
token of at least 8 characters, spaces at its start not counted, that comes back whole. A number that contains the
token is masked too: with the token `12345678`, `9123456789` is drawn `9***9`.

Not masked are a shorter token, and one that the server split, shortened, wrote in a different case or encoded. In the message of a library and
in a crash report the token is also found as Python quotes it and as it is written into a URL. What widgets or a client of your own show
is not masked. The TUI page [lists the exceptions](../site/tui.md#when-a-server-sends-your-token-back). A user name and password in `--url`
are not masked either.

### A crash report says less, and in another form (C8)

<!-- guide:prose: a report is for people to read, there is no code to change -->

- **No variables.** You see the kind of the error, its message and notes, the errors that led to it, and the places in the
  code with a few lines of your program. Those lines are not masked, so never write a real token into a program: set it in the
  shell. A report with a client of your own shows no variables either. To see a value, catch the exception and print the value yourself.
- **Masked, and written as on the screen:** your token is `***`, invisible characters are written out, such as `\x1b`,
  and there are no colours. A library that shortens a text first, through code of your own, can still leave a part of the token there,
  so read a report before you share it.
- **Limits:** 10,000 characters for a message and for all notes of one error, 50,000 for all messages together; after
  that 80 for each; 500 for the line that a `SyntaxError` shows. `…` marks a cut. The notes of the outermost error are printed once, not again under each
  error that led to it. When only some of several errors are shown, the last line gives the numbers: `NOTE: 1 of 2 errors shown.` A report with
  hundreds of errors can still take some seconds.
- **A mistake in the CSS of your app** has three lines: the place, what is wrong, and the line. At most ten are listed, then
  `and N more`. Textual's own drawing with the lines around it and its hints is gone. Square
  brackets such as `[b]` in your own CSS are missing in the second line.
- `SyntaxError()` without a text, and one with a line of `bytes`, have a report now. Errors that lead back to each other are shown once each; in 0.7.2 the
  program hung. When that happens in a background
  task, Textual itself still does not end.
- When no safe report can be made, one line stands in its place: `cantus tui: error: the app crashed, and the report was
  left out because it could show the token`.
- The line that the dashboard writes to Textual's log when a tab fails names the kind of the error only.

## The client

### In Python the permission is `allow_token_over_http` (N1)

`IntrospectionClient`, `CantusTUI` and `run_tui` take `allow_token_over_http=True`, which is what the flag of
[C1](#a-token-goes-over-http-to-another-computer-only-with-a-flag-c1) does. The default is `False`. Only `True` and
`False` are accepted, with or without a token, so that the text `"False"` allows nothing.

| You use | When something is refused |
|---|---|
| `IntrospectionClient(…)` | `ValueError` with the text |
| `cantus tui`, `run_tui(…)` | the same text in one line on stderr; status 1, in Python `SystemExit(1)` |
| `CantusTUI(url=…)` | the app ends with status 1 and a report with the text |
| `CantusTUI(client=…)` | the app looks at none of these arguments; the client has checked its own |

With two mistakes you see the first of: `auth_mode`, `allow_token_over_http`, `timeout`, token, certificates, address,
[C2](#with-a-token-the-address-has-to-begin-with-http-or-https-c2), [C3](#a-login-in-the-address-does-not-go-with-a-bearer-token-c3),
[C1](#a-token-goes-over-http-to-another-computer-only-with-a-flag-c1), proxy settings.

**Before (code for v0.7.2):**

```python before
import os

from cantus.tui.client import IntrospectionClient

os.environ["CANTUS_SERVE_BEARER_TOKEN"] = "an-example-token"
IntrospectionClient("http://192.168.1.20:8765", auth_mode="bearer")
print("built")
```

What v0.7.2 prints:

```text output
built
```

What v0.7.3 prints for the same code:

```text refused
ValueError: a token is not sent over http:// to another computer, because others on the way can read it; for a server on this computer use http://127.0.0.1 and its port, else https://, or accept that with --allow-token-over-http (in Python: allow_token_over_http=True)
```

**After (v0.7.3):**

```python after
import os

from cantus.tui.client import IntrospectionClient

os.environ["CANTUS_SERVE_BEARER_TOKEN"] = "an-example-token"
IntrospectionClient("http://192.168.1.20:8765", auth_mode="bearer", allow_token_over_http=True)
print("built")
```

What v0.7.3 prints:

```text output
built
```

### A client keeps the token that it was made with (N2)

`IntrospectionClient` reads the environment variable once, when it is made. 0.7.2 read it at every request.

- **Set the variable first.** A client that is made before the variable is set sends no token at all.
- **For a new token, make a new client.** Changing the variable does nothing to one that exists.
- Two clients with different tokens can now live in one program: set the variable before you make each of them.
- A request no longer raises `ValueError` because the variable went bad later.

<!-- guide:exempt: shows two clients, and nothing of it can be seen without two servers -->
```python
import os

from cantus.tui.client import IntrospectionClient

os.environ["CANTUS_SERVE_BEARER_TOKEN"] = os.environ["FIRST_TOKEN"]  # set both in the shell
first = IntrospectionClient("http://127.0.0.1:8765", auth_mode="bearer")
os.environ["CANTUS_SERVE_BEARER_TOKEN"] = os.environ["SECOND_TOKEN"]
second = IntrospectionClient("http://127.0.0.1:8766", auth_mode="bearer")
```

### An unknown `auth_mode` raises `ValueError` (N3)

`auth_mode` has to be `"none"`, `"bearer"` or `"api-key"`, or a member of `AuthMode` of `cantus.serve`. With anything else,
such as `"Bearer"` or `None`, 0.7.2 sent no token and said nothing.

**Before (code for v0.7.2):**

```python before
from cantus.tui.client import IntrospectionClient

IntrospectionClient("http://127.0.0.1:8765", auth_mode="Bearer")
print("built")
```

What v0.7.2 prints:

```text output
built
```

What v0.7.3 prints for the same code:

```text refused
ValueError: auth_mode has to be "none", "bearer" or "api-key"
```

**After (v0.7.3):**

```python after
from cantus.tui.client import IntrospectionClient

IntrospectionClient("http://127.0.0.1:8765", auth_mode="bearer")
print("built")
```

What v0.7.3 prints:

```text output
built
```

### `FetchResult.error` is masked and has new texts (N4)

<!-- guide:prose: the constants to compare with are the same as in 0.7.2 -->

- What a server or a library says in `error` has `***` in place of your token. `TIMED_OUT`, `TOO_LARGE`, `COMPRESSED`, `HTTP 401` and the
  type in front of a message never change.
- `FetchResult.data` is what the server sent, not masked. Look at it before you print it.
- With a token and an address without a host, `error` is `ConnectError: the URL has no host`.
- `ConnectError: 127.0.0.1 did not refuse another request, so [::1] gets nothing more` means that a request was on its way to
  `[::1]` when another request of the same client was not refused at `127.0.0.1`. Ask again.

## The app

### `CantusTUI` reads the token when it runs, and does not run again after a crash (A1)

- `CantusTUI(url=…)` makes its client when it starts to run, and reads the token then. **Two such apps that are made
  first and run later both use the token of the moment they run,** so one server gets the token of the other. Give each one a client of its
  own (`client=`, as below), with its token set before you make it, as in [N2](#a-client-keeps-the-token-that-it-was-made-with-n2), or start one dashboard
  for each program.
- After a crash the same object does not start again: `run()` returns at once, with status 1. 0.7.2 drew a dashboard without
  data. Make a new object. After `q` it did not start again in 0.7.2 either.

<!-- guide:exempt: draws the dashboard on your terminal until you leave -->
```python
from cantus.tui.app import CantusTUI
from cantus.tui.client import IntrospectionClient

# The client reads CANTUS_SERVE_BEARER_TOKEN, which you have set in the shell.
app = CantusTUI(client=IntrospectionClient("http://127.0.0.1:8765", auth_mode="bearer"))
app.run()
```

### What a subclass prints when it ends (A2)

<!-- guide:prose: concerns subclasses of CantusTUI that print a report of their own -->

- `self.panic(…)` and `self.exit(message=…)` print your text as before. It is not masked.
- `App.panic(self, …)` and `App.exit(self, message=…)`, which go past the methods of `CantusTUI`, print the one line of
  [C8](#a-crash-report-says-less-and-in-another-form-c8) in place of your text. Call them on `self`.
- If your code calls `self.exit(return_code=2)` and then `self.panic(error)` while it handles `error`, and that error has a
  `__rich__` method, you get a report and status 1.
- An exception with a `__rich__` method gets the same report as any other, not its drawing. A mistake in the text given to
  `set_styles()` is told as in C8.
- When stderr cannot take the report, `run()` no longer raises `OSError`, `UnicodeEncodeError` or `SystemExit`. `app.error_console`
  is a console of cantus; when the pipe behind it breaks, nothing happens, where Rich ended the program.
- `run_test()` raises the first exception again, with its message as it was.

## The server and the channels

### `cantus serve` ends with status 1 when its settings cannot be used (S1)

<!-- guide:prose: a script that compares the status changes one number -->

When the proxy settings or the certificates cannot be used, `cantus serve` prints one line and exits with status 1. 0.7.2
printed a long report and exited with 3. Change scripts that look for 3. In Python, `cantus.cli.main(["serve", …])` returns 1, where it
raised `SystemExit(3)`. The
[serve page](../site/protocols/serve.md) lists the causes under "A proxy or certificates that cannot be used".

### Your own uvicorn gets a `RuntimeError` (S2)

<!-- guide:prose: a program that catches the old exceptions changes one name -->

When you run the application with uvicorn yourself and the settings of S1 cannot be used, the start raises
`RuntimeError`, whose text says what to check. 0.7.2 raised exceptions of `httpx` or of the system.

### `send()` raises `ValueError` for a token that no header can hold (S3)

For the LINE and Discord channels. The usual cause is a line break or a space at the end of the token. The text names the
setting. 0.7.2 mostly raised `httpx.LocalProtocolError`, with the token in it, so code that catches `httpx.HTTPError` only has to catch
`ValueError` too:

<!-- guide:exempt: needs a mounted channel and the platform behind it -->
```python
import httpx


async def reply(channel, message):
    try:
        await channel.send(message)
    except (httpx.HTTPError, ValueError) as error:
        print("not sent:", type(error).__name__)
```

### Google Chat passes over a proxy address that gRPC cannot use (S4)

<!-- guide:prose: the address of a proxy is a setting outside the code -->

It warns once and connects without the proxy. A few addresses that worked in 0.7.2 are passed over now: with a `?`, a `#`
or an `@` behind the host and the port, with a percent sign in the host (`127%2E0.0.1`), or with zeros in front of the
port that make it longer than five digits. If you need the proxy, write its address as `http://`, a login if it needs one, the host, `:` and the port, with nothing
behind the port.

When no access token can be fetched, because Google cannot be reached or the key cannot sign, you get a `TransportError` that names the kind of
the cause only. Some of these were a `ValueError` before.

### A `HEAD` on a channel's path is checked like any other request (S5)

<!-- guide:prose: only who sends HEAD sees another status, there is no code to change -->

This concerns an application with a channel and, behind it, a wider `GET` route of your own, such as `GET /{path:path}`. From
FastAPI 0.170 on, a `HEAD` for the channel's path ran your route, and nothing checked its `Host`, its `Origin` or whether it came
from another computer. Now it is checked as on any other path, and refused with 400 or 403 when a check fails. A monitor whose
`HEAD` got 200 only because nothing was checked is refused, too.

A `HEAD` for a channel's own `GET` route is no longer refused because a route that does not take `GET` stands before it. cantus' own
channels alone answer as before.

With a FastAPI before 0.170, which a new installation on Python 3.10 still gets, an ordinary route of yours did not run; there only
the status can change, between 405 and 400 or 403. One case is different: a foreign `HEAD` that was refused now runs your
route, if all of this is true:

- the route is a wide one that stands before the channel and does not take `GET`;
- its class has a `handle()` of its own that ignores the method;
- the channel has a `GET` route of its own. LINE, Telegram and Discord have only `POST` routes.

Let that `handle()` check the method, or add the route after the channel.

A web page on another site can still make a `GET` route of yours run, with a `GET` or `HEAD` that carries no `Origin`: never let a
`GET` route change anything, or run a tool or an agent. And a class or a middleware of your own can still lead a request past the checks, for example a middleware
that rewrites the request, or a route class with its own `matches()` or `handle()`. The
[serve page](../site/protocols/serve.md) says under "Local and remote requests" how to declare a channel.

## The models

### Gemini and Anthropic answer with other values (M1)

<!-- guide:prose: only code that compares these values or sets the limit itself changes -->

- **Gemini:** `stop_reason` is `tool_use` when the model asks for a tool; it was `end_turn`. Without a reason in the answer it is
  `end_turn`; it was `error`. The result of a tool goes back with the role `user`, not `function`.
  Python functions in `tools=` are not run by the SDK. They still are when you switch on `automatic_function_calling` in `config`, or give the
  functions in `config` only.
- **Anthropic:** when you give no `max_tokens`, 16,000 is used; before, the call failed. The limit itself costs nothing: output is
  billed by what the model writes, its thinking included. For a model that allows less, pass a smaller `max_tokens` to `chat()` or `stream()`; an `Agent` has
  no place for it.
- **All providers that report it:** `ChatModelAsHandle` gives a `UserWarning` when an answer was cut at the limit. Where your tests
  turn warnings into errors, they fail there.

## The memory file

### A memory file is read by stricter rules (F1)

<!-- guide:prose: it changes how files are read, there is no code to change -->

In 0.3.1 to 0.7.2 the text of an answer could be read as turns that nobody said, could hide later turns, or could make every
`recall` of a `MarkdownMemory` fail. Files that cantus wrote need no conversion: 0.7.3 reads back the turns that were stored.
Four kinds of file that a person has changed are read in another way than before:

- **Line ends that are a lone `\r`:** nothing is found in such a file.
- **`user:` or `assistant:` indented by four spaces or more, or by a tab:** the line does not count.
- **A header block of your own,** between two lines `---`, with a line behind it that begins with `user:` or `assistant:`: you get
  one turn more, and lose the next one.
- **A value without quotation marks** that is a number, `true`, a list or `{…}`, such as `assistant: 42`: the turn is left out and nothing
  says so. Before, `recall` mostly raised `AttributeError`. (`0` and `[]` still count as an empty text.)

**Do not save a file that 0.7.2 or older has written to with an editor, and do not read it and write it back with a program,** also
after the upgrade. Both can change the line ends, and then nothing tells a false turn from a real one. If an old file has been saved that
way before, false turns in it may already count as real ones: the upgrade does not remove them, and 0.7.3 can even show some
that 0.7.2 did not. Do not edit a file of 0.7.3 either: there, new line ends (LF or CRLF) do no harm, but a Markdown formatter (format
on save), a typed `---` or broken long lines can. To look into an old file, make a
copy and search it for the five characters `\r---`: an answer that has them can hide false turns. Finding none proves
nothing. To check, change or drop turns, let 0.7.3 write a new file, as the
[Memory page](../site/protocols/memory.md#changing-or-deleting-turns-in-a-markdownmemory-file) shows, and print every turn before you use
it: the agent may have stored a false turn again as an ordinary one.

A damaged file can still lose a turn, or the answer of one. When it breaks off in the middle of a character that is not ASCII, every `recall` raises
`UnicodeDecodeError`: keep the file and go on with a new one.

## The installation

### Some packages have to be newer (I1)

<!-- guide:prose: the installer resolves it, there is no code to change -->

| Extra | Asks for |
|---|---|
| every installation | `pydantic>=2.0.3` |
| `serve` | `fastapi>=0.115.2`, `starlette>=0.40.0`, `websockets>=14.1`, `uvicorn>=0.30.3`, `h11>=0.16` |
| `openai` | `openai>=1.55.3` |
| `groq` | `groq>=0.13` |
| `google` | `google-genai>=0.7` |
| `dev`, which is also in `all` | `pytest-cov>=7.0`, `pyyaml>=6.0.2` |

If another package in your project needs an older one, the two cannot be installed together. An installer may then
choose an older cantus without saying so: look with `uv pip list` or `pip list`.

If your environment already has an older one, name the extra when you upgrade, for example
`pip install -U "cantus-agent[serve]"`, or in a uv environment `uv pip install -U "cantus-agent[serve]"`: without the extra, the older
package stays. For `serve` this is about security: with Starlette 0.39.0 or older, a request that is not JSON can run a tool when
`app.root_path` holds a character such as `.`, or when the application is mounted under a path with a parameter, such as `/{tenant}`.

**Does your own application serve files (`StaticFiles` or `FileResponse`), or read forms or uploads (`Form`, `UploadFile`,
`request.form()`)?** Then also run `pip install -U "fastapi>=0.133" "starlette>=1.3.1"`, or in a uv environment
`uv pip install -U "fastapi>=0.133" "starlette>=1.3.1"`. Older versions of Starlette have known weaknesses there, one of them on
Windows. cantus does not use these parts, and a new installation has repaired versions. Do it now if you stay on Python 3.10 or 3.11:
no later cantus will ask for them there.

### 0.7.3 is the last version for Python 3.10 and 3.11 (I2)

<!-- guide:prose: a choice of the Python version, there is no code to change -->

v0.8.0 needs Python 3.12 or later. If you start a new project, use 3.13: `uv venv --python 3.13`. A project on 3.10 or
3.11 keeps working with 0.7.3, but gets no later version of cantus, and that means no later repair either.

## Index

- [C1](#a-token-goes-over-http-to-another-computer-only-with-a-flag-c1): A token goes over http to another computer only with a flag
- [C2](#with-a-token-the-address-has-to-begin-with-http-or-https-c2): With a token the address has to begin with http or https
- [C3](#a-login-in-the-address-does-not-go-with-a-bearer-token-c3): A login in the address does not go with a bearer token
- [C4](#--a-is-no-longer-short-for---auth-mode-c4): `--a` is no longer short for `--auth-mode`
- [C5](#a-server-on-your-own-computer-is-asked-directly-c5): A server on your own computer is asked directly
- [C6](#localhost-means-127001-first-c6): `localhost` means `127.0.0.1` first
- [C7](#the-screen-shows--in-place-of-your-token-c7): The screen shows `***` in place of your token
- [C8](#a-crash-report-says-less-and-in-another-form-c8): A crash report says less, and in another form
- [N1](#in-python-the-permission-is-allow_token_over_http-n1): In Python the permission is `allow_token_over_http`
- [N2](#a-client-keeps-the-token-that-it-was-made-with-n2): A client keeps the token that it was made with
- [N3](#an-unknown-auth_mode-raises-valueerror-n3): An unknown `auth_mode` raises `ValueError`
- [N4](#fetchresulterror-is-masked-and-has-new-texts-n4): `FetchResult.error` is masked and has new texts
- [A1](#cantustui-reads-the-token-when-it-runs-and-does-not-run-again-after-a-crash-a1): `CantusTUI` reads the token when it runs, and does not run again after a crash
- [A2](#what-a-subclass-prints-when-it-ends-a2): What a subclass prints when it ends
- [S1](#cantus-serve-ends-with-status-1-when-its-settings-cannot-be-used-s1): `cantus serve` ends with status 1 when its settings cannot be used
- [S2](#your-own-uvicorn-gets-a-runtimeerror-s2): Your own uvicorn gets a `RuntimeError`
- [S3](#send-raises-valueerror-for-a-token-that-no-header-can-hold-s3): `send()` raises `ValueError` for a token that no header can hold
- [S4](#google-chat-passes-over-a-proxy-address-that-grpc-cannot-use-s4): Google Chat passes over a proxy address that gRPC cannot use
- [S5](#a-head-on-a-channels-path-is-checked-like-any-other-request-s5): A `HEAD` on a channel's path is checked like any other request
- [M1](#gemini-and-anthropic-answer-with-other-values-m1): Gemini and Anthropic answer with other values
- [F1](#a-memory-file-is-read-by-stricter-rules-f1): A memory file is read by stricter rules
- [I1](#some-packages-have-to-be-newer-i1): Some packages have to be newer
- [I2](#073-is-the-last-version-for-python-310-and-311-i2): 0.7.3 is the last version for Python 3.10 and 3.11
