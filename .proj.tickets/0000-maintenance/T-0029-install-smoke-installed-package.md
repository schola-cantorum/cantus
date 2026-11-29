---
id: T-0029
title: Make the install smoke test the installed wheel, not the checkout's source tree
epic: 0000-maintenance
status: processing
blocked_by: []
lightweight_reason: Changes scripts/smoke_install.sh and .github/workflows/cross-platform-install.yml only; no change to cantus/ runtime behaviour or public API. A workflow and a script change, so stage 7 runs.
---

## Context

ADR-0013 item 4 makes "the three-OS install smoke is green" a release gate
(`docs/adr/0013-release-gate.md:22`). The smoke does not test what it claims.

- Verified: `scripts/smoke_install.sh:33` and `.github/workflows/cross-platform-install.yml:42` run
  `python -c "from cantus import tool, Agent, load_chat_model"` from the repository root. With `-c`,
  Python puts the current directory first on `sys.path`, so `import cantus` loads `./cantus/` from the
  checkout instead of the package `uv pip install` just put in site-packages. Checked on 2026-11-29 in
  a fresh venv holding the wheel built from `405831a`: from the repository root `cantus.__file__` is
  `<repo>/cantus/__init__.py`; from `/tmp` it is the venv's site-packages
  (`.scratch/T-0029/evidence/import-path.txt`, local).
- Verified: on a developer machine the script's three commands can reach three different Pythons.
  Checked on 2026-11-29 on macOS from the repository root: `uv pip install --system` targets Homebrew's
  Python 3.14, `uv pip list` (used by the bitsandbytes assertion, `smoke_install.sh:44`, `:51`) reads
  the repository's `.venv` (Python 3.13), and `python` is whatever the shell resolves. So locally the
  import check and the bitsandbytes check may not look at the environment that was installed.
- Verified: T-0020 recorded the import problem as SEC-T0020-8, and the user decided on 2026-11-20 that a
  `0000-maintenance` ticket makes the script and the workflow import the installed package before the
  v0.7.0 release (`.proj.tickets/0001-tool-rename-phase-one/T-0020-root-docs-notebooks-and-sweep.md:263-267`).
  The user restated it on 2026-11-27 and 2026-11-28 (retrospective decision 9) and asked for this
  ticket on 2026-11-29.
- Verified: the workflow installs with `uv pip install --system .`, a wheel built straight from the
  checkout; `release.yml` publishes what `python -m build` produces, an sdist and then a wheel built
  from that sdist (`.github/workflows/release.yml:39-40`, `pyproject.toml:3`, `MANIFEST.in`). Measured
  on 2026-11-29 with `uv build --wheel` as a proxy for the direct path, on a `git archive` of
  `6fbda1c`: both wheels hold the same 96 files (`.scratch/T-0029/evidence/wheel-compare.txt`, local).
  The difference guards against a future `MANIFEST.in` gap, not a present defect.
- Verified: even after the import is fixed, an import check loads only what `cantus/__init__.py`
  imports eagerly (`cantus/__init__.py:7-56`); `cantus.serve`, `cantus.tui`, the adapters and the
  provider modules load lazily, so a wheel missing one of them would still pass an import check.
- Verified: epic 0001's chain analysis lists "The artefact that reaches PyPI is not the thing the gate
  tests" with this ticket as its carry-over (`.proj.specs/0001-tool-rename-phase-one/review/chain-analysis.md:172`).
  This ticket narrows that gap to "the same commit, built by the same sdist-to-wheel path"; it does not
  test the file `release.yml` uploads, which is built again at release time.
- Verified: the workflow runs `cantus serve --help` (`cross-platform-install.yml:47-48`); the script,
  which says it reproduces the job (`smoke_install.sh:4`), does not. The two copies have drifted.

## Decisions (user, 2026-11-29, at the stage-4 gate)

1. **One implementation.** The script is the smoke; the workflow runs it on the three OSes. The script
   always installs into a throwaway virtual environment, never into the caller's Python.
2. **Check the wheel itself.** Build the wheel through the sdist path, and compare the installed files
   with the package's tracked source files.
3. **PR trigger.** Add `MANIFEST.in` to the workflow's `pull_request.paths`; `cantus/**` stays out.

The stage-4 challenger's report and the main session's response are in the session; the accepted
objections are folded into the Deliverable and the criteria below.

## Deliverable

1. **`scripts/smoke_install.sh`**, the single implementation:
   - creates a temporary directory and removes it on exit (`trap`); creates a virtual environment there
     with `uv venv`, and finds its interpreter on both layouts (`bin/python`, `Scripts/python.exe`);
   - passes `--python "$VENV_PY"` to every `uv pip` command, including the bitsandbytes listing, and
     never uses `--system`;
   - local mode (no argument): locates the repository from the script's own path, builds with
     `uv build --out-dir "$TMP/dist" "$REPO"` (sdist, then the wheel from the sdist; nothing written to
     the checkout's `dist/`), and installs that wheel file with the extras of each step; PyPI mode
     (`VERSION` argument): installs `cantus-agent==VERSION` with the same extras;
   - runs every Python check as `"$VENV_PY" -I -c ...`, so neither the current directory nor
     `PYTHON*` variables reach `sys.path`;
   - **installed-package check** (positive, fails closed): `cantus.__file__` resolves inside the venv's
     `sysconfig.get_paths()["purelib"]`, and `importlib.metadata.version("cantus-agent")` equals
     `cantus.__version__`; prints both paths and the version;
   - keeps the steps the workflow had: core install, then the import check (`tool`, `Agent`,
     `load_chat_model`), then `[serve,openai]` and the venv's `cantus serve --help`, then `[runtime]`
     and the bitsandbytes assertion per OS (present on Linux, absent on macOS and Windows);
   - **file-integrity check** (local mode): the installed distribution's `.py` files under `cantus/`
     plus `cantus/py.typed` (from `importlib.metadata.files`) equal `git ls-files` of the same set in
     the checkout; prints any file missing from either side. Relative paths only, so no host path
     format is compared;
   - **negative check** (local mode): runs the installed-package check once more without `-I` from the
     repository root, and passes only if that run fails, so each log shows the guard rejecting the
     source tree;
   - usage text: what it installs where, that it leaves the caller's Python untouched, that it needs
     `uv` and (local mode) `git`.
2. **`.github/workflows/cross-platform-install.yml`**:
   - keeps checkout, `setup-python` 3.12 and `setup-uv`; then one step runs `bash scripts/smoke_install.sh`
     (`shell: bash` on all three OSes) with the venv built on the job's Python 3.12;
   - adds `MANIFEST.in` to `pull_request.paths`;
   - keeps `permissions: contents: read` and adds no action, secret or `${{ }}` expression inside `run:`.

Out of scope: `release.yml`; the other workflows; `persist-credentials` (SEC-T0020-3, its own
low-priority ticket); `docs/migrations/*` and `ludus-migration.md`'s `python -c` checks (SEC-T0016-4);
the llms.txt reminder ticket; any change under `cantus/`, `tests/` or `pyproject.toml`; testing the
file `release.yml` uploads; byte-identical wheels across OSes (line endings may differ on Windows).

## Acceptance criteria

- On the PR, `cross-platform-install` passes on ubuntu-latest, macos-latest and windows-latest. Each
  job's log shows: the wheel built by `uv build`; `cantus.__file__` under the venv's purelib and the
  matching version; the integrity check with zero missing files; `cantus serve --help`; the
  bitsandbytes result for that OS; and the negative check reporting that the source-tree import was
  rejected.
- Locally on macOS, local mode passes when started from the repository root and from another directory.
  The caller's environments are untouched: `uv pip list --system`, the repository's `.venv` listing and
  `python -c "import sys; print(sys.prefix)"` are the same before and after (saved).
- Each guard is shown to fail when it should, on a copy outside the checkout, saved: the integrity check
  with one module removed from the installed venv; the installed-package check when the import resolves
  to the source tree (already covered by the negative check in every log).
- PyPI mode is checked by reading before v0.7.0 exists (0.6.0 has no `tool`), and as far as the venv
  and install steps with `0.6.0`, which must fail at the import check with a clear message. After
  v0.7.0 is published, the release session runs `bash scripts/smoke_install.sh 0.7.0` and records the
  result in the release evidence report (ADR-0013 item 2).
- `tests/test_rename_sweep.py` (reads both files) and `tests/test_guardrail_config.py:418-425` (workflow
  permissions stay `contents: read`) pass, together with pytest, ruff, mypy, `check_no_dev_paths.sh`
  and `verify-project.py`, on the pushed commit.
- Stage 7 (`.claude/skills/security-review/SKILL.md`) runs on the diff: no new permission, action,
  secret or untrusted input in `run:`; the `VERSION` argument is quoted and validated before it reaches
  a requirement string; temporary paths are created with `mktemp` and cleaned up.
- Evidence for the local checks is saved under `.scratch/T-0029/` and summarised, with the commit, in
  this ticket's Comments.

## 給使用者（zh-TW）

這張票修 install smoke。現在它在 repo 根目錄 import，載入的是原始碼樹，不是剛裝好的套件，所以 ADR-0013
第 4 項 gate 的「三 OS smoke 全綠」其實沒驗到安裝版。在本機跑時，安裝、import、bitsandbytes 檢查甚至可能各自
碰到不同的 Python。

你在 2026-11-29 決定：

- **只留一份實作：** script 就是 smoke，workflow 在三個 OS 上直接跑它。script 一律裝進用完即刪的虛擬環境，
  不動到使用者自己的 Python。
- **驗證 wheel 本身：** 用 `uv build` 走「先 sdist 再 wheel」的路徑（和發佈時相同），並比對裝好的檔案清單與
  git 裡的 `cantus/` 原始碼，少一個模組就失敗。
- **PR 觸發：** 改到 `MANIFEST.in` 的 PR 也會跑 smoke；`cantus/**` 不加。

檢查方式：import 一律用 `python -I`，並正向確認 `cantus` 來自虛擬環境的 site-packages、版本號相符；每次都再故意
從原始碼樹跑一次，確認會被擋下。這張票不會測到 `release.yml` 實際上傳的那個檔案，只把差距縮小到「同一個
commit、同一條建置路徑」。

驗證以 PR 上三個 OS 的 CI 為準，另外在 macOS 本機確認不會動到你的 Python 環境。會動到 workflow 和 script，
所以 stage 7（security review）要跑。v0.7.0 發佈後，發版那一步要用 PyPI 模式再跑一次，結果寫進 release 的
evidence report。

## Comments

- Verification surfaces: the GitHub Actions runners (three OSes) for the workflow and the script; macOS
  for the script's local checks. Each check names its surface.
- Stages 1, 4, 5, 6, 7, 8 and 9 run (ADR-0012, with stage 7 because a workflow and a script change).
- No test code changes are planned, so no test plan table is needed. If one becomes necessary, it goes
  to the user first.
- Stage-4 gate (2026-11-29): `harness-challenger` returned "proceed with changes". Accepted and folded
  in: positive guard with `-I` (instead of a reverse path check or a moved working directory), a negative
  check on every OS, `uv build --out-dir` (no extra packages in the tested environment, nothing written
  to `dist/`), the bitsandbytes listing pinned to the venv, the guardrail test, the narrowed claim about
  chain-analysis :172, the lazy-import limit, the PyPI-mode follow-up, and corrected evidence labels.
  Not taken: building once and sharing the wheel across OSes (two more third-party actions, and still
  not the uploaded file); asserting on `direct_url.json` (the positive check already covers it).
