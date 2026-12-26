<!-- 導言，放在 [Unreleased] 標題之後、第一個小節之前 -->

> 這裡的 `cantus tui` 變更屬於 0.7.2，含有破壞性變更：回應超過 1 MiB 或 5 秒內沒有送完的 server 不再能顯示，無法啟動或當掉時的結束狀態從 0 改成 1，`cantus.tui` 的 Python API 也有變動。`~=0.7.0`、`>=0.7` 這類版本條件都會裝到這一版；想留在原版，請釘住 `cantus-agent==0.7.1`（連同你用的 extra）。逐項的修改前後程式碼見 [`MIGRATION_v0.7.1_to_v0.7.2.md`](docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md)。

### 💥 Breaking Changes

只從命令列使用 `cantus tui` 的人，只要看開頭寫著「命令列」的項目；其餘是給匯入 `cantus.tui` 的程式與測試。

- **命令列：`cantus tui` 無法啟動或當掉時，以狀態 1 結束**：設定不能用或當掉時以前是 0，所以檢查結束狀態的 script 現在會看到失敗。啟動時發現 token、`--url`、proxy 設定或 `SSL_CERT_FILE` 不能用，會印出一行 `cantus tui: error: …`，不再印 traceback；結尾有空白或換行的 token 也在啟動時就拒絕。啟動時看不出來的問題（例如 proxy 的 port 大於 65535）仍會當掉。`run_tui()` 在這些情況丟出 `SystemExit(1)`，以前會直接返回（[C1](docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md#a-failed-start-or-a-crash-ends-with-status-1-c1)）。([#120])
<!-- T-0068：自動刷新間隔只接受大於 0 的有限數字，其他值印一行並以狀態 2 結束（C2）；開頭同樣寫「命令列」。等票合入後依實際行為撰寫。 -->
- **命令列：每個請求總共 5 秒，每個回應最多 1 MiB，不收壓縮過的回應**：以前沒有這些上限。回應超過 1 MiB 的 server（通常是 tool 非常多，或說明非常長）不再能顯示，請少註冊一些 tool，或縮短說明；中間的 tunnel 或 proxy 會壓縮回應時，請不經過它連線，或關掉壓縮。server 需要更多時間時，可以從 Python 啟動並調高 `timeout`（[C3](docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md#each-request-has-5-seconds-each-answer-1-mib-and-none-may-be-compressed-c3)）。([#100], [#110])
- **`IntrospectionClient(timeout=)` 是整個請求的時間**，包含連線，以前是每次讀取的時間；只接受大於 0 的有限數字，`None` 與 `httpx.Timeout` 會丟出 `ValueError`（[N1](docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md#timeout-is-for-the-whole-request-and-has-to-be-a-number-n1)）。([#100])
- **`FetchResult.error` 的新值**：`timed out`（以前是 `ReadTimeout: …`）、`response too large` 與 `compressed response`。後兩種優先於狀態碼，所以太大或被壓縮的 `404`（太慢的也是）是錯誤，不是「沒有步驟」。每一種轉址都是 `HTTP 3xx`（[N2](docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md#fetchresulterror-has-new-values-n2)）。([#100], [#110])
- **`IntrospectionClient` 丟出的例外**：不能送出的 token 是 `ValueError`（非 ASCII 字元以前是 `UnicodeEncodeError`，結尾空白以前不會丟例外）；例外不再帶有套件的原始訊息、`__cause__` 與 `errno` 這類屬性，請只比對型別。`aclose()` 之後的請求回傳錯誤 `client closed`，不再丟出 `RuntimeError`（[N3](docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md#an-unusable-setting-raises-when-the-client-is-made-and-the-types-differ-n3)–[N5](docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md#requests-share-nothing-and-a-closed-client-answers-n5)）。([#100], [#120])
- **`IntrospectionClient` 必須在 asyncio 底下執行**：0.7.1 在 Trio 底下剛好也能用，但文件從來沒有這樣寫；現在會丟出 `RuntimeError: no running event loop`。請從 `asyncio.run(...)` 執行的程式呼叫它；`cantus tui` 不受影響（[N6](docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md#the-client-needs-asyncio-n6)）。([#100])
- **`CantusTUI` 在第一次刷新完成之前就啟動**，`await app.action_refresh()` 也會先返回；啟動後馬上讀 pane 的測試，要先 `await app.workers.wait_for_complete()`。請求在 app 自己的 Textual worker 裡執行，所以子類別的 `on_worker_state_changed` 會看到它們，`app.workers.cancel_all()` 也會停掉它們。自製 client 丟出的例外，在 `run_test()` 裡變成 Textual 的 `WorkerFailed`，原本的例外在 `error`（[A1](docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md#the-app-starts-before-its-first-refresh-is-done-a1)、[A2](docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md#an-exception-of-your-client-arrives-as-workerfailed-a2)）。([#118])
- **自製 client 的呼叫會被取消**：選了別的 run 時，取步驟的呼叫會收到 `CancelledError`；使用者離開時，進行中的呼叫都會收到。請讓它傳出去；app 不限制你的呼叫花多久，請自己設上限（[A3](docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md#a-client-of-your-own-is-cancelled-and-has-to-end-by-itself-a3)）。([#118])
- **刷新不再送出 `RowHighlighted`**，每次刷新最多只要求一次步驟（以前最多三次）；只換欄位的事件不會送出請求（[A4](docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md#fewer-selection-events-and-requests-a4)）。([#118], [#119])
- **`format_replay()` 與 `format_dataflow()` 最多回傳 1000 行、50,000 個字元**，再加一行 `… N more not shown`；`format_step()` 的每個值最多 500 個字元，`format_dataflow()` 箭頭上的兩個值與 `format_inspector_header()` 的值最多 80 個。`.body`、`row_count`、`current_run_id()` 等也只知道畫出來的部分（[P1](docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md#the-text-helpers-return-a-limited-text-p1)、[P3](docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md#panes-know-the-drawn-rows-only-and-all-have-a-border-p3)）。([#102])
- **pane 每次更新都會重設 `border_title`**：自訂標題請改在子類別設 `BORDER_TITLE`。七個 pane 都自帶圓角外框，原本沒有框的，裡面會少兩列、兩欄（[P2](docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md#a-pane-sets-its-own-title-at-every-update-p2)、[P3](docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md#panes-know-the-drawn-rows-only-and-all-have-a-border-p3)）。([#102])
- **`update_health(reachable=False)` 的意思改為「兩個請求都連不上、連線中斷，或收到的不是正常的 HTTP」**：送出後逾時的請求不算。`InspectorPane.show_run()` 會被呼叫得更多次（[P4](docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md#reachable-and-show_run-mean-more-p4)）。([#100], [#119])

### ✨ 新增 (Added)

- `cantus tui` 沒有顯示全部內容時，pane 的標題會寫出來：`· N hidden` 是少了幾列或幾行，`· long text cut` 是有太長的值被截短。([#102])
- Inspector 會立刻換成你選的 run，步驟送到之前顯示 `(loading…)`；以前會一直顯示上一個 run 的步驟。([#119])
- Health 會分辨「連不上」、「太慢」（`timed out`）、「太大」與「被壓縮」；Inspector 會說明後三種。([#100], [#110])
- `cantus.tui.client` 的常數 `TIMED_OUT`、`TOO_LARGE`、`COMPRESSED`，以及 `cantus.tui.widgets` 的 `LOADING_TEXT`。([#100], [#110], [#119])

<!-- 以下接在現有「變更 (Changed)」小節的最後，T-0066 的項目不動 -->

### 🔄 變更 (Changed)

- `cantus tui` 每個 pane 最多顯示 1000 列或 1000 行，合計最多約 50,000 個字元；一個值最多 500 個字元。要看完整內容，請直接向 server 要（指令見 [TUI 頁](docs/site/zh-tw/tui.md)）。([#102])
- `cantus tui` 的每個請求都使用新的連線，也重新查詢主機名稱，不保留 cookie；執行中查不到名稱時會顯示連不上，0.7.1 則會沿用原本的連線。`IntrospectionClient` 在每次請求時重新讀取 token 與 proxy 設定。([#100])
- 在 Sessions 清單按住 `Down` 時，經過的每個 run 最多會送出一個請求，不會先等一下；server 很慢時請一次按一下。([#118])
- `tui` extra 多列出三個套件的版本：`rich>=14.2`、`anyio>=4.16,<5` 與 `httpcore>=1.0.9,<2`。它們原本就會跟著 Textual 與 httpx 安裝；環境裡的版本比較舊時會一起升級（[I1](docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md#the-tui-extra-names-three-more-packages-i1)）。([#100], [#102])

<!-- 以下接在現有「修復 (Fixed)」小節的最後，T-0066 的項目不動。
T-0068 另外修好 client 的 repr 在少見的網址寫法下留下使用者名稱；合入後判斷是否值得在這裡或「安全性」寫一行。 -->

### 🐛 修復 (Fixed)

- **`cantus tui` 等待 server 時，按鍵照常有作用**，包括 `q`；以前在啟動時、按 `r` 之後與選了 run 之後，要等 server 回答才會處理按鍵，而且可能沒有時間上限。正在刷新時按 `r` 沒有作用。([#118])
- `cantus tui` 不再因為 server 的轉址網址無效，或 TLS 連線中途損毀而當掉，也不再因為很大或壓縮過的回應而長時間沒有反應。([#110], [#102])
- 好幾個 run 的 id 相同，或 run 沒有 id 時，只要那一列的 id 沒變，刷新之後高亮就留在原本那一列；以前會跳到別列。([#119])
- 用滑鼠選取文字之後，如果 pane 的文字變短，按 `Ctrl+C` 不再讓 `cantus tui` 當掉；選到的位置已經沒有文字時，剪貼簿可能被清空。([#119])

### 🔒 安全性 (Security)

0.7.1 列為已知、尚未修正的 `cantus tui` 問題，這一版修掉兩項：

- **當掉的畫面不再印出 token 與密碼**：包括 `bearer` 的 token、`api-key` 的 key、`--url` 裡的密碼與 proxy 網址裡的密碼。原因是連線時，報告只寫出錯誤的種類與程式裡的位置。以前當掉過的話，請照 0.7.1 的說明換掉它們。([#120])
- **修掉已知會讓 `cantus tui` 結束或沒有反應的 server 回應**：靠上面的時間與大小上限、不收壓縮過的回應，以及在背景執行的請求。server 送來很多資料時，剛刷新完的那一刻按鍵仍可能要等一下。實測只在 macOS 上做過。([#100], [#102], [#110], [#118])

`cantus tui` 仍然有的已知問題（0.7.1 也有），這一版沒有改變：

- **token 可能送到 proxy**：`--url` 是 `http://` 開頭時，環境變數或系統設定指定的 proxy 會收到請求與憑證，連自己電腦上的 server 也一樣。請先照 [TUI 頁](docs/site/zh-tw/tui.md#三種認證模式)設定 `NO_PROXY`。看到 proxy 不能用的訊息時，請取消那個設定，不要換一個能用的 proxy。
- **token 可能送到別的程式**：`--url` 寫 `localhost` 時，在 `[::1]` 的同一個 port 上監聽的程式可能收到，請改寫 `127.0.0.1`；server 停止之後，佔用同一個 port 的程式也會收到，所以請先結束 `cantus tui` 再停止 server。
- **server 送回來的內容不會遮住**：server 如果把 token 寫進回應，畫面上就看得到；當掉的報告也可能有 server 送來的內容。請只連到自己信任的 server，分享畫面或報告之前先看過。
- **使用 SOCKS proxy 時，連線中途出錯仍可能讓 `cantus tui` 當掉**：安裝 `socksio` 只解決啟動時的錯誤。請取消指定 SOCKS proxy 的變數（大小寫兩種名稱都要），或在系統設定裡關掉它。報告裡沒有 token 與密碼，結束狀態是 1。

<!-- 檔案結尾的連結定義 -->

[#100]: https://github.com/schola-cantorum/cantus/pull/100
[#102]: https://github.com/schola-cantorum/cantus/pull/102
[#110]: https://github.com/schola-cantorum/cantus/pull/110
[#118]: https://github.com/schola-cantorum/cantus/pull/118
[#119]: https://github.com/schola-cantorum/cantus/pull/119
[#120]: https://github.com/schola-cantorum/cantus/pull/120
