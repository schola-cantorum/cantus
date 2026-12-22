# Stage-8 feasibility probe (AC-17, AC-18, AC-19)

Run on 2026-12-22 on the **baseline**: a wheel built from `git archive 4c344cc` (its `cantus/` is that
of `main` `e4d6957`), installed in new environments outside the checkout. Surface: the installed
`cantus tui` in tmux 3.6b (140×40), Apple M1, macOS 27.2.1, against `server.py` on a loopback port.
`run.py` is the harness, `run.txt` its output. A key press counts as handled when the screen shows
its effect.

| Scenario | Baseline | Reading |
|---|---|---|
| `control` (fast, small answers) | slowest of 52 presses 0.05 s; `q` 0.29 s, status 0 | control: the harness sees keys work |
| `startup`, `startup-health`, `refresh`, `highlight`, `select` (1 byte/s) | no key handled in 6 s | fails, as AC-17 expects of the baseline |
| `tiny` (1 MB of 2-byte sessions), `product` (45 kB dataflow, tab 4) | no key handled in 6 s | fails, as AC-18 expects |
| `wide` (946 kB roll-up), `wide-inspector` (957 kB trace, tab 5) | slowest press 0.29 s and 0.61 s | the largest accepted answers fit in 1 s here |
| `gzip`, `toolarge` | drawn as if normal: `up · cantus stub` | fails: AC-18 wants the refusal text |
| `late-answer` | run r1 selected, then the Inspector goes back to r0 | fails, as AC-19 expects |
| `quit-in-poll`, Python 3.13 and 3.10 | `q` 0.37 s and 0.30 s, status 0, no traceback | passes already (E2); a guard for the new background work |

**Vacuous readings** met while writing it, and how the harness avoids them: `late-answer` proves
nothing unless only the *first* request for r0 is late, because the baseline asks for r0 twice per
poll and the second request blocks the keyboard until both have answered; `product` proves nothing
unless tab 4 is on screen.

## Two facts checked on the way (Python 3.13 and 3.10 for the second)

- Highlight events of a table rebuild can be suppressed without losing the user's: with Textual's
  `prevent`, a rebuild inside a background worker posted none; `Down`, Enter and a click still did.
  Without it the same rebuild posted two.
- An overall deadline can tell "never connected" from "connected, no whole answer": httpx's `trace`
  extension reports the start of the request headers for a silent and a dripping server, and not for a
  refused port or a server that never answers the TLS handshake. Cancelling a request in mid-body
  raised `CancelledError` at once under an anyio deadline.

Not covered: other terminals, Windows, Linux, slower machines, a real `cantus serve`.

Left for the ticket's own stage 8: wait for the texts and notices that AC-17 and AC-18 name (the probe
measures for 5 s, about one deadline), and add the real `cantus serve` run of AC-19.
