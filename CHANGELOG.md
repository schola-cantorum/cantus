# Changelog

All notable changes to `cantus` will be documented in this file. Format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project adheres
to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## 🐛 [0.7.3] - 2026-12-30

> **0.7.3 是含破壞性變更的 patch release。** `cantus tui` 不再把 token 經由 `http://` 送到別台電腦，除非你明確允許；server 送回來的 token 會顯示成 `***`，當掉時的錯誤報告也不再印出變數。使用 `cantus.tui` Python API、`cantus serve` 的結束代碼或 channel 的 `send()` 的程式，可能要改。要改什麼，請看 [`MIGRATION_v0.7.2_to_v0.7.3.md`](docs/migrations/MIGRATION_v0.7.2_to_v0.7.3.md)。
>
> **給老師：** 如果你用 `cantus tui` 看教室裡另一台電腦上的 server，網址是 `http://` 開頭，而且有設 token，升級後要在指令最後加上 `--allow-token-over-http`，不然它不會連線。只在你自己管理的網路這樣做；電腦有用 proxy 時，請先把 server 的位址加進 `NO_PROXY`。加了這個旗標之後，同一個網路上的人仍然可能看到 token，拿到的人也能執行 server 上的每一個 tool，所以能用 `https://` 就用 `https://`。另外，0.7.3 是支援 Python 3.10 和 3.11 的最後一版，新的專案請用 3.13。
>
> **如果你或學生用 `MarkdownMemory`：** 0.7.2 或更早的版本寫過的記憶檔，升級後也不要用編輯器儲存，或用程式改寫，否則可能多出沒有人說過的對話。以前這樣存過的話，升級不會去掉那些對話。要檢查或修改，請照 [Memory 頁](docs/site/zh-tw/protocols/memory.md)的做法，讓 cantus 寫一個新檔。
>
> **如果你自己的應用程式會提供檔案（`StaticFiles`、`FileResponse`），或讀取表單、接收上傳的檔案：** 請另外更新 `fastapi` 與 `starlette`，指令見下面的「安全性」。
>
> `~=0.7.0`、`>=0.7` 這類版本條件允許升級到這一版。想繼續使用 0.7.2，請指定完整版本號：`pip install "cantus-agent[tui]==0.7.2"`（uv 環境用 `uv pip install "cantus-agent[tui]==0.7.2"`）。但在 0.7.2，proxy 或電腦上別的程式可能收到 token，畫面上也可能出現 token，請先看 TUI 頁的 [token 警告](docs/site/zh-tw/tui.md#三種認證模式)。`cantus serve`、channel 與記憶檔也有安全性修正，見下面的「安全性」。
>
> 如果你在 0.7.2 或更早的版本用過 proxy、`localhost`，或用 `http://` 連過別台電腦，token 可能已經被別人收到，請換一個新的。

### 💥 Breaking Changes

- **命令列：有 token 時，`cantus tui` 不再經由 `http://` 連到別台電腦**，只印一行說明，結束代碼是 1。以前會直接送出 token。請改用 `https://`；如果網路和 server 都是你自己管理的，可以加上旗標：`cantus tui --url http://192.168.1.20:8765 --auth-mode bearer --allow-token-over-http`。你的電腦有用 proxy 時，請先把 server 的位址加進 `NO_PROXY`，否則 proxy 會收到 token，做法見 [TUI 頁](docs/site/zh-tw/tui.md#another-computer-over-http)。server 就在自己電腦上時，請寫 `http://127.0.0.1` 加上 port，不必加旗標。自己電腦的區網位址、電腦名稱與 `0.0.0.0` 都算別台電腦。沒有設定 token 時不受影響（[C1](docs/migrations/MIGRATION_v0.7.2_to_v0.7.3.md#a-token-goes-over-http-to-another-computer-only-with-a-flag-c1)）。([#153])
- **命令列：有 token 時，網址一定要以 `http://` 或 `https://` 開頭**。`192.168.1.20:8765`、`localhost:8765` 與 `ws://` 會在啟動時被拒絕，加了旗標也一樣（[C2](docs/migrations/MIGRATION_v0.7.2_to_v0.7.3.md#with-a-token-the-address-has-to-begin-with-http-or-https-c2)）。([#153])
- **命令列：網址裡的帳號密碼不能和 bearer token 一起用**。以前帳號密碼會取代 token，也沒有任何說明。請把帳號密碼拿掉，或在 server 和 `cantus tui` 都改用 `api-key`；但經由 `http://` 連到別台電腦時，key 和密碼都沒有加密（[C3](docs/migrations/MIGRATION_v0.7.2_to_v0.7.3.md#a-login-in-the-address-does-not-go-with-a-bearer-token-c3)）。([#153])
- **命令列：`--a` 不再是 `--auth-mode` 的縮寫**，會印出用法，結束代碼是 2。請寫完整的 `--auth-mode`（[C4](docs/migrations/MIGRATION_v0.7.2_to_v0.7.3.md#--a-is-no-longer-short-for---auth-mode-c4)）。([#153])
- **Python：`IntrospectionClient`、`CantusTUI` 與 `run_tui()` 多了 `allow_token_over_http=True`**，作用和旗標相同，只接受 `True` 或 `False`。需要允許卻沒有設定時，`IntrospectionClient` 丟出 `ValueError`，`run_tui()` 印出那一行並丟出 `SystemExit(1)`，自己建立 client 的 `CantusTUI` 會印出錯誤報告，結束代碼是 1（[N1](docs/migrations/MIGRATION_v0.7.2_to_v0.7.3.md#in-python-the-permission-is-allow_token_over_http-n1)）。([#153])
- **Python：`IntrospectionClient` 只在建立時讀一次 token**，之後改環境變數沒有作用。請先設定變數，再建立 client；要換 token，請建立新的 client。建立時還沒有設定變數，就不會送出 token。變數後來變成不能送出的值時，請求也不再丟出 `ValueError`（[N2](docs/migrations/MIGRATION_v0.7.2_to_v0.7.3.md#a-client-keeps-the-token-that-it-was-made-with-n2)）。([#148])
- **Python：不認得的 `auth_mode` 會丟出 `ValueError`**，例如 `"Bearer"` 或 `None`。以前不會送出 token，也沒有任何說明（[N3](docs/migrations/MIGRATION_v0.7.2_to_v0.7.3.md#an-unknown-auth_mode-raises-valueerror-n3)）。([#153])
- **Python：同一個 `CantusTUI` 物件當掉之後，不能再執行一次**，`run()` 會馬上結束，不會再畫出畫面。以前會畫出沒有資料的畫面。請建立新的物件（[A1](docs/migrations/MIGRATION_v0.7.2_to_v0.7.3.md#cantustui-reads-the-token-when-it-runs-and-does-not-run-again-after-a-crash-a1)）。([#148])
- **命令列：proxy 設定或憑證不能用時，`cantus serve` 只印一行說明，結束代碼是 1**，以前是一長串錯誤報告，結束代碼是 3。依賴 3 的腳本請修改。常見原因見 [serve 頁](docs/site/zh-tw/protocols/serve.md#proxy-or-certificates)（[S1](docs/migrations/MIGRATION_v0.7.2_to_v0.7.3.md#cantus-serve-ends-with-status-1-when-its-settings-cannot-be-used-s1)）。([#145])
- **Python：同樣的情況，自己用 uvicorn 執行應用程式時，丟出的是 `RuntimeError`**，錯誤報告以同一句話結尾；以前是 `httpx` 或系統的例外（[S2](docs/migrations/MIGRATION_v0.7.2_to_v0.7.3.md#your-own-uvicorn-gets-a-runtimeerror-s2)）。([#145])
- **Python：LINE 與 Discord 的 token 含有不能放進 HTTP 標頭的字元時，`send()` 丟出 `ValueError`**，並說出是哪個設定。常見的是結尾看不見的換行或空白。以前多半是 `httpx.LocalProtocolError`，所以只攔截 `httpx.HTTPError` 的程式，現在也要攔截 `ValueError`。tab 與其他控制字元也會被拒絕（[S3](docs/migrations/MIGRATION_v0.7.2_to_v0.7.3.md#send-raises-valueerror-for-a-token-that-no-header-can-hold-s3)）。([#145])

### 🔄 變更 (Changed)

- **自己電腦上的 server，`cantus tui` 一律直接連線，不經過 proxy**，不必再設定 `NO_PROXY`，proxy 設定寫錯也不會擋住它。故意讓 `127.0.0.1` 經過 proxy 的做法（例如 `ssh -D`）不再有效，請改用 `ssh -o ExitOnForwardFailure=yes -L 127.0.0.1:8765:127.0.0.1:8765 you@machine`；少了這個選項或最前面的 `127.0.0.1`，別的程式已經佔用 `127.0.0.1` 的同一個 port 時，token 會送給那個程式（[C5](docs/migrations/MIGRATION_v0.7.2_to_v0.7.3.md#a-server-on-your-own-computer-is-asked-directly-c5)）。([#152])
- **`localhost` 現在是 `127.0.0.1`，被拒絕時才改連 `[::1]`**。server 只開在 `[::1]`，而 `127.0.0.1` 上有別的程式時，請寫 `http://[::1]:8765`；server 換到 `[::1]` 之後，請重新啟動 `cantus tui`。在 Windows 上，每次被拒絕要等 2 秒：沒有 server 時，用 `localhost` 刷新一次約 8 秒（以前約 4.5 秒），改寫 `127.0.0.1` 約 4 秒（[C6](docs/migrations/MIGRATION_v0.7.2_to_v0.7.3.md#localhost-means-127001-first-c6)）。([#152])
- **當掉時的錯誤報告換了樣子**：沒有顏色，太長的訊息會截短並以 `…` 標示，看不見的字元會寫成 `\x1b` 這類代碼；CSS 寫錯時，每個錯誤用三行說明，最多列十個。做不出安全的報告時，只印一行 `cantus tui: error: the app crashed, and the report was left out because it could show the token`（[C8](docs/migrations/MIGRATION_v0.7.2_to_v0.7.3.md#a-crash-report-says-less-and-in-another-form-c8)）。`CantusTUI` 的子類別請改用 `self.panic()` 與 `self.exit(message=…)`；某個分頁出錯時，寫到 Textual log 的那一行只有錯誤的類型（[A2](docs/migrations/MIGRATION_v0.7.2_to_v0.7.3.md#what-a-subclass-prints-when-it-ends-a2)）。([#148], [#155])
- **模型的回答因為到達輸出上限而被截斷時，`ChatModelAsHandle` 會發出 `UserWarning`**，說明回答可能不完整或是空的。以前 `Agent` 只會說 JSON 解析失敗，看不出原因。適用所有會回報截斷的供應商（`mlx` 不會回報）；回傳的文字不變。同一個警告，Python 通常只顯示一次（[M1](docs/migrations/MIGRATION_v0.7.2_to_v0.7.3.md#gemini-and-anthropic-answer-with-other-values-m1)）。([#146])
- **Discord 連線錯誤的 log 只寫類型與代碼**，例如 `Discord Gateway unexpected error: ConnectionRefusedError (errno 61)`；憑證沒有通過驗證時，也會寫出原因。不再寫出套件原本的訊息。proxy 設定不能用時，改印一行說明。([#145])
- Google Chat 遇到 gRPC 不能使用的 proxy 設定時，會警告一次，並且不經過 proxy 連線。多數情況下以前也是這樣連線；有兩種情況不同：網址是 `http://` 開頭，但主機或 port 的寫法不正確時，以前多半會一直連線失敗，密碼裡的 `/`、`?`、`#` 沒有寫成 `%2F`、`%3F`、`%23` 時多半也是；以前有些能用、現在一律略過的寫法，是主機與 port 後面還接著 `?`、`#`，路徑裡有 `@`，主機裡有 `%`（例如 `127%2E0.0.1`），或 port 前面補零而超過五位數。需要經過 proxy 時，請把網址改成最簡單的寫法（[S4](docs/migrations/MIGRATION_v0.7.2_to_v0.7.3.md#google-chat-passes-over-a-proxy-address-that-grpc-cannot-use-s4)）。([#145])
- Google Chat 連不到 Google 而取不到 access token 時，丟出的 `TransportError` 只說出原因的類型，不再附上原本的例外；某些 proxy 帳密，或不能用來簽章的金鑰，以前會變成 `ValueError`（[S4](docs/migrations/MIGRATION_v0.7.2_to_v0.7.3.md#google-chat-passes-over-a-proxy-address-that-grpc-cannot-use-s4)）。([#145])
- **LINE、Telegram 與 Discord 頁改成照著做就會回話的 bot。** 以前的步驟在另一個終端機執行 `worker.py`，那個程式收不到訊息，所以 bot 不會回話。現在只要執行一個檔案 `bot.py`。這是過渡的寫法，只對本機的假平台試過。把自己的 agent 接上 bot 時，請讓每個人各有一份記憶，不然一個人傳的話會出現在下一個人的 prompt 裡；做法見各頁的「下一步」。Google Chat 頁寫明目前只能收訊息，還不能回覆。([#135])
- **安裝頁改為建議 Python 3.13，指令也寫明版本：`uv venv --python 3.13`。** 沒有寫版本時，`uv` 可能選到更新的 Python，例如 3.15，而 `runtime` extra 在那裡裝不起來。3.10 以上仍然可以用，但有例外：`runtime` 在 3.15 上裝不起來，在 3.14 上用 `pip` 也不行，用 `uv` 可以（在 macOS 上試過）；`openhands` 只能用 3.12。用 3.10 到 3.12 跑起來的專案目前不必重做，但有些相依套件的安全修正不再支援 3.10，而且 0.7.3 是支援 3.10 與 3.11 的最後一版（[I2](docs/migrations/MIGRATION_v0.7.2_to_v0.7.3.md#073-is-the-last-version-for-python-310-and-311-i2)）。([#137])
- **`google` extra（也包含在 `providers` 與 `all` 裡）要求 `google-genai>=0.7`。** 更舊的版本都已被上游撤回。先裝過舊版的環境，升級時會一併更新（[I1](docs/migrations/MIGRATION_v0.7.2_to_v0.7.3.md#some-packages-have-to-be-newer-i1)）。([#150])
- **`dev` extra 要求 `pytest-cov>=7.0` 與 `pyyaml>=6.0.2`。** `all` 包含 `dev`，所以安裝 `cantus-agent[all]` 時也一樣（[I1](docs/migrations/MIGRATION_v0.7.2_to_v0.7.3.md#some-packages-have-to-be-newer-i1)）。([#150])
- **PyPI 上宣告支援的版本加上 Python 3.13。** 完整測試（Linux）、三個系統的安裝測試與相依套件稽核都已在 3.13 通過。3.14 與 3.15 也開始在 CI 上測試，但還沒有宣告支援。([#137])

### 🐛 修復 (Fixed)

- **`openai` extra 要求 `openai>=1.55.3`，`groq` extra 要求 `groq>=0.13`**（`nvidia`、Ollama 與 oMLX 的模型也用 `openai` 套件）。更舊的版本遇到 0.28 以上的 `httpx`，第一次呼叫模型就以 `TypeError` 失敗。先裝過舊版的環境，升級時會一併更新（[I1](docs/migrations/MIGRATION_v0.7.2_to_v0.7.3.md#some-packages-have-to-be-newer-i1)）。([#150])
- **最低的 `pydantic` 改為 2.0.3。** 裝了 `google` extra（也包含在 `providers` 裡）、沒有裝 `serve`，環境裡又留著 2.0 到 2.0.2 的 `pydantic` 時，Gemini 模型用不了，因為 `google-genai` 匯入就失敗。不論用哪個 extra，升級 cantus 時都會更新到 2.0.3 以上（[I1](docs/migrations/MIGRATION_v0.7.2_to_v0.7.3.md#some-packages-have-to-be-newer-i1)）。([#150])
- **`serve` extra 要求 `websockets>=14.1` 與 `uvicorn>=0.30.3`。** 環境裡如果留著更舊的版本，按下 Ctrl-C 之後，Discord bot 要 20 秒以上才會結束（`websockets` 14.0 以前），`cantus serve` 的結束代碼會是 signal 的代碼而不是 0（`uvicorn` 0.30.2 以前）。新安裝的環境本來就會裝到更新的版本；先裝過舊版的環境，升級 `cantus-agent[serve]` 時會一併更新。如果專案裡有其他套件要求低於 14.1 的 `websockets`，就不能和這一版裝在同一個環境；沒有寫明 cantus 的版本時，安裝工具可能改裝舊版的 cantus，裝完請用 `uv pip list` 或 `pip list` 確認（[I1](docs/migrations/MIGRATION_v0.7.2_to_v0.7.3.md#some-packages-have-to-be-newer-i1)）。([#150])
- **離開 `cantus tui` 時，如果 TLS 計算還沒做完，指令不再做 Python 的收尾**，不論是按 `q`、程式當掉還是收到 SIGINT。以前極少數情況下會在最後以 SIGSEGV 當掉（在 Linux 上看過兩次，Python 3.12 與 3.13 各一次；0.7.2 也有這個風險），原因沒有找到。現在指令最多再等 0.1 秒讓計算做完，還沒做完就直接結束。不過，如果這時正在儲存畫面截圖，會先等它存完，最多等 5 秒；超過 5 秒，截圖檔可能不完整。畫面、已印出的文字與結束代碼都和以前一樣，但其他套件用 `atexit` 註冊的函式這時不會執行。通常是 `https` 的 server 或 proxy 要求很花時間的加密計算時，才會遇到這種情形。([#140])
- **`Agent` 用 Anthropic 模型時，不再每次都以 `TypeError` 失敗。** Anthropic 的 API 一定要有 `max_tokens`；現在呼叫端沒有給的時候，`chat()` 與 `stream()` 都會把上限設為 16,000。以前要由呼叫端自己給，但 `Agent` 沒有地方可以給。模型的思考也算在這個上限內，按實際輸出計費。自己給的 `max_tokens` 照舊原樣送出。([#146])
- **Gemini 模型可以搭配 `system`、`tools` 和 `temperature` 這類參數了。** 以前這些都放在 SDK 不接受的位置，還沒送出就是 `TypeError`。現在會放進 `config`；自己傳的 `config`（dict 或物件）會合併，同時指定時以這次呼叫寫的為準。在 `tools=` 放 Python 函式時，`chat()` 只回傳模型要呼叫哪一個，不會讓 SDK 自己執行；自己在 `config` 打開 `automatic_function_calling`，或只把函式放在 `config` 裡時例外（[M1](docs/migrations/MIGRATION_v0.7.2_to_v0.7.3.md#gemini-and-anthropic-answer-with-other-values-m1)）。([#146])
- **讀 Gemini 的回答時不再當掉**：思考用完輸出上限而沒有文字、回答含有程式碼這類內容，或 `stream()` 收到呼叫工具的片段時，以前會丟出 `TypeError` 或 `ValueError`。另外，回答是呼叫工具時，`stop_reason` 現在是 `tool_use`，以前是 `end_turn`；回答沒有寫結束原因時是 `end_turn`，以前是 `error`；模型的思考不再混進回答的文字。工具的結果改用 API 文件規定的角色 `user` 送回去，以前是 `function`（[M1](docs/migrations/MIGRATION_v0.7.2_to_v0.7.3.md#gemini-and-anthropic-answer-with-other-values-m1)）。([#146])
- **`AutoMemory` 的 `delete` 與 `str_replace`，給模型看的說明改成實情。** 以前 `delete` 的說明一開頭就說會把資料「標記為刪除」，其實它從來沒有刪除任何東西，只回傳查到幾筆，而且其中可能有不相關的資料；`str_replace` 的說明則沒有提到，原本那筆不會被改掉。新的說明把這些都寫清楚，並要求模型不要說資料已經刪除，或說舊內容已經不見。這兩個 tool 做的事、名稱、參數與回傳值都沒有改變，模型也仍可能說錯。如果你的 bot 曾經說已經刪除、或答應刪除某筆資料，請自己檢查 Memory 裡是否還有；`MarkdownMemory` 怎麼檢查、各種 Memory 怎麼移除，見 [adapters 頁](docs/site/zh-tw/protocols/adapters.md)的「授權與 Memory 變更」。`expose_as_anthropic_memory_tool` 產生的 dict 裡，這兩個 command 的說明也一起更正，寫明結果由執行 command 的程式決定。([#147])

### 🔒 安全性 (Security)

- **`cantus tui` 的 token 比較不會送錯地方**：自己電腦上的 server 不再經過 proxy；`localhost` 先連 `127.0.0.1`，所以在 `[::1]` 上監聽的程式比較不容易收到；沒有允許時，也不會經由 `http://` 送到別台電腦（[C1](docs/migrations/MIGRATION_v0.7.2_to_v0.7.3.md#a-token-goes-over-http-to-another-computer-only-with-a-flag-c1)、[C5](docs/migrations/MIGRATION_v0.7.2_to_v0.7.3.md#a-server-on-your-own-computer-is-asked-directly-c5)、[C6](docs/migrations/MIGRATION_v0.7.2_to_v0.7.3.md#localhost-means-127001-first-c6)）。0.7.2 把前兩項列為已知問題。仍有的風險見「已知行為」。([#152], [#153])
- **server 把 token 送回來時，畫面、server 拒絕請求的原因、錯誤報告與 `FetchResult.error` 都顯示 `***`**。token 要有 8 個字元以上，而且完整送回來；數字裡含有 token 時也會遮住。太短、被拆開、截短、改變大小寫或換過編碼的 token 不會遮住，`FetchResult.data`、你自己寫的 widget 與 client 也不會（[C7](docs/migrations/MIGRATION_v0.7.2_to_v0.7.3.md#the-screen-shows--in-place-of-your-token-c7)、[N4](docs/migrations/MIGRATION_v0.7.2_to_v0.7.3.md#fetchresulterror-is-masked-and-has-new-texts-n4)）。([#155])
- **當掉時的錯誤報告不再印出變數**，用你自己的 client 時也一樣。但如果你的程式用了別的套件，而套件先把文字截短，報告裡仍可能留下一部分 token，分享之前請先看過（[C8](docs/migrations/MIGRATION_v0.7.2_to_v0.7.3.md#a-crash-report-says-less-and-in-another-form-c8)）。([#148], [#155])
- **`MarkdownMemory` 讀記憶檔時，不再把回覆裡的文字當成另一筆對話。** 0.3.1 到 0.7.2：回覆（`assistant`）含有單獨的 `\r` 和 `---` 時，之後的對話可能讀不到、多出沒人說過的對話，或讓 `recall` 每次都出錯。檔案開頭有 BOM（有些編輯器加上的隱藏標記）時，整個檔案可能都讀不到。如果 `assistant` 會放進別人給的文字（例如 bot 照抄使用者的話，或模型用 `create`、`str_replace` 寫入），對方就可能讓 agent 相信假的記憶（[F1](docs/migrations/MIGRATION_v0.7.2_to_v0.7.3.md#a-memory-file-is-read-by-stricter-rules-f1)）。([#159])

  升級後，cantus 寫的檔案不用轉換。有四種手動改過的內容，讀法和以前不同：只用 `\r` 換行的檔案，以及 `user:`、`assistant:` 前面縮排四個以上空白或 Tab 的內容，會讀不到；自己加了 `---` 標題區、後面又有 `user:` 或 `assistant:` 開頭的一行時，會多出一筆，並少掉接下來的那一筆；`user:` 或 `assistant:` 的值沒有加引號，又剛好是數字、`true`、清單或 `{…}`（例如 `assistant: 42`）時，會跳過那一筆，不會提醒；以前多半是 `recall` 丟出 `AttributeError`。檔案損壞的地方仍可能少掉一筆，或少了某一筆的回覆；如果剛好斷在一個中文字的中間，`recall` 仍然每次都會丟出 `UnicodeDecodeError`，這時請留著舊檔，改用新檔繼續。

  **0.7.2 或更早的版本寫過的記憶檔，不要用編輯器儲存，也不要用自己的程式讀出來再寫回去，升級後也一樣**：這樣可能會改掉換行，假對話就分不出來了。想檢查舊檔，請先複製一份，搜尋 `\r---` 這五個字元（反斜線、r、三個減號），找到的那筆回覆可能藏有假對話；沒找到，也不代表一定沒有。如果舊檔以前就用編輯器或程式存過，假對話可能已經變成一般的對話，升級不會去掉它，新版還可能讀出 0.7.2 沒讀到的。新版寫的檔案，只改成 LF 或 CRLF 換行沒有關係，但也請不要直接編輯，或用 Markdown 排版工具整理（例如儲存時自動排版）。要檢查、修改或去掉某幾筆，請用新版的 cantus 寫一個新的記憶檔，做法見 [Memory 頁](docs/site/zh-tw/protocols/memory.md)；agent 可能已經把假對話再存成一般的對話，也請一起檢查。
- **`cantus serve` 與 channel 的訊息不再含有 proxy 網址裡的帳號與密碼**：包括 cantus 建立自己的 HTTP client 失敗而無法啟動時、Discord 的連線錯誤，以及使用 Google Chat 時 gRPC 直接印在終端機上的那一行（連到 Google 的 emulator 時除外）。0.7.2 列為已知問題。channel 的 `last_error` 仍保留套件原本的訊息，分享之前請先看過；你的 registry 或 channel 模組自己建立 client 而失敗時，會顯示那個套件的錯誤訊息，也請先看過。如果分享過這些內容，請換掉那個密碼。([#145])
- **channel 的 token 不再出現在錯誤與 log 裡**：以前，LINE 與 Discord 的 token 結尾多了換行或空白時，`send()` 的錯誤會寫出整個 token；自己把 log 開到 `INFO` 時，`httpx` 會寫出含有 Telegram bot token 或 Discord interaction token 的網址。如果分享過這種內容，請換掉 LINE 的 channel access token，或 Telegram、Discord 的 bot token。log 開到 `DEBUG` 時，套件仍會寫出 token，請不要分享。([#145])
- **`HEAD` 請求不再能跳過來源檢查，去執行你自己的 `GET` 路由**：以前使用 FastAPI 0.170 以上、掛了 channel，又在它後面加了範圍較廣的 `GET` 路由（例如 `GET /{path:path}`）時，外來的 `HEAD` 送到 channel 的路徑，會執行那條路由，而不檢查 `Host`、`Origin` 與是否為遠端請求。0.7.2 也有這個問題。對方看不到回應內容，但你的函式會執行；路由自己列出的 `require_auth` 仍然有效。現在會照一般路徑檢查，拒絕時回 `400` 或 `403`。channel 自己的 `GET` 路由收到 `HEAD` 時，也不再因為前面有一條不收 `GET` 的路由而被誤擋。使用 0.170 以前的 FastAPI 時（在 Python 3.10 上新安裝也是），一般的路由不會執行，只有狀態碼可能在 `405` 與 `400`、`403` 之間改變；自己寫的路由類別有一種例外（[S5](docs/migrations/MIGRATION_v0.7.2_to_v0.7.3.md#a-head-on-a-channels-path-is-checked-like-any-other-request-s5)）。但這些檢查擋不住所有請求：別的網站的網頁可以送出不帶 `Origin` 的 `GET` 或 `HEAD`，仍可能執行你的 `GET` 路由，所以不要讓 `GET` 路由修改資料，或執行 tool、agent。你自己寫的 middleware 或路由類別，也可能讓請求避開檢查。([#159])
- **`serve` extra 要求 `h11>=0.16`。** 0.16.0 之前的 `h11` 有已公開的弱點 `CVE-2025-43859`。新安裝的環境本來就會裝到修正過的版本，但先裝過舊版 `h11` 的環境，加裝或升級 `cantus-agent[serve]` 時可能會留著它；現在會一併更新。用 `uv pip list` 或 `pip list` 可以查目前的版本（[I1](docs/migrations/MIGRATION_v0.7.2_to_v0.7.3.md#some-packages-have-to-be-newer-i1)）。([#137])
- **`serve` extra 要求 `starlette>=0.40.0` 與 `fastapi>=0.115.2`。** 0.39.0（含）以前的 Starlette 把 root path 當成正規表示式，和 cantus 的檢查不一致，某些不是 JSON 的請求因此仍能執行 tool。只有使用很舊的 Starlette，而且 `app.root_path` 含有 `.` 這類字元，或把應用程式掛在帶參數的路徑（例如 `/{tenant}`）底下時才會遇到。新安裝的環境本來就會裝到較新的版本；舊環境請用 `pip install -U "cantus-agent[serve]"`（uv 環境用 `uv pip install -U "cantus-agent[serve]"`）升級，沒有寫 `[serve]` 就不會更新它。FastAPI 的下限從 0.115 提高到 0.115.2，因為更早的版本不能搭配這個 Starlette（[I1](docs/migrations/MIGRATION_v0.7.2_to_v0.7.3.md#some-packages-have-to-be-newer-i1)）。([#159])
  - **如果你自己的應用程式會提供檔案（`StaticFiles` 或 `FileResponse`），或讀取表單、接收上傳的檔案（`Form`、`UploadFile`、`request.form()`），請另外執行 `pip install -U "fastapi>=0.133" "starlette>=1.3.1"`（uv 環境用 `uv pip install -U "fastapi>=0.133" "starlette>=1.3.1"`）。** 0.40.0 到 1.3.0 的 Starlette 在這些用法有已公開的弱點，例如 `CVE-2025-62727` 與 `CVE-2026-54283`；在 Windows 上使用 `StaticFiles` 還有 `CVE-2026-48818`。cantus 自己沒有用到這些功能，新安裝的環境也已經是修正過的版本。Python 3.10 與 3.11 也裝得起來；0.7.3 是最後一個支援這兩版的版本，所以請不要等下一版。

0.7.2 列出的這些問題，0.7.3 也還有。說明、實測數字與避免的方法，見下面 0.7.1 的「安全性」：

- **`h11` 0.16.0**：不需要 token，連得到 server 的人就能讓 `cantus serve` 停住幾秒到十幾秒，或佔用大量記憶體，開 auth 也擋不住。請只綁 `127.0.0.1`，tunnel 用完就關掉。到 2026-12-30 為止，PyPI 上最新的仍是 0.16.0。
- **LINE 與 Discord channel 沒有限制 webhook 請求的大小**：沒有憑證的人送很大的請求，也能讓 server 佔用大量記憶體。沒有用到的 channel 不要掛。
- **相依套件**：`orjson` 3.13.0、`pillow` 13.0.0、`langchain-core` 0.3.86 與 `langsmith` 0.8.5，以及在 Python 3.10 上會裝到的舊版 `pillow`、`filelock` 與 `transformers`。2026-12-30 重新查過，會裝到的版本與已知弱點和 0.7.1 列的相同（macOS 以 14 以上為準）。只裝 `serve`、`tui`、`mcp`、`dspy` 或 `providers` 時，沒有查到已公開的弱點通報（上面 `h11` 的問題沒有列在通報裡）。

### 📌 已知行為 (Known behaviour)

`cantus tui` 的 token 仍有這些風險，避免的方法見 [TUI 頁](docs/site/zh-tw/tui.md#三種認證模式)與[升級指南](docs/migrations/MIGRATION_v0.7.2_to_v0.7.3.md)的「What stays a risk」：

- **server 停止之後，佔用同一個 port 的程式會收到 token。** 請先結束 `cantus tui`，再停止或重新啟動 server 或 bot。server 在別台電腦上時，它的 IP 位址之後可能換成另一台電腦在用，那裡的程式也可能收到，所以 server 停止或離開網路之前，就要結束 `cantus tui`。
- **用 `ssh -L` 連遠端電腦時，佔用 port 的程式會收到 token**：遠端電腦有別人在用時，可能是那裡的程式；`ssh` 自己斷線之後，可能是這台電腦上的程式。請只連沒有別人在用的電腦，server 也要開認證；Health 顯示 `down` 時，馬上結束 `cantus tui`；不確定 token 有沒有送出時，請換一個新的。
- **用 `localhost` 時，`[::1]` 上的程式仍可能收到 token**：只要這個 client 每次連 `127.0.0.1` 都被拒絕，例如 server 還沒啟動，就會這樣，而且每個新的 client 都重新算起。在 Windows 上，server 太忙時也會拒絕連線，而這也可能是有人故意造成的。請改寫 `127.0.0.1`。
- **server 只開在別的位址時，`127.0.0.1` 上的程式會收到 token**，例如 server 只開在 `[::1]` 或區網位址。在 macOS 上，server 開在 `0.0.0.0` 時也可能發生。
- **會解開 `https://` 的 proxy 看得到 token**：有些學校或公司會要你信任 proxy 的憑證，就是這種。
- **加了 `--allow-token-over-http` 之後，同一個網路上的人和 proxy 都看得到 token**，也能用它執行每一個 tool。畫面不會提醒你已經加了這個旗標。
- **帳號密碼打錯時，token 可能送到別的電腦**：網址裡的帳號密碼後面少了 `@` 和主機，又加了旗標時，名稱剛好和那個帳號相同的電腦會收到 token。proxy 網址這樣打錯時，那台電腦會收到原本給 proxy 的內容。
- **網址裡有帳號密碼但沒有 token 時，仍會經由 `http://` 送出，不需要旗標**，同一個網路上的人和 proxy 都看得到。請不要這樣放密碼。
- **token 仍可能顯示出來，或送給另一台 server**：遮蔽有例外（[C7](docs/migrations/MIGRATION_v0.7.2_to_v0.7.3.md#the-screen-shows--in-place-of-your-token-c7)、[C8](docs/migrations/MIGRATION_v0.7.2_to_v0.7.3.md#a-crash-report-says-less-and-in-another-form-c8)）；同一個程式先建立兩個 `CantusTUI(url=…)` 再執行時，一台 server 可能收到另一台的 token（[A1](docs/migrations/MIGRATION_v0.7.2_to_v0.7.3.md#cantustui-reads-the-token-when-it-runs-and-does-not-run-again-after-a-crash-a1)）。

這些沒有驗證過：在 Windows 上執行這一版的 `cantus tui` 指令（只測過 client）、x86_64 的 Linux（在 arm64 上執行過）、真的 proxy 產品、兩台真的電腦，以及作業系統真正的 proxy 設定。有些少見的情況只有自動測試，沒有用安裝好的指令執行過。

其他已知行為：

- **使用 SOCKS proxy 時，連線中途出錯仍可能讓 `cantus tui` 當掉**，裝了 `socksio` 也一樣。從 0.7.3 起，只有連別台電腦的 server 時才會這樣。請取消指定 SOCKS proxy 的變數（大小寫兩種名稱都要），或在系統設定裡關掉它。
- **在 Python 3.10.0 到 3.10.6 上，惡意的 server 仍可能讓 `cantus tui` 的按鍵反覆失去反應**，每次約 10 秒。請用較新的 Python。
- **步驟非常大的 run 仍可能讓 server 變慢**，其他 client 要等。0.7.2 也一樣，說明見下面 0.7.2 的「安全性」。
- **Discord bot 仍可能離線而沒有任何訊息**：Discord 接受連線之後沒有送出訊息，或每次續接之後都要求重連時會這樣，請重新啟動 cantus。超過 16 MiB 的單一事件仍收不下。0.7.2 也一樣。
- 在 Colab 上載入的 4-bit Gemma E2B，用預設 prompt 時，在每一次有紀錄的執行裡都沒有輸出（OQ-015）；0.7.3 沒有在 Colab 上跑過，行為相同是推論。Colab 請繼續使用 0.7.1。
- 經由 HTTP 呼叫 tool 時，不會執行 `validate_args`、`pre_hook` 與 `post_hook`（OQ-019）。
- **自己寫的 Python 程式，結束時仍可能當掉**：呼叫 `main()` 或 `run_tui()`，或用 `IntrospectionClient` 連到 `https://` 網址或經過 `https://` proxy，結束時如果 TLS 計算還沒做完，極少數情況下可能會當掉。這些程式的行為沒有改變。用 `runpy` 執行 `cantus`，或從套件的 metadata 載入 `cantus` 指令來執行的程式，則和指令一樣可能直接結束。([#140])
- **Anthropic 與 Gemini 的修正是用真的 SDK 連到本機的測試 server 確認的，沒有用真的 API key 試過。** 請求現在送得出去，但 `Agent` 預設的 prompt 沒有要求模型用 JSON 回答，真的模型可能不照格式回答。([#146])
- **兩個 MCP adapter 還不能用。** 搭配 `mcp` 1.30.0 時，`import_mcp_server` 會以 `mcp_handshake_failed` 停止，匯出的 server 執行 `run()` 時也會失敗。0.7.2 也一樣，見 [Adapters 頁](docs/site/zh-tw/protocols/adapters.md)。([#144])
- **`expose_as_anthropic_memory_tool` 做出來的 dict 不能交給 Anthropic API。** 以前的說明寫錯了，做法沒有改變。要讓模型讀寫 Memory，請用 `AutoMemory(...).tools`。([#144])

## 🐛 [0.7.2] - 2026-12-27

> **0.7.2 是含破壞性變更的 patch release。** `cantus tui` 等待 server 時，按鍵照常有作用，可以切換分頁，也能按 `q` 離開（少數例外見「安全性」）；Discord bot 遇到重試也沒用的錯誤會停止並說明原因。升級前請注意：每個請求有 5 秒，每個回應最多 1 MiB，超過時會顯示錯誤；`--poll-interval` 至少要 0.01；使用 `cantus.tui` Python API 的程式可能要改。要改什麼，請看 [`MIGRATION_v0.7.1_to_v0.7.2.md`](docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md)；token 的注意事項在下面的「安全性」。
>
> `~=0.7.0`、`>=0.7` 這類版本條件允許升級到這一版。想繼續使用 0.7.1，請指定完整版本號：`pip install "cantus-agent[tui]==0.7.1"`（uv 環境用 `uv pip install "cantus-agent[tui]==0.7.1"`）。但 0.7.1 當掉時可能印出 token，也可能對按鍵沒有反應，請先看 TUI 頁的 [token 警告](docs/site/zh-tw/tui.md#三種認證模式)，並只連到自己信任的 server。
>
> **預告：v0.8.0 預計需要 Python 3.12 以上。** 0.7.2 仍支援 3.10 與 3.11，但 Python 3.10 已在 2026 年 10 月終止支援。如果你用的是 3.10 或 3.11，請先準備升級到 Python 3.12 以上。

### 💥 Breaking Changes

如果你只使用命令列，請看本節標有「命令列」的項目，以及下面的「安全性」。

- **命令列：token 含有不能送出的字元，`--url`、proxy 設定或憑證檔不能用，或是當掉時，`cantus tui` 的結束代碼是 1**，以前是 0。啟動時就發現的話，會在 stderr 印出一行 `cantus tui: error: …`，不會畫出畫面。token 結尾有空白或換行，也會在這時被拒絕。如果是 server 不接受 token，TUI 仍會啟動，並顯示 `401`（[C1](docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md#a-failed-start-or-a-crash-ends-with-status-1-c1)）。([#120])
- **命令列：`--poll-interval` 只接受至少 0.01 秒的有限數字**。設成其他值時，會印出用法和原因，結束代碼是 2。比 0.01 小、以前能用的值也會被拒絕。在 0.7.1，負數會讓 TUI 卡住，`0` 和 `inf` 則不會自動刷新。想停止自動刷新，請按 `p`，或設成很大的數字，例如 `1e9`。在 Python 裡，同樣的值會讓 `CantusTUI` 與 `run_tui()` 丟出 `ValueError`（[C2](docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md#the-poll-interval-has-to-be-at-least-001-seconds-c2)）。([#121])
- **命令列：每個請求有 5 秒可以連線並收完回應，每個回應最多 1 MiB，而且不收壓縮過的回應**。超過時 TUI 會顯示錯誤；如果超過的是 `/introspection`，清單會保留上一次的內容。`/introspection` 太大時，請少註冊一些 tool，或縮短說明；如果中間的 tunnel 或 proxy 會壓縮回應，請關掉壓縮；server 就在自己電腦上時，也可以不經過它連線，但請先設定 `NO_PROXY`（[C3](docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md#a-request-has-5-seconds-and-an-answer-1-mib-c3)）。([#100], [#110])
- **Python：`IntrospectionClient`**
  - `IntrospectionClient(timeout=…)` 現在是連線加上收完回應的總時間，只接受大於 0 的有限數字，不再接受 `None` 或 `httpx.Timeout`（[N1](docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md#timeout-is-for-the-whole-request-and-has-to-be-a-number-n1)）。([#100])
  - `FetchResult.error` 多了 `timed out`、`response too large` 與 `compressed response`，請用常數 `TIMED_OUT`、`TOO_LARGE`、`COMPRESSED` 比對。逾時的 `status` 仍是 `None`；取步驟時，太大或被壓縮的 `404` 是錯誤，不是沒有步驟。使用 TLS 時，一個請求逾時或被取消之後，它的加密計算可能還在進行；同一個 client 的其他請求會先等它，最多等到中斷後 1 秒，還沒結束的話，就回傳 `ConnectError: the last TLS connection is still being worked on`（[N2](docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md#fetchresulterror-has-new-values-n2)）。([#100], [#110], [#126])
  - 不能送出的 token 一律丟出 `ValueError`；例外不再帶有套件原本的訊息，請只看型別（[N3](docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md#an-unusable-setting-raises-when-the-client-is-made-and-the-types-differ-n3)、[N4](docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md#an-exception-from-the-client-says-less-n4)）。([#120])
  - `aclose()` 之後的請求會回傳錯誤，不再丟出 `RuntimeError`；TLS 的計算可能還會在 daemon thread 裡繼續一下，但不會讓 Python 無法結束（[N5](docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md#each-request-has-a-connection-of-its-own-and-a-closed-client-answers-n5)）。([#100], [#126])
  - 每次請求都重新讀取 token，而同一個程式裡 `auth_mode` 相同的 client 共用同一個環境變數。要換 token 連另一台 server 時，請先關閉原本的 client，或分成兩個程式執行，否則原本的 server 會收到新的 token（[N5](docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md#each-request-has-a-connection-of-its-own-and-a-closed-client-answers-n5)）。([#100])
  - 必須在 asyncio 底下執行。0.7.1 在 Trio 底下剛好也能用，但文件從來沒有這樣寫；`cantus tui` 不受影響（[N6](docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md#the-client-needs-asyncio-n6)）。([#100])
- **Python：`CantusTUI`**
  - 不等第一次刷新完成就會啟動，`await app.action_refresh()` 也不會等到刷新完成。讀取 pane 的測試要先 `await app.workers.wait_for_complete()`；要讀 Inspector 的話，做法見 [A1](docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md#the-app-starts-before-its-first-refresh-is-done-a1)。([#118])
  - `run_tui()` 在 token 含有不能送出的字元，網址、proxy 設定或憑證檔不能用，或是當掉時，會丟出 `SystemExit(1)`，以前會直接返回（[C1](docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md#a-failed-start-or-a-crash-ends-with-status-1-c1)）。([#120])
  - 請求在 app 自己的 worker 裡執行，子類別的 `on_worker_state_changed` 會看到它們，`workers.cancel_all()` 也會停掉它們（[A1](docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md#the-app-starts-before-its-first-refresh-is-done-a1)）。([#118])
  - 自製 client 丟出的例外，在 `run_test()` 裡會變成 `WorkerFailed`。它的呼叫也可能被取消，請讓 `CancelledError` 繼續往外傳遞，並自行設定逾時時間（[A2](docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md#an-exception-of-your-client-arrives-as-workerfailed-a2)、[A3](docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md#calls-of-your-client-are-cancelled-and-need-a-time-limit-of-their-own-a3)）。([#118])
  - 刷新清單時不再送出 `RowHighlighted`，所以啟動後的第一個 run 也不會有這個事件；`move_cursor()` 仍會選取 run，也會送出這個事件。每次刷新最多只向 server 要一次步驟（[A4](docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md#a-refresh-posts-no-rowhighlighted-a4)）。([#118], [#119])
  - app 現在綁定 `enter`：已結束的 run，TUI 不再自動要它的步驟時，在 Inspector 按下就會再要一次；其他時候照常往下傳給子類別的 `key_enter()`。子類別自己的 `enter` 綁定會取代它（[A4](docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md#a-refresh-posts-no-rowhighlighted-a4)）。([#128])
- **Python：pane 與文字函式**
  - `format_replay()` 與 `format_dataflow()` 最多回傳 1000 行、50,000 個字元，再加一行說明還有幾行沒顯示；每個值最多 500 個字元，有些地方是 80 個。pane 的方法只能讀到畫出來的列（[P1](docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md#the-text-helpers-return-a-limited-text-p1)、[P3](docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md#panes-know-the-drawn-rows-only-and-all-have-a-border-p3)）。([#102])
  - pane 每次更新都會重設標題，自訂標題請改用 `BORDER_TITLE`。七個 pane 現在都有圓角外框（[P2](docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md#a-pane-sets-its-own-title-at-every-update-p2)、[P3](docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md#panes-know-the-drawn-rows-only-and-all-have-a-border-p3)）。([#102])
  - `update_health(reachable=False)` 不再包含逾時：請求送出後逾時，算是連得上。app 也會更常呼叫 `InspectorPane.show_run()`（[P4](docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md#reachable-and-show_run-mean-more-p4)）。([#100], [#119])
  - 已結束的 run，步驟逾時或太大時，`InspectorPane.show_run()` 的 `problem` 是以 `TIMED_OUT` 或 `TOO_LARGE` 開頭的一整句話，請用 `startswith()` 比對（[P4](docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md#reachable-and-show_run-mean-more-p4)）。([#128])

### ✨ 新增 (Added)

- Health 會指出是連不上、太慢（`timed out`）、回應太大，還是回應被壓縮；Inspector 也會說明後三種。([#100], [#110])
- 移到另一個 run 時，Inspector 會立刻換過去，步驟送到之前顯示 `(loading…)`，以前會一直顯示上一個 run 的步驟。這段文字是 `cantus.tui.widgets` 的常數 `LOADING_TEXT`。([#119])
- 內容沒有全部顯示時，pane 的標題會寫出來：`· 12 hidden` 是有 12 列、行或路徑沒顯示，`· long text cut` 是有太長的值被截短（[C4](docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md#long-lists-and-texts-are-cut-on-the-screen-c4)）。([#102])

### 🔄 變更 (Changed)

- **Discord 每次都在登入成功後馬上作廢 session（`op 9`）時，bot 會一直重試**：以前同一次啟動累計 10 次就停止，現在會繼續，並在每次重新登入前印一行警告，提醒你檢查是不是有別的程式在用同一個 bot token。這行警告偶爾出現是正常的。斷線幾次之後，一次重連可能需要一到兩分鐘。([#117])
- `cantus tui` 的清單、Dataflow 與步驟，每個 pane 最多顯示 1000 列或行、50,000 個字元，每個值最多 500 個字元。要看完整內容，請直接向 server 要，指令見 [TUI 頁](docs/site/zh-tw/tui.md)。([#102])
- `cantus tui` 的每個請求都使用新的連線，不保留 cookie，並送出 `Accept-Encoding: identity`。token 與 proxy 設定也在每次請求時重新讀取。執行中如果查不到 server 的主機名稱，會顯示連不上；0.7.1 會沿用原本的連線。([#100], [#110])
- 在 Sessions 清單按住 `Down` 時，經過的每個 run 都可能送出一個請求。server 很慢時，請一次按一下。([#118])
- **已結束的 run，步驟太大或逾時沒收到時，`cantus tui` 不會再自動重新要**，因為每要一次，server 都要重新準備整份步驟，其他 client 可能一直在等。Inspector 會寫明這件事；如果 TUI 是在 run 結束之後才去要步驟，而且步驟已經在畫面上，之後逾時也會留著，不另外說明。想再要一次，請重新選那個 run，或在 Inspector 按 `Enter`；步驟太大時，再要一次通常還是太大。按 `r` 不會再要（[C5](docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md#every-key-works-while-a-request-is-running-c5)）。([#128])
- **Colab 暫停支援**：0.7.1 之後的版本暫時不支援 Colab，請在那裡繼續使用 `cantus-agent==0.7.1`；0.7.1 不會再收到修正，包括安全性修正。互動式手冊也先從文件網站下架。([#124])
- **在空資料夾裡照著 quickstart 輸入指令，就能做到需要 API key、本機模型或 `cloudflared` 的地方**（在 macOS 上實測，電腦上要有 Python 3.10 以上）：模型 API 與組 agent 的 quickstart 先教你建立並啟用虛擬環境，桌面版補上 `cantus serve` 要用的 `mytools/app.py`，README 的安裝指令改用 `uv pip install`，Google Chat 頁補上 `PYTHONPATH=.`。([#127], [#129])
- `tui` extra 多了三個套件的版本條件：`rich>=14.2`、`anyio>=4.16,<5` 與 `httpcore>=1.0.9,<2`。它們原本就會跟著 Textual 與 httpx 安裝；如果你的環境限制了更舊的版本，安裝時會出現版本衝突（[I1](docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md#the-tui-extra-names-three-more-packages-i1)）。([#100])

### 🐛 修復 (Fixed)

- **Discord channel 遇到重試也沒用的錯誤會停止連線，並印出原因與處理方式**：bot token 錯誤（`4004`）、bot 要求的 intent 沒有開啟（`4014`，預設是 MESSAGE CONTENT INTENT），以及 Discord 表示不要重連的 `4010`、`4011`、`4012`、`4013`，都會印一行 `Discord bot stopped: …` 然後停止，不再每分鐘重試一次。server 的其他功能照常運作；改正原因後請重新啟動 cantus。([#117])
- **Discord bot 不再因為斷線次數累計太多而停止**：以前同一次啟動累計斷線或連不上 1025 次之後，bot 會停止重連，而且沒有任何訊息。「拒絕登入 10 次就停止」改成真的連續 10 次才算，中間登入成功過就重新計算。([#117])
- **每個 Discord channel 在同一次啟動內登入的次數，24 小時內不會達到 1000 次**：Discord 會在達到這個次數時重設 bot token，所以兩次登入（IDENTIFY）至少要隔多久，會逐步拉長到 2 分鐘。重新啟動之前的登入，以及別的程式、另一個 channel，或同一個 channel 列了兩次時用同一個 token 的登入，不在這個計算之內。([#117])
- **已經作廢的 Discord session 不再拿來續接**：session 被 `op 9` 作廢，或 Discord 以 `4007`、`4009` 關閉連線時，bot 會改為重新登入。([#117])
- **Discord bot 可以收到最大 16 MiB 的單一事件**：以前單一事件太大時，bot 會一直重新連線，也收不到之後的事件。超過 16 MiB 的事件仍然收不下：bot 會繼續重試，每次印出一行警告說明原因；只要警告還在出現，bot 就會漏收事件。([#130])
- 以上五項 Discord 的修正以模擬的 gateway 測試，沒有連到真的 Discord。Discord 接受連線之後沒有送出任何訊息，或每次續接之後都要求重連時，bot 仍可能離線而沒有任何訊息，這時請重新啟動 cantus。([#117], [#130])
- **`cantus tui` 等待 server 時，按鍵照常有作用**，包括 `q`。以前在啟動時、按 `r` 之後與選了 run 之後，都要等 server 回答，而且可能沒有時間上限。正在刷新時按 `r` 沒有作用（[C5](docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md#every-key-works-while-a-request-is-running-c5)）。([#118])
- server 的轉址網址無效時，`cantus tui` 不再當掉；TLS 連線中途損毀時也一樣（使用 SOCKS proxy 時除外，見「安全性」）。([#110])
- 好幾個 run 的 id 相同，或 run 沒有 id 時，只要那一列的 id 沒變，刷新之後反白就留在原本那一列。清單不再顯示那個 run 時，和以前一樣會移到第一列，Inspector 也會立刻換過去。([#119])
- 用滑鼠選取 pane 裡的文字之後，即使文字變短，按 `Ctrl+C` 也不會再讓 `cantus tui` 當掉。([#119])

### 📌 已知行為 (Known behaviour)

這兩項在 0.7.1 就有，這一版沒有改變，說明見下面 0.7.1 的同一節：

- 在 Colab 上載入的 4-bit Gemma E2B，用預設 prompt 時，在每一次有紀錄的執行裡都沒有輸出（OQ-015）；0.7.1 與 0.7.2 都沒有在 Colab 上跑過，行為相同是推論。
- 經由 HTTP 呼叫 tool 時，不會執行 `validate_args`、`pre_hook` 與 `post_hook`（OQ-019）。

### 🔒 安全性 (Security)

0.7.1 列出的 `cantus tui` 已知問題，這一版修正了兩項：

- **`cantus tui` 當掉時，自己不再把 token 寫進錯誤報告；`--url` 與 proxy 網址裡，`@` 前面的帳號與密碼也會遮住**。連線發生錯誤時，報告會列出例外類型和發生位置，省略套件原本的錯誤訊息。但報告裡仍可能有這些內容，所以分享之前請先看過 ([#120])：
  - `--url` 裡沒有遮住的密碼：帳號密碼後面少了 `@` 和主機，或密碼寫在路徑或 `?` 後面。
  - server 送來的內容。如果 server 把 token 當成 run 的 id 送回來，而 TUI 在要步驟時當掉，token 也會在裡面。
  - 用自製 client 時，它的錯誤訊息與變數，包括 token。

  如果 0.7.1 曾經當掉，請換掉 token 與密碼。
- **修正多種會讓 `cantus tui` 結束，或讓按鍵沒有反應的 server 回應**。server 送來很多資料時，剛刷新完的那一刻，按鍵仍可能要等一下；在 Python 3.10.0 到 3.10.6 上，惡意的 server 還可能讓按鍵反覆失去反應，每次約 10 秒，請用較新的 Python。只在 macOS 上實測過。([#100], [#102], [#110], [#118])

0.7.1 列出的 Discord 重連問題也修正了，見「修復」。

0.7.1 沒有列出、但也有的問題，這一版另外修正了一項：

- **`https` server 或 `https://` proxy 的加密計算不再佔住 `cantus tui` 的按鍵**。對方可以要求很花時間的金鑰交換，以前這時按鍵沒有反應；現在這些計算在另一個執行緒裡進行（[C5](docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md#every-key-works-while-a-request-is-running-c5)）。使用 `https://` 網址或 `https://` proxy 時，對方仍可能讓一個 CPU 核心很忙，也讓畫面沒有資料；按 `q` 就能離開。([#126])

這些 `cantus tui` 的已知問題仍然存在，0.7.1 也有。前五項說的 token，也包括寫在 `--url` 裡的帳號與密碼。如果曾經這樣送出或顯示過，請換掉：

- **proxy 可能收到 token**：`--url` 是 `http://` 開頭，而請求經由 proxy 傳送時，proxy 會收到 token，連自己電腦上的 server 也一樣。proxy 可能來自環境變數，也可能來自系統設定。0.7.2 每次請求都重新讀取設定，所以在 Windows 與 macOS 上，執行中才開啟的系統 proxy 也會收到；0.7.1 只在啟動時讀一次。請先照 [TUI 頁](docs/site/zh-tw/tui.md)的「送到 proxy」設定 `NO_PROXY`。
- **別的程式可能收到 token**：`--url` 寫 `localhost` 時，在 `[::1]` 的同一個 port 上監聽的程式可能收到，請改寫 `127.0.0.1`。server 停止之後，佔用同一個 port 的程式也會收到，所以請先結束 `cantus tui`，再停止 server；重新啟動 server 時換一個 token。0.7.2 每次請求都重新連線，所以執行中才開始監聽 `[::1]` 的程式，比 0.7.1 更容易收到。
- **主機名稱改指向別的電腦時，token 會送過去**：`--url` 是 `http://` 加上主機名稱時，如果 `cantus tui` 執行中這個名稱改指向別的位址，那裡會收到 token。0.7.2 每次請求都重新查詢名稱，所以比 0.7.1 更容易發生。server 在自己電腦上時，請寫 `127.0.0.1`；在別台電腦上時，請用 `https://`（`cantus serve` 本身沒有，要由 tunnel 或反向代理提供，後面的 server 仍然要開認證）。直接寫 IP 位址也能避開這個問題，但 token 仍然沒有加密，只適合可信任的網路。
- **帳號密碼寫錯時，token 可能送到別的電腦**：`--url` 是 `http://` 開頭，而密碼剛好是能當 port 的數字，後面又少了 `@` 和主機時，帳號可能被當成主機名稱，token 就會送到用那個名稱的電腦；密碼裡有沒編碼的 `/`、`?`、`#` 時也可能這樣。`http://` proxy 網址的帳號密碼這樣寫錯，也可能這樣。
- **server 送回來的內容會直接顯示**：server 如果把 token 寫進回應，畫面上就看得到。請只連到自己信任的 server，分享畫面之前先看過。
- **使用 SOCKS proxy 時，連線中途出錯仍可能讓 `cantus tui` 當掉**，裝了 `socksio` 也一樣。請取消指定 SOCKS proxy 的變數（大小寫兩種名稱都要），或在系統設定裡關掉它，再照上面第一項設定 `NO_PROXY`。

另外，**步驟非常大的 run 仍可能讓 server 變慢**，其他 client 要等：每個 `cantus tui` 第一次要它的步驟、第一次要的時候 run 還沒結束而之後再要一次，以及你按 `Enter` 或重新選它時都會。如果中間的 proxy 壓縮、切斷或拒絕這種回應，每次刷新都會再要。0.7.1 遇到這種 run 時，多半是 `cantus tui` 自己先卡住。

`cantus tui` 以外，0.7.1 列出的這些問題在 0.7.2 也還在。說明、實測數字與避免的方法，見下面 0.7.1 的「安全性」：

- **`h11` 0.16.0**：不需要 token，連得到 server 的人就能讓 `cantus serve` 停住幾秒到十幾秒，或佔用大量記憶體，開 auth 也擋不住。請只綁 `127.0.0.1`，tunnel 用完就關掉。到 2026-12-27 為止，上游還沒有修正版。
- **LINE 與 Discord channel 沒有限制 webhook 請求的大小**：沒有憑證的人送很大的請求，也能讓 server 佔用大量記憶體。0.7.2 沒有修正這一項；沒有用到的 channel 不要掛。
- **相依套件**：`orjson` 3.13.0、`pillow` 13.0.0、`langchain-core` 0.3.86 與 `langsmith` 0.8.5，以及在 Python 3.10 上會裝到的舊版 `pillow`、`filelock` 與 `transformers`。2026-12-27 重新查過，會裝到的版本與已知弱點和 0.7.1 列的相同（macOS 以 14 以上為準；更舊的 macOS 會裝到有弱點通報的舊版 `torch` 與 `setuptools`）。只裝 `serve`、`tui`、`mcp`、`dspy` 或 `providers` 時，沒有查到已公開的弱點通報（上面 `h11` 的問題沒有列在通報裡）。

0.7.1 沒有列出、但也有的一項：

- **`cantus serve` 的訊息可能含有 proxy 的密碼**：啟動失敗，或 Discord 連線出錯時，印出的訊息可能含有 proxy 網址裡的密碼。分享之前請先看過；已經分享過的話，請換掉那個密碼。

## 🔒 [0.7.1] - 2026-12-23

> **0.7.1 是含破壞性變更的 patch release。** `cantus serve` 會拒絕 0.7.0 接受的一些請求，沒開 auth 時也不再能綁定非 loopback 的位址。會停止運作的有：沒開 auth 時，區網的 client 與經過會加標頭的 tunnel 或反向代理的 client；別的 origin 上的網頁；沒帶 `Content-Type: application/json` 的 `curl -d`；不認得的 `Host` 名稱；開了 auth 之後用瀏覽器開 `/docs`；以及用預設 base URL（`http://testserver`）的 in-process 測試（開了 auth 時，沒帶憑證、打到開放路由的也會失敗）。使用 `cantus.tui` Python API 的程式也可能要改。`~=0.7.0`、`>=0.7` 這類版本條件都會裝到這一版；想留在原版，請把版本釘在 `cantus-agent==0.7.0`（連同你用的 extra，例如 `pip install "cantus-agent[serve]==0.7.0"`）。0.7.0 仍有這一版修掉的弱點（C2、OQ-017、OQ-018、OQ-020，見「安全性」），所以請只綁 loopback，並用 `--auth-mode bearer` 啟動。逐項的修改前後程式碼見 [`MIGRATION_v0.7.0_to_v0.7.1.md`](docs/migrations/MIGRATION_v0.7.0_to_v0.7.1.md)。

### 💥 Breaking Changes

照 quickstart 啟動（綁 loopback、`--auth-mode bearer`）的人不必改啟動指令，但要注意三件事：送 body 的 `curl` 要帶 JSON 標頭、瀏覽器打不開 `/docs`、別的 origin 上的網頁要列進 `allowed_origins`。

- **非 loopback 的 host 必須開 auth**：`host` 不是 loopback 位址而 `auth_mode` 是 `none` 時，`serve()` 丟出 `ValueError`（`host '0.0.0.0' is not a loopback address and auth_mode is none, …`），`cantus serve` 印出錯誤並以狀態 1 結束。空字串與 `localhost` 以外的任何名稱也算。遷移方式：只有這台機器要用時，改綁 `127.0.0.1`；其他電腦要連時，開 `bearer` 或 `api-key`；刻意要跑開放的伺服器時，用 `--allow-unauthenticated-remote`（[S1](docs/migrations/MIGRATION_v0.7.0_to_v0.7.1.md#a-public-address-needs-authentication-s1)）。([#87])
- **遠端請求必須有 auth**：抵達這台機器的非 loopback 位址的請求，或帶有 `Forwarded`、`X-Forwarded-For`、`X-Real-IP`、`CF-Connecting-IP`、`Via`、`X-Forwarded-Host`、`X-Forwarded-Proto` 任一標頭的請求，都算遠端；`auth_mode` 是 `none`、又沒設 opt-out 時，回 `403 Remote access requires authentication`（宣告在 `/channels/` 底下的路由除外）。開了 auth 之後，你自己加的路由如果沒有 `require_auth`，連得到的人都能呼叫。受影響的有區網的 client、會加上這些標頭的 tunnel 與反向代理、container 對外開的 port，以及 Unix socket。不加這些標頭的中繼（nginx 預設的 `proxy_pass`、`ssh -R`）看起來就是本機，不要指望它們會被擋下。Colab、Codespaces 等代管 notebook 的 port proxy 也請開 auth；伺服器會不會拒絕它們的請求，還沒有驗證過（[R1](docs/migrations/MIGRATION_v0.7.0_to_v0.7.1.md#remote-requests-need-authentication-r1)、[R2](docs/migrations/MIGRATION_v0.7.0_to_v0.7.1.md#unix-sockets-count-as-remote-r2)）。([#87])
- **`Host` 檢查**：本機請求的 `Host` 必須是 `localhost`、loopback IP 或 `allowed_hosts` 裡的名稱，否則回 `400 Host not allowed`；`0.0.0.0`、`foo.localhost`、`localhost.`、`127.1` 與沒加中括號的 IPv6 都會被拒絕。經過中繼打到不需要憑證的路由時，`Host` 也要是允許的名稱，或帶上憑證；用 opt-out 時沒有憑證可帶，經過會標記請求的中繼或 `testserver` 的每個請求都要符合這一條（[H1](docs/migrations/MIGRATION_v0.7.0_to_v0.7.1.md#a-local-request-must-name-the-server-by-an-allowed-host-h1)、[R3](docs/migrations/MIGRATION_v0.7.0_to_v0.7.1.md#open-routes-behind-a-relay-check-the-host-name-r3)）。([#88])
- **`Origin` 檢查**：帶 `Origin` 的請求必須來自伺服器自己的 origin 或 `allowed_origins`，否則回 `403 Origin not allowed`，帶了正確的憑證也一樣。前端 dev server、其他 port 上的網頁、經 tunnel 或 port forwarding 開啟的頁面都要列進 `allowed_origins`；只列你自己寫、自己提供的網頁，不要列共用網域或代管 notebook 的網域（[H2](docs/migrations/MIGRATION_v0.7.0_to_v0.7.1.md#a-web-page-must-come-from-an-allowed-origin-h2)）。([#90])
- **Tool 呼叫只收 JSON**：`/tools/` 與 v0.6 別名底下的 `POST` 必須帶 `Content-Type: application/json`，否則回 `415 Content-Type must be application/json`。你自己註冊在這些路徑下的 `POST` 路由也一樣；沒有參數的 tool 請送 `{}`；檢查在認證之前，所以沒帶憑證又不是 JSON 的請求拿到的是 `415`，不是 `401`（[J1](docs/migrations/MIGRATION_v0.7.0_to_v0.7.1.md#tool-calls-must-be-applicationjson-j1)）。([#90])
- **檢查在你的 middleware 之前執行**：自己加的 middleware 看不到被拒絕的請求，`serve()` 回傳之後才加的路由也受檢查；送到 `/channels/run`、由 `/{agent}/run` 這類路由回應的請求也一樣，只有宣告在 `/channels/` 底下的路由不檢查。用 `CORSMiddleware` 放行的 origin 也要放進 `allowed_origins`，否則會拿到 403；`allowed_origins` 不接受 `*`（[M1](docs/migrations/MIGRATION_v0.7.0_to_v0.7.1.md#the-checks-run-before-your-middleware-and-cover-routes-added-later-m1)、[M2](docs/migrations/MIGRATION_v0.7.0_to_v0.7.1.md#corsmiddleware-origins-go-in-allowed_origins-too-m2)）。([#87], [#90])
- **WebSocket 握手也受檢查**：被拒絕時回 403 或 400；ASGI server 不支援 denial response 時，改以 `1008` 關閉連線（[W1](docs/migrations/MIGRATION_v0.7.0_to_v0.7.1.md#websocket-handshakes-are-checked-w1)）。([#87])
- **開了 auth 時，文件路由需要憑證**：`/docs`、`/openapi.json`、`/redoc` 與 `/docs/oauth2-redirect` 沒帶憑證一律回 401。瀏覽器不會送憑證，所以打不開 `/docs`；請用 `curl` 帶憑證讀 `/openapi.json`（[D1](docs/migrations/MIGRATION_v0.7.0_to_v0.7.1.md#the-documentation-routes-need-the-credential-d1)）。([#91])
- **文件路由的 URL 有限制**：不論有沒有開 auth，`docs_url`、`openapi_url`、`redoc_url` 以 `/channels/` 開頭或含有 `{` 時，`serve()` 丟出 `ValueError`（[S2](docs/migrations/MIGRATION_v0.7.0_to_v0.7.1.md#documentation-urls-must-be-fixed-and-outside-channels-s2)）。([#91])
- **自訂 `WebhookChannel` 要掛在 `/channels/` 底下**：掛在別處的會跟一般路由一樣受檢查；宣告在 `/channels/` 底下的路由不檢查，channel 必須自己驗證每個請求。向平台登記時填路由實際回應的完整網址，因為沒有路由回應的路徑也會檢查，要靠轉址補上或去掉結尾斜線的網址也可能被拒絕；少數寫法仍會受檢查，見 [serve 頁](docs/site/protocols/serve.md)的「A channel of your own」（[C1](docs/migrations/MIGRATION_v0.7.0_to_v0.7.1.md#custom-webhook-channels-belong-under-channels-c1)）。([#87])
- **測試用 client 的 base URL**：`TestClient` 的預設值 `testserver` 與 `httpx.ASGITransport` 上的其他名稱都算遠端；`auth_mode` 是 `none` 時會拿到 403，設了 opt-out 時是 400。請用 `http://127.0.0.1:8765` 或 `localhost`，不要用 `allowed_hosts` 裡的名稱；要測那些名稱，請改送 `Host` 標頭；測試裡的 `Origin` 要用 base URL 的 port（[X1](docs/migrations/MIGRATION_v0.7.0_to_v0.7.1.md#test-clients-need-a-loopback-base-url-x1)）。([#87], [#88])
- **安裝提示的文字**：缺少 extra 時，cantus 自己印出的訊息一律改成 `pip install "cantus-agent[serve]" (in a uv environment: uv pip install "cantus-agent[serve]")` 的形式，不再出現 `cantus[`；CLI 則印出 `cantus serve: error: the serve extra is not installed. Run: …`（`cantus tui` 也是同樣的形式）；`openai`、`anthropic`、`google`、`groq` 與 `nvidia` 這五個 provider 和以前一樣沒有提示，缺 SDK 時第一次呼叫會得到 Python 自己的匯入錯誤（見 [provider 頁](docs/site/zh-tw/model-providers.md)）；比對舊文字的程式要更新（[I1](docs/migrations/MIGRATION_v0.7.0_to_v0.7.1.md#install-hints-read-differently-i1)）。([#93])
- **`cantus.tui` 的 Python API**：`FetchResult.error` 改為 `HTTP <status>: <detail>`、`invalid JSON` 或 `invalid run id` 等文字，並新增會參與相等比較的 `status` 欄位；`format_*`、`short_id` 與文字 pane 的 `.body` 改為跳脫過的純文字；`SessionsPane`、`ToolsPane`、`QueuePane` 改為 `DataTable[Text]`，`SessionsPane` 的列不再以 run id 為 key；`update_health(reachable=...)` 的意思改為「至少一個 endpoint 有回應」（[T1](docs/migrations/MIGRATION_v0.7.0_to_v0.7.1.md#fetchresult-has-a-status-and-error-says-more-t1)–[T4](docs/migrations/MIGRATION_v0.7.0_to_v0.7.1.md#update_healthreachable-means-something-answered-t4)）。([#96])

### ✨ 新增 (Added)

- **三個 `Settings` 欄位**，各有對應的 `CANTUS_SERVE_*` 環境變數（兩個清單以 JSON 表示）：`allow_unauthenticated_remote`、`allowed_hosts`、`allowed_origins`。格式不正確的值在建立 `Settings` 時就會被拒絕；建立之後才指派的值，檢查方式不同：兩個清單的值有錯時，`serve()` 會丟出 `ValueError`；`allow_unauthenticated_remote` 則不檢查，只看真假值，所以指派文字 `"false"` 反而會打開 opt-out，請指派 `True` 或 `False`。([#87], [#88], [#90])
- **`cantus serve --allow-unauthenticated-remote`**：刻意在信任的網路上跑開放伺服器時的 opt-out。啟用時每次啟動都會警告，綁 loopback 時也一樣：`serve()` 發出 `UserWarning` 與一筆 log，CLI 則在 stderr 印一次；開了 auth 就沒有作用。([#87])
- **拒絕紀錄**：每次拒絕在 `cantus.serve` logger 寫一筆 `WARNING`，以 `refused remote:`、`refused host:`、`refused origin:` 或 `refused media-type:` 開頭，後三種附上處理建議；來自請求的值會跳脫並截短。筆數沒有上限（[L1](docs/migrations/MIGRATION_v0.7.0_to_v0.7.1.md#refused-requests-are-logged-l1)）。([#87], [#88], [#90])
- `cantus serve --host 0.0.0.0`（或 `::`）會在 stderr 印出這台機器上該開的網址，例如 `http://127.0.0.1:8765`。([#88])
- `/introspection/permissions` 的 `gated_routes` 會列出需要憑證的文件路由。([#91])
- `cantus.tui`：`mark_malformed()`、`SessionsPane.has_selection()`、常數 `INVALID_RUN_ID`，以及 `HealthPane.update_health` 與 `InspectorPane.show_run` 的選用參數。([#96])
- serve 頁納入可執行文件的 CI 檢查，並新增「測試你的伺服器」一節與三個設定的說明。([#101])

### 🔄 變更 (Changed)

- `allowed_hosts`、`allowed_origins` 與 opt-out 在 `serve()` 建立 app 時就定下來；之後修改 `app.state.settings` 只能讓檢查更嚴。([#87], [#88], [#90])
- tool 名稱不存在而 body 又不是 JSON 時回 415（原本是 404）；沒有 body 也沒有 `Content-Type` 的 `POST` 回 415（原本是 500）。([#90])
- 開了 auth 而 FastAPI 註冊的文件路由跟設定不符時，`serve()` 丟出 `RuntimeError`，不會留下沒有保護的路由；`cantus serve` 把它印成一行 `cantus serve: error: …` 並以狀態 1 結束。([#91], [#101])
- 被拒絕的 v0.6 別名請求不帶 `Deprecation` 與 `Link` 標頭，也不記別名提示。([#87])
- `IntrospectionClient.workflow()` 會把 run id 做 percent-encoding；不能放進 URL 的 id 不會送出請求。([#96])

### 🐛 修復 (Fixed)

- `cantus serve` 遇到不合法的設定時印一行 `cantus serve: error: invalid settings: …` 並以狀態 1 結束，不再印 traceback；registry 或 channel 模組在 import 時建立 `Settings()` 的情況也一樣。([#87], [#88])
- `cantus tui` 與所有 `--help` 不需要安裝 `serve` extra；`cantus serve` 缺少 `fastapi` 或 `pydantic-settings` 時會提示安裝。`textual`、`uvicorn`、`fastapi` 或 `pydantic-settings` 已安裝但損壞時，會顯示它自己的錯誤，不再誤報為沒有安裝（registry 或 channel 模組自己匯入 `cantus.serve` 時除外）。([#93])
- `cantus tui`：server 傳來形狀不對的值時顯示 `?`，程式不會因此結束；重複的 session id 各佔一列；Dashboard 的 Health pane 會指出是哪個 endpoint 失敗與原因，兩個 endpoint 都沒回應時才顯示 `server unreachable`；Inspector 會顯示被拒絕的原因；`session_counts`、`max_queue_depth`、`active_tool_names` 遇到格式不正確的項目會略過，不再丟出例外。([#96])

### 📌 已知行為 (Known behaviour)

這兩項在 0.7.0 就有，這一版沒有改變：

- 在 Colab 上以 `mount_drive_and_load` 載入的 4-bit Gemma E2B，預設 prompt 路徑在每一次有紀錄的執行裡都沒有輸出（OQ-015）；0.7.1 沒有在 Colab 上跑過，行為相同是推論。見「[常見錯誤](docs/site/zh-tw/cookbook/errors.md)」第 8 節。
- 經由 HTTP 呼叫 tool 時，不會執行 `validate_args`、`pre_hook` 與 `post_hook`；只有 `Agent` 呼叫 tool 時才會執行（OQ-019）。

### 🔒 安全性 (Security)

這一版修掉 0.7.0 列為已知、尚未修正的四項：

- **C2**（瀏覽器網頁可以執行 tool）：由 `Host`、`Origin` 與只收 JSON 的檢查，擋下會執行 tool 的跨站請求與 DNS rebinding。這些檢查不能取代 auth：能自訂標頭的程式與同一台機器上的其他使用者不受它們限制，所以連 loopback 也建議開 bearer。跨站的 `GET` 可以不帶 `Origin`，這時不會被擋，所以不要讓自己加的 `GET` 路由改動任何東西。抵達這台機器其他 IP 位址的請求不經過 `Host` 與 `Origin` 檢查：開了 auth 時靠 auth 擋；用 opt-out 時沒有 auth 可以依靠，DNS rebinding 的網頁可以執行每個 tool。([#87], [#88], [#90])
- **OQ-017**（沒開 auth 也能綁定非 loopback 的 host）：改為拒絕啟動，見上方。([#87])
- **OQ-018**（開了 auth 之後文件路由仍然公開）：文件路由改為需要憑證。([#91])
- **OQ-020**（`cantus tui` 把 server 的字串當成 Textual markup）：改以純文字顯示，控制字元與看不見的格式字元會跳脫。([#96])
- 如果在建立 app 之後把 token 清空，伺服器不再接受空的憑證。([#88])

已知、這一版尚未修正：

- **`cantus tui` 可能在當掉時把 token 與密碼印在終端機上**（0.7.0 也有）：`cantus tui` 建不起 HTTP client 時，會在啟動時當掉，結束狀態是 0，錯誤畫面會印出 `--url` 的內容，包括寫在裡面的密碼；用了 `--auth-mode` 時（`bearer` 與 `api-key` 都一樣），還會印出 token。proxy 網址裡有密碼、而網址本身無效時（實測過的是 port 不是數字與 IP 位址無效），那個密碼也會印出來，沒用 `--auth-mode` 也一樣。
  - 已知的原因有三類：`--url` 的 IP 位址無效或 port 不是數字，例如 `http://192.168.1.500:8765` 或 `http://localhost:abc`；token 含有非 ASCII 字元；環境裡的 proxy 或 TLS 設定有問題。最後一類實測過的例子有：`ALL_PROXY`、`HTTP_PROXY` 或 `HTTPS_PROXY`（小寫的變數名稱也算）指向 SOCKS proxy 而沒有安裝 `socksio`、使用不支援的 scheme（例如 `socks4://`）或無效的 port；`NO_PROXY` 是 `localhost,fe80::/10` 這樣的值；`SSL_CERT_FILE` 指向不存在或不是憑證的檔案。Windows 的系統 proxy 設定可能有同樣的效果，沒有實測。
  - 修正排在 0.7.1 之後的版本。在那之前，請確認 `--url` 正確，使用只含 ASCII 字元的 token，並在執行 `cantus tui` 前做三件事：取消有問題的 proxy 變數（大小寫兩種名稱都要取消），把 `NO_PROXY` 與 `no_proxy` 都設成 `localhost,127.0.0.1`（指令見「可能把 token 送給 proxy」那一項；連別台電腦時，兩個值都要再加上 `--url` 裡的主機，IPv6 位址不加方括號），改正或取消有問題的 `SSL_CERT_FILE`。只設 `NO_PROXY` 不夠，有問題的 proxy 變數還在時仍會當掉。把 proxy 換成能用的，或為 `socks5://` 安裝 `socksio`，都能避免當掉，但 token 可能因此送給那個 proxy。
  - 只要 `cantus tui` 當掉，不論在啟動時還是執行中，都當作 token、`--url` 裡的密碼與 proxy 網址裡的密碼已經顯示過：請換掉，也不要分享那個畫面。
- **`cantus tui` 可能把 token 送給 proxy，或電腦上別的程式**（0.7.0 也有）：`--url` 是 `http://` 開頭、而請求帶著憑證時（用了 `--auth-mode`，或 `--url` 裡寫了帳號與密碼），有三種情況：
  - 有設定 proxy 時，請求會連同憑證送到那個 proxy，連自己電腦上的 server 也一樣。`HTTP_PROXY` 與 `ALL_PROXY`（小寫的名稱也算）都會這樣；環境裡沒有任何 proxy 變數、連 `NO_PROXY` 也沒有時，改用 macOS 的系統 proxy 設定，結果相同（以模擬的系統設定測得；Windows 沒有實測）。連 `https://` 的 server 時，實測中只轉送連線、不解密的 proxy 沒有收到 token。
  - `--url` 寫 `localhost` 時，會先試 IPv6 位址 `::1`（在 macOS 上實測）；電腦上別的程式在 `[::1]` 的同一個 port 上監聽時，收到憑證的是它。
  - server 停止之後，還開著的 `cantus tui` 會繼續定時送出帶憑證的請求；這時別的程式佔用同一個 port，就會收到憑證。請先結束 `cantus tui` 再停止 server；跟別人共用電腦時，重新啟動 server 請換一個 token。
  - 連自己電腦上的 server 時，請在 `--url` 寫 `http://127.0.0.1:8765`，並先在同一個終端機執行 `export NO_PROXY=localhost,127.0.0.1 no_proxy=localhost,127.0.0.1`（bash 或 zsh）；PowerShell 用 `$env:NO_PROXY = "localhost,127.0.0.1"`，cmd 用 `set NO_PROXY=localhost,127.0.0.1`，這兩種沒有在 Windows 上實測。bash 與 zsh 要設兩個名稱，因為環境裡已有小寫的 `no_proxy` 時以它為準。這會取代原本的值，但只影響這個終端機；不要把原本的值接在後面，因為像 `fe80::/10` 或 `[::1]` 這樣的項目會讓 `cantus tui` 當掉。
  - 只取消 proxy 變數不夠，因為系統的 proxy 設定可能接著生效。`NO_PROXY` 要列出 `--url` 裡寫的那個主機：只寫 `localhost` 擋不住 `http://127.0.0.1`，連別台電腦的 server 時，`NO_PROXY` 與 `no_proxy` 也都要加上那個主機（IPv6 位址不加方括號）。
  - 如果曾在這樣的環境裡執行過 `cantus tui`，請換一個 token；`--url` 裡寫了密碼的話，也要換掉。
- **連到故障或不可信的 server 時，`cantus tui` 可能結束或沒有反應**（0.7.0 也有）：
  - 直接結束，結束狀態是 0：server（或中間的 proxy）回應轉址，而 `Location` 是某些無效的值，例如 `about:blank` 或 `http://xn--a/`；或 TLS 連線建立後收到損毀的資料。用 `--auth-mode api-key` 時，其中有的轉址（例如 `//xn--a/`）會讓錯誤畫面印出 API key：請換一個 key，也不要分享那個畫面。實測的這些情況裡，`bearer` 的 token 沒有被印出來。
  - 對按鍵沒有反應，連 `q` 也一樣：收到解壓縮後很大的回應，或 server 把回應傳得很慢時，可能持續很久，沒有時間上限。這時請關掉那個終端機視窗，或從別處結束該行程。
  - 修正排在 0.7.1 之後的版本；在那之前，請只連到自己信任的 server。如果一定要連到不完全信任、又需要認證的 server，請用 `bearer`（server 的 `auth_mode` 也要是 `bearer`），不要用 `api-key`：上面那種轉址在 `bearer` 下沒有印出憑證。那個 server 仍然會收到憑證，所以不要用別處也在用的 token。改用 `bearer` 只避開這一種情況；因為建不起 HTTP client 而當掉時，兩種模式都會印出憑證；把 token 送給 proxy 或別的程式的情況，兩種模式也都有。
- **`cantus tui` 不會遮住 server 回應裡的憑證**：server 可以把收到的 token 或 API key 寫進回應，改用 `bearer` 也一樣。server 送來的文字欄位幾乎都會以純文字顯示，不會遮住其中的憑證，例如 server 版本、認證模式、tool 名稱與說明、channel 名稱、run 的來源與步驟、需要憑證的路徑清單（0.7.0 也有），以及拒絕請求的原因，例如 `401` 的說明（這一版新增）。連到不完全信任的 server 時，請不要分享畫面；憑證出現在畫面上而且可能被別人看到時，請換掉。如果那是別人的 server 給你的憑證，請對方更換。如果你把自己 server 的憑證送到了別人的 server（例如同一個終端機裡設好的 token），不論有沒有顯示出來，都要換掉，因為對方已經收到了。
- **`h11` 0.16.0**：不需要 token，一個格式不正確的請求就能讓 `cantus serve` 停住幾秒到十幾秒，標頭更長時可能更久（0.7.0 也有）。`h11` 是 uvicorn 用來解析 HTTP 的套件；環境裡 `httptools` 與 `zttp` 都沒有時，用的就是它，`serve` extra 不會安裝那兩個套件。某種很長的無效標頭會讓它解析很久，而且發生在 cantus 檢查來源與憑證之前，所以開 auth 擋不住，也不會留下 `refused` 紀錄，只有 uvicorn 的 `Invalid HTTP request received.`（其他無效的請求也會印出這一行）。這段時間所有人的請求都要等，重複送就會停得更久；停止送之後，server 會自己恢復。
  - 在同一台 Mac 上以 uvicorn 0.58.0 實測：3 萬個字元的標頭約停 3 秒，6 萬個約停 14 秒。
  - 停住和下面的記憶體問題，防範方法一樣：只綁 `127.0.0.1` 而且前面沒有 tunnel 或 proxy 時，其他電腦送不到這裡說的請求，同一台電腦上的其他使用者仍然送得到。不要把 port 開放給不信任的網路。`cantus serve` 沒有可以限制它的設定；經過 Cloudflare Tunnel 或其他 proxy 時會不會發生沒有實測，所以開 tunnel 時請當作可能發生，用完就關掉。
  - 在 Chromium 裡沒有找到讓網頁造成停住的方法，但試的寫法不多，不能當成保證。網頁能不能造成下面的記憶體問題，沒有試過。
  - 在 Linux 上只單獨測過 `h11`，同樣會停住，時間差不多：3 萬個字元約 4 秒，6 萬個約 12 秒；整個 server 沒有在 Linux 上測過。
  - 關於停住，沒有實測的還有：從別台電腦送、超過 6 萬個字元、Windows、其他瀏覽器、其他版本的 uvicorn 與 `h11`（不要假設降版能避開），以及換用別的 HTTP 解析套件。
  - **記憶體**（0.7.0 也有）：有人送出大量請求，而且每個請求的標頭都很長時，可能讓 `cantus serve` 佔用大量記憶體；同樣不需要 token，開 auth 也擋不住。在 macOS 上以 uvicorn 0.56.0 與 0.58.0 從本機實測：較小的一組請求讓它從約 70 MB 增加到約 600 MB；數量更多、標頭更長的一組讓它最高用到約 2 GB，把系統壓縮起來的記憶體也算進去則是 2.5 到 2.7 GB。停止送之後，有時 30 秒內就降回來，有時 30 秒後仍佔著數百 MB。這期間其他請求沒有明顯變慢。
  - 記憶體的問題在 Linux 上只測過一種環境（一個 Debian container，用 uvicorn 0.56.0 與同一版 `h11`，但不是 `cantus serve` 本身）：送較小的那一組請求，記憶體沒有明顯增加；較大的那一組沒有在 Linux 上試過。其他 Linux 環境與 Windows 沒有實測，請當作可能發生。真實網路、tunnel、proxy，以及記憶體不夠用時會怎樣，也沒有實測。
  - 停住的問題已經有人向上游提出修正，但還沒有合入（[python-hyper/h11#233](https://github.com/python-hyper/h11/pull/233)），也還沒有修正版；它對記憶體的問題有沒有效果，沒有實測。
- **LINE 與 Discord channel 沒有限制 webhook 請求的大小**（0.7.0 也有）：掛了其中一個時，server 會先收完整個請求才檢查簽章，所以沒有憑證的人送很大的請求，就能讓它佔用大量記憶體，開 auth 擋不住。在 macOS 上開著 `bearer` 實測，一個 150 MiB、簽章無效的請求被拒絕（`401`），但 server 的記憶體從約 50 MB 增加到約 360 MB；Discord 的請求帶著格式正確但錯誤的簽章時到約 810 MB。你瀏覽器裡的網頁也可能送得出這種請求（推論，沒有在瀏覽器裡實測）。Telegram 先比對 secret 才讀內容，不知道 secret 的人做不到。同時送多個請求時，用量可能會累加（推論）。修正排在 0.7.1 之後的版本；在那之前，沒有用到的 channel 不要掛，tunnel 用完就關掉。關掉 tunnel 擋不住同一台電腦上的程式與網頁，所以不用 server 時也請停掉它。
- **Discord channel 遇到 token 或 intent 設定錯誤時會一直重試**（0.7.0 也有）：bot token 錯誤（`4004`）或沒有開啟 MESSAGE CONTENT INTENT（`4014`）時，`cantus serve` 會一直重連，最後大約每分鐘一次，約 17 小時就會送出 1000 次 IDENTIFY（bot 連上 Discord 時的登入請求）；Discord 的文件說，24 小時內達到這個次數會重設 bot token（token 錯誤的連線算不算在內，文件沒有寫）。在 log 裡看到這兩個代碼時，請停掉 server，改正原因再啟動。另外，重連的計數不會歸零：同一次啟動累計斷線或連不上 1025 次之後（正常運作時的斷線也算），bot 會停止重連並保持離線，要重新啟動 server 才會恢復。重連的行為以模擬的 gateway 實測，沒有連到 Discord；約 17 小時是由每次重試的等待時間算出來的，沒有真的等那麼久。修正排在 0.7.1 之後的版本。
- **`orjson` 3.13.0**：`PYSEC-2026-4403`、`PYSEC-2026-4404`、`PYSEC-2026-4405`、`PYSEC-2026-4406`，上游還沒有修正版。問題包括輸出 JSON 時的 heap overflow，以及讀取 JSON 時 key 可能被換成另一個。2026-12-23 新安裝時會裝到它的，是 `openhands` extra，以及和 `google`、`providers` 或 `all` 一起安裝的 `langchain` extra；在 Python 3.10 上，單獨安裝 `langchain` extra 也會。`dspy` extra 從 dspy 3.5.1 起不再帶入它，先前裝了 3.5.0 的環境可能還有。cantus 自己不匯入 `orjson`，`cantus serve` 也不使用它。已知會用到它的情況有：執行 dspy 3.5.0 的模組、開啟 LangSmith tracing、OpenHands 開啟 observability，以及執行 LiteLLM proxy。專案沒有限制它的版本，只在 supply-chain audit 裡認列這四筆，版本一變就會重新檢查。([#89])
- **`pillow` 13.0.0**：`CVE-2026-137940`，以 `ImageMath` 處理不可信的圖片可能讓行程當掉，上游預計在 13.1.0 修正。會裝到它的是 `runtime`、`all`、`huggingface` 與 `openhands` extra。cantus 自己不匯入 `pillow`；專案同樣在 audit 裡認列這一筆，版本一變就會重新檢查。([#95])
- **`langchain-core` 0.3.86 與 `langsmith` 0.8.5**（0.7.0 的安裝條件相同）：都已經有修正版，但 cantus 的版本條件讓你裝不到。
  - `langchain` extra 會裝 `langchain-core` 0.3.86：`PYSEC-2026-2193`（載入不可信的 prompt 設定時可能讀到別的檔案，1.2.22 修正）與 `PYSEC-2026-2562`（計算圖片 token 時的 SSRF，1.2.11 修正）。cantus 限制 `langchain-core<1`。
  - `langchain` 和 `google`、`providers` 或 `all` 一起安裝時，會裝 `langsmith` 0.8.5：`GHSA-f4xh-w4cj-qxq8`（可能讀到 server 上的檔案，0.8.18 修正）。原因是 cantus 限制 `google-genai<1`。
  - cantus 的 LangChain adapter 只匯入 `BaseTool`，沒有找到它會用到這些功能的地方；你自己的程式用到時才會受影響。之後要不要放寬版本條件，還沒有決定。
- **Python 3.10**：有些相依套件的修正版需要 Python 3.11 以上，所以在 3.10 上裝到的是有已知弱點的舊版，請改用 3.11 以上。2026-12-23 查到的有 `pillow` 12.3.0（44 筆，上游評為 critical 的 5 筆、high 的 24 筆）、`filelock` 4.1.0（44 筆）與 `transformers` 5.20.2（`CVE-2026-145808`），會裝到其中至少一個的是 `runtime`、`all`、`huggingface`、`memory` 與 `mlx`（只在 Apple Silicon 的 Mac 上有作用）extra；`langchain` extra 的情況見上面 `orjson` 與 `langchain-core` 兩項。`pillow` 的這 44 筆裡，有一筆在 13.0.0 也還沒修正（見上面 `pillow` 那項）。只裝 `serve`、`tui`、`mcp`、`dspy` 或 `providers` 時沒有查到。專案的 supply-chain audit 只檢查 Python 3.12，不涵蓋 3.10。

## ✨ [0.7.0] - 2026-11-29

> Skill 改名為 Tool：`@skill` 改為 `@tool`、`Skill` 改為 `Tool`，建議以 `Agent(model, tools=[...])` 明確把工具交給 agent。舊名稱在別名過渡期（alias period）內仍可用：Python 的舊名稱會發出 `CantusDeprecationWarning`，舊的 HTTP 路由則以 `Deprecation`／`Link` header 與 server log 提示，之後的版本移除。沒給 `tools=` 的 agent 在過渡期內仍會退回全域 registry。另有一批沒有 alias 的變更，完整清單與修改前後的程式碼見 [`MIGRATION_v0.6.0_to_v0.7.0.md`](docs/migrations/MIGRATION_v0.6.0_to_v0.7.0.md)。

### 💥 Breaking Changes

以下變更沒有 alias，主要包括（完整清單見遷移指南的 X、K、I、A 各節）：

- **事件與 registry 的值**：事件類別名稱在 `type(e).__name__`、`repr`、`asdict` 與 `__match_args__` 中改為 `CallToolAction`／`ToolObservation`，欄位改為 `tool_name`；`Registry.KINDS` 改為 `("tool",)`，`spec_for_llm()` 序列化後的 key 改為 `"tool"`；v0.6 pickle 的事件不再支援還原。([#58], [#60])
- **模型與錯誤文字**：模型看到的 `error_type` 由 `unknown_skill` 改為 `unknown_tool`，解析與 dispatch 的文字、`@debug` 與 hook 標籤、registry 的錯誤訊息都改稱 Tool；比對這些文字的程式要更新。([#58], [#60], [#61], [#65])
- **`cantus serve` 與 TUI**：introspection 的值改用 `tool`／`tool:<name>`，snapshot 新增 `tools` 欄位；`tools` 成為保留的 dashboard 名稱；TUI 分頁改為 `Tools`，Textual CSS 寫 `SkillsPane` 的規則不再套用。寫給 `/skills` 路徑的 proxy、WAF 或 deny-list 規則要擴充到 `/tools`、`/tools/*` 與 `/introspection/tools`，過渡期內寫給 `/tools` 的規則也要涵蓋舊路徑。([#63], [#64])
- **覆寫與名稱**：`Agent._dispatch_skill` 改為 `_dispatch_tool` 且沒有 shim，仍定義 `_dispatch_skill` 的子類別在定義時就丟出 `TypeError`；`Agent` 的 dataclass 欄位改為 `model, tools, soul`；`from cantus import *` 不再帶入 `Skill`、`CallSkillAction`、`SkillObservation`；模組為了自己使用而匯入的舊名稱（例如 `cantus.protocols.debug.Skill`、`cantus.core.agent.get_registry`）已移除；`cantus.adapters.huggingface.Tool` 現在是 cantus 的 `Tool`，不再是 smolagents 的類別。([#57]–[#62])
- **警告升級為錯誤**：在 `-W error::DeprecationWarning` 或 pytest `filterwarnings = error` 下，使用舊名稱會丟出例外；v0.6 的舊名稱不會警告。([#58])

### ✨ 新增 (Added)

- **Tool API**：`Tool`、`@tool`、`register_tool(fn, registry=...)`、`Registry(tools=[...])`、`Agent(model, tools=[...])`；`@tool` 只建立工具、不註冊到全域 registry。([#57], [#59])
- **新名稱**：`CallToolAction`、`ToolObservation`、`cantus.serve.ToolEntry`、`collect_tools`、`ToolsPane`、`active_tool_names`、`update_tools()`、`cantus.core.registry.ToolSpecMapping`、adapter 的 `tool=`／`tools=`。([#58]–[#64])
- **`CantusDeprecationWarning`**（`DeprecationWarning` 的子類別）：每個舊名稱的警告都指名新名稱並連到遷移指南，在 Python 預設的 filter 下也會顯示。([#58])
- **`cantus serve` 的 `/tools` 路由**：`POST /tools/{name}`、`GET /tools`、`GET /introspection/tools`。([#63])
- **可執行的文件**：文件站 14 個英文頁的 Python 區塊在 CI 以 scripted model 逐頁執行並比對 expected-output；新增「模型 API」與「建置 Agent」兩份 quickstart、Changelog 頁，以及 Tool 頁與遷移段落。([#37], [#50], [#68])

### 🔄 變更 (Changed)

- 模型輸出的 action key 改為 `"tool_name"`；`serve()` 與 adapter 的錯誤訊息改稱 Tool。([#61], [#62], [#63])
- 文件站全面改用 Tool API；Skill 頁改為指向 Tool 頁的 moved page。([#68], [#69])
- 根目錄的 README、`docs/quickstart-desktop.md`、`llms.txt` 與 notebook 改用 Tool API；`task_template.ipynb` 預設 pin 的版本改為 `v0.7.0`。([#71])
- `cantus serve` 的文件改為一開始就用 bearer auth：桌面版 quickstart 只綁 `127.0.0.1` 並加上 `--auth-mode bearer`，附三個作業系統都能用的 token 產生與設定方式；LINE、Telegram、Discord cookbook 同樣改用 bearer，並說明 `/channels/*` webhook 路由不受 bearer 影響、各自驗證平台簽章；serve 頁不再把 auth `none` 寫成適合教學，改建議連 loopback 也開 bearer。([#76])
- 文件與 notebook 把 OQ-015 寫成已知限制：在 Colab 上以 `mount_drive_and_load` 載入的 4-bit Gemma E2B，預設 prompt 路徑在每一次有紀錄的執行裡都沒有輸出（L4 與 T4 已驗證），換成 E4B 或加大 `max_iterations` 預期都沒有幫助（推論），修正排在之後的版本。([#75])
- `cantus.__version__` `"0.6.0"` → `"0.7.0"`；`pyproject.toml [project].version` 同步保持一致。

### 📌 已知行為 (Known behaviour)

- 經由 HTTP 呼叫 tool（`POST /tools/{name}` 與舊的 `/skills/{name}`）只執行 tool 本體，不會執行 `validate_args`、`pre_hook` 與 `post_hook`，和 v0.6 相同；只有 `Agent` 呼叫 tool 時才會執行（見遷移指南 V6、OQ-019）。([#63])
- `cantus serve` 綁定非 loopback 的 host 而 auth 是 `none` 時，不會因為 host 而另外警告或拒絕啟動；現有的兩則啟動警告只看 auth 與 introspection／dashboard 設定（OQ-017）。請照 quickstart 用 `--host 127.0.0.1` 與 `--auth-mode bearer`。([#76])

### 🧰 貢獻者 (Contributors)

- install smoke 改為驗證安裝好的 wheel：`scripts/smoke_install.sh` 成為三個作業系統共用的唯一實作，先建 sdist 再從 sdist 建 wheel、裝進暫存 venv，以 `python -I` 確認 cantus 來自 site-packages，並比對安裝的檔名與 git 追蹤的原始碼。([#77], [#78])

### ⚠️ 棄用 (Deprecated)

- `Skill`、`@skill`、`register_skill()`、`get_registry()`、`Agent(registry=...)`、registry kind `"skill"`、`CallSkillAction`、`SkillObservation`、`skill_name`、`SkillEntry`、`collect_skills`、`SkillsPane`、`active_skill_names`、`update_skills()`、adapter 的 `skill=`／`skills=` 與模型輸出的 `"skill_name"` key；沒給 `tools=` 的 `Agent`，以及沒給 `registry=` 的 `build_schema()`／`parse_tool_call()`，在全域 registry 已有工具時也會警告（W1–W18）。舊的 HTTP 路由 `/skills/{name}`、`/skills`、`/introspection/skills` 仍可用，回應帶 `Deprecation` 與 `Link` header，第一次使用時記一筆 server log。在之後的版本移除。([#58]–[#64])

### 🔒 安全性 (Security)

- `openhands` extra 的 supply-chain audit：#49 曾暫時認列上游經 browser-use 鎖定的 pillow 12.3.0（42 筆 advisory）；之後這個 extra 解析到已修正的 pillow 13.0.0，認列在 #71 移除，audit 不再豁免任何 pillow advisory。另移除 11 筆已比對不到任何套件的 litellm 豁免，對使用者沒有影響。([#44], [#49], [#71])
- 已知、尚未修正（C2）：在預設的 auth `none` 下，`cantus serve` 不檢查 `Origin` 與 `Host`，也接受 `text/plain` 的 JSON body。以 TestClient 在程式內實測過，帶外站 `Origin`、`Content-Type: text/plain` 的請求會執行 tool；瀏覽器裡的網頁能送出這種請求是推論，沒有在瀏覽器實測。因為也不檢查 `Host`，網頁還可能經由 DNS rebinding 讀到回應，包括 introspection 與 tool 的結果（推論，沒有實測）。緩解（已實測）：連 loopback 也用 `--auth-mode bearer` 啟動，沒有 token 的請求在 tool 執行前就回 401；bearer 保護 tool 與 introspection 路由，但不保護文件路由（見下一條 OQ-018）。是否修正由下一個碰到 `cantus serve` 的 epic 在 stage 1 決定。([#76])
- 已知、尚未修正（OQ-018）：開啟 `bearer` 或 `api-key` 之後，`/docs`、`/openapi.json` 與 `/redoc` 仍然公開，會列出每個 tool 的名稱、說明與參數。不需要時可用 `Settings(docs_url=None, openapi_url=None, redoc_url=None)` 關閉；在 bash 裡也可以把 `CANTUS_SERVE_DOCS_URL`、`CANTUS_SERVE_OPENAPI_URL`、`CANTUS_SERVE_REDOC_URL` 設成空值（PowerShell 與 cmd 的寫法未驗證），見 serve 頁的「文件路由仍然公開」一節。([#76])
- 已知、尚未修正（OQ-020，v0.6.0 就已存在）：`cantus tui` 會把來自 server 的字串當成 Textual markup 顯示。能呼叫 tool 路由的 HTTP client 可以在引數的 key 裡放入 markup，Inspector 顯示後，正在執行的 TUI 可能因 `MarkupError` 而結束，或顯示被偽造的 trace；注入的 markup 也能形成一個連結，操作者點擊後會執行 TUI 的 action（讀 Textual 8.2.7 原始碼驗證）。這筆紀錄留在 session 清單裡時，TUI 每次重啟都可能再結束（推論）。server 回傳的 tool 名稱與說明也以同樣方式進入 Tools 分頁。server 本身不受影響。緩解：用 `--auth-mode bearer` 限制誰能經由 tool 路由植入這種 key；`cantus tui` 只連到自己信任的 server，因為 bearer 擋不住惡意的 server。

## ✨ [0.6.0] - 2026-09-06

> Era 3 桌面本機 LLM 里程碑：`mlx`（Apple Silicon in-process）與 `omlx`（本機 OpenAI-compatible MLX 伺服器）兩個 provider、huggingface adapter 移植到 `smolagents.Tool`、channel 層 base-exception 政策、四道 CI 閘門（lint／strict typing／supply-chain／dev-path）、VitePress 雙語文件站，以及 Gate D 稽核硬化。從上一個 PyPI release v0.5.0 單步升級；一處契約層 breaking（詳見下方）。完整升版說明見 [`MIGRATION_v0.5.0_to_v0.6.0.md`](docs/migrations/MIGRATION_v0.5.0_to_v0.6.0.md)。

### 💥 Breaking Changes

- **`cantus.adapters.expose_as_hf_tool` / `import_hf_tool` 改對準 `smolagents.Tool`**：`transformers.Tool` 自 transformers 4.53.0 起已被上游移除，`huggingface` extra 原本釘的 `transformers>=4.40,<5` 解析到的版本沒有它，因此 v0.5.0 的這個 adapter 在任何可安裝版本上都無法 import。現在 `expose_as_hf_tool` 回傳 `smolagents.Tool`、`import_hf_tool` 只接受 `smolagents.Tool`（含 `@smolagents.tool` 產生的實例），`TypeError` 字面值改為 `import_hf_tool expects smolagents.Tool`。公開函式名、extra 名稱、SDK-gate 訊息 `pip install cantus[huggingface]`、`huggingface_handshake_failed` / `huggingface_remote_error` 命名全部保留。([#33])
  遷移方式：`pip install 'cantus-agent[huggingface]==0.6.0'` 會裝 `smolagents>=1.26,<2` 而非 transformers；匯出的工具交給 `smolagents.CodeAgent` / `ToolCallingAgent`；匯出工具不支援 `to_dict()` / `save()` / `push_to_hub()`（動態類別無原始碼）。

### ✨ 新增 (Added)

- **`mlx/<model_id>` provider（`MLXChatModel`）**：在 Apple Silicon 上以 `mlx-lm` in-process 執行本機模型，權重於第一次 `chat` / `stream` 才載入；`supports_tool_use = False`，帶 `tools` 呼叫會以 `NotImplementedError` 明確拒絕。`pip install 'cantus-agent[mlx]'`，extra 帶 `darwin` / `arm64` 平台 marker，其他平台的 ImportError 會指名這個限制。([#20])
- **`omlx/<model>` provider（`OmlxChatModel`）**：對本機 OpenAI-compatible MLX 伺服器（omlx、mlx-omni-server）的 client，`base_url` 必填無預設；伺服器不驗證身分，未給 `api_key` 時送出 sentinel 憑證 `omlx`，且 `api_key=""` 不再落回 `OPENAI_API_KEY`。走既有 `openai` extra（`omlx` 為其文件性別名）。([#21])
- **`mlx` 與 `huggingface` extras 可同時安裝**：`huggingface` 不再釘 transformers `<5`，`[tool.uv].conflicts` 中兩者的互斥條目移除。([#33])
- **VitePress 雙語文件站**：`docs/site/`（English）與 `docs/site/zh-tw/`（繁體中文（台灣））各 25 頁，`npm run docs:build` 建置；互動式手冊 `docs/interactive/` 鏡射到站內 `/interactive/`；NotebookLM 語料由 `npm run docs:api` 產生到 `docs/api/`，CI 驗證已提交語料與站內來源同步。舊的 `docs/*.md` 頁縮為轉址 stub。([#22], [#23], [#24], [#25])
- **CI 閘門**：`ruff check`（明確宣告規則集）與 `mypy cantus`（`strict = true`）成為獨立 lint job；`supply-chain.yml` 對 `main` / `mlx` / `openhands` 三個 install group 跑 `pip-audit`；`repo-hygiene.yml` 執行 `scripts/check_no_dev_paths.sh` 並附 pre-commit hook；所有 workflow 明確宣告 `permissions: contents: read`（release 另有 OIDC 的 `id-token: write`）。`tests/test_guardrail_config.py` 斷言這些閘門存在且行為與文件宣稱一致。([#28], [#32], [#35])
- **決策與詞彙紀錄**：`docs/adr/0001`（supply-chain 稽核在 CI 執行）、`docs/adr/0002`（base-exception guard 不設豁免清單）；`CONTEXT.md` 詞彙表與 `.proj.tickets/` 版控 issue tracker。

### 🔄 變更 (Changed)

- **channel 層 base-exception 政策**：production 程式碼不再吞掉 `asyncio.CancelledError` / `KeyboardInterrupt` / `SystemExit`。`GoogleChatPubSubChannel.connect()` 被自家 `disconnect()` 取消時乾淨返回，其他來源的取消則 re-raise；一般 `Exception` 的 nack / best-effort close / reconnect backoff 行為不變。跨碼庫 AST guard 鎖住此政策。若你 await channel task 並依賴取消被吸收，現在它會浮上來。([#31])
- 16 份 `MIGRATION_*.md` 從 repo 根目錄搬入 `docs/migrations/`；README 升版指南連結補齊 16 版並改用動態 PyPI badge。([#17], [#18], [#19])
- `cantus.__version__` `"0.5.0"` → `"0.6.0"`；`pyproject.toml [project].version` 同步保持一致。

### 🐛 修復 (Fixed)

- **第三方稽核找到的 15 條文件↔程式碼 drift**：README ×2 的 `result.final_answer`（`AgentState` 無此屬性，改讀 `state.stream[-1]`）、desktop quickstart 把 `ChatModel` 直接餵給 `Agent`（須以 `ChatModelAsHandle` 包裝）、provider 頁從空的 `cantus.model` 匯入、`llms.txt` 停在 v0.1.3 的五 protocol API、`docs/README.md` 四個死連結、Memory 清單漏列 `MarkdownMemory` / `AutoMemory`、安裝名 `cantus[...]` 與 `cantus-agent[...]` 混用等；同時修掉 `mypy cantus` 的 5 個 strict errors。([#32])
- Notebooks 修至現行 v0.5.0 API（`result.final_answer`、`snapshot_download` 的 `local_dir_use_symlinks`、套件改名 `cantus-agent`）。
- **Gate D 稽核 M1–M4**：`expose_as_hf_tool` 的 `forward` 不再以 `exec` 從 property 名產生原始碼，改為閉包加合成 `inspect.Signature`，property 名為 `type` / `print` 等內建名稱不再於呼叫時崩潰；`MLXChatModel(model_id, **kwargs)` 的 `kwargs` 現在真的轉交 `mlx_lm.load`（先前靜默丟棄）；`MLXChatModel.stream(..., tools=[...])` 的拒絕改在呼叫當下而非第一次迭代。([#35])

### 🔒 安全性 (Security)

- supply-chain 承認清單 20 → 15 條：transformers 的 5 條公告（含 CVE-2026-9856）隨 smolagents 移植消失；剩餘 15 條全屬 `dspy` / `langchain` / `openhands` 重型 extras，追蹤於 `.proj.tickets/pending/supply-chain-backlog/01`。([#33])
- Gate D 對 v0.5.0 → v0.6.0 整包稽核：0 Critical / 6 Medium / 5 Low，四條 Medium 已在本版修復（見上方 Fixed），其餘一條 Medium（omlx `base_url` 非 loopback 守門，屬公開行為變更）與五條 Low 各開一張票於 `.proj.tickets/todo/gate-d-audit-followup/`。([#35])

## ✨ [0.5.0] - 2026-05-30

> C-series 教學就緒里程碑：唯讀 runtime introspection API + `cantus tui` 五分頁終端機儀表板 + Gate C 安全性硬化，全程向下相容（additive + 兩處行為收緊）。從上一個 PyPI release v0.4.7 單步升級。完整升版說明見 [`MIGRATION_v0.4.7_to_v0.5.0.md`](docs/migrations/MIGRATION_v0.4.7_to_v0.5.0.md)。

### ✨ 新增 (Added)

- **唯讀 runtime introspection API**：新增 `/introspection` 端點群（`skills` / `sessions` / `permissions` / `queues` / `workflows/{run_id}` / `dataflow`，外加 roll-up `GET /introspection`），含 6 個 Pydantic 唯讀 read-model、從現有 runtime 物件投影 snapshot 的 collector，以及輕量唯讀 `SessionTracker`（每處理一次 skill 端點呼叫記一筆）。`cantus.config.Settings` 新增 `introspection` 與 `introspection_requires_auth` 兩個旗標，鏡像既有的 `dashboard` / `dashboard_requires_auth` 閘門。全部唯讀（無 POST/PUT/DELETE），不改 agent 執行流程。([#13])
- **`cantus tui` 終端機儀表板**：新增 `cantus tui` CLI 子指令——獨立的 Textual client，連到另一個 process 執行中的 serve、依固定間隔輪詢唯讀 introspection 端點並繪製儀表板；auth header 由環境變數帶入且絕不外洩 token、server 不可達時優雅降級而非崩潰、且只發出 GET 請求（唯讀）。([#14])
- **`cantus tui` 五分頁介面**：將 TUI 重構為 Textual `TabbedContent` 五分頁（Dashboard / Skills / Permissions / Dataflow / Inspector），數字鍵 1–5 切頁、保留 `r` / `p` / `q`。新增 Skills 面板（列出註冊技能 name / description / args 並標記目前有 running session 的技能）、Permissions 面板（顯示 `auth_mode`、`dashboard_requires_auth`、`introspection_requires_auth`、`gated_routes`，絕不顯示 token）、Dataflow 面板（元件拓樸鄰接清單），並把 run drill-down 升級為 Inspector 面板呈現完整時間軸 trace。([#15])
- **新增 `tui` optional-dependency extra**（`textual`，含 Rich；`httpx` 自帶以支援僅安裝 client 的情境）：`pip install 'cantus-agent[tui]'`。([#14])
- **文件**：新增 `docs/tui.md`（`cantus tui` 操作說明、五分頁鍵位、三種 auth 模式、token 為敏感值勿外洩的標註）；`docs/protocols/serve.md` 新增「Introspection endpoints」段；`docs/quickstart-desktop.md` 新增「Inspect with `cantus tui`」段。([#16])

### 🐛 修復 (Fixed)

- 修正 skill-invoke 端點未記錄 EventStream，導致 workflow drill-down 對 skill run 永遠回 404、無資料可看。現在每次 skill 呼叫會記錄一個含 `CallSkillAction` + `SkillObservation`（例外則 `ToolErrorObservation`）的有序執行軌跡，使 workflow 端點對 skill run 回傳有序步驟、`sessions` 的 `event_count` 反映實際已記錄事件數。不新增端點、不改 JSON 形狀。([#14])

### 🔒 安全性 (Security)

- **(Gate C S1，Critical) Introspection workflow-trace 去敏感化**：`GET /introspection/workflows/{run_id}` 與 TUI Inspector 的步驟摘要不再以 `repr(event)` 輸出，改為結構化、不攜帶值的摘要——`CallSkillAction` 僅投影 skill 名稱與**引數鍵名**（不含引數值）、`SkillObservation` 僅投影 skill 名稱與**結果型別名稱**（不含結果值）、`ToolErrorObservation` 僅投影例外型別名稱（不含原始訊息）。在「預設 serve + Cloudflare Tunnel」這個 quickstart 教學情境下，避免含 secret 的執行軌跡外洩到公網。步驟型別與順序維持不變；新增洩漏迴歸測試鎖住此契約。([#16])
- **(Gate C S2，High) Auth config-cliff 防呆**：當 `auth_mode=none` 且 `introspection` 啟用時，`cantus.serve()` 於 app 建構期 emit 一則 startup 警告，明示 `/introspection` 目前無需認證即可存取；並文件化「`auth_mode=none` 時 `dashboard_requires_auth` 與 `introspection_requires_auth` 均被忽略」的互動。另補 (S4，Medium) auth-gating 迴歸測試，鎖住 workflow 端點在 `auth_mode=bearer` + `introspection_requires_auth=true` 時無 token 回 401、帶正確 token 回 200。([#16])

### 🔄 變更 (Changed)

- CI：GitHub Actions 升級至支援 Node 24 的最新 major（Node 20 汰換前）。([#12])
- `cantus.__version__` `"0.4.7"` → `"0.5.0"`；`pyproject.toml [project].version` 同步保持一致。

## [0.4.7] - 2026-05-28 — cantus-channel-gateway-pubsub + Gate B audit hardening

**B-series third (and final) MINOR release.** ✨ Ships the new `cantus-channel-gateway-pubsub` capability: Google Chat over Cloud Pub/Sub streaming pull (inbound) plus the Chat REST API outbound path, in a fully ADDITIVE manner that leaves the v0.4.0–v0.4.6 default surface byte-identical. HTTPS-webhook + RS256 JWT for Google Chat is **permanently out of scope** — the Pub/Sub pull path lets a school laptop behind NAT receive Chat events without any tunnel. See [`MIGRATION_v0.4.6_to_v0.4.7.md`](docs/migrations/MIGRATION_v0.4.6_to_v0.4.7.md) for the full upgrade note.

### Added

- ✨ `cantus.serve.channels.googlechat.GoogleChatPubSubChannel` — implements `RealtimeChannel` **ONLY** (not `WebhookChannel`; Pub/Sub pull is the sole inbound transport, no HTTP route to mount). Constructor: `GoogleChatPubSubChannel(credentials_path=None, subscription=None, space=None, *, queue_maxlen=None, settings=None)`. Resolution chain for each value: constructor arg → `settings.channel_google_chat_*` → for `credentials_path` only, `GOOGLE_APPLICATION_CREDENTIALS` env (Application Default Credentials fallback). Missing any of the three after resolution raises `ValueError` with the fixed message `GoogleChatPubSubChannel requires credentials_path, subscription, and space` — no echoed input value, no leaked deployment topology.
- ✨ `async def connect(self)` opens a `google.cloud.pubsub_v1.SubscriberClient` streaming pull. Each delivered `PubsubMessage` is parsed as UTF-8 JSON → appended to the internal `deque` → acked. Malformed JSON or non-dict payload is nacked and the callback returns without raising. On streaming-pull future failure, the loop sleeps `min(60, 2 ** (attempts - 1))` seconds (so the schedule for failures 1, 2, 3 is `1, 2, 4` seconds) and reopens; after 10 consecutive failures with no intervening successful delivery, `self.last_error` is set and `connect()` returns cleanly **without raising** — matches the v0.4.6 Discord IDENTIFY ceiling exactly so cantus's lifespan task does not crash. A successful delivery resets the counter.
- ✨ `async def disconnect(self)` cancels the streaming-pull future and closes the `SubscriberClient`. Idempotent: pre-`connect()` and repeated calls are no-ops. `cantus.serve.serve(...)` lifespan invokes it before `app.state.http_client.aclose()` (same dispatch order as v0.4.6).
- ✨ `async def send(self, message)` routes by dict shape: `message.get("space") or self._default_space` chooses the target space (raises `ValueError("must carry 'space' or set Settings.channel_google_chat_space")` if both are absent). POST to `https://chat.googleapis.com/v1/spaces/{space}/messages` through the app-scoped `httpx.AsyncClient` with `Authorization: Bearer <token>`. OAuth2 access token is minted on demand via `google.oauth2.service_account.Credentials` + `google.auth.transport.requests.Request` and cached in memory with a 5-minute pre-expiry refresh window. 4xx/5xx raises `ChannelSendError(provider="google_chat", ...)`; the bearer token NEVER enters the exception string.
- ✨ `cantus.config.Settings` gains three new **plain str** fields (NOT `SecretStr` — the filesystem path is a non-sensitive location pointer, and the subscription path + space identifier are publicly-assigned Google identifiers): `channel_google_chat_credentials_path`, `channel_google_chat_subscription`, `channel_google_chat_space`. Loaded from `CANTUS_SERVE_CHANNEL_GOOGLE_CHAT_CREDENTIALS_PATH` / `_SUBSCRIPTION` / `_SPACE`. All three appear unmasked in `repr(settings)` and `model_dump_json()`.
- ✨ `cantus.serve` and `cantus.serve.channels` re-export `GoogleChatPubSubChannel` at the package level.
- ✨ `[project.optional-dependencies] serve` group adds `google-cloud-pubsub>=2.20,<3` (transitively pulls `google-auth`, `grpcio`, `protobuf`). **Second C-extension family in `cantus[serve]`** after v0.4.6 PyNaCl; prebuilt wheels cover the same matrix — Linux x86_64 / macOS arm64+x86_64 / Windows AMD64 × CPython 3.10–3.13. No new `[tool.uv].conflicts` entry needed (verified by `uv lock` against `[openhands]`).
- 📝 `docs/cookbook-google-chat-channel.md` — student-facing walkthrough covering GCP project setup, Pub/Sub API + Chat API + Workspace Events API enablement, service-account JSON download, Pub/Sub topic + subscription creation, Workspace Events subscription via REST, env-var configuration, and a manual smoke step.

### Changed

- 🔒 **Gate B audit hardening (M1–M4 + L1)** — production-readiness fixes from the post-B-series Gate B audit, all tightening existing channel contracts with **zero breaking change** to the documented surface:
  - 🔒 (**M1**) `TelegramWebhookChannel.__init__` now validates `bot_token` (`^\d+:[A-Za-z0-9_-]{20,}$`, ≤ 255 chars) and `secret_token` (`^[A-Za-z0-9_-]+$`, ≤ 256 chars) after the existing blank/missing check; malformed values raise `ValueError("telegram bot_token has invalid format")` / `("telegram secret_token has invalid format")` and the rejected value is never echoed into the message or logs.
  - 🐛 (**M2**) Discord Gateway HELLO `heartbeat_interval` is bounds-checked (`100–120000 ms`); out-of-range values raise `_ResumableError` and route through the existing reconnect + exponential backoff, preventing `heartbeat=0` CPU thrashing and multi-minute intervals that defeat the ACK-miss safety net.
  - ♻️ (**M3**) Discord DISPATCH handling is extracted into `_accept_dispatch_frame`, reifying the invariant that `self._seq` advances only from op-0 DISPATCH frames into a single call site.
  - 🐛 (**M4**) Google Chat Pub/Sub `connect()` resets the consecutive-failure counter via a new `_success_since_last_failure` flag (set after `message.ack()`, consumed in the except branch), so a single successful delivery after a failure streak makes the next failure sleep `1` second instead of continuing the geometric backoff.
  - 🔒 (**L1**) Google Chat Pub/Sub `_build_subscriber` passes `scopes=["https://www.googleapis.com/auth/pubsub"]` explicitly to `from_service_account_file`, so a misconfigured service account fails fast at `connect()`.
- 🔁 `cantus.__version__` `"0.4.6"` → `"0.4.7"`; `pyproject.toml [project].version` kept in lockstep.

### Notes

- 📦 **Single PyPI bundle.** v0.4.5 (B1) and v0.4.6 (B2) were developed and merged to `main` but never published to PyPI as standalone releases; all three B-series capabilities plus the Gate B hardening ship together in the **v0.4.7** PyPI bundle. The [0.4.5] / [0.4.6] sections below document the per-capability milestones for reference.
- 📌 All five hardening items trace to the `gate-b-audit-hardening` change archive (`openspec/changes/archive/2026-05-28-gate-b-audit-hardening/`); see `proposal.md` / `design.md` / `tasks.md` for the task-level mapping.
- 🚧 B-series ordering: v0.4.7 is B3 and closes the B series. Gate B audit (HMAC + Ed25519 + Pub/Sub IAM cross-platform secret-handling discipline) follows.
- 📦 New transitive C-extension family in the supply chain: `grpcio` (+ `protobuf`). The matrix matches PyNaCl from v0.4.6; Alpine (musllinux without wheel) remains unsupported for `cantus[serve]`.
- 🚧 Out of scope (named explicitly): Google Chat HTTPS-webhook + RS256 JWT path (permanently — Pub/Sub pull is the supported transport for cantus), multi-space outbound routing beyond `message["space"]` + Settings fallback, advanced Chat features (thread replies, cardsV2 templating), Pub/Sub publish (outbound stays on Chat REST), live-GCP CI integration tests (fake SubscriberClient + respx is the supported test path).

## [0.4.6] - 2026-05-28 — cantus-channel-gateway-realtime

**B-series second MINOR release.** ✨ Ships the new `cantus-channel-gateway-realtime` capability: Discord Gateway WebSocket bot + Ed25519-signed interactions HTTP endpoint, in a fully ADDITIVE manner that leaves the v0.4.0–v0.4.5 default surface byte-identical. Slack RTM / Mattermost / Matrix / IRC are explicitly out of scope. Google Chat ships in a later B3 release via Cloud Pub/Sub. See [`MIGRATION_v0.4.5_to_v0.4.6.md`](docs/migrations/MIGRATION_v0.4.5_to_v0.4.6.md) for the full upgrade note.

### Added

- ✨ `cantus.serve.channel.RealtimeChannel` — `@runtime_checkable` Protocol that extends `Channel` with `async def connect(self) -> None` and `async def disconnect(self) -> None`. **Sibling** of `WebhookChannel` — both extend `Channel`, neither inherits from the other. `cantus.serve.serve(...)` iterates `channels=` and for every `RealtimeChannel` member, the FastAPI `lifespan` async context manager spawns `asyncio.create_task(channel.connect())` at startup and awaits `channel.disconnect()` at shutdown before closing `app.state.http_client`.
- ✨ `cantus.serve.channels.discord.DiscordRealtimeChannel` — implements **both** `RealtimeChannel` and `WebhookChannel`. Constructor `DiscordRealtimeChannel(bot_token=None, public_key=None, application_id=None, *, intents=DEFAULT_INTENTS, queue_maxlen=None, settings=None)`. Persistent WebSocket connection to `wss://gateway.discord.gg/?v=10&encoding=json` with IDENTIFY / HEARTBEAT / RESUME / exponential reconnect backoff (`min(60, 2 ** attempts)` seconds, capped); after 10 consecutive IDENTIFY failures, sets `self.last_error` and stops reconnecting **without raising** (so it cannot crash the FastAPI lifespan). `mount(app)` registers `POST /channels/discord/interactions` with PyNaCl Ed25519 verification. `send(message)` routes by dict shape: `{"interaction": {...}}` → `POST https://discord.com/api/v10/interactions/{id}/{token}/callback`; `{"channel_id": "..."}` → `POST https://discord.com/api/v10/channels/{id}/messages` with `Authorization: Bot <bot_token>`. 4xx/5xx raises `ChannelSendError(provider="discord", ...)`.
- ✨ `cantus.serve.channels.discord.DiscordSignatureError` — `Exception` subclass with the fixed default message `"discord interaction signature verification failed"`. Constructor accepts exactly one parameter (`message: str`). MUST NOT carry the public key, bot token, request body, or signature value.
- ✨ `cantus.config.Settings` gains three new fields: `channel_discord_bot_token: SecretStr | None`, `channel_discord_public_key: SecretStr | None`, `channel_discord_application_id: str | None`. Loaded from `CANTUS_SERVE_CHANNEL_DISCORD_BOT_TOKEN` / `CANTUS_SERVE_CHANNEL_DISCORD_PUBLIC_KEY` / `CANTUS_SERVE_CHANNEL_DISCORD_APPLICATION_ID`. SecretStr fields are masked in `repr`, `model_dump_json()`, and OpenAPI; `application_id` is intentionally **not** masked (publicly-visible identifier — shows up in OAuth invite URLs).
- ✨ `cantus.serve` re-exports three new symbols at package level: `RealtimeChannel`, `DiscordRealtimeChannel`, `DiscordSignatureError`.
- ✨ `[project.optional-dependencies] serve` group adds `pynacl>=1.5,<2` (libsodium-backed Ed25519 verification — **the first C-extension dependency in `cantus[serve]`**; prebuilt wheels cover Linux x86_64 / macOS arm64+x86_64 / Windows AMD64 × CPython 3.10–3.13) and `websockets>=13` (pure-Python WebSocket client; **no upper bound** because `[all]` and `[openhands]` provider extras pin disjoint websockets ranges and the existing `all ↔ openhands` `[tool.uv].conflicts` entry already separates the resolution splits, so no new conflicts entry is needed).
- ✨ `/channels/discord/*` reserved sub-path namespace beneath the already-reserved `/channels` top-level (v0.4.5). `DiscordRealtimeChannel.mount(app)` registers exactly `POST /channels/discord/interactions`.
- 📝 `docs/cookbook-discord-channel.md` — student-facing walkthrough covering Discord Developer Portal setup (application + bot + public key), `MESSAGE_CONTENT` privileged intent, OAuth invite URL, `cantus serve --channels`, Cloudflare Tunnel for the interactions endpoint, manual slash command registration via `curl`, and a worker loop dispatching both Gateway `MESSAGE_CREATE` and HTTP `interaction` events.

### Changed

- 🔁 `cantus.serve.app.serve(...)` extends the v0.4.5 FastAPI `lifespan` async context manager: on startup, iterates over `app.state.channels` and `asyncio.create_task(ch.connect())` for every `RealtimeChannel` member; on shutdown, `await ch.disconnect()` for every such channel before cancelling the tasks and closing `app.state.http_client`. Dispatch order: Skill routes → dashboard routes → `WebhookChannel.mount(app)` → `RealtimeChannel.connect()` task creation. Behaviour for v0.4.0–v0.4.5 callers byte-identical.
- 🔁 `cantus.__version__` `"0.4.5"` → `"0.4.6"`; `pyproject.toml [project].version` kept in lockstep.

### Notes

- 🚧 B-series ordering: v0.4.6 is B2. v0.4.7 will be B3 (`cantus-channel-gateway-pubsub`, Google Chat via Cloud Pub/Sub). Gate B audit follows after B3.
- 📦 Two new deps in the supply chain: `pynacl>=1.5,<2` (+ `cffi`, `pycparser` transitively) and `websockets>=13`. **First C-extension in `cantus[serve]`** — supported install matrix: Linux x86_64 / macOS arm64+x86_64 / Windows AMD64 × CPython 3.10–3.13. Alpine (musllinux without wheel) and other prebuilt-wheel-less platforms become unsupported for `cantus[serve]==0.4.6`.
- ✅ Discord Gateway opcode coverage: op 0 (Dispatch) / op 1 (Heartbeat) / op 2 (Identify) / op 6 (Resume) / op 7 (Reconnect) / op 9 (InvalidSession) / op 10 (Hello) / op 11 (HeartbeatACK). Discord Interactions API coverage: type 1 (Ping → Pong) / type 2 (ApplicationCommand → enqueue + DEFERRED response).
- 🚧 Out of scope (named explicitly): Slack RTM / Mattermost / Matrix / IRC, Discord sharding (≥2500 guild bots), Discord voice (RTP / Opus), slash command auto-registration (`PUT /applications/{id}/commands`), component `custom_id` state persistence, multi-bot / multi-application routing, `send()` retry / queue / dead-letter, WebSocket compression (`zlib-stream`), cross-platform event fan-out (Discord events do NOT auto-flow to LINE / Telegram, and vice versa).

## [0.4.5] - 2026-05-28 — cantus-channel-gateway-webhook

**B-series first MINOR release.** ✨ Ships the new `cantus-channel-gateway-webhook` capability: LINE + Telegram production-grade HTTP webhook receivers plus the matching outbound reply path, all without touching the v0.4.0–v0.4.4 default surface. Google Chat (Pub/Sub, B3) and Discord (WebSocket + Ed25519, B2) remain out of scope and ship in later B-series changes. See [`MIGRATION_v0.4.4_to_v0.4.5.md`](docs/migrations/MIGRATION_v0.4.4_to_v0.4.5.md) for the full upgrade note.

### Added

- ✨ `cantus.serve.channel.WebhookChannel` — `@runtime_checkable` Protocol that extends `Channel` with `mount(app: FastAPI) -> None`. `cantus.serve.serve(...)` iterates the `channels=` list and dispatches `mount(app)` to every WebhookChannel member; plain `Channel` implementations (`LocalMockReceiver`) skip the loop and stay unchanged.
- ✨ `cantus.serve.channels.line.LineWebhookChannel` — receives at `POST /channels/line` (HMAC-SHA256 over raw body, header `X-Line-Signature`, base64 digest); outbound `send(message)` POSTs to `https://api.line.me/v2/bot/message/reply` with `Authorization: Bearer <channel_access_token>`. Constructor: `LineWebhookChannel(channel_secret=None, channel_access_token=None, queue_maxlen=None, settings=None)`.
- ✨ `cantus.serve.channels.telegram.TelegramWebhookChannel` — receives at `POST /channels/telegram` (constant-time compare of `X-Telegram-Bot-Api-Secret-Token`); outbound `send(message)` POSTs to `https://api.telegram.org/bot<bot_token>/sendMessage`. Constructor: `TelegramWebhookChannel(secret_token=None, bot_token=None, queue_maxlen=None, settings=None)`.
- ✨ `cantus.serve.channels.ChannelSendError` — Exception raised by `send()` on 4xx/5xx; carries `status_code: int`, `body_excerpt: str` (200-byte cap), `provider: str ("line" | "telegram")`. `str(err)` never contains the access token or bot token.
- ✨ `cantus.config.Settings` gains four `SecretStr | None` fields with default `None`, loaded from `CANTUS_SERVE_CHANNEL_LINE_SECRET` / `CANTUS_SERVE_CHANNEL_LINE_ACCESS_TOKEN` / `CANTUS_SERVE_CHANNEL_TELEGRAM_SECRET_TOKEN` / `CANTUS_SERVE_CHANNEL_TELEGRAM_BOT_TOKEN`. Masked in `repr`, `model_dump_json()`, and OpenAPI.
- ✨ `cantus.serve` re-exports four new symbols at package level: `WebhookChannel`, `LineWebhookChannel`, `TelegramWebhookChannel`, `ChannelSendError`.
- ✨ `[project.optional-dependencies] serve` group adds `httpx>=0.27,<1` — pure Python, no `cryptography` C-extension surface, no new `[tool.uv] conflicts` entry. The `httpx.AsyncClient` is app-scoped via FastAPI `lifespan` and mounted on `app.state.http_client`.
- ✨ `/channels` joins `{"skills", "health", "events"}` as a reserved top-level path prefix. Skill name collisions raise `ValueError` containing the literal substring `reserved channel path` (distinct from the existing `reserved dashboard path`).
- 📝 `docs/cookbook-line-channel.md` — student-facing echo-bot walkthrough (LINE Developers Console → env vars → `cantus serve --channels` → Cloudflare Tunnel → webhook URL register → worker loop → curl self-test).
- 📝 `docs/cookbook-telegram-channel.md` — same shape for Telegram (`@BotFather` → `setWebhook` with `secret_token` → worker loop).

### Changed

- 🔁 `cantus.serve.app.serve(...)` adds a FastAPI `lifespan` async context manager that creates `app.state.http_client = httpx.AsyncClient(timeout=10.0)` at startup and closes it at shutdown. All v0.4.0–v0.4.4 endpoint behaviour stays byte-identical; the lifespan is additive for callers that do not use webhook channels.
- 🔁 `RESERVED_DASHBOARD_NAMES` (in `cantus.serve.dashboard`) is unchanged. `cantus.serve.app` adds two siblings: `RESERVED_CHANNEL_NAMES = frozenset({"channels"})` and the union `RESERVED_TOP_LEVEL_NAMES`, both used by the per-Skill collision check at `serve()` build time.
- 🔁 `cantus.__version__` `"0.4.4"` → `"0.4.5"`; `pyproject.toml [project].version` kept in lockstep.

### Notes

- 🚧 B-series ordering: v0.4.5 is B1; B2 (`cantus-channel-gateway-realtime`, Discord WebSocket + Ed25519) and B3 (`cantus-channel-gateway-pubsub`, Google Chat Cloud Pub/Sub) follow as separate MINOR releases before Gate B audit.
- 📦 Single new dep in the supply chain: `httpx>=0.27,<1` plus its transitives `httpcore`, `h11`. A0 跨平台 install path is preserved.
- ✅ All 128 `tests/serve/` tests pass (70 v0.4.4 baseline + 58 new); `mypy --strict` on `cantus/serve/channels/` clean; `respx` (already in `[dev]` extras) used to mock outbound httpx in tests.
- 🚧 Out of scope (named explicitly): Google Chat HTTP webhook (uses RS256 JWT — replaced by B3 Pub/Sub path), Discord (B2), multi-tenant, `send()` retry / queue / persistence, event payload schema / dataclass, Agent auto-dispatch, webhook URL registration automation.

## [0.4.4] - 2026-05-27 — gate-a-audit-hardening

**Gate A hardening PATCH release.** Zero new public API surface; zero breaking change. Five hardening fixes (2 High + 2 Medium + 1 Low) from the post-Gate-A audit ship together; the remaining audit items (M2 base-URL reachability, M3 `uv` smoke precheck) are deferred to follow-up changes. See [`MIGRATION_v0.4.3_to_v0.4.4.md`](docs/migrations/MIGRATION_v0.4.3_to_v0.4.4.md) for the per-item migration notes.

### Added

- `cantus serve` startup-time stderr WARNING line when `auth-mode=none AND dashboard=on` (the v0.4.0 default combination, preserved for backwards compatibility but unsafe for any externally reachable deployment). Fires after `_build_app` succeeds; does not affect exit code; does not block startup. (**M1**)
- `cantus.cli._resolve_channels_import` runtime check that each resolved `--channels` target satisfies the `@runtime_checkable cantus.serve.channel.Channel` Protocol; non-conforming values raise `RegistryImportError` at startup with the actual type name instead of crashing deep inside `cantus.serve`. `Channel` is imported lazily so `import cantus.cli` still does not pull `cantus.serve.channel` into `sys.modules`. (**M4**)
- `cantus.cli._format_attribute_error` helper — pure function that builds a candidate-listing error message for `getattr` failures during `--registry-import` / `--channels` resolution; lists up to 10 sorted public attribute names (filtering double-underscore names) and appends the literal suffix `(truncated)` when more than 10 exist; reports `(none)` for modules with zero public attributes. (**H2**)

### Changed

- `cantus.model.factory.load_chat_model` docstring and unsupported-provider `ValueError` message are now version-agnostic. The literal `v0.2.1 ships only:` substring is replaced with `supported providers:` followed by the dynamic list joined from `_REGISTRY` at module-import time; the docstring is rewritten via `load_chat_model.__doc__.format(supported_providers=...)`. (**L1**)
- `cantus.model.providers.ollama.OllamaChatModel` class docstring expanded from a single sentence to four-part disclosure: (1) `api_key` accepted-but-ignored, (2) Ollama daemon does not authenticate requests, (3) sentinel `"ollama"` is unconditionally substituted for the OpenAI SDK's `api_key` field, (4) `base_url=` is the way to target non-local Ollama instances (Docker / remote VM / etc.). The constructor behaviour is byte-identical to v0.4.3. (**H1**)
- `cantus.cli._resolve_registry_import` and `cantus.cli._resolve_channels_import` add an `isidentifier()` precheck on the `attr` portion of `module.dotted.path:attr` specs; invalid Python identifiers (`123`, `foo-bar`, etc.) raise `RegistryImportError` immediately with the message `attr_name '...' is not a valid Python identifier (spec '...')`. The `AttributeError` branch also switches to `_format_attribute_error` to emit a candidate-listing message instead of the raw `module 'x' has no attribute 'y'` string. (**H2**)
- `cantus.__version__` `"0.4.3"` → `"0.4.4"`; `pyproject.toml [project].version` kept in lockstep.

### Notes

- All five hardening items trace to the `gate-a-audit-hardening` change archive (`openspec/changes/archive/2026-05-27-gate-a-audit-hardening/`); see `proposal.md` / `tasks.md` for the full task-level mapping.
- Spec sync (not a runtime release artifact): `openspec/specs/model-providers/spec.md`, `openspec/specs/cantus-local-llm-and-desktop-walkthrough/spec.md`, and `openspec/specs/cantus-serve-cli/spec.md` are updated to absorb the MODIFIED / ADDED Requirements from the archive. The cantus spec self-hosting model (v0.4.3) is preserved.
- All 597 tests pass; no new `ruff check` or `mypy cantus` errors introduced (the 3 pre-existing ruff errors in `tests/serve/` and the 6 pre-existing mypy errors in `loader.py` / `huggingface.py` / `cli.py` remain unchanged).

## [0.4.3] - 2026-05-20 — cantus-spec-self-hosting

**Distribution-lifecycle release.** Zero code-level change — every public symbol, endpoint, default value, extras group, and `[tool.uv] conflicts` entry shipped by v0.4.2 is byte-identical in v0.4.3. The whole release lives at the repository governance surface: the cantus repository now self-hosts its Spectra spec tree so OSS contributors and `pip install cantus-agent` users can discover the canonical framework capability specs in this repository instead of being redirected to `schola-cantorum/colab-llm-agent`.

### Added

- `openspec/specs/` directory at the cantus repo root, containing the canonical `spec.md` files for ten framework capabilities: `adapter-layer`, `adapter-layer-batch2`, `agent-protocols`, `agent-runtime`, `api-docs`, `cantus-distribution`, `cantus-i18n-docs`, `identity-protocol`, `memory-protocol`, `model-providers`. During the transition window between v0.4.3 and the future `colab-llm-agent-shed-framework-specs-and-align-to-pypi` change archive, the upstream `colab-llm-agent` repository retains identical copies; the cantus copies are the authoritative source.
- `openspec/changes/archive/` directory containing the twelve historical change archive entries whose spec deltas only touch the ten framework capabilities listed above (entries that touch the course-only capabilities `task-template` / `model-loader` / `llm-wiki` are intentionally left in `colab-llm-agent`).
- `.spectra.yaml` at the cantus repo root — Spectra CLI configuration enabling `spectra status` / `spectra propose` / `spectra apply` / `spectra archive` to run with cantus as project root. Settings: `locale: tw`, `tdd: true`, `audit: true`, `parallel_tasks: true`, plus the eight `claude_effort` per-skill levels (`apply: xhigh` / `archive: medium` / `ask: low` / `audit: max` / `debug: xhigh` / `discuss: high` / `ingest: xhigh` / `propose: xhigh`). `spec_dir` is intentionally not set and relies on the default value `openspec/specs`.
- `CLAUDE.md` at the cantus repo root — Spectra workflow instruction block delimited by `<!-- SPECTRA:START v1.0.2 -->` and `<!-- SPECTRA:END -->`. Describes the `/spectra-discuss` / `/spectra-propose` / `/spectra-apply` / `/spectra-ingest` / `/spectra-ask` / `/spectra-archive` / `/spectra-commit` skill set, the `discuss? → propose → apply ⇄ ingest → archive` workflow ordering, and the parked-change semantics (`spectra park` / `spectra unpark`).
- `docs/migrations/MIGRATION_v0.4.2_to_v0.4.3.md` — migration note covering the (non-existent) OSS user impact, the contributor-visible change of spec location, and the absence of any breaking change.

### Changed

- `AGENTS.md` gains a new `## Spectra Workflow` section appended after the existing wiki-profile sections (`## Schema` / `## Ingest` / `## Query` / `## Lint`). The YAML frontmatter (containing `profile: research`, `profile_version`, `schema_version`, `wiki_path`, `raw_path`, `index_path`, `log_path`) is preserved byte-identical to v0.4.2; the wiki-suite profile contract is not affected.
- `.gitignore` gains two new entries under a `# Spectra runtime state` block: `.spectra/` (Spectra CLI runtime metadata, worktree directories) and `openspec/.vector-search.db*` (vector-search index files generated by `spectra search`). The spec files under `openspec/specs/` and the change artifacts under `openspec/changes/` remain tracked.
- `cantus.__version__` reports `"0.4.3"`; `pyproject.toml [project].version` is the static source of truth, kept in lockstep with `cantus/__init__.py`.

### Notes

- **Spec self-hosting is governance-only.** `cantus.serve`, `cantus.config`, `cantus.serve.security`, `cantus.adapters`, `cantus.workflows`, `cantus.hooks`, the agent-runtime layer, and every other module preserve their v0.4.2 public API surface byte-identical. `Registry.KINDS`, the ten exposed callables in `cantus.adapters`, the five `cantus.workflows` building blocks, the `cantus[serve]` / `cantus[security]` / `cantus[providers]` / `cantus[openhands]` extras matrix, and the `[tool.uv] conflicts` declaration with its six pairwise entries are all unchanged.
- **Transition window**: any new spec change that touches one of the ten framework capabilities SHOULD be proposed inside the cantus repository (via `spectra propose <change-name>` at the cantus root), not in `colab-llm-agent`. The course-only capabilities (`task-template`, `model-loader`, `llm-wiki`) continue to live in `colab-llm-agent` and are not in scope for this change.

### Notes — out of scope (scheduled)

- **`bump-cantus-pin-to-v0-4-3`** (main repo overlay) — bumps the `libs/cantus` submodule pin in `schola-cantorum/colab-llm-agent` so the umbrella repository points at the v0.4.3 cantus commit.
- **`colab-llm-agent-shed-framework-specs-and-align-to-pypi`** (Phase 5) — removes the ten framework spec directories from the upstream `colab-llm-agent` repository, closing the transition window. To be proposed within four weeks of this v0.4.3 release.
- **Physical relocation** (Phase 4) — moves the cantus working tree from `libs/cantus/` to `edu-projects/cantus/` on the maintainer's machine. Out of scope for any cantus-repo release.

## [0.4.2] - 2026-05-21 — cantus-pypi-publish

**Distribution-lifecycle release.** Zero code-level change — every public symbol, endpoint, default value, extras group, and `[tool.uv] conflicts` entry shipped by v0.4.1 is byte-identical in v0.4.2. The whole release lives at the distribution surface: first publish to PyPI as `cantus-agent`, complete PyPI project-page metadata, OIDC release pipeline, CI test matrix.

### Distribution

- **First PyPI publish as `cantus-agent`.** The unqualified `cantus` name on PyPI is held by an unrelated musicology placeholder release (Tim Eipert / University of Würzburg, version `0.0.0` "Coming soon"); the framework ships under the hyphenated distribution name `cantus-agent`. The Python import name remains `cantus` — `import cantus` is byte-identical and student notebook cells do not change. Install via `pip install cantus-agent==0.4.2`; the git+ install path (`pip install git+https://github.com/schola-cantorum/cantus@<ref>`) is retained as the escape hatch for `main`, feature branches, and arbitrary commit SHAs.
- **`pyproject.toml` PyPI metadata expansion.** `[project.urls]` declares five entries (Homepage / Documentation / Source / Issues / Changelog, all pointing under `github.com/schola-cantorum/cantus`); `[project].keywords` covers `llm` / `agent` / `framework` / `education` / `colab` / `polyphonic`; `classifiers` adds `Development Status :: 4 - Beta` and `Operating System :: OS Independent`; license declaration upgraded from the legacy PEP 621 table form `{ text = "ECL-2.0" }` to the PEP 639 SPDX expression `license = "ECL-2.0"` with explicit `license-files = ["LICENSE"]` so both sdist and wheel bundle the license file at the PEP 639 location. Per PEP 639 normative enforcement (setuptools ≥ 77), the legacy `License :: OSI Approved :: …` trove classifier is removed — declaring both the SPDX expression and a `License ::` classifier now raises `InvalidConfigError`; the SPDX expression is the sole source of truth and modern PyPI clients render it via the PEP 639 `License-Expression` core metadata field.
- **OIDC release pipeline.** New `.github/workflows/release.yml` runs on `release.published` and on manual `workflow_dispatch` (with `inputs.target` of `testpypi` or `pypi`). The job runs in the GitHub `environment: pypi` (or `testpypi`), requests `id-token: write`, builds sdist + wheel, gates with `twine check --strict`, then publishes via `pypa/gh-action-pypi-publish` using PyPI's Trusted Publisher OIDC exchange. Repository secrets contain no `PYPI_API_TOKEN` — there is no long-lived upload credential to rotate or leak.
- **CI test matrix.** New `.github/workflows/test.yml` runs `pytest` on Python 3.10 / 3.11 / 3.12 against every push to `main` and every pull request. The matrix caps at 3.12 because `cantus[openhands]` declares `python_version >= "3.12" and python_version < "3.13"` and `openhands` does not yet publish 3.13 wheels.

### Changed

- `cantus.__version__` reports `"0.4.2"`; `pyproject.toml [project].version` is the static source of truth, kept in lockstep with `cantus/__init__.py`.

### Notes

- **`cantus.__version__` is identical to `importlib.metadata.version("cantus-agent")`.** Note that `importlib.metadata.version(...)` takes the PyPI distribution name (`cantus-agent`), not the Python import name (`cantus`). This asymmetry matters for downstream diagnostic tooling.
- **PyPI publishes are not reversible.** PyPI does not allow same-version re-upload; yanking only hides a release. The release workflow gates with `twine check --strict` before upload, and the maintainer runs a TestPyPI dry-run before tagging the production release. If a serious metadata defect ships, the recovery path is `pip yank` plus a follow-up patch release — not a re-upload.

### Notes — out of scope (scheduled)

- **`bump-cantus-pin-to-v0-4-2`** (main repo overlay) — bumps the `libs/cantus` submodule pin in `schola-cantorum/colab-llm-agent` and updates the student Colab notebook setup cells to prefer `pip install cantus-agent==0.4.2`.
- **`cantus-spec-self-hosting`** (Phase 2) — moves the cantus framework spec from the umbrella repo into `cantus` itself.
- **Physical relocation** (Phase 3) — moves the cantus dev tree from `libs/cantus/` to `edu-projects/cantus/`.
- **PEP 541 reclaim of the `cantus` PyPI name** — slow, uncertain, and not a blocker; deferred to a future change if it ever becomes feasible.

## [0.4.1] - 2026-05-20 — cantus-serve-security

補上 v0.4.0 故意延後的 auth gate 與 `pydantic.SecretStr` token 載入。**完全 ADDITIVE** — 沒有 BREAKING、`auth_mode` 預設 `AuthMode.NONE` 維持 v0.4.0 行為，既有 cookbook / examples 無需改動即可升級。

### Added

- `cantus.config.AuthMode`（`str, Enum`；values `"none"` / `"bearer"` / `"api-key"`）— FastAPI auth gate 三模式列舉，str-valued 以便 pydantic-settings 從 `CANTUS_SERVE_AUTH_MODE` 直接 coerce。
- `cantus.config.Settings` 新增四個欄位：`auth_mode: AuthMode = AuthMode.NONE`、`api_key: SecretStr | None = None`、`bearer_token: SecretStr | None = None`、`dashboard_requires_auth: bool = True`。env prefix 沿用既有 `CANTUS_SERVE_`，對應 env 變數為 `CANTUS_SERVE_AUTH_MODE` / `CANTUS_SERVE_API_KEY` / `CANTUS_SERVE_BEARER_TOKEN` / `CANTUS_SERVE_DASHBOARD_REQUIRES_AUTH`。
- `cantus.serve.security` 新模組，公開兩個 callable：`require_auth(request: Request) -> None`（FastAPI dependency，讀 `request.app.state.settings` 取 auth 設定）、`validate_auth_config(settings: Settings) -> None`（`cantus.serve()` 啟動前的 fail-fast 檢查，`auth_mode != NONE` 但對應 token 為 `None` 時 raise `ValueError` 含字面 `BEARER_TOKEN` / `API_KEY`）。
- `cantus.serve.AuthMode` / `cantus.serve.require_auth` — top-level re-export，方便 `from cantus.serve import AuthMode, require_auth` 一行帶到。
- `cantus[security]` extras — documentary alias，dependency closure 跟 `cantus[serve]` 完全相同（fastapi、uvicorn、pydantic-settings），不引入新第三方套件、不新增 `[tool.uv] conflicts` 條目。下游可寫 `pip install cantus[security]` 表達安裝意圖。
- 文件：`docs/protocols/serve.md` 新增「Authentication」段（三模式說明 + env 變數表 + bearer / api-key 兩種模式各一份 quick start + dashboard_requires_auth 行為 + Design notes）、`docs/migrations/MIGRATION_v0.4.0_to_v0.4.1.md`。

### Changed

- `cantus.serve.app.serve()` 整合 `Depends(require_auth)`：當 `settings.auth_mode != AuthMode.NONE` 時自動把 dependency 掛到 `POST /skills/{name}` 與（依 `settings.dashboard_requires_auth`）dashboard endpoints。`auth_mode = AuthMode.NONE`（預設）路徑 byte-identical 保留 v0.4.0 行為 — `app.state.channels` 不動、Channel Protocol 不動、`POST /skills/{name}` 與 `GET /skills` / `GET /health` / `GET /events` request/response 形狀不動。
- `cantus.serve.dashboard.register_dashboard_routes()` 新增 `dependencies: list[Depends] | None = None` 關鍵字參數，三個 dashboard route 在註冊時把 `dependencies` 傳給 `@app.get(...)` 對應參數。預設 `None` → 不掛 dependency，行為跟 v0.4.0 一致。
- `cantus.serve.app.serve()` 在建構 FastAPI app 後設 `app.state.settings = effective_settings`，讓 `require_auth` 從 `request.app.state.settings` 取得 auth 設定（避免 dependency 每次重新 load Settings）。
- `cantus.__version__` 從 `"0.4.0"` 升到 `"0.4.1"`，`pyproject.toml [project].version` 同步。`test_dunder_version_aligned_with_pyproject` 仍鎖住兩者一致。

### Security

- **Constant-time token compare**：`cantus.serve.security._check_token` 走 `hmac.compare_digest(provided.encode(), expected.encode())`，防 timing-oracle 推測 token 前綴。`==` 比對在某些 Python 實作會 short-circuit 並洩漏長度差。
- **401 不區分缺/錯 token**：所有認證失敗（缺 header、錯 token、格式錯、未知 mode）一律回 HTTP 401 with body `{"detail": "Authentication required"}` byte-identical。差異化錯誤訊息會幫攻擊者區分「找對 header 名了嗎」vs「猜對 token 內容了嗎」，等於 username enumeration 的類比。
- **SecretStr 不洩漏**：`api_key` / `bearer_token` 兩個欄位以 `pydantic.SecretStr` 包裝，pydantic 內建 mask 行為確保 `repr(settings)` / `settings.model_dump_json()` / `serve(registry).openapi()` / `cantus.serve` 產生的任何 log line 都不出現 token 明文（測試以 substring 斷言驗證四個 surface）。
- **Fail-fast on missing / blank token**：`cantus.serve.security.validate_auth_config` 在 `cantus.serve()` 建構 FastAPI app 前執行；`auth_mode != NONE` 但對應 token 為 `None`、空字串、或 whitespace-only 時就 raise `ValueError` 含字面 `BEARER_TOKEN` / `API_KEY` 與 `non-empty` 字樣。避免使用者誤以為 auth 已啟用但實際每個請求都會通過、也擋掉 `CANTUS_SERVE_BEARER_TOKEN=""` 這類 foot-gun 設定。
- **Dashboard 預設套 auth**：`dashboard_requires_auth = True` 預設值；要把 `/health` 開放給 Prometheus / Grafana 等 monitoring 系統需顯式設 `false`。dashboard 暴露 Skill 名單與健康狀態本身就是 reconnaissance 資訊。
- **`_check_token` 包 try/except**：`hmac.compare_digest(provided.encode("utf-8"), expected.encode("utf-8"))` 外層包 `UnicodeEncodeError` / `ValueError` catch、return `False`。Starlette HTTP header 走 latin-1 decode 實務上不會產出 lone surrogate，但 defensive 處理保留 401 indistinguishability 保證（避免異常被冒出當成 500 形成 oracle）。

### Internal

- 新增測試：`tests/serve/test_security.py`（12 case 矩陣：NONE 預設無 auth、bearer 缺 header 401、bearer 錯 token 401、401 body byte-identical、bearer 對 token 200、api-key 對 / 錯 / 缺三種對應、SecretStr 不洩漏於 repr/JSON/OpenAPI/log、bearer / api-key 兩種 fail-fast、constant-time compare source-level 檢查）。`tests/serve/test_config.py` 新增 7 case（AuthMode 預設、env 解析 bearer / api-key、SecretStr 包裝 bearer_token / api_key、model_dump_json 不洩漏、`dashboard_requires_auth` env 解析）。`tests/serve/test_dashboard.py` 新增 2 case（`dashboard_requires_auth=true` 預設關閘 / `false` 開閘）。`tests/serve/test_lazy_import.py` 既有 happy-path 控制 case 擴成驗證 `AuthMode` + `require_auth` 從 `cantus.serve` 可 import。
- `tests/test_distribution_config.py` `test_pyproject_version_bumped_to_0_4_0` rename 為 `test_pyproject_version_bumped_to_0_4_1`、值對齊 `"0.4.1"`；`tests/test_public_api.py` `test_version_is_0_4_0` 同 rename 為 `test_version_is_0_4_1`。
- 整體測試從 v0.4.0 base 的 459 case + serve 41 case 擴成 527 pass / 3 skipped（v0.4.0 既有 case 全部 byte-identical 保留）。
- `uv run mypy cantus --strict` 全綠（含新 `cantus/serve/security.py` 與 `cantus/config.py` 4 新欄位、`cantus/serve/app.py` 與 `cantus/serve/dashboard.py` 的 `Depends` 整合）。

### Notes — 範圍外（已排程）

- **v0.4.2 `cantus-serve-tunnel`**：cloudflared / ngrok tunnel helper 整合，把 cantus serve 暴露到公網的 deploy 路徑。預期 spawn tunnel 時若偵測到 `auth_mode=NONE` 就以醒目警告或拒絕執行作為第二道防線。
- **v0.4.3 `cantus-supply-chain-cli`**：`cantus deps` / `cantus audit` / SBOM 生成 CLI，需先解 `[project.scripts]` 入口與 CLI 框架選型（typer / click / argparse stdlib）。
- **v0.5.x（暫定）**：multi-tenant auth（OAuth 2.0 / JWT / mTLS / OIDC）、per-Skill ACL（RBAC）、rate limiting、CORS / CSRF policy；超出 v0.4.x 教學弧 scope。
- **HTTPS / TLS termination**：仍走上游 reverse proxy 或 v0.4.2 tunnel helper。

## [0.4.0] - 2026-05-20 — cantus-serve-core

新增 `cantus.serve()` FastAPI app factory、`cantus.config` 12-factor 設定、Channel Protocol 抽象與 `cantus[serve]` extras；同支同步啟用 mypy `strict = true`、收尾 `cantus[all]` ⊗ `cantus[openhands]` extras resolver conflict。

### Added

- `cantus.serve(registry, *, channels=None, settings=None) -> FastAPI` — 將 Skill registry 自動 expose 為 REST endpoint，每個 Skill 變成 `POST /skills/<spec_for_llm.name>`，body 走 JSON、回傳 `{"result": ...}`；自動產出 OpenAPI 文件 + Swagger UI（`/docs`）/ ReDoc（`/redoc`）。非 `Registry` 入參 raise `TypeError("cantus.serve expects a Registry")`。
- `cantus.config.Settings`（`pydantic_settings.BaseSettings`）— 12-factor 設定物件，env prefix `CANTUS_SERVE_`，欄位 `host="127.0.0.1"` / `port=8765` / `dashboard=True` / `docs_url="/docs"` / `openapi_url="/openapi.json"` / `redoc_url="/redoc"`。
- Dashboard read-only endpoint：`GET /skills`（registry 內 Skill spec 列表）、`GET /health`（含 `cantus_version`）、`GET /events`（支援 `limit` / `offset` query，host code 可透過 `app.state.event_persistence = JsonLinesPersistence(...)` 自掛持久化來源）。`Settings(dashboard=False)` 可整組關閉、Skill invoke endpoint 不受影響。
- 保留名稱守衛：`spec_for_llm()["name"]` 為 `skills` / `health` / `events` 的 Skill 在 `cantus.serve()` 入口 raise `ValueError` 含 `"reserved dashboard path"`。
- `cantus.serve.channel.Channel`（`typing.Protocol`，`receive() -> dict` + `send(message: dict) -> None`，`@runtime_checkable`）與內建 in-memory FIFO `LocalMockReceiver` 實作，作為 ARCH-2 跨 capability smoke test 載具。
- 新 `cantus[serve]` optional extras 群組（`fastapi>=0.115,<1`、`uvicorn>=0.30,<1`、`pydantic-settings>=2.4,<3`）；lazy-import gate 對齊 `cantus[mcp]` pattern — 未安裝 extras 時噴 `ImportError` 含 `pip install cantus[serve]`。
- `cantus/__init__.py` 採 PEP 562 `__getattr__` lazy-expose `cantus.serve` 與 `cantus.config`，base install `import cantus` 不需要 serve SDK。
- 文件：`docs/protocols/serve.md`（Quick start / Configuration / Dashboard endpoints / Channel Protocol）、`docs/migrations/MIGRATION_v0.3.6_to_v0.4.0.md`、`README.md` / `README.zhTW.md` 同步 byte-identical Install + Quickstart code block。

### Changed

- `pyproject.toml` 新增 `[tool.uv] conflicts` — 宣告 `cantus[openhands]` 與 `cantus[all]` / `cantus[providers]` / `cantus[openai]` / `cantus[anthropic]` / `cantus[google]` / `cantus[groq]` 兩兩互斥（fastmcp 系列拉 `websockets>=15` vs google-genai 拉 `websockets<15`；openhands>=1.16 拉 `openai>=2.20` vs cantus 自身的 provider extras 仍走業界較穩的 `<2` 上界）。Spec 要求 `[all]` ⊗ `[openhands]` 為最低門檻，本版以「at minimum」之外加全套互斥對組以實際解決 onboarding 痛點。各 extras 仍可獨立安裝；pip 不認 `[tool.uv]` table 但本來就不做 universal resolution，pip 路徑無感。
- `pyproject.toml` 的 `openhands` extras 加上 PEP 508 環境 marker `python_version >= '3.12' and python_version < '3.13'` — openhands>=1.16.0 上游僅發 py3.12 wheel，sequencing 到 cantus 的 `requires-python = ">=3.10"` 上 universal resolve 需要該 marker 才能在 py3.10 / 3.11 / 3.13 環境讓 extras 解析為空集合（不破壞 `cantus.adapters.openhands` 在 py3.12 環境正常 import 的 surface）。
- `[tool.mypy]` 從 v0.3.5 `disallow_untyped_defs = false` baseline 升級為 `strict = true`，並補加 `fastapi.*` / `uvicorn.*` / `pydantic_settings.*` 三組 `ignore_missing_imports = true` override。下游若開 `mypy --strict` 跑 cantus 程式碼，public symbols 從 `Any`-leaking 改成精確型別（屬收緊 / ADDITIVE — 過去 `Any`-相容的 narrowing 仍綠；若下游 `# type: ignore[assignment]` 抑制過 cantus 回傳值，可能觸發 `warn_unused_ignores`）。
- `cantus.__version__` 從 `"0.3.4"`（v0.3.6 期間 `cantus/__init__.py` 與 `pyproject.toml` 出現的 drift）正式對齊回 `"0.4.0"`，並新增 `test_dunder_version_aligned_with_pyproject` 鎖住此 invariant。

### Internal

- 補完 cantus 內部 27 處 type annotation 缺口，橫跨 14 個檔案（`cantus/__init__.py`、`cantus/adapters/langchain.py`、`cantus/model/chat.py` / `factory.py` / `loader.py` / `providers/{anthropic,google,groq,openai,_translate}.py`、`cantus/protocols/{analyzer,memory,skill,validator}.py`），達成 `uv run mypy cantus --strict` 全綠（`Success: no issues found in 60 source files`）。
- 新增測試：`tests/serve/test_app.py`（8 case）、`tests/serve/test_dashboard.py`（9 case）、`tests/serve/test_channel.py`（9 case）、`tests/serve/test_config.py`（8 case）、`tests/serve/test_lazy_import.py`（6 case）、`tests/serve/test_arch2_smoke.py`（1 case）、`tests/test_pyproject_extras_conflicts.py`（5 case）。既有 459 case 維持綠。
- `tests/test_distribution_config.py` 新增 `test_mypy_strict_rejects_untyped_def_regression` — 動態注入 untyped def 跑 mypy 驗證 `"Function is missing a return type annotation"` regression scenario。

### Notes — 範圍外（已排程 v0.4.1 cantus-serve-security）

- Auth / authorization gate（本版預設 bind `127.0.0.1`、不掛任何 auth）。
- Tunnel helpers（cloudflared / ngrok）。
- Supply-chain CLI（`cantus security audit`）。
- Secret management（`pydantic_settings.SecretStr`）與 `.env` 檔載入。

### Notes — 範圍外（已排程 v0.4.2 / v0.4.3 channel-gateway）

- 真實 channel 實作（LINE / Telegram / Discord / Google Chat webhook）。
- WebSocket / Server-Sent Events transport。
- Hot-reload / 動態 Skill 註冊 endpoint。
- HTTPS endpoint（由上游反向代理或 v0.4.1 tunnel helpers 處理）。

## [0.3.6] - 2026-05-18 — Internal Cleanup

**ADDITIVE — no public API change, no BREAKING, no new dependencies, no new
optional extras, no user-facing surface change.** Clears the 15 redundant
`# type: ignore[...]` comments that the v0.3.5 `warn_unused_ignores = true`
mypy baseline started reporting, so `mypy cantus` runs cleanly with no
`[unused-ignore]` warnings on a `cantus[dev]` install.

### Internal

- `cantus/adapters/openhands.py` — removed `# type: ignore[import-not-found]`
  from the SDK-gate `from openhands.events import Action` (mypy override
  `openhands.*` already covers the missing-import case).
- `cantus/adapters/mcp.py` — removed `# type: ignore[import-not-found]` from
  the SDK-gate `import mcp as _mcp` and removed `# type: ignore[misc]` from
  the `server.tool(...)` decorator call.
- `cantus/adapters/langchain.py` — removed `# type: ignore[import-not-found]`
  from both SDK-gate imports (`import langchain_core`,
  `from langchain_core.tools import BaseTool`) and removed
  `# type: ignore[misc, valid-type]` from the `class _ExposedLangChainTool(BaseTool)`
  declaration.
- `cantus/adapters/dspy.py` — removed `# type: ignore[import-not-found]` from
  the SDK-gate `import dspy`.
- `cantus/adapters/huggingface.py` — narrowed
  `# type: ignore[import-not-found,attr-defined]` to
  `# type: ignore[attr-defined]` (the `import-not-found` code is now redundant
  under the `transformers.*` mypy override; `attr-defined` is still needed
  for the dynamic `Tool` name exposure).
- `cantus/protocols/debug.py` — narrowed
  `# type: ignore[union-attr,attr-defined]` to `# type: ignore[union-attr]`
  on the `target._debug_enabled = True` monkey-patch.
- `cantus/model/loader.py` — removed `# type: ignore` from the lazy `import
  torch` and `from transformers import (...)` block inside
  `_load_with_quant_config()`.
- `cantus/model/providers/openai.py`, `groq.py`, `anthropic.py` — removed
  `# type: ignore[import-not-found]` from the `_get_client()` lazy imports.
- `cantus/model/providers/google.py` — narrowed
  `# type: ignore[import-not-found,attr-defined,import-untyped]` to
  `# type: ignore[attr-defined,import-untyped]` on the lazy
  `from google import genai` import.

### Notes

- The `cantus[all]` + `cantus[openhands]` optional-extras pair is currently
  unresolvable by `uv` / `pip` due to a transitive
  `fastmcp` → `websockets>=15.0.1` requirement clashing with
  `google-genai` → `websockets<15.0.dev0`. This is a release engineering
  issue surfaced (not introduced) by v0.3.6 and is tracked as a separate
  follow-up; it is intentionally out of scope for this internal-cleanup
  release. As a workaround, `uv run --frozen --extra dev` reuses the existing
  lockfile and bypasses the conflict.
- Strict mypy (`strict = true`) remains deferred to v0.4.x — narrowing
  individual ignores does not move that gate.
- Maintainers adding new ignores SHALL prefer the narrowest error-code list
  possible (`# type: ignore[specific-code]` over bare `# type: ignore`) so
  that `warn_unused_ignores` can surface drift in future cantus releases.

## [0.3.5] - 2026-05-18 — Quality Baseline

PATCH release. **ADDITIVE — no BREAKING change, no new dependencies, no new
optional extras, no cantus public callable change.** Ships the v0.3.x
educational arc's deferred quality infrastructure so the next feature arc
starts on a verifiable baseline.

### Added

- `cantus/py.typed` — PEP 561 inline-typed marker. Downstream consumers running
  `mypy --strict` against code that imports cantus symbols now see cantus'
  declared annotations instead of `Any`. The marker is bundled into the wheel
  via a new `[tool.setuptools.package-data]` entry (`cantus = ["py.typed"]`)
  so `python -m build` produces wheels that ship the marker.
- `[tool.mypy]` baseline configuration in `pyproject.toml`. Pins
  `python_version = "3.10"`, enables `warn_unused_ignores`,
  `warn_redundant_casts`, and `check_untyped_defs`, leaves
  `disallow_untyped_defs = false` (strict mode is deferred to v0.4.x), and
  declares `[[tool.mypy.overrides]]` setting `ignore_missing_imports = true`
  for the lazy-import adapter SDKs (`mcp.*`, `langchain_core.*`, `dspy.*`,
  `transformers.*`, `openhands.*`, `anthropic.*`, `openai.*`,
  `google.genai.*`, `groq.*`) so a bare `cantus[dev]` install can run
  `mypy cantus` without optional extras installed.
- `[tool.coverage.run]` and `[tool.coverage.report]` baseline configuration.
  Branch coverage is enabled (`branch = true`); the report shows missing
  lines and excludes `pragma: no cover`, `if TYPE_CHECKING:`, and
  `raise NotImplementedError` from coverage accounting. No `fail_under`
  threshold is set in this release — baseline data is collected first.
- `pytest` addopts now trigger coverage by default
  (`--cov=cantus --cov-report=term-missing --cov-report=xml`). Running
  `pytest tests/` without any flag emits a terminal coverage section and a
  `coverage.xml` artifact in the working directory.
- `docs/migrations/MIGRATION_v0.3.4_to_v0.3.5.md` — user-facing migration note documenting
  the ADDITIVE nature of this release and the new dev workflow signals.

### Changed

- `docs/protocols/adapters-batch2.md` — the existing v0.3.4 supersede
  blockquote at the top of the file is reformatted to lead with
  `**Status:** Superseded by [adapters-batch3.md](./adapters-batch3.md)
  (cantus v0.3.4) for the HuggingFace and OpenHands import directions;
  preserved as a v0.3.3 historical snapshot of the batch2 surface.` so the
  file is unambiguously identifiable as a historical snapshot at a glance.
  The spec body below the note is byte-identical.

### Internal

- Added `tests/test_distribution_config.py` with six assertions covering the
  PEP 561 marker, the setuptools package-data wiring, the mypy baseline, the
  coverage baseline, the pytest addopts contract, and the v0.3.5 version
  pin. These tests double as the verification target for the
  `Cantus ships PEP 561 py.typed marker and baseline tool configuration`
  Requirement.

### Notes

- Strict mypy (`strict = true`) is intentionally deferred to v0.4.x — it
  requires an audit + annotation pass on cantus' Protocol classes and
  `getattr`-driven adapter shims.
- Coverage `fail_under` threshold is intentionally deferred until a
  multi-release baseline has been collected; setting it now would either
  inflate CI false positives (threshold too high) or anchor regressions
  (threshold too low).
- Maintainers adding a new optional-extras adapter SDK SHALL append its
  top-level module glob to `[[tool.mypy.overrides]]` so `mypy cantus`
  continues to pass on a bare `cantus[dev]` install.

## [0.3.4] - 2026-05-18

PATCH release. **PATCH additive — no BREAKING.** Closes the cross-framework
adapter matrix by adding the HuggingFace import direction (`import_hf_tool`),
and converts the v0.3.3 "deferred to v0.3.4 batch3" wording for the OpenHands
import direction into a permanent "not applicable" decision. All v0.3.0,
v0.3.1, v0.3.2, and v0.3.3 imports, constructors, and behaviours remain
byte-identical.

### Added

- `cantus.adapters.import_hf_tool(tool: transformers.Tool) -> Skill` — wraps a
  HuggingFace `transformers.Tool` as a cantus Skill (requires
  `cantus[huggingface]`). Adds a `_HuggingFaceRemoteSkill(_RemoteSkillBase)`
  internal subclass that derives the v0.3.0 JSON Schema from `tool.inputs`
  (every declared input field becomes required, mirroring HF's lack of an
  "optional input" concept) and dispatches `skill(**kwargs)` to
  `tool(**kwargs)`. Errors during dispatch surface as
  `RuntimeError("huggingface_remote_error: ...")`; schema parsing errors
  surface as `RuntimeError("huggingface_handshake_failed: ...")`; non-Tool
  inputs surface as `TypeError("import_hf_tool expects transformers.Tool")`.
- `docs/protocols/adapters-batch3.md` — new design document covering the
  v0.3.4 close-out, including the four-framework bidirectional matrix and
  the OpenHands "not applicable" rationale.
- `docs/migrations/MIGRATION_v0.3.3_to_v0.3.4.md` — user-facing migration note with usage
  examples for `import_hf_tool` and guidance on the OpenHands export-only
  path.

### Changed

- `cantus.adapters.openhands` docstring now describes the OpenHands import
  direction as permanently not applicable (was: "deferred to v0.3.4 batch3").
  `openhands.events.Action` is a declarative event record dispatched by the
  OpenHands host runtime; it exposes no `__call__` that
  `Skill.run(**kwargs)` could delegate to, so wrapping it as a Skill is a
  semantic mismatch rather than a tooling gap.
- `cantus.adapters.huggingface` docstring rewritten — the v0.3.3 "import
  direction deferred" paragraph is removed; the module now documents the
  bidirectional contract and points at `_RemoteSkillBase` as the import-path
  shared base.
- `cantus.adapters.__init__` docstring expanded to enumerate ten top-level
  callables (3 from v0.3.2 + 6 from v0.3.3 + 1 from v0.3.4) and to spell
  out the OpenHands export-only stance.
- `docs/protocols/adapters-batch2.md` carries a supersede note pointing
  readers at `adapters-batch3.md` for the current HF / OpenHands import
  story.
- `openspec/specs/adapter-layer-batch2/spec.md` (in the main repo) gains a
  new Requirement `import_hf_tool wraps HuggingFace transformers Tool as
  cantus Skill`, and the `expose_as_hf_tool` / `expose_as_openhands_action`
  Requirements have their "deferred to v0.3.4 batch3 evaluation" language
  removed; the OpenHands counterpart now explains the omission as a
  permanent semantic mismatch.

### Removed

- `tests/adapters/test_huggingface.py::test_import_hf_tool_not_exported` —
  the v0.3.3 "defensive ImportError" test is gone; the symbol is now
  exported. The OpenHands counterpart (`test_import_openhands_action_not_exported`)
  stays, with its docstring updated to call out the permanence of the
  decision.

### Not changed

- `cantus.adapters._RemoteSkillBase` is untouched; v0.3.4 only adds a new
  concrete subclass.
- All LangChain / DSPy / MCP / Anthropic Memory adapter modules and tests
  are byte-identical with v0.3.3.
- `Registry.KINDS` remains `("skill",)`.
- No new dependencies or extras; `cantus[huggingface]` (`transformers>=4.40,<5`)
  is reused.

## [0.3.3] - 2026-05-18

MINOR release. **MINOR additive — no BREAKING.** Extends `cantus.adapters`
with six cross-framework callables (LangChain / DSPy / HuggingFace /
OpenHands) and lifts the v0.3.2 `_RemoteSkill` pattern into a private
`_RemoteSkillBase` shared base. All v0.3.0, v0.3.1, and v0.3.2 imports,
constructors, and behaviours remain byte-identical.

### Added

- `cantus.adapters` gains six new top-level callables (in addition to
  the three v0.3.2 callables):
  - `expose_as_langchain_tool(skill) -> BaseTool` and
    `import_langchain_tool(tool) -> Skill` — bidirectional bridge to
    `langchain_core.tools.BaseTool`.
  - `expose_as_dspy_tool(skill) -> dspy.Tool` and
    `import_dspy_tool(tool) -> Skill` — bidirectional bridge to
    `dspy.Tool` with a `{str, int, float, bool}` ↔ JSON Schema type
    mapping.
  - `expose_as_hf_tool(skill) -> transformers.Tool` — export-only
    bridge to HuggingFace `transformers.Tool` (import direction
    deferred to v0.3.4 batch3).
  - `expose_as_openhands_action(skill) -> openhands.events.Action` —
    export-only bridge to OpenHands actions (import direction deferred
    to v0.3.4 batch3).
- `cantus.adapters._remote_skill._RemoteSkillBase` — private shared
  base for every `import_*` adapter. Subclass to add new `import_*`
  bridges without re-implementing the v0.3.0 `Skill.spec_for_llm()`
  shape contract or the `is_remote = True` marker. The class is private
  (leading underscore in the module name) and is intentionally NOT
  re-exported from `cantus.adapters.__init__`.
- `cantus.adapters.mcp_client._RemoteSkill` now inherits from
  `_RemoteSkillBase` — refactor only; v0.3.2 observable behaviour
  remains byte-identical and the existing `test_mcp_client.py`
  test suite passes without modification.
- Four new extras groups in `pyproject.toml`:
  - `cantus[langchain]` → `langchain-core>=0.3,<1`
  - `cantus[dspy]` → `dspy-ai>=2.5,<3`
  - `cantus[huggingface]` → `transformers>=4.40,<5`
  - `cantus[openhands]` → `openhands>=1.16,<2`
  Each adapter module gates on its respective SDK at import time; a
  missing SDK surfaces as `ImportError("... pip install cantus[<name>]")`.

### Unchanged

- All v0.3.0 / v0.3.1 / v0.3.2 imports continue to resolve identically.
- `Skill.spec_for_llm()` JSON shape stays
  `{"name", "description", "args_schema"}` before and after any
  `cantus.adapters.*` submodule is imported — the existing
  `test_skill_spec_for_llm_invariant.py` contract is extended to cover
  all nine adapter modules (3 v0.3.2 + 5 v0.3.3).
- `Registry.KINDS` remains `("skill",)` — batch2 adapters do NOT
  introduce a new protocol kind.
- The `providers` aggregator continues to install only OpenAI /
  Anthropic / Google / Groq; the four batch2 extras require explicit
  opt-in.

## [0.3.2] - 2026-05-18

MINOR release. **MINOR additive — no BREAKING.** Adds the
`cantus.adapters` subpackage with three MVP bridges: MCP server +
MCP client + Anthropic Memory tool dict. All v0.3.0 and v0.3.1
imports, constructors, and behaviours remain byte-identical.

### Added

- `cantus.adapters` subpackage with three top-level callables:
  - `export_as_mcp_server(skills, *, name, version) -> McpServer`
    wraps cantus Skills as a stdio / streamable-HTTP MCP server.
  - `import_mcp_server(*, transport, command_or_url) -> list[Skill]`
    connects to a remote MCP server and returns each remote tool as
    a cantus Skill with `is_remote = True`.
  - `expose_as_anthropic_memory_tool(memory) -> dict` returns the
    Anthropic Memory tool spec dict (4-action `view`/`create`/
    `str_replace`/`delete`); pure-Python, no SDK dependency.
- `cantus[mcp]` extras pinning `mcp>=0.1,<2` — required for any
  `cantus.adapters.mcp_*` use; `expose_as_anthropic_memory_tool`
  works in the core install.
- `cantus.adapters.mcp` gate module that raises `ImportError("...
  pip install cantus[mcp]")` when the SDK is missing.
- `Skill.is_remote: bool = False` class attribute; MCP-imported
  Skills override to `True`. The marker is NOT leaked into
  `spec_for_llm()` — v0.3.0 shape contract `{"name", "description",
  "args_schema"}` is preserved across adapter import and use.

### Security

- `export_as_mcp_server` rejects `name` / `version` values that fail
  the regex `^[A-Za-z0-9][A-Za-z0-9._-]*$` (length 1-64) — guards
  against JSON-RPC payload injection.
- `import_mcp_server(transport="stdio", ...)` rejects shell
  metacharacters (`|`, `>`, `<`, `&`, `;`, `$`, backtick, newline)
  in `command_or_url` — `subprocess.Popen` is never invoked via a
  shell.
- `import_mcp_server(transport="http", ...)` rejects URLs whose
  scheme is not `http` / `https` or whose netloc is empty.
- `McpServer.run(transport="http")` fails loud with
  `OSError("Address already in use")` on a busy port; the framework
  does NOT silently hang or retry.

### Unchanged

- All v0.3.0 / v0.3.1 imports continue to resolve identically.
- `Skill.spec_for_llm()` JSON shape stays
  `{"name", "description", "args_schema"}` before and after any
  `cantus.adapters` submodule is imported.
- `Registry.KINDS` remains `("skill",)` — adapters do NOT introduce
  a new protocol kind.

## [0.3.1] - 2026-05-18

MINOR release. **PATCH-equivalent additive — no BREAKING.** Adds the
Memory dual-tier API, the `Soul` identity abstraction, and an opt-in
JSON-Lines persistence plug for `EventStream`. All v0.3.0 imports,
constructors, and behaviours remain byte-identical when the new
keywords / classes are not used.

### Added

- `cantus.protocols.memory.MarkdownMemory(path, top_k=10)` — file-backed
  lower-tier Memory with frontmatter chunks and a resolve-then-classify
  safe-path policy that rejects path traversal, Unix system roots
  (`/etc`, `/sys`, `/proc`, `/dev`, `/root`, plus macOS `/private/*`
  canonical equivalents), FIFO / socket / block-device entries, and
  Windows UNC paths.
- `cantus.protocols.memory.AutoMemory(backend)` — upper-tier wrapper
  that exposes 4 LLM-facing `Skill` tools (`view`, `create`,
  `str_replace`, `delete`) mirroring the Anthropic Memory tool spec.
  `AutoMemory` uses composition (NOT inheritance) and returns a cached
  `tools` list whose docstring carries the literal `"LLM has full CRUD
  access"` foot-gun warning.
- `cantus.identity.Soul` and `Soul.from_file(path)` / `Soul.from_text(text)`
  parsers for the six-section SOUL.md format (`Name & Role`,
  `Personality`, `Rules`, `Tools`, `Output format`, `Handoffs`).
  Case-sensitive H2 matching; failures raise `SoulParseError` with
  `missing_sections`, `duplicates`, and `unexpected` lists.
- `cantus.core.event_stream_persistence.JsonLinesPersistence(path)` —
  optional append-only JSON-Lines persistence plug with `os.fsync` after
  every write, POSIX `0o600` file mode on first creation, and a
  serialise-before-open contract that prevents partial writes on
  non-serialisable input.
- `Agent.__init__` now accepts a keyword-only `soul: Soul | None = None`.
  When supplied, the agent prepends `soul.to_system_prompt() + "\n\n"`
  to the system prompt; when `None` (default), system-prompt construction
  is byte-identical to v0.3.0.
- `Turn` dataclass gains two optional metadata fields: `timestamp:
  datetime | None` and `type: Literal["user", "assistant"] | None`. The
  `type` Literal is restricted to the two derivable values; `"system"`
  and `"tool"` are explicitly rejected to keep `Turn` semantically
  unambiguous. Whitespace-only Turn(user="   ", assistant="") raises
  `ValueError("empty Turn ...")`.

### Unchanged

- All v0.3.0 imports continue to resolve identically (`from cantus
  import Skill, Memory, Agent, skill`, `from cantus.hooks import ...`,
  `from cantus.workflows import ...`).
- `from cantus import memory` and `from cantus import register_memory`
  still raise `ImportError` — Memory remains class-only entry per the
  v0.3.0 `agent-protocols` Requirement.
- In-memory `EventStream` is unchanged; `JsonLinesPersistence` is a
  separate opt-in plug that host code drives explicitly.

## [0.3.0] - 2026-05-18

MAJOR release. **BREAKING** — protocol surface reorganized: `Analyzer` and
`Validator` are demoted from top-level protocol kinds to `Skill` pre/post hook
helpers; the `@workflow` decorator is removed and replaced by explicit
`cantus.workflows` building blocks (`PromptChain`, `Router`, `Parallel`,
`OrchestratorWorker`, `EvaluatorOptimizer`). See
[`MIGRATION_v0.2_to_v0.3.md`](./docs/migrations/MIGRATION_v0.2_to_v0.3.md) for the mechanical
conversion recipe.

### BREAKING

- `from cantus import Workflow, workflow, register_workflow` → `ImportError`.
  `cantus.protocols.workflow` is hard-removed.
- `from cantus import Analyzer, Validator, analyzer, validator,
  register_analyzer, register_validator` → `ImportError`. Use
  `from cantus.hooks import …` instead.
- `Registry.KINDS` shrunk from `("skill", "analyzer", "validator", "workflow")`
  to `("skill",)`. `Registry.register("analyzer"|"validator"|"workflow", …)`
  raises `ValueError` with a migration hint pointing at `pre_hook=` / `post_hook=`
  / `cantus.workflows`.
- The agent loop no longer scans four protocol kinds. `Agent._dispatch_skill`
  now performs a single `registry.lookup("skill", …)` followed by a linear
  `pre_hook → body → post_hook` chain.
- `@debug` no longer accepts `@workflow` as a stack target (it can't — the
  decorator no longer exists). Still works on `@skill`, `@analyzer`,
  `@validator`.

### Added

- `cantus.hooks` submodule: re-exports `analyzer`, `validator`, `Analyzer`,
  `Validator`, `Result`, and `ReservedValidatorNameError` from a single
  namespace that emphasises their hook-helper role.
- `cantus.workflows` package: five orchestration primitives ported from
  Anthropic's *Building Effective Agents* playbook. Each is a plain Python
  class with a `.run(input) → output` method; none of them touch the runtime
  registry.
- `Skill` instances gain `_pre_hook` and `_post_hook` attributes. The `@skill`
  decorator now accepts both bare (`@skill`) and parameterised
  (`@skill(pre_hook=…, post_hook=…)`) forms.
- `Skill.spec_for_llm()` JSON shape is preserved — top-level keys remain
  exactly `{"name", "description", "args_schema"}` regardless of hook
  attachment. A fixture-backed snapshot test guards this for downstream
  adapter consumers (v0.3.2 `cantus-adapter-layer`).

### Changed

- `Agent._dispatch_skill` body shrunk and straight-lined: no per-kind
  `if`/`elif` ladder, no four-kind fallback scan. Hook exceptions are wrapped
  as `ToolErrorObservation` with `pre_hook` / `post_hook` labels in the
  message. A `post_hook` returning `Result(ok=False, …)` still produces a
  `ValidationErrorObservation` carrying the hook function's name.
- `@analyzer` and `@validator` decorators are no longer registry side-effects;
  they return reusable callable helpers. The `RESERVED_VALIDATOR_NAMES` guard
  (`non_empty_final_answer`, `action_parse`) continues to apply.

### Removed

- `cantus.protocols.workflow` module (hard-removed; no deprecated shim).
- `Workflow` class, `@workflow` decorator, `register_workflow` function.
- Top-level re-exports of `Analyzer`, `Validator`, `analyzer`, `validator`,
  `register_analyzer`, `register_validator` from the `cantus` package.

## [0.2.1] - 2026-05-17

PATCH release that completes the v0.2.0 multi-provider scope. v0.2.0 shipped
OpenAI + Anthropic; this release adds Google Gemini, Groq, and NVIDIA NIM
direct-connect adapters. The dual-tier `ChatModel` Protocol, `ChatModelAsHandle`
bridge, `load_chat_model` factory, and Environment profiles from v0.2.0 are
**unchanged** — this is purely additive.

### Added

- **`GoogleChatModel` adapter** (`cantus.model.providers.google`) — direct
  adapter against the `google-genai` SDK (`from google import genai`,
  `client.models.generate_content`). Resolves API key from explicit
  `api_key=` kwarg then `GOOGLE_API_KEY` env var; raises `MissingAPIKeyError`
  when both are absent. Extracts system messages as the top-level
  `system_instruction=` kwarg via `to_google_messages`. Translates
  `assistant` → Gemini `model` and `tool` → Gemini `function` with
  `function_response` parts.
- **`GroqChatModel` adapter** (`cantus.model.providers.groq`) — direct adapter
  against the `groq` SDK's Chat Completions endpoint. Reuses the existing
  `to_openai_messages` / `from_openai_response` pure functions (Groq is
  OpenAI-compatible at the wire layer). Resolves `GROQ_API_KEY` from env.
- **`NvidiaChatModel` adapter** (`cantus.model.providers.nvidia`) — thin
  subclass of `OpenAIChatModel` that hard-codes
  `base_url="https://integrate.api.nvidia.com/v1"` and reads `NVIDIA_API_KEY`.
  All `chat` / `stream` / translator behavior is inherited unchanged.
- **`to_google_messages` / `from_google_response` translators**
  (`cantus.model.providers._translate`) — pure functions for Gemini's
  `contents` / `parts` wire shape. Maps Gemini `STOP` / `MAX_TOKENS` /
  `SAFETY` / `TOOL_CALL` finish reasons to cantus stop reasons.
- **`google` and `groq` optional extras** in `pyproject.toml` with pinned
  upper bounds: `google = ["google-genai>=0.3,<1"]`,
  `groq = ["groq>=0.11,<1"]`. The `providers` aggregator now installs all
  four primary adapters (`cantus[openai,anthropic,google,groq]`).
- **`scripts/audit_cassettes.sh`** — secret-pattern scan for provider VCR
  cassettes; extends the cantus-distribution Pre-push security audit
  (Authorization / Bearer / `x-api-key` / `x-goog-api-key` / `sk-` / `hf_` /
  `ghp_` / `AIza` / `AKIA` patterns). Closes the v0.2.0 follow-up to bring
  cassette paths into the pre-push security gate.
- **`notebooks/multi_provider_smoke_batch2.ipynb`** — release-time human
  smoke for Google / Groq / NVIDIA (chat + stream each).

### Changed

- `load_chat_model` factory `_REGISTRY` extended from two to five providers
  (`openai`, `anthropic`, `google`, `groq`, `nvidia`). Unknown-prefix
  `ValueError` now lists all five supported prefixes.
- `load_chat_model("nvidia/...")` missing-extras hint points at
  `pip install cantus[openai]` (the OpenAI SDK is the actual runtime
  dependency), **not** a phantom `cantus[nvidia]` group.
- `cantus.__version__` bumped from `0.2.0` to `0.2.1`.
- `README.md` and `README.zhTW.md` "Multi-provider quickstart" sections gain
  Google, Groq, and NVIDIA quickstart code blocks (byte-identical between
  language variants, matching the v0.2.0 contract).

### Notes

- **NVIDIA NIM ships through `cantus[openai]`**, by design. NIM's endpoint
  is OpenAI Chat Completions-compatible (`base_url=...`), so the adapter is
  a thin subclass of `OpenAIChatModel`. Opening a dedicated `cantus[nvidia]`
  extras would mislead users into installing a phantom `nvidia` SDK package.
- **Google adapter uses the new `google-genai` SDK**, not the legacy
  `google-generativeai`. Import path is `from google import genai`. The two
  SDKs share the `google.*` namespace but expose different APIs
  (`client.models.generate_content` vs. `GenerativeModel(...).generate_content`).
  The legacy SDK is intentionally unsupported — silently falling back would
  surface as an obscure `AttributeError` rather than a clear `ImportError`.
- **Groq SDK pin `groq>=0.11,<1`** acknowledges Groq's tool-use schema
  churn during 2025–2026. Re-record cassettes when bumping the upper bound.
- **LiteLLM is still not a dependency** at any layer (v0.2.0 decision —
  「不引入 LiteLLM」— driven by the 2026-03 LiteLLM 1.82.7/1.82.8
  supply-chain incident). Direct adapters keep the supply-chain surface
  auditable per provider.
- **`google-generativeai` is still not a dependency** at any layer
  (intentional, see Google adapter note above).
- **No `[nvidia]` extras** — `pip install cantus[nvidia]` is intentionally
  unresolvable so users hit a clear pip error rather than a misleading
  installation path; README and the factory's missing-extras hint both
  direct users to `cantus[openai]`.

## [0.2.0] - 2026-05-17

First framework-化 minor release. Introduces the **dual-tier API** (ARCH-1)
that the discussion `openspec/discussions/cantus-framework-shift.md` froze on
2026-05-17 as the design principle for all v0.2+ work. v0.1.x notebooks and
the existing `mount_drive_and_load()` entry point remain **100% behavior- and
signature-compatible** — no `DeprecationWarning` is emitted in v0.2.0.

### Added

- **Tier 2 `ChatModel` Protocol** (`cantus.model.chat`) — chat-style
  multi-provider interface with `chat(messages, tools=None) -> ChatResponse`
  and `stream(messages, tools=None) -> Iterator[str]`. Three companion
  dataclasses: `Message` (role + content + tool_calls), `ToolCall` (id, name,
  parsed-JSON arguments), and `ChatResponse` (message + stop_reason + usage +
  provider-native `raw` escape hatch). Re-exported at top-level `cantus`.
- **`ChatModelAsHandle` bridge** (`cantus.model.bridge`) — wraps a Tier 2
  `ChatModel` so it satisfies the existing Tier 1 `ModelHandle` Protocol,
  letting any `Agent` consume a cloud provider without a single line of
  Agent change.
- **`load_chat_model("provider/model_id")` factory** (`cantus.model.factory`)
  — lazy-import dispatch with friendly missing-extras errors of the form
  `pip install cantus[openai]`. v0.2.0 accepts the `openai` and `anthropic`
  prefixes; unknown prefixes raise `ValueError` naming the supported set.
- **`OpenAIChatModel` adapter** (`cantus.model.providers.openai`) — direct
  adapter against the `openai` SDK's Chat Completions API (not the Responses
  API; revisit in v0.3.x). Accepts `base_url` from day one so v0.2.1 NVIDIA
  NIM can reuse it without an API change. Resolves API key from explicit
  `api_key=` kwarg then `OPENAI_API_KEY` env var; raises `MissingAPIKeyError`
  with a Chinese guidance message when both are absent.
- **`AnthropicChatModel` adapter** (`cantus.model.providers.anthropic`) —
  direct adapter against the `anthropic` SDK's Messages API. Correctly
  extracts system messages from the `messages` list and passes them as the
  top-level `system=` kwarg. Same auth resolution + `MissingAPIKeyError`
  shape as the OpenAI adapter, against `ANTHROPIC_API_KEY`.
- **Environment profile module** (`cantus.env`) with three classes:
  `ColabEnvironment` (mounts Drive when in Colab, then loads locally with
  4-bit quantization — equivalent to the legacy `mount_drive_and_load`),
  `LocalEnvironment` (same load path, never mounts Drive), and
  `CloudOnlyEnvironment` (refuses to load locally; redirects callers to
  `load_chat_model('provider/...')` and verifiably does NOT import
  transformers / bitsandbytes / torch).
- **Three new optional-dependency groups** in `pyproject.toml`:
  `openai` (`openai>=1.50,<2`), `anthropic` (`anthropic>=0.40,<1`), and
  `providers` (aggregator pulling both). The `dev` group gains
  `pytest-recording>=0.13` and `respx>=0.21`.
- **ARCH-2 integration smoke test** (`tests/test_integration_smoke.py`)
  proves that `import cantus` does NOT transitively load `openai` or
  `anthropic`, and that the SDK only loads on first `_get_client()` call —
  protecting the Tier 1 teaching path from cloud-SDK import cost.
- **Multi-provider quickstart README section** in both `README.md` and
  `README.zhTW.md`, with byte-identical OpenAI + Anthropic code blocks.
  v0.1.x Gemma quickstart preserved unchanged above it.
- **Manual smoke notebook** `notebooks/multi_provider_smoke.ipynb` that the
  release manager runs by hand against real provider endpoints before
  tagging v0.2.0 (one cell each for OpenAI / Anthropic chat + stream + a
  bridge round-trip through `Agent`).

### Changed

- **`mount_drive_and_load()`** internally refactored to a thin delegate of
  `ColabEnvironment().prepare_model(...)`. Signature, return type, exception
  types (`ValueError`, `MountError`, `ModelNotFoundError`), Chinese error
  messages, and `CANTUS_MODEL_ROOT` environment variable resolution are
  byte-for-byte preserved. **No `DeprecationWarning` is emitted** —
  v0.1.x notebooks run unchanged on v0.2.0. The existing
  `tests/test_loader.py` suite passes without a single modification.
- **`cantus.__init__`** exports the new Tier 2 symbols (`ChatModel`,
  `Message`, `ToolCall`, `ChatResponse`, `ChatModelAsHandle`,
  `load_chat_model`) plus the three Environment profiles. The version
  string is bumped to `0.2.0`. `AgentState` is now also re-exported for
  consistency with `Agent`.

### Notes

- **No LiteLLM at any layer.** The 2026-03 LiteLLM supply-chain compromise
  (malicious code in versions 1.82.7 / 1.82.8) makes adding LiteLLM as
  either a hard or optional dependency a non-trivial governance burden:
  the framework would need to ship its own version-range check, document a
  refusal policy, and educate users on detecting bad versions. v0.2.0
  instead ships direct provider SDK adapters with their own optional
  extras, accepting the trade-off of writing one adapter per provider in
  exchange for a clean supply-chain story. See
  `openspec/discussions/cantus-framework-shift.md` lines 290 and 359–367
  for the framing.
- **ARCH-1 dual-tier API** is now a load-bearing principle. Tier 1
  (`ModelHandle.generate(prompt) -> str`) stays the teaching entrypoint
  because students should be able to plug in any `.generate`-shaped object
  including a 5-line mock. Tier 2 (`ChatModel.chat / stream / tool use`)
  is the industry-aligned surface. The two MUST connect through the
  explicit `ChatModelAsHandle` bridge — `Agent` is **not** taught to
  recognise `ChatModel`, because adding an `isinstance` branch would
  pollute Tier 1 with Tier 2 knowledge.
- **Test strategy: SDK-level mocks, not VCR cassettes (yet).** Provider
  contract tests under `tests/providers/` use `monkeypatch` on the SDK
  client classes rather than recorded HTTP cassettes. CI does not hold any
  real API keys; hand-crafted cassettes were rejected as fragile vs. the
  signal they would carry. The cassette infrastructure (`conftest.py` with
  `filter_headers` for `authorization` / `x-api-key` / `api-key` /
  `x-goog-api-key`, and `record_mode='none'`) IS in place so v0.2.1 can
  record real cassettes when adding Google / Groq / NVIDIA against the
  same gate. **Follow-up for v0.2.1**: when the first real cassettes
  land, extend the cantus-distribution pre-push secret-pattern hook
  (currently `sk-`, `Bearer `, `api_key`, `authorization:`) to cover
  `tests/providers/cassettes/**` paths.
- **Deferred to v0.2.1** (`cantus-multi-provider-di-batch2`): Google
  (`google-genai`, NOT the older `google-generativeai`), Groq, and
  NVIDIA NIM (which is the `openai` SDK pointed at
  `https://integrate.api.nvidia.com/v1` — `OpenAIChatModel.base_url`
  already supports this from day one).
- **Deferred to v0.3.x**: Anthropic content blocks (images, citations,
  thinking) — currently reachable via `ChatResponse.raw`. OpenAI Responses
  API. Tool-call streaming deltas (`stream()` yields text only).
- **Deferred to v0.4.1**: unified secret management via `pydantic-settings`
  (belongs to the `cantus-serve-security` capability — pulling it forward
  would have broken the planned capability ordering).

## [0.1.4] - 2026-05-17

Documentation-only release that bundles two long-standing dev/contributor needs
into a single patch tag: the cantus internal LLM Wiki (a curated knowledge base
for contributors and LLM agents working on the framework), and the previously
unreleased Traditional Chinese README variant carried over from commit
`744b4a7`. **No code changes, no API changes** — runtime, protocols, grammar,
and model loader are byte-for-byte identical to `v0.1.3`.

### Added

- **`docs/llm_wiki/` internal developer knowledge base** with `research/`,
  `coding_style/`, `architecture/`, and `future_work/` sections. Every research
  entry pins verified source URLs (10 entries spanning Anthropic Building
  Effective Agents, OpenClaw, OpenHarness, OpenHands SDK, SOUL.md, MCP, the
  LiteLLM March 2026 supply-chain incident, FastAPI + Pydantic, Cloudflare
  Tunnel vs ngrok, and Google Chat HTTP/Pub-Sub). The `coding_style/` section
  anchors on Linus Torvalds' four philosophical principles with a Python
  adaptation table and a worked indirect-pointer linked-list example. The
  `architecture/` section ships the authoritative ARCH-1 (two-tier API) and
  ARCH-2 (10-item cross-capability integration audit) definitions that every
  v0.2+ change proposal will link back to. The `future_work/` roadmap
  enumerates the 9 ordered changes planned through v0.5.0. Scaffolded via the
  `/wiki` suite (`wiki-init` with a custom `.profile.yaml` that overrides the
  shipped `research` profile to add `required_dirs` for the four cantus
  categories) and validated via `wiki-validator` on every commit.
- **`README.zhTW.md` Traditional Chinese variant** with bidirectional language
  switch (carries over commit `744b4a7` from v0.1.3-1, previously unreleased).
  The English and Traditional Chinese READMEs share byte-identical Install
  commands, Quickstart code, and Open-in-Colab URL fragments so copy-paste
  produces identical behavior across both variants. Both READMEs gain a new
  link to `docs/llm_wiki/index.md` in their Documentation section, marking the
  wiki as the developer / contributor entry point.

## [0.1.3] - 2026-05-11

This release bundles ready-to-run Colab notebooks and visual identity assets into
the cantus repository itself, and rewrites the README around a hero banner with
an Open-in-Colab call-to-action. **No code changes, no API changes** — the
framework runtime, protocols, grammar, and model loader are byte-for-byte
identical to `v0.1.2`. The release is purely distribution + documentation.

### Added

- **`notebooks/task_template.ipynb`.** End-user notebook with the four-cell
  contract from the `task-template` capability: mount Drive → pick variant +
  install Cantus + load model → write protocols → run agent → Inspector
  replay. Pre-wired to `cantus_version = "v0.1.3"` and `model_variant = "E4B"`,
  with the embedded E2B retry guidance markdown. Drive paths are presented as
  generic `@param` form fields so any administrator can point the notebook at
  the directory they populated.
- **`notebooks/admin_setup.ipynb`.** Administrator-facing one-time setup
  notebook that mirrors `google/gemma-4-E2B-it` and `google/gemma-4-E4B-it`
  from Hugging Face Hub to a Drive directory. The cell-zero header identifies
  the audience as administrator (中文：管理者) — no role-specific organization
  labels. Five-step structure (mount Drive → optional HF login → download both
  variants → verify files → optional smoke test) plus an advanced
  pre-quantised storage appendix.
- **`notebooks/README.md`.** Index for the bundled notebooks with audience
  matrix and Open-in-Colab badge URLs pinned to the `v0.1.3` tag.
- **`assets/banner_hero.jpeg`.** Brand-identity hero banner (chorus + Cantus
  wordmark + five protocol icons) committed as a binary blob. Referenced from
  the README via the repo-relative path `assets/banner_hero.jpeg`.
- **`assets/banner_protocols.jpeg`.** Five-protocol overview banner (musical
  staff weaving Skill / Analyzer / Validator / Workflow / Memory icons)
  committed as a binary blob. Referenced from the README immediately above the
  five-protocol introductions.

### Changed

- **`README.md` rewritten.** Top of the document now opens with the hero
  banner, a badge bar (release `v0.1.3`, ECL-2.0 license, Open-in-Colab), an
  Open-in-Colab CTA pointing at `notebooks/task_template.ipynb`, and a
  five-minute "open in Colab" path table. The five-protocol overview now
  appears below the inline `assets/banner_protocols.jpeg` reference. Install
  command examples bump from `@v0.1.1` / `@v0.1.2` to `@v0.1.3`. The existing
  30-second Quickstart, Documentation links, and License section are
  preserved.
- **`llms.txt`.** New "Versioning" section names the current `v0.1.3` install
  command and points external LLMs at the Open-in-Colab notebook URL. The
  remaining priming content (public API surface, five-protocol templates,
  tool-call grammar, style rules) is unchanged.
- **`cantus.__version__`** bumps from `"0.1.2"` to `"0.1.3"`.
- **`pyproject.toml`** `version` bumps from `"0.1.2"` to `"0.1.3"`.

### Notes

- **No code changes.** `cantus/core/`, `cantus/protocols/`, `cantus/grammar/`,
  and `cantus/model/` are byte-for-byte identical to v0.1.2. The pytest suite
  retains the v0.1.2 baseline of 95 passed / 2 skipped. v0.1.2 users upgrading
  to v0.1.3 do not need to change any import, any `Agent.run` call site, any
  `@skill` / `@analyzer` / `@validator` / `@workflow` definition, or any
  `Memory` subclass.
- **No API changes.** The public surface listed in `cantus.__init__.py`
  `__all__` is unchanged. No new exports, no removed exports, no signature
  changes.
- The Open-in-Colab badge URLs hardcode the `v0.1.3` tag. Future releases will
  bump those URLs alongside the `cantus_version` pin and `pyproject.toml`
  version string — `grep -nF '@v0.1.3'` and `grep -nF 'blob/v0.1.3/'` give the
  complete list of strings to update.

## [0.1.2] - 2026-05-11

This release implements the five failure-handling Requirements added to the
`agent-runtime` canonical spec by the `agent-loop-empty-finalanswer-hardening`
change, plus the `errors.md` cookbook section mandated by the `api-docs`
canonical spec. The originating bug observation: Gemma 4 E2B (sub-3B variant)
short-circuits `agent.run` on iteration 1 by emitting an empty `FinalAnswerAction`
without calling any skill. v0.1.2 closes that loophole from four angles
(schema-level, runtime-level, framework defaults, documentation).

### Added

- **`FinalAnswerAction.answer` is non-empty (schema + runtime).** The
  `cantus/grammar/tool_call.py` schema now constrains the `final_answer` JSON
  string with `{"type": "string", "minLength": 1}`, so grammar-constrained
  decoders (`outlines`, `xgrammar`) reject empty answers at decode time. The
  `parse_tool_call()` runtime check enforces the same invariant for callers who
  bypass the grammar. When either layer trips, the agent loop appends a
  `ValidationErrorObservation(validator_name="non_empty_final_answer",
  feedback="FinalAnswerAction.answer must be non-empty after str.strip(); call a
  skill or write a substantive answer")` to the EventStream and continues.

- **`Action parse failures fall back to ValidationErrorObservation`.** Malformed
  JSON, missing `action` field, an `action` object that contains neither
  `skill_name` nor `final_answer`, and an unknown `skill_name` at parse time all
  produce `ValidationErrorObservation(validator_name="action_parse",
  feedback=<three-segment>)`. The feedback format is a closed contract:

  1. First line: `error_type: <json_syntax|missing_field|unknown_skill>`
     (case-sensitive, closed vocabulary).
  2. Optional `detail:` line with a one-sentence explanation.
  3. `raw_output_preview:` block with up to 500 characters of the offending
     raw output; longer payloads are truncated and suffixed with the literal
     token `…[truncated]`. Newlines in the raw output are preserved as the
     two-character sequence `\n` for greppability.

- **`MaxIterationsObservation.partial_state` (deep copy).** When `agent.run`
  exhausts `max_iterations` without producing a `FinalAnswerAction`, it now
  appends `MaxIterationsObservation(iterations=N, last_action_summary=...,
  partial_state=<deep copy of EventStream>)` as the final event. The
  `partial_state` is a `copy.deepcopy` of the stream as it stood *before* the
  observation was appended, so caller mutation cannot leak back into subsequent
  `agent.run` invocations. The framework never raises an exception nor
  fabricates a `FinalAnswerAction` on this path.

- **`Default loop budgets and small-model recommendation`.** `Agent.run`
  defaults remain `max_iterations=8`, `max_retries=3` (unchanged from v0.1.1).
  The `Agent.run` docstring now records the sub-3B caller-supplied override:
  Gemma 4 E2B and other sub-3B variants benefit from `max_iterations=12`. This
  is documentation, not a framework default — `max_iterations=12` does NOT
  apply unless the caller passes it explicitly.

- **`Validator name vocabulary is closed and case-sensitive`.** New module-level
  constant `cantus.protocols.validator.RESERVED_VALIDATOR_NAMES = frozenset({
  "non_empty_final_answer", "action_parse"})` plus a new
  `ReservedValidatorNameError` (subclass of `ValueError`). The `@validator`
  decorator and `register_validator()` function-pass entry both reject
  collisions case-sensitively. User code attempting to register a validator
  named `non_empty_final_answer` or `action_parse` raises immediately at
  registration — no silent rename, no warning-only fallback.

- **`cantus.__version__ = "0.1.2"`** as a public module attribute.

- **`tests/test_failure_handling.py`** — 17 new pytest cases covering all five
  Requirements above, including round-trip stream assertions and the deep-copy
  isolation property.

- **`docs/cookbook/errors.md` section 8 (`空 FinalAnswer 與小模型 robustness`).**
  Four-point cookbook entry (schema minLength → runtime fallback → sub-3B
  `max_iterations=12` recommendation → EventStream replay worked example)
  designed for NotebookLM upload + grammar-constrained retry diagnosis.

### Changed

- **BREAKING: malformed JSON from the model no longer becomes a
  `FinalAnswerAction(answer=raw_output)`.** v0.1.1 silently wrapped raw text
  as a final answer when `json.loads` failed; v0.1.2 returns a
  `ValidationErrorObservation(validator_name="action_parse",
  error_type=json_syntax)` from `Agent.step` and lets the loop retry. The
  `Agent.step` return type is now `Union[Action, Observation]`; callers that
  pattern-matched `Action` exclusively need to widen their match.

- **BREAKING: unknown `skill_name` at parse time produces a
  `ValidationErrorObservation` instead of `ToolErrorObservation`.** v0.1.1
  let unknown skill names flow through `_dispatch_skill` which then emitted
  `ToolErrorObservation`; v0.1.2 catches them in `_parse_action` and emits
  `ValidationErrorObservation(validator_name="action_parse",
  error_type=unknown_skill)` instead. `ToolErrorObservation` remains the
  response for runtime dispatch failures (registered skill that raises at
  call time, args validation failure).

- **`pyproject.toml` version is now `0.1.2`** (the v0.1.1 git tag was
  pushed without bumping the in-source version; this release fixes that
  drift).

### Fixed

- The empty-`FinalAnswerAction` short-circuit bug originally observed on
  Gemma 4 E2B inside `examples/01_book_recommender/notebook.ipynb` is now
  framework-side hardened. Students who select E2B see retry events in their
  EventStream instead of a silently-empty answer.

### Spec / Doc Notes

- This release brings the cantus codebase into conformance with the
  `Effective Version` clauses in `colab-llm-agent/openspec/specs/agent-runtime/spec.md`,
  `openspec/specs/api-docs/spec.md`, and `openspec/specs/task-template/spec.md`.
  All five `agent-runtime` Requirements (`FinalAnswerAction.answer is
  non-empty`, `Action parse failures fall back to ValidationErrorObservation`,
  `max_iterations exhaustion appends MaxIterationsObservation`, `Default loop
  budgets and small-model recommendation`, `Validator name vocabulary is
  closed and case-sensitive`) and the `api-docs` `errors.md` cookbook
  Requirement now have shipping implementations.

- The `api-docs` spec references the cookbook section under
  `docs/api/cookbook/errors.md`; the actual cantus repo layout uses
  `docs/cookbook/errors.md` (no `api/` segment). This release appends the new
  section to the existing real-path file. The spec/repo path discrepancy is a
  pre-existing inconsistency that predates this change and is not addressed
  here; a future follow-up change is expected to either restructure cantus
  docs to `docs/api/` or amend the spec path.

## [0.1.1] - 2026-05-11

### Fixed

- `cantus.mount_drive_and_load` and `load_gemma` public wrappers now correctly
  pass through `**kwargs` (notably `drive_root`) to the underlying loader.

## [0.1.0] - 2026-05-11

### Added

- Initial release: framework extracted from `colab-llm-agent` and published as
  the standalone `schola-cantorum/cantus` repository under ECL 2.0.
- Core: `Action` / `Observation` dataclass hierarchy, `EventStream`,
  `Agent.step` / `Agent.run` bounded loop, `Registry`, `Result`.
- Protocols: `Skill`, `Analyzer`, `Validator`, `Workflow` (decorator,
  function-pass, class-first), `Memory` (class-only base + `ShortTermMemory`
  / `BM25Memory` / `EmbeddingMemory`), `@debug` decorator.
- Grammar: `cantus.grammar.tool_call.build_schema()` and `parse_tool_call()`
  for JSON-shape tool-call constraints with free-form `thought`.
- Model: `cantus.model.loader.mount_drive_and_load` for Colab + Drive
  workflows.
- Docs: `docs/overview.md`, `docs/quickstart.md`, `docs/protocols/*.md`,
  `docs/cookbook/*.md`, `docs/llms-txt.md`, plus `llms.txt` at repo root.

[#37]: https://github.com/schola-cantorum/cantus/pull/37
[#44]: https://github.com/schola-cantorum/cantus/pull/44
[#49]: https://github.com/schola-cantorum/cantus/pull/49
[#50]: https://github.com/schola-cantorum/cantus/pull/50
[#57]: https://github.com/schola-cantorum/cantus/pull/57
[#58]: https://github.com/schola-cantorum/cantus/pull/58
[#59]: https://github.com/schola-cantorum/cantus/pull/59
[#60]: https://github.com/schola-cantorum/cantus/pull/60
[#61]: https://github.com/schola-cantorum/cantus/pull/61
[#62]: https://github.com/schola-cantorum/cantus/pull/62
[#63]: https://github.com/schola-cantorum/cantus/pull/63
[#64]: https://github.com/schola-cantorum/cantus/pull/64
[#65]: https://github.com/schola-cantorum/cantus/pull/65
[#68]: https://github.com/schola-cantorum/cantus/pull/68
[#69]: https://github.com/schola-cantorum/cantus/pull/69
[#71]: https://github.com/schola-cantorum/cantus/pull/71
[#75]: https://github.com/schola-cantorum/cantus/pull/75
[#76]: https://github.com/schola-cantorum/cantus/pull/76
[#77]: https://github.com/schola-cantorum/cantus/pull/77
[#78]: https://github.com/schola-cantorum/cantus/pull/78
[#87]: https://github.com/schola-cantorum/cantus/pull/87
[#88]: https://github.com/schola-cantorum/cantus/pull/88
[#89]: https://github.com/schola-cantorum/cantus/pull/89
[#90]: https://github.com/schola-cantorum/cantus/pull/90
[#91]: https://github.com/schola-cantorum/cantus/pull/91
[#93]: https://github.com/schola-cantorum/cantus/pull/93
[#95]: https://github.com/schola-cantorum/cantus/pull/95
[#96]: https://github.com/schola-cantorum/cantus/pull/96
[#100]: https://github.com/schola-cantorum/cantus/pull/100
[#101]: https://github.com/schola-cantorum/cantus/pull/101
[#102]: https://github.com/schola-cantorum/cantus/pull/102
[#110]: https://github.com/schola-cantorum/cantus/pull/110
[#117]: https://github.com/schola-cantorum/cantus/pull/117
[#118]: https://github.com/schola-cantorum/cantus/pull/118
[#119]: https://github.com/schola-cantorum/cantus/pull/119
[#120]: https://github.com/schola-cantorum/cantus/pull/120
[#121]: https://github.com/schola-cantorum/cantus/pull/121
[#124]: https://github.com/schola-cantorum/cantus/pull/124
[#126]: https://github.com/schola-cantorum/cantus/pull/126
[#127]: https://github.com/schola-cantorum/cantus/pull/127
[#128]: https://github.com/schola-cantorum/cantus/pull/128
[#129]: https://github.com/schola-cantorum/cantus/pull/129
[#130]: https://github.com/schola-cantorum/cantus/pull/130
[#135]: https://github.com/schola-cantorum/cantus/pull/135
[#137]: https://github.com/schola-cantorum/cantus/pull/137
[#140]: https://github.com/schola-cantorum/cantus/pull/140
[#144]: https://github.com/schola-cantorum/cantus/pull/144
[#145]: https://github.com/schola-cantorum/cantus/pull/145
[#146]: https://github.com/schola-cantorum/cantus/pull/146
[#147]: https://github.com/schola-cantorum/cantus/pull/147
[#148]: https://github.com/schola-cantorum/cantus/pull/148
[#150]: https://github.com/schola-cantorum/cantus/pull/150
[#152]: https://github.com/schola-cantorum/cantus/pull/152
[#153]: https://github.com/schola-cantorum/cantus/pull/153
[#155]: https://github.com/schola-cantorum/cantus/pull/155
[#159]: https://github.com/schola-cantorum/cantus/pull/159
