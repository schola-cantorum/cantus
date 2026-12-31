---
id: T-0080
title: Leaving `cantus tui` does not crash while TLS work goes on in a thread
epic: 0005-tui-availability
status: done
blocked_by: [T-0069]
---

## Context

Since T-0069, OpenSSL works for `cantus tui` in a daemon thread. When the program ends while such a call goes on, the thread runs beside the end of Python and of OpenSSL. C1 of `review/security-T-0069.md` accepted that as LOW after 195 clean exits.

It happened on 2026-12-27: run 52138128833 on `main`, job "leaving the TUI on ubuntu-latest, Python 3.13", x86_64, Python 3.13.18, OpenSSL 3.5.5: status -11 (SIGSEGV) after `q`, 2.7 s, the terminal restored, the thread alive at `atexit`, the file of `faulthandler` empty.
In the last 40 runs that is 1 of 95 exits on Linux with 3.13, and none on Linux with 3.10, macOS or Windows. 0.7.2 has it.

A second one on 2026-12-29: run 52440877424 of T-0072, job "pytest on Python 3.12", Linux x86_64, Python 3.12.16, the same OpenSSL 3.5.5: status -11 in place of 1 after a crash of the app, 1.39 s, otherwise the same. So it is bound neither to 3.13 nor to `q`.

No spec and no stage 3, decided 5 to 0 on 2026-12-29 by the committee that the user set up on 2026-12-28; stages 5 to 9 are kept. The ticket belongs into 0.7.3.

## Deliverable

`cantus tui` waits a short, measured time for its TLS threads once the terminal is restored. If one is still alive, it flushes its output and leaves with `os._exit` and the same status, past the whole end of Python (committee, D1, 3 to 2; the minority: threads that are no daemons).

A program that calls `main()`, `run_tui()` or `IntrospectionClient` itself is never ended that way. The risk that it keeps is documented.

## Acceptance criteria

- **A1.** When a TLS thread is still alive after the wait, `cantus tui` and `python -m cantus tui` end without the end of Python: no `atexit` function runs. The status is the one it would have been, 0 after `q` and 1 after a crash of the app; the terminal is as before; everything printed has arrived.
- **A2.** When no TLS thread is alive, or the last one ends within the wait, the program ends as before, `atexit` functions included, and without a thread nothing is waited for.
- **A3.** `main()`, `run_tui()` and `IntrospectionClient` return or raise as before, also with a TLS thread at work. Other commands of `cantus` end as before.
- **A4.** A1 holds on Linux, macOS and Windows, with Python 3.10 and 3.13, in a real terminal or console.
- **A5.** CHANGELOG, guide, both TUI pages, docstrings, and C1 with the other texts about daemon threads say what is true after this change, the remaining risk of Python programs included. The records say that the end is avoided, not that the cause was found, unless a backtrace shows it.

## 給使用者（zh-TW）

按 `q` 離開 `cantus tui` 時，如果加密計算還沒做完，程式在極少數情況下會在最後一刻當掉。在 Linux 上看過兩次：一次在按 `q` 之後（Python 3.13），一次在程式自己出錯之後（Python 3.12）。畫面已經恢復，也沒有資料遺失，但會看到當掉的訊息。

做完後，指令會先等一下；還沒算完就直接結束，不再經過會當掉的那一段。結束的狀態碼不變。

仍有的限制：自己寫 Python 程式呼叫 `run_tui()` 或 `IntrospectionClient` 的人，不會有這個保護，文件會說明。

## Comments

- 2026-12-29, **the crash was looked for and did not come back:** 300 valid exits on Linux x86_64 with Python 3.13.18 and OpenSSL 3.5.5, the limit that the committee set (`reports/T-0080/probes/crash.txt`). No backtrace, so the cause is not known.
- 2026-12-29, the second draft of the test plan and the answers to the challenger wait for the committee: `reports/T-0080/test-plan.md`, `challenger.md`. One question in it is for the user: whether the new target of the `cantus` script in `pyproject.toml` counts as a public interface.
- 2026-12-29, **the committee settled the test plan** at `5fbd526` with four changes, now in the plan. It takes effect when the user has answered whether the new target of the `cantus` script is a public interface; until then no test and no product code.
- 2026-12-29, one of the four rested on a reading of the standard library; run, it holds, and for more versions: after an interrupted `join()`, `is_alive()` is wrong on Python 3.10, 3.11 and 3.12 (`probes/interrupted_join.txt`).
- 2026-12-29, **the user:** the new target of the `cantus` script is no change of a public interface (question and answer in `test-plan.md`). The plan takes effect. The coordinating session accepts that SIGINT is ignored during the wait, and asks that its handler is put back also when the wait fails, and touched in the main thread only.
- **Contract items** (ticket-rules, section 2), against 0.7.2; in the CHANGELOG unless noted:
  - `cantus tui` and `python -m cantus tui`: when TLS is still worked on at the end, the command waits 0.1 s at most and then ends without Python's clean-up; threads that are no daemons get 5 s more. `atexit` functions of other packages do not run then. The status stays.
  - Ctrl+C is ignored for that 0.1 s; after it, it ends the process at once (not in the CHANGELOG).
  - The console script's target is `cantus.cli:_command`. A program that runs it, or `cantus` with `runpy`, in its own process can be ended. The user: no change of a public interface.
  - Unchanged: `main()`, `run_tui()`, `IntrospectionClient`; the risk that they keep is written down for the first time.
- **Stage 5 coverage report**

  | Seam | Tests | Measured coverage | Acceptance criterion | Uncovered, and why |
  |---|---|---|---|---|
  | `cantus tui` in a console, rows 1 and 2 | `tests/tui/test_leaving.py`, in CI on three systems with 3.10 and 3.13 | red on `7246102`; one mutation caught | A1, A4 | - |
  | `cantus.cli._command` and what it calls, rows 3 to 9, 14 to 17 | `test_leaving.py` (24 more), on the same systems | every line and branch but those below; 32 mutations caught, one of them only on Python before 3.13 | A1, A2, A4 | the last lines for a `KeyboardInterrupt` and one `return`: the process ends before coverage is written; row 4 and a mutation show the first |
  | `main()`, `run_tui()`, `IntrospectionClient`, row 10 | `test_leaving.py` | 4 mutations caught | A3 | - |
  | `cantus serve`, row 11b | `tests/cli/test_exit_codes.py` | one mutation caught | A3 | - |
  | both pages, row 12 | `tests/docs/test_tui_page.py` | red before the pages | A5 | the prose, row 13, is judged in the reviews |

  38 mutations and three controls on one computer: `reports/T-0080/mutations.txt`. Red: `red-green.txt`.
- Stage 6: `reports/T-0080/stage6.md`, with three reviews of the fixes. Stage 7: `review/security-T-0080.md`, nothing of medium severity or above; two LOW, both repaired. No finding is open.
- **Stage 8** (`reports/T-0080/stage8/README.md`): the installed wheel of `b127964` on Linux, macOS and Windows, 3.10 and 3.13: with OpenSSL at work the new build never went into Python's clean-up, the old one each time. 300 exits on Linux with 3.13: none crashed.
- **Costs and risks that are accepted,** to be named when the merge is asked for:
  - `cantus tui` ends up to 0.1 s later, only when TLS is still worked on. That needs a server or proxy with a very costly exchange (8192 bits or more in the measurements); with usual servers it was never seen. If a screenshot is being saved then, up to 5 s more.
  - In that case `atexit` functions of other packages do not run, for example those of a coverage tool. A hostile server can bring that about; nothing of cantus depends on it.
  - The cause was not found. A crash before `main()` returns would not be avoided.
  - Python programs that call `main()`, `run_tui()` or the client keep the risk. It was seen twice in CI on Linux, with Python 3.12 and 3.13, once in 95 exits of the job that looks for it, and not in 300 more. CI does not look for it any more (committee, 5 to 0).
  - An installed `cantus` script imports the private name `cantus.cli._command`; the name has to stay.
- Pull request 140. Open for others: `cross-platform-install.yml` does not run when only `cantus/__main__.py` changes (T-0072 owns the workflows).
