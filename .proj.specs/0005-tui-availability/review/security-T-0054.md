# Security review：T-0054

- **範圍**：`945850b...6b09ef3`（base 與 merge-base 都是 `945850b`），branch `tickets/T-0054/no-token-in-a-crash`；沒有未提交或未追蹤的檔案。
- **做法**：一位 `harness-reviewer`（`claude-opus-5-6`，新的 context，只讀檔）列出所有候選，不受上游門檻限制。S1 由本票的 session 實跑；另一位獨立的 `harness-reviewer` 逐項過濾，結果見最後一節。
- **威脅模型**：server 或中間的任何人可能有惡意，能控制每個回應的時間、大小、編碼與內容；終端機的輸出會被別人看到。本 epic 把可用性算在內。憑證送往哪裡（OQ-027 的 K2、K3、K4）與 server 送回的內容（K7）依使用者的決定不在本票。
- **結論**：沒有 HIGH 或 MEDIUM。沒有找到 server 單獨就能讓 token 或密碼進到終端機的路徑。

| 編號 | 內容 | 嚴重度，信心 | 處置 |
|---|---|---|---|
| S1 | server 送出很深的巢狀 JSON，之後又發生一個沒料到的失敗時，Rich 畫不出變數，Textual 沒有結束程式 | LOW，高（已實跑） | **已修正。** 實跑：Python 3.13、3000 層時程式 25 秒後仍在執行，`945850b` 也一樣；3.10 不會：它不接受這麼深的 JSON，Rich 在 3.10 遇到這樣的資料也會自己放棄。第一個回應在等待第二個時改放在不顯示內容的物件裡。測試先紅後綠：`test_an_answer_that_cannot_be_printed_does_not_keep_a_crash_from_ending_the_app`，另有 mutation。等待第二個回應時當掉的報告，也因此不再有數 MB 的 server 資料 |
| S2 | 裝了 `socksio` 時，中斷或亂回的 SOCKS proxy 仍會讓 TUI 當掉（狀態 1，沒有祕密） | LOW，高（`reports/T-0054/probes/socks.txt`） | 不改：舊有行為，在定案計畫的契約清單裡 |
| S3 | `--url` 漏了 `@主機` 而密碼全是數字，或密碼含未編碼的 `/`、`?`、`#`，而它前面的部分可以當成 port（空的也算）時，httpx 把密碼當成 port：前者不遮蔽，後者連到名為使用者名稱的主機。proxy 的網址也一樣 | LOW，行為高、發生機率低 | 不改：這是合法的網址寫法，無法可靠分辨；在主機之後拒絕 `@` 會擋掉合法的路徑。計畫的「Not covered」已改正並補上。帳號經由憑證錯誤訊息出現在當機報告的情形，隨 S1 的修正消失 |
| S4 | 頁面說 token 不會寫進當掉的報告，沒有提到 `Ctrl+C` 打斷啟動的瞬間 | INFO，中 | 不改：那不是當掉；沒有找到會印出 token 的實際情形，計畫的「Where the promise ends」有寫 |
| S5 | 計畫比 CHANGELOG 多寫了兩種會當掉的設定；CHANGELOG 說安裝 `socksio` 能避免當掉，但 proxy 中斷時仍會 | INFO，中 | CHANGELOG 已概括說明「當掉過就當作已外洩」。那一句已寫進 T-0054 票裡給 T-0057 的契約清單 |
| S6 | 參數打錯時，argparse 會重複輸入的內容 | INFO，中 | 不改：使用者自己剛輸入的；計畫的「Not covered」補上 `--auth-mode` 的例子 |

## 誤報過濾

另一位獨立的 `harness-reviewer`（`claude-opus-5-6`）對照程式逐項判斷：S1 到 S6 都是真的，嚴重度都同意，S1 的修正有效且沒有改到公開介面。它補充的條件已寫進上表；完整報告在 `reports/T-0054/stage6.md`。修正之後的每個改動都經過新的複查。

## 查過、認為正確的部分

見下方報告的同名一節：祕密的出口、token 檢查、連線行為、server 的新影響、狀態、說明頁。

## 沒有涵蓋

- 相依套件掃描由 CI 的 `pip-audit` 執行；本票沒有改相依。Windows、系統 proxy 的來源、tmux 以外的終端機。

## 候選報告（原文，只降低標題層級並縮短路徑）

### T-0054 stage 7 安全審查，候選輪（candidate pass）

**範圍**：base `945850b`，HEAD `6b09ef3`（依 `manifest.txt`；我沒有 Git 工具，沒有自行核對）。pending 與 untracked 依 manifest 為無。
**方法**：只讀程式碼，沒有執行任何東西。以下全是推理，不是實測。函式庫讀的是 `.venv` 的 textual 8.2.8、rich 14.2.0、httpx 0.29.0、httpcore 1.0.9、anyio 4.16.0。

**結論**：沒有找到 High 或 Medium，也沒有找到 server 單獨就能讓 token 或 proxy 密碼進到終端機的路徑。有 3 項 Low、3 項 Info。

#### 候選發現

##### S1（Low，信心 0.55）惡意的巢狀 JSON 可以讓 Textual 印不出當機報告，TUI 不會結束
- **位置**：`cantus/tui/app.py:257-260`（`snap` 是 `_fetch` 的區域變數）、`cantus/tui/client.py:468`。函式庫端是 `textual/app.py:3285-3296`、`rich/traceback.py:556-566`、`rich/pretty.py:621-867`。
- **類別**：可用性，錯誤處理。
- **攻擊者前提**：控制 `/introspection` 的內容，而且隨後的 `/health` 要丟出沒料到的例外。server 單獨做不到後者。已知做得到的是一個惡意的 SOCKS proxy（環境裡裝了 `socksio`），它在 proxy 的信任邊界內。
- **流程**：
  1. `snap.data` 是很深的巢狀 list。Python 3.12 以上的 JSON C scanner 可能接受超過 1000 層（推論）。
  2. `health()` 丟出已清理的例外，`Worker._run` 呼叫 `_handle_exception`，`_return_code` 設成 1。
  3. `_fatal_error` 建 `Traceback(show_locals=True)`。rich 的 `_traverse` 沒有深度上限，丟出 `RecursionError`，沒有人接。
  4. `_close_messages_no_wait()` 因此沒有執行，app 繼續跑。`_over()` 看到 worker 是 ERROR，下一次輪詢又開始新的 refresh。
- **第二種形式**：同一條路上，不深但每層 5 個元素的 JSON。`locals_max_length=5` 只限制每層的寬度，1 MiB 可以展開成數十萬個節點，並在 event loop 裡同步 render，可能停很久並印出極長的報告（沒有測量）。
- **影響**：當機被吞掉或畫面停住。使用者按 `q` 後狀態仍是 1。沒有祕密外洩，因為 `RecursionError` 的鏈上只有已清理的例外。
- **是否新引入**：不是這張票造成的，`snap` 從 T-0049 就在那裡。但它影響「不論怎麼當掉都有 traceback 與狀態 1」這項承諾。
- **修法**：不要讓 `snap` 以完整資料出現在會當掉的 frame，例如讓 `FetchResult.data` 設 `field(repr=False)`（rich 會略過 `field.repr` 為假的欄位，見 `pretty.py:783-786`）。這會改變公開類別的 `repr`，要列入契約清單。
- **怎麼定案**：用 `HeldClient` 或 loopback server，讓 `snapshot()` 回 5000 層的 list，`health()` 丟 `MemoryError`。看 app 是否結束、stderr 是否有 `Traceback`。再用 5 元樹狀的 1 MiB JSON 量時間與輸出大小。在 3.10 與 3.13 各跑一次。

##### S2（Low，信心 0.8）惡意或故障的 SOCKS proxy 仍然能結束 TUI
- **位置**：`cantus/tui/client.py:450`（只接 `httpx.HTTPError` 與 `ssl.SSLError`）、`httpcore/_async/socks_proxy.py:61-64, 81-83, 97-99`。
- **類別**：可用性。
- **攻擊者前提**：使用者設了 `socks5://` proxy、裝了 `socksio`，攻擊者控制該 proxy 或它的連線。
- **流程**：proxy 中斷或回亂碼時，`socksio` 的例外或 httpcore 的 `assert` 不在 httpx 的對應表裡，經過 `_fetch` 清理後照樣離開，app 當掉。
- **影響**：TUI 結束，狀態 1，沒有祕密。計畫的契約清單已寫明這個行為（"A socks proxy that breaks off still ends the TUI"），也是舊有行為。列出來是因為本 epic 把可用性與 proxy 都放在範圍內，而且新的說明頁把 `pip install socksio` 列為修法，會讓更多學生走到這裡。
- **修法**：連線階段（`connected` 為假）而且用 SOCKS 時，把這類例外轉成 `FetchResult(error="ProxyError: …")` 固定文字。或由使用者明確接受。
- **怎麼定案**：使用者決定這是否屬於「server 不得結束 TUI」。計畫說 `probes/socks.txt` 已有實測；我沒有讀那個檔。

##### S3（Low，信心：行為 0.8、實際發生 0.3）密碼以數字開頭時，會被當成 port，網址檢查放行
- **位置**：`cantus/tui/client.py:340-345`（`_try_url`）、`:135-140`（`_masked`）、`:450-452`；`httpx/_urlparse.py:106-134, 395-419`。
- **類別**：資料外洩，輸入驗證。
- **攻擊者前提**：使用者自己打錯網址；另外要有人看到畫面，或控制被誤連的主機名稱。
- **三種情形**：
  - **a. 漏打 `@主機`**：`http://<帳號>:<1～65535 的數字密碼>`。httpx 視為合法的主機加 port，所以 client 建得起來。網址裡沒有 `@`，`_masked` 不遮，之後任何當機報告的 `self = IntrospectionClient(url=…)` 都會印出帳號與密碼。計畫 "Not covered" 的 F11 說這時「prints only its line」，對數字密碼不成立。
  - **b. 密碼含未編碼的 `/`、`?` 或 `#`，且前面全是數字**：`http://<帳號>:12/ab@host`。`repr` 有遮，但請求送往名為 `<帳號>` 的主機、port 12，帶著 token；`/` 的情形下，密碼後段還會出現在路徑裡。帳號也會進 DNS 查詢。
  - **c. 情形 b 改用 `https://`**：憑證主機不符的訊息會含主機名稱，也就是帳號，並進入 `FetchResult.error`。畫面不畫它，但當機時 `snap = FetchResult(…)` 會印出來。
- **是否新引入**：誤連是舊有行為。這張票新增了網址檢查與遮蔽的承諾，所以列出。誤連的對象不是 proxy 或 `localhost`，我不確定 OQ-027 的決定是否涵蓋。
- **修法**：`_try_url` 在原始網址的 authority 之後（第一個 `/`、`?` 或 `#` 之後）還有 `@` 時，以 `_NO_URL` 拒絕。這會拒絕路徑裡有 `@` 的合法 base URL，所以要由使用者決定。情形 a 無法可靠偵測，至少把 F11 的敘述改正確，並考慮當機報告只顯示 scheme。
- **怎麼定案**：用 `--url http://<隨機帳號>:12345` 加上 `HTTP_PROXY` port 99999 跑一次，數帳號與密碼在輸出中的次數。

##### S4（Info，信心 0.6）說明頁對當機報告的保證比程式的保證寬
- **位置**：`docs/site/tui.md:137`、`docs/site/zh-tw/tui.md:137`；對照 `cantus/tui/client.py:16-18` 與計畫的 "Where the promise ends"。
- **類別**：文件敘述。
- **說明**：頁面說從下一版起，token 不會寫進當掉的報告，沒有但書。程式的保證不含 `Exception` 以外的 `BaseException`。計畫自己記錄了 `Ctrl+C` 在 httpx 內部時，Python 仍可能印出鏈上的訊息。
- **相關變化**：client 現在在 app 之前建立，這時終端機還不是 Textual 的模式，所以 `Ctrl+C` 會變成 `KeyboardInterrupt`，以前這時它是一個按鍵。載入憑證是其中較慢的一步，但那時鏈上沒有祕密。真正有祕密的時間窗極短，我沒有找到實際可行的外洩。
- **修法**：不改程式也可以。頁面可加一句「用 `Ctrl+C` 中斷啟動時除外」，或記錄為已接受。
- **怎麼定案**：使用者決定頁面要不要加但書。

##### S5（Info，信心 0.5）repo 內的紀錄比 CHANGELOG 多揭露 0.7.1 的當機原因
- **位置**：`.proj.specs/0005-tui-availability/reports/T-0054/test-plan.md:75-77`、`cantus/tui/client.py:9-11`。
- **類別**：未發佈安全事項的揭露。
- **說明**：
  - CHANGELOG 列出的實測例子是 port 不是數字、IP 無效、SOCKS 缺套件等，並已概括說明「只要當掉就當作已外洩」。
  - 計畫多寫了兩個具體觸發方式：可解析但超出範圍的 proxy port（99999），以及裝了 `socksio` 時 SOCKS proxy 中斷會印出 proxy 密碼。
  - CHANGELOG 第 87 行說安裝 `socksio`「能避免當掉」，與第二點不完全相符。
- **說明頁本身**：我沒有看到兩份 `tui.md` 揭露超出 CHANGELOG 已知問題的安全內容。新增的「token 結尾有換行時照常啟動」不是安全問題。
- **影響**：很小，因為兩者都需要使用者自己的設定或 proxy。
- **修法**：由使用者決定這個分支何時公開，或在 CHANGELOG 的已知問題補一句 SOCKS 中斷的情形。
- **怎麼定案**：確認 repo 是否公開，以及 specs 分支何時推送。

##### S6（Info，信心 0.7）參數打錯時 argparse 會重複輸入內容
- **位置**：`cantus/cli.py:181-190`。
- **類別**：資料外洩，使用者自己的輸入。
- **說明**：把 token 直接接在 `--auth-mode` 後面，會得到 `invalid choice: '<輸入>'`，狀態 2。計畫只提到沒有 `--url` 的網址，並概括為「as anything typed there is」。這是舊有行為。
- **修法**：可在 "Not covered" 補上這個例子，不一定要改程式。
- **怎麼定案**：跑一次 `cantus tui --auth-mode <隨機字串>`，看 stderr。

#### 檢查過、認為正確的部分

**祕密的出口**
- 兩個替換點都在 `except` 之外建立並丟出新例外，丟出前刪掉 `failed`，`__cause__` 與 `__context__` 都不帶舊例外。呼叫者自己正在處理的例外除外。
- `__init__` 的 frame：`url` 已刪；`steps` 與 `step` 的 `repr` 只會帶出 client 遮蔽過的 `repr`。`_get` 的 `task` 的 `repr` 含的是新例外。`scope` 用預設 `repr`。
- 新文字只由類別名稱、整數 `errno`、模組名稱與行號組成，我沒有找到能讓其中任何一項帶有祕密或 server 內容的路徑。rich 以 `Text` 印例外文字，不解析 markup。
- Textual 端：`App` 與 `Worker` 的 `__rich_repr__` 都不含 `_url`。`partial` 與 bound method 的 `repr` 也不含。當機報告的 frame 不包含 `_run_to_the_end`。
- 例外離開後由 asyncio 列印的情況（例如 "Task exception was never retrieved"、關閉時的未處理例外），印出的都是已清理的例外，而且沒有變數。
- `FetchResult.error`：`UnsupportedProtocol` 已改成固定文字。其餘 httpx、httpcore 與 h11 的訊息，除 S3 的 c 外，我沒有找到會帶祕密的。能通過檢查的 token 不會觸發 h11 的 "Illegal header value"。
- cantus 沒有自行打開 logging。httpx 的 INFO 行含完整網址，計畫已記錄。

**token 檢查**
- 只放行 U+0020 到 U+007E，所以不可能帶 CR、LF 或 NUL 去拆分標頭。
- 檢查與使用之間沒有 `await`，單一執行緒下兩次讀取環境變數不會不一致。
- 誤拒：只有內含 tab 或其他控制字元的 token，計畫已記錄為刻意。

**連線行為**
- `trust_env=False` 的 client 只用來建 request，沒有送出或連線。它共用同一個 `ssl.SSLContext`，沒有關掉驗證。
- 真正送請求的 client 仍是 `trust_env=True`，與以前相同。cookie 拒收、移除 `Location`、不跟隨轉址、`identity` 編碼都沒有變。

**server 能造成的新影響**
- 例外群組最多 3 層、每層 5 個，文字長度有界。能帶成員的是 port 超出範圍的群組，來自使用者設定，不是 server。
- 遮蔽用的正規表示式錨定在開頭，時間與長度成線性，輸入也是使用者自己的。除了沒有 `@` 的網址，沒有找到會留下密碼的輸入。

**狀態**
- 可預期的設定錯誤與 app 當機都回 1。`exit()` 不會把 1 蓋成 0。
- `_run_to_the_end` 在 `except` 之外建 app，不會把第一次的例外鏈上去。

**說明頁**
- 「不要改找能用的 proxy」緊鄰 proxy 那一行，兩種語言都有，沒有引導學生把 token 送給 proxy。
- 兩種語言都提醒報告可能含 server 送來的內容，分享前要先看過。

#### 沒有讀或沒有驗證的部分
- 沒有執行任何測試、mutation 或 probe。`probes/`、`challenger.md` 與計畫的前兩稿沒有讀。
- `spec.en.md` 只讀第 120 到 318 行。`traceability.md`、`ticket-rules.md`、`cantus/tui/widgets.py` 沒有讀。
- `httpx` 0.27.0、Textual 8.0.0、Python 3.10 的 `exceptiongroup` 與 `socksio` 不在這個 `.venv`，相關敘述依計畫或推論。
- 沒有檢查 Windows、系統 proxy 的來源（登錄檔、`_scproxy`）、Textual 的終端機 driver，以及相依套件的已知漏洞。

**主要檔案**
- `<repo>/cantus/tui/client.py`
- `<repo>/cantus/tui/app.py`
- `<repo>/cantus/tui/__init__.py`
- `<repo>/cantus/cli.py`
- `<repo>/docs/site/tui.md`
- `<repo>/docs/site/zh-tw/tui.md`
