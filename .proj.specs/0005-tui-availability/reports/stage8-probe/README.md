# Stage-8 harness and its baseline run (AC-17, AC-18, AC-19)

Run on 2026-12-22 on the **baseline**: a wheel built from `git archive 4c344cc` (its `cantus/` is that
of `main` `e4d6957`), installed in new environments outside the checkout. Surface: the installed
`cantus tui` in tmux 3.6b (140×40), Apple M1, macOS 27.2.1. `server.py` is the misbehaving server,
`run.py` the harness, `run.txt` its output on Python 3.13 and, for the `quit-` scenarios, 3.10. A key
press counts as handled when the screen shows its effect.

| Scenario | Baseline | Reading |
|---|---|---|
| `control` | every press handled at once; `q` with status 0 | control: the harness sees keys work |
| `real-server` (a real `cantus serve`, auth `bearer`) | all tabs as expected, two runs with different steps | passes already; a guard |
| `startup`, `startup-health`, `refresh`, `highlight`, `select` | no key handled in 6 s | fails, as AC-17 expects of the baseline |
| `quit-startup`, `quit-refresh`, `quit-trace` | `q` not handled in 6 s | fails, as AC-19 expects |
| `quit-poll` | `q` handled, status 0 | passes already (E2); a guard |
| `tiny`, `product`, `collide` | no digit key handled in 6 s | fails, as AC-18 expects |
| `label-small` (20 kB label, 999 edges) | slowest press about 5 s | fails. `label` (900 kB) was **not run** on the baseline: it would draw about 900 MB |
| `chunks`, `informational`, `wide`, `wide-inspector`, `wide-cell` | handled within 1 s | dense but bounded answers fit in 1 s here; see `run.txt` for the numbers |
| `gzip`, `toolarge` | drawn as if normal, no text | fails: AC-18 wants the refusal text |
| `late-answer` | r1 selected, then the Inspector goes back to r0 | fails, as AC-19 expects |
| `bad-token` | traceback, token printed, exit status 0 | fails, as AC-19 expects. It is also the control for finding a traceback in the screen's history |

**Vacuous readings** met while writing it. A poll can send the request a key is meant to send, so the
TUI is paused before `r`, Down and Enter are measured (in the first version `highlight` was blocked by
a poll and never asked for r1). `late-answer` proves nothing unless only the *first* request for r0 is
late and has arrived before the key. `product`, `label` and `collide` prove nothing unless tab 4 is on
screen. `run.py` prints `VACUOUS` when the server never got the request a scenario is about.

## Facts checked on the way

- Highlight events of a table rebuild can be suppressed with Textual's `prevent` without losing the
  user's: a rebuild inside a background worker posted none; Down, Enter and a click still did.
- httpx's `trace` extension tells "never connected" from "connected, no whole answer" for a refused
  port, an unanswered TLS handshake, a silent and a dripping server; cancelling in mid-body raised
  `CancelledError` at once under an anyio deadline (Python 3.13 and 3.10).
- A cookie jar whose policy allows no domain kept 0 of 42,000 cookies over 12 answers.
- Re-raising an exception without its traceback and context removed the token from Textual's crash output
  and kept the exception's type; without that, a `MemoryError` while sending printed the token.
- A title in the top border of all five panes is on the screen at 140×40, and at 80×24 when it is no
  wider than 26 columns.

Not covered: other terminals, Windows, Linux, slower machines, a real proxy.
