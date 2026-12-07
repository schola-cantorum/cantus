# C2 browser leg (run before the spec, as `chain-analysis.md` asks)

Run on 2026-12-05 on `main` at `e0e5b00` (cantus 0.7.0 source in the development environment).

- Target: `cantus serve --registry-import probe_tools:registry` as a real process on its defaults
  (`127.0.0.1:8765`, auth `none`). `probe_tools.py` registers one Tool, `add`, whose body appends a
  line to `marker.txt`.
- Attacker: `attacker.html`, served by `python3 -m http.server 8899` on `127.0.0.1`, opened as
  `http://localhost:8899/attacker.html` in the Claude desktop app's built-in Chromium browser. The
  page is a different origin from the target (host and port differ).

Observed:

| Request from the page | Server log | Tool body ran? | Browser |
|---|---|---|---|
| `POST /tools/add`, `Content-Type: text/plain`, body `{"a": 1, "b": 2}` (no preflight) | `POST /tools/add 200` | yes: `marker.txt` holds `add(1, 2) ran` | response blocked by CORS (`Failed to fetch`) |
| Same with `Content-Type: application/json`, body `{"a": 10, "b": 20}` | `OPTIONS /tools/add 405`, no POST | no | preflight failed |

Reading: a cross-origin page in a real browser runs a Tool on the default loopback server with a
simple request; it cannot read the result. Requiring `application/json` alone stops this attack
because the preflight fails, but not DNS rebinding, which needs the `Host` check.

Not covered: an attacker page on a public origin. Chromium's local-network-access restrictions may
block or prompt for that case; this run does not show either way.
