---
id: T-0062
title: List the h11 stall of `cantus serve` as a known issue of 0.7.1
epic: 0000-maintenance
status: review
blocked_by: []
lightweight_reason: One known-issue entry in CHANGELOG.md and the records around it. No change to cantus/ runtime behaviour or public API, and no workflow, dependency, guard-script or test change, so stage 7 does not run.
---

## Context

h11 0.16.0, the HTTP parser uvicorn uses with the `serve` extra, takes quadratic time on some malformed header lines. One request without a
credential stops `cantus serve` for seconds, before any check of cantus runs. The coordinating session found it; the user decided on 2026-12-23
to list it as a known issue of 0.7.1 (「照建議處理」, to a question that named 「h11 列入已知問題」, relayed by that session). A fix is public upstream and not
merged. Findings: `.proj.specs/0000-maintenance/reports/T-0062/research.md`.

It is not a chain of epic 0002 and does not come from its code, so it has its own ticket, as orjson (T-0045) and pillow (T-0047) had.

## Deliverable

One entry in the known issues of `CHANGELOG.md` `[Unreleased]`, passed through `/tw-emoji-release-note`: what happens, who can cause it, how long,
that 0.7.0 has it too, the upstream pull request, what a reader can do, and what was not measured.

Not here: any change of dependency or parser, a limit in `cantus serve`, and the CHANGELOG's other known issues.

## Acceptance criteria

1. Every statement of the entry is in `research.md` as measured or read, and the entry names what was not measured.
2. The entry does not recommend a remedy that was not tried.
3. Only `CHANGELOG.md`, this ticket and `reports/T-0062/` change; `tests/docs` passes and the site builds.
4. Stage 8: the changelog page of the built site shows the entry, and its link points at the pull request.

## 給使用者（zh-TW）

`cantus serve` 靠 uvicorn 收 HTTP 請求，uvicorn 用的解析器 `h11` 有個弱點：有人送一個畸形的請求，不需要 token，就能讓整個 server 停住幾秒到十幾秒，重複送就一直停著。
0.7.0 也有。修正要等上游合入並發行，所以 0.7.1 先寫進已知問題。

讀者能做的是只綁 `127.0.0.1`，不要把 port 開放給不信任的網路。我在 Chromium 裡試過，沒找到讓網頁觸發它的方法。經過 Cloudflare Tunnel 時會不會發生沒有測，所以條目也這樣寫。

## Comments

- Stage 1 (2026-12-23): the user's decision above. Stage 4: the challenger run for T-0059 (`claude-opus-5-6`, `xhigh`, 2.1.354) covered this entry and
  asked for a ticket of its own; this is it. Accepted from it: say that requests can be repeated, which readers are affected, and that a web page and
  a tunnel were or were not tried. Not accepted: a sentence on the chunk header, which is upstream's claim and not measured here; it is in `research.md`.
- Stage 5: no test code changes, so there is no table to approve (`workflow.md`, lightweight path).

  | Kind | Seam | Test intent | Acceptance criterion |
  |---|---|---|---|
  | check (existing) | `tests/docs` | release records, links and page parity | AC 3 |
  | check (existing) | `npm run docs:build` | the site builds | AC 3 |
  | check (one-off) | the entry read against `research.md`, sentence by sentence | AC 1, AC 2 | judged at stage 6 |

- **Revisit when h11 releases a version above 0.16.0.** Nothing signals that: there is no advisory, and the audit pins nothing. The session that prepares a release
  looks at PyPI by hand, repeats the measurement of `research.md`, and then removes or corrects the entry. A lower bound on h11 or uvicorn in the
  `serve` extra would be a dependency change and the user's decision.
