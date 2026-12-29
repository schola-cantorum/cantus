# Who receives the token: the stage-8 protocol of epic 0006 and its probe

Run on 2026-12-29, before the spec froze (`docs/agents/workflow.md`, stage 2, "Untried stage-8 surfaces").

| File | What it is |
|---|---|
| `probe.py` | the harness: the installed `cantus tui` in a pseudo-terminal, against servers and proxies in the harness's own process |
| `run-linux.sh` | the same in a container without a network, with the cases about another computer and another user account |
| `prototype.diff` | a throwaway change of `cantus/` on `2580608`. It shows that every case can pass. **It is not the implementation** and was not reviewed |
| `baseline.txt` | the control: a wheel of `2580608` (0.7.2 plus records), which has to fail |
| `prototype.txt` | the same commit with `prototype.diff` |

| Run | Baseline | Prototype |
|---|---|---|
| Linux arm64, Python 3.12.16, httpx 0.29.0, no network, 65 cases | 17 pass, 48 fail | 65 pass |
| macOS arm64, Python 3.13.14, httpx 0.29.0, 55 cases | 12 pass, 43 fail | 55 pass |
| macOS arm64, Python 3.10.19, httpx 0.27.0, textual 8.0.0, rich 14.2.0, 55 cases | 12 pass, 43 fail | 55 pass |

The prototype has the answers that were chosen for Q1 to Q5 of `requirement.md`. `t77-api-key-and-login-today` and `k3-other-program-on-127` record facts for those questions.

What passes on the baseline is what must not change (a normal server, `localhost` with one listener, no token, a login without a token, a
token of 7 characters, a costly answer, a real `cantus serve`, and the token to another computer, which 0.7.2 sends without a flag). A baseline run in which one of those fails, or `control` fails, says nothing.

**Changed after round 2 of the review** (it read the harness and the records of `5ee1a3c`, 54 and 44 cases): the cases that V2-3 missed, a word for broken cases, the reason of a skip, the type that each crash has to name, a case in which Textual does not call the app's method, and at least 20 connections in `k3-reset-at-once`. That last one had stopped after two
connections, and its repair found a trap: **a socket that was reset does not know its peer any more,** so a client that asks it which address it reached crashes the dashboard with a `TypeError`. Both builds were run again.

## What stands in for something real

- **Another computer**: 192.0.2.10, of a documentation network, on the loopback interface of a container, and `class.test`, which leads there.
- **The proxy settings of the system**: `urllib.request.getproxies` is replaced in the program. The prototype never calls it for an address on this machine.
- **A crash**: the program is made to fail where the steps of a run are asked for.
- **The proxy**: a listener that records the request and answers it.

## How it judges

Who was connected to: every listener counts connections, not only whole requests. A refusal: the exact line, no connection, no lookup. A crash: the place of the error, no value of a random variable, no piece of the token. A pane: each tab by itself. Time: that case runs alone. A case that fails in itself is `BROKEN`, not `FAIL`; a missing one is `SKIP`, with the reason.

## Not run

Windows; Linux x86_64; a real proxy product or tunnel; the real proxy settings of a system; a real second computer. The spec says for each what follows.

## Running it

`<env>` is a fresh environment with the wheel and its extras `serve` and `tui`; the harness needs its own Python with `cryptography`.

```bash
python probe.py <env>/bin/python <commit>
```

`--case WORD` runs the cases whose name has that word. A full run takes about a minute. For Linux, `run-linux.sh <image> <env in the image>/bin/python <commit>`; the image is `python:3.12-slim` with `cryptography` and an environment with the wheel (`python -m venv`, then its extras `serve` and `tui`).
