# Stage-8 harness of epic 0005 (AC-17, AC-18, AC-19)

It runs an installed `cantus tui` in tmux, against a stub server that misbehaves or a real `cantus serve`,
and says for each scenario `PASS`, `FAIL` or `NOT VERIFIED`, with the reasons.

| File | What it is |
|---|---|
| `run.py` | the harness: scenarios, terminal, measurements, the record |
| `verdict.py` | what a measurement means: the time limits of `ticket-rules.md`, section 3, and the spec's 20 presses |
| `server.py` | the misbehaving server; its log has the start and the end of every request |
| `tls_server.py` | the same answers behind TLS 1.2, with the usual key exchange or a costly one (T-0069) |
| `test_harness.py` | tests of `verdict.py` and `server.py`; run by name, CI does not collect them |
| `run-T-0051.txt`, `screens-T-0051/` | the baseline run of T-0051 and its judged screens |
| `run.txt` | the baseline run that review round 2 read; its hash is in `review/round-2.md`, so it stays as it was |

## Running it

From the repository root. Build the wheel from a clean export of the commit, install it with the extras
`serve` and `tui` in a new environment, and give the harness that environment, a folder outside the
checkout, the wheel and the commit:

```bash
PROBE=.proj.specs/0005-tui-availability/reports/stage8-probe
.venv/bin/python $PROBE/run.py <env>/bin/python <workdir> --wheel <wheel> --commit <sha> [scenario ...]
.venv/bin/python -m pytest -c /dev/null $PROBE/test_harness.py
```

- It refuses an editable install, a wheel that is not the installed one, and a commit whose `cantus/*.py`
  are not the installed ones.
- Without names every scenario runs but `label`, which can use a gigabyte on a build without a fix, and `socks-crash`,
  which needs an environment with the package `socksio`; `proxy-socks5` needs one without it.
  `control` always runs, and without a good `control` nothing counts.
- A full run takes about three minutes. The exit status is 0 when every scenario passed.
- AC-19 wants the four `quit-` scenarios on Python 3.13 **and** 3.10: run them again, by name, with a 3.10
  environment.
- `NOT VERIFIED` is what the spec calls "not verified"; its `VACUOUS` is the reason "the server never got GET …".
- **Before a record is committed,** replace the paths of the machine in it by `<env>`, `<workdir>` and
  `<scratch>`: a crash prints them, broken over two lines. `PROBETOKEN` is the harness's own fake token.

## Adding to it

- **A scenario of the usual kind:** a `Scenario` in `run.py`, in `ALONE` when it measures how fast an answer is
  drawn, else in `TOGETHER`. It names the request it is about and at least one text that a fast server's
  answers do not show; `test_harness.py` checks that. Add a mode to `server.py` if it needs one.
- **A text that has to be there early,** such as `(loading…)` within 3 s: the same with `read_by=3.0`. The digit
  keys are pressed around the reading.
- **Text that grows when it is escaped:** a mode in `server.py` like `wide-cell-del`, and an entry in `ALONE`. `wide-text` is the worst
  combination known (T-0056): every pane but Health is full of
  values that all differ. `wide-permissions` looks at the slowest tab with the same data;
  `many-cells` is the slowest answer the attack on T-0056 found.
- **A text that must be gone,** as in `loading`: a method of `Bench` and a function in `verdict.py`. It first has to see that text on the screen; without that
  the verdict is `NOT VERIFIED`.
- **A failure:** a `Failure` in `FAILURES` of `run.py`: what the program is given, and the line that it has to say, or
  the words of a crash. It counts the secrets, which are made for the run.
- **An interval** (T-0068): a value in `REFUSED_INTERVALS` or `RUNNING_INTERVALS` of `run.py`. `interval` starts the program once per value, and
  the kernel ends one that hangs after 25 s (`alarm`, by way of `perl`). On a build without the fix, run it with `control` and
  `real-server` only: the programs that hang take a whole CPU, and other scenarios run at the same time.
- **A TLS server** (T-0069): a mode in `tls_server.py` and an entry in `TLS` of `run.py`. They run one at a time, after `ALONE`, with the limit of `control`. A build without the fix fails all but `tls-usual`; run it once as the control, because it also shows that the exchange is a costly one.
- **Another kind,** such as `redirect`: a method of `Bench` beside `bad_token`, its name in `SPECIAL`, and a function
  in `verdict.py` with its tests.

Texts that wait for a decision are added by the ticket that decides them.

## The baseline (`e4d6957`, 2026-12-22)

| Verdict | Scenarios |
|---|---|
| PASS | `control` and `real-server` (the controls), `quit-poll`, `chunks`, `wide`, `wide-inspector`, `wide-cell` (by luck, see below) |
| FAIL, keys not handled | `startup`, `startup-health`, `refresh`, `highlight`, `select`, `quit-startup`, `quit-refresh`, `quit-trace`, `tiny`, `product`, `collide` |
| FAIL, too slow | `label-small` |
| FAIL, text missing | `gzip`, `toolarge`, `informational`, `poll-slow` (added by T-0052), `redirect` (added by T-0053; the program ends, and the API key is in its output) |
| FAIL, keys not handled | `spaces`, `chunk-spaces` (added by T-0053; one line holds the program for up to a minute) |
| FAIL, another reason | `late-answer` (r0 after r1), `bad-token` (token printed, traceback, status 0) |

`label` was not run on this build.

Added by T-0056 (`reports/T-0056/stage8/baseline.txt`): `wide-cell-del` FAIL (a key took 3.5 s, and no notice), `wide-text` and `wide-permissions` FAIL, text
missing. `wide` and `wide-cell` ask for the notices of T-0056 since then, so they fail on the baseline too.

**`wide-cell` is at the edge.** Each poll freezes the screen for about 0.8 s, and `q` is pressed once, so the verdict
depends on when it falls: 0.33 s in the committed run, 1.01 s and 1.26 s (FAIL) in two runs before it. T-0056 has
to bring the freeze down, not to find a run that passes.

## What it does not show

Other terminals, Windows, Linux, slower machines, a real proxy. For `2` to `5` it sees that the Dashboard went
away, not which tab came. Of the digit keys the record keeps every time and the slowest screen.

## Facts checked while the spec was written (2026-12-22)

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

**Vacuous readings** met in the first version, now guarded: a poll can send the request a key is meant to
send; `late-answer` shows nothing unless the late request is on its way before the key, and nothing when
r1 never appears; `product`, `label` and `collide` need tab 4 on the screen.
