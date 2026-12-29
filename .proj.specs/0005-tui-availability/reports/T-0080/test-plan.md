# T-0080 test plan (settled)

Ticket: `.proj.tickets/0005-tui-availability/T-0080-leaving-does-not-crash.md`. Base: `2580608`. The challenger's objections to the first draft and the answers: `challenger.md`.

**Settled by the committee** that the user set up on 2026-12-28, on 2026-12-29, at `5fbd526`: approved 3 (Neon, Sonnet, Opus), approved with changes 2 (Astra, Sol). Question of that day: 「要啟動這四個 session，並讓委員會審定 epic 0003 之前各票（包括 T-0084 和 T-0072）的測試計畫嗎？」, answer 「啟動，由委員會審定」; T-0080 was named in the same message.
The coordinating session wrote the ticket's brief, so it only collected the votes. That brief held the crash and its evidence, the committee's decision D1 on the way out, the limit for the reproduction and the order of work. **The user has not read this plan.** The four changes are in the text below, listed under "Changes of the committee".

**It takes effect since the user answered, on 2026-12-29,** in the coordinating session, which relayed it. Question: 「要核准合入 PR 134（`ae76df9`），並且九題都照建議嗎？」, below a table whose first row reads 「換掉 `cantus` 指令的內部進入點，不算改公開介面（T-0080 在等這題）」. Answer: 「核准合入，九題都照建議」. So the new target of the `cantus` script in `pyproject.toml` is no change of a public interface; no spec, no stage 3. The text that counts is that of `a2428a5`. What was weighed:

- Read literally, no: the Charter lists public symbols, seams, flags, endpoints and settings; the command, its flags and its statuses stay, and `main()` stays as it is. But the guide for 0.4.4 calls that entry point "unchanged", and a program that loads the entry point from the metadata and calls it could now be ended.
- Without a second function a program that calls `main()` cannot be told from the command. The committee's advice: it is none, 4 to 1 (Sol: it is one).

## Changes of the committee

1. Ctrl+C during the wait is tested with a real SIGINT, handled within ADR-0002, and what is alive is read from `threading.enumerate()`: decisions 4 and 7, row 5.
2. Row 10 also calls `main()` without arguments, with a mutation that ends the process only when `argv is None`.
3. The `cantus serve` case is a row of its own, 11b, in the usual CI, which has both extras; it shows that the registry module was loaded and the thread had started.
4. Stage 8 looks at the output in a real Windows console once; if that cannot be done, the record says "not verified".

Accepted 5 to 0: the wait of 0.1 s; and that nothing in CI looks for the old crash any more. A test that ends Python with OpenSSL at work would fail now and then for a known reason, and one that may not fail shows nothing.

## Measured

- **The crash did not come back** (`probes/crash.txt`): 506 exits, 300 of them valid, the limit that the committee set, on Linux x86_64 with the versions of the crash (Python 3.13.18, OpenSSL 3.5.5), core files and gdb ready. Only 76 pressed the key as CI does: with a rate of 1 in 95 that many stay clean with a chance of 45 %. For the other 224 the key was moved, so that OpenSSL ended about when the program did.
  There is no backtrace, and the cause is not known. The change is judged by what it avoids.
- **The 2.7 s of the crash** (`probes/left_over.txt`): the first SIGSEGV on such a machine took 2.85 s, later ones 0.2 to 0.3 s, because the system writes the core file. So the time says nothing about the program.
- **One call into OpenSSL** (`probes/calls.txt`), the longest of a connection; Linux, macOS and Windows, 3.10 and 3.13: usual certificates at most 1.2 ms; DHE with 2048 bits at most 14 ms, 3072 bits 57 ms, 4096 bits 124 ms; 8192 bits 0.17 to 0.48 s; 10,000 bits 0.6 to 1.3 s.
- **What is left of it when `main()` returns** (`probes/left_over.txt`), `q` at a random moment of the call, 20 exits for each size, system and Python: nothing up to 4096 bits, in 240 exits. With 8192 bits something in 12 of 120, once more than 0.1 s (0.11 s, Windows). With 10,000 bits always, at least 0.46 s. Leaving the TUI takes longer than the usual exchanges.
- **Ways out** (`probes/ways_out.txt`, macOS, a throwaway prototype): `q` and a crash of the app come back from `main()` with 0 and 1. A SIGINT from outside (`kill -INT`, the stop button of an editor; Ctrl+C in the TUI is only a key) comes back with 0 on 3.13.
  On 3.10 it leaves `main()` as `KeyboardInterrupt` with the thread at work: a traceback, status -2, and the old way through Python's end. So exceptions have to be covered as well.
- **A living thread after an interrupted `join()`** (`probes/interrupted_join.txt`, a real SIGINT): on 3.10, 3.11 and 3.12 `is_alive()` says False from then on although the thread works, and the next `join()` returns at once. `threading.enumerate()` still has it, on 3.13 too. With SIGINT ignored the `join()` goes on to its end and all of them are right.
- `cantus/` registers nothing with `atexit`.

## Decisions

1. **Where.** A new private function `cantus.cli._command()` calls `main()` and then ends the process. `[project.scripts]` and `cantus/__main__.py` use it. `main()`, `run_tui()` and the client do not know of it.
   - A script that an older version installed calls `main()` and keeps today's behaviour until cantus is installed again, which each upgrade does; an editable checkout needs `uv sync`. The name `_command` then has to stay, because installed scripts import it.
   - A program that runs `cantus` with `runpy` as `__main__` gets the command, and with it the hard end.
   - Not taken: a flag or a global that `main()` reads. A caller could meet it by accident.
2. **Only for `tui`,** that is when the first argument is `tui`. A registry module of `cantus serve` can use `IntrospectionClient` itself; that process ends as before.
3. **The wait: 0.1 s for all threads together,** within the committee's 50 to 200 ms. What was left of exchanges up to 8192 bits ended within it in 359 of 360 exits; only the costliest one never does, and 0.2 s would not hold that either. A longer wait would also leave the test less room to meet OpenSSL at work. It is spent only when a thread is alive, and ends with it.
4. **Which threads:** those named `cantus-tui-tls` in `threading.enumerate()`, before the wait and after it; never `is_alive()`, which can be wrong after an interrupt ("Measured"). In the microseconds in which a thread has left that list but not yet the system, the program ends as before.
5. **The hard end:** flush `sys.stdout` and `sys.stderr`, then `os._exit(status)`. A stream that is `None` or closed is passed over. If the rest cannot be written, for example into a pipe that nobody reads any more, the status is 120, as Python itself does it.
   - What is skipped: `atexit` functions of other packages or of a `sitecustomize`, for example of a coverage tool, and temporary files that are removed at the end.
   - On Windows `os._exit` avoids Python's end; the system still lets the libraries end, after it has stopped the other threads. Read, not tried.
6. **Exceptions that leave `main()`** take the same way: if a thread is alive after the wait, the exception is printed with `sys.excepthook`, then the hard end with status 1. `KeyboardInterrupt` ends the process by the signal itself, as Python does (status -2, in a shell 130); on Windows with Python's own status for it. `SystemExit` of a wrong option: no TLS thread exists yet, nothing changes.
7. **SIGINT is ignored during the wait,** for 0.1 s at most, and stays so up to the hard end; if the threads end in time, the handler of before is put back and the program ends as before. So Ctrl+C changes neither the status nor the output, no `join` is interrupted, and no `KeyboardInterrupt` is caught and dropped.
   Decision 6 is a handler that ends with `raise`, which ADR-0002 allows: the exception goes on unless a thread is still at work, and then the process ends with the status that the exception stands for.
8. **No lasting change under `.github/`.** The rows on processes, but for 11b, go into `tests/tui/test_leaving.py`, which the job "leaving the TUI" already runs on three systems with 3.10 and 3.13. Stage 8 on Linux and Windows needs the installed wheel (ADR-0018): a temporary workflow on this branch, removed before the pull request opens.
9. **C1** in `review/security-T-0069.md` gets a dated addition: it happened, and what this ticket does. The record of that day stays.

## Rows

"The command" is started in two ways, as `python -m cantus` and through the object that `pyproject.toml` names (read as text, so that 3.10 can). "Held": a call of `Threads.run` that lasts until the test lets it go; no OpenSSL, no speed. All in `tests/tui/test_leaving.py`, in processes of their own, unless a row says otherwise; none is replaced by a skip in the job on three systems.

| # | Kind | Test intent | AC | Boundary conditions, control |
|---|---|---|---|---|
| 1 | R | The real program in a real console, `q` while the costly exchange is computed: status 0, terminal as before, nothing printed, `atexit` did not run | A1, A4 | The test's program notes in front of `os._exit` how many threads are alive. **Counts:** that note says 1. **Again:** `atexit` ran and no thread was left. **Fails at once:** `atexit` ran with a thread alive, which is what `2580608` does. Never met in ten runs: a skip, and a failure in the job that is there for it, as today |
| 2 | R | The same with a crash of the app: status 1, one whole traceback | A1, A4 | as row 1; on Windows the text is not seen, as today |
| 3 | R | The command with a held thread: `atexit` does not run, the status arrives, and text still in the buffers arrives whole | A1 | status 0 and 1; stdout and stderr are pipes, the text is longer than a buffer and has no newline at its end; both ways to start. Only the `atexit` part is red today; mutations for the rest: no flush; the status is always 0 |
| 4 | R | `KeyboardInterrupt` and another exception leave `main()` with a held thread: one traceback, the status Python gives, `atexit` does not run | A1 | raised in place of the app. POSIX: -2; Windows: Python's status, compared with a plain program in the same run |
| 5 | G | A real SIGINT during the wait: the status of `main()`, nothing printed, `atexit` does not run | A1 | `signal.raise_signal` when the first `join` begins, the thread held throughout; 0 and 1. A second case: the thread ends within the wait, `atexit` runs and the handler is the one of before. Mutations: SIGINT is not ignored; it is not put back; the interrupt is caught and `is_alive()` asked, which 3.10 to 3.12 have to catch |
| 6 | G | A held thread that ends within the wait: `atexit` runs, no `os._exit` | A2 | the first `join` lets the call go, so no clock decides. Mutation: no wait |
| 7 | G | No thread: `atexit` runs and nothing is waited for | A2 | also when a thread was there and has ended; `join` and `time.sleep` are counted. Mutation: a fixed sleep |
| 8 | G | The wait that is shipped is 0.1 s, for all threads together | A1 | read from the timeouts given to `join`, not from a clock; two held threads, which the command cannot have today; the second gets no more than what is left, with the clock replaced. Mutations: 0, 30, the wait for each thread |
| 9 | G | A stream that is closed or `None`: the status arrives, no traceback. A pipe that nobody reads any more: 120, as without a thread | A1 | the same run without a thread is the control. Mutations: the errors of `flush` are let through; they are ignored |
| 10 | G | `main([...])`, `main()` with the command line in `sys.argv`, `run_tui()` and a request of `IntrospectionClient` that was given up: the next line of the program runs, its `atexit` runs, it ends with its own status | A3 | held for ever, so that a thread that is no daemon shows as a program that does not end (that mutation of T-0069 is no longer caught by row 1). Mutations: `daemon=False`; the end is put into `_cmd_tui`, into `_run_to_the_end`, and into `main()` for `argv is None` only |
| 11 | G | Other ways end as before: `--help` 0, a wrong option 2, the missing extra 1 | A2, A3 | `atexit` runs each time. Mutation: the status is dropped |
| 11b | G | `cantus serve`, whose registry module has started a held thread, runs `atexit` and ends with its own status | A3 | `tests/cli/test_exit_codes.py`, in the usual CI with both extras, on Linux with 3.10 to 3.12. The module notes that it was loaded and that the thread had started; without the notes the row fails. Mutation: the first argument is not looked at |
| 12 | R | `tests/docs/test_tui_page.py`: both pages have the sentence for Python programs | A5 | en, zh-tw |
| 13 | P | CHANGELOG, guide, pages, docstrings, records | A5 | the list under "Texts" |

## Texts

- **CHANGELOG,** Unreleased, 修正: 離開 `cantus tui` 時（按 `q`、程式當掉或收到 SIGINT），如果 TLS 計算還沒做完，指令最多再等 0.1 秒就直接結束，不再經過 Python 的收尾。以前在 Linux 上偶爾會在最後當機（SIGSEGV），原因沒有找到。這種情形下，其他套件用 `atexit` 註冊的函式不會執行。自己呼叫 `run_tui()`、`main()` 或 `IntrospectionClient` 的程式沒有改變，仍有這個風險。
- **Both TUI pages.** En: "A Python program that calls `run_tui()`, or uses `IntrospectionClient` over `https://`, can in rare cases crash at its very end if TLS work is still going on. From version 0.7.3 the `cantus tui` command leaves without that last part." zh-TW: 「自己寫的 Python 程式如果呼叫 `run_tui()`，或用 `IntrospectionClient` 連 `https://`，結束時 TLS 計算還沒做完，極少數情況下會在最後當機。從 0.7.3 起，`cantus tui` 指令會略過最後這一段。」
- **Guide for 0.7.2,** N5: "it does not keep Python from ending" stays true; one sentence on the risk and on 0.7.3 after it.
- **Docstrings:** `cantus/cli.py` (module, `main`), `cantus/tui/__init__.py` ("the CLI subcommand does the same", `run_tui`), `IntrospectionClient`, the comment on the daemon in `_tls.py`, `tests/cli/test_cli_help.py`.
- **Records:** C1, the accepted cost in the ticket T-0069, and the list of contract items in this ticket (`ticket-rules.md`, section 2).

## Stage 8

The wheel of the branch in a new environment outside the checkout; its own `cantus` script and `python -m cantus tui`, in a real terminal or console; commit, `cantus.__file__`, Python and system are noted. A new runner, not `crash.py`, which runs the checkout and counts by `atexit`.
A `sitecustomize` in that environment leaves a mark that it was loaded, notes when the costly call begins, notes `atexit`, and notes the living threads in front of `os._exit`; for the crash it replaces one action of the app. The rest is the installed program.

| Run | Expected | Control: the wheel of `2580608` |
|---|---|---|
| `q` and a crash of the app during the costly exchange; Linux, macOS, Windows; 3.10 and 3.13; five each | status 0 and 1, terminal as before, `atexit` did not run | the same status, `atexit` ran |
| SIGINT from outside, 3.10, Linux and macOS | one traceback, status -2, `atexit` did not run | the same status, `atexit` ran |
| `q` with a usual `https` server and with `http` | status 0, `atexit` ran | the same |
| 300 exits with OpenSSL at work, Linux x86_64, 3.13 | none crashes | none of 300 did either: it shows no harm, it does not show the repair |
| The screen of a real Windows console, once: `q`, and a crash of the app | nothing after the TUI; one whole traceback | the same |

The console's text buffer is read from inside that console after the program has ended, on the Windows runner. If that does not work, the record says "not verified". The CI logs are saved in `stage8/`.

## Size

Product about 40 lines in `cli.py` and `__main__.py`, one word in `pyproject.toml`; tests about 250; texts about 10 places.

## Not covered

- The cause. Programs that use the Python API: documented, as decided, and no longer watched by CI (accepted by the committee).
- A crash before `main()` returns would not be avoided. In the one that was seen `atexit` had run, so it came after that.
- SIGTERM, SIGHUP or a closed terminal window end the process without Python's end, as before.
- An interrupt in the microseconds between the return of `main()` and the moment at which SIGINT is ignored; `SystemExit` while the app runs, which nothing in cantus raises.

## Changes since the plan was settled

- **Decision 7:** SIGINT is ignored during the wait of at most 0.1 s, and no longer up to the hard end. For what follows Ctrl+C has the system's own effect, because output that nobody reads could otherwise hold the command for ever (stage 6 and 7).
- **Decision 5:** before the hard end the command waits, 5 s at most, for threads that are no daemons; Textual saves a screenshot in one, and Python would wait for it without a limit. The limit was asked for by the coordinating session. Any failure of a stream gives 120.
- **Decision 2:** `cantus -- tui` counts as `tui`; Python 3.12 and later take it.
- **Row 5:** the signal comes from a timer during the `join`, not when it begins: only so is the `join` interrupted. A third case is a crash. **Row 8:** the clock starts at 0.
- **New rows, all R:** 14, a file that a thread is saving is finished, and a thread that never started is not waited for; 15, Ctrl+C ends the command while its last output is stuck (POSIX); 16, `cantus -- tui`; 17, streams that are no usual ones. Further cases of row 5: the handler comes back when the wait fails, and the command in a thread that is not the main one, both asked for by the coordinating session.
- **The sentence on both pages** is another one: it names the version, the condition and the `https://` proxy, and stands in a paragraph of its own.
- Row 3 is one test with four cases, row 9 one with four and one with two.
- **A second crash,** after the plan was settled: Python 3.12.16, after a crash of the app (the ticket has the run). "Measured" speaks of the first one only. Both ways out were in the plan already, rows 1 and 2; nothing in the design changes.
