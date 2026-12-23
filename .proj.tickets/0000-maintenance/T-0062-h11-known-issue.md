---
id: T-0062
title: List the h11 stall of `cantus serve` as a known issue of 0.7.1
epic: 0000-maintenance
status: done
blocked_by: []
lightweight_reason: One known-issue entry in CHANGELOG.md, a few sentences on the serve page and its mirror, and the records around them. No change to cantus/ runtime behaviour or public API, and no workflow, dependency, guard-script or test change, so stage 7 does not run.
---

## Context

h11 0.16.0, the HTTP parser uvicorn uses when neither `httptools` nor `zttp` is installed, takes quadratic time on some malformed header lines. One request without a
credential stops `cantus serve` for seconds, before any check of cantus runs. The coordinating session found it; the user decided on 2026-12-23
to list it as a known issue of 0.7.1 (「照建議處理」, to a question that named 「h11 列入已知問題」, relayed by that session). A fix is proposed upstream (pull request 233),
not reviewed and not merged. Findings: `.proj.specs/0000-maintenance/reports/T-0062/research.md`.

It is not a chain of epic 0002 and does not come from its code, so it has its own ticket, as orjson (T-0045) and pillow (T-0047) had.

## Deliverable

One entry in the known issues of `CHANGELOG.md` `[Unreleased]`, passed through `/tw-emoji-release-note`: what happens, who can cause it, how long,
that 0.7.0 has it too, the upstream pull request, what a reader can do, and what was not measured.

Added to the scope on 2026-12-23 by the coordinating session, after the delta review of the entry: the serve page and its zh-tw mirror say, where they tell the
reader to turn auth on, that auth does not stop this, and point at the changelog.

Not here: any change of dependency or parser, a limit in `cantus serve`, and the CHANGELOG's other known issues.

## Acceptance criteria

1. Every statement of the entry is in `research.md` as measured or read, and the entry names what was not measured.
2. The entry does not recommend a remedy that was not tried.
3. Only `CHANGELOG.md`, `docs/site/protocols/serve.md` with its mirror, this ticket and `reports/T-0062/` change; `tests/docs` passes and the site builds.
4. Stage 8: the changelog page of the built site shows the entry, and its link points at the pull request; the serve page shows the added
   sentences in both locales, and their link opens the changelog.
5. The serve page says nothing that the entry does not say.

## 給使用者（zh-TW）

`cantus serve` 靠 uvicorn 收 HTTP 請求，uvicorn 用的解析器 `h11` 有個弱點：有人送一個格式不正確的請求，不需要 token，就能讓整個 server 停住幾秒到十幾秒，重複送就會停得更久。
0.7.0 也有。修正要等上游合入並發行，所以 0.7.1 先寫進已知問題。

讀者能做的是只綁 `127.0.0.1`、前面不放 tunnel 或 proxy，也不要把 port 開放給不信任的網路；同一台電腦上的其他使用者仍然送得到。在 Chromium 裡沒找到讓網頁觸發它的方法，但試的寫法
不多。經過 Cloudflare Tunnel 時會不會發生沒有測，條目請讀者當作可能發生。serve 頁也在提醒讀者開 auth 的地方補了一段：auth 擋不住這個問題、可以怎麼做，細節見變更紀錄。

## Comments

- Stage 1 (2026-12-23): the user's decision above. Stage 4: the challenger run on the draft of T-0059, the ticket that records the close-out decisions of epic 0002
  (on its own branch), covered this entry (`claude-opus-5-6`, `xhigh`, 2.1.354) and asked for a ticket of its own. The report and a table of dispositions were
  shown to the user on 2026-12-23; the coordinating session agreed to the separate ticket and gave the id. Accepted: say that requests can be repeated, which
  readers are affected, and what was tried with a web page and a tunnel. Not accepted: a sentence on the chunk header, which is upstream's claim and not
  measured here; it is in `research.md`.
- Stage 5: no test code changes, so there is no table to approve (`workflow.md`, lightweight path). The entry went through `/tw-emoji-release-note` and its
  sanitizer. "check" is an existing or one-off check outside R, G and P. AC 4 is stage 8.

  | Kind | Seam | Test intent | Scope | Acceptance criterion | Boundary conditions |
  |---|---|---|---|---|---|
  | check (existing) | `tests/docs` | release records, links and page parity | all pages | AC 3 | says nothing about whether prose is true |
  | check (existing) | `npm run docs:build` | the site builds | site | AC 3 | – |
  | check (one-off) | `git diff --name-only` against `main` | only the listed paths | branch | AC 3 | – |
  | P | the h11 entry of `CHANGELOG.md` | each sentence against `research.md` | the entry | AC 1, AC 2 | judged at stage 6 |
  | P | the added paragraph of the serve page | each sentence against the entry; both locales say the same | both locales | AC 5 | judged at the delta reviews |

- Coverage report (2026-12-23).

  | Seam | Tests | Measured coverage | Acceptance criterion | Uncovered, and why |
  |---|---|---|---|---|
  | `tests/docs` | 538, rerun after the serve page changed | all pass | AC 3 | – |
  | site build | `npm run docs:build` | completes | AC 3 | – |
  | paths | `git diff --name-only` | only the listed paths | AC 3 | – |
  | wording | two stage-6 axes and three delta reviews | `reports/T-0062/stage6.md` | AC 1, AC 2, AC 5 | what `research.md` lists as not measured |

- Stage 8 (2026-12-23), the built site in Chromium 156: the changelog page in both locales shows the entry with its five sub-items between the `cantus tui` entries and `orjson`,
  and its link points at python-hyper/h11 pull request 233. The build was that of `60ee2dd`; two phrases of the entry changed after it. The build of `24aadfb`
  was read again in both locales, and the entry has not changed since. The serve page was read in both locales on the build of `63f00e0`: the paragraph is there and its link opens the changelog at a page that
  holds the entry. Its last wording was checked in the HTML of the final build, not on screen.
- **Revisit when h11 releases a version above 0.16.0.** Nothing signals that: there is no advisory, and the audit pins nothing. ADR-0013 and the sign-off list do
  not mention it. The coordinating session was asked to put it on its checklist for the 0.7.1 release; for later releases the session that prepares one looks at
  PyPI by hand, repeats the measurement of `research.md`, and then removes or corrects the entry and the paragraph on the serve page and its mirror. A lower bound on h11 or uvicorn in the `serve` extra would
  be a dependency change and the user's decision.
- Scope addition (2026-12-23): `docs/site/protocols/serve.md` did not say that auth does not stop this, which stage 6 had found (F10) and this ticket had reported. The
  coordinating session decided to add it here; the user sees it at the merge.
