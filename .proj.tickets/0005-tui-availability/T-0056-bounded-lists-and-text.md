---
id: T-0056
title: Long lists, repeated values and long text stay bounded on screen
epic: 0005-tui-availability
status: done
blocked_by: [T-0051]
---

## Context

User story 4 and AC-11, AC-12: an answer within 1 MiB can still freeze the screen, through very many rows,
through values that the dataflow repeats on every line, and through characters that grow when they are
escaped. Shared rules: `.proj.specs/0005-tui-availability/ticket-rules.md`.

## Deliverable

Whatever an answer of up to 1 MiB holds, every pane draws a limited amount, and says when it left something out.
M4's 1 s is not shown here: the plan, "The 1 s", says what was measured, and since 2026-12-23 T-0049 has to show it (the
user's decision, in T-0049's criteria).

## Acceptance criteria

- AC-11 (TR-44 to TR-48, TR-77) and AC-12 (TR-49 to TR-52, TR-78 to TR-81), and the notices half of TR-20.
- **Edges too** (C2-2): no index is keyed by an integer the server chose; 30,000 edges with colliding
  `source`, and with colliding `target`, take less than 1 s.
- **A limit on the text one pane draws** (R2-4, user decision): for every pane, Permissions and Health
  included, and for table cells. What is over it is not drawn, and a notice says so. The number, where the
  cut falls and the notice's words are measured with values that grow when escaped (U+007F in a table cell,
  in `auth_mode`, in `gated_routes`, and in a trace), pass the `harness-challenger` gate and go to the user in
  the test plan. TR-52 is read with this exception.
- An empty graph after a long one leaves the plain title (C2-3).
- The three speed rows are the best of three runs without coverage (V2-17).
- The borders belong to the panes themselves, so that a pane used in another app shows its notice; the
  contract list says that the pane manages its title (R2-8).
- The TUI page and its mirror: 1000 rows or lines, `· N hidden`, the text limit, `p` to read a long list, and
  that Tools shows the first 1000 (TR-58, TR-59).

## Review findings carried

R2-4, C2-2, V2-1 (part) (P1); C2-3 (part), V2-17, R2-8 (P2).

## Stage 8

The rest of TR-63: `tiny`, `product`, `label`, `collide`, `wide`, `wide-inspector`, `wide-cell`, and `wide-cell` with U+007F, each with a
text that shows that its data was drawn; `control`.

## 給使用者（zh-TW）

回應就算在 1 MiB 以內，仍可能讓畫面卡住好幾秒：清單太長、dataflow 把同一個長名稱重印上千次，或塞滿會變成四倍長的
控制字元。做完後每個清單最多顯示 1000 筆，重複的長名稱會截短，每個分頁能畫的字數也有上限，沒顯示的部分會在標題旁
說明。字數上限的實際數字會先量測，再放進測試計畫給你核准。

## Comments

- 2026-12-23: test plan with the measured limits of R2-4, **every departure from the frozen spec** (AC-11, AC-12, TR-44 to TR-46, TR-49 to
  TR-52, TR-78 among them) and both challenges:
  `.proj.specs/0005-tui-availability/reports/T-0056/test-plan.md`. **The user approved the four limits on 2026-12-23** (「核准
  50,000」), and later that day the departures that had not been named to them before (「核准其餘偏離」), so all of them are approved. The rest was adopted under their
  delegation of 2026-12-22. Merging needs an approval of its own.
- Contract items for T-0057 (ticket-rules, section 2):
  - **Every pane** draws at most 1000 rows or lines and 50,000 characters as shown (up to 600 more in Permissions and the Inspector, for the lines above the routes and the trace, and the line `… N more not shown`); whole rows, lines or `gated_routes` after that are hidden. Its title,
    in the top border, then ends with ` · N hidden`, or with ` · long text cut` when a value was cut or argument names were left out.
  - One value has at most 500 characters and then `…`; 80 for the two values of a dataflow edge and for `source` and `status` in the
    Inspector's header; 24 for the version, `auth_mode` and queue depth in Health. The argument names of a Tool end with `, …`
    after the last whole name that fits, and `gated_routes` too.
  - `format_replay` and `format_dataflow` return at most 1001 lines, the last being `… N more not shown`, and at most 50,000 characters before it.
    `format_step` cuts each value at 500, `format_inspector_header` at 80. Text that a caller wants whole is no longer in them.
  - A pane sets its `border_title` at every update, from its class's `BORDER_TITLE`. A subclass, or an app, that sets `border_title` once loses it at the next
    update; it sets `BORDER_TITLE` instead. `BORDER_TITLE = ""` gives the bare notice.
  - All seven panes bring a round border in their `DEFAULT_CSS`; Tools, Permissions, Dataflow and Inspector had none in `cantus tui`, and the
    others had none in another app. A pane is two columns and two rows smaller inside: a style such as `max-height: 5` now shows three. With `border: none` the notice is not drawn.
  - `body` of a text pane is the text as drawn, so it is limited too, and `row_count` and `get_row_at` of Tools and Queue know the drawn rows only. The lines above a trace or the routes
    do not count to the 50,000.
  - `update_sessions`, `update_tools` and `update_queues` call the pane's own `mark_malformed()` for what is no list; an override of it runs there too.
  - Two sentences of the 0.7.1 migration guide are no longer complete: the helpers do not return the whole text, and `current_run_id()` and `current_session()` find a run among the
    drawn rows only.
  - `CantusTUI.CSS` no longer holds the borders of `#sessions`, `#queue` and `#health`.
  - The rows of Sessions are those drawn: its cursor stops at the last of them. A selected run past them is no longer found after a refresh; the cursor goes to the first row (T-0055 completes TR-38).
  - The deprecated names `SkillsPane` and `update_skills` get all of this, with the title `Tools`.
- 2026-12-23, stage 5 coverage report.

  | Seam | Tests | Measured coverage | Acceptance criterion | Uncovered, and why |
  |---|---|---|---|---|
  | panes and `CantusTUI` through the pilot, format helpers; rows 1 to 20 | 68 cases in `tests/tui/test_bounds.py`, about 30 s. The first version of the file was red before the change; the final one, run on the code of `60371a8` by the outside check, has 40 failures, one at least for every R row (the outside check counted 46 with the six tests that came after it) | `tests/tui` as a whole: `_text.py` 100 %, `widgets.py` 98 % of lines and branches (this file alone: 96 % and 93 %). 48 mutations, named with their result in `reports/T-0056/mutations.txt`, all caught | AC-11, AC-12, the notices of AC-05 (TR-20), R2-4, C2-2, C2-3, V2-17, R2-8 | in `widgets.py` the deprecated names, which other tests cover |
  | pages, rows 21 and 22 | 3 cases in `tests/docs/test_tui_page.py`, written after the page and seen to fail on the pages of `60371a8`; the prose was judged by reviewers, the `curl` command was run against `bearer` and `api-key` servers | - | AC-15 (TR-58, TR-59) | PowerShell |
  | full suite | 3522 passed, 3 skipped (Python 3.13), on `3299697`, with `main` (T-0042, T-0061) in it. Before that merge: 3029 passed on `b3a4000`; after it only pages, one test and records changed, and `tests/tui` and `tests/docs` passed again | - | - | - |

- Stage 6: `reports/T-0056/stage6.md`: two axes, three delta reviews and two attacks. Stage 7: `review/security-T-0056.md`; two findings over the threshold, both
  introduced or left open here and fixed here.
- **Stage 8**, on a wheel built from `bda3e0e`, with the harness of T-0051 (`reports/T-0056/stage8/`): `control`, `real-server`, `tiny`, `product`, `label`, `collide`,
  `wide`, `wide-inspector`, `wide-cell` and the new `wide-cell-del`, `wide-text`, `wide-permissions` and `many-cells` pass; the slowest key took 0.42 s in the first run, and 0.50 s in the second, on a machine
  with other work. On the baseline
  `e4d6957` the five `wide` ones that were run fail. Not verified on other terminals or systems.
- **For T-0049 and T-0055:** with the cursor on another row than the first, one refresh asks for the trace three times and draws it three times (up to
  0.69 s of standstill in all on an idle M1 for the slowest answer in `measure.py`, 0.91 to 1.84 s with other work running). **After `r` a key can take over 1 s** (20 of 25 on a quiet M1): the plan says why, and T-0049 has it as a criterion. **For T-0053:** "any answer" holds only together with its limit of 1 MiB.
- **Merged on 2026-12-24** as `8ac8e1a`, by squash, https://github.com/schola-cantorum/cantus/pull/102; same tree as its head `996ba64`. The user: 「核准合入 #102」, as T-0049's Comments quote it; it names the merge only. Added at the epic's close-out, 2026-12-27, from GitHub.
- 2026-12-27, **the user accepts** that `wide-permissions` went over 1 s twice (1.02 s here, 1.41 s in T-0053's record) with other work on the machine; by `ticket-rules.md`, section 3, both count as failures. The last run took 0.43 s. The question did not name the later comparison under deliberate load (`reports/T-0053/stage8/wide-permissions-compared.txt`): beside five busy programs 1.25 s at most with T-0053 and 1.78 s without; beside three other TUIs one run of 1.72 s with it and 0.50 s at most without. The first points to the machine, the second does not decide it. Asked with four others at the close-out of the epic: Question: 「Epic 0005 的八項收尾決定都照建議嗎？」, below a table of the eight with a recommendation, a reason and what happens without a decision. Answer: 「都照建議」 (2026-12-27, in the close-out's session). The row said only 「五件由 session 決定、沒單獨問過使用者的事（列在報告）」; this item was named in the evidence report alone.
