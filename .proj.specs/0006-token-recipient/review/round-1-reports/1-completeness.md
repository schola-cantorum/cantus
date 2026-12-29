# Epic 0006 規格審查：第 1 軸 Completeness，Round 1

## 1. Inputs read

| # | 檔案 | 狀態 |
|---|---|---|
| 1 | `.proj.specs/0006-token-recipient/spec.en.md` | read |
| 2 | `traceability.md` | read |
| 3 | `requirement.md` | read |
| 4 | `docs/adr/0019-no-token-over-http-by-default.md` | read |
| 5 | `reports/probe/README.md` | read |
| 6 | `reports/probe/probe.py` | read |
| 7 | `reports/probe/baseline.txt`、`prototype.txt` | read |
| 8 | `AGENTS.md` | read（由 host 載入本 context 的全文） |
| 9 | `CONTEXT.md` | read |
| 10 | ADR-0018、ADR-0013、ADR-0002（`0002-base-exception-guard-scope.md`） | read |
| 11 | `docs/agents/review.md` | read |
| 12 | `docs/agents/workflow.md` | read（全文） |
| 13 | `.proj.specs/_reports/committee-2026-12-29-epic-0006/README.md` | read |
| 14 | `.proj.specs/OPEN-QUESTIONS.md`，OQ-026 到 OQ-028 | read |
| 15 | `cantus/tui/client.py`、`_tls.py`、`_text.py`、`__init__.py` | read |
| 16 | `cantus/tui/app.py`、`widgets.py` | read |
| 17 | `cantus/cli.py`、`cantus/serve/_guard.py` | read |
| 18 | `tests/tui/test_no_secret.py`、`test_crash.py`、`leaks.py` | read |
| 19 | `docs/site/tui.md`、`pyproject.toml` | read |

**額外讀取**
- repo 內全文：`docs/agents/runtime.md`、`review/prompt.md`、`reports/probe/prototype.diff`（只當可行性旁證）、`reports/probe/run-linux.sh`、`tests/tui/test_cli_tui.py`。
- repo 內片段：`tests/docs/test_tui_page.py`。
- repo 內搜尋：`0005-tui-availability/review/chain-analysis.md`、`docs/` 各頁、README、`.github/workflows/`。
- 安裝的函式庫（Python 3.13 環境）：
  - Textual 8.2.8：`app.py`、`worker.py`、`__init__.py`、`constants.py`。
  - httpx 0.29.0：`_client.py`、`_models.py`、`_urlparse.py`、`_utils.py`。
  - httpcore 1.0.9：`_async/connection_pool.py`、`_async/http_proxy.py`。
  - Rich `traceback.py`、h11 `_events.py`：版本沒有查到。

## 2. Completion status

`complete`。必要輸入全部讀到。

限制：我只有讀檔工具，沒有執行任何程式。packet 的 commit 與 prompt 的 SHA-256 也沒有自行驗證，請由 parent 核對。

## 3. Findings

共 20 項：P0 0 項、P1 4 項、P2 16 項。`TR-…` 都在 `traceability.md`。

### P1

**1. 四個進入點遇到五種拒絕文字時的行為，沒有任何 row 或 AC**
- 位置：`traceability.md` §2.2（:33）；TR-20、25、26、60、61、62；AC-03、11、12。
- 違反：每個由 §2 介面形狀推得的組合都要到達 AC（軸 1）。D4 也逐一規定了各進入點。
- 證據：
  - §2.2 的 prose 規定三種結果：`run_tui` 印一行並 `SystemExit(1)`；client 建構子丟 `ValueError`；自建 client 的 `CantusTUI` 以 status 1 結束，且報告含該文字。
  - §3.2 與 §3.5 的 row 都沒有「進入點」這個維度。
  - AC-03 只提 client 做不出來與 `cantus tui` 的 status 1；AC-11、AC-12 只提 `ValueError`。
  - 「`CantusTUI` 把旗標傳給它自建的 client」（:28）也沒有 row。
- 影響：`run_tui`、`CantusTUI` × {MODE、BOOL、SCHEME、LOGIN、PLAIN} 可以漏做或行為不同，而所有 AC 仍通過。`_REASONS` 沒收錄新文字時就會這樣（`cantus/tui/__init__.py:79-85`）：`run_tui` 會改成當機報告，不是一行。
- confidence：high。grade：P1。

**2. 自訂 client（不是 `IntrospectionClient`）當機時，報告有沒有變數沒有定義，且兩處說法相反**
- 位置：TR-37、TR-46、TR-50；AC-06、AC-09。
- 違反：D9「報告不印變數」；`client=` 是公開參數。
- 證據：
  - TR-37 的邊界只列「built in and with an `IntrospectionClient` as `client=`」。
  - TR-50 對自訂 client 只談「drawn as 0.7.2」。
  - AC-09 卻寫「clients of one's own behave as in 0.7.2」，而 0.7.2 的報告會印變數。§4 第 9 項則說報告一律不再印變數。
  - 現有測試就有這種情形：`tests/tui/test_crash.py:351-382`，自訂 `Client` 的 `health()` 丟 `MemoryError`。
- 影響：實作者照 AC-09 可以保留變數，照 D9 必須拿掉。學生自訂的 client 往往自己持有 token，正是變數外洩最明顯的情形。此時沒有已知 token，訊息是否遮蔽也沒寫。
- confidence：high。grade：P1。

**3. 沒有主機的 `http://` 同時落在 TR-20（PLAIN）與 TR-28（不拒絕）**
- 位置：`traceability.md` §1「This machine」（:13）、TR-20（:75）、TR-28（:83）；AC-03、AC-04。
- 違反：同一輸入只能有一個預期結果。
- 證據：
  - §1 說「Every other host is another computer」，空主機不是 loopback，所以帶 token、無旗標時依 AC-03 應為 PLAIN。
  - TR-28 說任何旗標下都是 `down (server unreachable)`，AC-04 也說 PLAIN 不會出現。
  - prototype 的判斷式對空主機會走到 PLAIN（讀 `prototype.diff` 推得，沒有執行）；probe 沒有這個 case。
  - TR-28 也沒有列出帶 port（`http://:8765`）與帶登入（`http://u:p@`，另受 TR-62 LOGIN 管）兩種邊界。
- 影響：照定義實作會違反 AC-04，照 TR-28 實作會違反 AC-03 的字面。
- confidence：high。grade：P1。

**4. AC-08 說 Textual 的 log 只有錯誤型別，但 worker 失敗時 Textual 自己會寫完整 `repr(error)`**
- 位置：AC-08（`spec.en.md:78`）、TR-52。
- 違反：TR-52 只涵蓋「what the TUI writes」，AC-08 寫的是「Textual's log gets the type of an error only」。Textual 自己寫的部分沒有 row。
- 證據：
  - Textual 8.2.8 `worker.py:375-381`：worker 丟例外時執行 `app.log.worker(self, "failed", repr(error))`，再記一個 `Traceback()`。
  - TUI 的 refresh 與 trace 都是 worker（`cantus/tui/app.py:261-263`）。
  - 設了 `TEXTUAL_LOG` 時，這些內容會寫進檔案（`textual/__init__.py:85-94`、`constants.py:122`）。
- 影響：伺服器送回的 token 若在例外訊息中，會未遮蔽地寫進 log，AC-08 以現文無法成立。需要決定是攔下它，還是把範圍收窄並寫進頁面。
- confidence：high（讀原始碼，未執行）。grade：P1。

### P2

**5. 報告在 client 或遮蔽準備好之前就印出的情形沒有 row**
- 位置：TR-37、TR-46；`spec.en.md:58`「The app gets the masking from its client」。
- 證據：
  - Textual `app.py:3390-3413` 在 `on_mount` 之前就可能 `_handle_exception` 並立即印出，例如子類別的 CSS 或 `get_default_css` 出錯。`compose()` 出錯同理。
  - 用 `cantus tui` 時 client 已經傳入，但 prototype 到 `on_mount` 才取得遮蔽。
  - 自建 client 時，這時還沒有已知 token。
- 影響：兩種時點是否要遮蔽訊息，沒有預期值。
- confidence：medium。grade：P2。

**6. `SyntaxError` 走 Rich 的另一條路，TR-46 沒有列**
- 位置：TR-46、TR-47。
- 證據：
  - `rich/traceback.py:489-497` 與 `:649-665`：這類例外印的是 `syntax_error.msg` 與 `syntax_error.line`（出錯的那行文字），不是 `exc_value`。
  - TR-46 只列訊息、notes、chain、群組成員；TR-47 又說「lines of source unchanged」。
  - prototype 只遮 `exc_value` 與 notes。
- 影響：子類別對伺服器文字做 `ast.literal_eval` 之類而失敗時，出錯行可含 token，且兩個 row 給不出一致答案。
- confidence：high（機制）；medium（發生機會）。grade：P2。

**7. 「as `repr` writes it」與「percent-encoded」各有不只一種形式，row 沒有指定**
- 位置：TR-43、TR-46、AC-08。
- 證據：
  - Python 的 `repr` 依整段文字決定引號。token 只含 `'` 時，單獨 `repr` 不跳脫；外層文字另含 `"` 時就變成 `\'`。巢狀 `repr` 還會讓反斜線加倍。
  - client 自己的編碼把 `.` 寫成 `%2E`（`client.py:501`），與一般 percent-encoding 不同。
  - TR-43 對函式庫訊息只說「as TR-40 and TR-41」，沒說是否含編碼形式。
- 影響：含 `'`、`\` 或 `.` 的 token 可以留下 8 個以上連續字元，違反 AC-08。
- confidence：high。grade：P2。

**8. token 自我重疊出現時，「every occurrence」與「沒有連續 8 字元」不能由單純取代達成**
- 位置：§1「Masked」、TR-40（holds it several times）、TR-41、AC-07。
- 證據：token `abcdefgh12abcdefgh`，伺服器送 `abcdefgh12abcdefgh12abcdefgh`。由左取代後剩 `***12abcdefgh`，其中 `abcdefgh` 是 token 的連續 8 字元。矩陣沒有重疊這個邊界。
- 另外，AC-07 的無條件句「no 8 characters in a row are drawn」與 TR-45（縮短、拆開不承諾）只能靠解讀調和。
- 影響：實際的隨機 token 幾乎不會遇到，但 AC 以字面可被反例推翻。
- confidence：high（推演）。grade：P2。

**9. 遮蔽與 TUI 自己的固定文字、內部判斷之間缺 row**
- 位置：TR-43、TR-47、TR-48。
- 證據：
  - `FetchResult.error` 的固定值會被等號比對（`app.py:70,77-81,96,427`；`client.py:508`）。bearer token 可含內部空白（`client.py:213-222`），所以可以剛好是 `timed out` 或 `response too large`。TR-47 的「自己的文字不變」只管報告，不管 panes 與 `FetchResult.error`。
  - TR-48 只列 run id、selection、highlight、`active`。沒列 Dataflow 用真 id 配對邊與節點（`widgets.py:158-176`）、Health 依 `status` 計數（`:80-88`）、`_ended`（`app.py:103-105`）。
- 影響：太早遮蔽會讓 Dataflow 節點合併、計數變錯，或讓已結束的 run 一直被詢問，而沒有 row 會抓到。
- confidence：high（缺列）；low（實際發生）。grade：P2。

**10. `client=` 搭配不合法的 `allow_token_over_http` 或 `auth_mode` 沒有明確結果**
- 位置：§2.1（:28）對 TR-60、TR-61。
- 證據：§2.1 說有 `client=` 時這些參數「is not used」；TR-60、TR-61 說 Python 中任何非 `bool`、非三種 mode 的值就是 BOOL、MODE。`CantusTUI(client=c, allow_token_over_http="False")` 兩者都適用。
- confidence：high。grade：P2。

**11. 檢查順序沒有 `poll_interval`**
- 位置：§2.2（:44）、TR-65、AC-13。
- 證據：`run_tui` 目前先報 client 的錯，再由 `CantusTUI` 丟 `poll_interval` 的 `ValueError`（`__init__.py:57-58,76-86`）；`CantusTUI` 則相反。命令列的 argparse 又在兩者與 `tui` extra 檢查之前。TR-65 說「the first of section 2.2」，但該清單沒有它。
- confidence：high。grade：P2。

**12. TR-38 沒有寫 LEFT-OUT 的結束狀態與輸出位置，也缺同時多個錯誤與 `BaseException`**
- 位置：TR-38、TR-39、AC-06。
- 證據：
  - row 只規定文字，沒規定 status 1 與 stderr。
  - Textual `_print_error_renderables`（`app.py:3298-3316`）有多個 renderable 時只印第一個並加 NOTE，`debug` 時全印。子類別先 `panic("…")` 再當機、或兩個例外時該印哪些，沒有 row。
  - `_handle_exception` 只收 `Exception`。`KeyboardInterrupt` 等會由 Python 自己印 traceback，含 chain 的訊息且不遮蔽，也沒有 row。
- confidence：medium。grade：P2。

**13. 旗標的說明文字、縮寫與 docstring 沒有 row**
- 位置：§2.1（:29）、TR-60、TR-70、TR-71。
- 證據：
  - 說明文字的確切內容在 §2.1，但沒有 row 或 AC 檢查。`--poll-interval` 則有對應測試（`test_cli_tui.py:160`）。
  - argparse 預設接受縮寫，cantus 沒有設 `allow_abbrev`，所以 `--allow` 就能放行。
  - 會變成不實的 docstring 沒有 row：`client.py:28-29`「never stored on the client」、`:284-285`「read from the environment at every request」。
- confidence：high。grade：P2。

**14. 頁面不列 LEFT-OUT、MODE、BOOL**
- 位置：TR-70、AC-10。
- 證據：AC-10 只要求引用 PLAIN、LOGIN、SCHEME。LEFT-OUT 是命令列使用者會看到的 `cantus tui: error:` 行，頁面現有的表與測試則逐行引用這類文字（`tui.md:36-41`、`test_tui_page.py:175-182`）。
- 影響：看到 LEFT-OUT 的學生查不到說明。
- confidence：high。grade：P2。

**15. 升級清單漏項，「未驗證」清單也沒有 row**
- 位置：§4、TR-72、AC-14、`spec.en.md:91`、User story 8。
- 證據：
  - §4 沒有這些改變：帶 `__rich__` 的例外改用一般報告（TR-38）；log 不再有訊息（TR-52）；token 變壞後請求不再丟 `ValueError`（TR-34，只能從第 3 項推得）。
  - `spec.en.md:91` 要求在 CHANGELOG 寫明未驗證的表面，但 TR-72 與 AC-14 只要求 §4 的十項。
- confidence：high。grade：P2。

**16. TR-73 漏掉 J9**
- 位置：TR-73、AC-14 對 `requirement.md:65`。
- 證據：requirement 說要重新檢視 OQ-026 K5 與 OQ-028 的 J6、J7、J9。TR-73 只列 K5、J6、J7。OQ-028 的 J9 重開條件含「what a trace says changes」，而遮蔽會改變 trace 的文字。
- confidence：high。grade：P2。

**17. ADR-0019 的 Enforcement 更新沒有 row**
- 位置：`docs/adr/0019-…md:21-23`；§3.6。
- 證據：ADR 寫「Manual until the tickets of epic 0006 land. Then `tests/tui` checks…」，frontmatter 為 `enforcement: manual`。沒有 row 要求票落地後改它。
- confidence：high。grade：P2。

**18. Windows 的 row 沒有 TR-15、TR-16**
- 位置：TR-75、AC-16。
- 證據：Windows 只跑 TR-01、TR-05 到 TR-07。Q4 決定的核心（server 停止後不改送 `[::1]`）是 TR-15，並發是 TR-16，都不在內。`requirement.md:90` 說 Windows 拒絕連線約慢 2 秒，正會拉長 TR-16 的時間窗。spec 的「未驗證」清單說的是整個命令，沒說這兩列在 client 層也沒驗。
- confidence：medium。grade：P2。

**19. 「127.0.0.1 accepted」以誰的觀點為準沒有定義**
- 位置：TR-06、TR-15、TR-16、AC-02。
- 證據：
  - AC-02 以 listener 的紀錄判定「never accepted a TCP connection of that client」。
  - 核心可能已完成連線，而請求在 client 得知前就被取消。移動選取會取消 trace（`app.py:390-393`），deadline 與 `aclose()` 也會。
  - 此時 client 不知道曾連上，server 隨後停止時會改試 `[::1]`。矩陣沒有「連線中被取消」這個邊界。
- 影響：時間窗很小，但以 AC-02 的字面是違反。
- confidence：medium。grade：P2。

**20. 其他沒有 row 的位址與版本邊界（低嚴重度，合併列出）**
- 帶 zone 的 loopback：`http://[::1%lo0]`。httpx 用 `ipaddress.IPv6Address` 檢查（`_urlparse.py:373`），`is_loopback_host` 也讀得懂；§1 與 TR-14、18、20 沒說它是哪一類。
- 沒有 token 的 `ws://localhost`：TR-27 說「as 0.7.2」，但 §3.1 的 `localhost` 列沒有限定 scheme，兩者不一致。httpcore 接受 `ws`（`connection_pool.py:210`）。
- 大寫 scheme 搭配另一台電腦（`HTTP://192.168.1.20`）：TR-26 只談其他 scheme 的大小寫，沒有 row 說它要得到 PLAIN。
- 函式庫版本：TR-37 與 AC-06 指定最舊與最新的 Textual。§3.1 依賴 httpx、httpcore 的行為，extra 允許 httpx `>=0.27,<1`，AC-15 卻只指定 Python 版本。probe 已跑過 0.27.0 與 0.29.0，但 AC 沒有把它固定下來。
- confidence：medium。grade：P2。

### 已檢查、沒有發現洞的部分
- 每個現有 row 都指向存在的 AC，AC-01 到 AC-16 也都有 row。
- D1、D2（除第 18、19 項）、D3、D6、D8、D10 到 D13 都有對應 row。
- `cantus tui` 現有的三個選項、兩個 token 變數、`SSL_CERT_FILE` 與 `SSL_CERT_DIR`、proxy 變數都有 row。
