# `cantus tui` — Terminal Observability Dashboard

`cantus tui` is a **read-only** terminal dashboard (a Textual TUI). It connects to a running `cantus serve` instance over the server's `/introspection` and `/health` endpoints and renders its live runtime state. The dashboard never issues commands and never mutates server state, so you can leave it running against a class demo without worrying that a keystroke will change anything. It does ask the server for data, and a run with [very large steps](#when-the-server-refuses-or-sends-odd-data) can slow the server down for everybody; if you use a token, it sends it at every refresh for as long as it runs.

For the data contract behind each endpoint, see [`docs/protocols/serve.md`](./protocols/serve.md#introspection-endpoints).

## Install and launch

`cantus tui` requires the `tui` extra. The Textual dependency sits behind a lazy import gate, so if the options are right but the extra is missing, `cantus tui` prints this line and exits with status 1: `cantus tui: error: the tui extra is not installed. Run: pip install "cantus-agent[tui]" (in a uv environment: uv pip install "cantus-agent[tui]")`. Install the extra and start the dashboard:

```bash
pip install "cantus-agent[tui]"
cantus tui --url http://127.0.0.1:8765
```

An environment that `uv venv` made has no `pip`. There, install the extra with `uv pip install "cantus-agent[tui]"`.

A server started with `--auth-mode bearer`, as the [desktop quickstart](./quickstart-desktop.md#serve-via-cli) does, answers `401` on `/introspection` until the TUI sends the same token. From version 0.7.3 on, the TUI asks a server at `127.0.0.1`, `localhost` or `[::1]` directly, also when your computer uses a proxy. In version 0.7.2 or older the proxy can receive the token: set `NO_PROXY` first, as **To a proxy** in the [warning about tokens](#the-three-authentication-modes) says. Your version is in the output of `uv pip show cantus-agent` or `pip show cantus-agent`; the one that Health shows is the version of the server. Then, in the same shell, with `CANTUS_SERVE_BEARER_TOKEN` holding the server's token, run the TUI:

```bash
cantus tui --url http://127.0.0.1:8765 --auth-mode bearer
```

Common flags:

| Flag | Default | Purpose |
| --- | --- | --- |
| `--url` | `http://127.0.0.1:8765` | Base URL of the target `cantus serve` (either a local address or one exposed through a tunnel; whenever a tunnel or proxy is in front, run the server with `--auth-mode bearer` or `api-key`; without auth (and without the opt-out), a server behind Cloudflare Tunnel answers the TUI with `403`) |
| `--auth-mode` | `none` | Authentication mode; one of `none` / `bearer` / `api-key`. Must match the server's `auth_mode` |
| `--poll-interval` | `2.0` | Auto-refresh interval in seconds, at least `0.01`. With a smaller number, or a value that is not a finite number, such as `inf` (infinity), `nan` (not a number) or a word, the TUI does not start: it prints its usage and, in the last line, the reason, and exits with status 2. This check comes with version 0.7.2; in 0.7.1 a negative number makes the TUI hang, and no key works. To stop automatic refresh, press `p` |
| `--allow-token-over-http` | off | From version 0.7.3 on. Not needed for a server on your own computer or for an `https://` address. With it, the TUI also sends the token over `http://` to another computer, where everyone on the way can read the token. See [Another computer over http](#another-computer-over-http) |

## When `cantus tui` does not start

When it finds at the start that the token, the URL, the proxy settings or the TLS certificates cannot be used, `cantus tui` prints one line before it draws anything and exits with status 1. The line does not repeat what you typed or set, because that can hold a password.

| Line | Common causes |
| --- | --- |
| `cantus tui: error: CANTUS_SERVE_BEARER_TOKEN holds a character that cannot be sent in an HTTP header` | An invisible line break or space at the end of the token, an invisible character at its start that was copied along (a BOM), or a letter that is not ASCII. With `--auth-mode api-key` the line names `CANTUS_SERVE_API_KEY`. Set the variable again |
| `cantus tui: error: --url is not an address that can be used; check the host and the port` | A number too large in the IP address, such as `192.168.1.500`; a port that is not a number or is above 65535; a misspelled host that begins with `xn--`. Without `http://` or `https://` the TUI usually starts and shows `down (server unreachable)`; from version 0.7.3 on it does that only when there is no token. An address with one slash too few (`http:/`) does it with and without a token |
| `cantus tui: error: the proxy settings cannot be used; check HTTP_PROXY, HTTPS_PROXY, ALL_PROXY and NO_PROXY, also in lower case, and the proxy settings of the system` | A SOCKS proxy (`socks5://`) without the Python package it needs, which `pip install socksio` adds, though the TUI can still crash when a connection through that proxy breaks; `socks4://`, which the TUI cannot use; a port that is not a number; `fe80::/10` or `[::1]` in `NO_PROXY`. **If your server has an `http://` address, do not look for a proxy that works, because it can receive your token.** Unset the variable that names the proxy, in upper and lower case, or turn that proxy off in the settings of the system, and set `NO_PROXY` as **To a proxy** in the [warning about tokens](#the-three-authentication-modes) says. If the proxy itself cannot be used, naming your server in `NO_PROXY` is not enough: such a setting stops the TUI even when no request would use it. From version 0.7.3 on, this line does not come when the address has `http://` or `https://` and then `127.0.0.1`, `localhost` or `[::1]`; in version 0.7.2 it does |
| `cantus tui: error: the certificates cannot be loaded; check SSL_CERT_FILE and SSL_CERT_DIR` | The path in `SSL_CERT_FILE` is wrong (with old versions of the package `httpx` the TUI ignores that and starts), or the file holds no certificate or may not be read. Correct the variable or unset it. A mistake in `SSL_CERT_DIR` gets no line: the TUI starts, and an `https://` server can show `down (server unreachable)` |
| `cantus tui: error: a token is not sent over http:// to another computer, because others on the way can read it; for a server on this computer use http://127.0.0.1 and its port, else https://, or accept that with --allow-token-over-http (in Python: allow_token_over_http=True)` | From version 0.7.3 on. The address begins with `http://` and its host is not `127.0.0.1`, `localhost` or `[::1]`. First check whether you meant `https://`. If the server is on your own computer, check the host: a space after `127.0.0.1`, the address that your computer has in the network, its name and `0.0.0.0` count as another computer. Before you write `127.0.0.1` there, make sure that the server listens on it; the link below says how. In an address with a login, `@` and the host after it can be missing, so that the user name counts as the host. A teacher who runs a server for a class finds the command under [Another computer over http](#another-computer-over-http) |
| `cantus tui: error: --url has to begin with http:// or https:// when a token is used` | From version 0.7.3 on. `http://` or `https://` is missing, as in `localhost:8765`; there is a space in front of it; it has a full-width colon (`：`); or another word stands there, such as `ws://`; in version 0.7.2 `ws://` sends the token without encryption |
| `cantus tui: error: --url holds a user name or password, which is sent in the same header as the bearer token and would replace it; take it out of the address, or use api-key at the server and here` | From version 0.7.3 on, with `--auth-mode bearer`. The server would get the login and not the token. If you cannot change the server, take the user name and password out of the address |
| `cantus tui: error: the app crashed, and the report was left out because it could show the token` | From version 0.7.3 on; it does not come before the start but after a crash, which could not be reported in a safe way. A newer version of the package `textual` can be the reason. Install the newest `cantus-agent[tui]`; if the line stays, report it with the versions of `cantus-agent` and `textual` |

If the TUI crashes for another reason, it prints a long error report (a traceback) and also exits with status 1. If the error came up while the TUI set up or used its connection, the report tells its kind and the places in the code, but not the original message, because that can hold a password. Quitting with `q` gives status 0.

From version 0.7.3 on, a crash report has no variables, only the kind of the error, its message and notes, the errors that led to it, and the places in the code with a few lines around them. If you have changed `CantusTUI` and want to see a value, catch the exception and print the value yourself.

From version 0.7.3 on, a message in a crash report has no colours, invisible characters in it are written out, such as `\x1b`, and long text is cut and marked with `…`, because a long message could keep the TUI from ending. A message has at most 10,000 characters, and so have all notes of one error together. All messages of a report have 50,000, and what comes after that 80 each. The line that a `SyntaxError` points to has 500. A mistake in the CSS of a subclass is told in three lines, which say where it is, what is wrong and what the line of CSS is. At most ten mistakes are listed, and a last line counts the rest. A mistake inside an `ExceptionGroup` is not told this way.

**Read a crash report before you share it.** These can still be in it:

- What the server has sent, when it stands in a message or a note. That can be your token, if the server sends it back. From version 0.7.3 on, your token is `***` there, [with some exceptions](#when-a-server-sends-your-token-back); in version 0.7.2 or older it is printed.
- A few lines of the program around the error. If you have written your token into a program of your own, it can be among them.

If you switch on the log of Textual with the variable `TEXTUAL_LOG`, the message of an error can stand in it, with what the server has sent. From version 0.7.3 on that happens only when a background task of the TUI, such as asking the server, makes it crash, or when a background task fails that you have added yourself; in version 0.7.2 also when a tab cannot show an answer. Textual's development tools get the same messages. If a Python program of your own switches on logging, the library `httpx` writes the whole address at level `INFO`, with a password and a run id in it, and `httpcore` writes the login of a SOCKS proxy at level `DEBUG`. In all of these nothing is masked, so read a log before you share it.

In version 0.7.2 a report also shows variables. So these can be in it as well: your token, when a server sends it back as the id of a run and the TUI crashes while it asks for the steps of that run; and a password in `--url` that does not stand in front of an `@`, because the login lacks `@` and the host after it, or the password is in the path or after a `?`.

The lines in the table, the report without the message, and status 1 come with version 0.7.2, the last four lines of the table with 0.7.3. Version 0.7.1 prints a report in most of these cases, which can hold your token, and exits with status 0. With a line break or a space at the end of the token it starts and shows `down (server unreachable)`.

## The five tabs

On startup the screen is a `TabbedContent` with five tabs. Press number keys `1`–`5` to switch between them:

| Key | Tab | What it shows |
| --- | --- | --- |
| `1` | **Dashboard** | The main overview. On the left, a Sessions list (the most recently dispatched runs). On the right, Queue (the queue depth per channel) and Health (whether the server answers, its `cantus_version`, and [what went wrong](#when-the-server-refuses-or-sends-odd-data) if it does not) stacked top to bottom |
| `2` | **Tools** | The name, description, and argument names of the tools the server holds, up to the first 1000. A tool that an in-flight run is currently using is marked |
| `3` | **Permissions** | The authentication settings: `auth_mode`, the `dashboard_requires_auth` / `introspection_requires_auth` flags (neither has any effect while `auth_mode` is `none`), and the list of paths behind the auth gate. `cantus serve` sends no token values here; if another server does, the TUI can show them, and [hides only your own](#when-a-server-sends-your-token-back), from version 0.7.3 on |
| `4` | **Dataflow** | The static component topology derived from the registry and channels (nodes and edges: serve, the event stream, each tool, each channel) |
| `5` | **Inspector** | The Action/Observation step trace for a single run (drilled in from a Sessions row; see below) |

## Key bindings

| Key | Action |
| --- | --- |
| `1`–`5` | Switch to the matching tab |
| `Enter` | On a Sessions row in the Dashboard, press `Enter` to jump to the **Inspector** tab and show that run's step trace (moving the highlighted row also updates the Inspector content). In the Inspector, `Enter` asks again for steps that the TUI [no longer asks for by itself](#when-the-server-refuses-or-sends-odd-data) |
| `r` | Refresh immediately (without waiting for the next auto-poll); it does nothing while a refresh is already running, and does not ask again for steps that the TUI no longer asks for by itself |
| `p` | Pause / resume auto-refresh (when paused, the subtitle shows `PAUSED`) |
| `q` | Quit. Requests that are still running are stopped. If your computer is just looking up the name of the server, the shell prompt may take until that has ended |

The keys keep working while the TUI waits for the server. With a server that sends very much, a key can still take a moment right after a refresh. On Python 3.10.0 to 3.10.6 a hostile server can still stop the keys for about 10 seconds at a time, again and again; use a newer Python. With an `https://` URL or an `https://` proxy, the other side can still keep one processor core busy and leave the dashboard without data; press `q` to leave. How the keys react was tested on macOS. Keys that work during a request, and what `r` and `q` do then, come with version 0.7.2.

A Python program of your own that calls `run_tui()`, or uses `IntrospectionClient` over `https://` or through an `https://` proxy, can in rare cases crash when it ends, if TLS work is still going on then. From version 0.7.3 the `cantus tui` command avoids this: it then ends at once, without Python's own clean-up.

When you move to another run, the Inspector shows that run's header at once, the line that begins with `run`, and `(loading…)` below it while the steps are on their way. Within 5 seconds the steps come, or a text in their place, such as one that begins with `timed out`; [the next section](#when-the-server-refuses-or-sends-odd-data) explains these. `(loading…)` can stay longer when every refresh brings new runs, or when you keep moving or pressing `Enter`. If you press `Enter` on the run that is already shown, its old steps stay until the new ones come. The header follows each refresh, so for a moment it can be newer than the steps below it.

After a refresh, the highlight stays on the same run, also when the list has shifted. If the list no longer shows that run, the highlight goes to the first row, and the Inspector follows. When several runs have the same id, or a run has none, the TUI cannot tell them apart: the highlight stays on its row as long as the id there is the same, and otherwise goes to the first run with that id, or to the first row.

`(loading…)`, a header that is new before the steps come, and a highlight that stays on its row when ids repeat or are missing come with version 0.7.2. In 0.7.1 the Inspector goes on showing the run from before, with its steps, until the server has answered or the request has failed.

The workflow step `summary` shown in the Inspector is a **structural projection** that `cantus serve` has already sanitized. It contains only the tool name, the argument **key names**, and the result **type name**, not argument values, result values, or raw exception messages. The TUI does not look for secrets or hide them, except [your own token](#when-a-server-sends-your-token-back) from version 0.7.3 on: a server that is not an unmodified `cantus serve` can put anything there, so connect only to a server you trust. Whoever may call a tool chooses the argument names shown here, so a line can be made to look like a step that never ran. A call whose body the server cannot read stays `running`, although no tool ran. The server can also change text while you copy it, so do not paste text from the dashboard into a shell.

## When the server refuses, or sends odd data

The Health pane says whether `/health` or `/introspection` failed, and how. Sessions, Tools, Permissions, Dataflow, and Queue keep the data of the last successful refresh until the next one succeeds. The limits of 5 seconds and 1 MiB, the refusal of compressed answers, and the texts with `timed out`, `too large` and `compressed` come with version 0.7.2. Version 0.7.1 has no limit for a whole answer, shows a slow server as `unreachable`, may stop reacting to keys while a server sends slowly, sends a lot or, over `https://`, asks for costly encryption work, and can crash when a server sends it to an address that is not valid.

| Health shows | What it means |
| --- | --- |
| `— down (server unreachable)` | The TUI could not connect, the connection broke, or the answers were not proper HTTP. Check the URL, that `cantus serve` is running, and, if you use a proxy, your system's proxy settings and the environment variables `HTTP_PROXY`, `HTTPS_PROXY` and `ALL_PROXY`. With an `http://` URL, do not repair or replace a proxy that does not work: a working one can receive your token. Set `NO_PROXY` instead, as **To a proxy** in the warning about tokens below says. From version 0.7.3 on, the TUI uses no proxy for `127.0.0.1`, `localhost` and `[::1]`; in version 0.7.2 or older it can. With an `https://` URL, also check `SSL_CERT_DIR` if you set it. With an `https://` URL or proxy, the other side can also cause this by keeping the encryption work busy; do not change to `http://` because of it. An address with only one slash, such as `http:/127.0.0.1:8765`, has no host, so no server gets a request: write `http://127.0.0.1:8765` |
| `/introspection timed out` | The TUI was connected, but the whole answer did not arrive in time. Each request has 5 seconds in all, connecting included. The server is busy, its answer is very large, or the network, proxy or tunnel in between is slow. The TUI asks again at the next refresh; if the line stays, look at the server's own log, or, if the server is on your own computer, connect without the tunnel. In version 0.7.2 or older, if a proxy is set, set `NO_PROXY` before that, as **To a proxy** below says; from version 0.7.3 on that is not needed for `127.0.0.1`, `localhost` and `[::1]` |
| `/introspection answered HTTP 401: Authentication required` | The server answered with an error, followed by the server's own reason. For `401`, check `--auth-mode` and the token. For `400` and `403`, the reason names the check that refused the request |
| `/introspection sent a response that is too large` | The answer has more than 1 MiB (1,048,576 bytes), the most that the TUI takes for each answer. It cannot show such a server. An answer of this size usually comes from very many tools or very long descriptions: register fewer, or shorten them. [The next section](#when-a-server-sends-a-lot) says how to save the whole answer to a file |
| `/introspection sent a compressed response` | Something between you and the server, such as a proxy or a tunnel, compresses the answers. The TUI refuses them, because a small compressed answer can unpack to hundreds of megabytes. Turn its compression off, or, if the server is on your own computer, connect without it. In version 0.7.2 or older, if a proxy is set, set `NO_PROXY` before that, as **To a proxy** below says; from version 0.7.3 on that is not needed for `127.0.0.1`, `localhost` and `[::1]` |
| `/introspection answered HTTP 302` | The server sends you to another address, and the TUI does not go there by itself. `301`, `303`, `307` and `308` mean the same. Often the address needs `https://` in place of `http://`. If you use a token, it has already been sent without encryption then: replace it. From version 0.7.3 on, a token goes over `http://` to another computer only with `--allow-token-over-http` |
| `— /health unreachable` | No whole answer came from that endpoint, because the connection failed or broke, or because the answer was not proper HTTP |
| `/introspection sent an invalid response` | The answer was not the JSON the TUI expects. The URL may point at something other than `cantus serve` |

A line about `/health` starts with `—` in place of `up`. If the server refuses to give the steps of a run, the Inspector shows the status and the reason, such as `HTTP 401: Authentication required`. If the steps do not arrive in time, it shows `timed out`; if they are too large or compressed, `response too large` or `compressed response`. For compressed ones, do as in the table. `(no recorded steps for this run)` usually means just that, but the TUI also shows it when it could not connect to ask for the steps, when the connection broke, or when the answer was not proper HTTP, even if Health looks normal. If you see that text and expected steps, press `r`.

When a run has ended and its steps are too large or late, the TUI does not ask for them again by itself, because each request can keep the server busy for everybody. The Inspector then shows one of these lines:

- `timed out; not asked again. Press Enter to try again.` A Tool can keep the server busy; if so, wait until it is done. `Enter` works in the Inspector; you can also select the run again in the Sessions list. Very large steps show this line as well: if they are late again although the server is not busy, do not press `Enter` again, because everybody else has to wait each time.
- `response too large; cannot be shown, and is not asked for again.` The steps of a run that has ended stay too large. `Enter` asks for them all the same, but it only makes the server build the whole answer once more.

When the run had ended before the TUI asked for the steps, and they are on the screen, they stay there if a later request for them is late. The TUI then stops asking without saying so; `Enter` in the Inspector asks again.

For a run that is still going, the TUI goes on asking at each refresh that brings a new list, and `timed out` takes the place of what was there.

A run with very large steps can still slow the server down for others: when a `cantus tui` asks for them for the first time, once more when the run has ended since, and whenever you ask again. If a proxy on the way compresses, cuts off or refuses such an answer, the TUI asks at every refresh. All this comes with version 0.7.2.

The TUI shows everything a server sends as plain text:

- `?` stands for a value of the wrong kind, such as a list where a name belongs. A value that is missing shows as `?`, `—`, `0` or nothing, depending on the field.
- A control or formatting character, which would act on your terminal or hide or reorder text, is shown as a code: `\x1b` is the escape character, `\x0a` a line break, `\u202e` a character that reverses the text after it.

## When a server sends a lot

So that the keys keep working, each pane draws a limited amount, and the title in its top border says when something is missing. These limits and titles come with version 0.7.2:

| Title ends with, for example | What it means |
| --- | --- |
| `· 1 hidden` | Rows, lines, or gated routes are left out, and this is how many. A pane shows its first 1000 rows or lines, or fewer if those have more than 50,000 characters together; for the paths in Permissions only the 50,000 characters count. In Dataflow and the Inspector the last line repeats the number: `… 1 more not shown` |
| `· long text cut` | No row or line is left out, but a long value is shortened |

`…` stands where a value was cut, also in a pane whose title gives a number. When a tool has too many arguments, or Permissions too many paths, the list ends with `, …` and the names after it are not shown.

A value is cut after 500 characters. Where a long one would push other lines out of view, or be repeated on many lines, each value has less room: 80 characters in the arrows of Dataflow and the first line of the Inspector, and 24 in Health. The reason that a server gives for refusing is different: it ends after 120 characters, without a mark. A code such as `\x1b` counts as the four characters you see. The limits keep the TUI usable; they do not make a server honest: it decides the order, and so what is left out. The number of runs in Health and the mark on a tool in use still count the whole list.

The TUI cannot show what it left out, but the server can. The command below saves its whole answer to a file. Replace the part before `/introspection` with the address of your server; for one on your own computer that [listens on `127.0.0.1`](#another-computer-over-http) write `127.0.0.1` and not `localhost`, because `curl` may try `[::1]` first, where another program can listen. Open the file in an editor and do not print it in the terminal, because the answer may hold characters that act on it. If the server uses authentication, add the header and token of its mode, as listed [below](#the-three-authentication-modes): `-H "Authorization: Bearer $CANTUS_SERVE_BEARER_TOKEN"` for `bearer`, or `-H "X-API-Key: $CANTUS_SERVE_API_KEY"` for `api-key` (bash or zsh; in PowerShell a variable is written `$env:CANTUS_SERVE_BEARER_TOKEN`). For a server on another computer use an `https://` address: `curl` also sends the token over `http://`, where everyone on the way can read it, and does not stop you. `curl` uses a proxy from your environment, also for a server on your own computer and whatever the version of cantus, and with an `http://` URL that proxy can receive the token. So first run `export NO_PROXY=localhost,127.0.0.1 no_proxy=localhost,127.0.0.1` in the same terminal (bash or zsh); in PowerShell run `$env:NO_PROXY = "localhost,127.0.0.1"`, in cmd `set NO_PROXY=localhost,127.0.0.1` (these two were not tested on Windows). For a server on another computer add its host, for one at `[::1]` add `::1` without the brackets, to `NO_PROXY` and `no_proxy`. On a computer that you share, others can see the token while the command runs; put the whole header, with the token itself and not the variable, in a file only you can read and pass it with `-H @file` instead (in PowerShell use `curl.exe` and `-H "@file"`; not tested). A file with nothing but a `detail` means that the server refused the request. The steps of one run are at `/introspection/workflows/<run id>`, and `/introspection` has the full run ids. A run id of `cantus serve` has 32 characters, only `0` to `9` and `a` to `f`: do not put an id with anything else in it into a command. The version that Health shows comes from `/health`.

```text
curl -o introspection.json http://127.0.0.1:8765/introspection
```

To read a long list here, press `p` first: each refresh rebuilds the list, and it could jump back to the top.

## The three authentication modes

`--auth-mode` must match the server's `auth_mode`. The token is always read from an **environment variable**, never passed in through a command-line flag:

| `--auth-mode` | Header | Token environment variable |
| --- | --- | --- |
| `none` (default) | (none) | — |
| `bearer` | `Authorization: Bearer <token>` | `CANTUS_SERVE_BEARER_TOKEN` |
| `api-key` | `X-API-Key: <token>` | `CANTUS_SERVE_API_KEY` |

In Python, `IntrospectionClient` reads the variable once, when it is made, from version 0.7.3 on: set the variable first, and make a new client for a new token. `CantusTUI(url=...)` and `run_tui()` read it when the dashboard starts, so if a program makes two `CantusTUI` objects and runs them later, each uses the token that is set when it runs, not when it was made. One server can then get the token of the other: start one dashboard for each program, or give each a client of its own. In version 0.7.2 a client reads the variable at every request, and a second server's token can go to the first server.

Example: connecting to a server protected in bearer mode:

```bash
export CANTUS_SERVE_BEARER_TOKEN="<your-token>"
cantus tui --url https://<slug>.trycloudflare.com --auth-mode bearer
```

> ⚠️ **Tokens are credentials.** Treat `CANTUS_SERVE_BEARER_TOKEN` and `CANTUS_SERVE_API_KEY` the way you would a password: keep them out of source code, logs, screenshots, and version control, and rotate them if one leaks. `cantus tui` does not write the token into any tab itself, and from version 0.7.2 on not into the report of a crash either, for `bearer` and `api-key`; [a server can still send it back](#when-a-server-sends-your-token-back). The token can still leak:
>
> - **On the screen.** A server can send the token back, for example in the reason for a `401`. From version 0.7.3 on, the TUI shows `***` in its place, [with some exceptions](#when-a-server-sends-your-token-back). In version 0.7.2 or older it shows the token like any other text, so do not project the TUI in class then unless you trust the server. In version 0.7.1 the error screen after a crash can print it too, and the password in the address of a proxy or in `--url` as well: treat them as leaked once that version has crashed. Known causes there include a `--url` with an invalid IP address or port, a token with non-ASCII characters, a proxy variable or an `SSL_CERT_FILE` that does not work, and a server that answers with a broken redirect. Before you start 0.7.1, check `--url` and the token, unset any proxy variable the TUI cannot use, such as one that names a SOCKS proxy (both the upper-case and the lower-case name), and correct or unset an `SSL_CERT_FILE` that does not work. In every version, with an `http://` URL, do not switch to a proxy that works, because it can receive the token; set `NO_PROXY` as the next item says (from version 0.7.3 on only for a server on another computer, in version 0.7.2 or older for every server).
> - **To a proxy.** With the `http://` URL of a server on another computer, a proxy named in your environment or system settings can receive the token. From version 0.7.3 on, a token goes over `http://` to another computer only with `--allow-token-over-http`. Also from version 0.7.3 on, the TUI asks a server on your own computer (`127.0.0.1`, `localhost`, `[::1]`) directly, whatever the proxy settings say, and you need not set anything. The address that your computer has in the network, its name and `0.0.0.0` count as another computer: write `127.0.0.1`, if the server [listens on it](#another-computer-over-http). In version 0.7.2 or older the proxy can receive the token of a server on your own computer too; there, first run `export NO_PROXY=localhost,127.0.0.1 no_proxy=localhost,127.0.0.1` in the same terminal (bash or zsh); in PowerShell run `$env:NO_PROXY = "localhost,127.0.0.1"`, in cmd `set NO_PROXY=localhost,127.0.0.1` (these two were not tested on Windows). This replaces an earlier value, in this terminal only; do not append the old value, because with entries such as `fe80::/10` or `[::1]` the TUI [does not start](#when-cantus-tui-does-not-start); 0.7.1 crashes. For a server on another computer, add the host you write in `--url` to `NO_PROXY`, and to `no_proxy` as well on macOS and Linux; write an IPv6 address without its brackets, so for `http://[::1]:8765` in version 0.7.2 or older add `::1`. With an `https://` URL, a proxy that only passes the connection on does not see the token; one whose certificate you were told to trust, as in some schools and companies, can. If you use a proxy for your own computer on purpose, such as `ssh -D`, the TUI does not use it from version 0.7.3 on: forward the port of the server with `ssh -L` instead. In the address of a proxy write `127.0.0.1` and not `localhost`, because another program on your computer could take the place of the proxy. If you have used version 0.7.2 or older with a proxy, with `localhost`, or with `http://` to another computer, somebody may have received your token: set a new one.
> - **In the history of your shell.** Most shells keep what you type, a token in `export` included, and the next user of a shared account can read it. In bash or zsh, run `read -rs CANTUS_SERVE_BEARER_TOKEN`, paste the token and press `Enter` (nothing is shown), then run `export CANTUS_SERVE_BEARER_TOKEN`; for `api-key` the name is `CANTUS_SERVE_API_KEY`.
> - **To another program.** For a server on your own computer, write `http://127.0.0.1:8765` and not `localhost`, if the server [listens on `127.0.0.1`](#another-computer-over-http).
>   - In version 0.7.2 or older, `localhost` can lead to `[::1]`: a program that listens there at the same port can receive the token at any time.
>   - From version 0.7.3 on, `localhost` means `127.0.0.1` first, and `[::1]` only while `127.0.0.1` refuses every connection. So a program on `[::1]` still gets the token as long as every attempt of the TUI at `127.0.0.1` was refused, for example when you start the TUI before the server, or on Windows also when the server has been too busy from the start to take connections. As soon as an attempt at `127.0.0.1` ends in any other way, also when it only times out, the TUI does not go to `[::1]` any more. This begins anew each time you start the TUI, in Python with each new client. One rare exception: a request that is cancelled in the moment in which it connects does not count.
>   - If your server listens on `[::1]` only, write `http://[::1]:8765`; in version 0.7.2 or older, if a proxy is set, first add `::1` to `NO_PROXY` and `no_proxy`, so that they are `localhost,127.0.0.1,::1`. From version 0.7.3 on, with `localhost`, another program that listens on `127.0.0.1` would get the token, and if the server moves to `[::1]` while the TUI runs, you have to start the TUI again.
>   - On Windows, a refused connection takes 2 seconds, and from version 0.7.3 on `localhost` can wait for two of them: when no server runs, one refresh takes about 8 seconds, with `127.0.0.1` in the address about 4. Also from version 0.7.3 on, when the server is on `[::1]` only, each request with `localhost` takes 2 seconds longer, and in Python a `timeout` under 2 seconds never gets there; with `[::1]` in the address neither happens.
>   - In every version, a program that takes the port after your server has stopped gets the token as long as the TUI is still running: quit the TUI before you stop the server or close the tunnel, and set a new token when you start the server again.
> - **To another address of the same name.** With an `http://` URL that has a name in it, the token goes to wherever the name leads. From version 0.7.3 on, a token goes over `http://` to another computer only with `--allow-token-over-http`. The TUI looks a name other than `localhost` up at every request, so if it leads elsewhere while the TUI runs, the computer there gets the token. For a server on your own computer, write `127.0.0.1`, if the server [listens on it](#another-computer-over-http). For another one use `https://`, which `cantus serve` does not have itself, so a tunnel or reverse proxy has to provide it (keep `--auth-mode bearer` or `api-key` on at the server behind it); or write the IP address in place of the name, but then the token still travels without encryption, so do that only in a network you trust.
> - **To a computer that has your user name as its name.** This comes from a mistyped login in an `http://` address, and needs no crash. If the password is a number that can be a port and `@` with the host is missing, or if the password holds a `/`, `?` or `#` that is not encoded, the user name can count as the host, and the TUI sends your token there. The same mistake in the address of an `http://` proxy can do the same. From version 0.7.3 on, a token goes over `http://` to another computer only with `--allow-token-over-http`. Check the address before you start the TUI. If it was wrong, replace the token and that password.
> - **To the wrong server.** `cantus tui` reads the same variables as `cantus serve`, so in a shell that holds your server's token, `--auth-mode bearer` or `api-key` sends that token to whatever address `--url` names. From version 0.7.3 on, a token goes over `http://` to another computer only with `--allow-token-over-http`; over `https://` it still goes to any. If your token has already gone to a wrong server, replace it. For someone else's server, open another terminal and set that server's token there. Before you start the TUI there, follow the items **On the screen** and **To a proxy** above again in that terminal, and treat that server as one on another computer.
>
> The [changelog](./changelog.md) lists the known issues of `cantus tui` that remain in 0.7.2, and those of 0.7.1 in more detail, in Traditional Chinese. In English, the [guide for 0.7.2](https://github.com/schola-cantorum/cantus/blob/v0.7.2/docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md) lists those that remain. The [guide for 0.7.3](https://github.com/schola-cantorum/cantus/blob/main/docs/migrations/MIGRATION_v0.7.2_to_v0.7.3.md) says what version 0.7.3 changes, and what stays a risk.

### When a server sends your token back

From version 0.7.3 on, where a server sends back the token that the TUI has sent it, the TUI shows `***` in every tab, in the reason of a refusal and in a crash report. In Python, `FetchResult.error` has `***` too. This holds for a token of at least 8 characters that comes back whole and unchanged. In version 0.7.2 or older nothing is hidden.

- **Not hidden: a short token, or one that comes back in another form.** A token that is shorter than 8 characters is always shown. So is one that the server has split, shortened, written in a different case or encoded. In the message of a library, such as one about a broken answer, and in a crash report the TUI also finds the token as Python quotes it and as Python writes it into a URL. But a library can shorten a text before it puts it into its message, and then a part of the token can stand in a crash report, for example when a widget of your own reads the server's text as markup. So read a crash report before you share it.
- **Not hidden in Python.** `FetchResult.data` is what the server sent. Widgets of your own, a client of your own, and a subclass of `IntrospectionClient` that makes a `FetchResult` of its own show what you give them. So do `panic()` and `exit(message=...)`, and a report that Python itself prints, for example when a client of your own fails while the app ends, and the log that `TEXTUAL_LOG` switches on. In a crash report the names of types and files and the lines of your program stay as they are.
- **The mask tells whether a guess is right.** A server can send any word, and whoever watches the screen sees whether it turns into `***`. So use a long random token, no word and no number, of letters, digits, `-` and `_` only: with other signs in it, such as `\`, `+` or a quotation mark, it is sometimes not found. This command makes one and prints it, so do not run it while others can see your screen:

```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

If your token has been on a screen that others could see, or in a report that you have shared, set a new one.

### Another computer over http

From version 0.7.3 on, `cantus tui` does not send a token over `http://` to another computer, because everyone on the way there can read it. It says so in one line and exits. Use `https://` when the server can have it. In version 0.7.2 or older the token is sent without a word.

If you run a class server and accept that others can read the token, start the server with `--host 0.0.0.0` and `--auth-mode bearer`, and add the flag, which exists from version 0.7.3 on, to the TUI. Write the address of the server's computer in place of `192.168.1.20`, and set `CANTUS_SERVE_BEARER_TOKEN` to the server's token first. If your computer uses a proxy and the server is on another computer, first add the server's address to `NO_PROXY`, as **To a proxy** above says:

```bash
cantus tui --url http://192.168.1.20:8765 --auth-mode bearer --allow-token-over-http
```

- **What others can do with the token.** Whoever reads it can also run every tool of the server. If your computer uses a proxy for that address, the token goes to the proxy as well, which can be outside the classroom.
- **Who may use the flag.** People who run the network and the server themselves, such as a teacher in the classroom. Do not add it only to make the line go away, and do not put it into an alias or a script, where you forget it: nothing on the screen says that the flag is on. Use a token that you use for nothing else, and replace it after the class.
- **A server on your own computer.** Write `http://127.0.0.1` and the port; that needs no flag, but in version 0.7.2 or older follow **To a proxy** above first. If the server was started for one address in the network only, such as with `--host 192.168.1.20`, another program can be at `127.0.0.1` and would get the token. The server prints its address when it starts: with `127.0.0.1` or `0.0.0.0` it listens on `127.0.0.1`. With `[::1]` write `http://[::1]` and the port instead. With any other address start it again: with `--host 127.0.0.1` if only your own computer uses it; if other computers have to reach it, with `--host 0.0.0.0` and not with `--host 127.0.0.1`. With `--host 0.0.0.0` it listens on `127.0.0.1` and on every other IPv4 address of that computer, those in its other networks too, so keep authentication on. On macOS a program that takes `127.0.0.1` with the same port for itself gets the token even then (measured with two programs of one user; Linux does not allow it, Windows was not tried), so do not use `--host 0.0.0.0` with a token on a Mac that other people use too. If another program can have received your token at `127.0.0.1`, set a new one at the server and here.
- **A login in the address.** With `--auth-mode api-key`, a login in the address and the flag, the key and the password both travel without encryption. A login in the address without a token still goes over `http://` to another computer, with no line and without the flag. A proxy gets it too, also when the address has no host. Do not put a password there.
- **In Python.** From version 0.7.3 on, `IntrospectionClient`, `CantusTUI` and `run_tui()` take `allow_token_over_http=True`. Without it `IntrospectionClient` raises `ValueError` with the same text when there is a token and the URL is an `http://` one of another computer. An unknown `auth_mode`, such as `"Bearer"`, raises `ValueError` too; in version 0.7.2 or older no token is sent then, without a word. `run_tui()` prints the line and exits with status 1, and a `CantusTUI` that makes its own client ends with status 1 and a report.

## How it relates to serve

`cantus tui` does not start a server of its own. It is only the render side of `/introspection`. Start `cantus serve` in another shell first (see [`docs/quickstart-desktop.md`](./quickstart-desktop.md)), then point this tool at it. If the server enables introspection with `auth_mode=none`, it prints a warning at startup noting that `/introspection` is currently reachable without authentication. Run the server with `bearer` or `api-key` even on loopback: without auth, any other program on the machine can read `/introspection` and run a tool, and a web page on another site cannot do either directly but may still [get around the checks](./protocols/serve.md#introspection-endpoints). Always turn auth on before you expose the server publicly.
