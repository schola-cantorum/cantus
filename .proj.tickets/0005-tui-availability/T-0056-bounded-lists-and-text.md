---
id: T-0056
title: Long lists, repeated values and long text stay bounded on screen
epic: 0005-tui-availability
status: processing
blocked_by: [T-0051]
---

## Context

User story 4 and AC-11, AC-12: an answer within 1 MiB can still freeze the screen, through very many rows,
through values that the dataflow repeats on every line, and through characters that grow when they are
escaped. Shared rules: `.proj.specs/0005-tui-availability/ticket-rules.md`.

## Deliverable

Whatever an answer of up to 1 MiB holds, every pane draws within the 1 s that M4 promises, and says when
it left something out.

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
