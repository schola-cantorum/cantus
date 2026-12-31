# `cantus tui` — 終端機觀測儀表板

`cantus tui` 是一個**唯讀**的終端機儀表板（Textual TUI）。它透過 server 的 `/introspection` 與 `/health` endpoint，連到一個正在執行的 `cantus serve` 實例，把它當下的執行期狀態即時 render 出來。這個儀表板不會下任何指令，也不會更動 server 的任何狀態——所以你大可把它一直開著對著課堂上的 demo，完全不用擔心手一滑按到鍵就改壞了什麼。不過它會向 server 要資料，遇到[步驟非常大的 run](#when-the-server-refuses-or-sends-odd-data) 時，可能讓 server 變慢，其他人都要等；有用 token 時，只要它開著，每次刷新都會送出 token。

想了解每個 endpoint 背後的資料契約，請看 [`docs/protocols/serve.md`](./protocols/serve.md#introspection-endpoints)。

## 安裝與啟動

`cantus tui` 需要 `tui` extra。Textual 這個相依藏在一道 lazy import gate 後面，所以如果參數都正確、但少裝了這個 extra，`cantus tui` 會印出這一行，然後以結束代碼 1 退出：`cantus tui: error: the tui extra is not installed. Run: pip install "cantus-agent[tui]" (in a uv environment: uv pip install "cantus-agent[tui]")`。裝好 extra 再啟動儀表板：

```bash
pip install "cantus-agent[tui]"
cantus tui --url http://127.0.0.1:8765
```

用 `uv venv` 建立的環境裡沒有 `pip`，請改用 `uv pip install "cantus-agent[tui]"` 安裝。

如果 server 像[桌面版 quickstart](./quickstart-desktop.md#serve-via-cli) 那樣用 `--auth-mode bearer` 啟動，TUI 要帶上同一組 token，`/introspection` 才不會回 `401`。從 0.7.3 起，server 的網址是 `127.0.0.1`、`localhost` 或 `[::1]` 時，TUI 會直接連線，你的電腦有用 proxy 也一樣。在 0.7.2 以前（含）的版本，proxy 可能收到 token，請先照 [token 警告](#三種認證模式)裡的「送到 proxy」設定 `NO_PROXY`。你的版本要看 `uv pip show cantus-agent` 或 `pip show cantus-agent` 的輸出；Health 顯示的是 server 的版本。接著在同一個 shell 裡執行下面的指令，`CANTUS_SERVE_BEARER_TOKEN` 要存著跟 server 同一組 token：

```bash
cantus tui --url http://127.0.0.1:8765 --auth-mode bearer
```

常用旗標：

| 旗標 | 預設值 | 用途 |
| --- | --- | --- |
| `--url` | `http://127.0.0.1:8765` | 目標 `cantus serve` 的 base URL（本機位址、或經由 tunnel 對外曝光的位址都行；前面只要有 tunnel 或 proxy，就請用 `--auth-mode bearer` 或 `api-key` 啟動 server；沒開 auth（也沒設 opt-out）時，Cloudflare Tunnel 後面的 server 會對 TUI 回 `403`） |
| `--auth-mode` | `none` | 認證模式，三選一：`none` / `bearer` / `api-key`，必須跟 server 的 `auth_mode` 一致 |
| `--poll-interval` | `2.0` | 自動刷新間隔，單位是秒，最小是 `0.01`。如果設成更小的數字，或設成不是有限數字的值，例如 `inf`（無限大）、`nan`（不是數字）或文字，TUI 不會啟動，而是印出用法說明，在最後一行寫出原因，並以結束代碼 2 退出。這項檢查從 0.7.2 起才有；0.7.1 遇到負數會卡住，按什麼鍵都沒有作用。想停止自動刷新，請按 `p` |
| `--allow-token-over-http` | 關閉 | 從 0.7.3 起才有。server 在自己電腦上，或網址是 `https://` 開頭時，都不需要。加了之後，TUI 也會把 token 經由 `http://` 送到別台電腦，傳送途中的每個人都能讀到 token。請看[用 http 連別台電腦](#another-computer-over-http) |

## `cantus tui` 無法啟動時 {#when-cantus-tui-does-not-start}

啟動時如果發現 token、URL、proxy 設定或 TLS 憑證不能用，`cantus tui` 會在畫出任何畫面之前印出一行說明，然後以結束代碼 1 退出。這一行不會重複你輸入或設定的內容，因為裡面可能有密碼。

| 訊息 | 常見原因 |
| --- | --- |
| `cantus tui: error: CANTUS_SERVE_BEARER_TOKEN holds a character that cannot be sent in an HTTP header` | token 結尾有看不見的換行或空白、開頭有一起複製到的隱藏字元（BOM），或含有非 ASCII 的文字。用 `--auth-mode api-key` 時，訊息裡是 `CANTUS_SERVE_API_KEY`。請重新設定這個變數 |
| `cantus tui: error: --url is not an address that can be used; check the host and the port` | IP 位址的數字太大，例如 `192.168.1.500`；port 不是數字，或大於 65535；`xn--` 開頭的主機名稱打錯。網址少了 `http://` 或 `https://` 時，TUI 通常會啟動，並顯示 `down (server unreachable)`；從 0.7.3 起，只有沒有 token 時才會這樣。少一條斜線的網址（`http:/`）則不管有沒有 token 都會這樣 |
| `cantus tui: error: the proxy settings cannot be used; check HTTP_PROXY, HTTPS_PROXY, ALL_PROXY and NO_PROXY, also in lower case, and the proxy settings of the system` | SOCKS proxy（`socks5://`）少了需要的 Python 套件，用 `pip install socksio` 安裝（裝了之後，連線中途出錯時 TUI 仍可能當掉）；用了 TUI 不支援的 `socks4://`；port 不是數字；`NO_PROXY` 裡有 `fe80::/10` 或 `[::1]`。**如果 server 的網址是 `http://` 開頭，不要改找能用的 proxy，因為它可能收到你的 token。** 請取消指定 proxy 的變數（大小寫兩種名稱都要），或在系統設定裡關掉那個 proxy，再照 [token 警告](#三種認證模式)裡的「送到 proxy」設定 `NO_PROXY`。如果是 proxy 本身不能用，只把 server 寫進 `NO_PROXY` 還不夠：即使沒有請求會用到它，這樣的設定也會讓 TUI 無法啟動。從 0.7.3 起，網址在 `http://` 或 `https://` 後面是 `127.0.0.1`、`localhost` 或 `[::1]` 時，不會出現這一行；0.7.2 則會 |
| `cantus tui: error: the certificates cannot be loaded; check SSL_CERT_FILE and SSL_CERT_DIR` | `SSL_CERT_FILE` 的路徑不對（`httpx` 套件的版本較舊時，TUI 會忽略這個問題照常啟動），或那個檔案沒有憑證、沒有讀取權限。請改正或取消這個變數。`SSL_CERT_DIR` 設錯時不會有這一行：TUI 會啟動，但 `https://` 的 server 可能顯示 `down (server unreachable)` |
| `cantus tui: error: a token is not sent over http:// to another computer, because others on the way can read it; for a server on this computer use http://127.0.0.1 and its port, else https://, or accept that with --allow-token-over-http (in Python: allow_token_over_http=True)` | 從 0.7.3 起才有。網址是 `http://` 開頭，而主機不是 `127.0.0.1`、`localhost` 或 `[::1]`。請先確認是不是該寫 `https://`。server 在自己電腦上時，請檢查主機：`127.0.0.1` 後面多了空白、你的電腦在網路上的位址、電腦名稱與 `0.0.0.0`，都算別台電腦。改寫成 `127.0.0.1` 之前，請先確認 server 有在那裡監聽，做法在下面連結的那一節。網址裡有帳號密碼時，可能是後面少了 `@` 和主機，所以帳號被當成主機。開 server 給全班用的老師，指令在[用 http 連別台電腦](#another-computer-over-http) |
| `cantus tui: error: --url has to begin with http:// or https:// when a token is used` | 從 0.7.3 起才有。網址少了 `http://` 或 `https://`，例如 `localhost:8765`；前面多了空白；用了全形冒號（`：`）；或寫成別的開頭，例如 `ws://`。在 0.7.2，`ws://` 會在沒有加密的情況下送出 token |
| `cantus tui: error: --url holds a user name or password, which is sent in the same header as the bearer token and would replace it; take it out of the address, or use api-key at the server and here` | 從 0.7.3 起才有，用 `--auth-mode bearer` 時出現。這樣 server 收到的會是帳號密碼，而不是 token。如果你不能更改 server 的設定，請把帳號密碼從網址裡拿掉 |
| `cantus tui: error: the app crashed, and the report was left out because it could show the token` | 從 0.7.3 起才有；它不是啟動前的檢查，而是 TUI 當掉了，又做不出可以安全顯示的報告。原因可能是 `textual` 套件的版本較新。請安裝最新的 `cantus-agent[tui]`；如果還是出現這一行，請回報，並附上 `cantus-agent` 與 `textual` 的版本 |

如果 TUI 因為別的原因當掉，會印出一長串錯誤報告（traceback），同樣以結束代碼 1 退出。如果錯誤發生在 TUI 建立或使用連線的時候，報告會寫出錯誤的種類與程式裡的位置，但不含原本的訊息，因為裡面可能有密碼。按 `q` 離開時，結束代碼是 0。

從 0.7.3 起，錯誤報告不含變數，只有錯誤的種類、訊息與附註、引發它的其他錯誤，以及程式裡的位置和前後幾行程式碼。如果你改寫了 `CantusTUI`，想看某個值，請自己攔下例外並印出來。

從 0.7.3 起，錯誤報告裡的訊息不上顏色，看不見的字元會寫成 `\x1b` 這樣的文字，太長的部分會切掉並標上 `…`，因為很長的訊息可能讓 TUI 遲遲無法結束。每則訊息最多 10,000 個字元，同一個錯誤的全部附註合計也是；整份報告的訊息合計 50,000，超過之後每則最多 80。`SyntaxError` 指出的那一行最多 500。子類別的 CSS 寫錯時，每個錯誤用三行說明：在哪裡、錯在哪、那一行 CSS（錯誤在例外群組 `ExceptionGroup` 裡時沒有這個說明）；最多列出十個，最後一行寫出還有幾個。

**分享錯誤報告之前，請先看過。** 裡面仍可能有：

- server 送來的內容（出現在錯誤訊息或附註裡時）。如果 server 把你的 token 送回來，也可能包括它。從 0.7.3 起，你的 token 在這裡會是 `***`，但[有些例外](#when-a-server-sends-your-token-back)；0.7.2 以前（含）的版本會直接印出來。
- 錯誤附近的幾行程式碼。如果你把 token 直接寫在自己的程式裡，它可能就在其中。

如果你用 `TEXTUAL_LOG` 變數打開 Textual 的 log，錯誤訊息可能會被記在裡面，其中也可能有 server 送來的內容。從 0.7.3 起，只有背景工作（例如向 server 要資料）讓 TUI 當掉，或你自己加的背景工作失敗時才會這樣；在 0.7.2，某個分頁無法顯示資料時也會。Textual 的開發工具也會收到同樣的訊息。如果你自己的 Python 程式打開了 log，`httpx` 會在 `INFO` 等級寫出完整的網址，包括裡面的密碼與 run id；`httpcore` 會在 `DEBUG` 等級寫出 SOCKS proxy 的帳號密碼。這些內容都不會遮住，所以分享 log 之前請先看過。

0.7.2 的報告還會列出變數，所以也可能有這些內容：你的 token（server 把它當成 run 的 id 送回來，而 TUI 在要那個 run 的步驟時當掉），以及 `--url` 裡不在 `@` 前面的密碼（帳號密碼後面少了 `@` 和主機，或密碼寫在路徑或 `?` 後面）。

表格裡的訊息、不含原本訊息的報告，以及結束代碼 1，從 0.7.2 起才有；表格的最後四行則是 0.7.3 起才有。0.7.1 遇到這些情況，多半會印出錯誤報告，裡面可能有你的 token，而且結束代碼是 0；token 結尾有換行或空白時，它會照常啟動，並顯示 `down (server unreachable)`。

## 五個分頁

一啟動，畫面就是一個帶五個分頁的 `TabbedContent`。按數字鍵 `1`–`5` 就能在它們之間切換：

| 鍵 | 分頁 | 顯示內容 |
| --- | --- | --- |
| `1` | **Dashboard** | 主總覽。左側是 Sessions 清單（最近被 dispatch 的那幾個 run），右側由上到下堆疊著 Queue（各 channel 的 queue 深度）與 Health（server 有沒有回應、它的 `cantus_version`，以及出錯時[是哪裡出了問題](#when-the-server-refuses-or-sends-odd-data)） |
| `2` | **Tools** | 列出伺服器上 tool 的名稱、說明與引數名稱，最多前 1000 個；若有 run 正在進行、且當下用到某個 tool，那個 tool 會被標記出來 |
| `3` | **Permissions** | 認證設定：`auth_mode`、`dashboard_requires_auth` / `introspection_requires_auth` 這兩個 flag（`auth_mode` 是 `none` 時，兩個都沒有作用），以及被 auth gate 擋住的路徑清單。`cantus serve` 不會在這裡送出 token 值；別的 server 若送了，TUI 可能會顯示出來；從 0.7.3 起，[只會遮住你自己的 token](#when-a-server-sends-your-token-back) |
| `4` | **Dataflow** | 由 registry 與 channels 推導出來的靜態元件拓樸（節點與邊：serve、event stream、各個 tool、各個 channel） |
| `5` | **Inspector** | 單一 run 的 Action/Observation 步驟軌跡（從某一列 Sessions 鑽進去看，詳見下方） |

## 鍵位

| 鍵 | 動作 |
| --- | --- |
| `1`–`5` | 切換到對應分頁 |
| `Enter` | 在 Dashboard 的某一列 Sessions 上按 `Enter`，會跳到 **Inspector** 分頁、顯示那個 run 的步驟軌跡（移動反白的那一列，Inspector 的內容也會跟著更新）。在 Inspector 裡按 `Enter`，會再要一次 TUI [不再自動重新要的步驟](#when-the-server-refuses-or-sends-odd-data) |
| `r` | 立即刷新（不等自動 poll）；如果正在刷新，按了不會有作用；TUI 不再自動重新要的步驟，按 `r` 也不會重新要 |
| `p` | 暫停 / 恢復自動刷新（暫停時標題列顯示 `PAUSED`） |
| `q` | 離開。還在進行的請求會停止。如果你的電腦正好在查詢 server 的主機名稱，要等查詢結束，shell 的提示符號才會出現 |

TUI 等待 server 回應時，按鍵照常有作用。server 送來非常多資料時，剛刷新完的那一刻，按鍵可能還是要等一下。在 Python 3.10.0 到 3.10.6 上，惡意的 server 仍可能讓按鍵反覆失去反應，每次約 10 秒，請用較新的 Python。使用 `https://` 網址或 `https://` proxy 時，對方仍可能讓一個 CPU 核心很忙，也讓畫面沒有資料；按 `q` 就能離開。按鍵的反應是在 macOS 上實測的。等待時按鍵有作用，以及這時 `r` 與 `q` 的行為，從 0.7.2 起才有。

自己寫的 Python 程式如果呼叫 `run_tui()`，或用 `IntrospectionClient` 連到 `https://` 網址或經過 `https://` proxy，結束時如果 TLS 計算還沒做完，極少數情況下可能會當掉。從 0.7.3 起，`cantus tui` 指令會避開這個問題：這時它會直接結束，不做 Python 的收尾。

移到另一個 run 時，Inspector 的第一行會立刻換成那個 run（開頭是 `run` 的那一行）；步驟還沒送到之前，下面顯示 `(loading…)`。5 秒之內，步驟就會出現，或改為顯示一段說明，例如以 `timed out` 開頭的那一行；[下一節](#when-the-server-refuses-or-sends-odd-data)有解釋。如果每次刷新都換了一批新的 run，或你一直移動、一直按 `Enter`，`(loading…)` 就可能停留更久。在已經顯示的 run 上按 `Enter`，舊的步驟會留著，直到新的送到。第一行每次刷新都會更新，所以有一小段時間，它可能比下面的步驟新。

刷新之後，反白會留在同一個 run，清單位移了也一樣。如果清單不再顯示那個 run，就會改為反白第一列，Inspector 也跟著換。如果有好幾個 run 的 id 相同，或某個 run 沒有 id，TUI 就分不出它們：只要那一列的 id 沒變，反白就留在原本那一列；否則會移到第一個有同樣 id 的 run，或移到第一列。

`(loading…)`、第一行在步驟送到之前就更新，以及 id 重複或缺少時反白留在原本那一列，從 0.7.2 起才有。在 0.7.1，Inspector 會一直顯示上一個 run 和它的步驟，直到 server 回答或請求失敗。

Inspector 裡顯示的 workflow 步驟 `summary` 是一份**結構投影**，`cantus serve` 送出前就已經去除敏感內容。它只保留 tool 名稱、引數的**鍵名**，以及結果的**型別名稱**，不含引數值、結果值或原始例外訊息。TUI 不會幫你找出或遮住憑證，只有[你自己的 token](#when-a-server-sends-your-token-back) 例外（從 0.7.3 起）：對方如果不是未經修改的 `cantus serve`，就能在這裡放任何內容，所以請只連到自己信任的 server。能呼叫 tool 的人可以自己決定這裡顯示的引數名稱，所以某一行可能看起來像步驟，其實沒有執行過。server 讀不懂內容的呼叫會一直顯示 `running`，但 tool 沒有執行。你複製的時候，server 也可能改變文字，所以不要把儀表板上的文字貼進 shell。

## server 拒絕請求，或送來奇怪的資料時 {#when-the-server-refuses-or-sends-odd-data}

Health pane 會說明 `/health` 或 `/introspection` 哪一個失敗、怎麼失敗。Sessions、Tools、Permissions、Dataflow 與 Queue 會留著上一次成功刷新的內容，直到下一次刷新成功。5 秒與 1 MiB 的上限、拒絕壓縮過的回應，以及 `timed out`、`too large`、`compressed` 這些訊息，從 0.7.2 起才有。0.7.1 對整個回應沒有上限，server 太慢時會顯示成 `unreachable`；server 送得很慢、送來很多資料，或在 `https://` 連線要求很花時間的加密計算時，按鍵可能沒有反應；server 要它改連無效的網址時，還可能當掉。

| Health 顯示 | 代表什麼 |
| --- | --- |
| `— down (server unreachable)` | TUI 連不上 server、連線中斷了，或送來的不是正常的 HTTP。請檢查 URL，確認 `cantus serve` 有在執行；如果你有用 proxy，也請檢查系統的 proxy 設定，以及 `HTTP_PROXY`、`HTTPS_PROXY`、`ALL_PROXY` 這幾個環境變數。網址是 `http://` 開頭時，如果 proxy 不能用，不要把它修好，也不要換一個能用的，因為能用的 proxy 可能收到你的 token；請改照下面 token 警告裡的「送到 proxy」設定 `NO_PROXY`。從 0.7.3 起，TUI 連 `127.0.0.1`、`localhost` 與 `[::1]` 時不會用 proxy；0.7.2 以前（含）的版本則可能會用。網址是 `https://` 開頭時，如果你設了 `SSL_CERT_DIR`，也請檢查它。網址或 proxy 是 `https://` 開頭時，對方讓加密計算一直忙碌，也會造成這個結果；不要因此改用 `http://`。網址只有一條斜線時，例如 `http:/127.0.0.1:8765`，裡面就沒有主機，所以沒有 server 會收到請求：請寫成 `http://127.0.0.1:8765` |
| `/introspection timed out` | TUI 已經連上，但完整的回應沒有及時送到。每個請求總共有 5 秒，包含連線的時間。可能是 server 正忙、回應非常大，或中間的網路、proxy、tunnel 太慢。下一次刷新時 TUI 會再問一次；如果一直出現這一行，請查看 server 自己的 log；server 就在自己電腦上時，也可以不經過 tunnel 直接連線試試。用 0.7.2 以前（含）的版本又有 proxy 的話，請先照下面的「送到 proxy」設定 `NO_PROXY`；從 0.7.3 起，連 `127.0.0.1`、`localhost` 與 `[::1]` 時不需要 |
| `/introspection answered HTTP 401: Authentication required` | server 回了錯誤，後面接的是它自己給的原因。看到 `401`，請檢查 `--auth-mode` 和 token；看到 `400` 或 `403`，原因會寫出是哪一項檢查擋下請求 |
| `/introspection sent a response that is too large` | 回應超過 1 MiB（1,048,576 個位元組），這是 TUI 對每個回應願意收的上限，所以無法顯示這個 server。會這麼大，通常是 tool 非常多，或說明非常長；請少註冊一些，或縮短說明。[下一節](#when-a-server-sends-a-lot)說明如何把完整的回應存成檔案 |
| `/introspection sent a compressed response` | 你和 server 中間的某個東西（例如 proxy 或 tunnel）壓縮了回應。壓縮過的回應就算很小，解開後也可能膨脹成好幾百 MB，所以 TUI 不收。請關掉它的壓縮功能；server 就在自己電腦上時，也可以不經過它直接連線。用 0.7.2 以前（含）的版本又有 proxy 的話，請先照下面的「送到 proxy」設定 `NO_PROXY`；從 0.7.3 起，連 `127.0.0.1`、`localhost` 與 `[::1]` 時不需要 |
| `/introspection answered HTTP 302` | server 要你改連另一個網址，但 TUI 不會自動跟過去。`301`、`303`、`307`、`308` 也是同樣的意思。常見的原因是網址該用 `https://`，卻寫成 `http://`；這時如果你有用 token，它已經在沒有加密的情況下送出去了，請換一個新的。從 0.7.3 起，只有加了 `--allow-token-over-http`，token 才會經由 `http://` 送到別台電腦 |
| `— /health unreachable` | 連線失敗或中斷，或送來的不是正常的 HTTP，所以沒有拿到這個端點的完整回應 |
| `/introspection sent an invalid response` | 回來的內容不是 TUI 看得懂的 JSON，URL 可能指到 `cantus serve` 以外的服務 |

講到 `/health` 的那一行，開頭是 `—` 而不是 `up`。如果 server 不肯給某個 run 的步驟，Inspector 會顯示狀態碼和原因，例如 `HTTP 401: Authentication required`。如果步驟沒有及時送到，就會顯示 `timed out`；太大或被壓縮時，則顯示 `response too large` 或 `compressed response`。被壓縮時，處理方式和上表相同。`(no recorded steps for this run)` 通常就是字面上的意思，但 TUI 去要步驟時連不上、連線中斷，或送來的不是正常的 HTTP，也會顯示這句話，即使 Health 看起來正常。看到這句話，但你覺得應該有步驟時，請按 `r`。

run 已經結束，而步驟太大或沒有及時送到時，TUI 不會再自動重新要，因為每要一次，都可能讓 server 忙到其他人也得等。這時 Inspector 會顯示下面其中一行：

- `timed out; not asked again. Press Enter to try again.`：步驟沒有及時送到。可能是有 Tool 讓 server 忙不過來，請等它做完，再按 `Enter` 要一次。在 Inspector 裡就能按，也可以回到 Sessions 清單重新選那個 run。步驟非常大時也會顯示這一行：如果 server 不忙了還是逾時，就不要再按，因為每按一次，其他人都得等。
- `response too large; cannot be shown, and is not asked for again.`：步驟太大，無法顯示。已結束的 run，步驟不會變小；按 `Enter` 仍會再要一次，但只會讓 server 再準備一次整份回應。

如果 TUI 是在 run 結束之後才去要步驟，而且步驟已經顯示在畫面上，之後的請求逾時，步驟也會留著。這時 TUI 不會再自動重新要，畫面也不會說明；在 Inspector 按 `Enter` 就會再要一次。

還在執行的 run，只要刷新時拿到新的清單，TUI 就會繼續要它的步驟；逾時的話，`timed out` 會取代原本的內容。

步驟非常大的 run 仍可能讓 server 變慢，影響其他人：每個 `cantus tui` 第一次要它的步驟時、run 在那之後才結束而再要一次時，以及你每次重新要的時候。如果中間的 proxy 壓縮、切斷或拒絕這種回應，TUI 每次刷新都會再要。以上從 0.7.2 起才有。

server 送來的所有內容，TUI 一律當成純文字顯示：

- `?` 代表值的種類不對，例如該是名稱的地方送來一份清單。缺少的值則依欄位顯示成 `?`、`—`、`0` 或空白。
- 控制字元和格式字元會影響終端機，或藏起、打亂文字，所以會顯示成代碼：`\x1b` 是 escape 字元，`\x0a` 是換行，`\u202e` 會讓後面的文字反向排列。

## server 送來很多資料時 {#when-a-server-sends-a-lot}

為了讓按鍵一直有反應，每個 pane 能畫的內容有上限。有東西沒顯示時，上框線的標題會說明。這些上限和標題從 0.7.2 起才有：

| 標題結尾（舉例） | 代表什麼 |
| --- | --- |
| `· 1 hidden` | 有幾列、幾行或幾條受保護的路徑沒顯示，數字就是數量。每個 pane 顯示前 1000 列或前 1000 行，如果加起來超過 50,000 個字元，就會更少；Permissions 的路徑只看 50,000 個字元這個上限。Dataflow 和 Inspector 的最後一行會再寫一次數量：`… 1 more not shown` |
| `· long text cut` | 沒有整列或整行被省略，但有太長的值被截短 |

值被截斷的地方會有 `…`，標題寫的是數量時也一樣。如果一個 tool 的引數太多，或 Permissions 的路徑太多，清單會以 `, …` 結尾，後面的名稱不會顯示。

一個值最多顯示 500 個字元。如果太長會把其他行擠出畫面，或會在很多行重複出現，每個值的上限就更短：Dataflow 的箭頭和 Inspector 的第一行是 80 個字元，Health 是 24 個。server 拒絕請求時給的原因不一樣：只顯示前 120 個字元，而且沒有標記。`\x1b` 這類代碼以你看到的四個字元計算。這些上限只是讓 TUI 保持能用，不代表 server 誠實：順序由 server 決定，所以哪些內容不顯示也由它決定。Health 的 run 數量，以及使用中 tool 的標示，仍然以整份清單計算。

TUI 沒辦法顯示被省略的部分，但可以直接向 server 要。下面的指令會把完整的回應存成檔案。請把 `/introspection` 前面的部分換成你的 server 的網址；server 在自己電腦上，而且[有在 `127.0.0.1` 監聽](#another-computer-over-http)時，請寫 `127.0.0.1`，不要寫 `localhost`，因為 `curl` 可能先試 `[::1]`，而別的程式可以在那裡監聽。存好後用編輯器打開，不要在終端機裡印出來，因為回應裡可能有會影響終端機的字元。如果 server 有開認證，請依它的模式加上 header 和 token（見下一節的表格）：`bearer` 用 `-H "Authorization: Bearer $CANTUS_SERVE_BEARER_TOKEN"`，`api-key` 用 `-H "X-API-Key: $CANTUS_SERVE_API_KEY"`（bash 或 zsh 的寫法；PowerShell 的變數要寫成 `$env:CANTUS_SERVE_BEARER_TOKEN`）。server 在別台電腦上時，請用 `https://` 的網址：`curl` 也會把 token 經由 `http://` 送出去，傳送途中的每個人都能讀到，而且它不會阻止你。不管 cantus 是哪一版，`curl` 都會使用環境變數指定的 proxy，連自己電腦上的 server 也一樣；網址是 `http://` 開頭時，那個 proxy 可能收到 token。所以請先在同一個終端機執行 `export NO_PROXY=localhost,127.0.0.1 no_proxy=localhost,127.0.0.1`（bash 或 zsh）；PowerShell 執行 `$env:NO_PROXY = "localhost,127.0.0.1"`，cmd 執行 `set NO_PROXY=localhost,127.0.0.1`（這兩種沒有在 Windows 上實測）。連別台電腦的 server 時，`NO_PROXY` 與 `no_proxy` 都要再加上它的主機；連 `[::1]` 時要加 `::1`，不加方括號。在共用的電腦上，指令執行期間別人看得到這個 token；請改把整個 header（寫 token 本身，不是變數名稱）放進只有你能讀的檔案，用 `-H @file` 傳入（PowerShell 請用 `curl.exe` 與 `-H "@file"`，沒有實測）。如果檔案裡只有 `detail`，代表 server 拒絕了請求。某個 run 的步驟在 `/introspection/workflows/<run id>`，完整的 run id 可以在 `/introspection` 裡找到。`cantus serve` 的 run id 是 32 個字元，只有 `0` 到 `9` 與 `a` 到 `f`；如果 id 裡有別的字元，不要把它放進指令。Health 顯示的版本則來自 `/health`。

```text
curl -o introspection.json http://127.0.0.1:8765/introspection
```

要在這裡讀很長的清單，請先按 `p`：每次刷新都會重建清單，畫面可能會跳回最上面。

## 三種認證模式

`--auth-mode` 必須跟 server 端的 `auth_mode` 對得起來。token 永遠是從**環境變數**讀進來的，不會經由命令列旗標傳入：

| `--auth-mode` | Header | Token 環境變數 |
| --- | --- | --- |
| `none`（預設） | （無） | — |
| `bearer` | `Authorization: Bearer <token>` | `CANTUS_SERVE_BEARER_TOKEN` |
| `api-key` | `X-API-Key: <token>` | `CANTUS_SERVE_API_KEY` |

在 Python 裡，從 0.7.3 起，`IntrospectionClient` 只在建立時讀一次這個變數：請先設好變數，要換 token 就重新建立 client。`CantusTUI(url=...)` 與 `run_tui()` 則在畫面啟動時讀取，所以程式如果先建立兩個 `CantusTUI` 物件、之後才執行，每一個用的都是執行當時設定的 token，而不是建立時的。這樣一台 server 可能收到另一台的 token：請一個程式只開一個儀表板，或讓每一個各用自己的 client。0.7.2 的 client 每次請求都會讀取，因此第二台 server 的 token 可能送給第一台。

舉個例子，連到一台以 bearer 模式保護的 server：

```bash
export CANTUS_SERVE_BEARER_TOKEN="<your-token>"
cantus tui --url https://<slug>.trycloudflare.com --auth-mode bearer
```

> ⚠️ **token 就是憑證。** 請把 `CANTUS_SERVE_BEARER_TOKEN` 與 `CANTUS_SERVE_API_KEY` 當成密碼一樣看待：別讓它們出現在原始碼、log、截圖或版本控制裡，一旦外洩就要立刻輪替。`cantus tui` 自己不會把 token 寫進任何分頁；從 0.7.2 起，也不會寫進當掉時的錯誤報告，`bearer` 與 `api-key` 都一樣（[server 仍可能把它送回來](#when-a-server-sends-your-token-back)）。但 token 仍可能外洩：
>
> - **顯示在畫面上。** server 可能把 token 送回來，例如放在 `401` 的原因裡。從 0.7.3 起，TUI 會改成顯示 `***`，但[有些例外](#when-a-server-sends-your-token-back)。0.7.2 以前（含）的版本會照一般文字顯示，所以除非信任那台 server，不要在課堂上投影 TUI。在 0.7.1，當掉之後的錯誤畫面也可能印出它，proxy 網址或 `--url` 裡的密碼也一樣：這一版只要當掉過，就當作它們已經外洩。這一版已知的原因包括 `--url` 的 IP 位址或 port 無效、token 含有非 ASCII 字元、不能用的 proxy 變數或 `SSL_CERT_FILE`，以及 server 回應無效的轉址。啟動 0.7.1 之前，請先檢查 `--url` 與 token，取消 TUI 不能用的 proxy 變數，例如指向 SOCKS proxy 的（大小寫兩種名稱都要取消），並改正或取消有問題的 `SSL_CERT_FILE`。不管哪一版，網址是 `http://` 開頭時，都不要換成可以正常連線的 proxy，因為它可能收到 token；請照下一項設定 `NO_PROXY`（從 0.7.3 起，只有連別台電腦的 server 時才需要；0.7.2 以前（含）的版本，連哪台 server 都需要）。
> - **送到 proxy。** 用 `http://` 開頭的網址連別台電腦的 server 時，環境變數或系統設定指定的 proxy 可能收到 token。從 0.7.3 起，只有加了 `--allow-token-over-http`，token 才會經由 `http://` 送到別台電腦。同樣從 0.7.3 起，server 在自己電腦上時（`127.0.0.1`、`localhost`、`[::1]`），不管 proxy 怎麼設定，TUI 都會直接連線，你不必做任何設定。你的電腦在網路上的位址、電腦名稱與 `0.0.0.0` 都算別台電腦；server [有在 `127.0.0.1` 監聽](#another-computer-over-http)的話，請改寫 `127.0.0.1`。在 0.7.2 以前（含）的版本，連自己電腦上的 server 時，proxy 也可能收到 token，請先在同一個終端機執行 `export NO_PROXY=localhost,127.0.0.1 no_proxy=localhost,127.0.0.1`（bash 或 zsh）；PowerShell 執行 `$env:NO_PROXY = "localhost,127.0.0.1"`，cmd 執行 `set NO_PROXY=localhost,127.0.0.1`（這兩種沒有在 Windows 上實測）。這會取代原本的值，但只影響這個終端機；不要把原本的值接在後面，因為像 `fe80::/10` 或 `[::1]` 這樣的項目會讓 TUI [無法啟動](#when-cantus-tui-does-not-start)；0.7.1 則會當掉。連別台電腦的 server 時，`NO_PROXY` 要再加上 `--url` 裡寫的主機，在 macOS 與 Linux 上 `no_proxy` 也要加；IPv6 位址不加方括號，所以在 0.7.2 以前（含）的版本用 `http://[::1]:8765` 時，要加 `::1`。網址是 `https://` 開頭時，只轉送連線的 proxy 看不到 token；但有些學校或公司會要你信任 proxy 的憑證，這種 proxy 就可能看得到。如果你是故意用 proxy 連自己的電腦，例如 `ssh -D`，從 0.7.3 起 TUI 不會經過它：請改用 `ssh -L` 轉送 server 的 port，寫法是 `ssh -o ExitOnForwardFailure=yes -L 127.0.0.1:8765:127.0.0.1:8765 you@machine`。少了這個選項，或少了最前面的 `127.0.0.1`，別的程式已經佔用 `127.0.0.1` 的同一個 port 時，`ssh` 仍會繼續，那個程式就會收到 token。proxy 的網址請寫 `127.0.0.1`，不要寫 `localhost`，因為電腦上別的程式可能取代那個 proxy。如果你在 0.7.2 以前（含）的版本用過 proxy、`localhost`，或用 `http://` 連過別台電腦，token 可能已經被別人收到，請換一個新的。
>   - **用 `ssh -L` 時：** 只用來連沒有別人在用的電腦，server 也要開著 `--auth-mode bearer` 或 `api-key`，因為經過 `ssh` 的請求在那裡看起來像本機請求。那台電腦如果有別人在用，對方的程式可能先佔用那裡的 port，收到 token。`ssh` 也可能自己斷線，例如網路中斷時；這時，在你的電腦上佔用那個 port 的程式會收到 token。所以關掉 `ssh` 之前，請先結束 TUI；Health 顯示 `down` 時，也要馬上結束。要再連線時，先重新啟動 `ssh`，再啟動 TUI。TUI 會自動刷新，所以 token 可能已經送出去了：不確定的話，請換一個新的。
> - **留在 shell 的歷史紀錄裡。** 多數 shell 會記下你輸入的指令，包括 `export` 裡的 token，共用同一個帳號的下一個人就看得到。在 bash 或 zsh，請執行 `read -rs CANTUS_SERVE_BEARER_TOKEN`，貼上 token 再按 `Enter`（畫面不會顯示），然後執行 `export CANTUS_SERVE_BEARER_TOKEN`；用 `api-key` 時，變數名稱是 `CANTUS_SERVE_API_KEY`。
> - **送到別的程式。** server 在自己電腦上時，如果 server [有在 `127.0.0.1` 監聽](#another-computer-over-http)，請寫 `http://127.0.0.1:8765`，不要寫 `localhost`。
>   - 在 0.7.2 以前（含）的版本，`localhost` 可能連到 `[::1]`：在那裡的同一個 port 上監聽的程式，隨時可能收到 token。
>   - 從 0.7.3 起，`localhost` 代表先連 `127.0.0.1`，只有它拒絕每一次連線時才連 `[::1]`。所以只要 TUI 對 `127.0.0.1` 的嘗試都被拒絕，`[::1]` 上的程式仍會收到 token，例如 server 還沒啟動就先開 TUI，或在 Windows 上，server 從一開始就忙到不接受連線的時候，而這也可能是有人故意造成的。對 `127.0.0.1` 的嘗試只要有一次以別的方式結束，就算只是逾時，TUI 之後就不會再連 `[::1]`。每次重新啟動 TUI 都會重新算起，在 Python 裡則是每個新的 client。有一個少見的例外：請求在連上的瞬間被取消時不算。
>   - server 如果只在 `[::1]` 監聽，請寫 `http://[::1]:8765`；用 0.7.2 以前（含）的版本又有 proxy 的話，要先在 `NO_PROXY` 與 `no_proxy` 加上 `::1`，也就是設成 `localhost,127.0.0.1,::1`。從 0.7.3 起，寫 `localhost` 時，如果有別的程式在 `127.0.0.1` 監聽，收到 token 的會是它；server 如果在 TUI 執行中才改到 `[::1]`，也要重新啟動 TUI。
>   - 在 Windows 上，連線被拒絕要等 2 秒；從 0.7.3 起，寫 `localhost` 可能要等兩次：server 沒開時，刷新一次約 8 秒，網址寫 `127.0.0.1` 時則約 4 秒。同樣從 0.7.3 起，server 只在 `[::1]` 監聽時，寫 `localhost` 每個請求多花 2 秒，而且在 Python 裡，`timeout` 小於 2 秒就到不了那裡；網址直接寫 `[::1]` 就不會這樣。
>   - 不管哪一版，server 停止之後，只要 TUI 還開著，佔用那個 port 的程式就會收到 token：請先結束 TUI，再停止 server 或關掉 tunnel，重新啟動 server 時換一個 token。
> - **送到同一個名稱的別的位址。** `http://` 網址裡寫的是主機名稱時，名稱指向哪裡，token 就送到哪裡。從 0.7.3 起，只有加了 `--allow-token-over-http`，token 才會經由 `http://` 送到別台電腦。`localhost` 以外的名稱，TUI 每次請求都會重新查詢，所以執行中名稱如果改指向別處，那裡的電腦就會收到 token。server 在自己電腦上，而且[有在 `127.0.0.1` 監聽](#another-computer-over-http)時，請寫 `127.0.0.1`；在別台電腦上時，請用 `https://`（`cantus serve` 本身沒有，要由 tunnel 或反向代理提供；後面的 server 仍然要開 `--auth-mode bearer` 或 `api-key`），或直接寫 IP 位址，不寫名稱；但這樣 token 仍然沒有加密，只適合可信任的網路。同一個 IP 位址之後也可能換成別台電腦在用：server 停止或離開網路之前，請先結束 TUI。
> - **送到名稱和你的帳號相同的電腦。** 原因是 `http://` 網址的帳號密碼寫錯，不必當掉就會發生：密碼剛好是能當 port 的數字，而後面少了 `@` 和主機，或密碼裡有沒編碼的 `/`、`?`、`#` 時，帳號可能被當成主機名稱，TUI 就會把 token 送到那裡。`http://` proxy 網址的帳號密碼這樣寫錯，也可能這樣。從 0.7.3 起，只有加了 `--allow-token-over-http`，token 才會經由 `http://` 送到別台電腦。啟動 TUI 之前請先檢查網址；如果寫錯過，請換掉 token 和那個密碼。
> - **送到不該送的 server。** `cantus tui` 讀的環境變數和 `cantus serve` 是同一個，所以在存有你的 server token 的 shell 裡，用了 `--auth-mode bearer` 或 `api-key` 就會把那個 token 送到 `--url` 指定的任何位址。從 0.7.3 起，只有加了 `--allow-token-over-http`，token 才會經由 `http://` 送到別台電腦；`https://` 的網址則不管是哪台電腦都會送。已經送錯的話，請換掉你的 token。要連別人的 server 時，請另開一個終端機，在那裡設定那台 server 的 token。在那裡啟動 TUI 之前，請在同一個終端機照上面「顯示在畫面上」與「送到 proxy」兩項再做一次，並把那台 server 當成別台電腦的 server 處理。
>
> [變更紀錄](./changelog.md)列出 `cantus tui` 在 0.7.3 與 0.7.2 仍存在的已知問題；0.7.1 的已知問題寫得更詳細。0.7.3 改了什麼，請看[變更紀錄](./changelog.md)裡 0.7.3 的「Breaking Changes」與「安全性」；還留下哪些風險，請看同一版的「已知行為」。兩者也都寫在英文的 [0.7.3 升級指南](https://github.com/schola-cantorum/cantus/blob/v0.7.3/docs/migrations/MIGRATION_v0.7.2_to_v0.7.3.md)。

### server 把你的 token 送回來時 {#when-a-server-sends-your-token-back}

從 0.7.3 起，server 把 TUI 送給它的 token 送回來時，TUI 會在每個分頁、server 拒絕請求的原因和錯誤報告裡改成顯示 `***`；在 Python 裡，`FetchResult.error` 裡的 token 也會變成 `***`。只有至少 8 個字元，而且完整、照原樣送回來的 token 才會遮住。0.7.2 以前（含）的版本什麼都不遮。

- **不會遮住：太短的 token，或換了樣子送回來的 token。** 少於 8 個字元的 token 一定會顯示出來；被 server 拆開、截短、改了大小寫、另外編碼過的也會。在函式庫的訊息（例如說明 server 的回應壞掉了）和錯誤報告裡，TUI 也認得 Python 加上引號的寫法，以及 Python 寫進網址的寫法。但函式庫可能先截短文字才放進訊息，這時錯誤報告裡可能留下 token 的一部分，例如你自己的元件把 server 的文字當成 markup 解析時。所以分享錯誤報告之前，請先看過。server 送回 `--url` 裡的帳號與密碼時，也不會遮住。
- **在 Python 裡不會遮住。** `FetchResult.data` 就是 server 送來的內容。你自己的元件、自己寫的 client，以及自己建立 `FetchResult` 的 `IntrospectionClient` 子類別，都會照你給的內容顯示。`panic()`、`exit(message=...)`，以及 Python 自己印出的報告（例如你自己的 client 在程式結束時出錯）和用 `TEXTUAL_LOG` 打開的 log 也一樣。錯誤報告裡的型別名稱、檔名和你的程式碼，也都照原樣印出。
- **遮住也會洩漏有沒有猜對。** server 可以送來任何一個詞，看著畫面的人就知道它有沒有變成 `***`。所以請用隨機產生的長 token，不要用現成的單字或一串純數字，而且只用英文字母、數字、`-` 和 `_`：裡面有其他符號時，例如 `\`、`+` 或引號，有時會認不出來。這個指令會產生一個並印出來，所以不要在別人看得到你的螢幕時執行：

```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

如果你的 token 曾經出現在別人看得到的畫面上，或在你分享過的報告裡，請換一個新的。

### 用 http 連別台電腦 {#another-computer-over-http}

從 0.7.3 起，`cantus tui` 不會把 token 經由 `http://` 送到別台電腦，因為傳送途中的每個人都能讀到它。這時它會用一行說明原因，然後結束。server 能用 `https://` 的話，請用 `https://`。0.7.2 以前（含）的版本會直接送出 token，不會提醒。

如果 server 是你開給全班用的，而且你接受別人可能讀到 token，請用 `--host 0.0.0.0` 和 `--auth-mode bearer` 啟動 server，並在 TUI 加上這個旗標（從 0.7.3 起才有）。請把 `192.168.1.20` 換成 server 那台電腦的位址，並先把 `CANTUS_SERVE_BEARER_TOKEN` 設成 server 的 token。你的電腦有用 proxy，而 server 在別台電腦上的話，也要先照上面的「送到 proxy」，把 server 的位址加進 `NO_PROXY`：

```bash
cantus tui --url http://192.168.1.20:8765 --auth-mode bearer --allow-token-over-http
```

- **別人拿到 token 能做什麼。** 讀到 token 的人也能執行 server 上的每一個 tool。如果你的電腦連那個位址時會經過 proxy，token 也會送給 proxy，而它可能在教室之外。
- **誰可以用這個旗標。** 自己管理網路和 server 的人，例如教室裡的老師。不要只是為了讓這行訊息消失就加上它，也不要寫進 alias 或腳本，免得忘了它還開著：畫面不會顯示這個旗標已經打開。請用一個別處都沒用到的 token，下課後就換掉。
- **下課的時候。** server 停止、那台電腦離開網路，或你自己的電腦換到別的網路之前，請先結束 TUI。同一個位址之後可能分配給別台電腦；如果那裡有程式用同一個 port，還開著的 TUI，或你用舊網址再啟動的 TUI，就會把 token 送給它。換到別的網路，例如回到家裡，同一個位址也可能是另一台電腦，所以更不要把這個旗標寫進 alias。
- **server 在自己電腦上。** 請寫 `http://127.0.0.1` 加上 port，不需要這個旗標；用 0.7.2 以前（含）的版本時，要先照上面的「送到 proxy」做。如果啟動 server 時只指定了網路上的一個位址，例如 `--host 192.168.1.20`，`127.0.0.1` 上可能是別的程式，token 就會送給它。server 啟動時會印出它的位址：是 `127.0.0.1` 或 `0.0.0.0`，就有在 `127.0.0.1` 監聽。是 `[::1]` 的話，網址請改寫 `http://[::1]` 加上 port。是其他位址的話，請重新啟動 server：只有自己的電腦要用，就用 `--host 127.0.0.1`；別台電腦也要連，就用 `--host 0.0.0.0`，不要用 `--host 127.0.0.1`。用 `--host 0.0.0.0` 時，它會在 `127.0.0.1` 和那台電腦的其他每一個 IPv4 位址上監聽，包括它連上的其他網路，所以認證要開著。在 macOS 上，即使這樣做，如果有程式自己佔用 `127.0.0.1` 的同一個 port，收到 token 的還是它（用同一個使用者的兩個程式實測；Linux 不允許這樣，Windows 沒有測過），所以在別人也會使用的 Mac 上，不要用 `--host 0.0.0.0` 搭配 token。如果別的程式可能已經在 `127.0.0.1` 收到你的 token，請在 server 和這裡都換成新的。
- **網址裡有帳號密碼。** 用 `--auth-mode api-key`、網址裡有帳號密碼，又加了這個旗標時，key 和密碼都會在沒有加密的情況下送出去。沒有 token 時，帳號密碼仍然會經由 `http://` 送出去，連別台電腦也一樣，不會出現訊息，也不需要這個旗標。proxy 也會收到；忘了寫 `@` 和主機時也一樣，例如 `http://user:12345`，只要密碼是能當 port 的數字。請不要把密碼寫在這裡。
- **在 Python 裡。** 從 0.7.3 起，`IntrospectionClient`、`CantusTUI` 與 `run_tui()` 都可以加上 `allow_token_over_http=True`。沒加的話，有 token 又用 `http://` 連別台電腦時，`IntrospectionClient` 會引發 `ValueError`，內容是同一段文字。不認得的 `auth_mode`（例如 `"Bearer"`）也會引發 `ValueError`；0.7.2 以前（含）的版本這時不會送出 token，也不會提醒。`run_tui()` 會印出那一行並以結束代碼 1 退出；自己建立 client 的 `CantusTUI` 則會印出錯誤報告，結束代碼也是 1。

## 與 serve 的關係

`cantus tui` 自己不會起任何 server，它純粹只是 `/introspection` 的 render 端。所以你得先在另一個 shell 把 `cantus serve` 跑起來（做法見 [`docs/quickstart-desktop.md`](./quickstart-desktop.md)），再把這個工具指過去連它。如果 server 是用 `auth_mode=none` 啟用 introspection 的，它會在啟動時印一則警告，提醒你 `/introspection` 目前不需要認證就能存取。就算只在 loopback，也請讓 server 用 `bearer` 或 `api-key` 啟動：沒開 auth 時，這台機器上的其他程式讀得到 `/introspection`，也能執行 tool；其他網站的網頁不能直接做到這兩件事，但仍可能[繞過檢查](./protocols/serve.md#introspection-endpoints)。對外曝光之前，更是一定要先開 auth。
