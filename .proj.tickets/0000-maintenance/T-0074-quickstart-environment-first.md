---
id: T-0074
title: Make every quickstart work when typed from an empty folder
epic: 0000-maintenance
status: done
blocked_by: []
lightweight_reason: Seven documentation pages, one documentation test and records only. No change to cantus/ runtime behaviour or public API, to a workflow, to a dependency or to a guard script.
---

## Context

Since T-0073 the home page and the navigation lead a new reader first to the model API quickstart. In an
empty folder its first install stops with `No virtual environment found`, status 2. Only the desktop
quickstart says to run `uv venv` first. That one stops later: it starts
`cantus serve --registry-import mytools.app:registry`, and no step makes `mytools/app.py`.

## Deliverable

1. `quickstart-providers.md` and `quickstart-agent.md`, in both languages, say how to make and activate the
   environment before the first install, in the words of the desktop quickstart, and name `uv` as a
   requirement.
2. The model API page installs cantus before its first Python block, which imports it.
3. The desktop quickstart, in its three copies, shows `mytools/app.py` before the command that imports it.
4. A test in `tests/docs/` that keeps this order in every quickstart.

## Acceptance criteria

1. No shell block of a quickstart shows `uv pip install` before `uv venv` and the activation lines for macOS/Linux and Windows.
2. No quickstart that installs with `uv` imports cantus in a Python block before the first install.
3. The module that `cantus serve --registry-import` names is on the page, before the command.
4. No page recommends a Python version that the desktop quickstart does not already recommend.
5. `tests/docs`, `npm run docs:build`, ruff, the dev-path guard and `verify-project.py` pass, and
   `docs/api/` equals its generator's output.
6. Stage 8: the corrected pages typed from an empty folder on macOS, against 0.7.1 from PyPI.

## 給使用者（zh-TW）

- **問題：** 新讀者最先看到的「模型 API」頁和「組 Agent」頁，沒有先教人建立虛擬環境，第一個安裝指令就會失敗。
- **修正：** 兩頁（英文與繁中）都補上和桌面版相同的說明：先 `uv venv`、再啟用，最後才安裝。模型 API 頁另外把
  安裝 cantus 移到第一段 Python 之前，不然那一段也跑不動。
- **桌面版：** `cantus serve` 那一節補上要自己建立的 `mytools/app.py`，不然伺服器會因為找不到 `mytools` 而停下來。
- **沒有動：** 建議的 Python 版本（T-0072 處理）、README 和 TUI 頁。

做完之後，在空資料夾裡從頭照著打，就能一路打到需要真正 API key、本機模型或 `cloudflared` 的地方（在 macOS 上實測；`cantus tui` 和 Windows 沒有試）。

## Comments

- Stages 1 and 4: the task from the coordinating session (2026-12-27); one ticket.
- Test plan and coverage: `.proj.specs/0000-maintenance/reports/T-0074/test-plan.md`. Stage 6:
  `.proj.specs/0000-maintenance/reports/T-0074/stage6.md`.
- Stage 8 (2026-12-27): macOS arm64, `uv` 0.11.21, Python 3.13.7, a clean zsh with an empty home folder,
  `cantus-agent` 0.7.1 from PyPI. `uv`'s download cache was shared. Each Python block was run as part of a
  file that holds the blocks up to it.

  | Page | Before | After |
  |---|---|---|
  | model APIs | all 8 `uv pip install` commands: status 2; every `python` run: command not found | all 9 installs: status 0; the first block prints `42`; each hosted provider's block then stops at its own missing key, Ollama and omlx at the missing server |
  | agent | `uv pip install cantus-agent`: status 2; every `python` run: command not found | steps 1 to 6 print exactly the page's expected output; the last section stops at the missing key (with a key it also needs the `openai` extra, as the page says) |
  | desktop, all three copies | works up to the provider's answer to the placeholder key (`401`); `cantus serve` stops with `No module named 'mytools'` | the server starts; `/health` answers 200 with the token and 401 without; `POST /tools/add` with 17 and 25 answers `{"result":42}` |

- The page does not show a request to the server, so the `/health` and Tool calls were typed with `curl`, on
  loopback, without a tunnel. The coordinating session added the desktop step to this ticket after the PR was opened.
- What the import depends on, started with the page's options: from the project folder, `cantus serve` needs
  `PYTHONPATH=.`, as the page says; without it, or from another folder, it stops with
  `No module named 'mytools'`. `python -m cantus serve` from the project folder works without `PYTHONPATH`,
  because `python -m` puts the current folder on the import path. The page keeps the `cantus` command.
- Checks (2026-12-27): `tests/docs` 699 passed; ruff, the dev-path guard, `verify-project.py` and
  `npm run docs:build` pass; `docs/api/` equals its generator's output. The full suite is left to CI.
- Not tried: Windows, Linux, a real API key, `ollama pull` and a running Ollama or omlx server, the MLX model
  (installed, weights not downloaded), `cloudflared`, `cantus tui` on the desktop page.
- Found and left, each outside this ticket:
  - On a Mac whose only Python is Apple's 3.9, `uv venv` takes 3.9 and the install then ends with "No
    solution found", status 1. This holds for every quickstart, the desktop one included. For T-0072.
  - The install blocks of `README.md` and `README.zhTW.md` use `pip`. In the clean shell there is no `pip`,
    and an environment that `uv venv` made has none either.
    A reader who follows only the README on a Mac without `pip` on the PATH cannot install.
  - The Google Chat page, both languages, starts `cantus serve --registry-import mytools.app:registry`
    without `PYTHONPATH=.` and without sending the reader to the quickstart first; read, not typed.
  - The TUI page has no such fault as a start page: it says `pip install`, and names `uv pip install` for an
    environment that `uv venv` made. It does not say how to make one.
