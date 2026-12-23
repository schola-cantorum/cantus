---
id: T-0060
title: The /channels/ exemption covers only routes declared under /channels/
epic: 0002-serve-hardening
status: done
blocked_by: []
---

## Context

The epic's close-out found K1 (P1, new; `review/chain-analysis.md` and `reports/close-out/`). The request guard exempts every path that starts with
`/channels/` (`cantus/serve/_guard.py`, `is_guarded`), without asking which route answers it. A route
whose first segment is a parameter (`/{agent}/run`, `/{room}/ws`), a catch-all or an application
mounted at the root also answers under `/channels/`, and is reached there with no remote gate, no
`Host` check, no `Origin` check and no refusal record. The same request on `/bot/run` is refused.

On the released 0.7.0 nothing is checked on either path, so this is a hole in the protection 0.7.1
adds, not a regression. cantus's own `/tools/...` routes are not reachable this way.

On 2026-12-23 the user decided that the code and the text are fixed before 0.7.1 is released
(「K1 發版前修程式與文字」). Shared rules: `.proj.specs/0002-serve-hardening/ticket-rules.md`. This is not
a lightweight ticket: it changes runtime behaviour and a security control, so stages 4 to 9 all run.

## Deliverable

A request under `/channels/` that is served by a route not declared there gets every check the same
route gets on any other path, and its refusals are recorded. Routes that channels mount under
`/channels/` (built-in and custom, HTTP and WebSocket, also behind `root_path`) stay exempt. The text
K1 makes false is corrected in both locales.

## Reading of the frozen spec

`spec.en.md` is not edited (`ticket-rules.md` §1). AC-02's "Paths under `/channels/` are not checked",
`spec.en.md:39`, story S2, `traceability.md`'s "Guarded request" and TR-67 (AC-12) are read as: the
exemption covers a request that is served by a channel route under `/channels/`, not every path that
starts so. This replaces the ruling on V-F12 ("prefix vs matched route", `review/round-1.md`), by the
user's decision of 2026-12-23. Which routes count and what happens when no route serves the path are
D51 and D52 of the test plan: the route that answers is itself declared under `/channels/` (A'), and a
path that no route serves is checked.

## Acceptance criteria

- **K1-a** A request under `/channels/` served by a route not declared there (a parameterised first
  segment, a catch-all, a mount at the root, a WebSocket route of that shape) gets the same answer and
  the same refusal record as on any other path, and a refused request runs no handler. Auth `none` and
  `bearer`, with and without `root_path`. What other paths already let through stays let through:
  with auth on, a request that arrived on a LAN address skips `Host` and `Origin` there too (K10).
- **K1-b** Channel routes under `/channels/` stay exempt: LINE, Telegram, Discord, custom
  `WebhookChannel`s, WebSockets, included routers, sub-applications mounted there, behind `root_path`.
  The exceptions are the ones D51's table lists. (TR-14, TR-25, TR-38.)
- **K1-c** A path under `/channels/` that no route serves: refused like any unregistered path, with a
  record (D52).
- **K1-d** No sentence that rows 13, 14 and 17 of the test plan name still says that every path under
  `/channels/` is exempt: serve page and mirror, 0.7.1 guide, CHANGELOG `[Unreleased]`,
  `contract-items.md`, messages and docstrings in `cantus/serve/`, and the nine sentences of D55. The
  CHANGELOG gets no line for the fix itself.

## Stage 8

Real `cantus serve` from a wheel of the ticket commit in a fresh venv outside every checkout, auth
`none` and `bearer`: the K1 requests and the channel requests, HTTP and WebSocket, with raw paths.
Baselines: the released 0.7.0 and `main`. A real browser: a page on another port posts to
`/channels/run` and opens a WebSocket at `/channels/ws`.

## 給使用者（zh-TW）

0.7.1 會檢查每個請求的來源，但 `/channels/` 底下的路徑一律放行，因為那是給 LINE、Telegram 這類平台用的，由各 channel 自己驗證簽章。問題是目前只看路徑的開頭：學生如果寫了 `/{agent}/run` 這種第一段是參數的路由，用 `/channels/run` 也打得到，檢查就全部被跳過，別的網站上的網頁可以直接呼叫它。

這張票改成看「實際由哪條路由回應」：

- 宣告在 `/channels/` 底下的路由（內建與自訂的 channel）跟現在完全一樣，照樣放行。
- 其他路由就算從 `/channels/...` 打進來，也要通過跟平常一樣的檢查，被拒絕時會留下紀錄。
- `/channels/` 底下沒有任何路由的網址（例如打錯字，或結尾多一個斜線）也會檢查：經過 tunnel 時，原本的 404 或 307 會變成 403 或 400（你在 2026-12-23 核准）。
- 學生自己把路由直接宣告在 `/channels/` 底下時仍然不檢查，這是文件已經寫明由他們自己負責的部分（你在 2026-12-23 核准）。
- 少數特殊寫法的自訂 channel 會改成要檢查，例如把整個子應用程式掛在根目錄；測試計畫 D51 有清單與改法。

說明文件、升級指南與 CHANGELOG 裡因此不正確的句子會一起改掉。

## Comments

- 2026-12-23: opened from the close-out's finding K1; the requirement above is the user's decision,
  passed on by the coordinating session. Decisions D51 to D55 and the rows:
  `.proj.specs/0002-serve-hardening/reports/T-0060/test-plan.md`.
- Contract items this ticket changes: the `/channels/` exemption (`contract-items.md` 20), unregistered
  paths there (26), the reason in the documentation-URL refusal (10).
- Landing order: T-0061 also edits `serve.md`, its mirror and the CHANGELOG, on other lines; whichever
  lands second merges `main` and reruns `tests/docs`. The nine sentences of D55 wait for T-0048.
- 2026-12-23: the coordinating session corrected its brief. K1 exists only in unreleased code, so the
  CHANGELOG gets no "fixed" line; the existing `[Unreleased]` lines are reworded instead (row 16). It
  also gave this ticket the nine sentences of D55, after T-0048 lands, and T-0061 the "shared machine"
  note in `serve.md`.
- 2026-12-23: the user approved the test plan (draft 3) with D51 A', D52 checked and D54 keep, and that
  stage 3 does not run again.
- 2026-12-23: the user gave the same answer (「核准」) in the coordinating session, after seeing D51's table of
  custom channels that become checked.
- Done: `cantus/serve/_guard.py` looks up the route that serves a `/channels/` path and exempts the
  request only when that route is declared there. Stage 5: `coverage-report.md`, `mutations.txt` and the red
  outputs. Stage 6: `stage6.md`. Stage 7: `review/security-T-0060.md`, no finding above the threshold. Stage 8:
  `stage8/README.md`. All but the security review are in `reports/T-0060/`.
- CHANGELOG: the reworded `[Unreleased]` lines went through the release-note skill's sanitizer, which changed
  nothing.
- Left open, by decision: a student's middleware that rewrites a request after the checks, and a route or
  router class with its own matcher, can still lead an exempt request to another route.
- For the coordinating session: two cases of `tests/providers/test_nvidia_adapter.py` fail when the top-level
  tests run before them in the same process, on `main` too. Not touched here.
- Departures from the approved plan (also in `coverage-report.md`): rows 1, 2, 3, 8b, 9, 10 and 11 were written
  and seen red together, not one slice at a time; one `DEBUG` record with the error's type was added after
  review, for when a route's matcher raises; the serve page gained the bullet "A channel of your own",
  because the shapes D51 accepts as checked concern students, who do not read the plan, and a sentence each on
  middleware that rewrites a request and on classes with their own `matches()`.
- 2026-12-23: the coordinating session verified PR 109 independently (no P0, no P1) and asked for two missing
  tests and corrections to the serve page and the records: `d0c2b7d` and `stage6.md`.
