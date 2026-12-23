---
id: T-0063
title: Correct the closing record of epic 0002, what is left of K1 and who can use it
epic: 0000-maintenance
status: done
blocked_by: []
lightweight_reason: Records under .proj.* only. No change to cantus/, to a shipped page, to the CHANGELOG, or to a workflow, dependency, guard script or test, so stage 7 does not run.
---

## Context

T-0059 closed epic 0002 with two pull requests: #112 (head `98ecc62`, on `main` as `f260be5`) and #113 (head `5317c0a`, on `main` as `5363667`). The user asked for the second merge in T-0059's session on 2026-12-23: 「merge #113」.

Before that merge, a review of an earlier draft of this ticket and the coordinating session's check of #113 had found points that #113 does not have. The draft was meant to replace #113. After the merge the session told the
user what #113 left out:

> **你接受 K1 剩下的情形時，我漏講了一件事。** 我當時只說網頁可以利用這些情形，後來實測發現，同一個區域網路裡的人，或經由 tunnel 連進來的人，也做得到。
> - **前提不變：** 學生要自己在 `/channels/` 底下宣告路由，並寫了會改道的 middleware 或 route class。
> - **沒開 auth：** 三種情形都擋不住。
> - **開了 bearer auth：** 請求被改道到 Tool 時，沒有 token 的人會被擋下。改道到學生自己的路由時擋不住，除非那條路由也加上 `require_auth`。
>
> 如果這會改變你「也接受」的決定，請告訴我。

It went on: 「我建議把它縮成只含更正的 PR：只改紀錄、不改程式，合入前一樣會先問你。」, and its question was 「要把 T-0063 改成只含更正的 PR 嗎？」. The user: 「做更正 PR」. That orders this ticket. It is not recorded as an acceptance of the wider group of senders.

The third and fourth answers and their questions are quoted in T-0059's ticket. Two things are not. The message before the fourth question ended with 「不接受的話，就要開票修，epic 0002 會等那張票開出來才能關。」 And the coordinating session put forms (b) and (c) to the user in its own session on the same day, and relayed it:
「K1 剩下的這兩種情形也比照接受嗎（條件：serve 頁不再寫明這些風險時重新檢視）？」 — 「比照接受」.

**The fifth answer.** With the pull request open, the session put the wider group to the user. The user had first seen a table of four senders, then this correction of it:

> - **比照接受（我建議）**：條件相同，serve 頁不再寫明這些風險時就重新檢視。Epic 0002 維持關閉。
> - **開票修**：我提議立刻開票，epic 0002 帶著那張票維持關閉。你若希望先改回未關閉，等票開好再關，請直接說。
>
> | 來源 | 修正後的說法 |
> |---|---|
> | tunnel | 開了 bearer 時，只有 `allowed_hosts` 沒列出那個 tunnel 名稱，才算多出來的風險。已列出的話，本來就能直接呼叫，那是你已接受的 K10。 |
> | LAN | 不變：只有沒開 auth，而且你自己用 uvicorn 把 server 開在對外位址時才算。 |
> | 拿到有效 token 的網頁 | 除了 DNS rebinding，一般的外站網頁在你的程式會回應瀏覽器的 preflight 時也做得到。 |
> | WebSocket | 只量過 middleware 改寫到另一條 WebSocket 路由的情形。`require_auth` 用在 WebSocket 路由會直接出錯，不能拿來保護。 |
>
> 另外量到，如果 middleware 改寫到的那條路由接受 `OPTIONS`，瀏覽器的 preflight 本身就會執行它，開了 bearer 也一樣。
>
> 以上全部是在程式內模擬的，沒有用瀏覽器、真的 tunnel 或 LAN 測過。

「K1 漏講的四種來源要比照接受，並讓 epic 0002 維持關閉嗎？」 — 「比照接受」.

## Deliverable

- `OPEN-QUESTIONS.md`: OQ-026, what each form of K1's remainder skips and who can use it, and the two page sentences that its condition rests on; OQ-024, the count.
- `chain-analysis.md`, `retrospective.md`, the HTML report: the same corrections, which commits closed the epic, what about the closing is an inference, and where T-0054's wider text is.
- `reports/T-0063/`: `s3.py` and `s3.txt`, the three forms for six senders with controls, a preflight and a WebSocket; `stage6.md`.

Not here: T-0059's own records, which stay as merged. Two of its Comments are known to be stale: "before the merge" (third and fourth answers) is true of #113, not of #112; and "#112 was merged at `98ecc62`" names the head, the commit on `main`
is `f260be5`. Nor: the serve page (W-14 of the retrospective, undecided); the 17 process proposals; any code.

## Acceptance criteria

1. What the user was told, and when, is told apart from what was found later. Nothing they were not told is recorded as accepted.
2. Every statement on what a form lets through is backed by `s3.txt`, or marked as read.
3. The records say which head and which commit on `main` carry the closing, and mark the inference.
4. Only `.proj.*` changes; `verify-project.py` and the record tests pass.
5. Stage 8: the HTML report is read in a browser.

## 給使用者（zh-TW）

Epic 0002 已隨 #113 關閉，這張票只更正紀錄，不改程式：

- **範圍變窄，已告訴過你**：K1 剩下的情形跳過的是 server 自己的檢查。你的路由若自己加了 `require_auth`，開了 auth 時仍然擋得住沒有 token 的人。
- **範圍變寬，已告訴過你**：不只網頁，從 tunnel 或 LAN 進來的人也能利用。
- **上一點說得太寬的地方**：LAN 只在你自己把沒開 auth 的 server 開在對外位址時才算數；`cantus serve` 不會這樣啟動，但自己用 uvicorn 時沒有東西會擋。開了 bearer 時，LAN 的人沒有多得到什麼；tunnel 的人則有，除非 `allowed_hosts` 已列出那個 tunnel 的名稱（那是你已接受的 K10）。
- **範圍變寬，隨這個 PR 才告訴你**：DNS rebinding 的網頁若拿到有效 token，經改寫後可以執行 Tool 和加了 `require_auth` 的路由（直接呼叫是 400 或 403）；一般的外站網頁只有在你自己的程式回應 preflight 時才做得到。middleware 把 WebSocket 連線改寫到你的另一條 WebSocket 路由時，網頁和 tunnel 來的人開了 bearer 也讀得到，而 `require_auth` 不能用在 WebSocket。
- **你已接受上面變寬的來源**：2026-12-23 你回答「比照接受」，條件相同，epic 0002 維持關閉。
- 「關閉的決定在你知道三種寫法之後仍然成立」當時是推論，紀錄裡已標明；你的第五次回答已明確同意維持關閉。
- 待你決定、不擋發版：要不要在 serve 頁加一句，說明這時只剩路由自己的 `require_auth` 有效（W-14）。

## Comments

- Stages 1 and 4 (2026-12-23): the user's 「做更正 PR」 and the coordinating session's list of six points, instead of a new interview (how precise 「擋不住」 is; form (a) with a token; which head and which commit; the closing word as an inference; `review.md` has no exception clause; leave `serve.md` alone and quote its two sentences). The stage-4 challenger (`claude-opus-5-6`, `xhigh`, 2.1.354) ran late, after the stage-6 review had pointed out that no rule exempts the ticket: conditional; `stage6.md` has its points.
  The user approves the pull request, not the ticket by itself.
- Stage 5 (2026-12-23): no test code changes, so there is no table to approve (`workflow.md`, lightweight path). "check" is an existing or one-off check outside R, G and P.

  | Kind | Seam | Test intent | Scope | Acceptance criterion | Boundary conditions |
  |---|---|---|---|---|---|
  | check (existing) | `verify-project.py`, `tests/test_collaboration_workflow.py`, `tests/test_check_no_dev_paths.py`, `tests/test_rename_sweep.py` | the records keep their form | repository | AC 4 | says nothing about the content |
  | check (one-off) | `git diff --name-only` against `main` | only `.proj.*` | branch | AC 4 | – |
  | check (one-off) | `reports/T-0063/s3.py` | what each form lets through | six senders, auth `none` and `bearer` | AC 2 | in process, FastAPI 0.168.4; no browser, no real tunnel |
  | P | the records | against the quotations, `s3.txt` and each other | the diff | AC 1, AC 2, AC 3 | judged at stage 6 |

- Coverage report (2026-12-23).

  | Seam | Tests | Measured coverage | Acceptance criterion | Uncovered, and why |
  |---|---|---|---|---|
  | record form, paths | the first two checks | pass; only `.proj.*` | AC 4 | – |
  | K1's remainder | `s3.py` | sixteen cases with six senders each, two preflights, eight WebSocket cases, and the eighteen lines added after the check of the pull request | AC 2 | a header rewritten, a nested router class, older FastAPI: read only; (c) for a WebSocket, a browser, a real tunnel or LAN: not run |
  | content | one stage-6 review, both axes, and the challenger | `reports/T-0063/stage6.md` | AC 1, AC 2, AC 3 | the fixes after them were checked by the coordinating session at `d961dce`; the fixes after that check were not |

- Stage 8 (2026-12-23), in Chromium 156 on the working tree that became this commit: the HTML report shows the opening and the decisions; no sideways scroll, no external request.
  The sentences changed after the check of `d961dce` were checked in the file, not on screen.
