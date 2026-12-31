---
id: T-0072
title: CI covers Python 3.13 and later, and notices when a package it depends on moves
epic: 0000-maintenance
status: done
blocked_by: [T-0084]
lightweight_reason: Workflow changes and their tests, and a lower bound in a dependency declaration; no change to cantus/ runtime behaviour or public API. Stage 7 runs, because workflows and pyproject.toml change.
---

## Context

The user decided on 2026-12-26 that CI covers Python 3.13, 3.14 and 3.15 (3.15 does not block), and that the install pages recommend 3.13 once those checks pass. The number was kept for this ticket since then; T-0074 names it for a Mac whose only Python is 3.9.
Release 0.7.2 (T-0075) added the rest, gate 1's rows on CI and packages in `.proj.specs/_reports/release-v0.7.2-security.md`. T-0034 (lowest declared versions) stays a ticket of its own.

- `test.yml` runs 3.10, 3.11 and 3.12; `supply-chain.yml` audits 3.12 only.
- **On Python 3.15 `cantus-agent[runtime]` does not install** (run after the publish, macOS arm64, 3.15.3, 0.7.2 and 0.7.1 alike): `outlines` 1.3.3 needs `outlines-core` 0.2.14, which has no wheel there and does not build. `uv` takes the newest Python it finds, so a reader whose newest is 3.15 meets this. Without an extra, and with `serve`, `tui` and `providers`, 0.7.2 installs and imports on 3.15; no test ran there.
- The TUI uses private names of httpcore and anyio (T-0077). Tests run on a push or a pull request only, so after a quiet time a reader meets a new package version first.
- The memory tests of the TUI (`tests/tui/test_client_answers.py`) are skipped on Linux, and no macOS job runs them.
- `serve` names no lower bound for `h11`: an old environment can keep a version with CVE-2025-43859 (fixed in 0.16.0). A fresh install gets 0.16.0.
- Only `test.yml` and one job of `cross-platform-install.yml` check out with `persist-credentials: false`, and the guard test reads `test.yml` only. The token is read-only.

## Deliverable

1. The test matrix with 3.13, 3.14 and 3.15 (the last does not block); 3.13 in the install smoke and the audit.
2. A weekly run of the whole suite with the newest versions (`tests/tui` and `tests/serve` only, before the plan); the memory tests on a macOS job.
3. `h11>=0.16` in the `serve` extra; `persist-credentials: false` in every workflow that runs a checkout, with the guard test over all of them.
4. After those pass: the install pages say which Python to choose and how (`uv venv --python …`), and that `runtime` does not install on 3.15.

5. Added on 2026-12-29 by the brief of the coordinating session: the record of the Python decision of 2026-12-26
   (`.proj.specs/_reports/python-version-2026-12/`) and ADR-0019 with its sixth point. Decided the same day by the committee
   (`.proj.specs/_reports/committee-2026-12-29-t-0072/`): the classifiers name 3.13 once its checks pass.

`pillow` 13.1.0, planned upstream for 2027-01-02, makes the audit fail on purpose: its entries in `supply-chain.yml` are then deleted or rewritten, here or before.

## Acceptance criteria

- Each version runs in CI, and a failure on 3.15 is seen without blocking.
- A quickstart typed with 3.13 as the page says works from an empty folder.
- The guard test fails when a workflow checks out with credentials kept.
- Stage 7 is recorded.
- The suite is started once a week without a push; the memory tests pass on macOS, none skipped.
- An environment with an older `h11` gets 0.16.0 or later with `serve`.
- ADR-0019 says who decided what and who checks it.

## 給使用者（zh-TW）

讓 CI 也測 Python 3.13、3.14 與 3.15，每週用最新的套件版本跑一次測試，並補上幾個漏掉的檢查。通過之後，安裝頁會直接寫要用哪個 Python。發佈 0.7.2 之後發現：在 Python 3.15 上，`runtime` extra 裝不起來，0.7.1 也一樣，其他常用的安裝方式沒有問題。

## Comments

- 2026-12-29: the user decided that the install pages change now, during the term. The words are in ADR-0019.
- 2026-12-29: `cantus/__main__.py` stands in the path filter of `cross-platform-install.yml` at the wish of T-0080, whose repair concerns the way out of the program. The
  jobs of today start the program through `cantus.cli.main` and do not run that file.
- 2026-12-29, **what to change when `pillow` is no longer 13.0.0** (13.1.0 is planned for 2027-01-02). Then `main` (3.12 and 3.13) and `openhands` fail with
  "Written for pillow==13.0.0, installed: …". In `.github/workflows/supply-chain.yml`, when the new version is no longer in the advisory:
  1. delete the line `pillow==13.0.0:CVE-2026-137940` twice: in the block `&main-acknowledged` (it serves both entries of `main`) and in that of `openhands`;
  2. delete the comments that begin "pillow 13.0.0, one advisory" (on `main`) and "pillow 13.0.0: CVE-2026-137940" (on `openhands`), each up to its `acknowledged`;
  3. in "As of T-0047 (2026-12-22) …" of the rules drop "and one pillow 13.0.0 ID, whose fix is due in 13.1.0" and add which ticket did it; if only one
     group has the new version, say instead which group still carries the ID. The sentence on pillow 12.3.0 after it is history and stays, and so do the
     words "As of T-0047": the comments on orjson point to them.

  If `main` gets the new version first, move the description of the advisory from `main` to `openhands`, whose comment refers to it; if `openhands` is first, nothing
  moves. If 3.12 and 3.13 of `main` ever differ, the shared block does not fit both: write two, and let the test
  `test_the_audit_covers_both_pythons_and_audits_what_it_installed` allow it. `CHANGELOG.md` names pillow among the known issues of 0.7.1 and 0.7.2; the next
  release says that it is over. If the advisory still lists the new version, rewrite the entries for it instead.
- 2026-12-29: stages 5 to 8 done. Test plan with coverage and stage 8, mutations and stage 6: `.proj.specs/0000-maintenance/reports/T-0072/`; stage 7:
  `.proj.specs/0000-maintenance/review/security-T-0072.md`. CI on pull request 137, commit `1f4b82a`: all 29 checks green.
- Left open: the asyncio warning of 3.13 was not caught again (its mechanism is shown); Windows and Linux were not typed by hand; the parts of ADR-0019 marked *proposed*; the first weekly
  run can only be seen after the merge.
