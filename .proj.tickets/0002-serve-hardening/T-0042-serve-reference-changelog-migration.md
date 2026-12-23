---
id: T-0042
title: Serve reference page under the page runner, CHANGELOG entry and migration guide
epic: 0002-serve-hardening
status: processing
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
