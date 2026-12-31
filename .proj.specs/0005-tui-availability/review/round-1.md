# Adversarial review, round 1: epic 0005 (TUI availability)

## Snapshot

- Branch `specs/0005-tui-availability`, HEAD `81298079f64bb2700391b9a5abca82cfd0d10cba`, working tree
  clean at dispatch and after all four results (checked by the parent).
- Frozen prompt `review/prompt.md`, SHA-256 `55afd9ab34347edef548fda7cd0e4473c876500d608b2282a151d660ddb63c45`.
- Launch: four new `harness-reviewer` invocations through Claude Code's Agent tool on 2026-12-22, one
  axis each, none resumed or forked, `model: opus` passed at dispatch. The transcripts record
  `claude-opus-5-6` for every turn of all four (the role file on this branch still names
  `claude-opus-5-5`). The dispatch carried the axis, round, commit, paths, prompt hash and the folder
  of the installed libraries.
- Tools: Read, Glob, Grep. Reviewers 2 and 4 each tried `Bash` with a no-op command, which the host
  refused. The host injects project and user instructions and memory into reviewers (OQ-021).
- Input hashes were the same before dispatch and after the last result:

| File | SHA-256 |
|---|---|
| `.proj.specs/0005-tui-availability/spec.en.md` | `57fc93b95fc599c72b31644e4bc3164f550acc785184182d9c0ffa8ebc550bec` |
| `.proj.specs/0005-tui-availability/traceability.md` | `ff050f3f0ea03d495eb8d0283aad55160845a7a1a46e2db9668fca6dfb98de4e` |
| `.proj.specs/0005-tui-availability/requirement.md` | `785386e3cba3ecfb376351b5a3316ecdcdfa2cd4c2409605bf6630c22d573a79` |
| `.proj.specs/0005-tui-availability/reports/tunnel-probe/README.md` | `48ba16503b21c02a3ef4f1c0f1c6f0d31df55f6230737668386b2beeb148d2b1` |
| `.proj.specs/0005-tui-availability/reports/stage8-probe/README.md` | `78fb3af580e92d4bfc5e53827c7747439b6daf3719c8d4b5dedea60f611df5ef` |
| `.proj.specs/0005-tui-availability/reports/stage8-probe/run.py` | `a11e1f67e03bd2a7ac3a5acfbde72470f6e14271d10fddbb6cb71c43c62e9a38` |
| `.proj.specs/0005-tui-availability/reports/stage8-probe/server.py` | `644f4ecd482763ea71e2f2b0ddd620218ba9f8a2550e0b8725fe4d3643150595` |
| `.proj.specs/0005-tui-availability/reports/stage8-probe/run.txt` | `eb67c76d75d9cd5dff91e82124c924f98a765f6ec2cd6b5080f7848696b459e9` |
| `AGENTS.md` | `2c28cc9e70c11811ee10c25745ebd3b439d7b998a372f843fc74957dd60bde98` |
| `CONTEXT.md` | `4065017816f32908064873832e59c90ca65fef484b899bf4c94ec7da86f0487e` |
| `docs/adr/0018-stage-8-runs-the-real-process.md` | `edbb132d4ae04e154212abccc2343a7c6371d979ae0a5279910187066d26d4a0` |
| `docs/adr/0013-release-gate.md` | `513242edfb0a9838472bb7809a179640ca6e62a095453d43accb3bf585bb015a` |
| `docs/adr/0003-documentation-code-blocks-run-in-ci.md` | `ec7b7ac05b73e1c385d8873072615119658fa643918287b487ae63539315ed52` |
| `docs/agents/review.md` | `da9d6b1374ac0a86b463c7d0b1dd2d495a4e8a7f2eb1d63502dbfdb195a0f437` |
| `docs/agents/workflow.md` | `3f26d84e97966ae04edc3181b38287d4f131ab6569b52d44cbde38dfe78c2f35` |
| `.proj.specs/0002-serve-hardening/spec.en.md` | `7bcccef65bbc93a7b67d4368b8d49cfd8089b383cb983e9255020fd66fca745f` |
| `.proj.specs/0002-serve-hardening/review/security-T-0041.md` | `9b2ab7a575f515075770de51c947993aaefc3fd10888c97befa2e3588be151f3` |
| `cantus/tui/client.py` | `7130e0dc9ea4b1d93fae0378d2d712130d608233c0b5cfbb43656a2c5f1e8421` |
| `cantus/tui/app.py` | `96533b6ba726e122c142cdd494ba62740a47e58ab8d677f09d4c4db07dbebb06` |
| `cantus/tui/widgets.py` | `a181f24592266fd510dc963d4e5b95aa69b605e872588586526dee33a2804951` |
| `cantus/tui/_text.py` | `bb02bf3d894008feb65d57860bfc8a635a26ff4308bd2daa6e09a155ab9e1ba2` |
| `cantus/serve/introspection.py` | `f606e326ab50176d749900a0ffa735928e74d3dde6490c8bb93f3c5935c944eb` |
| `tests/tui/test_client.py` | `542aa73bf3305cbf7d52858ebb87a1dce83aa709edf3c791e8e70d0e98b51b38` |
| `tests/tui/test_app.py` | `a4354d0ca929ffcb347e61f1aacd5fc33a31e5d04b91a2dc3490952bbfb1adde` |
| `tests/tui/test_failed_answers.py` | `28c911a4d07a11bc501c27f58c33258493c86348eec740ba6d4badeb51e0a52b` |
| `tests/tui/test_malformed_data.py` | `b0255cab2e74929d4800dfd5d39285b46e93dc728ddf86ae1df23250b894b2a7` |
| `tests/docs/test_tui_page.py` | `df4c915a5295aff2ad889a14ca0de6ff59ac10eb4c6f9e1ab3db53a3bf804f90` |
| `docs/site/tui.md` | `e9d781e63851e8dbd8599dc1a3d1fca4f452033b3141c075af3ee6c43a501279` |
| `pyproject.toml` | `e2281d2200eb1b7286776364122409880d27613225acb08591f5152af9754883` |

## Result

All four axes are complete. **P0 remains, so round 1 does not pass**: the spec is revised and round 2
runs with four new reviewers and the same prompt.

| Axis | P0 | P1 | P2 |
|---|---|---|---|
| 1 Completeness (C) | 1 | 5 | 12 |
| 2 Verifiability (V) | 0 | 7 | 12 |
| 3 Contract conflict (K) | 0 | 3 | 8 |
| 4 Red team (R) | 1 | 5 | 17 |
| **Total** | **2** | **20** | **49** |

Ids below are the axis letter and the report's own number. After merging duplicates there is one P0
and there are 15 P1 subjects.

## What the parent checked

Run on the baseline build, Python 3.13, unless stated. "Read" means the cited lines were not executed.

| Subject | Findings | Result |
|---|---|---|
| **P0: one label times 1000 edges** | C1, R1 | **Confirmed**, at a tenth of the size: a 0.11 MB body with a 90 kB label and 999 edges gives 1000 lines and 90 MB. At 1 MiB that is about 900 MB |
| Notice out of sight | C2, V3 | **Confirmed, and wider than reported.** Dataflow, Inspector and Tools are as high as their content (1001 to 1003 rows) and the screen scrolls. Tab, End, PageDown, Ctrl+End and Down did not scroll it. The bottom border of Tools is off screen too, so S2's reason ("visible without scrolling") was wrong for Tools; it holds for Sessions |
| Colliding integer ids | R3 | **Confirmed**: 0.04, 0.12, 0.44 s for 2000, 4000, 8000 nodes, against 0.04 s for 8000 ordinary ids; quadratic |
| Cookies pile up | R2 | **Confirmed**: 3500 per answer are kept; the 12th request took 0.17 s against 0.03 s |
| One-byte chunks | C5, R4 | **Partly**: 1 MiB took 4.8 s, the loop ran 143 times with gaps up to 0.05 s. The delay of a key in the real app was not measured |
| `q` while a host name is being resolved | R6 | **Confirmed** with plain asyncio and httpx: the request was cancelled after 0.5 s, the process ended after 6.4 s, when the resolver returned |
| Token printed in a crash | C15, R7 | **Confirmed** for a token with a non-ASCII character: `cantus tui` crashes at startup and prints it. Older than this epic; corrects C8 of `security-T-0041.md`. The sending path is read, not run |
| Exit status after a crash | C14, R9 | **Confirmed**: the same crash exits with status 0 |
| Focus after Enter | V4 | **Confirmed**: focus is lost; `1` then Down does not move the cursor |
| Probe's `highlight` is vacuous | V1 | **Confirmed** from `run.txt`: r1 was never asked for |
| Tests that TR-36 changes, missing contract items | C3, V7, K1, K2 | Read: `tests/tui/test_malformed_data.py:239` and `:247` assert the old cursor rule |

Everything else is recorded as reported and not checked by the parent.

## Dispositions

The user approved the proposed dispositions of the P0 and the P1 subjects on 2026-12-22 (「照建議修改」), after
seeing them as a table. The P2 dispositions are the main session's; those marked **not taken** are
shown to the user. TR and AC numbers are those of the revised files.

| Finding | Disposition |
|---|---|
| **P0** C1, R1 | the two values of an edge line are cut to 80 characters (§2.3, TR-78, TR-79). The self-check found the same product for the edge's own label: 0.03 MB gave 10 MB and a freeze of 2.6 s; covered by the same rule |
| C2, V3 | notice beside the title in the top border; seen at 140×40 and 80×24 (TR-77); scrolling by key is out of scope |
| C3, V7, K1, K2 | contract list extended to twelve items; the cursor tests are named |
| C4, R15 | the header shows the row under the cursor (TR-76). A trace answered while the run was still running is stale until the next refresh, or `r` when paused: accepted |
| C5, R4 | measured in the real TUI: 0.45 s with 1-byte chunks, 0.25 s with endless 1xx answers; no extra limit, both are stage-8 scenarios (TR-63) |
| C6 | TR-37, TR-38, TR-41, TR-42 |
| V1, V6 | harness: the TUI is paused before a key whose request is measured, the log is kept, `VACUOUS` is printed; baseline rerun |
| V2 | a missing text is a failure; only the control and the server's log decide "not verified" |
| V4 | AC-07, TR-24 |
| V5 | one run that worked and one that failed; texts per tab (TR-67) |
| K3 | TR-59 |
| R2 | no cookies are kept (TR-71) |
| R3 | the index does not hash the server's integers (TR-80) |
| R6 | known limit, stated on the page (TR-58) |
| R7, C15, R8 | an unusable token is refused early; exceptions leave the client without library frames (TR-56, TR-82) |
| C7 | 49 pairs (TR-19) |
| C8 | TR-72 |
| C9, R16 | clicks defined (§1, TR-32, TR-75) |
| C10, R23 | TR-45 |
| C11 | TR-22, TR-73; the other panes keep the 0.7.1 texts. Other words for "not yet connected" there: **not taken**, 0.7.1 shows the same |
| C12, R18 | TR-68 to TR-70 |
| C13 | TR-53 (`ctrl+q`), TR-54. An injected client that ignores cancellation at `q`: **not taken**, it is that client's fault |
| C14, R9 | TR-55, TR-83 |
| C16 | TR-81 |
| C17, K4 | TR-59 |
| C18 | anyio: TR-84; repeated `identity`: TR-16; narrow terminal: TR-77. Scrolling back at each poll: **not taken**, older; the page advises `p` |
| V8 | 6.5 s after the request (AC-17); 1 s for the close (TR-54); "at once" defined |
| V9 | T fixed at 2 s and 4 s |
| V10 | short token, wide output, a control that must print it, injection points named (TR-56) |
| V11 | the history is searched; `bad-token` on the baseline shows that a traceback is found |
| V12 | four `quit-` scenarios on both Pythons |
| V13 | `real-server` ran on the baseline |
| V14 | one wording, for the captured screens |
| V15 | TR-57 says which lines and what advice |
| V16 | AC-16 |
| V17 | TR-25, TR-29 |
| V18 | versions and the CI runner named |
| V19 | AC-06, AC-07, AC-09, AC-11 |
| K5 | departures from M1, D5, M7 and M8 are listed in the spec |
| K6 | `ConnectTimeout: ` (§2.1) |
| K7 | TR-60 names the test that covers the page |
| K8 | the departure from ADR-0018 is stated; commit and screens are recorded |
| K9 | bind check and stray list in the harness |
| K10 | the per-pane backstop stays and is named |
| K11 | wording corrected in all three places |
| R5 | measured: 0.8 s, and 320 MB after eight pages; recorded as a known limit and a stage-8 scenario. A cut for wide cells: **not taken**, E9's decision is the user's |
| R10 | the callback may read the method and keeps nothing |
| R11 | own worker groups, cancelled counts as ended (TR-26, TR-74) |
| R12 | stated in the contract section; a warning in the TUI: **not taken** |
| R13, R14, R17, R19, R20, R21 | recorded as accepted consequences, **no change of behaviour** |
| R22 | `cantus serve` keeps 100 runs, so the page's sentence stays true; **not taken** |

## The reports, as returned

Only headings are demoted and absolute paths shortened to `<repo>` and `<env>`.

### Axis 1: Completeness (C)

#### Epic 0005 規格對抗式審查：軸 1（Completeness），Round 1

封包 commit：`81298079f64bb2700391b9a5abca82cfd0d10cba`。我沒有 shell，所以 commit 與 prompt 的 SHA-256 都未自行驗證，以派遣訊息為準。所有路徑都從 `<repo>` 讀取。以下全部是讀文件與程式碼的推論，沒有執行任何程式。

##### 1. Inputs read

| # | 檔案 | 狀態 |
|---|---|---|
| 1–8 | `spec.en.md`、`traceability.md`、`requirement.md`、tunnel-probe `README.md`、stage8-probe 的 `README.md`／`run.py`／`server.py`／`run.txt` | read |
| 9–15 | `AGENTS.md`、`CONTEXT.md`、ADR-0018、ADR-0013、ADR-0003、`docs/agents/review.md`、`docs/agents/workflow.md` | read |
| 16 | `0002-serve-hardening/spec.en.md` | read（封包指定的 AC-10、AC-16、TUI decision，以搜尋擷取段落） |
| 17 | `0002-serve-hardening/review/security-T-0041.md` | read |
| 18–22 | `cantus/tui/{client,app,widgets,_text}.py`、`cantus/serve/introspection.py` | read |
| 23–27 | `tests/tui/{test_client,test_app,test_failed_answers,test_malformed_data}.py`、`tests/docs/test_tui_page.py` | read |
| 28–29 | `docs/site/tui.md`、`pyproject.toml` | read |

額外讀取：
- repo 內：`review/prompt.md`、`docs/agents/runtime.md`、`cantus/tui/__init__.py`、`cantus/cli.py`（160–199、470–509）、`docs/site/zh-tw/tui.md`（40–74）
- 已安裝原始碼的片段：Textual 8.2.8（`app.py`、`screen.py`、`containers.py`、`widgets/_data_table.py`、`_tabbed_content.py`、`_content_switcher.py`）、httpx 0.29.0（`_models.py`、`_client.py`）、httpcore 1.0.9（`_async/http11.py`、`_async/http_proxy.py`）

##### 2. Completion status

`complete`

##### 3. Findings

共 18 項：P0 1 項，P1 5 項，P2 12 項。

###### F1. 「長 label × 被 1000 行重複引用」沒有列，且照規格實作時輸出仍無上限（P0，信心 high）
- **位置：** `traceability.md` TR-50、TR-51、TR-52；`spec.en.md:105-107`（AC-12）。
- **違反：** `requirement.md:10-11`（memory and drawing stay bounded）、D5（`:47-48`，1000 行「also bounds E5」）、M4（`:64-66`，D2–D5 內任何 server 都要 1 秒內反應）。
- **證據：**
  - `format_dataflow` 的每一條 edge 都會印出目標節點的完整 label（`widgets.py:126`、`:140-143`）。
  - 例子：1 個節點 `{"id":"a","label":"x"×900,000}`，加 999 條 `{"source":"a","target":"a"}`。body 約 0.93 MB，低於 1 MiB。
  - TR-50 要求「0.7.1 輸出的前 1000 行」，TR-52 與 AC-12 要求「No single value is shortened」。合起來的輸出是 1000 行 × 900 kB，約 900 MB。
  - E9 只量過單一值出現一次；TR-51 的節點沒有 label。這個乘積沒有任何列。
- **影響：** AC-12 規定的輸出與 Goal／M4 無法同時成立，E5 那類乘積放大（N2）換一個維度後仍然存在，可能耗盡記憶體。要修必須改規格，例如目標 label 設上限、限制總字元數，或 edge 只印 id。
- **評級理由：** 每一條 AC 單獨看都做得到，但照著做就達不到需求，所以要求 P0。

###### F2. 文字 pane 的 notice 在畫面上看不看得到，沒有列（P1，信心：看不到第一頁 high；鍵盤捲不到 medium-high）
- **位置：** TR-49、TR-50、TR-63；AC-12、AC-18（`spec.en.md:140-143`）。
- **證據：**
  - Dataflow 與 Inspector 的 notice 是第 1001 行。終端機是 140×40，harness 只擷取可見畫面（`run.py:48-49`），也沒有捲動步驟。
  - `TabPane`、`TabbedContent`、`ContentSwitcher` 都是 `height: auto`，捲動的是 `Screen`。`Screen.BINDINGS`（`screen.py:269-273`）與 `App.BINDINGS`（`app.py:454-464`）都沒有 down／end／pagedown，這些綁定只在 `ScrollableContainer`。`DataflowPane` 是 `Static`。因此用鍵盤似乎捲不到，只能用滑鼠滾輪。
  - Tools pane 的 DataTable 也是 `height: auto; max-height: 100%`，父層高度又是 auto。它的底部邊框在 1000 列時是否在畫面內，沒有列確認（這一點信心 low）。
- **影響：** TR-63 要求 `product`「show their notice」。照現有 harness 等待，notice 永遠不會出現；依規格的 vacuity 規則（`spec.en.md:133-134`），AC-18 只能記為 not verified。User story 4 對鍵盤使用者也不成立。
- **缺的組合：** {文字 pane、Tools pane} × {notice 位置} × {可見／可到達}。

###### F3. TR-36 改變游標行為，但沒列入 Contract surface，也與「其他既有斷言不必改」矛盾（P1，信心 high）
- **位置：** TR-36、TR-61；`spec.en.md:177-193`、`:206-207`。
- **證據：**
  - `tests/tui/test_malformed_data.py:239` 斷言重複 id 刷新後 `cursor_row == 1`（第一個同 id 的列），`:247` 斷言空字串 id 時 `== 3`。依 TR-36，結果會是 2 和 4。
  - 這兩處依賴的是游標保留規則，不屬於契約清單的 item 4 或 5。
  - 清單也沒有寫「refresh 進行中呼叫 `action_refresh` 會被丟掉、完全不送請求」（TR-25），item 4 只說它提早返回。
- **影響：** TR-61／AC-16 只要求 migration guide 列出清單上的項目，因此這兩個公開行為變更會漏掉。

###### F4. 「同一個 run 的 session 資料改變」時 Inspector header 要顯示什麼，沒有列（P1，信心 high）
- **位置：** TR-33、TR-34、TR-36。
- **證據：** 0.7.1 每次刷新都用最新的 session 重畫 header，內含 `source` 與 `status`（`app.py:226-236`）。新設計讓 Inspector request 跨越 refresh 存活（TR-34），但以下情況都沒有定義：
  - 載入期間 `running` 變成 `completed`，header 是否更新。
  - 晚到的答案要配送出當時的 session，還是目前的 session。
  - 重複 id 時，同一 index 換成 id 相同、`source` 不同的 run。TR-36 說游標不動，TR-34 說沿用原請求，結果可能把 A 的 `source` 或 trace 掛在 B 之下。TR-31 只涵蓋使用者選取，不涵蓋 rebuild。
- **影響：** 可能破壞「哪一個 run 正被閱讀」這個受保護的性質（`spec.en.md:244-245`）。

###### F5. body limit 內的「極小 chunk」沒有列（P1，信心：缺列 high；凍結程度 low-medium）
- **位置：** TR-03、TR-09、TR-10、TR-63（宣稱是「largest and densest accepted answers」）；Body limit 的定義（`traceability.md:16`，不計 chunk framing）。
- **證據：**
  - 1 MiB 的 body 以 1-byte chunk 送出，會產生約 100 萬個 h11 event，實際傳輸約 6 MB。
  - httpcore 每次讀 64 KiB（`http11.py:44`、`:209-236`），大約一萬個 event 會在沒有網路 await 的情況下連續處理，佔住 event loop。
  - TR-10 只寫「chunked」，沒有 chunk 大小邊界；stage 8 的 server 一律用 `Content-Length`（`server.py:69`）。
- **影響：** M4 要求的是「Against any server within D2–D5」，這一類完全沒量過。建議加一列與一個 stage-8 scenario，或先量一次。

###### F6. rebuild／首次載入 × 落到「沒有可用 id 的列」沒有列，且 TR-38、TR-41 的字面結果與 AC-10 不符（P1，信心 high）
- **位置：** TR-36 至 TR-38、TR-41、TR-42；AC-10。
- **證據：**
  - TR-38 一律要求第一列顯示 `(loading…)` 並送一個請求，TR-41 對首次載入也是。若該列沒有可用 id，AC-10 要的是 `?` 且不送請求。TR-42 的 type 是 selection，而 §1 明說 rebuild「Never a selection」，所以 TR-42 不適用。
  - 原列沒有可用 id、rebuild 後同一 index 變成有可用 id：TR-36 只涵蓋「same id」或「neither」；TR-37、TR-38 都以「the old id」為前提。游標去留、是否顯示 `(loading…)`、是否送請求，都沒有答案。
- **影響：** 兩個實作者會做出不同行為。

###### F7. TR-19 的 25 組不是完整的結果交叉（P2，信心 high）
- **位置：** TR-19；AC-05。
- **證據：** 每個端點實際有七種結果，除了 TR-19 的五種，還有 `answered HTTP …` 與 `sent an invalid response`（`app.py:55-61`）。既有測試只交叉舊結果（`test_failed_answers.py:53-68`）。{refused、invalid} × {timed out、too large、compressed}，兩個方向共 12 組沒有列。
- **影響：** 例如 `/health` 回 401、`/introspection` 逾時，沒有驗收依據。

###### F8. `TOO_LARGE`／`COMPRESSED` 的 `status` 沒有與 pane 文字交叉（P2，信心 high）
- **位置：** TR-19、TR-21，對照 TR-14、TR-17。
- **證據：** 現行 `_problem` 與 `_trace_problem` 依 `status` 分支（`app.py:59-61`、`:70-74`）。status 200 會畫成 `sent an invalid response` 或 `?`；status 500 會畫成 `answered response too large`。列中沒有要求以 200、401、404、500 各測一次。
- **影響：** 只修 200 的實作仍會通過 TR-19 與 TR-21。

###### F9. 滑鼠點擊的選取沒有列（P2，信心 high）
- **位置：** §1 Selection 的定義（「or Enter, or a click, on the row it is on」）；TR-30、TR-32 只寫游標移動與 Enter。
- **證據：** Textual 8.2.8 的 `_on_click`（`_data_table.py:2694-2702`）只有在點到同一個 cell 座標時才送 `RowSelected`。點同一列的另一欄，會對同一列再送一次 `RowHighlighted`（`:1202-1204`），沒有 `RowSelected`；點另一列也只有 highlight。
- **影響：** 是否送一個新請求、是否開 Inspector 分頁、是否保留內容（TR-40），四種點擊都沒有定義：同一格、同列異欄、異列、標題列。

###### F10. notice 清除缺「不是 list」與 `mark_malformed` 兩個邊界（P2，信心 high）
- **位置：** TR-45、TR-47。
- **證據：** 上次超過 1000 列、這次收到非 list（`widgets.py:196-198`），或繪製例外走 `mark_malformed`（`:244-248`、`:293-296`、`:336-339`）時，沒有列要求移除舊 notice。TR-45 只寫「a refresh within it」。
- **影響：** 可能出現一列 `?` 配上 `… 499000 more not shown`。

###### F11. 啟動期間其他 pane，以及啟動即失敗的情況沒有列（P2，信心 high）
- **位置：** TR-22、TR-35、TR-41。
- **證據：**
  - 鍵盤現在可在首次 refresh 期間切換分頁，但 TR-22 只規定 Health 顯示 `(connecting…)`。Dataflow 會顯示 `(no components to display)`（`widgets.py:427`），Inspector 會顯示 `(no session selected)`，看起來像真的沒有資料。
  - 首次 `/introspection` 就失敗時沒有任何列。TR-35 的前提是「rows kept」，TR-20 的前提是「after a good refresh」。

###### F12. deadline 的「是否已連線」缺三個組合（P2，信心 high；proxy 部分 medium）
- **位置：** TR-01 至 TR-07；§1 Connected。
- **缺列：**
  1. 重用連線時逾時。§1 有定義，但沒有列。
  2. 經 HTTP proxy。httpx 預設讀環境變數；httpcore 對 CONNECT 請求沿用同一份 `extensions`（`http_proxy.py:282-290`），所以 `trace` 會在 TLS 建立之前就回報 `send_request_headers`。CONNECT 或其後的 TLS 卡住時，依規格應是 unreachable，照 probe 的判斷法會變成 timed out。規格的信任邊界明列 proxy。
  3. 未連線時多久必須返回。AC-02、TR-07 沒有 T + 1 s 的上限。
- **另外：** `timeout=None` 或 0 傳入公開 constructor 的意義也沒有列（0.7.1 會直接交給 httpx）。

###### F13. 取消與退出的邊界不全（P2，信心 medium）
- **位置：** TR-53、TR-54、TR-66。
- **缺列：**
  - 取消發生在連線、TLS 或等 headers 階段。AC-13 只寫 mid-body。
  - client 忽略取消時按 `q`。TR-30 有這種 client，TR-53 沒有。
  - 以 Textual 內建的 `ctrl+q` 退出（`app.py:455-462`）。

###### F14. 當掉的列只看 `MemoryError` 與 app 內的 return code（P2，信心 high）
- **位置：** TR-55、TR-56；AC-14；`spec.en.md:168-169`。
- **證據：**
  - 規格說「an unforeseen exception or a `MemoryError` still ends the app」，但背景工作拋出一般 `Exception` 沒有列。
  - `cantus tui` 不會傳出 return code：`run_tui` 只呼叫 `app.run()`（`cantus/tui/__init__.py:38`），`_cmd_tui` 一律 `return 0`（`cantus/cli.py:493-498`）。實際指令當掉時結束碼看來也是 0。
- **影響：** AC-19 與 TR-66 的「exit status 0」分辨不出正常離開與當掉，只剩 `Traceback` 檢查有鑑別力。CLI × 當掉的結束碼應有一列，或明說不在範圍。

###### F15. token 外洩的列缺「建立 client」與「送出 headers」階段（P2，信心 medium-high）
- **位置：** TR-56；AC-14；`spec.en.md:244`（token 是保護對象）。
- **證據：**
  - token 含非 ASCII 字元時，例如照抄中文佔位字，`_normalize_header_value` 會 `encode("ascii")` 失敗（httpx `_models.py:82`）。這發生在 `on_mount` 建立 client 時（`app.py:145`）。
  - Textual 以 `show_locals=True, suppress=[rich]` 印出 traceback（`app.py:3290-3292`），httpx frame 的區域變數 `headers`、`value` 含有明文 token。
  - 這是既有行為，且需要使用者自己設錯，所以要求 P2。它也與 `security-T-0041.md` C8「找不到路徑」的結論不同，請由使用者裁決是否納入本 epic。

###### F16. 高密度輸入只驗表格，未驗文字 helper（P2，信心 high）
- **位置：** TR-44，對照 TR-49、TR-50、TR-63。
- **證據：** 表格有 500,000 項的列；`format_replay` 只到 1001，`format_dataflow` 的時間要求只有 1000×1000。「without building the rest」（`spec.en.md:170-171`）沒有對應的列，例如 1 MiB 的 `steps: [0,0,…]` 或 `nodes: [0,0,…]`。先全部產生再切片的實作也會通過。

###### F17. 文件列漏了另一句會變假的說明（P2，信心 high）
- **位置：** TR-59；`docs/site/tui.md:48`、`docs/site/zh-tw/tui.md:48`。
- **證據：** 頁面寫 `r` 是「Refresh immediately」／「立即刷新」。依 TR-25，refresh 進行中按 `r` 會被丟掉，慢速 server 下最長約 10 秒。TR-57 至 TR-59 都沒有要求修改或說明。

###### F18. 較小的缺列（P2）
- `tui` extra 若直接 import anyio 就要宣告（`spec.en.md:157-158`），但沒有 TR 列或檢查。anyio 目前靠 httpx 間接安裝，漏宣告時測試照樣會過（信心 high）。
- `Content-Encoding: identity, identity`、重複的 header 行：AC-04 的文字會接受，TR-16 與 TR-17 都沒列（信心 high）。
- 終端機太窄、底部邊框放不下 notice 時，「exact N」會被截斷；沒有寬度邊界（信心 low）。
- `clear()` 每次 rebuild 都把捲動位置歸零（`_data_table.py:1605-1608`）。滾輪瀏覽 Sessions 或 Tools 的長清單時，預設每 2 秒跳回頂端，除非先暫停。這是既有行為，但 user story 4 要讓人讀前 1000 列，沒有列說明是否接受（信心 medium）。

##### 已檢查且沒有缺口的部分

- §4 的 AC 與 TR 對照表雙向完整：TR-01 至 TR-67 每列都到達 AC，AC-01 至 AC-19 每條都有列。
- D1–D8、M1–M10 在 §4 都有對應列，缺口是上述各項的邊界，不是整條決策遺漏。

### Axis 2: Verifiability (V)

#### Epic 0005 stage 3 對抗性審查：Axis 2（Verifiability），Round 1

Packet commit：`81298079f64bb2700391b9a5abca82cfd0d10cba`，讀自 `<repo>`。以下相對路徑都以此為根。

限制：我只有讀檔工具，沒有 shell，所以沒有自行核對 HEAD 或 prompt 的 SHA-256，也沒有執行任何測試或 harness。所有判定都是讀文件與原始碼的推論。

##### 1. Inputs read

**Packet**

- 1 至 14：全部 `read`。
- 15（`docs/agents/workflow.md`）：`read`，全檔。
- 16（0002 `spec.en.md`）：`read`，讀了 AC-10、AC-16、TUI 決策與前後段落，不是全檔。
- 17 至 28：全部 `read`。
- 29（`pyproject.toml`，含 `tui` extra）：`read`。

沒有 `missing`。

**額外讀的檔案**

- `docs/agents/runtime.md`
- `.proj.specs/0005-tui-availability/reports/tunnel-probe/probe.py`
- `tests/tui/test_server_values.py`（前 120 行）
- `cantus/serve/app.py`（SessionTracker 與 EventStream 相關段落）
- `.github/workflows/test.yml`（matrix）、`.github/workflows/docs.yml`（搜尋結果）
- `.proj.tickets/0002-serve-hardening/T-0042-*.md`（搜尋結果）
- `.proj.specs/0002-serve-hardening/reports/T-0041/stage8/README.md`；同目錄 `run.py` 只看搜尋結果
- 已安裝的 Textual 8.2.8：`app.py`、`screen.py`、`widget.py`、`worker.py`、`containers.py`、`widgets/_data_table.py`、`widgets/_tabbed_content.py`、`widgets/_tabs.py`、`widgets/_content_switcher.py` 的相關段落
- 已安裝的 rich 15.0.0：`traceback.py`（搜尋結果）

##### 2. Completion status

`complete`

##### 3. Findings

整體：19 條 AC 沒有出現「appropriately / reasonably / as needed / where possible」這類字眼，也沒有找到 P0。共 19 個 finding：P1 有 7 個，P2 有 12 個。

###### P1

**F1. 探測裡的 `highlight` 沒有測到「移動游標後」的請求；照 AC-17 自己的空洞規則，這筆 baseline 應算「未驗證」**
- 位置：`reports/stage8-probe/run.txt:18-19`、`reports/stage8-probe/README.md:12`、`reports/stage8-probe/run.py:134`；`spec.en.md:131-139`（AC-17）、TR-62。
- 違反：prompt axis 2「criterion's stage-8 protocol has run once on the baseline」；`docs/agents/workflow.md` stage 2 的 probe 規則；spec 自己的規則「server's log lacks the request the scenario is about」即為 not verified。
- 證據：
  - `highlight` 的按鍵是 `Tab`、`Down`，游標應到第二列 r1（同一組按鍵在 `late-answer` 確實選到 r1）。但 log 只有 `/introspection/workflows/r0`，沒有 r1。
  - 切成 `drip-workflow` 後 log 也出現 `/introspection` 與 `/health`，表示先發生了一次輪詢。最合理的解釋是輪詢重建表格後要 r0，先把鍵盤卡住，`Down` 沒有被處理。
  - `select` 的 Enter 要的也是 r0，與輪詢的請求在 log 上分不開。
  - `refresh` 的 `/introspection` 是由 `r` 還是由 tick 送出，也分不出來。`r` 完全失效時，兩秒後的 tick 仍會讓這個情境看起來成立。
  - spec 沒有逐一寫出每個情境「is about」的是哪個請求。
- 影響：README 把 `highlight` 記成「fails, as AC-17 expects」，但失敗原因不是該情境要證明的路徑。ticket build 也可能用輪詢的請求通過空洞檢查。
- 信心：high（log 缺 r1、請求無法區分）；medium（卡住的確切原因）。
- 建議等級：P1。

**F2. 空洞規則把「AC 要求的文字沒出現」算成「未驗證」，這部分因此永遠不會判成失敗**
- 位置：`spec.en.md:131-135`，對照 AC-17（:137-139）、AC-18（:140-143）。
- 違反：每條 AC 要能判定 pass 或 fail。
- 證據：AC-17 的通過條件是「the timed-out text … appears」，AC-18 是「show their notice」與「Health shows the text for it」。同一節又規定「when the text or notice that the criterion names never appeared」即 not verified。產品沒畫出文字，正是這兩條要抓的缺陷，卻被歸成「這次量測不算數」。
- 影響：真正的缺陷會記成 harness 問題。依 ADR-0018，unverified 是「保持 open」，與 fail 的處理不同。空洞條件應該只看外部證據（server log、control），不該看受測輸出。
- 信心：high。
- 建議等級：P1。

**F3. AC-18 要求 `product` 顯示 notice，但那是第 1001 行，目前的 harness 看不到；加上 F2 的規則，結果會固定是「未驗證」**
- 位置：`spec.en.md:140-142`、TR-63、TR-51；`run.py:41,48-49`。
- 證據：
  - dataflow 的 notice 是文字的最後一行（第 1001 行）。harness 的終端機是 140×40，`capture-pane -p` 只抓可見畫面。
  - `_TextPane` 是 `Static`，放在 `height: auto` 的 `TabPane`、`ContentSwitcher`、`TabbedContent` 內，會捲動的是 `Screen`（`overflow-y: auto`）。
  - `Screen.BINDINGS` 只有 tab、shift+tab、copy（Textual 8.2.8 `screen.py:269-273`），Up、Down、End 的捲動綁定只在 `ScrollableContainer`（`containers.py:48-59`）。所以鍵盤捲不到那一行，只剩滑鼠滾輪或把終端機開得很高。
  - 探測 README:36-37 只說之後要「wait for the texts and notices」，沒發現等再久也不會出現。
  - 次要（信心 low）：`tiny` 的 notice 畫在表格下邊框，packet 裡也沒有證據顯示 140×40 時那條邊框在畫面內。
- 影響：照現有 protocol，這條 AC 無法通過。spec 需要寫明怎麼觀察（捲動方式或終端機高度）。
- 信心：high（鍵盤與現有 harness 看不到）；medium（整體版面推論，沒有實跑）。
- 建議等級：P1。

**F4. AC-07 照字面在兩個時點無法成立：啟動時與 Enter 之後，`Down` 都不會移動 Sessions 游標**
- 位置：`spec.en.md:81-82`（AC-07）、TR-22、TR-24。
- 證據：
  - AC-07 說任何一個請求被扣住時「at startup, after `r`, after a cursor move or after Enter … `Down` moves the Sessions cursor」。
  - 啟動時 `/introspection` 被扣住，表格沒有任何列，游標不可能移動。TR-22 沒有列 `Down`，與 AC 文字不同。
  - Enter 會切到 Inspector 分頁（`app.py:244-252`）。Sessions 被隱藏後，Textual 的 `Widget._on_hide` 會呼叫 `blur()`（`widget.py:4838-4844`），`Screen._reset_focus` 把焦點移走（`screen.py:1044-1058`）。之後 `Down` 不會送到 Sessions，按 `1` 回來也要重新取得焦點。
  - TR-24 卻對「cursor move; Enter」一律要求「`Down` moves the cursor again」。
- 影響：測試作者必須自行加上「按 `1`、再聚焦」或略過這個組合，兩個人會得到不同的判定。應寫明 `Down` 適用哪些時點，以及 Enter 之後的前置步驟。
- 信心：high（啟動）；medium-high（Enter 後的焦點，讀原始碼得出）。
- 建議等級：P1。

**F5. AC-19 對真實 server 的檢查分不出「顯示自己的 trace」和「顯示別人的 trace」**
- 位置：`spec.en.md:145-147`、TR-67。
- 證據：
  - TR-67 只給「one Tool and two recorded runs」。
  - `_summarize_event`（`cantus/serve/introspection.py:355-383`）只輸出 Tool 名稱、排序後的參數名稱與結果型別。`cantus/serve/app.py:404-426` 每次呼叫固定記兩個事件。同一個 Tool、同樣參數名稱、都成功的兩個 run，trace 文字逐字相同，只有 header 的 id 不同。
  - 「標頭是 r1、內容是 r0」正是本 epic 要修的錯（E6），在這個設定下看不出來。
  - 「every tab shows its data」也沒有定義每個分頁的期望內容。例如沒有 channel 時 Queue 是空的，算不算通過？
- 影響：可能在錯誤存在時仍判通過。應規定兩個 run 的 trace 必須不同（例如一成功一失敗，或參數名稱不同），並列出各分頁的期望文字。
- 信心：high。
- 建議等級：P1。

**F6. `late-answer` 的空洞條件無法用現有 harness 檢查**
- 位置：`run.py:103-122`；`spec.en.md:131-135,144`；`reports/stage8-probe/README.md:19-21`；TR-65。
- 證據：
  - 這個情境成立的前提是按 `Down` 之前，遲到的 r0 請求已送出且未回答。harness 睡 2.2 秒後，在按 `Down` 前執行 `run.log.write_text("")` 清空 log，正好刪掉那筆證據，而且這個函式從不輸出 log。
  - 2.2 秒只比 2 秒的輪詢間隔多 0.2 秒，若 tick 沒落在這段時間內，情境就是空的，但輸出看不出來。
  - README 記了這個情境專屬的空洞讀法（只有第一次請求可以遲到），AC-19 沒有寫進去。
- 影響：ticket build 上「沒有回到 r0」可能只是 r0 從未被請求。
- 信心：high。
- 建議等級：P1。

**F7. Testing Decisions 的可判定聲明不成立：TR-36 會改掉一個既有斷言，而它不屬於契約清單第 4、5 項；契約清單也漏了這個行為，使 AC-16 能在漏項時通過**
- 位置：`spec.en.md:206-207`、`:177-193`（contract surface）、AC-16（:126-127）、TR-36、TR-61；`tests/tui/test_malformed_data.py:233-247`。
- 證據：
  - 既有測試把游標放在第 2 列（重複的 id `b`），refresh 後斷言 `cursor_row == 1  # the first row with the selected id`；空 id 的情形斷言 `cursor_row == 3`。
  - TR-36 要求索引不變「also when an earlier row has the same id」，兩處會變成 2 與 4，都要改。
  - 這是「游標留在原列」的新行為，不是第 4 項（mount 與 refresh 時序）或第 5 項（不送 `RowHighlighted`、只要一次 trace）。
- 影響：「no other existing assertion should need to」拿來當回歸判準會誤判。AC-16 只對照契約清單，所以 CHANGELOG 與 migration guide 漏掉這個改變仍算通過。
- 信心：high。
- 建議等級：P1。

###### P2

**F8. 「出現」與「關閉」沒有時限**
- 位置：AC-17「once the deadline has passed the timed-out text … appears」、TR-62；TR-54「the server sees the connection close」；AC-10「As soon as」、TR-39 與 TR-42「at once」。
- 證據：只有按鍵有 1 秒上限，文字要在 deadline 後多久內出現沒有寫。spec 又說兩個端點都慢時最多 10 秒才會回報（:164-165）。
- 影響：等 6 秒與等 60 秒的人判定不同。
- 信心：high。建議等級：P2。

**F9. 以 T 的比例為通過條件，但測試用的 T 沒有固定**
- 位置：AC-03「less than T/2」、TR-11、TR-18、TR-04；`spec.en.md:204`「a T well under 5 s」。
- 證據：TR-11 要在 T/2 內收完 1 MiB 並返回。T 是 0.2 秒或 2 秒，在 CI 上的結果可能相反。
- 影響：同一份實作會因測試選的 T 而過或不過。應給定 T 或下限。
- 信心：medium-high。建議等級：P2。

**F10. AC-14 的「token 不在輸出裡」可能假通過**
- 位置：AC-14、TR-56。
- 證據：
  - Textual 以 `Traceback(show_locals=True, width=None, locals_max_length=5)` 輸出（`app.py:3285-3295`），rich 的 `locals_max_string` 預設 80（`rich/traceback.py:53`）。較長的 token 會被截斷，或在面板寬度處折行並插入框線，直接找整段字串會找不到。
  - 空洞規則只檢查有沒有 `client.py` 的 frame，沒有要求確認 token 真的有設定並送出，也沒有要求反向對照（故意留一個含 token 的區域變數，應該抓得到）。
  - 沒有指定拋出哪種例外、從哪裡拋出。`httpx.HTTPError` 會被 client 接住，而注入點決定哪些 frame 會出現。
- 信心：medium-high。建議等級：P2。

**F11. harness 的 traceback 檢查可能漏看**
- 位置：`run.py:76`；TR-66「no `Traceback` on screen」。
- 證據：`capture-pane -p` 只抓可見的 40 行。`Traceback (most recent call last)` 是 rich 面板最上方的標題（`rich/traceback.py:662`），帶區域變數的 traceback 很容易超過 40 行，標題會捲出畫面。探測也沒有做過「真的有 traceback 時會抓到」的對照。
- 影響：exit status 能補上大部分，但 status 0 加上 asyncio 長訊息的情形會漏掉。
- 信心：medium-high。建議等級：P2。

**F12. AC-19 的 `q` 條件：沒說是哪種慢請求，也沒有會失敗的對照**
- 位置：AC-19、TR-66；`run.py:136`；`run.txt:5,37`。
- 證據：探測只跑了 `quit-in-poll`，也就是輪詢中的 `/introspection`，而且在 baseline 就通過。啟動、`r`、Inspector 請求中的 `q` 在 3.10 沒跑過。AC 文字只說「during a slow request」。
- 影響：只測輪詢也能宣稱達標，新的 Inspector 背景請求在 3.10 上可以不測。
- 信心：high。建議等級：P2。

**F13. AC-19 的真實 `cantus serve` 流程沒有在 baseline 跑過**
- 位置：TR-67；`reports/stage8-probe/README.md:34-37`。
- 證據：README 自己寫了「Not covered: … a real `cantus serve`」。T-0041 的 stage 8 跑過真實 server 加 `bearer`，所以這個 surface 不算全新，但「兩個 run 各自顯示自己的 trace」這段流程沒跑過，spec 也沒有引用 T-0041 當依據。
- 信心：high（沒跑過）；medium（是否違反 stage 2 gate）。建議等級：P2。

**F14. AC-19 與 TR-65 的通過條件不同**
- 位置：`spec.en.md:144`「selecting r1 never **ends** on r0」；`traceability.md:174`「never **shows** r0 after r1 was selected」。
- 證據：短暫閃過 r0 再回到 r1 的畫面，依 AC 通過，依 TR 失敗。harness 從按 `Down` 起過了 0.6 秒以上才開始取樣，看不到早期的短暫顯示。觀察多久也沒寫。
- 信心：high。建議等級：P2。

**F15. AC-15 與 TR-57 對要引用幾行的說法不同；「怎麼處理」靠人判斷**
- 位置：`spec.en.md:122-125`、TR-57。
- 證據：AC-15 說引用「the new Health and Inspector lines」。依 §2.2，新的 Health 文字有兩個路徑乘三種，共 6 行；TR-57 只要求 `/introspection` 的三行。「say what to do about each」也沒有給出要寫的重點。
- 影響：只寫三行的頁面，兩份文件判定不同。
- 信心：medium-high。建議等級：P2。

**F16. AC-16 沒有指明目標檔案，也沒有這條 AC 何時能結案的規則**
- 位置：AC-16、TR-61；`spec.en.md:9,246-248`。
- 證據：migration guide 以版本命名，但版本要到發版時才決定。AC 又要等 T-0042 合入後才寫。spec 沒說寫在 `[Unreleased]` 還是暫定檔名，也沒說哪張票負責。
- 影響：epic 收尾時無法確定要檢查哪個檔案。
- 信心：medium。建議等級：P2。

**F17. 幾個無法窮舉或分不清的否定條件**
- 位置：TR-29「selections, `r` and ticks **in any order**」；AC-08 與 TR-25「sends nothing, **then or later**」。
- 證據：TR-29 沒有固定要測哪些順序。AC-08 對 tick 說「later」也不送，但 refresh 結束後下一個 tick 本來就會送，黑箱測試分不出那是下一個 tick，還是被延後的舊 tick。
- 影響：測試作者自行決定順序與觀察時間。應給出具體序列，並用請求數對時間的方式寫。
- 信心：medium。建議等級：P2。

**F18. AC-17 與 AC-18 沒有指定 Python 版本；AC-12 與 TR-51 的「less than 1 s」沒有指定機器**
- 位置：AC-17、AC-18、AC-12。
- 證據：只有 AC-19 的 `q` 條件指名 3.13 與 3.10。M4 已說較慢的機器不承諾數字，但 TR-51 的 1 秒會在 CI 上判定。另外，CI matrix 只有 3.10 到 3.12（`test.yml:52`），AC-13「every Python version CI runs」不含 stage 8 主要使用的 3.13，讀者容易誤會。
- 信心：high（文字缺漏）；low（實際會誤判）。建議等級：P2。

**F19. 有些矩陣期望沒有寫進對應的 AC，AC-06 的措辭也太寬**
- 位置：
  - TR-22 的 Health 顯示 `(connecting…)`，AC-07 沒寫。
  - TR-32 的「the Inspector tab opens」，AC-09 沒寫。
  - TR-44 的「the Tools pane has a border」，只出現在契約清單。
  - AC-06 的「could not be fetched」，§2.2 只對應未連線或連線中斷；照字面 401 或 500 也算「拿不到」，但那些要顯示 `HTTP <status>`。
- 影響：只照 AC 判定時，違反這些矩陣列仍會通過。
- 信心：medium。建議等級：P2。

##### 4. 各 AC 摘要

| AC | 可判定性 | 相關 finding |
|---|---|---|
| AC-01、02、04、05、11 | 可判定；§2.1、§2.2 與矩陣給了確切值（AC-04 受 T/2 影響） | F9、F19 |
| AC-03、12 | 可判定，門檻受 T 或機器影響 | F9、F18 |
| AC-06、08、09、10 | 大致可判定，有措辭與時限問題 | F7、F8、F17、F19 |
| AC-07 | 照字面有兩個時點不可能成立 | F4 |
| AC-13 | 可判定，連線關閉沒有時限 | F8、F18 |
| AC-14 | 有空洞規則，但不足以排除假通過 | F10 |
| AC-15、16 | 部分要靠人判斷，檔案與行數未定 | F7、F15、F16 |
| AC-17 | 已在 baseline 跑過，但 `highlight` 是空的，`refresh` 與 `select` 分不出請求來源 | F1、F2、F8 |
| AC-18 | 按鍵部分已跑過；notice 沒跑過，`product` 目前看不到 | F2、F3 |
| AC-19 | `late-answer` 與 `quit-in-poll` 跑過；真實 server 沒跑過 | F5、F6、F11 至 F14 |

### Axis 3: Contract conflict (K)

#### Stage 3 對抗性審查：epic 0005，軸 3（Contract conflict），Round 1

- Packet commit：`81298079f64bb2700391b9a5abca82cfd0d10cba`。我依 dispatch 指定的資料夾讀取，沒有 shell，無法自行執行 Git 或算 SHA-256。HEAD、工作樹乾淨與 prompt hash 請 parent 驗證。
- 以下路徑都相對於 `<repo>`。
- 縮寫：`spec` = `.proj.specs/0005-tui-availability/spec.en.md`；`trace` = 同資料夾 `traceability.md`；`req` = 同資料夾 `requirement.md`。

##### 1. Inputs read

| # | 檔案 | 狀態 |
|---|---|---|
| 1–8 | spec、traceability、requirement、tunnel-probe README、stage8-probe README／run.py／server.py／run.txt | read |
| 9–13 | AGENTS.md、CONTEXT.md、ADR-0018、ADR-0013、ADR-0003 | read |
| 14–15 | docs/agents/review.md、workflow.md（全文） | read |
| 16–17 | 0002 spec.en.md（全文）、security-T-0041.md | read |
| 18–22 | cantus/tui/client.py、app.py、widgets.py、_text.py、cantus/serve/introspection.py | read |
| 23–27 | tests/tui/test_client.py、test_app.py、test_failed_answers.py、test_malformed_data.py、tests/docs/test_tui_page.py | read |
| 28–29 | docs/site/tui.md、pyproject.toml（含 `tui` extra） | read |

額外讀的檔案：
- **專案文件，全文：** ADR-0002、0015、0016；docs/agents/runtime.md、language.md；docs/site/zh-tw/tui.md；0002 的 `reports/T-0041/test-plan.md`、`stage6.md`；票 T-0041、T-0042。
- **程式與測試，全文：** cantus/tui/__init__.py、tests/tui/test_server_values.py、tests/legacy/test_tui_source_bridge.py、test_w14_w15_w17_tui.py。
- **部分讀取或只搜尋：** tests/docs/pages.py、scripts/gen_docs_api.mjs、tests/docs/parity.py、test_parity.py、tests/test_internal_paths_silent.py、tests/legacy/test_final_exports.py、0002 traceability.md 與 ticket-rules.md、OPEN-QUESTIONS.md、CHANGELOG.md、migration guides、.github/workflows/test.yml。
- **已安裝原始碼：** Textual 8.2.8 `widgets/_data_table.py`（部分）、httpcore 1.0.9 `_async/connection.py`（搜尋）。httpx 0.29.0 與 anyio 4.16.0 只確認了版本。

##### 2. Completion status

`complete`（只涵蓋軸 3）。

##### 3. Findings

共 11 項：P0 0、P1 3、P2 8。

###### F1 — 重複 id 的游標規則反轉既有契約，spec 沒有列出，還說不需要改其他測試（P1，信心 high）

- **位置：** trace TR-36（`trace:123`）、AC-09（`spec:93-94`）、Contract surface 清單（`spec:177-193`）、`spec:206-207`。
- **違反的要求：** Charter item 2（`AGENTS.md:54-56`）要求契約變更都進 CHANGELOG 與 migration guide。Testing Decisions 也說「no other existing assertion should need to」。
- **證據：**
  - T-0041 核准的 D39（`reports/T-0041/test-plan.md:191-193`）規定 poll 後游標回到「the first row whose id equals the previously selected id」。
  - `tests/tui/test_malformed_data.py:239` 斷言 `cursor_row == 1  # the first row with the selected id`；`:247` 斷言 `cursor_row == 3`（空字串 id）。
  - TR-36 要求「index is unchanged, also when an earlier row has the same id」。照做的話這兩個值會變成 2 和 4，兩個斷言都會失敗。
  - 這項變更不屬於契約清單 item 4（mount 或 refresh 的時機），也不屬於 item 5（沒有 highlight 事件、只問一次 trace）。八個 item 都沒有提到它。
- **影響：** 實作者會遇到 spec 說不該改、卻必須改的測試。AC-16 只要求寫入「Contract surface」清單的項目，所以 migration guide 會漏掉這一項。

###### F2 — Contract surface 清單還漏了其他公開行為的變更（P1，信心 high）

- **位置：** `spec:177-193`、AC-16（`spec:126-127`）、TR-61。
- **違反的要求：** Charter item 2。AC-16 以這份清單為唯一依據，清單漏了，文件就漏了。
- **證據：**
  1. **`action_refresh` 可能完全不做事。** 現行 docstring 是「Manual refresh — fetches once regardless of the poll timer or pause」（`cantus/tui/app.py:258-260`）。AC-08／TR-25 改成 refresh 進行中呼叫時「sends nothing, then or later」。item 4 只說它提早返回。
  2. **`HealthPane.update_health(reachable=...)` 的意義改變。** T-0041 的契約項目寫「now means "the server answered at least one endpoint"」（T-0041 票 `:79`），docstring 寫「`reachable=False` means the server answered nothing at all」（`cantus/tui/widgets.py:451`）。TR-19 要求兩邊都 timed out 時不顯示 `— down`，所以即使沒有任何完整回應，也得傳 `reachable=True`。item 6 只說「New texts」。
  3. **`FetchResult.status` 的意義改變。** docstring 是「the HTTP status of the answer, or None when there was none」（`cantus/tui/client.py:48`）。`trace:36` 規定 `TIMED_OUT` 的 status 是 `None`，「even when headers had arrived」。清單沒有提。
  4. **`tui` extra 可能新增 `anyio` 依賴**（`spec:155-157`）。清單沒有列（這點信心 low，是否算契約表面可討論）。
- **影響：** 繼承 `CantusTUI`、直接呼叫 pane 或解讀 `status` 的學生，在 migration guide 找不到這些變更。這與 User Story 7 相違。

###### F3 — TR-59／AC-15 要求的頁面說明，與 §2.2 和 TR-19 自己的行為矛盾（P1，信心 high）

- **位置：** TR-59（`trace:161`）、AC-15（`spec:122-125`），對照 `trace:54`、TR-08（`trace:75`）、TR-19（`trace:96`）。
- **違反的要求：** spec 內部一致；AC-15 要修正因本 epic 而變成錯誤的敘述。
- **證據：**
  - TR-59 要頁面說 `— /health unreachable` 代表「the endpoint could not be reached」。但 §2.2 的同一段文字也用在「the connection broke」。TR-08 就是已連上、回應中途斷線，這時端點是連得到的。
  - 該列的後半句是「but the other one did」（`docs/site/tui.md:62`，中文版 `docs/site/zh-tw/tui.md:62`「但另一個端點有」）。0.7.1 中這句恆真，因為兩邊都沒回應時會顯示 `— down`。
  - TR-19 新增 unreachable × timed out，畫面是 `— /health unreachable` 加 `/introspection timed out`。這時另一個端點也沒有給出完整回應，後半句變成錯的。TR-59 只要求改前半句。
- **影響：** 照 AC-15 實作，頁面仍有一句錯誤，還會新增一句在斷線情況下錯誤的說明，把使用者導向錯的排查方向。

###### F4 — 頁面上還有其他因本 epic 變成錯誤的敘述，spec 沒有列（P2，信心 medium）

- **位置：** TR-57 到 TR-59、AC-15。
- **證據：**
  - `docs/site/tui.md:48`「`r`：Refresh immediately (without waiting for the next auto-poll)」（中文版 `:48`）。AC-08 之後，refresh 進行中的 `r` 會被丟棄；server 慢時最長約 10 秒（`spec:164-165`），那正是使用者會按 `r` 的時候。
  - `docs/site/tui.md:37`「every tool the server holds」（中文版 `:37`「每個 tool」）。AC-11 之後只畫前 1000 個。TR-58 會在別處寫上限，但沒有要求改這一句。
- **影響：** 同一頁前後矛盾，違反 AC-15「修正變成錯誤的敘述」的精神。

###### F5 — 與已確認的 M1 有出入，卻寫成「within the confirmed requirement」（P2，信心 medium）

- **位置：** `req:57-60`（M1），對照 `trace:20`、`spec:166-167`、AC-09／AC-10、TR-34、TR-38、`spec:230-232`。
- **違反的要求：** `trace:5` 說 M item 優先，與它不同時應明說是改寫。
- **證據：**
  1. M1 寫「**Only the user** moving to, or pressing Enter on, a row」。`trace:20` 改成「for any reason except the table's own rebuild」，`spec:167` 明列子類別呼叫的 `move_cursor` 也算選取。這項放寬沒有列在「Settled while writing this spec」。
  2. M1 寫「a poll asks for the selected run **once**」。TR-34／AC-09 改成同一 run 的請求進行中就不問。
  3. M1 說表格在 poll 後還原游標「draws no "loading"」。TR-38 讓 refresh 造成的換 run 顯示 `(loading…)`。
  4. 第 2、3 點有列在 `spec:230-233`，但開頭寫「within the confirmed requirement」，沒說是修改 M1。
  5. 用語不一致：`trace:18` 說 Inspector request 不屬於 Refresh，但 `spec:92`、`spec:189` 與 TR-33 寫「a refresh asks (once) for …」「one trace request per refresh」。
- **影響：** 使用者可能沒有注意到自己確認過的 M1 已被放寬。refresh 何時算「結束」（TR-25／TR-26）也可能有不同讀法。

###### F6 — 「deadline 到時還沒連上」的 `error` 值沒有定義，契約清單因此不完整（P2，信心 medium）

- **位置：** `trace:31-38`、TR-07（`trace:74`）、AC-02、`spec:151-154`、契約 item 1（`spec:183-184`）。
- **違反的要求：** `error` 值是契約表面。spec 只列出三個新值加上 0.7.1 的 `<exception>: <message>`。
- **證據：**
  - `spec:153` 說不能靠「which of two equal timers fired first」判斷，因此整體 deadline 可能先觸發，此時沒有 httpx exception 可以組出 `<exception>: <message>`。
  - httpcore 1.0.9 `_async/connection.py:108,120,153` 把 connect timeout 分別套用在 TCP 連線與 TLS 交握。兩段相加可以超過 T 而各段都沒逾時，所以這個情況實際會發生。
  - TR-07 只規定「not `TIMED_OUT`」，沒說值是什麼。
- **影響：** 實作者得自創第四種 `error` 文字，它不會出現在契約清單或 migration guide。

###### F7 — TR-60 列的頁面檢查都不涵蓋 tui 頁，等於 CONTEXT.md 說的「Unimplemented guardrail」（P2，信心 high）

- **位置：** TR-60（`trace:162`）、AC-15「The page checks pass」（`spec:124-125`）。
- **衝突的文件：** ADR-0003（`docs/adr/0003-documentation-code-blocks-run-in-ci.md:17-21` 的 in-scope 頁）、`CONTEXT.md:46-50`。
- **證據：**
  - `tests/docs/pages.py:28-43` 的 `IN_SCOPE_PAGES` 沒有 `tui.md`，所以 page runner 不會讀它。
  - `scripts/gen_docs_api.mjs:36-52` 的 `MAP` 也沒有 `tui.md`，重新產生 `docs/api/` 不受這次改動影響。
  - zh-tw parity 的比對入口看來也依 in-scope 清單執行（由搜尋結果推論，沒有逐行讀 `test_in_scope_pages.py`）。
  - 真正檢查這頁的是 `tests/docs/test_tui_page.py`，TR-60 沒有點名。
- **影響：** 三項檢查在 tui 頁改壞時也會通過，卻被記成 AC-15 的證據。

###### F8 — stage 8 用 stub server，與 ADR-0018 表格的要求不同，沒有明說是偏離（P2，信心 medium）

- **位置：** `spec:131`、`spec:211-212`、AC-17／AC-18。
- **衝突的文件：** ADR-0018 `:24-25`。`cantus tui` 那列要求「against **that server process**」，也就是上一列的真實 `cantus serve`；證據要有「the keys pressed; the screen as captured text or a screenshot, not a description」。
- **證據：**
  - `spec:211-212` 說了用 stub 的理由，也引用 ADR-0018，但寫成「依 ADR-0018 執行」，沒說這是例外。T-0041 做同樣的事時有使用者決定 D2 為依據（`reports/T-0041/test-plan.md:73-79`）。
  - `run.py:96-98` 只輸出 Health 行和按鍵統計，不存畫面，也不記錄 build 的 SHA（`run.py:127-128` 只印平台、版本和路徑）。
- **影響：** landing 時對照 ADR-0018，證據欄位會不足；例外也沒有留下決策紀錄。

###### F9 — 指定的 harness 不符 workflow.md stage 8 的 Harness procedure（P2，信心 high）

- **位置：** `spec:131`「The harness is `reports/stage8-probe/`」、`spec:211`。
- **衝突的文件：** `docs/agents/workflow.md:195-201`：要檢查 port 空閒且 process 啟動後真的綁上，並在開始前列出殘留 process。
- **證據：** `run.py:35-39` 用 `bind(0)` 取得 port 後關閉，啟動 server，只 `time.sleep(0.7)`，沒有確認綁定，也沒有列出殘留 process。probe README「Left for the ticket's own stage 8」（`:36-37`）沒有把這些列為待補。
- **影響：** port 被搶走或 server 沒啟動時，部分情境可能量到錯的對象。`spec:132-134` 的「not verified」規則會擋下一部分。

###### F10 — 「unforeseen exception still ends the app」與既有的 per-pane backstop 矛盾（P2，信心 medium）

- **位置：** `spec:168-169`。
- **衝突的來源：** `cantus/tui/app.py:208-218`（`_draw` 攔下 `Exception`，該 pane 顯示 `?`）、`tests/tui/test_malformed_data.py:281-303`、T-0041 D36 的 Backstop（`reports/T-0041/test-plan.md:146-149`）。
- **證據：** 新設計把 refresh 整個移到背景，而 refresh 包含繪製（`trace:18`）。0.7.1 中繪製時的未預期例外不會結束 app，繪製時的 `MemoryError` 也是 `Exception`，同樣會被攔下。同一段前半句「not caught more widely than in 0.7.1」正確，後半句說得太廣；應限定為 client 呼叫的例外（AC-14／TR-55 只談 client）。
- **影響：** 照字面實作可能拿掉 backstop，破壞 0002 的 AC-10。既有測試會抓到。

###### F11 — 用語與引用的小矛盾（P2）

1. **Seam 用語（信心 low）。** `spec:227-229` 的「Seams confirmed … S1–S4」中，S1（常數）、S2（邊框通知）、S3（helper 截斷）是介面決定，既不是 `CONTEXT.md:28-33` 定義的「讓學生程式碼替換一種行為的地方」，也不是 `workflow.md:19-21` 的測試 seam。Charter item 2 把 seam interface 列為契約表面，容易誤讀。0002 的寫法是「Interface confirmation」（0002 `spec.en.md:246`）。
2. **ADR-0013 引用（信心 high）。** `spec:9` 寫「The user chooses the version … (ADR-0013)」，但 ADR-0013 全文沒有談版本號由誰決定，只規定四項 gate 與 maintainer 核准。真正的依據是 `req:81-84`。
3. **「every list」說得太滿（信心 low）。** `spec:23`、D5（`req:47-48`「1000 per list, in every table and text pane」）與 TR-58「1000 rows per list」對照 TR-52：`gated_routes`、`args` 名稱這兩份清單要完整顯示。頁面照寫會不精確。

##### 查過但沒有發現衝突的部分

- D2 的「counts as unreachable」被 M5 取代，`req:6` 已明說。
- 取消處理與 ADR-0002 相容，`contextlib.suppress` 和重新拋出都允許。但 `tests/serve/channels/test_exception_policy.py` 會掃描整個 production package，實作者應留意。
- ADR-0016（狀態是 proposed）只談 `Agent.run`，與 TUI 無關。
- Tools 等 Tool／legacy 用語符合 CONTEXT.md。
- 目前沒有 `spec.zh-TW.md`，符合 `docs/agents/language.md:55`（審查通過後才翻譯）。
- Textual 8.2.8 的滑鼠點擊只會送出 highlight 或 selected 其中一種（`_data_table.py:2694-2702`），與「一次選取一個請求」不衝突。

### Axis 4: Red team (R)

#### Epic 0005 stage 3 對抗性審查：axis 4（Red team），round 1

Packet commit：`81298079f64bb2700391b9a5abca82cfd0d10cba`（依派工訊息）。我沒有 shell，無法自行核對 HEAD 與 prompt 的 SHA-256，請 parent 核對。以下行為都由讀原始碼推得，沒有執行；標「估計」的時間與大小是推算值。

##### 1. Inputs read

| # | 狀態 | # | 狀態 |
|---|---|---|---|
| 1 spec.en.md | read | 16 0002 spec（AC-10、AC-16、TUI 決策） | read（用 Grep 取這些段落，未讀全檔） |
| 2 traceability.md | read | 17 security-T-0041.md | read |
| 3 requirement.md | read | 18 client.py | read |
| 4 tunnel-probe README | read | 19 app.py | read |
| 5 stage8-probe README | read | 20 widgets.py | read |
| 6 run.py | read | 21 _text.py | read |
| 7 server.py | read | 22 introspection.py | read |
| 8 run.txt | read | 23–26 tests/tui 四檔 | read |
| 9 AGENTS.md | read | 27 test_tui_page.py | read |
| 10 CONTEXT.md | read | 28 docs/site/tui.md | read |
| 11–13 ADR-0018、0013、0003 | read | 29 pyproject.toml | read |
| 14–15 review.md、workflow.md | read | | |

額外讀的檔案：
- 專案內：`docs/agents/runtime.md`、`cantus/tui/__init__.py`、`cantus/cli.py`（片段）、`cantus/serve/app.py`（片段）。
- 已安裝套件（env3.13，均為片段，`http11.py` 與 `_trace.py` 除外）：
  - Textual 8.2.8：`app.py`、`worker.py`、`timer.py`、`dom.py`、`widgets/_data_table.py`
  - httpx 0.29.0：`_client.py`、`_models.py`
  - httpcore：`_async/http11.py`、`_async/http_proxy.py`、`_trace.py`
  - anyio：`_backends/_asyncio.py`
  - h11：`_events.py`、`_headers.py`、`_readers.py`
  - rich：`traceback.py`
- httpcore、anyio、h11、rich 的版本號沒有查。

##### 2. Completion status

**complete**

##### 3. Findings

###### 意外的攻擊面（惡意 server、proxy）

**1. 一個長 label 乘上 1000 條 edge：1 MiB 的回應展開成約 1 GB 文字。要求等級 P0，信心 high（機制）**
- 位置：AC-12、TR-50、TR-52；spec.en.md:107、:220（「A length limit for a single value (E9: not needed)」）；traceability.md:142、:144。
- 違反：requirement.md:10-11（memory and drawing stay bounded）、M4（任何在 D2–D5 內的 server，按鍵 1 s 內生效）、D7（「D3–D5 keep the client well below it」）。
- 證據：
  - `widgets.py:126` 先建 `label_by_id`，`:140-143` 每條 edge 都把 target 的完整 label 再印一次。
  - 構造：一個 node `{"id":0,"label":"A"×約 1,000,000}`，加 999 條 `{"source":0,"target":0}`（約 24 kB）。總量低於 1 MiB，輸出剛好 1000 行，連 notice 都不會出現。
  - 每行約 1 MB，合計約 1 GB；`"\n".join` 再複製一份。
  - label 用 U+007F（JSON 可直接放 1 byte，`escape` 變成 4 個字元）時再乘 4。
  - E9 量的是「一個 node label」只出現一次；E5 與 TR-51 量的是 id 重複。「label 大小 × edge 數」這個乘積沒人量過。
- 影響：`_draw` 是同步的，畫面凍結並可能耗盡記憶體，正是本 epic 要消除的 E3、E4 後果。
- 為何要求 P0：TR-50 要求輸出就是 0.7.1 的前 1000 行，AC-12 又禁止縮短任何值。照寫實作時，這個輸入無法滿足 M4 與 D7，必須改規格（例如輸出總字元上限，或 edge 行的 label 上限）。

**2. Cookie jar 無上限累積，不在任何限制之內。P1，信心 high（機制）、medium（時間）**
- 位置：AC-03、「Client」決策（spec.en.md:151-154）、Trust boundary（:241-245）、traceability.md:16（Body limit 只算 body）。
- 證據：
  - httpx `_client.py:1737` 對每個回應執行 `self.cookies.extract_cookies(response)`。
  - `:418-421` 與 `_models.py:404` 在每次建立 request 時同步複製並走訪整個 jar。
  - httpcore `http11.py:45` 的 header 上限是 100 KiB，所以每個回應可帶數千個不同名的 `Set-Cookie`，每輪最多 3 個回應。401、404、`COMPRESSED`、`TOO_LARGE` 的回應也一樣，因為抽取發生在 header 階段。
- 影響：
  - 記憶體隨輪詢持續成長。
  - 每次請求的同步 CPU 隨 cookie 總數成長，幾十輪後（估計）會超過 1 s 的按鍵門檻，deadline 也打斷不了同步程式碼。
  - 送出的 `Cookie` header 也越來越大。
- stage 8 每個情境只量幾秒，看不到累積型問題。

**3. 整數 id 的 hash 碰撞讓 `format_dataflow` 變成平方時間。P1，信心 high（機制）、medium（秒數）**
- 位置：AC-12、AC-18、TR-51（只保證「1000 nodes sharing one id」這一例小於 1 s）。
- 證據：
  - `_text.py:74-76` 的 `is_id` 接受整數；`widgets.py:126-130` 用這些 id 當 dict key，而且走訪全部 node 與 edge，不只前 1000 個。
  - CPython 中 `hash(k*(2**61-1)) == 0`。1 MiB 約可放 3 萬多個這種 id，全部落在同一探測序列，約 5×10^8 次比較，估計 10 s 級的同步凍結。
- 影響：在 D3、D5 之內就能凍結鍵盤，違反 M4，每輪重複一次。「列在 1000 停止產生」擋不住建索引這一步。
- 方向：索引改用隨機化 hash 的 key（例如型別加字串）。

**4. 極小 chunk 或 1xx 洪流讓 event loop 飢餓。P1，信心 medium**
- 位置：traceability.md:16（「counted without chunk framing」）、AC-03、AC-07、AC-17、AC-18。
- 證據：
  - httpcore `http11.py:209-236`：只有 `NEED_DATA` 才 await 網路，緩衝區內已有的 event 全部同步吐出。
  - 一次讀 64 KiB，以 `1\r\nx\r\n`（6 bytes）計約有 1 萬個 Data event，讓出 loop 之前要全部跑完，估計每段 0.1–0.3 s。
  - 按一個鍵需要多次 loop 迭代，合計可能超過 1 s。
  - 1 MiB 約 100 萬個 event，會一路跑到 5 s deadline，每輪重來。
  - `http11.py:176-184` 對 1xx 回應無限迴圈，同樣不計入 body。
- 影響：server 持續讓 TUI 滿載 CPU、按鍵延遲。
- 覆蓋缺口：TR-10 的 chunked 列沒有規定 chunk 大小；stage-8 stub 只用 `Content-Length`。

**5. 單一超寬儲存格放大整張表的 render cache。P2，信心 medium**
- 位置：TR-52、AC-12、User Story 3。
- 證據：Textual `_data_table.py:2338-2347` 把同欄每一列都補到該欄寬度；`_cell_render_cache` 是 `LRUCache(10000)`（`:760`），以項數計，不以大小計。一格 900 kB 加 999 個小列，每顯示一列就快取約 900 kB。
- 影響：暫停後捲過 1000 列，估計累積到接近 1 GB。E9 只量了凍結時間，沒有量記憶體。

###### 結束、取消與當掉時的輸出

**6. DNS 卡住時，`q` 之後 process 不會結束。P1，信心 high（機制）、medium（時間長短）**
- 位置：AC-13、AC-19、User Story 6、TR-07。
- 證據：
  - anyio `_asyncio.py:3045` 用 `loop.getaddrinfo`，它在預設 executor 的 thread 執行，取消只取消等待，不會停下 thread。
  - Textual `app.py:2350`、`:2361` 用 `asyncio.run`，收尾時會 join 預設 executor。
  - CLI 說明明列 tunnel 網址，所以主機名稱解析是正常情境。
- 影響：
  - 畫面已還原，但 shell 會等到 resolver 逾時才回來，不符合「exit within 1 s」。
  - 每次輪詢的 deadline 到期後還會多留一條解析 thread。
- 規格的測試只涵蓋「拒絕連線」與「TLS 不回應」，stage 8 只用 `127.0.0.1`，看不到這點。

**7. token 會在 AC-14 沒涵蓋的當機路徑印出來。P1，信心 high（建構路徑）、medium（送出路徑）**
- 位置：AC-14、TR-56（只看「body is being read or decoded」）、「Secrets」決策（spec.en.md:174，只管 new code）、Trust boundary（:243-244，token 列為受保護）。
- 證據：
  - 建構路徑：token 含任何非 ASCII 字元（全形字、彎引號、貼上帶到的中文）時，`IntrospectionClient(...)` 在 `on_mount`（`app.py:145`）拋 `UnicodeEncodeError`。httpx `_models.py:74-82` 的 `value`，以及 `:144-157` 的 `headers`、`v`，都是未遮罩的明文區域變數。Textual `app.py:3290-3292` 以 `show_locals=True` 印出。
  - 送出路徑：httpcore `http11.py:145-150` 的 `event` 是 h11 `Request` dataclass，`h11/_headers.py:116-117` 的 repr 直接列出所有 header 值。此階段若有 `MemoryError`（D7 不攔）或其他未映射的例外，`Authorization` 與 `X-API-Key` 都會印出。
- 影響：token 出現在終端機、截圖與學生貼出的錯誤訊息。
- 建構路徑是 0.7.1 既有行為。security-T-0041.md:20（C8）「找不到能讓持有 token 的 frame 出現在 traceback 的路徑」與此不符，AC-14 會給人「當掉不會洩漏 token」的錯誤印象。

**8. `FetchResult.error` 可能含 token。P2，信心 medium-high**
- 位置：spec.en.md:179-180（保留 `<exception>: <message>`）、AC-02。
- 證據：token 結尾有換行時，h11 `_headers.py:166` 的訊息是 `Illegal header value {!r}`，httpcore 與 httpx 轉成 `LocalProtocolError`（`HTTPError` 子類），`client.py:107-108` 把它寫進 `error`。
- 影響：
  - 直接呼叫 client 的學生印出 `result.error` 就洩漏 token；當掉時 app frame 的 `FetchResult` 區域變數也會帶出。
  - TUI 顯示 `down (server unreachable)`，但請求根本沒送出，誤導使用者。

**9. 當掉時 process 的 exit status 仍是 0。P2，信心 high**
- 位置：AC-14、AC-19。
- 證據：`cantus/tui/__init__.py:37-38` 丟棄 `app.run()` 的結果，`cantus/cli.py:493-498` 固定 `return 0`。
- 影響：
  - AC-14 的「non-zero return code」只對 `app.return_code` 成立，shell 看到的是 0。
  - stage 8「`q` exits with status 0」無法區分正常結束與當掉，只剩「沒有 Traceback」有鑑別力。

**10. 「不在區域變數保留 request object」與 `trace` extension 互斥。P2，信心 high**
- 位置：spec.en.md:153-154 對 :174-175。
- 證據：httpcore `_trace.py:69-79` 以 `callback(name, info)` 呼叫，`http11.py:81-85` 的 `info` 是 `{"request": request}`，callback 的參數必然持有 request。
- 影響：規則無法照字面遵守。httpcore 0.x 的 `Request` repr 是否不含 header 我沒有讀到原始碼，請實作時確認。

###### 對子類別與直接使用 client 的學生

**11. 內部 worker 與子類別的 worker 互相干擾，外部取消可能讓 refresh 永久停住。P2，信心 medium**
- 位置：AC-08、TR-25、TR-26（只列 success or failure，沒有 cancelled）、契約清單第 4 項。
- 證據：
  - Textual worker 的 group 預設為 `"default"`（`worker.py:147`），`run_worker(exclusive=True)` 會取消同 group 的所有 worker（`dom.py:518`）。
  - 學生在 `CantusTUI` 子類別用 `exclusive=True` 或 `self.workers.cancel_all()`，會取消進行中的 refresh 或 Inspector request。若「進行中」旗標沒有在取消時清掉，之後 `r` 與 tick 全被丟棄。
  - `Worker.StateChanged` 送往 app node（`worker.py:183`、`:208`），子類別的 `on_worker_state_changed` 會收到不是自己的事件。
  - 用 `workers.wait_for_complete()` 等第一次 refresh 時，被取消的 Inspector worker 會讓它拋例外。
- 影響：這些都是未列入契約清單的行為改變。
- 方向：規定專屬 group 名稱，並把「被取消」列入 TR-26。

**12. 注入的 client 沒有 deadline 時，refresh 永久停住且沒有提示。P2，信心 high**
- 位置：TR-25；deadline 只在 `IntrospectionClient`。
- 證據：`CantusTUI(client=...)` 接受任何 Protocol 實作。它的 `snapshot()` 若不回來，`r` 和 tick 都被靜默丟棄，Health 停在舊的 `up · …`。
- 相關：`IntrospectionClient(timeout=None)` 與 `timeout=httpx.Timeout(...)` 在 0.7.1 可用（直接交給 httpx），新語意沒有說明。後者若拿去做時間運算會拋 `TypeError`，在背景工作中會結束 app。

###### 選取與 Inspector

**13. 只能呼叫 Tool 的人可以讓自己的 run 無法檢視。P2，信心 high**
- 位置：AC-03、AC-06、AC-12；Trust boundary（spec.en.md:242-243）承認此人控制部分 trace 內容，但沒寫這個後果。
- 證據：
  - `cantus/serve/app.py:405-418` 把整個 request body 記成 `CallToolAction.args`，未知的 key 也記，即使 Tool 因此失敗。
  - `introspection.py:370-373` 把所有 `arg_keys` 放進 summary。一個約 1 MB 的 key 就讓該 run 的 trace 超過 1 MiB。
- 影響：老師只看到 `response too large`，看不到那個 run 做了什麼。0.7.1 會顯示。

**14. 選取的 run 被淘汰後，游標落在「下一個就會被淘汰」的列。P2，信心 high（機制）**
- 位置：TR-38、AC-10。
- 證據：`SessionTracker` 是 `deque(maxlen=100)`，`entries()` 由舊到新（`introspection.py:184`、`:215-226`），第一列永遠是最舊的 run。
- 影響：
  - server 忙碌，或有人持續呼叫 Tool 時，每輪第一列都換人。Inspector 每輪都閃 `(loading…)`；trace 比輪詢間隔慢時，永遠看不到內容。
  - 使用者正要按 Enter 時若剛好重建，會打開別的 run。

**15. 沿用進行中的請求時，header 或內容可能是舊的。P2，信心 medium**
- 位置：TR-34、AC-09（以 run id 判斷沿用）。
- 證據：
  - run 為 `running` 時送出的請求回 404（trace 只在 `finish` 時存入）。期間 refresh 顯示 `completed`，卻不再送新請求，於是畫出 `(no recorded steps for this run)`；header 若用送出時的 session，也會顯示舊狀態。
  - 重複 id 時，游標列的 `source` 已變而請求仍沿用，會畫出舊列的 header，與 D6「Row ids are not compared」的用意相反。
- 影響：未暫停時下一輪自行恢復；暫停時會一直停在錯的內容。
- 方向：明定 header 取繪製當下的游標列。

**16. 點同一列的不同欄不符合「Selection」定義。P2，信心 high**
- 位置：traceability.md:20、TR-40、AC-10。
- 證據：
  - Textual `_data_table.py:2696-2700` 比較的是含欄位的 coordinate，欄不同就不送 `RowSelected`。
  - `watch_cursor_coordinate`（`:1193-1204`）仍會對同一列送 `RowHighlighted`。
- 影響：
  - 點目前這一列的另一欄，不會切到 Inspector。
  - 若實作把 `RowHighlighted` 一律當成新 run，會清掉已顯示的 trace 改成 `(loading…)`，而 TR-40 只規定了 Enter。

**17. 按住方向鍵或 Enter 造成連線風暴。P2，信心 high（機制）**
- 位置：AC-09、TR-30、TR-32。
- 證據：每次選取都取消前一個請求；取消會關閉連線（`http11.py:238-250`、`:336-342`，TR-54 也要求關閉），下一個請求要重新做 TCP 與 TLS。規格沒有 debounce。
- 影響：
  - 以 key repeat 的速度對 tunnel 建立並中斷 TLS 連線，可能觸發 tunnel 限流，讓後續輪詢也失敗。
  - 按住 Enter 會不斷取消自己的請求，永遠載不完。

###### 誠實但慢或大的 server、proxy

**18. 設了 HTTP proxy 時，「從未連上」會被判成 `timed out`。P2，信心 high（機制）**
- 位置：「Client」決策（spec.en.md:152-154）、TR-07、traceability.md:15。
- 證據：
  - httpx 預設 `trust_env=True`。
  - httpcore `http_proxy.py:282-290` 對 proxy 送 `CONNECT` 時沿用同一組 `extensions`，所以對目標 server 的 TLS 完成之前，`send_request_headers.started` 就已觸發。
- 影響：在學校 proxy 後面，連不上的 server 顯示「timed out」，正好違反 User Story 2。probe 沒有測 proxy。

**19. 只有 `/health` 慢，也會讓已到手的 roll-up 晚 5 s 才畫。P2，信心 high**
- 位置：traceability.md:18（Refresh：兩個請求都結束後才 drawing）、spec.en.md:164-165。
- 影響：
  - proxy 若只卡住 `/health`，每輪所有 pane 都延後最多 5 s，畫出來時已過期。
  - 規格只提到「最多 10 s 才回報」，沒有提到好資料被扣住。

**20. D2 加 D4：原本可用的慢速連線變成永遠不可用。P2，信心 medium**
- 位置：spec.en.md:238-240。
- 證據：
  - 200 個 Tool 為 191 kB，5 s 內收完需約 306 kbps；接近 1 MiB 時需約 1.7 Mbps。
  - 0.7.1 只需傳 9 kB，而且是逐次讀取逾時，同一條線路可以用。
- 影響：
  - 逾時後每輪從頭下載，持續占滿那條慢線路，卻永遠不會成功，也沒有 flag 可調。
  - 規格記了流量成本，沒有記「從可用變不可用」。

**21. 壓縮或過大的錯誤頁會蓋掉狀態碼。P2，信心 high（行為）、low（發生頻率）**
- 位置：AC-04、TR-14、TR-17、traceability.md:41-43（屬「Settled while writing this spec」）。
- 影響：
  - proxy 或 tunnel 若無視 `identity` 壓縮了 401、403、502 錯誤頁，Health 只說 `sent a compressed response`，使用者看不到真正原因。0.7.1 會顯示 `answered HTTP 502`。
  - `status` 已經拿到，文字卻沒有用上。

**22. 只留前 1000 筆會藏掉最新的 run 與最後的步驟。P2，信心 high（行為）、low（sessions 實際發生）**
- 位置：D5、M7、AC-11、AC-12。M7 已定案，此處只記非預期後果。
- 證據：sessions 由舊到新，超過 1000 時被藏的是最新的；`docs/site/tui.md:36` 卻寫「the most recently dispatched runs」。預設上限是 100，要換掉 tracker 的 server 才會遇到。trace 沒有步驟上限，超過 1000 步時看不到結尾，也就是最後的錯誤或結果。

**23. pane 走 `mark_malformed` 時，舊的 notice 可能留著。P2，信心 medium**
- 位置：TR-45（只涵蓋「a refresh within it」）、AC-11。
- 證據：`app.py:214-218` 在更新拋例外時改叫 `mark_malformed`，`widgets.py:244-248`、`:293-296`、`:336-339` 只清列。
- 影響：先前超過上限的 pane 會顯示一列 `?`，底框卻仍寫 `… N more not shown`。「變成不是 list」也沒有寫明要清除 notice。

##### 判定為預期後果，不列 finding

- 真正的 `MemoryError` 仍會結束 app（D7）。
- 兩個 slot 並行，所以同時可能有兩條連線。
- 超過 1 MiB 的 server 完全無法顯示（M9）。

##### 統計

P0：1（#1）。P1：5（#2、#3、#4、#6、#7）。P2：17。
