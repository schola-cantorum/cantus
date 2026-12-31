# T-0060, stage 8

Run on 2026-12-23, macOS 27.2.1 arm64. Three builds, each in a fresh venv outside every checkout, nothing on
`PYTHONPATH` but this folder's registry (`builds.txt`: commits, sha256, `cantus.__file__`, versions):

- **ticket**: wheel of `78a9b8f`; the commits after it change pages, tests and records, nothing under `cantus/`
- **main**: wheel of `2e59aac`
- **v0.7.0**: the released wheel from PyPI

## S8-1 and S8-2: real `cantus serve`, raw sockets

`run.sh <python> <outdir> <ticket venv> <main venv> <0.7.0 venv>` starts twelve servers (three builds, auth `none` and
`bearer`, with and without a static mount at `/`), each on a port that was free before and bound after, stopped by pid.
`drive.py` sends each request four times: plain, with a foreign `Origin`, with a foreign `Host`, and relayed. The registry is `k1reg.py`:
the shipped LINE channel, a student's channel at `/channels/demo` and `/channels/live`, and the student's routes
`/{agent}/run` and `/{room}/ws`. Outputs: `ticket.txt`, `main.txt`, `v0.7.0.txt`.

| | ticket | main | v0.7.0 |
|---|---|---|---|
| Foreign and relayed requests under `/channels/` that no channel route serves (21 per server) | all refused, 403 or 400, one record each | none refused | none refused |
| `/channels/run` and `/channels/ws` handlers that ran, per server | only the plain requests (3 and 1) | all (12 and 4) | all (12 and 4) |
| `POST /channels/demo`, WebSocket `/channels/live` | 200, 101 for all four | the same | the same |
| LINE, signed / bad signature | 200 / 401 for all four | the same | the same |
| `/channels/nope`, `/channels/demo/`, plain, no mount | 404, 307 | 404, 307 | 404, 307 |

Not vacuous: every server answered the plain request to `/channels/run` with 200 (`drive.py` stops otherwise).

## S8-3: a real browser

`browser.txt`. `browser_servers.py` and `page/attacker.html`; Chromium 156, auth `bearer`. The page, on another port, posts to
`/channels/run` and opens a WebSocket at `/channels/ws`. On `main` both handlers ran and the page read the WebSocket's
answer; on the ticket build no handler ran and there are four refusal records. This run used the wheels of `1574426` and `970c999`;
`cantus/` is identical in `78a9b8f` and `2e59aac` respectively (`git diff`).

## Not covered

No chat platform was contacted (OQ-001). macOS only. The attacker page was on another local port, not a public site.
