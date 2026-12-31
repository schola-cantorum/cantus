# T-0049 測試計畫的 metacognition 報告

- 執行模型：Claude Opus 5.6（`claude-opus-5-6`）。
- 我沒有 shell，**沒有執行任何程式**。以下是讀計畫、票、規格、程式碼與已安裝的 Textual 原始碼得到的推論。
- 路徑縮寫：
  - `<wt>` = `<repo>`
  - `<tx>` = `<wt>/.venv/lib/python3.13/site-packages/textual`
  - 計畫 = `<scratch>/plan49.md`
- **結論：有條件。O1 到 O6 我會擋**，在寫第一個測試之前要先改計畫。多數只是改文字；O2、O5 若維持原樣，要由使用者決定。

## 1. 目標對齊

**涵蓋。** 票的每條準則和它點名的 TR 都有列：

| 準則 | 列 |
|---|---|
| AC-07 | 1–4 |
| AC-08 | 5–10 |
| AC-13／TR-53 | 16 |
| TR-55 | 17 |
| TR-33、TR-34 | 12、13 |
| TR-42、TR-43 的取消部分 | 14 |
| C2-4、R2-9 | 15 |
| V2-2 | 19 |
| M4 | 20 |
| TR-58、TR-59 | 18 |

缺的是「`on_worker_state_changed` 看得到這兩個 worker」，只寫在契約清單，沒有列（見 O11）。

**與 T-0055 的切分（問題 1）：同意把編號放在本票。**
- 依據是票的 Deliverable（票 18–19 行）和 `late-answer`。
- `ticket-rules.md:68` 沒把 TR-30 至 TR-32 列給本票，請在計畫註明是提前做。
- 真 client 被取消時一定拋 `CancelledError`（`client.py:233-239`），所以編號只對「忽略取消的注入 client」有作用。

**`action_refresh`（問題 2）：維持 coroutine 是對的。** 契約第 4 項（`spec.en.md:222-224`）已規定它提早返回；改成普通方法會讓 `await` 直接失敗。

**「沒有已知偏離」（問題 3）：不成立。** 見 O2、O5、O8、O9。

## 2. 假設

| 假設 | 狀態 | 若不成立 |
|---|---|---|
| worker 結束後 slot 自然釋放 | **不完整**，見 O1、O2 | refresh 可能永久停擺 |
| Textual 先 unmount 再取消 worker | **對 `q` 不成立**，見 O3 | 注入的 client 被取消兩次，列 16 判不出 |
| 等 worker 結束是安全的 | 未驗證，見 O4 | `q` 卡住，或離開時多一個例外 |
| 繪圖與送 trace 之間沒有空隙 | 目前成立，因為中間沒有 `await`；計畫沒寫成不變條件 | 採用列 20 的備案就不成立，見 O5 |
| `prevent()` 只影響重建 | 在 `with` 內沒有 `await` 時成立。`<tx>/_context.py:20` 的堆疊是可變 list，各 task 複製 context 時會共用它 | `with` 內一旦 `await`，會吃掉使用者的事件 |
| 重建不送 highlight | 只涵蓋 `update_sessions`，見 O10 | 出錯路徑仍會送 |
| 重建前已排隊的選取事件 | 我查過，結果正確：處理時才讀游標。代價是多一個被取消的請求 | 屬於 T-0055（C2-16） |

**Packet 缺的輸入：** 計畫三處「(probed)」沒有附腳本或輸出。stage8-probe 的 README（81–82 行）只支持 `prevent` 那一項。

## 3. 推理缺口

### 我會擋的

**O1. worker 在開始之前被取消，refresh 的 slot 可能永遠不釋放**（嚴重度高，信心高）
- 證據：
  - `_start` 先把狀態設為 `RUNNING`，再建立 task（`<tx>/worker.py:400-401`）。
  - task 還沒跑就被取消時，`_run` 完全不執行，所以不會設成 `CANCELLED`（同檔 358–374）。
  - 除非有人呼叫 `wait()`，`is_finished` 會一直是 False。`_remove_worker` 倒是會執行（403–414）。
- 影響：若以 `is_finished` 或 `state` 判斷「結束」，之後的 `r` 和 tick 全被丟棄。
- 列 6、15 只在請求已扣住時取消，測不到。
- 判定方法：pilot 裡 `await app.action_refresh()` 之後立刻 `app.workers.cancel_all()`，再按 `r`，數請求。
- 條件：改用「worker 是否還在 `app.workers`」這類判斷，並在列 6、15 加上「開始之前被取消」。

**O2. 「worker 結束才釋放」與規格的「被取消就算結束」不同**（嚴重度中高，信心高）
- 證據：
  - refresh「ends when it has drawn, failed or been cancelled」（`traceability.md:18`）。
  - TR-29 的上限只算「not cancelled」的請求（同檔 151 行）。
- 影響：
  - 子類別在同一個 handler 裡 `cancel_all()` 再 `action_refresh()`，舊 worker 還沒結束，新的 refresh 會被默默丟掉。暫停時就完全沒有更新。
  - trace 也一樣。已取消但仍在收尾的請求，不該算「in flight」。
  - 若改成一取消就釋放，忽略取消的舊 refresh 仍會繼續問 `/health` 並畫出舊資料。所以 refresh 也需要編號。
- 條件：選定一種定義，並加「取消後不讓出事件迴圈就再刷新」和「取消後 0.3 s 才收尾」兩個邊界。維持原樣就是偏離規格，要由使用者決定。

**O3. 離開順序的前提對 `q` 是反的**（嚴重度高，信心高）
- `q` 的實際順序：
  1. ExitApp 讓 queue 收到 None（`<tx>/app.py:3766-3768`）。
  2. 主迴圈結束，`finally` 執行 `workers.cancel_all()`（3460–3465）。
  3. 之後 `run_async` 才呼叫 `_shutdown`，送出 Unmount（2286–2300、3744–3746）。
- 只有不按 `q` 就離開 `run_test()` 時，才是先 Unmount（2211–2215）。那次 probe 可能量的是這條路。
- 影響：
  - app 自己的取消是第二次；另一條路則是 Textual 補上第二次。
  - 真 client 撐得住（`client.py:236-238`，`tests/tui/test_client_deadline.py:490` 有測）。
  - 注入的 client 會在收尾途中再收到一次 `CancelledError`。列 16「取消後 0.3 s 才結束」的結果，因此取決於假 client 怎麼寫。
- 條件：改正敘述；只在 `not is_cancelled` 時取消，或乾脆只等待；列 16 寫明兩條離開路徑和假 client 對第二次取消的反應；契約清單加「可能被取消不只一次」。

**O4. 等待沒有上限，等待本身也會拋例外**（嚴重度高，信心中高）
- 例外：
  - `Worker.wait()` 對取消或失敗的 worker 會拋 `WorkerCancelled`／`WorkerFailed`（`worker.py:450-454`）。
  - `wait_for_complete` 只吞 `CancelledError`（`worker_manager.py:178-181`）。
  - 例外若從 `on_unmount` 漏出，`_shutdown` 會跳過 `_driver.close()` 和印出錯誤（`app.py:3746-3756`）。
  - 列 17 此時仍會收到 `WorkerFailed`，因此**誤判通過**。
- 上限：
  - 忽略取消的 client（列 11、14 就是這種）會讓 `q` 卡住。
  - 真 client 的 0.5 s 保底在 `aclose()` 裡（`client.py:339-348`），新順序把它排在無上限的等待之後。
- 條件：等待設上限並吞掉 `WorkerError`；列 16 加「忽略取消的 client」；列 17 加「`aclose` 恰好一次，原本的 traceback 有印出」。

**O5. 列 20 失敗時的備案違反票的規則**（嚴重度高，信心高）
- 計畫 23 行說失敗就先試「在窗格之間讓按鍵進來」。票 45 行說 status 1 是失敗，「the promise goes back to the user」。
- 備案還會在窗格之間插入 `await`：
  - Sessions 已換游標、舊 trace 仍可能畫上來。
  - 取消會留下畫一半的畫面。
  - 沒有任何列測這些狀態。
- 條件：改成「失敗就停下，交給使用者」；若採備案，補列並重新審查。

**O6. 列 14 沒寫畫面應該是什麼**（嚴重度中高，信心高）
- 只取消、不重畫的實作可以通過「its answer not drawn」，但畫面仍留著上一個 run 的步驟。計畫 17–18 行也只說「cancelled and nothing is sent」。
- 現況會立刻畫出 `(no session selected)` 或 `?`（`app.py:238-252`）。
- 條件：把這兩種文字寫進預期結果，並加「Sessions 更新時拋例外」的情形。

### 其他反對意見

**O7. 有些 R 列今天就是綠的，紅燈也會卡死**（嚴重度中，信心高）
- 計畫 52 行承諾會先跑過再改標記，但種類是核准內容的一部分，現在就看得出來：
  - 列 4：今天整列是綠的（`app.py:182-240`），應標 G。計畫的 mutation 清單沒有它的。
  - 列 6 的成功與失敗情形、列 5 的扣住期間，也是綠的。
  - 列 17 標 G，但 `WorkerFailed` 那半今天是紅的，應拆成兩列。
- 列 10 是上限判準，什麼都沒送也會通過，要同時斷言應送的請求確實送出。
- 列 1 在現行程式上，`run_test()` 會等不到 ready（`<tx>/app.py:2204`、`3438-3458`），紅燈就是永久卡住。`pyproject.toml` 沒有 pytest-timeout。請比照 T-0052 的計畫，每個測試設外層時限。

**O8. 「22 處呼叫 `await app.action_refresh()`」不正確**（嚴重度中，信心高）
- 實際是 17 處 `action_refresh()`，另有 3 處 `app._fetch()` 和 2 處 `app._tick()`（`tests/tui/test_app.py:594、623、636、674、700`）。後 5 處是私有方法；「nothing else in them changes」等於要求保留這些私有名稱。
- `test_app.py:594-595` 和 `700-701`：`_tick()` 改成只啟動 worker 後，緊接的「次數不變」斷言必過。最後一個斷言仍抓得到錯，但中間這個已沒有意義。
- 那 17 處後面本來就都有 `await pilot.pause()`。另外約 50 個 `run_test()` 的首次刷新也改成背景執行，計畫沒提。請統一說明何時用 helper。
- helper 若用 `wait_for_complete()`，會因被取消的 trace 而拋例外，也等不到之後才啟動的 trace。
- 規格說測試「do not read workers」（`spec.en.md:246-247`）。等待 `app.workers` 算不算偏離，要說清楚。

**O9. 時間判準容易在 CI 上閃爍**（嚴重度中，信心中高）
- 規格的「at once」是「已送出的訊息都處理完」（`traceability.md:25`），計畫改成 0.5 s，這是偏離。
- `pilot.press` 切換分頁時會等 0.3 s 的底線動畫（`<tx>/widgets/_tabs.py:665-674`、`app.py:2068`），再加兩次最長 1 s 的閒置等待，0.5 s 幾乎沒有餘裕。
- T-0053 已有前例：列 13 在 CI 的 3.10 和 3.11 失敗。
- 建議以 `pilot.pause()` 判斷，時限只當外層保護。
- 列 8 改成「等到第 5 次刷新，上限放寬」。列 5 的計時器情形沒寫間隔；60 s 時不會有 tick。

**O10. 更新拋例外時仍會送出 highlight 事件**（嚴重度中，信心高）
- `_draw` 的 `except` 直接呼叫 `mark_malformed()`（`app.py:230-234`），不在 `update_sessions` 的 `prevent` 裡。`clear()` 後再加一列會送出事件（`<tx>/widgets/_data_table.py:1729-1732`）。
- 請讓 `SessionsPane.mark_malformed` 也包進去，並在列 12 加這個邊界。

**O11. 契約清單有漏項**（嚴重度中，信心中高）
- `await app.action_refresh()` 不再把 client 的例外拋給呼叫者。以前子類別可以 `try/except` 接住，現在 app 會直接結束。
- 子類別呼叫 `workers.wait_for_complete()`，會等到或撞上這兩個 worker。
- 兩個 group 名稱會被子類別看見，要決定是否成為公開承諾。
- `on_worker_state_changed` 沒有測試列。這正是 C2-13 原本的抱怨：guide 聲明了沒測過的行為。

**O12. pilot 與真實執行的排程不同**（嚴重度低到中，信心高）
- `run_async` 在 Python 3.12 以上改用 eager task（`<tx>/app.py:2282-2283`），`run_test` 沒有。所以真實執行時 worker 會在 `run_worker()` 返回前就先跑一段。
- stage 8 只補到一部分。建議列 5、6、10、16 在 3.12 以上另以 eager factory 跑一次。

**O13. 傳 coroutine 物件給 `run_worker`**（嚴重度低，信心中高）
- worker 未開始就被取消時，會印出「coroutine … was never awaited」。請改傳函式或 `partial`。

**O14. 列 3 的「`Down`，after Enter」無法判定**（嚴重度低，信心高）
- Enter 後已切到 Inspector。TR-24 只要求「after a cursor move」（`traceability.md:145`）。

**O15. 列 19 的「counts only when」有歧義**（嚴重度低，信心中高）
- 可能被讀成「不算，重跑」。依票 34 行和 `ticket-rules.md:53`，r1 沒出現就是失敗。

**O16. 「三者走同一個方法」沒說是哪個**（嚴重度低，信心中）
- 若是 `action_refresh`，子類別覆寫它就會在每次 tick 被呼叫；現在不會。請寫明是私有方法。

**O17. M4 的餘裕比計畫寫的小**（嚴重度低，信心高）
- `refresh-key.txt` 只有 18 次按鍵，且全在 140x40，最慢 0.86 s（機器忙碌時）。`r` 在 80x24 沒量過。列 20 有 160 次計時，一次超過 1 s 就失敗。
- 建議在第一個可用的切片就先試量，輸出照票的規則保留。

## 4. 替代方案

**反對這份計畫最強的理由：** 它最依賴的兩件事，也就是 slot 何時釋放、離開時的順序，都建立在沒查清楚的 Textual 內部行為上；而現有的列在這兩點出錯時，多半仍會通過。

| 做法 | 得到 | 代價 |
|---|---|---|
| `on_unmount` 只等待（有上限），取消交給 Textual 的 `cancel_all()` | 程式更少；`q` 時只取消一次 | 依賴 Textual 在兩條離開路徑都會取消，要用測試固定 |
| trace 用 `run_worker(..., exclusive=True)` 放在自己的 group | 不必自己取消前一個 | 幾乎沒有；編號仍要保留 |
| 用 app 自己的 asyncio task，不用 Textual worker | O1、O3、`WorkerFailed` 和多出的 worker 事件都消失 | 違反規格的 worker group 決定（`spec.en.md:186-187`）、TR-26 和契約第 7 項，要使用者同意。我不建議 |

我傾向採用前兩項。

## 5. 建議判定

**有條件。**

動手寫測試之前要滿足：
1. O1、O2：定下 slot 的釋放規則，並補上邊界。
2. O3、O4：改正離開順序，等待設上限並處理例外，擴充列 16、17。
3. O5：備案改為交給使用者。
4. O6：列 14 寫明畫面文字。

O7 至 O10 請一併修正，成本低。O11 至 O17 可以在實作中處理，但要記錄。

**要給使用者看的偏離：** O5；O2、O8、O9 若維持原樣也是。

**沒有查證的部分：**
- 上述推論都沒有實跑。O1、O3 最值得先花幾分鐘 probe。
- 三處「(probed)」的原始輸出，以及使用者授權的原話。
- zh-tw 頁面、T-0054 的 traceback frame、`verdict.py` 的細節。
- 只看了已安裝的 Textual，沒查 `textual>=8,<9` 的其他版本。
- Windows 和其他終端機。
