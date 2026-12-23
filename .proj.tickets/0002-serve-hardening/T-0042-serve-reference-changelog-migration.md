---
id: T-0042
title: Serve reference page under the page runner, CHANGELOG entry and migration guide
epic: 0002-serve-hardening
status: done
blocked_by: [T-0031, T-0036, T-0037, T-0038, T-0039, T-0040, T-0041]
---

## Context

The behaviour tickets fix the statements they make false (`ticket-rules.md` §2). This ticket adds
what only makes sense once everything has landed: the serve page's reference section for the new
behaviour, the page runner covering that page, and the release records. Spec AC-12 (TR-67, TR-68)
and AC-13 (TR-69). Shared rules: `.proj.specs/0002-serve-hardening/ticket-rules.md`.

## Deliverable

`docs/site/protocols/serve.md` and its zh-tw mirror describe local and remote requests, the guarded
paths, the four refusals and their log line, the three settings and their validation, the startup
refusal and opt-out, documentation routes under auth, and how to reach a server behind a relay; the
page runs under the page runner; `CHANGELOG.md` and a migration guide record every change.

## Acceptance criteria

- AC-12 for TR-67 and TR-68, with the page-runner rules (V2-F7, C2-21, K2-F11): the page has exactly
  one expected-output block, or every block is skipped with a stated reason; the skip ratchet
  baseline is raised in a deliberate, explained change as ADR-0003 requires; the ticket lists which
  blocks run and why the others cannot.
- A final sweep confirms none of TR-66's statements remains, quoting each page's actual words (C2-20,
  V2-F17), and checks the per-ticket fixes.
- AC-13 (TR-69), with the full set of breaking changes (C2-22, K2-F10): the startup refusal; the
  remote gate for LAN, tunnel, proxy, container and notebook-proxy clients; `/docs` closed to browsers
  under auth; `allowed_hosts` and `allowed_origins` for custom names and front-ends; WebSocket 1008;
  the new `cantus.serve` WARNING records; 415 before 401 (K2-F6); custom `WebhookChannel`s outside
  `/channels/` (K2-F9); `FetchResult.error` and pane `.body` (K2-F13); the install-hint text; and the
  test-client step stating that the base URL must be `localhost` or a loopback IP literal, never
  `testserver` or an `allowed_hosts` name (C2-3, K2-F2).
- The page notes that other users on a shared machine count as local (R2-F5) and that the dashboard
  and introspection route helpers used outside `serve()` get no guard (R2-F13).
- The CHANGELOG entry is produced with `/tw-emoji-release-note`, and the ticket's Comments record that
  run (V2-F18).
- The running contract-surface lists in T-0036–T-0041's Comments are all reflected.
- T-0040's S-11 (added 2026-12-11 by the user's decision, after T-0040 landed): when `serve()`
  refuses to build because the documentation routes it finds are not the ones the settings call for
  (T-0040's D20), `cantus serve` prints `cantus serve: error: <the message>` on stderr and exits
  with status 1, with no traceback and without calling `uvicorn.run`. The build check raises a
  private subclass of `RuntimeError` defined in `cantus/serve/app.py`, and the CLI catches that
  subclass only: any other `RuntimeError` raised while the app is built (a channel's `mount()`, for
  example) still shows its traceback. `serve()`'s contract ("raises `RuntimeError`") is unchanged.
  This criterion changes the runtime behaviour of `cantus/`, so it gets its own rows in the stage-5
  test plan (one R row: the CLI test with `CantusFastAPI` replaced by a subclass that registers its
  documentation routes differently; one G row: another `RuntimeError` is not caught) and is in
  scope for stage 7.

## Review findings carried

C2-3, K2-F2, C2-22, V2-F7 (P1); C2-21, K2-F10, K2-F11, R2-F13, R2-F5, V2-F18, K2-F6 (migration),
K2-F9 (migration), K2-F13 (migration), C2-20 (sweep), V2-F17 (sweep) (P2).

From T-0040's stage 7 (`review/security-T-0040.md`): S-11 (low; not a security defect, the server
does not start either way).

## Stage 8

The documentation site built and the serve page and its mirror read in a real browser (the browser
route of `docs/agents/workflow.md`); the page runner's result on the ticket build.

For S-11 the surface is the CLI process. No supported FastAPI version makes a real
`cantus serve` fail the build check, so the run uses a registry module that replaces
`cantus.serve.app.CantusFastAPI` at import with a subclass that registers a documentation
route elsewhere. The record says that the trigger is a patch: it shows what the CLI does when
the check fires, not that a released FastAPI makes it fire. It runs the ticket wheel in a
fresh environment outside every checkout, with a normal registry as the control and a wheel
of `e4d6957` as the baseline.

## 給使用者（zh-TW）

所有行為票落地後的收尾：serve 頁補上新行為的完整說明並納入 page runner（含 expected-output 區塊和刻意調高的 skip ratchet），最後再掃一次確認錯誤敘述都改掉了；用 `/tw-emoji-release-note` 寫 CHANGELOG；migration guide 列出所有會造成破壞的變更，包括 test client 的 base URL 只能用 `localhost` 或 loopback IP。

另外補上 T-0040 留下的一件事（2026-12-11 由使用者決定併入本票）：開了 auth 而文件路由的建置檢查失敗時，`cantus serve` 要印一行 `cantus serve: error: …` 並以結束代碼 1 結束，不印 traceback。做法是讓建置檢查丟 `RuntimeError` 的私有子類別，CLI 只攔這個子類別；其他 `RuntimeError` 照舊顯示 traceback。這一條會改 `cantus/` 的執行期行為，所以要有自己的測試列，也在 stage 7 的範圍內。

使用者在這張票做的三個決定（2026-12-22、12-23）：

- **版本是 0.7.1**：它是含破壞性變更的 patch release，CHANGELOG 與 guide 一開頭就說明這件事，以及怎麼留在 0.7.0。
- **page runner 只擋新建的 socket**（D43 選 C）：頁面因此可以用 `TestClient` 直接示範四種拒絕；所有納入 CI 的頁面都套用同一個改動。
- **S-11 用真實的 `cantus serve` 行程驗證**（D49 選 A），觸發方式是 patch，紀錄裡會寫明。

## Comments

- 2026-12-11: acceptance criterion for T-0040's S-11 added by the user's decision, after T-0040
  landed on `main` (`edbd092`, #91). T-0040's ticket lists it under "Left for the user or a later
  ticket". Reasons recorded with the decision: the other startup refusals already print
  `cantus serve: error:`; catching every `RuntimeError` in the CLI would hide bugs in student code
  that runs while the app is built. The ticket is still `todo` and blocked by T-0036 and T-0041.
- 2026-12-22: stage 5 entry. #93 (T-0036) and #96 (T-0041) are on `main` (`e4d6957`), merged into this
  branch. The user decided the open items of the earlier tickets, each as recommended; they are
  listed at the top of `reports/T-0042/test-plan.md`.
- 2026-12-23: the user approved the test plan (third draft, 「核准並啟動」), committed as
  `reports/T-0042/test-plan.md`, with two choices: **D43 option C** (the page runner's
  `socket.socket` refuses to be constructed unless it is given a `fileno`) and **D49 option A**
  (S-11 is verified at stage 8 on a real process; the second paragraph of "Stage 8" above was
  replaced with that option's text).
- 2026-12-22 (D45), recorded 2026-12-23: the user decided that the release is **0.7.1** and that the
  guide is `docs/migrations/MIGRATION_v0.7.0_to_v0.7.1.md`. By that decision the release departs from
  the practice "0.x: breaking changes bump the minor" (T-0030): 0.7.1 is a patch release with
  breaking changes, and both the CHANGELOG entry and the guide open with a notice that says so and
  how to stay on `cantus-agent==0.7.0`.
- 2026-12-23 (V2-F18): the CHANGELOG entry was drafted with the project's `/tw-emoji-release-note`
  (`.claude/skills/tw-emoji-release-note/SKILL.md`): last tag `v0.7.0`, commits and diff since it read,
  draft passed through `sanitize_release_note.py`, which changed nothing. The version was stated to
  the skill as **0.7.1**; the skill's own rule (a breaking change bumps MAJOR) was overridden by the
  user's decision of 2026-12-22 (D45). The heading stays `[Unreleased]`: the release commit renames
  it and adds the date, so the skill's title and version badge were not used. Order and wording
  follow the 0.7.0 entry. Where each contract item went: `reports/T-0042/contract-items.md`.
- 2026-12-23, contract surface changed by this ticket: `cantus serve` prints one `cantus serve: error: …` line and exits
  with status 1 when the documentation-route build check fails (D42; item 11 of `contract-items.md`). `serve()`
  still raises `RuntimeError`. Nothing else under `cantus/` changes.
- 2026-12-23, which blocks of `docs/site/protocols/serve.md` run (AC-12): the page has 12 Python blocks. Ten run
  in CI: the quick start's definition of `my_tool` and the app, the `Settings()` defaults, `Settings(port=9999)`, "Testing your
  server", event persistence, dashboard off, the reserved name, the `Channel` sketch, `LocalMockReceiver` and `app.state.channels`.
  Two are skipped: the one that starts uvicorn (a server that keeps running) and the `Settings()` after the shell
  exports (it reads variables that only the reader's shell has). Baseline 13 → 15, reasons in `vv_skip_baseline.json`.
- 2026-12-23, D46's text for the known issue names only `ALL_PROXY`. Two stage-6 reviewers and measurements showed that other
  variables cause the same crash; the coordinating session agreed on 2026-12-23 to widen the text and to tell the user.
  Causes measured and results: `reports/T-0042/stage6.md`, "The known issue"; raw outputs, local only:
  `.scratch/t0042/tui-token/`.
- 2026-12-23, records: `reports/T-0042/coverage-report.md`, `mutations.txt` (30 of 30 killed), `sweep.md`,
  `contract-items.md`; stage 6 and the delta reviews in `stage6.md` (no high finding); stage 7 in
  `review/security-T-0042.md` (0 findings at the report threshold).
- 2026-12-23, left for the user or a later ticket: `CANTUS_SERVE_DOCS_URL` without a leading slash ends in a traceback
  (plan, measurement 8); the unquoted `pip install cantus-agent[...]` of the quickstarts (T-0036's plan);
  `tests/cli/test_signal_handling.py` waits a fixed 1.5 s and fails on a loaded machine, on `main` too
  (`coverage-report.md`).
- 2026-12-23, stage 8, run again on the wheel of `9a3f57e` (sha256 `f9c71816…d678c2`), rows S8-1 to S8-4 verified:
  `reports/T-0042/stage8/README.md`. The trigger of the S-11 run is a patch, as the record says. Not verified there:
  Windows and Linux on these rows, the wheel on any Python but 3.13 or with other FastAPI versions, browsers other than Chromium, the guide's steps for tunnels, nginx, containers and
  hosted notebooks. The CHANGELOG page's `blob/main` links to the guide answer 404 until this PR is merged.
- 2026-12-23, CI on `d903891` (PR #101; later commits change `CHANGELOG.md`, the guide, one or two
  sentences of the serve and TUI pages, `guide.py` and its test): all ten checks pass. `test` run
  51231070436, Ubuntu, Python 3.10, 3.11 and 3.12: the Linux run of the serve page under the page runner (rows 7 to 9). Merging waits for the user's approval of this PR.
- 2026-12-23, the user decided that 0.7.1's CHANGELOG also lists that a faulty or untrusted server can end or stall
  `cantus tui` (Q-5). It is present in 0.7.0 and epic 0005 fixes it after 0.7.1; no guide entry. Every case named was
  reproduced on this build and on 0.7.0 first: `reports/T-0042/stage6.md`, "The second known issue"; raw outputs, local only:
  `.scratch/t0042/tui-availability/`. Found on the way, for epic 0005 (T-0054): with `--auth-mode api-key` a redirect to
  `//xn--a/` puts the key on the crash screen, in 0.7.0 as well.
- 2026-12-23, the user decided that the fix for credentials on a crash screen, the API key after a redirect included, stays after
  0.7.1 (T-0054, epic 0005). The CHANGELOG lists it as a known issue. The cause a student meets most easily is a mistyped
  `--url` (an invalid IP address, or a port that is no number): measured in both auth modes and on 0.7.0, `stage6.md`.
- 2026-12-23, what this ticket changed beyond the approved plan, and who agreed:
  - the token issue is worded wider than D46: the coordinating session, on 2026-12-23, and the user, who accepted the
    wording of `3715bc9` the same day ("Accept wording");
  - one sentence on `client.websocket_connect("/ws")` on the serve page: the coordinating session, in its check of slice 5;
  - `docs/site/protocols/tool.md`, its mirror and `docs/api/protocols/tool.md`, and "Backward compatibility" on the serve page: moved to this
    ticket by T-0039's P-15 (`reports/T-0039/stage6.md:70`) and T-0037's DP-15 (`reports/T-0037/stage6.md:97`); the coordinating
    session agreed to the disposition;
  - one clause in `docs/site/tui.md:89` and its mirror: the coordinating session, as an exception to leaving that page to epic 0005.
- 2026-12-23, `b95ddbb` (a few characters of `CHANGELOG.md`) was pushed without a delta review. The coordinating session's
  independent agent (`claude-opus-5-6`, report `criteria/report.md`, local) read and ran the sentence afterwards and found it right.
- 2026-12-23, further items without a ticket: the Colab and Codespaces port proxies were never measured against a cantus server;
  C8 of `review/security-T-0041.md` is wrong (a crash can show the credential) and is corrected at the epic's close-out.
