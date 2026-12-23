---
id: T-0048
title: Install commands with extras in the documentation work in zsh
epic: 0000-maintenance
status: done
blocked_by: [T-0042]
lightweight_reason: Changes documentation pages and adds documentation tests. No file under cantus/ changes, so neither runtime behaviour nor public API does; no workflow, dependency or guard-script change, so stage 7 does not run.
---

## Context

zsh, the default shell on macOS, reads `[serve]` in `pip install cantus-agent[serve]` as a file pattern and
stops with "no matches found". T-0036 put double quotes in the hints the program prints; pages under
`docs/` still show the bare form. With a version (`cantus-agent[serve]>=0.7.0`) bash is wrong too: `>`
redirects the output to a file named `=0.7.0` and the version is dropped without a message.

The requirement is the user's decision of 2026-12-12, recorded as D30 in
`.proj.specs/0002-serve-hardening/reports/T-0036/test-plan.md`: "extend `test_install_pin` to require the
double quotes and fix the pages". Double quotes, because single ones fail in Windows `cmd.exe`. It was not
interviewed again. The channel pages, and commands with a version, were added when this ticket was handed out.

`docs/site/model-providers.md` also says that no `ollama` or `omlx` extra exists. `pyproject.toml` declares
both, as aliases of `openai`.

## Deliverable

A reader can paste every install command with extras from the current documentation into zsh or bash, and a
test fails when a page goes back to the bare form.

| Page | What changes |
|---|---|
| `docs/site/quickstart-desktop.md` and its zh-tw mirror | four shell fences each: `serve`, `tui`, `mlx`, `openai`; the command becomes `uv pip install` (question 1) |
| `docs/quickstart-desktop.md` | two shell fences: `serve`, `tui`; `uv pip install` too, as its `mlx` and `openai` fences already are |
| `docs/site/protocols/adapters.md` and its mirror | eight table cells each |
| `README.md`, `README.zhTW.md` | seven commands each: single quotes become double (question 2) |
| `docs/site/channels/{discord,google-chat,line,telegram}.md` and mirrors | the prerequisite `cantus-agent[serve]>=0.7.0`, a requirement with no command, becomes the full quoted command, in the `uv pip` form on the LINE, Discord and Telegram pages, which follow the desktop quickstart, and in both forms on the Google Chat page, which does not; the version stays |
| `docs/site/model-providers.md` and its mirror | the statement about extras |
| `tests/docs/test_install_pin.py` | the check |

Read and left alone:

- Already in double quotes: `docs/site/tui.md`,
  `docs/site/quickstart-providers.md`, `docs/site/protocols/{memory,serve}.md`, `docs/api/`, and the 0.7.1
  migration guide, whose one bare command (line 1082) quotes a text that no longer appears
  (line 8 names a pin, not a command).
- **Single quotes, open question.** `CONTRIBUTING.md:54, 63`, `CONTRIBUTING.zhTW.md:45, 54` and
  `notebooks/README.md:23` work in zsh and bash and fail in `cmd.exe`, like the README commands did. This
  ticket, as sent for approval, called CONTRIBUTING double-quoted, which was wrong. Changing
  them, and checking them, is the user's call.
- **Extras named in prose, open question.** `model-providers.md` also names `providers`, `ollama` and `omlx`
  outside its table. They are declared today (stage 6 checked); no test compares them, because approved row 4
  is the table only.
- Notebooks: no `!pip` or `%pip` cell installs an extra. The two smoke notebooks show a single-quoted
  command in a text; it works in both shells.
- `llms.txt`: names extras, gives no command with one and no version next to an extra.
- Names of extras without a command (`cantus-agent[serve]` in a table or sentence) are not commands.
- **History, not changed (question 3).** Bare commands: guides `v0.3_to_v0.3.3:14`,
  `v0.3.6_to_v0.4.0:34`, `v0.4.0_to_v0.4.1:76,80,81`, `v0.4.2_to_v0.4.3:65`, `v0.5.0_to_v0.6.0:11`; the
  superseded `docs/protocols/adapters-batch2.md:11-16` and `adapters-batch3.md:84`; `CHANGELOG.md:133, 367,
  411, 678, 716, 911, 938, 965`. Quoted, but with the wrong name `cantus[...]`: guides `v0.3_to_v0.3.2:52`,
  `v0.3_to_v0.3.3:8-11`, `v0.3.3_to_v0.3.4:9`, `v0.3.6_to_v0.4.0:60-61`. `cantus` is another project on
  PyPI, so adding only quotes to `cantus[...]` would make it installable in zsh, which refuses it today:
  only name and quotes together would be a repair.
  A separate ticket for that is the user's call. The site's two `changelog.md` pages print `CHANGELOG.md`.

## Acceptance criteria

1. In zsh and in bash, every distinct command form on a changed page reaches the installer as written, and
   installs into the environment its page sets up.
2. No page under `docs/site/` (both locales), nor `docs/quickstart-desktop.md`, `README.md`,
   `README.zhTW.md`, holds an install command whose extras bracket is outside double quotes (shell fence,
   table cell, inline code or comment), or a `cantus-agent[...]` with a version outside them. The two
   `changelog.md` pages are outside this criterion: they only include `CHANGELOG.md`.
3. The check fails when any of these comes back.
4. The extras `model-providers.md` and its mirror name as existing are declared in `pyproject.toml`, and those
   they name as missing are not. That the aliases are described correctly is judged at stage 6.
5. Version numbers and pins are unchanged.
6. The site builds, `docs/api/` stays in sync, and the changed commands show their quotes in the built pages.

## Stage 8

The commands are read from the changed pages, not retyped, and run in `zsh -f` and `bash --norc`, in two
throwaway environments: a `uv venv` (no `pip`) for the `uv pip` form and a `python -m venv` for the `pip` form.
Each distinct form runs with `--dry-run`. Controls: the old bare form in both shells, and the old
`pip install` form in the `uv venv`. Then the built site is read in a browser.

## 給使用者（zh-TW）

macOS 預設的 zsh 會把 `pip install cantus-agent[serve]` 的方括號當成檔名樣式，直接報「no matches found」。
這張票把目前文件裡帶 extras 的安裝指令都加上雙引號，並擴充既有測試，之後有人寫回沒引號的形式就會失敗。
四個 channel 頁原本只寫 `cantus-agent[serve]>=0.7.0`，改成可以直接貼上的完整指令，版本號不動。
`model-providers.md` 說沒有 `ollama`、`omlx` 這兩個 extra，與 `pyproject.toml` 不符，一併更正。
桌面 quickstart 第一步就用 `uv pip install`，而 uv 建的環境裡沒有 `pip`，所以同一頁的指令改成
`uv pip install`（問題 1）；接在它後面的 LINE、Discord、Telegram 頁也一樣，Google Chat 頁則兩種形式都寫；
README 的單引號改成雙引號，因為 Windows 的 `cmd.exe` 不認單引號（問題 2）。
舊版遷移指南、adapters 舊筆記與 CHANGELOG 屬於歷史紀錄，只列出位置、不改（問題 3）；要不要另開票由你決定。

## Comments

- Stage 1 (2026-12-23): the requirement is the decision named in Context. The stage 1 and stage 5
  challenger gates do not apply to a lightweight ticket (claude-orchestration.md).
- Stage 4 (2026-12-23): one ticket, not split. `harness-challenger` (`claude-opus-5-6`, effort `xhigh`, from
  its own transcript) returned 有條件 with 12 objections; all were checked and led to the text above, except
  O5 (a 0.7.0 install is not upgraded by `>=0.7.0`), which is for the 0.7.1 release because pins stay.
- Stage 5 plan approved (2026-12-23), relayed by the coordinating session. The user's words: 「核准並照建議」,
  in answer to 「要核准 T-0048 的測試計畫，並照建議回答三個問題（quickstart 改用 `uv pip install`、README 改雙引號、
  歷史文件不改）嗎？」. So: question 1, the desktop quickstart commands become `uv pip install`; question 2, the
  README commands get double quotes; question 3, history stays as it is.
- Coverage report (2026-12-23, Python 3.13.11 unless named). Records in `.proj.specs/0000-maintenance/reports/T-0048/`.

  | Seam | Tests | Measured coverage | Acceptance criterion | Uncovered, and why |
  |---|---|---|---|---|
  | page, row 1 (R) | `test_page_writes_extras_in_double_quotes` | red on the 7 planned pages (40 lines), then green; `red-green.txt` | 2 | `CHANGELOG.md` as the site prints it, notebooks, guides |
  | page, row 2 (R) | same test, requirement rule | red on the 8 channel pages, then green | 2 | — |
  | page, row 3 (R) | `test_an_extra_the_page_calls_missing_is_not_declared` | red in both locales on `ollama` and `omlx`, then green; red again with the old statement put back | 4 | skipped on Python 3.10 (`tomllib`); passed on 3.11 and 3.13 |
  | page, row 4 (G) | `test_every_extra_in_the_provider_table_is_declared` | one extra renamed in each locale: both caught | 4 | skipped on 3.10 as row 3; extras named in prose (open question above) |
  | checker, row 5 (G) | three `test_the_quote_check_rejects_…` tests | 9 mutations, all caught | 3 | a continued line and unknown installers outside a fence |
  | checker, row 6 (G) | two `test_the_quote_check_accepts_…` tests | 5 mutations, all caught | 3 | — |
  | page list, row 7 (G) | `test_the_quote_check_covers_every_page_it_was_written_for` | English pages only: caught | 3 | — |
  | page, row 8 (G) | row 1's test | a bare or single-quoted command put back on 5 pages: all caught | 3 | — |
  | page, row 9 (P) | stage 6 | both reviewers: true in both languages; wording points fixed | 1, 4 | — |

  `mutations.txt`: 24 mutations caught, 22 of them counted above and 2 for row 3; control 165 passed.
  `test_install_pin.py` alone: 165 passed on 3.13 and 3.11; 161 passed, 4 skipped on 3.10. Whole suite on
  `af06487`, in four parts at the same time: 3384 passed, 3 skipped, 1 failed. The failure,
  `test_keyboard_interrupt_exits_0`, is the timeout under load that T-0046 recorded; alone it passed twice.
  No package file changed.

- Stage 6 (2026-12-23): two `harness-reviewer` axes and three delta reviews; findings and dispositions in
  `stage6.md`. Stage 7 does not run: no workflow, dependency or guard-script change.

- Stage 8 (2026-12-23), on macOS only.
  - Shells: `stage8/run.py` on the pages of `af06487` (`f5cdb74` changed no command). 19 distinct commands, each in an
    interactive `zsh -f` (5.9) and `bash --norc` (3.2.57): 38 runs, 0 failed; output in `stage8/run.txt`. With
    `--dry-run`, so nothing was installed; the caches were empty, so every answer came from PyPI. Controls: the bare form
    stops zsh with "no matches found"; bash accepts it, but with `>=0.7.0` leaves a file named `=0.7.0`;
    `pip install` in the `uv venv` is "command not found".
  - `[openhands]` is empty on Python 3.13, so that run shows only that the name arrived. PyPI has 0.7.0, so
    the extras are those of 0.7.0. Fish, PowerShell, `cmd.exe` and Linux were not run.
  - Browser: the site built from `4ab01ff`, 14 changed pages read in the built-in browser: every command with
    extras has straight double quotes. The Google Chat line changed later was read in the built HTML.
  - Found on the way: the desktop quickstart never creates an environment, and without one `uv pip install`
    stops with "No virtual environment found" (exit 2). That is older than this ticket and not changed here.
