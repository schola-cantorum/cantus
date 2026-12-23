# Close-out evidence: the chains that were run

Evidence for `review/chain-analysis.md` (K ids are defined there). Run on 2026-12-23 on macOS with Python
3.13.11, uvicorn 0.58.0, starlette 1.11.2, fastapi 0.168.4, httpx 0.29.0, textual 8.2.8, against `cantus/` as it is
on `main` at `76aec0f`. The baseline is the `cantus/` source of the `v0.7.0` tag with the same dependencies, not the
published wheel; `cantus.__version__` is `0.7.0` for both, so each record says whether the request guard is present.
Every process listened on loopback on a free port and was stopped by its pid. All credentials are throwaway constants.

| File | What it is |
|---|---|
| `chains_in_process.py`, `in-process.txt` | apps built by `serve()`, called with constructed ASGI scopes (`server` is the connection address, so a "LAN" row is a scope, not a second machine) |
| `chains_processes.py`, `processes-main.txt`, `processes-v0.7.0.txt` | real `cantus serve` and `cantus tui` (in a pty), fake servers and proxies on loopback |
| `student_app.py`, `channels_bypass.zsh`, `channels-main.txt`, `channels-v0.7.0.txt` | K1 on a real uvicorn, with `curl` and a WebSocket client |
| `attacker_page.html`, `browser-k1.txt` | K1 from a page in Chromium |

Rerun, from the repository root (the four groups can run at the same time):

    .venv/bin/python <this folder>/chains_in_process.py
    .venv/bin/python <this folder>/chains_processes.py proxy,takeover,crash,others main
    zsh <this folder>/channels_bypass.zsh .venv/bin/python [folder holding a baseline cantus/]

Limits: "another user" is another process of the same user; "another machine" is a scope or a forwarding header; no
DNS name was rebound, a `Host` header was sent; the browser page was on another local port, not on a public origin.
A first version of the K13 experiment set the hook on the wrong attribute and proved nothing; the committed one attaches
it through `@tool(pre_hook=...)`, checks that it is attached and counts the calls.
