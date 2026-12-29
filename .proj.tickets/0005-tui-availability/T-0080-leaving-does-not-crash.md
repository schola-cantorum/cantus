---
id: T-0080
title: Leaving `cantus tui` does not crash while TLS work goes on in a thread
epic: 0005-tui-availability
status: review
blocked_by: [T-0069]
---

## Context

Since T-0069, OpenSSL works for `cantus tui` in a daemon thread. When the program ends while such a call goes on, the thread runs beside the end of Python and of OpenSSL. C1 of `review/security-T-0069.md` accepted that as LOW after 195 clean exits.

It happened on 2026-12-27: run 52138128833 on `main`, job "leaving the TUI on ubuntu-latest, Python 3.13": status -11 (SIGSEGV) after `q`, 2.7 s, the terminal restored, the thread alive at `atexit`, the file of `faulthandler` empty.
In the last 40 runs that is 1 of 95 exits on Linux with 3.13, and none on Linux with 3.10, macOS or Windows. 0.7.2 has it.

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

按 `q` 離開 `cantus tui` 時，如果加密計算還沒做完，程式偶爾會在最後一刻當掉（Linux、Python 3.13，95 次中 1 次）。畫面已經恢復，也沒有資料遺失，但會看到當掉的訊息。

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
