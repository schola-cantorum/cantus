# T-0080 test plan (draft, not settled)

Ticket: `.proj.tickets/0005-tui-availability/T-0080-leaving-does-not-crash.md`. Base: `2580608`.

**To be settled by the committee** that the user set up on 2026-12-28, in the coordinating session. Question of 2026-12-29: 「要啟動這四個 session，並讓委員會審定 epic 0003 之前各票（包括 T-0084 和 T-0072）的測試計畫嗎？」, answer 「啟動，由委員會審定」; T-0080 was named in the same message.
Who settled it and when: open. **The user has not read this plan.** No test and no product code exists.

## Measured

- **The crash did not come back** (`probes/crash.txt`): 300 valid exits, the limit that the committee set, on Linux x86_64 with the versions of the crash (Python 3.13.18, OpenSSL 3.5.5), with core files and gdb ready. 76 pressed the key as CI does; for 224 the key was moved, so that OpenSSL ended about when the program did (in 206 more exits it had ended just before). With a fixed rate of 1 in 95, none in 300 has a chance of about 4 %.
  So there is no backtrace and the cause is not known. The change is judged by what it avoids.
- **One call into OpenSSL** (`probes/calls.txt`), the longest of a connection; Linux, macOS and Windows, 3.10 and 3.13: usual certificates at most 1.2 ms; DHE with 2048 bits at most 14 ms, 3072 bits 57 ms, 4096 bits 124 ms; 8192 bits 0.17 to 0.48 s; 10,000 bits 0.6 to 1.3 s.
- **Ways out** (`probes/ways_out.txt`, macOS, a throwaway prototype with 0.2 s): `q`, a crash of the app and a SIGINT from outside all come back from `main()` with a status, 0, 1 and 0. So one place is enough. With the prototype `atexit` does not run, the status is the same and the traceback is complete.
- `cantus/` registers nothing with `atexit`.

## Decisions

1. **Where.** A new private function `cantus.cli._command()` calls `main()` and then ends the process. `[project.scripts]` in `pyproject.toml` and `cantus/__main__.py` use it. `main()`, `run_tui()` and the client do not know of it, so no program that calls them can be ended.
   - `pyproject.toml` changes one word, `cantus.cli:main` to `cantus.cli:_command`: no dependency. A script that an older version installed calls `main()` and keeps today's behaviour until cantus is installed again, which each upgrade does; an editable checkout needs `uv sync`.
   - A program that runs `cantus` with `runpy` as `__main__` gets the command, and with it the hard end.
   - Not taken: a flag or a global that `main()` reads. A caller could meet it by accident.
2. **The wait: 0.2 s for all threads together,** the upper end of the committee's 50 to 200 ms. It holds every exchange up to 4096 bits that was measured, on the slowest machine 124 ms; what is longer is not waited for. It is spent only when a thread is alive, and ends with it. With 0.05 s a usual DHE server on a slow computer would take the hard way; both ways are right for the user, so the number is not critical.
3. **Which threads:** those named `cantus-tui-tls` in `threading.enumerate()`. They are looked for only if `cantus.tui._tls` is loaded, so `cantus serve` is not touched. In the microseconds in which a thread has left that list but not yet the system, the program ends as before.
4. **The hard end:** flush `sys.stdout` and `sys.stderr`, then `os._exit(status)`. A stream that is missing, closed or cannot take the rest is passed over. In that last case Python itself would end with 120; here the status stays.
   - What is skipped: `atexit` functions of other packages or of a `sitecustomize`, for example of a coverage tool, and temporary files that are removed at the end. Only when a call is still at work after the wait.
5. **An exception that leaves `main()`,** such as `SystemExit` for a wrong option, goes on as before, without a wait. None is known that leaves it with a TLS thread at work.
6. **No lasting change under `.github/`.** The job "leaving the TUI" runs the same file; its three systems, two Pythons and `CANTUS_LEAVING_HAS_TO_BE_SEEN` stay. Stage 8 on Linux and Windows needs the installed wheel (ADR-0018): once more a temporary workflow on this branch, removed before the pull request opens.
7. **C1** in `review/security-T-0069.md` gets a dated addition: it happened, and what this ticket does. The record of that day stays.

## Rows

"The command" is run twice, as `python -m cantus` and through the object that `pyproject.toml` names. "Held": a thread of `Threads.run` whose call waits for as long as the test says; no OpenSSL, no speed. `tests/tui/test_command_end.py`, in subprocesses, on every system, unless a row says otherwise.

| # | Kind | Test intent | AC | Boundary conditions, control |
|---|---|---|---|---|
| 1 | R | `tests/tui/test_leaving.py`: the real program in a real console, `q` while the costly exchange is computed: status 0, terminal as before, nothing printed, and `atexit` did not run | A1, A4 | the test's program puts a note in front of `os._exit`: how many threads were alive. A run counts when that note says 1; without one it is repeated, as today. Red today: `atexit` ran |
| 2 | R | The same with a crash of the app: status 1, one whole traceback | A1, A4 | as row 1; on Windows the text is not seen, as today |
| 3 | R | The command with a held thread: `atexit` does not run, the status arrives, text that was still in the buffers of stdout and stderr arrives whole | A1 | status 0 and 1; stdout and stderr are pipes, more than one buffer of text without a newline at the end; both ways to start the command |
| 4 | G | A held thread that ends within the wait: `atexit` runs, no `os._exit` | A2 | ends 0.05 s after `main()` returned, with the wait set to 30 s by the test, so that a slow machine cannot fail it. Mutation: no wait |
| 5 | G | No thread: `atexit` runs and nothing is waited for | A2 | also when a thread was there and has ended. `time.sleep` and `Thread.join` are counted. Mutation: a fixed sleep |
| 6 | G | Three held threads, those of three clients: one wait for all | A1 | the timeouts given to `join` add up to at most the wait, read from the calls and not from a clock. Mutation: the wait for each thread |
| 7 | G | A stream that is closed, `None`, or a pipe nobody reads any more: the status arrives, no traceback | A1 | stdout and stderr. Mutation: the errors of `flush` are let through |
| 8 | G | `main([...])` and `run_tui()` return with a held thread, the next line of the program runs, its `atexit` runs, and it ends with its own status | A3 | status 0 and 1 (`run_tui` raises `SystemExit`). Mutation: the end is put into `_cmd_tui` |
| 9 | G | Other ways through the command end as before: `--help` 0, a wrong option 2, the missing extra 1, an exception with its traceback 1; `cantus serve` does not load `cantus.tui._tls` | A2, A3 | `atexit` runs each time. Mutations: the status is dropped; `_tls` is imported at the top |
| 10 | R | `tests/docs/test_tui_page.py`: both pages have the sentence for Python programs | A5 | en, zh-tw |
| 11 | P | CHANGELOG, guide, pages, docstrings, records | A5 | the list under "Texts" |

Rows 1 and 2 depend on speed only in whether a run counts. The file says on which systems and Pythons it holds, as before.

## Texts

- **CHANGELOG,** Unreleased, 修正: 在 `cantus tui` 按 `q` 或程式當掉時，如果加密計算還沒做完，指令最多再等 0.2 秒就直接結束，不再經過 Python 的收尾；以前在 Linux 上偶爾會在最後當機（SIGSEGV）。原因沒有找到。自己呼叫 `run_tui()`、`main()` 或 `IntrospectionClient` 的程式沒有改變，仍有這個風險。
- **Both TUI pages,** where a program of one's own is spoken of, else beside the sentence on `https://`. En: "A Python program that calls `run_tui()` or uses `IntrospectionClient` over `https://` can, rarely, crash at its very end if it ends while TLS work is still going on; the `cantus tui` command avoids this." zh-TW: 「自己寫的 Python 程式如果呼叫 `run_tui()`，或用 `IntrospectionClient` 連 `https://`，而且在 TLS 計算還沒做完時結束，極少數情況下會在最後當機；`cantus tui` 指令會避開這個情形。」
- **Guide for 0.7.2,** N5: "it does not keep Python from ending" stays true; one sentence on the risk and on 0.7.3 is added after it.
- **Docstrings** of `run_tui` and `IntrospectionClient`, the comment on the daemon in `_tls.py`, C1, and the ticket T-0069's accepted cost.

## Stage 8

The wheel of the branch in a new environment outside the checkout, its own `cantus` script and `python -m cantus tui`, in a real terminal or console; commit, `cantus.__file__`, Python and system are noted. `atexit` is watched by a `sitecustomize` in that environment, so that nothing of the program is replaced.

| Run | Expected | Control: the wheel of `2580608` |
|---|---|---|
| `q` and a crash of the app during the costly exchange; Linux, macOS, Windows; 3.10 and 3.13; five each | status 0 and 1, terminal as before, `atexit` did not run | the same status, `atexit` ran |
| `q` with a usual `https` server and with `http` | status 0, `atexit` ran | the same |
| 300 valid exits on Linux x86_64, 3.13, with `crash.py`; valid is "OpenSSL was at work when `main()` returned" | none crashes | none of 300 did either: this run shows no harm, it does not show the repair |

A crash of the app needs a change of the program; the `sitecustomize` makes it.

## Size

Product about 30 lines in `cli.py`, `__main__.py` and `_tls.py`, one word in `pyproject.toml`; tests about 200; texts about 8 places.

## Not covered

- The cause. Programs that use the Python API: documented, as decided.
- A crash that comes before `main()` returns would not be avoided. In the crash that was seen, `atexit` had run, so that one came after it.
- SIGTERM, SIGHUP or a closed terminal window end the process without Python's end, as before.
