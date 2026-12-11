# T-0039 stage 8 evidence

Ticket build: the wheel built from commit `6b9b541` (`git archive`, `uv build --wheel`; sha256
`71e5345db9795c3cd313ab300a22d8b006113b072515444764704f896521a20a`), installed with its `serve`
extra into a fresh virtual environment outside the checkout (Python 3.13.11, uvicorn 0.56.0,
fastapi 0.167.0, macOS 27.2.1). Baseline: `cantus-agent[serve]==0.7.0` from PyPI in a second fresh
environment. Every server started from a new directory outside the checkout, with a cleared
environment and `PYTHONPATH` set to that directory; `<s8>` in the outputs stands for the parent of
those directories. Ports were checked free before each start and after each stop; each process was
stopped by its process id. All runs on 2026-12-11.

The browser is the Claude desktop app's built-in pane (Chrome/156.0.8078.129), driven by the main
session through its browser tools. The baseline run shows that the pane enforces CORS: the JSON
request was preflighted (`OPTIONS … 405`) and never sent.

| File | What it is |
|---|---|
| `browser-baseline-v0.7.0.txt` | TR-70, first half: the C2 probe (`reports/c2-browser-probe/attacker.html`, `probe_tools.py`, not its `marker.txt`) served from `localhost:8899` against `cantus serve` v0.7.0 on its defaults. `marker.txt` is created |
| `browser-ticket.txt` | TR-70, second half, in a second new directory against the ticket build: no `marker.txt`; `POST` and `OPTIONS /tools/add` answered 403 with `refused origin` records. Then, on the same server, Swagger's "Try it out" from `http://127.0.0.1:8765/docs` (an own origin): 200 |
| `attacker_xff.html`, `browser-d14.txt` | D14's preflight argument: a page on `localhost:8899` sends a `fetch` in CORS mode with `X-Forwarded-For` and a `text/plain` body to a ticket-build server started with `--allow-unauthenticated-remote`. The server sees one refused `OPTIONS` and no `POST` |
| `s8_local.sh`, `s8_ws_app.py`, `local.txt` | the process rows: `curl` against a real `cantus serve` (defaults except `--port 8791`), and real WebSocket handshakes sent with `curl` against a script-built app under uvicorn |

A record corrected before it was committed: the first line of the baseline record was first
printed by an interpreter started in the checkout, which showed the checkout's `cantus` path. The
server itself ran from `<s8>/run-base` with a cleared environment; the line was printed again from
outside the checkout and shows the PyPI install.

Not verified: browsers other than Chromium; an attacker page on a public origin (Chromium's
local-network-access rules may block or prompt for that case before the server sees anything);
a real relay (T-0038 ran a cloudflared tunnel for the `Host` check; none was run here); ASGI
servers other than uvicorn; a WebSocket opened by a browser page (the handshakes here are
`curl`'s).
