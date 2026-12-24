# T-0055 測試計畫：metacognition 檢查報告

**做法。** 我只讀文件與原始碼，沒有執行任何程式。標「推論」的地方是從原始碼或既有量測推出來的。packet 沒有缺少必要的輸入。

**檔案代號**（根目錄 `<repo>`）

| 代號 | 檔案 |
|---|---|
| PLAN | `<根>/.proj.specs/0005-tui-availability/reports/T-0055/test-plan.md` |
| TR、SPEC | `<根>/.proj.specs/0005-tui-availability/traceability.md`、同資料夾的 `spec.en.md` |
| TICKET | `<根>/.proj.tickets/0005-tui-availability/T-0055-inspector-says-loading.md` |
| APP、WID、TXT | `<根>/cantus/tui/` 的 `app.py`、`widgets.py`、`_text.py` |
| BG | `<根>/tests/tui/test_background.py` |
| DT、RE、DOM | `<根>/.venv/lib/python3.13/site-packages/textual/` 的 `widgets/_data_table.py`、`reactive.py`、`dom.py` |

**反對意見總表**

「擋」的意思是：計畫表核可（也就是第一個測試）之前要處理。

| Id | 一句話 | 信心 | 擋 |
|---|---|---|---|
| O1 | rebuild 讓 run 換到別列、請求又在途時，保留值的「列」沒說要更新，也沒有任何一列測得到 | 高 | 擋 |
| O2 | 直接呼叫公開的 `update_sessions` 後，現在會畫的答案會被丟掉；暫停時 `(loading…)` 一直留著 | 高 | 擋 |
| O3 | 已被取消的舊答案若也觸發「忘記保留值」，沒有任何一列會發現 | 高 | 否 |
| O4 | 「Textual 沒有 hook」不成立，因此漏掉一個能同時解決 O1、O2、O3、O9 的設計 | 高（hook 存在），中高（設計可行） | 擋 |
| O5 | 「每次刷新要重新格式化 1 MiB」不成立，而 `update_header` 就是因為它才被選中 | 高 | 擋 |
| O6 | `update_header(session)` 沒有 run id，可能畫出兩個 run 混在一起的標題 | 中 | 否 |
| O7 | 學生覆寫 `show_run` 時會被 `update_header` 繞過，契約清單沒寫 | 高 | 否 |
| O8 | 依既有量測推算，多畫一次很可能超過 1 秒；應該先用原型量 | 中 | 擋（建議） |
| O9 | 第 14 列「run is gone」的期望值，在最自然的測試資料下與設計相反 | 高 | 否 |
| O10 | 偏離 spec 的地方不只一項，而且都該由使用者決定 | 高 | 否 |
| O11 | TR-30、TR-31 沒有列 | 高 | 否 |
| O12 | R/G 標籤對的是 `ec8de4c`，但計畫自己的規則比的是「該 slice 之前的程式」 | 中 | 否 |
| O13 | 第 9 列把「立刻有新值」混進 G 列 | 中高 | 否 |
| O14 | 第 21 列「by the missing text」有歧義，新欄位缺正向對照 | 中 | 否 |
| O15 | 第 14、14b 列沒說怎麼證明交錯真的發生 | 中 | 否 |
| O16 | 契約清單還漏幾項 | 中 | 否 |
| O17 | 排隊中的 Enter 遇到 rebuild，沒有列 | 低 | 否 |

## 1. 目標對齊

計畫回答了目標。立刻換標題、`(loading…)`、不留別的 run 的步驟，三件事都有列。九個帶過來的 finding 都有列：C2-3（3、6b）、C2-4（15）、C2-8（11）、C2-9（9、10）、C2-10（13）、C2-13（7b、18）、C2-16（14、14b）、K2-6（7）、K2-7（5）。安全審查的 C1 在第 12 列。

**比目標少的地方**

- **O11：TR-30、TR-31 沒有列。**
  - TICKET:23 列出 TR-30 至 TR-32，TICKET:58 說「Here they are G rows」。PLAN:41-68 沒有任何一列引用 TR-30 或 TR-31。
  - T-0049 的測試（BG:421-455）還在，但計畫沒有說由它們承接，也沒有為它們指定 mutation。收票的 coverage 表會對不上。
  - 釐清：在 PLAN 搜尋 `TR-30`。

- **O2：packet 要求 T-0049 給的東西不能少，這裡少了一個。**
  - 現在的答案只比對 id（APP:323）。直接呼叫 `SessionsPane.update_sessions` 後，游標會跟著 id 到新的列，答案照樣畫出來。
  - 新設計比對（列、id）（PLAN:14、26）。列變了就不畫，並忘記保留值。但 `update_sessions` 在 `prevent` 裡執行（WID:310），不會有「still to come」的 event。
  - 具體順序：r0 的 trace 在途 → 子類別呼叫 `update_sessions([new, r0])` → 答案到達。現在會畫出來；新設計會丟掉，`(loading…)` 留到下一次刷新或選取。暫停時要等 `r`、Enter 或移動游標。
  - 如果畫面上本來是 r0 的 trace，下一次刷新還會把它換成 `(loading…)`，因為保留值已經忘了。
  - PLAN:90 說這種情況「as today」，這句話不成立。
  - 釐清：用 pilot 扣住 trace，照上面的順序做一次，比較 `ec8de4c` 與新版。

**超出目標的地方**

- 新的公開方法 `InspectorPane.update_header`。它不在凍結 spec 的契約清單裡。必要性見 O5。

## 2. 假設

| 假設 | 狀態 | 不成立時 |
|---|---|---|
| 「（列、id）加上忘記」涵蓋所有順序 | **不成立**，見 O1、O2、O3、O9 | 答案被丟、`(loading…)` 留住 |
| 重畫兩次仍在 1 秒內 | 未驗證，既有數字偏向不利，見 O8 | 整張票停下 |
| 只有兩個既有測試要改 | 我逐一讀過 `test_background`、`test_malformed_data`、`test_bounds`、`test_failed_answers`、`test_app`、`test_server_values`、`test_tui_page`，**同意，沒找到第三個** | 影響小 |
| R/G 標籤對 `ec8de4c` 正確 | 大致正確，但比較基準不對，見 O12 | 要改列的種類並補 mutation |
| 被丟掉的答案後面一定還有 event | 在 app 自己的路徑裡成立；在 `prevent` 之下不成立（O2） | 同 O2 |
| Textual 沒有「highlight pending」的 hook | **不成立**，見 O4 | 選擇的理由消失 |
| app 保留答案就要重新格式化 1 MiB | **不成立**，見 O5 | 同上 |
| `keys.py` 是最壞情況 | 對「標題加答案各畫一次」成立：`source` 與 `status` 每次都不同（`keys.py`:50-57、74），Inspector 在前面 | — |

**O8：M4 的餘裕比計畫寫的小，而且很可能不夠。**

- PLAN:70 與 packet 說先前最慢是 0.91 秒。前兩個 wheel 用同一設計量到 **0.93 秒**（`<根>/.proj.specs/0005-tui-availability/reports/T-0049/measure/` 的 `keys-first-slice.txt`:4、9 與 `keys-wheel-00a5872.txt`:23）。餘裕是 0.07 秒。
- T-0056 的 `measure/ticket-build.txt`:13 記錄一份占滿 50,000 字的 trace：單次停頓 0.19 秒，一次刷新合計 0.37 秒。當時一次刷新會畫不只一次，所以我推論畫一次約 0.19 秒。
- 新設計在刷新時多畫一次整份內容。Textual 對新的 `Content` 會重新換行，算高度時一次、render 時再一次（`<根>/.venv/lib/python3.13/site-packages/textual/content.py`:595-618、714-750）。0.93 加 0.1 至 0.2 秒會超過 1 秒。
- 計畫把第一次量測排在六個 slice 加上 6、6b、17 之後（PLAN:68、74）。結果若是失敗，票就停下，前面的工作可能要重做。
- 釐清：在 `ec8de4c` 上做只含「重畫標題」的丟棄式原型，先跑四次 `keys.py`。這比先寫十個 slice 便宜。

## 3. 推理缺口

### 走過的交錯順序

| 順序 | 設計的結果 |
|---|---|
| Down → rebuild（r1 還在）→ event | 正確，一個請求 |
| Down → r0 的答案 → Up → 兩個 event | 正確，靠「忘記」，多問一次 |
| Down → r0 的答案 → rebuild → event | 正確，一個請求 |
| 連續 Down，處理第一個 event 時游標已在 r2 | 正確，直接問 r2 |
| 子類別取消（plain、eager）→ `r`、tick、Enter | 正確 |
| eager 且答案立刻到 | 正確，前提是先保留、先畫、再啟動 worker |
| **請求在途 → rebuild 讓 run 換列 → 答案** | 取決於保留的列有沒有更新：**O1** |
| **請求在途 → 子類別 `update_sessions` 換列 → 答案** | 丟掉要的答案：**O2** |
| **換了 run → 被取消的舊呼叫才回答** | 取決於檢查順序：**O3** |
| **Down 到 r3 → rebuild 後 r3 沒了，第一列是 r0 → event** | 不送、不取消、不畫 `(loading…)`：**O9** |
| **同 id 的兩列之間移動 → rebuild → event** | 舊 trace 留在新列的標題下：**O10** |
| **Enter 已排隊 → rebuild 後那個 run 沒了** | 兩個請求，開啟的是第一列的 run：**O17** |

### O1：保留值的「列」在 rebuild 時要不要更新，計畫沒說，也測不到

- PLAN:20 對「同 id 的 rebuild」只說標題重畫、下面的行留著、在途的請求繼續。它沒說要把列改成新的位置。
- 如果在途時直接 return 而沒有更新列，答案回來時（新列、id）不等於保留值，就會被丟掉並忘記。這正是 T-0049 修好的飢餓問題（TR:162，TR-34）。
- 這是日常情況。`cantus serve` 的紀錄有上限（`<根>/cantus/serve/introspection.py`:184，`deque(maxlen=…)`），第一列是最舊的 run（SPEC:303）。滿了之後，每多一個 run，所有列都往上移一列。
- 這個錯誤版本會通過下列每一列：
  - 第 5 列（列不變）、第 8 列（index 不變）。
  - 第 9 列（沒寫在途的情況）。
  - 第 14 列（走的是「another run」分支）。
  - 既有的 BG:608-619（一直在第 0 列）。
- PLAN:76-77 的 mutation 也沒有這一項。
- 釐清：扣住 r1 的 trace，刷新成 `("new","r0","r1")`，再放答案，斷言有畫出來且總共一個請求。建議加進第 9 列，並加上對應的 mutation。

### O3：「忘記保留值」只能在 worker 沒被取消時發生

- PLAN:26 沒寫這個前提。若先比對游標再看 `_unwanted()`，r0 的遲到答案會讓已經顯示的 r1 被忘記。下一次刷新就把 r1 的 trace 換成 `(loading…)`，並取消在途的請求。這違反 TR-33 與 TR-34。
- 現有的測試在舊答案之後就結束，沒有再刷新（BG:435-437），所以抓不到。
- 釐清：在該測試結尾加一次扣住 trace 的刷新，斷言畫面不變。

### O5：不選「app 保留上次答案、再呼叫 `show_run`」的理由與程式不符

- PLAN:33 說這樣「formats up to 1 MiB again in each refresh」。實際上：
  - `_replay` 交給 `Bounded.lines`，最多取 1000 行（WID:197-200、TXT:115-124）。
  - `_fitting` 超過 50,000 字就停（TXT:133-147）。
  - 每個值在 500 字處停止 escape（TXT:52-62）。
- `<根>/tests/tui/test_bounds.py`:455-461 已經證明隱藏的項目不會被讀。
- 重做的上限是 5 萬字，不是 1 MiB。真正的代價是多留一份解析後的答案在記憶體。
- 釐清：量 `format_replay` 對最大答案的時間。

### O6：`update_header(session)` 缺 run id

- 標題含 `run <id>`，但這個方法拿不到 id，只能用 pane 上次記得的那個。
- 假設選到 r1 時 `show_run` 在記下 id 之前就丟例外。`_draw` 會畫 `?`，而 app 的保留值已經是 r1。下一次刷新會畫出 `run r0 · from-r1 · …`。
- 第 17 列只測同一個 run，抓不到。沒有選取時呼叫這個方法會怎樣，也沒有定義。
- 釐清：第 17 列加一個「換到另一個 run 時，`(loading…)` 那次就丟例外」的情況，再刷新。

### O9：第 14 列的期望值在一種情況下與設計相反

- 第 14 列（PLAN:58）說 run 不見時會有 `(loading…)`、一個請求，且舊請求被取消。
- 用 `HeldClient` 的預設資料：r0 顯示中，移到 r3，刷新後剩 r0 至 r2。游標回到第一列 r0，與保留的 id 相同，設計判為同一個 run。結果是零個新請求、舊請求繼續、沒有 `(loading…)`。
- 使用者看到的內容是對的，但這與第 14 列和 TR-38（TR:166）的字面都不合。
- 釐清：第 14 列寫明第一列必須是另一個 run，並把這個情況另列。

### O12：「紅」的比較基準不一致

- packet 的假設是標籤對 `ec8de4c` 正確。PLAN:72 的規則卻是在該 slice 之前的程式上必須失敗，這也是 `<根>/docs/agents/workflow.md`:123-128 的意思。
- 照 PLAN:74 的順序，第 1、2 列一做完，「另一個 run 就畫 `(loading…)`」這個機制已經存在。接下來這些列很可能一寫就綠：
  - 第 3 列（`show_run` 本來就會重設標題）、第 10、12、13c 列。
  - 第 11 列（第 8 列之後）。
  - 第 14 列與 14b 的前半（第 7 列之後）。
- 計畫有「變綠就改成 G」的規則，但第 11、12、13c 列沒有指定 mutation。
- 釐清：逐 slice 執行就會知道。建議現在就補上 mutation。

### O13：第 9 列標成 G，但有一部分現在是紅的

- 「The header has the values of the new row」若在答案之前檢查，在 `ec8de4c` 是紅的，因為標題要等答案才更新。
- 第 6 列只寫了狀態變化，沒寫同時換列。
- 建議拆成兩列：游標跟著 id 是 G，換列時標題立刻更新是 R。

### O15：第 14、14b 列要證明順序真的發生

- 如果 event 先被處理，測試測到的就不是這個交錯。第 14 列若照 O12 變成 G，連「先紅」這個保護都沒有。
- 可行的做法：扣住 `/health` 再放開，並用 BG:490-496 的 `Counting` 斷言 rebuild 畫完時 event 數是 0。計畫沒有寫。

### O14：第 21 列（stage 8）

- 它抓得到主要的失敗：在 `ec8de4c` 上會缺 `run r1 ·` 與 `(loading…)`。
- 「It has to fail … by the missing text」可以指「缺少的文字」，也可以指「不該出現的文字」。
- 應要求舊 wheel 的判定**也**點名 `trace-of-r0`。這同時證明 r0 的 trace 事先真的在畫面上，也是新欄位唯一的真實終端機對照。否則那個欄位只有單元測試。
- 它不會證明「立刻」，只證明 3 秒內。這符合票的文字。

### O17：排隊中的 Enter

- `RowSelected` 排隊時若 rebuild 讓那個 run 消失，app 會先為第一列送一個請求，再因 Enter 取消並重送。Inspector 開啟的是使用者沒選的 run。
- 現在也是這樣。C2-16 只提 highlight event，所以只建議寫進「Not covered」。

### O10：哪些是偏離，由誰決定

- **第 2 項（移開又移回）是偏離，不是解讀。** TR:20 定義 Selection 是「moving to another row for any reason except a rebuild」，AC-09 說「A selection sends one trace request」。PLAN:6 自己寫明每個偏離由使用者決定，所以問題 1 不能由協調 session 單獨回答。後果很小，建議附一句說明後問使用者。
- **還有兩個沒列進偏離：**
  - PLAN:88：同 id 的另一列，舊 trace 留著。這與 TR-39（TR:168）及 AC-10 的字面相反，卻放在「Not covered」。
  - O9 的情況，與 TR-38 相反。
- 第 3 項（event 不再送）算解讀，我同意：總共一個請求，畫面相同。
- 第 13c 列與 TR-42 相符。

### O7、O16：契約清單漏掉的項目

- **O7。** `InspectorPane.show_run` 是公開的。學生覆寫它來畫自己的樣式時，會先經過 `(loading…)`（走 `super()`），再由自己的程式畫 trace。之後 `status` 一變，`update_header` 就用 pane 保留的 `(loading…)` 重畫，蓋掉學生的內容，直到下一個答案。清單只說 `show_run` 會多收到 `LOADING_TEXT`。釐清：用這樣的子類別跑一次刷新。
- **O16。** 另外沒寫的有：
  - 任何指向已顯示那一列的 `RowHighlighted` 都不再送請求。例如子類別重新打開 `show_cursor` 時，Textual 會再送一次（DT:1136-1145）。
  - 同一步內移開又移回不送請求。
  - 直接呼叫 `update_sessions` 的差異（O2）。

## 4. 替代方案

### 最強的反對理由

設計用「列的位置」推測「游標有沒有被移動」。位置會因 rebuild 而變，也會移走又移回。因此需要「忘記」這條補救規則，還產生兩個沒列出的偏離與 O1、O2、O3。

### O4／替代 A：直接數游標移動（計畫沒有衡量）

- PLAN:33 不選「highlight pending」的理由是「Textual gives no hook for it」。原始碼顯示有：
  - `Reactive._check_watchers` 會同步呼叫物件上的 `_watch_<名稱>`、`watch_<名稱>`，以及外部註冊的 watcher（RE:390-410）。
  - `DOMNode.watch` 是公開方法（DOM:1256）。
  - `cursor_coordinate` 是 `Reactive`（DT:422），而 `SessionsPane` 是自家的子類別。
- 做法：`SessionsPane` 在列改變且不是 rebuild 時把計數加一。app 保留（計數、id），rebuild 不動計數。
- 效果（推論）：
  - O1 消失：rebuild 換列時計數不變，答案照畫。
  - O2 消失：直接呼叫 `update_sessions` 也一樣。
  - 不需要「忘記」，O3 跟著消失。
  - O9 的情況會照第 14 列與 TR-38 的字面走。
  - 移開又移回、同 id 換列都符合 TR 的定義，O10 的偏離全部消失。
- 代價：多依賴一個 Textual 行為；移開又移回會閃一次 `(loading…)`，並多一個請求。
- 釐清：用 `probe-cursor.py` 的方式加一個計數，跑 plain 與 eager。

### O5／替代 B：app 保留上次的 `FetchResult`，標題文字改變時才再呼叫 `show_run`

- 好處：
  - 不需要新的公開方法，問題 2 消失。
  - 標題通知自動正確，6b 與 17 變簡單。
  - 不會有混合的標題（O6）。
  - 學生覆寫的 `show_run` 看得到每一次繪製（O7）。
- 代價：
  - 多留一份解析後的答案，最壞約數十 MB（推估）。
  - 每次重做最多 5 萬字的 escape，時間未量測。
- 重畫的成本與 `update_header` 相同，所以不解決 O8。

### 替代 C：`Static.update(…, layout=False)`

- 標題改變但行數不變時可用（`<根>/.venv/lib/python3.13/site-packages/textual/widgets/_static.py`:85-95），少做一次算高度的換行。
- 它可能省下第二次繪製的一部分，O8 的原型可以順便量。風險是標題換行數改變時要退回一般路徑。

### 如果仍用 `update_header`

請改成 `update_header(run_id, session)`，或先用底線開頭的名稱，避免新增契約面。

### 計畫的三個問題

1. 是偏離，請問使用者。採替代 A 的話，這題消失。
2. 目前不建議同意，先決定 O5。
3. 刷新後回到第一欄：維持不動可以，影響小。

## 5. 建議判定

**有條件。** 方向與涵蓋範圍大致正確，我讀到的既有測試影響也與計畫一致。核可計畫表、寫第一個測試之前要滿足：

1. **O1、O2：** 決定保留什麼。採替代 A，或寫明 rebuild 一律更新列、並處理直接呼叫 `update_sessions` 的情況。兩者都要有列與 mutation。
2. **O4、O5：** 改正「Not chosen」裡兩個與原始碼不符的理由，重新比較後再決定要不要 `update_header`。
3. **O8：** 先用丟棄式原型跑四次 `keys.py`。如果你們接受「做完六個 slice 才知道失敗」的成本，可以不照做，但這應該是明說的選擇。
4. **O10：** 把偏離列完整，交給使用者決定。

下列可以在對應的 slice 之前補進表裡，不擋第一個測試：O3、O6、O7、O9、O11 至 O17。

嚴格說，slice 18、1、2 不依賴 `update_header`。但保留值的形狀在第 1 列就定下來，所以第 1 點不宜往後延。

這是建議，由 parent 與使用者決定。
