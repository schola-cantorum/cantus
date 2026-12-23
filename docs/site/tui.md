# `cantus tui` — Terminal Observability Dashboard

`cantus tui` is a **read-only** terminal dashboard (a Textual TUI). It connects to a running `cantus serve` instance over the server's `/introspection` and `/health` endpoints and renders its live runtime state. The dashboard never issues commands and never mutates server state, so you can leave it running against a class demo or a misbehaving server without worrying that a keystroke will change anything.

For the data contract behind each endpoint, see [`docs/protocols/serve.md`](./protocols/serve.md#introspection-endpoints).

## Install and launch

`cantus tui` requires the `tui` extra. The Textual dependency sits behind a lazy import gate, so if the extra is missing, `cantus tui` prints this line and exits with status 1: `cantus tui: error: the tui extra is not installed. Run: pip install "cantus-agent[tui]" (in a uv environment: uv pip install "cantus-agent[tui]")`. Install the extra and start the dashboard:

```bash
pip install "cantus-agent[tui]"
cantus tui --url http://127.0.0.1:8765
```

A server started with `--auth-mode bearer`, as the [desktop quickstart](./quickstart-desktop.md#serve-via-cli) does, answers `401` on `/introspection` until the TUI sends the same token. Run the TUI in a shell where `CANTUS_SERVE_BEARER_TOKEN` holds the server's token:

```bash
cantus tui --url http://127.0.0.1:8765 --auth-mode bearer
```

Common flags:

| Flag | Default | Purpose |
| --- | --- | --- |
| `--url` | `http://127.0.0.1:8765` | Base URL of the target `cantus serve` (either a local address or one exposed through a tunnel; whenever a tunnel or proxy is in front, run the server with `--auth-mode bearer` or `api-key`; without auth (and without the opt-out), a server behind Cloudflare Tunnel answers the TUI with `403`) |
| `--auth-mode` | `none` | Authentication mode; one of `none` / `bearer` / `api-key`. Must match the server's `auth_mode` |
| `--poll-interval` | `2.0` | Auto-refresh interval, in seconds |

## The five tabs

On startup the screen is a `TabbedContent` with five tabs. Press number keys `1`–`5` to switch between them:

| Key | Tab | What it shows |
| --- | --- | --- |
| `1` | **Dashboard** | The main overview. On the left, a Sessions list (the most recently dispatched runs). On the right, Queue (the queue depth per channel) and Health (whether the server answers, its `cantus_version`, and [what went wrong](#when-the-server-refuses-or-sends-odd-data) if it does not) stacked top to bottom |
| `2` | **Tools** | The name, description, and argument names of the tools the server holds, up to the first 1000. A tool that an in-flight run is currently using is marked |
| `3` | **Permissions** | The effective authentication settings: `auth_mode`, the `dashboard_requires_auth` / `introspection_requires_auth` flags, and the list of paths behind the auth gate. Token values are **never** shown |
| `4` | **Dataflow** | The static component topology derived from the registry and channels (nodes and edges: serve, the event stream, each tool, each channel) |
| `5` | **Inspector** | The Action/Observation step trace for a single run (drilled in from a Sessions row; see below) |

## Key bindings

| Key | Action |
| --- | --- |
| `1`–`5` | Switch to the matching tab |
| `Enter` | On a Sessions row in the Dashboard, press `Enter` to jump to the **Inspector** tab and show that run's step trace (moving the highlighted row also updates the Inspector content) |
| `r` | Refresh immediately (without waiting for the next auto-poll) |
| `p` | Pause / resume auto-refresh (when paused, the subtitle shows `PAUSED`) |
| `q` | Quit |

The workflow step `summary` shown in the Inspector is a **structural projection** that the server has already sanitized. It contains only the tool name, the argument **key names**, and the result **type name**. It **never** contains argument values, result values, or raw exception messages. So even when you connect to a publicly exposed server, the Inspector will not surface secrets or PII.

## When the server refuses, or sends odd data

The Health pane says whether `/health` or `/introspection` failed, and how. Sessions, Tools, Permissions, Dataflow, and Queue keep the data of the last successful refresh until the next one succeeds.

| Health shows | What it means |
| --- | --- |
| `— down (server unreachable)` | Nothing answered. Check the URL and that `cantus serve` is running |
| `/introspection answered HTTP 401: Authentication required` | The server answered with an error, followed by the server's own reason. For `401`, check `--auth-mode` and the token. For `400` and `403`, the reason names the check that refused the request |
| `— /health unreachable` | That endpoint did not answer, but the other one did |
| `/introspection sent an invalid response` | The answer was not the JSON the TUI expects. The URL may point at something other than `cantus serve` |

A line about `/health` starts with `—` in place of `up`. If the server refuses to give the steps of a run, the Inspector shows the status and the reason, such as `HTTP 401: Authentication required`.

The TUI shows everything a server sends as plain text:

- `?` stands for a value that is missing or of the wrong kind, such as a list where a name belongs.
- A control or formatting character, which would act on your terminal or hide or reorder text, is shown as a code: `\x1b` is the escape character, `\x0a` a line break, `\u202e` a character that reverses the text after it.

## When a server sends a lot

So that the keys keep working, each pane draws a limited amount, and the title in its top border says when something is missing:

| Title ends with, for example | What it means |
| --- | --- |
| `· 1 hidden` | Rows, lines, or gated routes are left out, and this is how many. A pane shows its first 1000 rows or lines, or fewer if those have more than 50,000 characters together; for the paths in Permissions only the 50,000 characters count. In Dataflow and the Inspector the last line repeats the number: `… 1 more not shown` |
| `· long text cut` | No row or line is left out, but a long value is shortened |

`…` stands where a value was cut, also in a pane whose title gives a number. When a tool has too many arguments, or Permissions too many paths, the list ends with `, …` and the names after it are not shown.

A value is cut after 500 characters. Where a long one would push other lines out of view, or be repeated on many lines, each value has less room: 80 characters in the arrows of Dataflow and the first line of the Inspector, and 24 in Health. A code such as `\x1b` counts as the four characters you see. The limits keep the TUI usable; they do not make a server honest: it decides the order, and so what is left out. The number of runs in Health and the mark on a tool in use still count the whole list.

The TUI cannot show what it left out, but the server can. The command below saves its whole answer to a file. Replace the part before `/introspection` with the address that you give to `--url`. Open the file in an editor and do not print it in the terminal, because the answer may hold characters that act on it. If the server uses authentication, add the header and token of its mode, as listed [below](#the-three-authentication-modes): `-H "Authorization: Bearer $CANTUS_SERVE_BEARER_TOKEN"` for `bearer`, or `-H "X-API-Key: $CANTUS_SERVE_API_KEY"` for `api-key`. On a computer that you share, others can see the token while the command runs. A file with nothing but a `detail` means that the server refused the request. The steps of one run are at `/introspection/workflows/<run id>`, and `/introspection` has the full run ids. The version that Health shows comes from `/health`.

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

Example: connecting to a server protected in bearer mode:

```bash
export CANTUS_SERVE_BEARER_TOKEN="<your-token>"
cantus tui --url https://<slug>.trycloudflare.com --auth-mode bearer
```

> ⚠️ **Tokens are credentials.** Treat `CANTUS_SERVE_BEARER_TOKEN` and `CANTUS_SERVE_API_KEY` the way you would a password: keep them out of source code, logs, screenshots, and version control, and rotate them if one leaks. `cantus tui` masks tokens internally, so no tab ever prints their plaintext value.

## How it relates to serve

`cantus tui` does not start a server of its own. It is only the render side of `/introspection`. Start `cantus serve` in another shell first (see [`docs/quickstart-desktop.md`](./quickstart-desktop.md)), then point this tool at it. If the server enables introspection with `auth_mode=none`, it prints a warning at startup noting that `/introspection` is currently reachable without authentication. Run the server with `bearer` or `api-key` even on loopback: a web page on another site cannot read `/introspection` or run a tool, but any other program on the machine can do both without a credential. Always do so once it is exposed publicly.
