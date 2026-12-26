# T-0057: the challenger's report on the first draft, and the answers

`harness-challenger` (Opus, fresh, position packet), 2026-12-26. It read the first draft of the plan, the table and the two texts. The report is below as returned, with the
machine's paths taken out. Verdict: conditional. The conditions are met in the second draft, except where this table says otherwise.

| Objection | Taken? | What was done, or why not |
|---|---|---|
| O1: S6, S7 and S9 incomplete | yes | guide C5, P1, P3; CHANGELOG (workers, the 80 characters); `contract-items.md` corrected. The selected run that is gone stays out of the CHANGELOG: too small for a reader of that list |
| O2: a user of the command misses changes that stand in N5 | yes | name lookup, connection and system proxy settings are in C3 and the CHANGELOG. Cookies are not: `cantus serve` sends none |
| O3: the guide's title promises the whole release | in part | one sentence points to the CHANGELOG for Discord; the rest is on the list for the release |
| O4: page sentences change before the release | **set aside** | the task of 2026-12-26 asks for it, now that the version is known. Discord pages included, because the same word would stay wrong there; decision 7. **For the coordinating session** |
| O5: row 3 can pass while an item is missing | yes | tokens by spec item, comments taken out, no `T-0068` marker; the probe names its build and gets T-0068's lines after the merge |
| O6: a caller can meet an exception group | yes | N4 and item 32 |
| O7: the ticket has to point to the reasons | yes | the ticket's Comments |
| O8: `reachable=False` described wrongly | yes | guide C3, P4; CHANGELOG |
| O9: the Inspector does not tell "unreachable" | yes | CHANGELOG |
| O10: not every bad proxy setting gets the line | yes | C1, CHANGELOG |
| O11: keys during an automatic refresh worked in 0.7.1 | yes | C5, CHANGELOG |
| O12: what 0.7.1 said about a slow endpoint | yes | C3 |
| O13: the rule for the highlight | yes | C5, CHANGELOG |
| O14: which exceptions and which calls | yes | A2, A3, CHANGELOG, items 36 and 38 |
| O15: `wait_for_complete()` does not cover the steps of a run | yes, by reading | A1 says so and gives a way that does. Tried with steps that take 0.3 s: one wait was enough there, and no `WorkerCancelled` came. The advice rests on Textual's code, which waits for the workers that exist when it is called |
| O16: smaller ones | yes, but one | all changed but "`client closed` has no constant": a new constant would be a product change. N5 says what to do instead |
| O17: clipboard | yes | item 16, CHANGELOG |
| O18: how to avoid the SOCKS crash | yes | CHANGELOG. That this crash exists is in the public repository: the ticket, the client's docstring, and the security report. **For the coordinating session,** whether that is enough |
| O19: the release-note skill | yes | decision 8; the first draft had used it |
| O20: a block that depends on 0.1 s | yes | 1 s |
| O21: this file | kept | the task asks for it |
| O22: when stage 8 fails | yes | in the plan |
| O23: which commit is the last | yes | the stricter reading |
| A3, A4: no output, no build identity | yes | `guide-blocks.txt`; the first line of the probe |
| Alternative 1: number each entry of the lists | yes | last table of `contract-items.md`, 60 entries |
| Alternative 2: tokens by item | yes | row 3 |
| Alternative 3: run N2's example in CI with a server | no | `tests/tui/test_client_deadline.py` holds that value against a real loopback server; the example is one comparison |
| Alternative 4: take the sentences of the TUI page | yes, in meaning | C3, C5, P4 |
| Alternative 5: page sentences with the release | no | see O4 |

## The report

# T-0057 階段 5 metacognition 報告

**結論先講：有條件。** 規劃的骨架站得住，但兩份草稿還不能當定稿：
- AC-16 目前沒有滿足。spec 十二項裡有三項沒有寫全，而第 3 列的 token 測試照樣會綠。
- 至少八句話跟 `main` 的程式碼或既有紀錄不符。

路徑縮寫（全部在 `` 底下）：

| 縮寫 | 絕對路徑 |
|---|---|
| GUIDE | `.proj.specs/0005-tui-availability/reports/T-0057/draft-guide.md` |
| CL | 同資料夾 `draft-changelog.md` |
| ITEMS | 同資料夾 `contract-items.md` |
| PLAN | 同資料夾 `test-plan.md` |
| SPEC | `.proj.specs/0005-tui-availability/spec.en.md` |
| 票 T-00NN | `.proj.tickets/0005-tui-availability/T-00NN-*.md` |
| app / client / widgets | `cantus/tui/{app,client,widgets}.py` |

我沒有 shell，以下全部靠閱讀，沒有執行任何東西。

---

## 1. 目標對齊

方向正確：一個 CHANGELOG 小節加一份 guide，再加一次單一 build 的完整 harness。偏差如下。

**O1（信心高）AC-16 還沒滿足：spec 十二項有三項不全，ITEMS:95 卻寫「Each is in the CHANGELOG and in the guide」。**
- **S9 後半，兩份都沒有。** SPEC:235 是「`format_dataflow` cuts the two values of an edge line to 80 characters」，票 T-0056:63 也有，程式在 widgets:176-177。
  - GUIDE:571-573 只寫 `format_step()` 500、`format_inspector_header()` 80；CL:18 相同。
  - ITEMS 第 47 項就已經漏掉它。
- **S7，CHANGELOG 沒有。** SPEC:230-231 是「a subclass's `on_worker_state_changed` sees them and `workers.cancel_all()` ends them」。
  - CL 全文沒有這兩個名字，也沒說 app 有自己的 worker；CL:15 只說測試要 `wait_for_complete()`。
  - ITEMS 第 44 項以 `wait_for_complete` 代替，那其實是 S4 的內容。
- **S6 後半，兩份都沒有。** SPEC:229 是「When the selected run is gone, the Inspector shows `(loading…)` for the first row」。票 T-0056:78 的「the cursor goes to the first row」也沒有寫進任何一份。
- 什麼能確定：在兩份草稿搜尋 `cancel_all`、`80`、`first row`、`第一列`。

**O2（信心中高）只用命令的學生，拿不到「全部在一處」。** GUIDE:16 要他們只讀 C 條目，但有些命令也看得到的改變只寫在 N5（GUIDE:341-343）：
- 每次請求都重新查主機名稱，查不到就顯示連不上；0.7.1 靠既有連線可以繼續（票 T-0052:70-72）。
- 不保留 cookie。
- proxy 設定每次請求重讀。

CL:34 也沒提名稱查詢。確定方法：請只讀 C 條目的人回答「DNS 壞掉時，畫面有什麼不同」。

**O3（信心中）guide 的標題是整個 0.7.1 → 0.7.2，內容只有 epic 0005。** 同一版還有 T-0066 的 Discord 行為改變：遇到 `4004`、`4014` 會停止連線，持續遇到 `op 9` 時改為一直重試。GUIDE 完全沒提。PLAN:81 留給發版的只有 CHANGELOG 導言，沒有 guide。加一句指向 CHANGELOG 就夠，或列入 PLAN 的「Left for the release」。

**O4（信心中低）頁面改寫的時機。** 票 T-0057:48 寫的是「Take that sentence out, or give it the version, **when that release is made**」，PLAN 第 9 列則在發版前就改成「come with version 0.7.2」。現在的句子在發版前後都成立，改完後會指向還不存在的版本。順帶一提，兩頁 Discord 不在票的範圍內（PLAN:20 有說理由）。這一點請協調 session 明確決定。

---

## 2. 假設

| # | 假設 | 狀態 | 不成立時 |
|---|---|---|---|
| A1 | ITEMS 的每一項都照表交付 | 大多成立。**不成立的有第 32 項的理由（O6）、第 47 項不全（O1）、第 38 項過寬（O14）、第 16 項的理由（O17）** | AC-16 的「不寫的理由」站不住 |
| A2 | 第 3 列的 token「shows naming only」 | **比這更弱。** 它連「有沒有提到」都保證不了（O5） | 綠燈不能當作 AC-16 的證據 |
| A3 | 24 段全部照說明執行過 | **未驗證。** T-0057 資料夾裡沒有這次的輸出檔，PLAN 第 10 列把 `guide-blocks.txt` 排在之後 | 只有口頭陳述 |
| A4 | 兩份 probe 輸出分別來自 0.7.1 與 `1d5e8e4` | **檔案本身無法證明。** `contract_probe.py` 不印版本、commit、Python 或 `cantus.__file__`，兩個輸出第一行都是 `exports:`。內容與預期一致，我沒有理由懷疑 | 最終 wheel 的比對也沒有身分。補印一行即可 |
| A5 | 不必重跑基準，因為「each scenario's ticket has its record of it」（PLAN:70） | **對 `label` 不成立。** `.proj.specs/0005-tui-availability/reports/stage8-probe/README.md:70` 寫「`label` was not run on this build」；我只找到它在三個票 build 上的紀錄 | 結論（不重跑）仍成立，因為票沒有要求基準；但理由要改 |
| A6 | runner 禁用 socket，所以 `TIMED_OUT` 只能手動 | 前半成立（`runner.py:45-56`）。**「所以」不成立：** 限制只在 page runner，新的測試檔可以自己開 loopback server | 見第 4 節替代方案 3 |
| A7 | T-0068 會先合入 | 未驗證，倉庫裡沒有這張票的檔案 | 第 20 項沒有來源，PLAN 第 9、14 列與階段 8 都要等 |
| A8 | 版號維持 0.7.2 | 使用者已決定 | 檔名、錨點、測試與兩頁文字都要改 |

---

## 3. 推理缺口

### 3a. 各列可能全綠，AC-16 卻沒滿足（題 4）

**O5（信心高）**
- `wait_for_complete` 讓缺少的 S7 過關，`format_dataflow` 讓缺少的 S9 後半過關。S6 後半、S3 的 `identity` 與 cookie 沒有對應的 token。
- **`--poll-interval` 的 token，只有佔位註解也會綠。** `tests/docs/test_release_records.py:99-103` 的 `_code` 只去掉 fence，不去掉 HTML 註解。GUIDE:93 與 CL:10 的註解裡正好有反引號包住的 `--poll-interval`。確定方法：對現在的草稿跑第 3 列。
- PLAN 第 11 列說「only T-0068's lines may differ」，但 `contract_probe.py` **沒有任何一行測 poll interval**，所以第 5 項在最終 wheel 上不會有證據。
- 逐條對照只剩第 12 列（P）把關，而這份對照表自己就漏了 O1 那幾項。

**O6（信心高）第 32 項「groups … neither, no caller meets them」與既有紀錄相反。** `.proj.specs/0005-tui-availability/reports/T-0054/stage8/proxy-port-bearer.txt:163` 顯示，proxy 的 port 是 99999 時，`snapshot()` 丟出的就是 `ExceptionGroup`。GUIDE:276 叫人「Catch the type」，但 `except OverflowError` 接不到它。

**O7（信心中）** 票 T-0057:21-23 要的是「either in the guide or listed **here** with the reason」，「here」是票本身。PLAN 沒說票會指向 ITEMS。

### 3b. 草稿中不正確、誤導或說過頭的句子（題 2）

**O8（信心高）`reachable=False` 的意思寫錯，共三處。**
- GUIDE:115「neither request reached the server」、GUIDE:711 同句、CL:20「兩個請求都沒有連到 server」。
- app:65-67 的 `_reached` 在連線中途斷掉、回應不是正常 HTTP 時也是 False，這時請求已經到了 server。widgets:644-645 的說明是「the connection was not made, it broke, or what came was not proper HTTP or was refused for its framing」。
- TUI 頁的寫法是對的，照抄即可。這正是要用來更正 T4 的句子，不能再錯一次。

**O9（信心高）** CL:26「Health **與 Inspector** 會分辨『連不上』…」。Inspector 不會：app:88-96 在連不上時回傳 `None`，畫面是 `(no recorded steps for this run)`，跟沒有步驟時一樣（traceability 2.2 也這樣寫）。

**O10（信心高）「proxy 設定不能用時印一行，不再印 traceback」說過頭。**
- 位置：CL:9、GUIDE:38-39。
- 反例是 O6 那份紀錄：proxy port 超出範圍時仍是 traceback，狀態 1；harness 的 `proxy-port` 情境就是這樣設計的。
- `SSL_CERT_DIR` 設錯也沒有那一行（票 T-0054:138）。
- TUI 頁寫「When it **finds at the start** that …」，加上這個限定就對了。

**O11（信心高）** GUIDE:131「In 0.7.1 a key had to wait for the answer」與 CL:42「以前要等 server 回答才會處理按鍵」，**對自動刷新不成立**。`.proj.specs/0005-tui-availability/reports/T-0052/stage8/baseline.txt:8`：基準在自動刷新遇到慢 server 時，29 次按鍵最慢 0.06 秒。只有啟動、`r`、移動游標與 Enter 之後才會卡住。

**O12（信心中高）** GUIDE:103-104「`/introspection timed out`, where it said `server unreachable`」。0.7.1 只有兩個端點都沒回應才這樣顯示；只有 `/introspection` 逾時是 `/introspection unreachable`。一直慢慢傳時則什麼都不說：`baseline-poll-slow.1.txt:34` 仍是 `up · cantus stub`。

**O13（信心高）高亮的規則說錯。** GUIDE:132-133「After a refresh the highlight stays on its row」與 CL:44「高亮會留在原本那一列」，只在那一列的 id 沒變時成立。清單位移時它跟著 run 移動，找不到時到第一列（widgets:376-379）。P3（GUIDE:705）寫對了，C5 沒有。

**O14（信心高）A2、A3 與 CHANGELOG 對取消與例外的說法。**
- GUIDE:538「After another `BaseException` … the refreshes stop without a word」。票 T-0049:92 明說 `SystemExit`、`KeyboardInterrupt` 會結束程式，`CancelledError` 之後下次刷新會再問。這也和 A3 的「Let `asyncio.CancelledError` pass」打架。ITEMS 第 38 項同樣過寬。
- CL:16「選了別的 run … 時，進行中的呼叫會收到 `CancelledError`」。選 run 只取消取步驟的呼叫（app:355-358），`snapshot()` 與 `health()` 不受影響。
- GUIDE:548-549 沒寫刷新也會取消呼叫（選中的 run 不見了，或沒有可用的 id，票 T-0049:81）。

**O15（信心高，細節另標）`wait_for_complete()` 的建議不夠。**
- Textual 的 `worker_manager.py:172-181` 只等呼叫當下存在的 worker，而取步驟的 worker 是在刷新的最後才開始（app:311）。照 GUIDE:351 與 CL:15 做、再讀 Inspector 的測試，可能讀到 `(loading…)`。
- 作者自己的 `contract_probe.py:196-199` 就重複等了四次；`tests/tui/` 裡也沒有任何測試使用這個方法。
- 信心中：若清單裡還有尚未結束的已取消 worker，`worker.py:453-454` 會丟 `WorkerCancelled`。確定方法：用取步驟要 0.1 秒的 client 讀 `InspectorPane.body`。

**O16（較小，除另標外信心高）**
- GUIDE:30-31「All of them were run on both versions」不正確：after 區塊只在新版跑（`guide_blocks.py:60-64`）。
- CL:7「只會受到**前兩項**影響」：T-0068 的項目插在第二位之後就變成三項，佔位處沒有提醒。
- GUIDE:5-6「when it cannot start … it was 0」：缺 `tui` extra 時，0.7.1 本來就是狀態 1（`cli.py:481-487` 與 0.7.1 的 CHANGELOG）。
- GUIDE:19「**One thing** has not changed」只寫 proxy 與 `localhost`，CL 列了四項。ITEMS 第 105、106 列說 guide 開頭也有「a port taken over」與「server 送回的內容會顯示」，實際沒有。
- GUIDE:185「each of the three new ones」：`client closed` 也是新值，卻沒有常數。N2 又叫人別比對其他文字，所以 `except RuntimeError` 沒有被支持的替代寫法（信心中）。
- GUIDE:214-221 標題說「the types differ」，卻沒列型別。壞 URL 是 `httpx.InvalidURL`，不是 `ValueError`（probe-main 第 16、17 行），照 N3 只寫 `except ValueError` 會漏接。
- GUIDE:110-113 的 `CantusTUI(...).run()` 替代做法不會把當掉變成狀態 1（`cantus/tui/__init__.py:66-67` 是自己讀 `return_code`），等於失去 C1。文中沒說（信心中高）。
- CL:52「故障或不可信的 server **不再能**讓 `cantus tui` 結束或停住」是絕對句。TUI 頁自己說剛刷新完按鍵可能還要等，實測最慢 0.93 秒，忙碌時會超過 1 秒（信心中）。
- CL:3 的導言沒提 5 秒與 1 MiB，這卻是最可能讓原本能用的 server 變成不能顯示的一項（信心中）。
- GUIDE:15 說沒用 TUI 的人不受任何條目影響，但 I1 影響所有裝了 `[tui]` 的環境（信心低）。
- GUIDE:699、CL:19 說 pane 少兩列兩欄：在 `cantus tui` 裡，Sessions、Queue、Health 原本就有框（票 T-0056:70）。

### 3c. 六份清單逐條對照（題 1）

除下列各點外，每一條我都在 ITEMS 找到對應。

| 票 | ITEMS 沒有、也沒有理由 | 有列，但不在表上寫的地方，或理由不對 |
|---|---|---|
| T-0052 | 晚到的 404 對步驟是錯誤 | 第 20、22 項「經 proxy」的部分，N2 沒寫 |
| T-0053 | chunk 框架與 `1xx` 只受期限約束（票:75） | 第 24 項有理由，可接受 |
| T-0056 | 游標到第一列（票:78 後半）；步驟與路徑上方的行不計入 50,000（票:61、72） | 第 47 項漏了 80 字元 |
| T-0049 | 「離開」從何時算起、自己取消 `run_async()` 不算（票:88）；游標移動取消呼叫時若丟例外仍會當掉（票:86）；刷新造成的取消（票:81） | 第 38 項過寬 |
| T-0055 | 幾次移動一起被處理時只送一個請求（票:68），這讓「one request for **each** run」成為上限而非定值；`update_sessions` 內移動游標的規則（票:71 後半） | O17 |
| T-0054 | `repr` 會連路徑裡的 `@` 一起遮、主機可能顯示錯（票:137）；`SSL_CERT_DIR` 沒有那一行（票:138） | 第 4 項 `api-key` 開頭空白，表說在 C1、N3，兩處都沒有；第 32 項見 O6 |

**O17（信心高）** 第 16 項說不寫剪貼簿是因為「0.7.1 empties it as well」。票 T-0055:72 說有一部分是新的：0.7.1 原本當掉的地方，現在改成清空剪貼簿。

另外，第 15 項標為 P，但 probe 只測了重複 id，沒測沒有 id 的情況。

### 3d. 任務限制（題 3）

- **O18（信心高）違反「how to avoid it」：** CL:59 的 SOCKS 項目只說會當掉，沒說怎麼避免。寫法可以是取消指定 SOCKS proxy 的變數，不要叫人換一個能用的。
- 這個情況在公開文件與 0.7.1 的 CHANGELOG 裡沒有，只在倉庫的票、安全報告與 `client.py:11` 的 docstring。倉庫算不算「already public」請協調 session 認定（信心低）。
- 兩份草稿沒有標頭形狀，沒有「其他修正正在準備」的說法，也沒有動 T-0066 的項目。ITEMS:44 只寫框架條件被省略，可接受。
- PLAN:5 寫出了 `--poll-interval` 會卡死而且正在修。若在 T-0068 公開前推送，等於先公開（信心低）。

### 3e. 流程

- **O19（信心高）計畫完全沒提 `/tw-emoji-release-note`。** traceability TR-61 寫「through `/tw-emoji-release-note`」，AGENTS.md 硬規則 5 也要求。T-0066 的前例是每次修改後都過 sanitizer。草稿是否已用過這個 skill，packet 沒說，請補。
- **O20（信心中）A1 的 before 區塊可能在 CI 忽紅忽綠。** GUIDE:365 靠 `sleep(0.1)`，要在 0.1 秒內讀到「0」；`check_blocks` 同時跑四個 subprocess，CI 又有三個 Python 版本。SPEC:253 也要求不要靠 sleep。改成 1 秒左右就能避開。確定方法：在忙碌的機器上以 Python 3.10 重複跑。
- **O21（信心低）** PLAN:85 要引用 `challenger.md`，但 orchestration 文件說這份報告留在對話、不存檔。前幾張票已有這樣的前例。

### 3f. 階段 8（題 5）

**大致滿足票的要求。** 我從 `run.py` 數過：全部 49 個情境，不指定名稱時 47 個，加上 `label` 與 `socks-crash` 剛好補齊；3.13 與 3.10 的 `quit-` 也都有。還缺：
- **O22（信心中）** 沒寫失敗時的規則。ticket-rules 第 3 節：`control` 通過而單次按鍵超過 1 秒就是失敗，不能重跑到過為止。`wide-permissions` 曾在合併後的 build 上因機器忙碌跑出 1.41 秒，這不是假想的情況。
- **O23（信心中）**「last commit that changes a shipped file」有兩種定義：workflow.md:166 指 `.proj.*` 以外的任何檔案，ADR-0018 指改動套件的最後一個 commit。請指明是哪一種。
- T-0068 需要自己的證據（見 O5），不能只寫「if it adds one」。

---

## 4. 替代方案

**最強的反對理由：** 這張票的價值在於「完整」與「正確」，而這兩件事都只由 P 列把關，機械測試只查格式與名字。草稿目前就有 O1、O8、O9 這類錯誤，三項不全的 spec 項目還通過了作者自己的 S1 到 S12 對照，所以「交給階段 6 的 reviewer」不是足夠的安全網。

1. **以清單的每一條為單位，不以合併後的 57 項為單位。** 給每條編號（例如 T-0052/1），一條對一個去處或一個理由，測試只查編號齊全。
   - 代價：表變長。好處：漏掉的一眼看得到，3c 那些缺口當初就會出現。
2. **token 按 spec 項目分組。** S7 用 `on_worker_state_changed` 與 `cancel_all`，S9 加 `80`，S3 加 cookie；比對前先去掉 HTML 註解，並禁止留下 `T-0068` 標記。
   - 代價很小。仍然不能證明內容正確。
3. **N2 的範例用新測試檔自己的 loopback server 執行，** 不經 page runner。
   - 代價：一個小 server。好處：最重要的常數在 CI 有保護，不必只靠手動一次。
4. **草稿的說法直接沿用 TUI 頁已審過的句子**（`unreachable`、高亮、啟動檢查）。
   - 代價：較長。好處：O8、O10、O13 一次解決，兩處也不會互相矛盾。
5. **頁面的版本句留到發版 commit 再改。**
   - 好處：符合票的原文。代價：發版時多一步，而且第 9 列要跟著移走。

已拒絕的四個替代方案，我認為拒絕得有理。

---

## 5. 建議判定

**有條件。** 動手寫測試前的條件：

1. 補齊 S6、S7、S9 缺的部分（O1），並修正 ITEMS:95 與第 16、32、38、47 項。
2. 更正 O8 到 O15 的句子，以及 O16 裡標為高信心的幾項。
3. 第 3 列改為按 spec 項目取 token，並讓佔位註解無法過關；probe 加上 T-0068 的行與 build 身分（O5、A4）。
4. SOCKS 那一項補上避免方法（O18）。
5. 3c 列出的每一條，寫進 guide，或寫下不寫的理由，並從票指向它（O7）。
6. 計畫寫明 CHANGELOG 經過 `/tw-emoji-release-note`（O19），以及階段 8 的失敗規則（O22）。

O2、O3、O4 請協調 session 明確選擇，不必都照我的建議。

**沒有檢查的：**
- 沒有執行測試、probe、guide 區塊或 harness；「24 of 24」只看到陳述。
- 0.7.1 的行為只從 probe 輸出、基準紀錄與舊文件推得，沒有讀 0.7.1 的原始碼。
- 沒有逐一驗證草稿連到 TUI 頁的錨點；`check_format` 也只查同一頁內的錨點。
- 沒有全面檢查台灣用語。
- 階段 6、7 的 reviewer findings 不在此裁決，引用的安全報告只用搜尋讀了相關行。
