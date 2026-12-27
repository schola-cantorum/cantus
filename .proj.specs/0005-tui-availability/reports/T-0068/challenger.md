# T-0068: the challenger's report on the first draft, and the answers

`harness-challenger` (Opus 5.6, fresh context), 2026-12-26. It read the first draft of the plan, which proposed 0.1 to 86400 seconds; line numbers of `probes/intervals.txt` in it are those of that time. The path of the checkout is written as `<repo>`; nothing else in the report was changed. The first draft itself was not kept; the report quotes what it objects to.

## Answers

| Objection | Accepted | What came of it |
|---|---|---|
| O1 the bounds refuse values that work | yes | the minimum is 0.01 now, the maximum is gone; A2 says what the bound is for |
| O2 the user gave up spec and stage 3 for less | yes | decision 3 of the plan; overtaken: the user approved the plan on 2026-12-26 (test-plan.md) |
| O3 larger than needed | yes | no maximum, no `Decimal`; row 5 uses the test that exists |
| O4 the hang ends near 0.5 ms, whatever the machine | yes, measured | `slow_tick.py` in a real terminal; `1e-4` with 1 ms more per tick hangs, `0.001` with 10 ms more does not |
| O5 the figures with large answers were picked | yes | all five are in the plan |
| O6 figures without a record | yes | `nan`, `2` and `abc` on 0.7.1 ran again, Ctrl+C and Ctrl+Q were pressed; what is only read is called read. The first `nan` run on 0.7.1 (189 a second, `q` worked) has no record and is no longer cited |
| O7 the step from the overflow to "fires at once" is wrong for 1e12 | yes | only a number near 1e300 is named, as calculated |
| O8 the alternative was put misleadingly | yes | with the maximum gone |
| O9 argparse does not show the words of a `ValueError` | yes | a small function in the CLI makes an `ArgumentTypeError` |
| O10 the client's `timeout` has a rule already | yes | the same rule and words |
| O11 the cost for Python callers was missing | yes | decision 2 names it |
| O12 rows 4 and 6 are guards | yes | G, each with a mutation |
| O13 rows 7 and 8 could pass without testing | yes | they look for whole phrases |
| O14 criteria not covered | yes | row 1 checks the usage; a refused value must send no request; the record has a result per value; hours are under "Not covered" |
| O15 the contract line mixed two versions | yes | written against 0.7.1 only |
| O16 place of the contract line; T-0057's `blocked_by` | first half | the lines are in the ticket's Comments. T-0057's ticket belongs to another session, which waits for this merge; the coordinating session was told |
| O17 repeat the value; `-1e5` with a space | second half | the plan names `-1e5`. The value is not repeated: one text for the command and for Python, and the user has just typed it |

## The report as returned

# T-0068 第 5 階段前的後設認知檢查（harness-challenger）

**讀取範圍：** test-plan.md、票、ticket-rules.md、workflow.md、ADR-0012、`probes/` 四個檔、`cantus/cli.py`、`cantus/tui/{__init__,app,client}.py`、Textual 8.2.8 的 `timer.py`、`_time.py`、`_win_sleep.py`、`_callback.py`、CPython 3.13.11 的 `argparse.py` 與 `asyncio/base_events.py`、相關測試、兩份 TUI 頁面、harness、T-0052 的 test plan、T-0057 的票。

**限制：** 我沒有 shell，所有計算是手算，所有行為是讀程式碼得到的，沒有執行。

相對路徑都以 `<repo>/` 為根目錄。

---

## 1. 目標對齊

**對得上的部分。**
- 「只擋有限且大於 0 還不夠」成立：`1e-9` 在 `main` 與 0.7.1 都卡死（intervals.txt:9、:76）。
- 在 argparse 的 `type` 檢查，會早於 `tui` extra 的檢查，也早於畫面。
- 建構子也檢查，學生的程式才不會照樣卡死。

**O1. 計畫從「不能用的值」擴大成「不划算的值」。信心：高。**
- 票的 Deliverable 寫「只用能用的間隔啟動」，A2 寫「大於 0 但 *cannot work* 的有限數」。
- 計畫要拒絕的 `0.01`、`0.05`、`1e6`，依它自己的量測都能用：`0.01` 會畫、按鍵最慢 0.05 s、`q` 狀態 0（intervals.txt:16）；`0.05` 的 CPU 只有 29%（:17）。
- 這是另一個目標（CPU 用量、防打錯）。可以做，但 A2 的措辭要跟著改，也要讓使用者知道這是新增的目的。
- 判定觀察：請使用者回答「0.05 算不算不能用」。

**O2. 使用者免除 spec 與第 3 階段時，看到的是較小的變更。信心：高（事實）、中（是否需要重問）。**
- 票第 41 至 42 行：當時附的說明是「只接受大於 0 的有限數；`0` 和 `inf` 也拒絕；不寫 spec、不做第 3 階段」。那個範圍只拒絕卡死或不會自動刷新的值。
- 現在多了三件事：拒絕現在能用的值、公開 Python API 新增 `ValueError`、Python 端的型別規則。
- Charter 第 2 項規定改動 CLI flag 與公開符號要走完整流程。workflow.md:32-35 說 epic 票的唯一例外是輕量路徑，而 ADR-0012 的輕量路徑不適用於改變行為的票。所以這張票完全靠使用者那次免除。
- 計畫沒有問免除是否涵蓋擴大後的範圍，也沒有問 0.7.2（使用者同時同意的版號）是否適合帶「原本能用的值被拒絕」。
- 判定觀察：把這兩點各用一句話問使用者。

**O3. 有幾處比目標需要的大。信心：中。**
- 上限 86400（見 O8）。
- `Decimal` 的支援與測試（見 O10）。
- 第 5 列的 `0.1` 部分：`tests/tui/test_background.py:330-338` 已經用 `every=0.1` 確認計時器自己刷新至少 3 次。「計時器拿到 86400」這個突變，那個測試就會抓到。
- 判定觀察：在現有測試上跑那個突變。

---

## 2. 假設

| # | 假設 | 狀態 | 若不成立 |
|---|---|---|---|
| H1 | 卡死的邊界在 1e-6 到 2e-6 s | 只在一台 M1 量過；`2e-6` 只跑一次 | 對 0.1 沒有影響。見 O4：有不依賴機器的論證 |
| H2 | 0.1 是合理下限 | 只有 CPU 佔比支持，按鍵反應不支持（O5） | 可以改用較低的下限，少拒絕一些能用的值 |
| H3 | Windows 上超過約 9.2e11 s 會「立刻、一再觸發」 | 未執行；依計畫自己的算術，對 `1e12` 不成立（O7） | 上限的主要理由變弱很多 |
| H4 | 86400 能擋打錯的值 | 未驗證 | 最可能的錯是把毫秒當秒，`2000`、`5000` 都會通過。信心：中 |
| H5 | 想停止自動刷新的人可以按 `p` | 部分成立 | `p` 每次啟動都要按；`run_tui()` 的腳本與 headless 測試沒有人按。計畫沒有說 `86400` 本身幾乎就等於停用 |
| H6 | 一個函式可以同時當 argparse 的 `type` 和 Python 的檢查 | 不成立（O9） | CLI 的文字會變成別的 |
| H7 | 現有測試不用改 | 成立（讀過）。測試用到的值是 0.1、7、60、999，`0.1` 剛好在下限上 | 下限若高於 0.1，`test_background.py:332` 要改 |
| H8 | CPU 佔比可以拿來比較 | 有偏差：`intervals.py:47-56` 一邊連續按數字鍵一邊量，所以 `0`、`inf`（不刷新）也有 11% 到 13% | 絕對值偏高，相對趨勢仍可用 |
| H9 | T-0057 會讀到這張票的契約列 | 沒有保證（O16） | CHANGELOG 可能漏掉或寫錯 |

---

## 3. 推理缺口

**O4. 「0.1 是卡死邊界的五萬倍」不是最好的論證，而且它同樣支持低很多的下限。信心：高（讀碼）。**
- `timer.py:160-167`：略過一次之後，`count = int((now-start)/i + 1)`，所以下一個到期時間落在 `now + i` 到 `now + 2i` 之間。
- `_time.py:41-43`：等待超過 0.5 ms 就一定真的 `asyncio.sleep`，把控制權還給事件迴圈。
- 因此只要間隔明顯大於 0.5 ms，不管機器多慢，都不會有這種卡死。1 ms 就夠；實測 `1e-3` 會畫，按鍵最慢 0.03 s（intervals.txt:15）。
- 結論：「不卡死」只需要約 0.001。0.1 與 0.001 之間完全是 CPU 與禮貌的取捨，計畫應該照實告訴使用者。
- 判定觀察：在 `_tick` 加 `time.sleep(0.01)` 模擬慢機器，用 0.001 與 0.01 跑 `intervals.py`，看是否仍會畫、`q` 是否有效。

**O5. 0.1 那一列的證據是挑過的。信心：高。**
- 表格只在 `0.1` 加註「大量回應時按鍵 0.31 s」。同一段原始紀錄（intervals.txt:37-43）是：

| 間隔 | 按鍵最慢 | CPU |
|---|---|---|
| `2`（預設） | **0.47 s** | **85%** |
| `1` | 0.29 s | 88% |
| `0.5` | 0.30 s | 92% |
| `0.1` | 0.31 s | 97% |
| `0.01` | 0.26 s | 98% |

- 大量回應時，間隔對按鍵沒有可見的影響，預設值反而最慢。
- 「`0.01` 會用掉大半個 CPU」也不足以當拒絕的理由，因為預設值遇到大量回應同樣用 85%。
- spec.en.md:274-275 把「比預設短的間隔的反應時間」列為 out of scope，所以沒有既有要求可以支持 0.1。
- 判定觀察：把整張表放進計畫，再看 0.1 的理由還剩什麼。

**O6. 「Measured today」有幾項在 `intervals.txt` 找不到。信心：高。**
- `nan` 在 0.7.1「每秒 130 到 190 次」「兩次中有一次 `q` 有效」：原始紀錄只有一行，127.9 次、`q no effect`（:75）。另一次只在第 2 行的說明裡提到，沒有 190，也沒有 `q` 成功的那一行。第 45 行有一個空的 `== 0.7.1` 段落，看起來是輸出遺失。
- `2` 在 0.7.1「12 到 19%」：只有 19%（:73）。
- `0.5`、`2` 在 `main`「11 到 23%」：23% 來自 Python 3.10 那一輪（:80），表格沒有說明混用。
- 文字值在 0.7.1「相同」：只跑了空字串（:66），沒有跑 `abc`。
- 票第 12 行「Ctrl+C 也沒用」：`intervals.py` 只按數字鍵與 `q`，沒有按 Ctrl+C。推論合理，但引用的紀錄不支持。
- `Decimal` 的「計時器無聲死掉」：`callers.txt:4` 只寫 `runs, polling every 0.5s`。從 `timer.py:160` 讀得出 float 加 Decimal 會丟 `TypeError`，所以應該標為「讀到」，不是「量到」。
- 其餘各項我逐列對過，與紀錄相符：`-1`、`-inf`、`0`、`-0.0`、`inf`、`1e999`、`1e-9`、`1e-6`（`main` 兩次都卡死）、`2e-6` 到 `1e-3`、`0.01`、`0.05`、`0.1`、`86400`、`1e300`、0.7.1 的 `5e-324`，以及 3.10 的三個卡死值。
- 判定觀察：補回遺失的那一輪輸出，或重跑 0.7.1 的 `nan`、`2`、`abc`。

**O7. Windows 的推論有一步不成立。信心：高（算術）、中（系統行為）。**
- 計畫寫「超過約 9.2e11 s 會溢位（`1e12` 得到錯的時間，`1e300` 得到 0），**所以計時器會立刻、一再觸發**」。
- `_win_sleep.py:75`，`1e12`：`-1e19 mod 2^64 = 8446744073709551616`，小於 2^63，所以是正數，代表絕對時間。換算約是 1601 年之後 26,766 年，也就是不會觸發，效果和「等很久」一樣。
- 必定變成 0 的是約 1e28 s 以上；中間的值結果不規則，多半是等很久。
- 就算立刻觸發，也不是卡死：Windows 的 `sleep` 一定 `await` 一個 task，等待在 executor 裡（`_time.py:28`、`_win_sleep.py:110-116`），事件迴圈照常運作。那是「不停刷新」。
- 所以上限對「絕不卡死」這個目標沒有貢獻，在 Windows 也一樣。
- 判定觀察：在 macOS 就能算 `ctypes.c_int64(int((1e12-0.001)*-10_000_000)).value`。真正的行為要在 Windows 上跑 `1e300`。

**O8. 問題 1 的替代方案寫法會誤導。信心：高。**
- 計畫說若只設下限，「Windows 仍未驗證」。但設了 86400 之後，Windows 一樣沒有驗證（Stage 8 自己寫 Not covered: Windows）。
- 9.2e11 的證據支持 1e9（約 31 年）這種上限，不支持 86400。兩者差約一千萬倍，中間的值在三個平台都能用。
- 判定觀察：不需要實驗，改寫選項即可。

**O9. 設計照寫會印出錯的文字。信心：高（讀過 argparse 原始碼）。**
- 計畫：同一個函式讓 `CantusTUI` 丟 `ValueError`，又直接當 argparse 的 `type`。
- `argparse.py:2554-2563`：只有 `ArgumentTypeError` 會用自己的訊息；`ValueError` 一律變成 `invalid <函式名稱> value: '-1'`，還會洩漏內部函式名。
- 而且兩段定案文字開頭不同（CLI 是 `must be…`，Python 是 `poll_interval must be…`），一個函式本來就給不出兩種。
- CLI 需要一層小包裝，把 `ValueError` 轉成 `ArgumentTypeError`。第 1 列要求完整文字，會抓到這個錯，所以是設計段落的缺口，不是測試的缺口。
- 判定觀察：第 1 列第一次實作時的輸出。

**O10. 計畫沒有提到同一個套件、同一個 epic 已經有的先例。信心：高。**
- `client.py:308-314`：`IntrospectionClient(timeout=)` 拒絕 `bool`、字串、`Decimal`、`None`、`10**400`、`nan`、無限大，丟 `ValueError("timeout has to be a finite number of seconds above 0")`。T-0052 test plan 第 6 列也明列 `True`、`"5"`。
- 本計畫改用 `float()` 轉換，所以 `poll_interval="2"`、`True`、`Decimal` 會被接受。兩個相鄰的公開秒數參數會有相反的規則，訊息句型也不同（`has to be` 與 `must be`）。
- 照先例做可以刪掉 `Decimal` 的測試與「side effects」段落，票會更小。代價是 `Decimal`、`Fraction` 會被拒絕：`Fraction(1, 2)` 今天能用；`Decimal` 今天能啟動，但不會自動刷新。
- 若維持轉換，`Decimal` 那一列就有必要，因為它能抓到「檢查了卻存原值」的錯。
- 判定觀察：請使用者或主 session 選一種規則，並在計畫引用 T-0052。

**O11. 問題 2 只講好處，沒有講代價。信心：高。**
- 沒有告訴使用者：學生的腳本或 headless 測試若用 `float("inf")`、`0`、`1e6` 來關掉自動刷新，今天能跑，之後會丟 `ValueError`。
- spec.en.md:223-225 已經把子類別與 headless 測試當成要照顧的使用者。
- 判定觀察：在問題 2 加上這一句再問。

**O12. 第 4 列與第 6 列的種類標錯。信心：高。**
- workflow.md:123-128：同一個機制涵蓋多列、寫下時斷言已經成立的，是 G，要用突變證明。
- 第 4 列：計畫自己寫「`CantusTUI.__init__` 先檢查，*so `run_tui` has it too*」，第 3 列做完它就是綠的。
- 第 6 列：第 1 列做完後，argparse 在 `_cmd_tui` 之前就結束，它也已經是綠的。
- 照現在的順序拿不到「先紅」的證據。可以改成 G 並各給一個突變（第 4 列：拿掉建構子的檢查；第 6 列：把檢查移到 `_cmd_tui` 的 import 之後），或者明寫要在第 3 列、第 1 列之前先跑紅。
- 判定觀察：依列的順序實作時，第 4、6 列第一次執行的結果。

**O13. 有兩列可能沒測到就通過。信心：高（字串事實）、中（取決於斷言怎麼寫）。**
- 第 7 列「`--help` 有兩個上下限」：`--url` 的預設值 `127.0.0.1` 本身就含有子字串 `0.1`，所以 `"0.1" in out` 今天就會通過。應該斷言整段 `from 0.1 to 86400`。
- 第 8 列「有 `2` 代表狀態」：同一列的預設值是 `2.0`，找 `2` 今天就會通過。要連反引號一起找，或找 `status` 加上 `` `2` ``、`結束代碼` 加上 `` `2` ``。
- 判定觀察：在未修改的 `main` 上分別跑每一個子斷言，看哪個已經是綠的。

**O14. 驗收條件有沒有被涵蓋到的部分。**
- **A3「每個接受的值都會自己刷新」對 `86400` 無法驗證**（要等一天）；紀錄是 0.0 次（intervals.txt:91）。計畫只在 `0.1` 要求自動刷新，卻沒有在「Not covered」說明。信心：高。判定觀察：改 A3 的措辭，或明列為未驗證。
- **A1 的「usage」沒有任何一列斷言**，第 1 列只看最後一行。直接印一行再以 2 結束的實作也會通過。信心：中高。判定觀察：做這個突變，看第 1 列是否變紅。
- **第 8 階段的「no dashboard」可能看不出來。** 若終端機用替代畫面，程式結束後畫過的內容會消失。更硬的證據是 stub server 的 log 沒有任何 `/introspection` 請求，harness 已經有 `starts()`。信心：中低。判定觀察：讓一個先畫再死的版本跑這個情境。
- **「整個情境在 0.7.1 必須失敗」太弱。** 只要 `abc` 的文字不同就會整體失敗，不能證明其他值有被區分。應該要求紀錄逐值列出對照結果。信心：中高。判定觀察：看判定函式是逐值回報還是只給一個 FAIL。

**O15. 給 T-0057 的契約列混了兩個基準。信心：高。**
- CHANGELOG 的讀者是從 0.7.1 升級的人，spec 的契約清單也寫明「against 0.7.1」。
- 契約列寫「`nan` hung it or refreshed without a pause」「a tiny one hung」。在 0.7.1，`nan` 會畫、會不停刷新，`q` 不可靠；`1e-7`、`1e-6` 會畫（intervals.txt:49、:69）。`nan` 與 `1e-6` 的卡死只出現在尚未發佈的 `main`。
- 也漏了一項：`invalid float value: 'abc'` 這段文字被換掉。
- 判定觀察：只用 0.7.1 的紀錄重寫這一列，再逐句對照。

**O16. 契約列放的位置與依賴關係。信心：高。**
- ticket-rules.md:40-42 要求契約清單寫在票的 Comments，T-0057 也從那裡讀。現在只在 test-plan.md。T-0054 的第 6 階段已經因為同樣的事被指出過（stage6.md:265、:479）。
- T-0057 的 `blocked_by`（第 6 行）沒有 T-0068，但使用者說的是先修 T-0068 再做 T-0057。
- 判定觀察：看其他 branch 是否已經更新 T-0057；我只看得到這個 checkout。

**O17. 小項。**
- 訊息不重複使用者輸入的值，但使用者的決定是「和其他打錯的參數一樣」，而 `--auth-mode=basic` 會重複（callers.txt:11）。頁面不重複 `--url` 是怕有密碼，間隔沒有這個理由。`--poll-interval=$X` 而變數是空的時候，看到值會比較好查。信心：低。判定觀察：問使用者偏好。
- 計畫只提到 `-inf` 用空白分隔時會得到 `expected one argument`。`-1e5`、`-1e-9`、`-nan` 也一樣，因為 3.13.11 的判斷式是 `^-\d+$|^-\d*\.\d+$`（argparse.py:1399）。狀態仍是 2，但頁面說「印出原因」時，這個原因會誤導。信心：高（讀碼），影響低。判定觀察：跑 `cantus tui --poll-interval -1e5`。

---

## 4. 替代方案

**對這個立場最強的反對論點：** 目標是「不能用的值要拒絕、絕不卡死」。達成它只需要約 1 ms 的下限加上「有限」。計畫提的 0.1 到 86400 會讓目前能用的值在 patch 版壞掉，理由分別是 CPU（預設值在大量回應下也用 85%）、沒跑過而且推論有誤的 Windows 溢位，以及擋不到最常見單位錯誤的防呆。計畫拒絕 0.5 或 1 的理由是「會拒絕更多能用的值」，同一個理由也適用於 0.1 對 0.01，但 0.01 沒有出現在選項或已拒絕清單裡。

| 方案 | 得到 | 代價 |
|---|---|---|
| A. 下限 0.1、上限 86400（計畫） | 每秒最多約 10 次請求；規則好記 | 拒絕 0.01、0.05、1e6 等能用的值；上限的理由弱 |
| B. 下限 0.1、只要求有限 | 少一個上限要解釋、測試、寫進頁面 | `1e300` 在 Windows 可能不停刷新（未驗證），不會卡死 |
| C. 下限 0.01、只要求有限 | 保留多數能用的值；不卡死有結構上的保證（O4） | 允許約 76% CPU、每秒約 90 次請求 |
| D. 下限 0.001、只要求有限 | 最貼近「cannot work」與使用者原本的決定 | 允許約 91% CPU、每秒約 126 次請求 |
| E. 下限任選，上限 1e9 | 避開整個 Windows 溢位區間，幾乎不影響任何人 | 上限的數字比較難向學生解釋 |

- **Python 型別規則：** 照 T-0052 先例拒絕非 int/float（票更小、兩個參數一致），或維持 `float()` 轉換（較寬容，但要多一列測試並說明不一致）。
- **不建議改走的路：** 讓 `_tick` 主動讓出控制權。它只能救 `1e-6` 這類值，救不了 `-1`，因為 `-1` 一直停在略過的分支，根本不會呼叫 `_tick`（`timer.py:162-164`）。所以在入口檢查仍然是對的方向。信心：高（讀碼）。
- 如果使用者重視的是保護 server 與電池，A 是合理的選擇。我的反對在於理由與提問方式，不是 0.1 這個數字一定錯。

---

## 5. 建議判定

**有條件。** 在入口檢查、狀態 2、建構子也檢查，這個方向站得住。送給使用者之前，建議先滿足：

1. **問題 1 拆成下限與上限兩題。** 下限至少再列 0.01，附完整的大量回應數據，並說明「不卡死」只需要約 1 ms（O4、O5）。上限列出「不設」與較大的值，並更正 Windows 的推論（O7、O8）。
2. **問題 2 補上代價與先例。** `inf`、`0`、`1e6` 的腳本會開始丟 `ValueError`（O11）；型別規則是否照 T-0052（O10）。
3. **多問一題：** 免除 spec 與第 3 階段、以及 0.7.2 這個版號，是否涵蓋「拒絕目前能用的值」與新的 Python 契約（O2）。
4. **修正設計與列：** `ArgumentTypeError` 的轉換（O9）、第 4 與第 6 列的種類（O12）、第 7 與第 8 列的斷言（O13）、A1 的 usage 與 A3 對 `86400` 的說明（O14）。
5. **修正紀錄：** 補齊或更正 `nan`、`2`、`abc` 在 0.7.1 的數據（O6）；契約列只以 0.7.1 為基準（O15）。

不必擋住這一關、但要在開 PR 前完成的是 O16（契約列寫進票的 Comments、T-0057 的 `blocked_by`）。O17 由使用者或主 session 決定即可。

**缺少的輸入：** 0.7.1 第一輪量測的輸出（intervals.txt 第 45 行是空段落），以及其他 branch 上 T-0057 的現況。
