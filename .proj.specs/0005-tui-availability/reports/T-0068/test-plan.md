# T-0068 test plan (approved, second draft)

Ticket: `.proj.tickets/0005-tui-availability/T-0068-poll-interval-that-cannot-work.md`. Base: `1d5e8e4`.

**Approved by the user on 2026-12-26,** in this ticket's session, at `eab4108`, before any test and any product code. Question: 「要照這份計畫開始實作 T-0068 嗎？」, with a summary that named the bound of 0.01 without a maximum, the `ValueError` for Python callers, the wider scope, and the two additions, each with its cost. Answer: 「照計畫開始」. The merge stays with the user.

`challenger.md` holds the challenger's report on the first draft and the answer to each objection. The first draft proposed 0.1 to 86400; this one proposes a lower minimum and no maximum.

## Measured today

`probes/intervals.py` ran each value in tmux on an installed build: macOS, Apple M1, Python 3.13, Textual 8.2.8. The output is `probes/intervals.txt`. The kernel ends each program after 40 s. Digit keys are pressed during the measurement, so the CPU shares are a little high; without any refresh it is 11 to 13 %.

| Value | `main` (`1d5e8e4`) | 0.7.1 |
|---|---|---|
| `-1`, `-inf` | hangs: nothing drawn, a whole CPU; digit keys, `q`, and for `-1` Ctrl+C and Ctrl+Q do nothing | the same |
| `nan` | hangs | draws and refreshes without a pause (102 to 142 a second); `q` worked in one of two runs, in the other Ctrl+C and Ctrl+Q did nothing either |
| `0`, `-0.0`, `inf`, `1e999` | draws, keys work, **never refreshes by itself**; the title says `polling every 0s`, `infs` | the same |
| `abc`, nothing after `=` | usage, `invalid float value: 'abc'`, status 2 | the same |
| `1e-9` | **hangs** | **hangs** |
| `1e-6` | **hangs** (two of two) | draws, 173 refreshes a second |
| `2e-6` to `1e-3` | draws, 81 to 98 % CPU, 41 to 126 refreshes a second | `1e-5` to `1e-3`: 85 to 92 %, 126 to 161 a second |
| `0.01` | draws, 76 % CPU, 90 a second, keys at most 0.05 s | 59 %, 77 a second |
| `0.05`; `0.1` | 29 % CPU, 20 a second; 19 to 23 %, 10 a second | `0.1`: 18 % |
| `1e300` | draws, keys work, no refresh within the run | the same |

On Python 3.10 `main` hangs for `-1`, `nan` and `1e-9` too.

With the harness's largest answers (`wide-text`, `main`) the interval makes no visible difference to the keys; the default is the slowest: `2` 0.47 s, `1` 0.29, `0.5` 0.30, `0.1` 0.31, `0.01` 0.26, at 85 to 98 % CPU.

**Where the hang ends.** Read in Textual's `timer.py` and `_time.py`: a tick that is already due is skipped without waiting, the next one is due one to two intervals from now, and a wait of less than 0.5 ms does not wait at all (1.5 ms on Windows). So an interval clearly above that always gives the keys a turn, on a slow machine too; below it, the hang depends on what a tick costs. Measured with ticks made slower (`probes/slow_tick.py`): with 10 ms more per tick, `0.01`, `0.002` and `0.001` draw, keys take at most 0.09 s, `q` works; with 1 ms more, `1e-4` hangs.

## Decisions, approved with the plan

1. **The bound.** Decided was "finite and above 0", and that still hangs. Proposal: **finite and at least 0.01 s; no maximum.** It is the smallest change to the decision with a margin (seven times the longest wait that does not wait, the one on Windows). It refuses values that run today, from about 2e-6 to 0.01; at those the TUI takes most of a CPU.
   - `0.001` would do on macOS and Linux, but not by the reading on Windows.
   - `0.1` would spare the server and the battery, but refuse `0.05` and `0.01`, which work.
   - A maximum does nothing against a hang. By calculation, not run, a number near `1e300` becomes 0 on Windows: the timer would fire without a pause, and the keys would still work. It is listed under "Not covered".
2. **Python callers.** `run_tui(poll_interval=…)` and `CantusTUI(poll_interval=…)` are public. Proposal: `ValueError` before anything is drawn, by the rule and in the words that `IntrospectionClient(timeout=…)` has since T-0052: an `int` or `float`, no `bool`, no string, no `Decimal`.
   - Cost: a script or headless test that passes `0` or `float("inf")` to switch automatic refresh off runs today and will raise; a large number such as `1e9` does the same job. `Fraction(1, 2)` and `True` work today and will raise. `Decimal("0.5")` starts today and, as read in `timer.py`, never refreshes by itself.
3. **The scope.** The user gave up spec and stage 3 for "finite and above 0". Points 1 and 2 go a little further: values below 0.01 and the exception. 0.7.2 then refuses values that ran in 0.7.1, as already decided for `0` and `inf`.

## Texts

- Command, after argparse's usage lines, as for every mistyped argument:
  `cantus tui: error: argument --poll-interval: has to be a finite number of seconds, at least 0.01`
  It replaces `invalid float value: 'abc'`. A missing value keeps argparse's `expected one argument`, status 2; so do `--poll-interval -inf`, `-nan` and `-1e5` with a space, which argparse takes for flags.
- Python: `ValueError: poll_interval has to be a finite number of seconds, at least 0.01`
- `--help`: `Seconds between automatic refresh ticks, at least 0.01 (default: 2.0).`
- Pages, the cell of `--poll-interval` (`0.01`, `2`, `p` and `nan` are set as code):
  - en: `Auto-refresh interval in seconds, at least 0.01. With a smaller number, or a value that is not a finite number, the TUI does not start: it prints a line that says so and exits with status 2. This check comes with the release after 0.7.1; in 0.7.1 a negative number makes the TUI hang, and no key works. To stop automatic refresh, press p`
  - zh-TW: `自動刷新間隔，單位是秒，最小是 0.01。如果設得更小，或設成無限大、nan 或文字，TUI 不會啟動，而是印出一行說明，並以結束代碼 2 退出。這項檢查要到 0.7.1 的下一版才有；0.7.1 遇到負數會卡住，按什麼鍵都沒有作用。想停止自動刷新，請按 p`

## Design

- `cantus/tui/__init__.py`, which needs no Textual, gets one function that checks a value and raises the `ValueError`. `CantusTUI.__init__` calls it first, so `run_tui` has it too.
- `cantus/cli.py` gets a small function as the argument's `type`: `float(text)`, then the same check, and either failure becomes an `argparse.ArgumentTypeError` with the text above (argparse shows only that type's own words).
- Of a bad token and a bad interval, `run_tui` reports the token first.

## Rows

| # | Kind | Seam | Test intent | Scope | AC | Boundary conditions |
|---|---|---|---|---|---|---|
| 1 | R | `main(["tui", "--poll-interval=…"])` | status 2; stderr begins with the usage and its last line is the text above; no traceback; the app is not run | `test_cli_tui.py` | A1, A2 | `-1`, `0`, `-0.0`, `nan`, `inf`, `-inf`, `1e999`, `abc`, empty, `5e-324`, `1e-9`, `0.00999` |
| 2 | G | the same | accepted values reach the app as they are; without the flag it is 2.0 | `test_cli_tui.py` | A3 | `0.01`, `1e1`, `1e300`. Mutations: `<=` made `<`; the bound moved up |
| 3 | R | `CantusTUI(poll_interval=…)` | `ValueError` with the text above | `test_app.py` | A4 | the numbers of row 1, `"2"`, `None`, `True`, `Decimal("0.5")`, `10**400` |
| 4 | G | `run_tui(poll_interval=…)` | the same `ValueError`; the app is not run, nothing on stdout or stderr | `test_cli_tui.py` | A4 | `-1`, `nan`, `1e-9`. Mutation: the constructor does not check |
| 5 | G | the app, headless | it refreshes by itself; exists: `tests/tui/test_background.py`, at 0.1 s | - | A3 | Mutation: the timer gets another number |
| 6 | G | `main()` where importing Textual fails | row 1's line and status 2, not the install hint | `test_cli_tui.py` | A1 | `-1`. Mutation: the check moves into `_cmd_tui`, after the import |
| 7 | R | `cantus tui --help` | says `at least 0.01` (`0.1` alone is in `127.0.0.1`) | `test_cli_tui.py` | A5 | wrapped lines are joined first |
| 8 | R | both pages | the row of the flag has `` `0.01` `` and the status as `` status `2` ``, `` 結束代碼 `2` `` (a bare `2` is in `2.0`) | `test_tui_page.py` | A5 | en, zh-tw |
| 9 | P | pages, docstrings | the wording above; the docstrings of `run_tui` and `CantusTUI` name the `ValueError` | review | A4, A5 | - |
| 10 | R | the harness's verdict on `interval` | per value: a hang, a request that reached the server, another status or line, a traceback is a failure | `stage8-probe/test_harness.py`, by name | A1 to A3 | - |
| 11 | R | `repr(IntrospectionClient(url))` | only `http://` and `https://`, in any case, stay in front of `***@`; everything else up to the last `@` is masked | `test_no_secret.py`, the table of rows 6 and 6b of T-0054 | A6 | `{user}://{first}@h` gives `***@h`; `htp://{login}@h` too; `HTTPS://` stays (exists) |
| 12 | R, or G if already green | a crash of the TUI with such a URL | the user name is 0 times in the output | `test_crash.py`, if one more parameter does it | A6 | `{user}://{first}@127.0.0.1:9`. As G, mutation: the old pattern |
| 13 | G | `client.snapshot()`, cancelled | `CancelledError` **and** the closed connection within 1 s of the cancellation, one deadline for both | `test_client_deadline.py`, `_cancelled` | A7 | its four stages. Mutation: the connection closes 1.2 s after the cancellation |

No test starts a timer with a refused value, so a red run cannot hang. **One existing helper changes, and becomes stricter:** `_cancelled` of row 13; today it allows 1 s for each half. Measured (`probes/cancel_time.txt`): both are done after 0.11 s at most. The new tests also run on Python 3.10.

Rows 11 to 13 come from the coordinating session: found by Codex in the merged code of this epic, checked there. Row 11 is confirmed here: `alice://part@host` is shown as `alice://***@host`.

## Stage 8

New scenario `interval` in `stage8-probe/run.py`, on the wheel of the last commit with a shipped file, in tmux. Each program runs under `alarm` (no handler for it in Python), so a hang ends by itself. The record has a result for each value.

| Given | Expected | 0.7.1 as control |
|---|---|---|
| `-1`, `-inf`, `1e-9` | the line, status 2, no request at the server | hangs |
| `nan` | the same | refreshes without a pause; `q` may do nothing |
| `0`, `inf` | the same | starts, never refreshes by itself |
| `abc`, empty | the same | status 2 with argparse's own words |
| `0.01` | draws, digit keys at most 1 s, more than one refresh by itself, `q` with status 0 | the same |
| `1e300` | draws, keys and `q` as above; no refresh by itself is expected | the same |

On 0.7.1 every value of the first four lines has to fail, each for the reason in its cell. Together with `control` and `real-server`, on Python 3.13 and 3.10. Also a script: `run_tui(poll_interval=-1)` ends with the `ValueError`.

## Changes since the approval

- **Row 12 is gone.** The case was green on the old code, and the old pattern did not make it fail: no crash that the test causes shows the client. The plan had it on the condition "if one more parameter does it". Row 11 holds the behaviour.
- The test of row 3 is in `test_cli_tui.py` beside row 4, not in `test_app.py`, because both use the same values.
- Row 8 looks for `status 2` and `結束代碼 2` without code marks, as both pages write a status elsewhere.
- **Two statements about Windows above are wrong** (found at stages 6 and 7; read, not run). A wait under 1.5 ms does not wait there either, but it still gives the event loop one turn, so 0.001 would perhaps not hang; 0.01 stays because nobody has tried it. And `1e300` does not fire without a pause: see "Not covered".
- The page cells say that the usage comes first and the reason is in the last line, and both name `inf` and a word as examples.
- The harness: `1e300` may refresh once only, `0.01` has to do so at least 20 times, the usage is checked, and any request counts for a refused value.
- CPU shares under "Measured today" are approximate for a second reason: up to four values ran at the same time.
- Row 13: with its mutation the helper as it was passes, so the old one could not notice.

## Not covered

- Linux and other terminals. That an interval of hours really refreshes after hours.
- **Windows, calculated, not run:** from about 1e28 s on, the wait becomes 0 in 64 bits and the timer fires at once. Once the waits add up to more than about 1.8e301 s (for `1e300` after some 17 times) the timer ends with an `OverflowError`: no refresh comes by itself any more, and leaving may print a traceback and end with status 1. 0.7.1 is the same. `1e9` is safe everywhere.
- **The URL in the frames of the `ValueError`.** A tool that prints the variables of every frame (`pytest -l`, some error trackers) shows the `url` that was given to `run_tui` or `CantusTUI`, with its login. Python's own traceback does not, the message does not, and `cantus tui` never gets there. The `SystemExit` of `run_tui` has been the same since T-0054, whose promise covers the client and `cantus tui`.

The contract lines for T-0057 are in the ticket's Comments.
