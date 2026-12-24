# T-0067, stage 8

Run on 2026-12-24, macOS 27.2.1 arm64, Python 3.13.11. Surface: the real `cantus serve` command without a terminal, stdout and stderr read from a file. Four fresh venvs outside every checkout
(`builds.txt`): the wheel of `a1fa2c1` and the released `cantus-agent==0.7.1` from PyPI, each with websockets 14.2 and 17.4. The wheel still reports 0.7.1, so the sha256 of the installed `_realtime.py` tells the builds apart.

Command: `reports/T-0066/stage8/stage8_drive.py <venv> <output> healthy large-event too-large-event`. The four venvs ran at the same time, three servers each, on free ports, stopped by their process with Ctrl-C (SIGINT). No `cantus serve` was running before or after.
**Changed for the run:** only the address of the Discord client, to a gateway on loopback (any other host fails). The waits are real.

| Gateway | Ticket build, 14.2 and 17.4 the same | 0.7.1, 14.2 and 17.4 the same (control) |
|---|---|---|
| `healthy` | one login, no line | the same |
| `large-event`: 2 MiB after READY | one login, the event arrives, no line | the event never arrives; five logins in 15 s and going on, `unexpected error: sent 1009` each |
| `too-large-event`: 16 MiB + 1 KiB after READY and every RESUME | five logins at about 0, 1, 3, 7 and 15 s and going on, the new line each time, no old one | the same logins, the old line each time |

In all 12 runs: `/health` and `/introspection` answer 200, exit status 0 after Ctrl-C, nothing but uvicorn's own lines at shutdown, and the token of the run is not in the output.

Two earlier rounds on `e140c0b` and `2361fb7` gave the same result; after them only texts, comments and tests changed. In the first round two venvs were not installed (a quoting mistake in the shell), which showed at once; they were installed and run again.

Not covered: the real Discord (OQ-001), Linux, Windows, an event over a slow connection, waits longer than 8 s, an interactive terminal.
