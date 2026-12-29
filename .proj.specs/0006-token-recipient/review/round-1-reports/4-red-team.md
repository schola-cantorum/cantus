# Epic 0006 對抗性審查：軸 4（Red team），第 1 輪

## 1. 已讀輸入

| # | 檔案 | 狀態 |
|---|---|---|
| 1–3 | `spec.en.md`、`traceability.md`、`requirement.md` | read |
| 4 | `docs/adr/0019-…` | read |
| 5–7 | `reports/probe/README.md`、`probe.py`、`baseline.txt`、`prototype.txt` | read |
| 8–9 | `AGENTS.md`、`CONTEXT.md` | read |
| 10 | ADR-0018、ADR-0013、ADR-0002 | read |
| 11–12 | `docs/agents/review.md`；`workflow.md` stage 2 到 8 | read |
| 13–14 | 委員會 README；`OPEN-QUESTIONS.md` OQ-026 到 OQ-028 | read |
| 15–16 | `cantus/tui/client.py`、`_tls.py`、`_text.py`、`__init__.py`、`app.py`、`widgets.py` | read |
| 17 | `cantus/cli.py` 的 `tui` 部分與 parser 開頭；`cantus/serve/_guard.py` 的 `is_loopback_host` | read |
| 18 | `tests/tui/test_no_secret.py`、`test_crash.py`、`leaks.py` | read |
| 19 | `docs/site/tui.md`；`pyproject.toml` 的 `tui` extra | read |

額外讀了：
- 專案檔案：`reports/probe/prototype.diff`、`run-linux.sh`（只當可行性參考）、`cantus/tui/_framing.py`。
- 專案文件（部分段落）：`docs/site/quickstart-desktop.md`、`docs/site/protocols/serve.md`、epic 0005 的 spec 與 traceability。
- 已安裝原始碼（部分）：httpx 0.29.0、httpcore 1.0.9、anyio 4.16.0、textual 8.2.8、rich 14.2.0、h11 0.16.0、CPython 3.13.11 的 asyncio 與 ipaddress。

版本證據：
- worktree 的 HEAD 指向 `specs/0006-token-recipient`，該 ref 是 `5831c3bc…`。
- 我沒有 shell，所以沒有自行重算 prompt 的 SHA-256，也沒有用 `git status` 確認乾淨。
- 以下全部是讀碼結論，沒有執行任何程式。標「未實測」的是連讀碼也不能完全確定的部分。

## 2. 完成狀態

`complete`（軸 4）。沒有 P0；P1 共 5 項，P2 共 14 項。

## 3. 發現

### P1

**1. 遮蔽「整個值」會讓惡意 server 重新卡住按鍵**
- 位置：`spec.en.md:58`（Masking works on whole values before they are shortened）；TR-41；AC-07。
- 違反：epic 0005 AC-18（每次按鍵 1 秒內處理）與 TR-78（一個 900,000 字的 label 加 999 條指向它的 edge）。本 spec 沒有任何一列管遮蔽的成本。
- 證據：
  - 0.7.2 的 `_escape` 到達 `limit` 就停（`_text.py:56-61`），所以每行成本固定。
  - `_dataflow` 對每條 edge 重新產生同一個目標 label（`widgets.py:173-177`）。改成先遮蔽整個值後，每種 token 形式約掃 999 × 900 kB ≈ 0.9 GB，每次更新一次，而且在 event loop 上。
  - 收得到 token 的 server 還能送「差一點就相符」的文字，讓搜尋更慢。
- 影響：惡意 server 可以重複卡住 TUI，`q` 也可能沒反應。這是遮蔽功能帶來的非預期回歸。
- 建議方向：遮蔽結果對同一個值只算一次，或只看「上限加 token 長度」的開頭。補一列，並把 epic 0005 的 `label`、`product`、`wide-*` 情境列為回歸。
- 信心：high（成本放大）；medium（實際秒數，未實測）。建議：**P1**

**2. TR-70 要求刪掉 `NO_PROXY` 建議，會讓同頁的 `curl` 指令把 token 送給 proxy**
- 位置：TR-70（no advice to set `NO_PROXY` for a server on this machine）；TR-71；AC-10。
- 證據：
  - `docs/site/tui.md:131` 教使用者用 `curl -H "Authorization: Bearer …"` 存下答案，並明說 curl 也會用環境的 proxy，所以要先設 `NO_PROXY`。照 TR-70 字面做，這句也得刪。
  - 同一句叫人把位址換成 `--url` 的值。用 `localhost` 時，curl 沒有本 epic「先 `127.0.0.1`」的保護。
  - `docs/site/protocols/serve.md:286` 也有帶 token 的 curl，沒有 proxy 提醒。
- 影響：頁面改說「本機不需要 `NO_PROXY`」後，使用者照著貼 curl，token 就直接給 proxy。這正是 K2 要擋的事，只是換了程式。
- 建議方向：TR-70 限定為「給 `cantus tui` 的建議」，另加一列要求 curl 指令保留或自帶防護（例如 `--noproxy`），並使用 `127.0.0.1`。
- 信心：high。建議：**P1**

**3. `127.0.0.1` 已接受連線又立刻斷線時，client 可能誤判為「沒連上」，改把 token 送到 `[::1]`**
- 位置：D2、TR-06、TR-08（closed → `[::1]` is not asked）、AC-02；`spec.en.md:52`。
- 證據：
  - asyncio 在 TCP 連上之後才建立 transport，並呼叫 `_set_nodelay` 的 `setsockopt`（`selector_events.py:942`、`base_events.py:192-196`），這裡沒有攔 `OSError`。
  - 對方已 reset 時，這個呼叫在 macOS 可能丟 `EINVAL`（憑既有知識，未實測）。
  - anyio 把任何 `OSError` 都收成「All connection attempts failed」（`_core/_sockets.py:198-202, 259-265`），httpcore 再轉成 `ConnectError`，`connect_tcp.complete` 不會觸發。client 因此看不出 TCP 曾經建立。
  - 同一條路也會把 `EADDRNOTAVAIL`、`EMFILE` 之類的本機錯誤當成「沒有接受」。
  - 請求在連線完成、但 event loop 還沒處理時被取消，同樣不會記下「已連上」。
- 影響：前端會「接受後立刻關閉」時（例如後端沒開的 port forwarder），佔住 `[::1]` 的程式就能拿到 token。Harness 的 `closed` 情境若在 accept 後稍等才關，測不到。
- 建議方向：規定只有「連線被拒」才算沒連上，其他連線錯誤一律不改試 `[::1]`。TR-08 加上「accept 後立即 RST」。
- 信心：medium。建議：**P1**

**4. AC-08 說 Textual 的 log 只得到錯誤的型別，但 Textual 自己會把完整訊息寫進去**
- 位置：AC-08 最後一句；TR-52；D9。
- 證據：
  - 所有 refresh 與 trace 都在 worker 裡跑（`app.py:261-263`）。
  - worker 失敗時，Textual 自己呼叫 `app.log.worker(self, "failed", repr(error))`，再記一次 `Traceback()`（`textual/worker.py:375-381`）。
  - 設了 `TEXTUAL_LOG` 時，`textual/__init__.py:85-94` 會把這些寫進檔案。
  - TR-52 只管「TUI 寫的」，AC-08 卻說整個 log，兩者範圍不同。只改 `app.py:357` 那一行做不到 AC-08。
- 影響：學生子類別的例外若含 run id（也就是被送回的 token），token 會以明文留在 log 檔，而文件與驗收都說不會。
- 建議方向：要嘛縮小 AC-08 並在頁面說明，要嘛規定例外在離開 `_run` 前就先處理。
- 信心：high（程式路徑）；medium（實際有人開 `TEXTUAL_LOG`）。建議：**P1**

**5. `SyntaxError` 的內容不走「訊息」這條路，遮蔽會漏掉**
- 位置：TR-46、TR-47（lines of source … unchanged）、AC-08。
- 證據：
  - Rich 對 `SyntaxError` 不印 `exc_value`，而是印 `syntax_error.line`（即例外的 `text`）和 `syntax_error.msg`（`rich/traceback.py:489-497, 649-665, 718`）。
  - 遮蔽 `exc_value` 對這種例外沒有作用；TR-47 又說原始碼行不改，等於指示實作者放過它。
- 影響：學生的子類別對 server 給的字串呼叫 `ast.literal_eval` 或 `compile` 而失敗時，那一行就是 server 的資料，token 會完整印出。
- 建議方向：TR-46 明列 `SyntaxError` 的文字行與 `msg`，TR-47 排除它。
- 信心：high（Rich 行為）；medium（發生機會）。建議：**P1**

### P2

**6. 每次更新時的當機，報告可能完全沒有程式位置**
- 位置：D9（the places in the code）；AC-06、AC-08；TR-37。
- 證據：worker 失敗時，Textual 把從未 raise 過的 `WorkerFailed` 交給 `_handle_exception`（`worker.py:383-384`）。它沒有 `__traceback__`，也沒有 `__cause__`。Textual 的預設報告靠 `sys.exc_info()` 才有位置（`app.py:3290`）。照 hook 的參數製作報告，就只剩一行。
- 影響：驗收只要求「沒有 token、沒有變數」，空報告也會通過。使用者會失去除錯資訊。
- 建議方向：AC-06 加上「報告有出錯處的 frame」。
- 信心：high。建議：**P2**

**7. 「as `repr` writes it」只涵蓋 token 單獨的 `repr`，涵蓋不到實際出現的形式**
- 位置：TR-46、AC-08。
- 證據：
  - worker 的例外一律再包一層 `repr`（`Worker raised exception: {error!r}`，`worker.py:54`）。學生寫 `f"no run {run_id!r}"` 時就是兩層。
  - 只含 `'` 的 token，單獨 `repr` 不會跳脫；外層字串同時有兩種引號時會變成 `\'`，不在三種形式內。
- 影響：含 `'`、`\` 的 token 會漏出 8 個以上的連續字元，違反 AC-08。頁面建議的產生方式（`token_urlsafe`、`openssl rand -hex`）沒有這些字元，所以影響小。
- 信心：high。建議：**P2**

**8. `FetchResult.error` 裡的函式庫訊息是 bytes 的 `repr`，只遮蔽原樣的 token 不夠**
- 位置：TR-43、AC-07。
- 證據：h11 的訊息把整行 header 用 `{!r}` 印出（`h11/_readers.py:68, 104`、`_headers.py:166`）。TR-43 只要求「as TR-40 and TR-41」，三種形式只規定給報告用。
- 影響：server 在格式錯誤的 header 送回含 `\` 或 `'` 的 token 時，`error` 仍有 8 個以上的連續字元。Python 使用者會印出或記錄它。
- 信心：high。建議：**P2**

**9. 換掉 `error_console` 會讓「fail closed」變回印出變數**
- 位置：`spec.en.md:60`；TR-38。
- 證據：`error_console` 是公開屬性，也是最後一道防線。若 hook 仍呼叫 Textual 原本的處理，Textual 會照樣產生 `show_locals=True` 的報告（`app.py:3290-3296`）。子類別或嵌入程式設 `app.error_console = Console(file=…)`，就會收到那份報告。TR-38 沒有這一列。
- 影響：想把報告存檔的學生會無聲失去保護。
- 建議方向：列出這個情況並規定結果，或根本不讓 Textual 產生那份報告。
- 信心：medium。建議：**P2**

**10. 製作自家報告時若失敗，沒有規定 app 要如何結束**
- 位置：D9、TR-38、AC-06。
- 證據：
  - `_handle_exception` 是在 `except` 區塊裡被呼叫的（`message_pump.py:666-670`），它自己再丟例外時，後面的關閉流程不會執行。
  - 既有測試 `test_an_answer_that_cannot_be_printed_does_not_keep_a_crash_from_ending_the_app` 說明這類問題發生過。
  - 若仍呼叫 Textual 的處理，它還是會對 server 的巢狀資料算 `repr`，舊風險仍在。
- 影響：可能出現「沒洩漏但卡死」，也沒有列要求狀態碼是 1。
- 信心：medium。建議：**P2**

**11. 子類別自己加的 pane 沒有被遮蔽，兩列之間有空隙**
- 位置：TR-40（every value from a server that a pane draws）；TR-50（panes without the app）；AC-09。
- 證據：學生覆寫 `compose()`，多放一個 `DataflowPane`，或自訂 widget 用 `format_step` 畫資料，這是「在 app 裡」但不是內建的七個 pane。兩列都沒說。包一層的 client（快取、記錄）也因為不是 `IntrospectionClient` 而整個 app 不遮蔽。
- 影響：頁面說會遮蔽，學生擴充的畫面投影時卻會顯示 token，而且沒有任何提示。
- 信心：medium。建議：**P2**

**12. 報告會印原始碼行，寫死在程式裡的 token 會出現**
- 位置：TR-37（no token … at all）與 TR-47（lines of source unchanged）互相矛盾；TR-70。
- 證據：spec 自己在 Testing Decisions 寫「Tokens in tests are made at random, because a report prints lines of source」（`spec.en.md:101`），但沒有要求告訴使用者。
- 影響：學生在子類別檔案裡 `os.environ[…] = "…"`，若位在出錯行附近，就會印出來。頁面若只說「報告不印變數、會遮蔽 token」，會讓人放心分享。
- 建議方向：TR-70 的清單加上這一點，TR-37 註明例外。
- 信心：high。建議：**P2**

**13. PLAIN 建議改用 `127.0.0.1`，對只綁區網位址的 server 會指錯對象**
- 位置：PLAIN 文字；TR-20（this computer's own network address）；`requirement.md:59`。
- 證據：server 以 `--host 192.168.1.20` 啟動時，`127.0.0.1` 的同一個 port 是空的，別的程式或使用者可以佔用。照訊息改網址後，token 就送給那個程式，而且不需要旗標。風險表只寫了「server 只在 `[::1]`」這一種反轉。
- 另一個未實測的疑點：server 綁 `0.0.0.0` 時，部分系統（Windows 尤其）可能允許別人再綁更明確的 `127.0.0.1`。
- 影響：錯誤訊息本身可能把 token 引到錯的程式。
- 建議方向：風險列改寫成「任何在 `127.0.0.1` 該 port 上的其他程式」，頁面說明此情況。
- 信心：medium。建議：**P2**

**14. `[::1]` 的保護只跟著 client 走，但指南會叫人重建 client**
- 位置：D2、TR-17、D6；第 4 節第 3 項（for a new token make a new client）；風險表「only until it first has」。
- 證據：每個新 client 都從「還沒連上過」開始。每次輪詢或每次重跑 notebook cell 就建立 client 的程式，在 server 重新啟動時，佔住 `[::1]` 的程式每次都有機會。
- 影響：剩餘風險比使用者被告知的寬。
- 建議方向：風險列與指南寫明「每個 client 各算一次」，並建議 `127.0.0.1`。
- 信心：high。建議：**P2**

**15. argparse 的縮寫讓旗標有很多名字**
- 位置：`spec.en.md:56`（one name）；TR-60。
- 證據：`cantus/cli.py:88, 175` 沒有設 `allow_abbrev=False`，所以 `--allow`、`--al` 都會打開它。
- 影響：放行敏感行為的旗標可以被短字或打錯的字打開。將來加入另一個 `--allow-…` 時，使用縮寫的指令會壞掉。TR-60 沒有這個邊界。
- 信心：high。建議：**P2**

**16. 遮蔽會洩漏弱 token 的內容**
- 位置：D8；`spec.en.md:62`（Eight characters）；AC-10。
- 證據：token 是常見字時，例如 `completed`（9 個字元，也是狀態值），畫面上該出現已知文字的地方會變成 `***`。看投影的人可由上下文猜出 token。能讓文字出現在畫面上的人也能用它逐一驗證猜測，不過只能整串比對，不能逐字推。
- 影響：只影響弱 token；0.7.2 沒有這個訊號。8 個字元的門檻不足以避免。
- 建議方向：頁面在說明 `***` 時，提醒使用隨機 token。
- 信心：high（行為）；low（嚴重度）。建議：**P2**

**17. 登入字串打錯時，PLAIN 沒說出真正的錯誤，只給了旗標**
- 位置：TR-25、PLAIN；`requirement.md:62`（What is left of J6）。
- 證據：`http://stu:12345` 會得到「a token is not sent over http:// to another computer … accept that with --allow-token-over-http」。因為「No text repeats a value」，使用者看不出主機被讀成 `stu`。
- 影響：最快的解法是加旗標，token 就送到名為 `stu` 的機器。風險表寫了結果，沒寫訊息會把人帶到那裡。
- 建議方向：訊息或頁面提示「若網址含帳密，先檢查 `@` 與主機」。
- 信心：medium。建議：**P2**

**18. 帶 zone id 的 `[::1%…]` 沒有規定**
- 位置：D3、TR-18、第 1 節 This machine（nothing is looked up）。
- 證據：httpx 用 `ipaddress.IPv6Address` 檢查，接受 `%zone`（`_urlparse.py:364-377`）。`is_loopback` 只看數值，所以 `::1%eth0` 算本機（`ipaddress.py:2170-2181`）。asyncio 對含 `%` 的主機會改走 `getaddrinfo`（憑既有知識，未實測）。
- 影響：不需旗標就送出，且不符「不查詢」的說法。目的地多半仍是本機。
- 信心：low。建議：**P2**

**19. 先建 client、後設變數的程式會無聲送出沒有 token 的請求**
- 位置：TR-31；第 4 節第 3 項。
- 證據：0.7.2 每次請求都讀變數（`client.py:225-235, 363`），所以這種順序能用。改版後 client 一直收到 `401`，沒有任何提示。第 3 項只說「code that changes the variable」。
- 影響：notebook 使用者會去查 token 對不對，而不是建立順序。
- 建議方向：指南明寫「先設變數，再建 client」。
- 信心：high。建議：**P2**

### 檢查過、沒有列為發現

- `localhost` 與 IDNA、全形字、Unicode 大小寫的混淆：httpx 會正規化或拒絕，和 D3 使用同一份解析結果。
- `http://:@host`：httpx 不送 Basic，與 Login 的定義一致。
- 旗標加 proxy 或名稱被改指向、K4、`[::1]` 在第一次連線前先到：spec 已點名為接受的風險，不重提。
