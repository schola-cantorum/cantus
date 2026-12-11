# T-0038 stage 8 evidence

Ticket build: the wheel built from commit `4e86a9a` (`git archive`, `uv build --wheel`; sha256
`c801a6d63e7bf68855d9301aae4e183e7a36e0734c33e81c011588fec9e77a38`), installed with its `serve` extra into a fresh
virtual environment outside the checkout (Python 3.13.11, uvicorn 0.56.0 on h11, macOS 27.2.1).
Baseline: `cantus-agent[serve]==0.7.0` from PyPI in a second fresh environment. Every run started
from a directory outside the checkout with `PYTHONPATH` set to that directory; `<s8>` in the
outputs stands for it. All runs on 2026-12-11.

| File | What it is |
|---|---|
| `s8_local.sh`, `s8_registry.py`, `s8_raw.py`, `s8_ws_app.py`, `s8_ws_client.py` | the local harness: a real `cantus serve` on a loopback port, `curl`, a raw-socket client, a script-built app with a WebSocket route |
| `local.txt` | its output on the ticket build |
| `baseline-v0.7.0.txt` | the same harness (section 1) on v0.7.0 |
| `local.vacuous-1.txt` | the first run's output, on the earlier build `77e6a51`: its WebSocket line is vacuous (the `websockets` client sent a second `Host` header, and uvicorn's HTTP layer answered the duplicate before the app). `s8_local.sh` now uses `curl` for that line |
| `browser.txt` | the browser row: what was opened and what the server recorded |
| `s8_tunnel.sh`, `tunnel.txt` | H2 through a real cloudflared quick tunnel (the tunnel host name is redacted) |

The same rows were first run on the build of `77e6a51` with the same results; they were run again
here because `4e86a9a` changes `cantus/serve/_guard.py`.
