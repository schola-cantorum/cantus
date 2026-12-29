# Epic 0006 對抗性 spec review：軸 4（Red team），第 2 輪

結論：沒有 P0。共 12 項，2 項 P1、10 項 P2。全部靠讀 spec 與原始碼得出，我只有讀檔工具，沒有執行任何程式。

## 1. 實際讀取的輸入

版本：dispatch 指定 `5ee1a3c1421443376c5f4e23a97e52a55d9765f9`。我讀的是目前 worktree 的內容，沒有工具可自行核對 HEAD 或 prompt 的 SHA-256，請 parent 核對。

| 檔 | 狀態 |
|---|---|
| `review/prompt.md` | read |
| 1 `spec.en.md`、2 `traceability.md`、3 `requirement.md` | read |
| 4 ADR，實際路徑 `docs/adr/0020-no-token-over-http-by-default.md` | read |
| 5 `probe/README.md`、6 `probe.py`、7 `baseline.txt` 與 `prototype.txt` | read |
| 8 `AGENTS.md`（由 host 載入）、9 `CONTEXT.md` | read |
| 10 ADR-0018、ADR-0013、ADR-0002 | read |
| 11 `docs/agents/review.md`、12 `docs/agents/workflow.md`（全文） | read |
| 13 委員會 README、14 OQ-026 至 OQ-028 | read |
| 15 `client.py`、`_tls.py`、`_text.py`、`cantus/tui/__init__.py` | read |
| 16 `app.py`、`widgets.py` | read |
| 17 `cantus/cli.py`（160 行起）、`cantus/serve/_guard.py` | read |
| 18 `test_no_secret.py`、`test_crash.py`、`leaks.py` | read |
| 19 `docs/site/tui.md`、`pyproject.toml` 的 `tui` extra | read |

額外讀取：
- `docs/agents/runtime.md`、`probe/run-linux.sh`、`prototype.diff`（只用來看可行性）。
- 已安裝原始碼的相關部分：httpx 0.29.0、httpcore 1.0.9、anyio 4.16.0、h11 0.16.0、Textual 8.2.8、Rich 14.2.0。

沒有打開 `review/round-1.md` 與 `review/round-1-reports/`。host 自動附了使用者記憶索引，我沒有拿它當證據。

## 2. 完成狀態

`complete`（限軸 4）。

## 3. Findings

### F1. 網站頁面拿掉 `NO_PROXY` 等警告，卻沒要求標明「0.7.3 起」：還在用 0.7.2 的人照做會把 token 交給 proxy

- **位置：** `traceability.md` TR-70、TR-71；`spec.en.md` AC-10。
- **違反：** Goal（token 只到使用者指名的位址）；user story 8。
- **證據：**
  - TR-71 要求頁面對本機 server「no `NO_PROXY`」，TR-70 要求寫出遮蔽與拒絕 `http://` 的行為。沒有一列要求標明版本。
  - 現行頁面一貫標明版本，還寫出舊版的安全做法，例如 `docs/site/tui.md:30`、`:51`、`:75`、`:87`、`:158`。可見同一頁同時服務多個版本的讀者。
  - 0.7.2 以前的行為相反：E1（proxy 拿到 token）、E2（`[::1]` 拿到 token）、E3（`http://` 照送）、E4（畫面顯示 token）。
- **影響：** 用固定版本 notebook 或舊環境的學生讀到新頁面，不再設 `NO_PROXY`，也會以為 `localhost` 安全、`http://` 會被擋、投影時 token 會變成 `***`。四項都不成立。這是移除安全建議造成的新洩漏。
- **信心：** high。
- **分級：** P1。

### F2. 有 `__rich__` 的例外一律改用自家報告，學生子類別的 CSS 錯誤會變成看不懂的物件位址

- **位置：** `traceability.md` TR-54、第 4 節第 9 項；`requirement.md` D9。
- **違反：** 後果沒有人點名。第 9 項只說「gets the same report」。
- **證據：**
  - Textual 自己用 `__rich__` 顯示 CSS 錯誤：`textual/css/stylesheet.py:34-41`（`StylesheetParseError`）與 `css/tokenizer.py:21,73`（`TokenError`）。
  - `StylesheetParseError.__init__` 只設 `self.errors`，沒有呼叫 `super().__init__`。所以 `str()` 是 `<textual.css.stylesheet.StylesheetErrors object at 0x…>`。
  - `app.py:3278-3283` 今天走 `panic(error)`，會印出是哪條規則、哪裡錯。
  - 改用 Rich `extract` 後只剩 `safe_str(exc_value)`（`rich/traceback.py:464`），也就是那個位址。`TokenError` 則會失去原始碼片段。
  - 0.7.2 的指南就教人寫 `class MyTUI(CantusTUI)`（`MIGRATION_v0.7.1_to_v0.7.2.md:825`、`:880`）。
- **影響：** 子類別的 `CSS` 寫錯一個字，報告就不說哪裡錯。對教學框架是實際退步，而且這類錯誤發生在連線之前，沒有伺服器資料可洩漏。
- **信心：** high（讀碼，未執行）。
- **分級：** P1。

### F3. 遮蔽本身會洩漏弱 token：畫面上的「洞」指出哪個字就是 token

- **位置：** `spec.en.md` Implementation Decisions「Eight characters」；TR-40、TR-47、TR-70；`requirement.md`「What is left of K7/J8」。
- **違反：** user story 5。spec 只把「誤遮一般字」當顯示問題，沒說它會透露 token。
- **證據：**
  - 伺服器的值只要含有已知 token 就會被換掉。
  - token 若是 `introspection`，Permissions 的 `/introspection` 會畫成 `/***`，而這條路徑是公開的。token 若是 `classroom`，工具 `classroom_search` 會畫成 `***_search`，知道工具名稱的學生就能反推。
  - 0.7.2 在同樣情形只顯示普通字，看不出它是 token。
  - OQ-026 K12 已承認會有人用弱 token。
- **影響：** 老師投影時，8 個字元以上的常見字 token 會被全班推出來，而且伺服器完全正常也會發生。spec 只要求頁面建議用隨機 token，沒有說明這個原因，也沒有列為風險。
- **信心：** 機制 high，發生機率 medium。
- **分級：** P2。

### F4. Textual 的 devtools 是另一個未遮蔽的出口，而報告下方的提示正好叫人去開它

- **位置：** TR-52、TR-56；`requirement.md` 風險「Textual's own log」與 D9。
- **違反：** 風險列與頁面句子只點名 `TEXTUAL_LOG`。
- **證據：**
  - `textual/worker.py:378-381` 會記錄 `repr(error)` 與 `Traceback()`。
  - `Logger.__call__`（`textual/__init__.py:84-125`）除了寫 `TEXTUAL_LOG`，也會送到已連線的 devtools。開關是 `TEXTUAL=devtools`（`app.py:596`、`:762-771`），預設連 `127.0.0.1:8081`，位址可用 `TEXTUAL_DEVTOOLS_HOST` 改（`constants.py:125-128`）。
  - TR-56 保留的 Textual 附註寫著「Run with textual run --dev to see all errors」（`app.py:3310-3314`）。
- **影響：** 使用者照著已遮蔽報告的提示做，就把未遮蔽的訊息送到 devtools。若別的程式佔住 8081，就由它收到。風險的重啟條件也抓不到這條路。
- **信心：** high（送出路徑靠讀碼；`textual_dev` 本身沒讀）。
- **分級：** P2。

### F5. Python 使用者開 INFO log 時，httpx 會印出完整 URL，包含登入密碼與等於 token 的 run id

- **位置：** `spec.en.md`「Trust boundaries and secrets」；TR-43、TR-49、TR-70。
- **違反：** 秘密表寫 login 只到「the server that the URL names」，沒有列出這個出口。
- **證據：** `httpx/_client.py:1740-1747` 以 INFO 記錄 `request.url`，而 `URL.__str__` 不遮密碼（`_urls.py:374`）。run id 會放進路徑（`client.py:501-505`），TR-48 又要求用伺服器送來的原值查詢。
- **影響：** user story 6 的 notebook 若執行 `logging.basicConfig(level=logging.INFO)`，儲存格輸出就有密碼。伺服器把 token 當成 run id 送回時，也會有 token。0.7.2 已如此，但這個 epic 對 Python 使用者承諾遮蔽 `FetchResult.error`，容易讓人以為輸出都安全。
- **信心：** high（讀碼）。
- **分級：** P2。

### F6. proxy 位址寫 `localhost` 時，K3 的洞仍在

- **位置：** `spec.en.md` Trust boundaries 第 2 列；TR-04、TR-21、TR-24；`requirement.md` 風險表。
- **違反：** 「`localhost` prefers `127.0.0.1`」讀起來涵蓋整個程式，其實只涵蓋 `--url`。
- **證據：** 目標是另一台電腦、`HTTP_PROXY=http://localhost:3128` 時，連 proxy 仍走 anyio 的賽跑，IPv6 優先（`anyio/_core/_sockets.py:236-256`）。httpcore 會把 `Proxy-Authorization` 和請求標頭送給先接上的那個（`http_proxy.py:191-206`、`:279-290`）。
- **影響：** 同一台電腦上佔住 `[::1]:3128` 的程式，在 `http://` 加旗標時拿到 token。`https://` 時拿到 proxy 的登入資料，目標伺服器也連不上。「as 0.7.2」是刻意的，但沒有任何風險列點名。
- **信心：** high。
- **分級：** P2。

### F7. PLAIN 的文字給的位址沒有連接埠，照抄會把 token 送到本機的 80 埠

- **位置：** `traceability.md` 2.2 的 PLAIN；TR-20、TR-70。
- **違反：** user story 3、4：錯誤訊息要把人帶到安全的下一步。
- **證據：**
  - 文字是「for a server on this computer use http://127.0.0.1」，而預設 server 在 `:8765`。`http://127.0.0.1` 在 httpx 就是 80 埠，屬於本機，不會再被擋。
  - 另一種情形：server 只綁區網位址，使用者輸入了正確位址，訊息卻叫他改用 `127.0.0.1`，而那裡可能是別的程式。TR-70 只在 `localhost` 的脈絡提到後者。
- **影響：** 學生照抄後，本機的網頁伺服器或佔住該埠的程式收到 token。
- **信心：** 文字與解析 high，使用者會不會照抄 medium。
- **分級：** P2。補一句「同一個連接埠」就能解決。

### F8. 「之後不再試 `[::1]`」會被短暫的本機錯誤觸發，之後一直顯示 down，讀者找不到原因

- **位置：** TR-08、TR-15；第 4 節第 7 項；TR-70。
- **違反：** 後果沒有寫給讀者。`requirement.md` Q4 只寫給委員會看：「A server that moves to `[::1]` only needs a new start of the TUI」。
- **證據：**
  - TR-08 把「no socket left」算成「不是 refused」，TR-15 因此永久停用 `[::1]`。
  - 只聽 `[::1]` 的正常 server，只要 client 有一次遇到檔案描述元用盡之類的錯誤，之後就一直是 `ConnectError`。
  - 若防火牆把連到 `127.0.0.1` 的封包丟掉而不是拒絕，每次都會逾時，`[::1]` 永遠試不到。0.7.2 因為 IPv6 優先而能用。
  - TR-70 對 `[::1]` 只要求寫安全風險，不要求寫「重新啟動 TUI」或「改寫 `http://[::1]:…`」。第 4 節第 7 項只提到有別的程式的情形。
- **影響：** server 在瀏覽器正常，TUI 卻顯示 `down (server unreachable)`。現有說明只會叫人檢查 URL 與 proxy。
- **信心：** 狀態規則 high，發生頻率 low。
- **分級：** P2。

### F9. 期限到了算不算「不是 refused」，各處說法互斥

- **位置：** TR-19 對照第 1 節「Refused」、TR-06、TR-08、TR-15；`requirement.md` D2。
- **違反：** D2：「After … a deadline … `[::1]` is not tried. Once an attempt … ended otherwise than refused, this client never sends to `[::1]` again」。
- **證據：**
  - 第 1 節說期限不是 refused，TR-06 要求「every attempt … so far was refused」。
  - TR-19 卻說因期限放棄的嘗試「decides nothing for later requests」。
  - 例子：第一次連 `127.0.0.1` 因連線佇列滿而逾時，接著 server 停止、連線被拒。依 TR-19 會把 token 送到 `[::1]`，依 D2 與 TR-06 不會。
- **影響：** 選 TR-19 的實作，會在 client 從未連上、且 server 過載後停止時，把 token 交給 `[::1]` 的程式。範圍很窄。AC-02 的「that came to an end」偏向 TR-19，但名詞表與 D2 沒有跟著改。
- **信心：** 文字衝突 high，實際影響 low。
- **分級：** P2。

### F10. 報告只遮蔽、不跳脫伺服器文字，惡意伺服器仍可對終端機下控制碼，也能讓 token 看起來完整

- **位置：** TR-46、AC-08；`requirement.md` D9。
- **違反：** user story 5。畫面上的值會先遮蔽再跳脫，報告沒有對應要求。
- **證據：**
  - TR-46 處理的正是伺服器文字進到例外訊息的情形，例如學生子類別的 `ValueError`、`SyntaxError`。
  - Rich 只移除 7、8、11、12、13 這幾個控制碼（`rich/control.py:9-14`），不含 ESC（27），訊息會照原樣印出（`rich/traceback.py:667-675`）。
  - 伺服器在 token 中間插入 `\x1b[0m`，遮蔽就比對不到，終端機仍顯示完整的 token。
- **影響：** 只影響例外訊息帶有伺服器文字的子類別或自製 client。可以改動終端機狀態、嘗試寫入剪貼簿，或繞過報告遮蔽。0.7.2 也會印原始訊息，但從這個 epic 起報告是 cantus 自己的。「split」雖不在承諾內，這種看不見的切法與頁面讀者的理解不同。
- **信心：** medium（讀碼，未在終端機驗證）。
- **分級：** P2。

### F11. 沒有主機的 URL 要不要讀 proxy 設定沒有定義，「nothing is sent」其實靠 h11 擋住

- **位置：** TR-28；第 1 節「This machine」（「An empty host is neither」）；2.2 的檢查順序。
- **違反：** TR-28 預期 `http://:8765`「nothing is sent … as 0.7.2」。
- **證據：**
  - 空主機不是本機也不是另一台電腦，PLAIN 不會出現，而 proxy 設定只對「another computer」有規定。
  - 實際情境：`--url "http://$SERVER:8765"` 而 `SERVER` 沒設定。
  - 設了 `HTTP_PROXY` 時，httpx 的樣式會比中空主機（`_utils.py:192-203`），並連到 proxy。
  - token 沒送出，只因為 httpx 在主機為空時不加 `Host`（`_models.py:455`），h11 便拒絕（`h11/_events.py:116-117`）。這正是 spec 為了 `localhost` 要自己設定的標頭。
  - `https://` 加 proxy 時會先送出 `CONNECT :443` 與 proxy 登入資料，之後可能以 `ValueError` 當掉，不是 `down`（這點 medium，未執行）。
- **影響：** 實作若對所有主機自行帶 `Host`，沒有旗標也會把 token 明文交給 proxy，而且 TR-28 沒有要求在設了 proxy 時測試。
- **信心：** 規則缺口 high，目前不洩漏 high。
- **分級：** P2。

### F12. `IntrospectionClient` 的子類別若沒呼叫 `super().__init__`，行為未定義

- **位置：** 第 1 節「Known token」；TR-50；TR-67。
- **違反：** AC-09（自製 client 照 0.7.2 畫）與「Known token」的定義之間有縫。
- **證據：** 定義只把「不是 `IntrospectionClient`」的 client 排除。學生為了離線測試，可能繼承它、只覆寫 `snapshot`、`health`、`workflow`、`aclose`，不呼叫 `super().__init__`。0.7.2 的 app 只用這四個方法（`app.py:56-65`），所以能跑。若 app 直接讀取 client 的遮蔽物件，`on_mount` 就可能以 `AttributeError` 當掉。
- **影響：** 升級後離線示範無法啟動。取決於實作。
- **信心：** low。
- **分級：** P2。

## 4. 查過、沒有列為 finding 的項目

- **怪異 URL：** `127.0.0.1.`、`0177.0.0.1`、`%6cocalhost`、有 zone 的位址，依 httpx 的解析都不會被誤判為本機。
- **轉址：** 不跟隨，所以只在建立 client 時檢查一次就夠。
- **已點名的刻意後果：** K4、每個新 client 重新計算的 `[::1]`、旗標下的 J3 與 J6、不足 8 字元的 token、包裝過的 client 不遮蔽、環境變數改變後 client 仍送舊 token。
