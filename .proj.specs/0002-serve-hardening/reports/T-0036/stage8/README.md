# T-0036 stage 8 evidence

Ticket build: the wheel built from commit `27c73ce`, the last commit that changes `cantus/`
(`git archive` of the commit, `uv build --wheel`; the sha256 is in `run.txt`), outside the
checkout. Python 3.13.11 (uv-managed), zsh 5.9, tmux 3.6b, macOS. Run on 2026-12-22.
`s8_t0036.zsh` is the script; `run.txt` is its output from the last run, with the work directory
written as `<work>/` and the session's scratch directory as `<scratch>/`. Earlier runs on
`8109f07` and `ef4bb69` (2026-12-16) gave the same answers.

Surfaces:

| Part | Surface | What it shows |
|---|---|---|
| A | the installed `cantus` console script and interpreter in zsh, in a fresh `uv venv` (no `pip`: `which pip` finds none, `python -m pip` fails) with no extras | `cantus serve --registry-import x:y` prints H3 and exits 1, no traceback; `cantus tui` prints H4 and exits 1; `cantus --help` exits 0; `python -c "import cantus.serve"` raises H2's `ImportError`. The uv command, cut from the printed line and run as printed, installs the extra; then `import cantus.serve` succeeds, and the version and `cantus.__file__` (plus an import of `cantus._install_hint`, which no released version has) show the ticket build is still the one installed |
| B | a real terminal: `cantus tui` in a tmux 3.6b pane, in a fresh `uv venv` with only the `tui` extra (`pydantic_settings` absent) | the dashboard renders ("cantus tui — polling every 2s", the five tabs, Sessions and Queue panes) against a free port with no server; the pane was stopped by its tmux session after 4 s |
| C | the installed console script in zsh, in a `python -m venv` (has `pip`), no extras | `cantus serve` prints H3; the pip command cut from the printed line installs the extra; `import cantus.serve` succeeds on the ticket build |

The `exit=` printed after an install line is the exit status of `tail` in the script's pipeline,
not of the installer; the import that follows each install is the evidence that it worked.

Not verified: Windows (`cmd.exe`, PowerShell) and Linux; bash (zsh only); a uv-managed project
(`uv add`); the hint text at the real terminal width of a student's machine (the help formatter is
covered at 40 and 200 columns in-process).
