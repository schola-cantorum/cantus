# Adversarial spec review：epic 0006，axis 1 Completeness，round 2

Packet：commit `5ee1a3c1421443376c5f4e23a97e52a55d9765f9`（版本取自 dispatch；我只有讀檔工具，沒有自己跑 Git 驗證 HEAD，也沒有重算 prompt 的 SHA-256）。以下路徑都相對於 repo 根目錄。

## 1. Inputs read

| # | 檔案 | 狀態 |
|---|---|---|
| 1 | `spec.en.md` | read |
| 2 | `traceability.md` | read |
| 3 | `requirement.md` | read |
| 4 | `docs/adr/0020-no-token-over-http-by-default.md`（dispatch 說明的改號） | read |
| 5 | `reports/probe/README.md` | read |
| 6 | `reports/probe/probe.py` | read |
| 7 | `baseline.txt`、`prototype.txt` | read |
| 8 | `AGENTS.md` | read（由 session 載入的全文） |
| 9 | `CONTEXT.md` | read |
| 10 | ADR-0018、ADR-0013、ADR-0002 | read |
| 11 | `docs/agents/review.md` | read |
| 12 | `docs/agents/workflow.md` | read（全文） |
| 13 | `committee-2026-12-29-epic-0006/README.md` | read |
| 14 | `OPEN-QUESTIONS.md` 的 OQ-026 到 OQ-028 | read |
| 15 | `cantus/tui/client.py`、`_tls.py`、`_text.py`、`__init__.py` | read |
| 16 | `cantus/tui/app.py`、`widgets.py` | read |
| 17 | `cantus/cli.py`（`tui` 部分）、`cantus/serve/_guard.py` | read |
| 18 | `tests/tui/test_no_secret.py`、`test_crash.py`、`leaks.py` | read |
| 19 | `docs/site/tui.md`、`pyproject.toml` 的 `tui` extra | read |

另外讀了：

- `docs/agents/runtime.md`、`reports/probe/prototype.diff`（只當可行性證據）、`reports/probe/run-linux.sh`、`docs/tui.md`、`.github/workflows/cross-platform-install.yml`。
- `docs/quickstart-desktop.md` 開頭，以及幾個文件頁面和 `tests/docs` 的搜尋結果。
- 已安裝原始碼的相關段落：textual 8.2.8（`app.py`、`worker.py`、`command.py`）、rich 14.2.0（`traceback.py`）、httpx 0.29.0（`_client.py`、`_urls.py`）、httpcore 1.0.9（`_backends/anyio.py`、`_trace.py`）。

沒有打開 `review/round-1.md` 與 `review/round-1-reports/`。

## 2. Completion status

`complete`。所有必要輸入都讀到了。以下都是讀文件和讀碼的結論，沒有執行任何程式。

**對照結果**

- TR-01 到 TR-77 的每一列都有 AC（TR-29 不存在，沒有任何地方引用它）。
- AC-01 到 AC-17 括號裡的列，和各列的 AC 欄雙向一致。
- D1 到 D14 都有對應的列。D14 由 TR-72、TR-73 與 ADR-0013 涵蓋。
- 沒有整塊缺漏。下面是同一個組合有兩種期望，或邊界沒有列的地方。

## 3. Findings

沒有 P0。1 個 P1，12 個 P2。

### F1（P1，confidence：medium-high）`localhost` 的連線嘗試「等到期限」之後，後續請求該怎麼做，有兩種答案

- **位置：** `traceability.md` §1「Refused」（:18）、TR-08（:76）、TR-15（:72）、TR-19（:77）；`requirement.md` D2（:35）；`spec.en.md` AC-02（:72）。
- **違反：** 每個 {type × field × boundary} 要到達一個期望行為。
- **證據：**
  - 「Refused」的定義說 deadline 不算 refused。
  - D2 說「Once an attempt at `127.0.0.1` ended otherwise than refused, this client never sends to `[::1]` again」，而且把 deadline 列在不試 `[::1]` 的情況裡。
  - TR-15 的條件是「ended otherwise than refused before」，所以一次 deadline 之後應該永遠不試 `[::1]`。
  - TR-19 說被 deadline 放棄的嘗試「decides nothing for later requests」，所以下一次被拒絕時會連 `[::1]`。
  - TR-08 把「no answer until the deadline」列為「fails in another way than refused」，但只說了那一次請求的結果。
  - AC-02 的「came to an end」沒有說 deadline 算不算結束。
- **影響：** 組合「第一次 SYN 沒有回應到期限，之後 server 重啟而被拒絕，同時別的程式占著 `[::1]`」有兩種期望，測試怎麼寫都會違反其中一列。照 TR-19 實作，token 會送給占著 `[::1]` 的程式，正是 Q4 要擋的情況。照 TR-15 實作，則和 TR-19 的字面衝突。
- **建議：** 分開寫「呼叫者取消或 `aclose()`」與「deadline」，並各自說明對後續請求的效果。

### F2（P2，high）TR-16 只涵蓋「另一個請求連上了 `127.0.0.1`」

- **位置：** TR-16（:73）對照 D2（:35）「requests under way at the same time included」。
- **證據：** D2 的條件是任何「otherwise than refused」的結束。TR-16 只寫「another of the same client reaches `127.0.0.1`」。
- **缺的邊界：** 請求 A 正在連 `[::1]` 時，請求 B 對 `127.0.0.1` 的嘗試以其他錯誤結束，例如 socket 用盡。A 該停還是繼續，沒有列。
- **影響：** 並行時可能仍送出 token。

### F3（P2，medium）`[::1]` 接受連線之後失敗，沒有列

- **位置：** TR-06（:71）、TR-07（:75）、TR-08（:76）。
- **證據：** TR-08 的 reset、關閉、壞 TLS、不是 HTTP、沉默，只寫 `127.0.0.1`。TR-06 只有「`[::1]` accepts」，TR-07 只有「neither accepts」。
- **影響：** `127.0.0.1` 被拒、`[::1]` 接受後失敗時，結果是什麼、下一個請求是否仍先試 `127.0.0.1`，都要由實作者猜。

### F4（P2，medium-high）使用者可見的改變漏在 section 4 與 TR-70

- **位置：** section 4 第 7 項（:178）、TR-70（:159）；`requirement.md` Q4（:78）。
- **證據：**
  - Q4 明說「A server that moves to `[::1]` only needs a new start of the TUI」。section 4 第 7 項和 TR-70 的清單都沒有這件事。
  - 依 TR-08，`127.0.0.1` 以 refused 以外的錯誤失敗時（例如機器沒有可用的 IPv4 loopback），`localhost` 完全不會試 `[::1]`。這也沒有列。
- **影響：** 使用者看到 `down (server unreachable)`，但 server 在 `[::1]` 正常執行，頁面沒有解釋。AC-14 的測試只比對 section 4 的項目，所以漏掉的項目不會被抓到。這也不符合 User Story 8「every changed behaviour listed」。

### F5（P2，high）`CantusTUI(url=…, auth_mode=…)` 何時讀 token，沒有列

- **位置：** §1「Token」（:11）、TR-30 到 TR-32（:104-106）、TR-76（:161）；`cantus/tui/app.py:239-241`。
- **證據：** 列都以「client 被建立時」為準，但沒有 `client=` 的 `CantusTUI` 到 `on_mount` 才建立 client，不是在 `CantusTUI(...)`。
- **缺的邊界：** 物件建立之後、`run()` 之前變數改變。例如先建立兩個 app，再依序執行。
- **影響：** 學生照「先設變數再建立」去做，app 仍會用 `run()` 當時的變數，可能把第二個 server 的 token 送給第一個。這是 User Story 6 的同類情境。至少要有一列，並在 TR-31 的指南或 TR-76 的 docstring 說清楚。

### F6（P2，high）`timeout` 沒有列

- **位置：** section 2.2 的檢查順序（:56）、section 3.5；`cantus/tui/client.py:306-319`。
- **證據：** `timeout` 在檢查順序裡，但 section 3.5 沒有它的 missing 或 malformed 列，TR-63（:147）也沒列出它。TR-65 只管兩個錯誤同時發生。
- **影響：** 不變的參數沒有「as 0.7.2」的依據，AC-13 也就沒有涵蓋它。`docs/agents/workflow.md` stage 2 對指令的選項要求連不變的也要列。這是 Python 參數，所以只給 P2。

### F7（P2，medium）TR-63 說 `--url` 壞掉時「as 0.7.2」，和 TR-20、TR-26、TR-62 衝突

- **位置：** TR-63（:147）對照 TR-26（:96）。
- **證據：** 帶 token 的 `192.168.1.20:8765`，TR-63 的「malformed」欄是 as 0.7.2，也就是啟動後顯示 `down`。TR-26 則要求 SCHEME。
- **影響：** 同一個組合有兩個期望。TR-63 加一句「except TR-20, TR-25, TR-26, TR-28, TR-62」就能解決。

### F8（P2，medium）「TUI 自己的字」出現在例外訊息或 `FetchResult.error` 裡時，遮不遮沒有定義

- **位置：** TR-46（:132）、TR-47（:135）、TR-37（:111）、TR-43（:129）；AC-08（`spec.en.md:80`）。
- **證據：**
  - client 丟出的訊息是自己組的，例如 `MemoryError at cantus.tui.client:337`（`client.py:175-177`）。
  - 它是「the message of an exception」，TR-46 要遮。它也是「the TUI's own words」，TR-47 要求不變。TR-37 又要求看得到 module 和行號。
  - AC-08 只提原始碼行與檔名，沒有提 TUI 自己的字。
  - TR-43 的固定值寫成「`timed out`, …」，沒有列完。`HTTP 401` 前綴、函式庫錯誤的類型名稱，以及 `ConnectTimeout: not connected within 5 s` 是否屬於固定值，都不清楚。
- **影響：** token 剛好等於這類字時，有兩種可接受的實作，測試無法決定。

### F9（P2，high）worker 失敗時訊息再做一次 `repr`，產生「Written forms」沒有的形式

- **位置：** §1「Written forms」（:17）、TR-46（:132）、TR-54（:114）；textual 8.2.8 `worker.py:54`：`f"Worker raised exception: {error!r}"`。
- **證據：** 訊息本身已含 `repr(value)` 時，例如學生的 `RuntimeError(f"bad {value!r}")`，外層再做一次 `repr`，token 裡的 `\` 會變成四個。四種形式都對不上，帶 `\` 的 token 會留在報告裡。
- **影響：** 只影響含 `\` 或 `'` 的 token。「No other form is promised」是明說的排除，但 TR-45 只告訴讀者「encoded by the server」，沒有任何列要求頁面說明「程式自己多包一層」的情況。

### F10（P2，medium）報告「印出時」失敗，或 `Exception` 直接離開 `app.run()`，沒有列

- **位置：** TR-53（:113）、TR-57（:117）；textual 8.2.8 `app.py:3298-3316`、`:3737-3756`。
- **證據：**
  - TR-53 只說「making it fails」。印報告在 `_shutdown()` 裡才發生。如果報告到那時才 render（prototype 就是這樣），奇怪的 `__notes__` 或寫不進去的 stderr 會讓例外從 `app.run()` 出去，由 Python 自己印。
  - TR-57 只涵蓋不是 `Exception` 的 `BaseException`。
  - `run_test()` 會重新丟出原本的例外（`app.py:2217-2218`），訊息沒有遮蔽。頁面和 docstring 沒有被要求說這件事。
- **影響：** 「fails closed」在印出階段沒有期望結果，不保證出現 LEFT-OUT 或 status 1。

### F11（P2，medium）Python `logging` 是沒有列的輸出面

- **位置：** TR-52（:134）只管 Textual 的 log；httpx 0.29.0 `_client.py:1740-1746`。
- **證據：**
  - httpx 每個請求都以 INFO 寫出 `request.url`，用 `%s`，也就是 `str(URL)`。`URL.__str__` 不遮 password，只有 `__repr__` 會（`_urls.py:374-399`）。
  - server 把 token 當 run id 送回時，`workflow(id)` 的 log 會有 percent-encoded 的 token。
  - `--url` 帶登入資訊且用 API key 時，log 會有 password。
- **影響：** 只影響自己打開 INFO logging 的 Python 程式，例如 notebook，而且 0.7.2 也一樣。TR-52 替 Textual log 寫了頁面說明，同類的這一個沒有列，也不在 `requirement.md` 的剩餘風險表。

### F12（P2，medium）TR-71 沒有明列第二份 quickstart

- **位置：** TR-71（:160）；`docs/quickstart-desktop.md:172`。
- **證據：** repo 有兩份英文 desktop quickstart：`docs/site/quickstart-desktop.md:178` 和 `docs/quickstart-desktop.md:172`。兩份都要人先設 `NO_PROXY`。README 連的是後者（`README.md:75`）。TR-71 只寫「the desktop quickstart … and their mirrors」，而 mirror 在這裡通常指 zh-tw。
- **影響：** README 指向的那份可能留下過時的建議。

### F13（P2，low-medium）幾個小邊界沒有列

1. **`localhost` URL 帶 query 或 fragment。** TR-13（:82）只有 path。httpx 以 `raw_path` 合併 base URL（`_client.py:391-411`），`localhost` 又要改寫 host，這類 URL 是否「as 0.7.2」沒有說。
2. **`https` 的 SNI。** TR-10（:79）只說憑證以 `localhost` 檢查，沒有說 TLS 送出的名稱要維持 `localhost`。依 SNI 選憑證的 server 會有差別。
3. **很長的拒絕理由。** TR-59（:127）的成本規則只涵蓋七個 pane 的值。TR-43 的 `detail` 最多可到 1 MiB，只顯示 120 個字元，沒有要求遮蔽只看需要的部分。
4. **`FetchResult.data` 不遮蔽。** `requirement.md:61` 把它列為剩餘風險，但 TR-70 列舉的內容（TR-45、47、50、51、52）沒有 TR-49。TR-49 只到 AC-09，不到 AC-10。

## 摘要

| Grade | 數量 | 編號 |
|---|---|---|
| P0 | 0 | 無 |
| P1 | 1 | F1 |
| P2 | 12 | F2 到 F13 |
