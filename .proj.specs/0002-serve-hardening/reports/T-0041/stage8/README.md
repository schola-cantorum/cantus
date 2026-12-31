# T-0041 stage 8 evidence (AC-16, D41)

Surface: `cantus tui` as an installed program in a real terminal, tmux 3.6b on a private socket per
scenario (detached, 400×60, `set-clipboard on`, no user configuration), against servers on free
loopback ports. macOS, Python 3.13.11, Textual 8.2.8. `run.py` builds the wheel from `git archive`
of the commit, installs it and `cantus-agent` 0.7.0 from PyPI in new environments outside the
checkout, and runs the scenarios; `run.txt` is its output (commit, wheel hash, `cantus.__file__`,
the checks, the captured screens). Run on 2026-12-22: 64 checks, 0 failed.

"The clipboard" is tmux's paste buffers (the plan's reading of AC-16). A second detector does not
depend on tmux's behaviour: the raw bytes the program wrote (`pipe-pane`) are searched for OSC 52.

| Scenario | Shows |
|---|---|
| Control | `printf` of an OSC 52 sequence, ended by BEL and by ST, creates a paste buffer: the detector works |
| Baseline, 0.7.0, stub server | the clipboard does change: OSC 52 is in the bytes written and the paste buffers hold `hi`; the TUI is still running, so this is not a crash |
| Ticket build, stub server (server-generated fields) | every pane shows the crafted strings escaped, over three or more polls; no OSC 52 in the bytes, no paste buffer; then malformed data, refusals with crafted reasons, and recovery, with the same three checks after each |
| Ticket build, real `cantus serve`, auth `none` and `bearer` | two Tools with crafted names and descriptions, each called with a crafted JSON key, so Sessions and the Inspector show recorded runs; under `bearer` the crafted paths appear in Permissions. The token is not in the evidence |

**What this stage found.** The first run (`84c1d13`) failed 23 checks: every table cell was cut to
the width of its column's header, for ordinary values too, because Textual cannot measure a
`Content` cell. The in-process tests read the cells, not the drawn lines, and passed. Fixed in
`60bfb05` (rich `Text`), with a test that reads the drawn lines.

Not verified: other terminals (iTerm2, Terminal.app, Windows Terminal, Linux consoles), a desktop
clipboard, bidirectional and wide-character drawing, Windows and Linux.
