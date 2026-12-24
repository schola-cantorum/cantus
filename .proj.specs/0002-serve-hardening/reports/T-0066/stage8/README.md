# T-0066, stage 8

Run on 2026-12-24, macOS 27.2.1 arm64, Python 3.13.11. Surface: the real `cantus serve` command in a terminal-less process, stdout and stderr read from a file. Four fresh venvs outside every checkout
(`builds.txt`: commit, sha256, versions, `cantus.__file__`): the wheel of `ccd0398` and the released `cantus-agent==0.7.1` from PyPI, each with websockets 14.2 and 17.4. The wheel still reports 0.7.1, so the
sha256 of the installed `_realtime.py` tells the builds apart. The commits after `ccd0398` change nothing under `cantus/`.

(T-0067 added two modes to both scripts, and optional mode names as arguments to `stage8_drive.py`. This record belongs to the scripts as of `9e476b2`.)

`stage8_drive.py <venv> <output>` starts eight servers at once, one per fake gateway, each on a free port, and stops them by their process with Ctrl-C (SIGINT). `stage8_bot.py` is the registry they load.
**Changed for the run:** the address of the Discord client, to a gateway on loopback (any other host fails), and in `ten-refusals` and `1100-sessions` the waits are skipped. Everything else is the installed code, with real waits.

| Gateway | Ticket build, 14.2 and 17.4 the same | 0.7.1, 14.2 and 17.4 the same (control) |
|---|---|---|
| `4004`, `4014` | one login, one `Discord bot stopped` line with the remedy, `connect()` returns | five logins in 15 s and going on, one `unexpected error` line each |
| ten refusals | stops at the tenth, says to wait and to look for another program | stops at the tenth, "10 consecutive IDENTIFY rejections" |
| four refusals, then READY; real waits | logins at 0, 1, 3, 7 and 15 s, then online | the same |
| op 9 `false` after READY | a new IDENTIFY each time, one WARNING each | every other login a RESUME; `IDENTIFY rejected (n/10)` |
| op 9 `true` | one WARNING per login | five logins and **no line at all** |
| 1100 short sessions | goes on, 1101 logins | **`OverflowError` at the 1025th, no line at all** |
| healthy | no line | no line |

In all 32 runs: `/health` and `/introspection` answer 200 with the same kind of body whatever the bot does, exit status 0 after Ctrl-C, nothing but uvicorn's own lines at shutdown, and the token of the run is not in the output.

Not covered: the real Discord (OQ-001), Linux, Windows, waits longer than 8 s, an interactive terminal.
