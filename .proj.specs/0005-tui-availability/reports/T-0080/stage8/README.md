# T-0080, stage 8

**Surface:** the installed `cantus` script and `python -m cantus`, in a pseudo-terminal (Linux, macOS) or a real console (Windows). `installed.py` drives them; its head says how. Each file names the commit, the wheel, `cantus.__file__`, Python, OpenSSL and the system.
The build is `b127964`; after it a few words of one docstring in `cantus/cli.py` changed, and no dependency. The control is `2580608`, version 0.7.2 with its close-out.

| Run | Files | Result |
|---|---|---|
| `q` and a crash during the costly exchange, 5 each; SIGINT from outside, 5 (not on Windows); `q` with a usual `https` server and with `http`, 2 each | `ci-after-*`, `macos-m1-*-after` | 142 of 142 as expected. With OpenSSL at work: `os._exit` or the signal, never `atexit`. With the usual server and `http`: `atexit`, no thread left |
| the same with the control | `ci-before-*`, `macos-m1-*-before` | 142 of 142 as expected: with OpenSSL at work each one went into Python's clean-up with the thread alive |
| 300 exits with OpenSSL at work, Linux x86_64, Python 3.13.18, OpenSSL 3.5.5 | `ci-many-*` | 300 with status 0 and nothing printed. The old code did not crash in 300 either (`../probes/crash.txt`): this shows no harm, not the repair |
| the text on the screen of a real Windows console after the end | `ci-*-windows-*` ("tracebacks") | nothing after `q`, one whole traceback after a crash. Read from the console's buffer |

SIGINT on Python 3.10 ends with status -2 and one traceback, on 3.13 with 0, both as before.

**Runs that do not count:** run 52441522024 (`13741ba`), before the fixes of stage 6 and 7; its Windows jobs failed while they built the wheel. In run 52444668539 the Windows jobs failed again while they installed it; run 52444979721 repeated them. A first local run had an environment with a very long path, for which the installer starts the script through `sh`; `installed.py` warns of it.

**Not verified:** Ctrl+C with stuck output on Windows; other terminals; Python 3.11, 3.12, 3.14 and 3.15 in a real terminal (the usual CI runs the tests on 3.11 and 3.12).
