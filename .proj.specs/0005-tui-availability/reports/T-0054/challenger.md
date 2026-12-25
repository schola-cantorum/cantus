# T-0054: `harness-challenger` on the first draft

`claude-opus-5-6`, fresh context, 2026-12-25. As returned; only paths are replaced. It read `test-plan-draft-1.md` and the files of `probes/` as they were then; it ran nothing.

根目錄 `<W>` = `<repo>`，以下路徑都相對於它。`E` = `<W>/.proj.specs/0005-tui-availability`，`SP` = `<W>/.venv/lib/python3.13/site-packages`。httpx 0.27.0 讀的是 `<home>/.cache/uv/archive-v0/JQhg1tbJLJIEMc8J/httpx/`。我沒有 shell，全部是讀檔推論；沒跑過的都寫明用什麼觀察定案。

**結論：有條件。** 核心機制（重做例外、在 `except` 之後才 raise）我找不到反例。要先修的有三類：「沒有偏離規格」這句不成立、祕密的搜尋方式有漏、幾列的紅燈／mutation／對照不如計畫寫的有力。

---

## 1. 目標對齊

主體對得上：四種啟動失敗各一行、其他當機保留 Textual traceback、狀態 1、`main()` 回傳 1，都有列。OQ-027 的方向也已寫入（`OPEN-QUESTIONS.md:1286-1294`）。以下是偏離或不足。

**O1. 「無法使用的 token」和凍結規格的定義不同，Readings 沒列。信心：高**
- `E/traceability.md:26`：含 U+0020–U+007E 以外的字元，或頭尾有空格，就是 unusable；TR-82 要求拒絕。
- 設計 6 只拒絕非 ASCII、頭尾空白，以及 NUL、CR、LF、VT、FF。所以 `\x01`–`\x08`、`\x0e`–`\x1f`、DEL 和中間的 TAB 都會送出。h11 確實接受（`SP/h11/_abnf.py:55`，`[^\x00\s]`）。
- 1b 列把「和 httpx、h11 同一判斷」釘成測試，等於用測試固定一個與規格相反的行為。
- 票上的 K2-9 只放寬 `bearer` 開頭的空格，其餘寫「every token that cannot be sent is refused」。這可以解讀成支持設計 6，但那是一個 reading，要寫出來。
- 使用者影響：貼 token 時混進看不見的控制字元，會得到 401，而不是那一行說明。
- 定案：使用者選「照規格字元範圍」或「照函式庫能送的」，寫進 Readings。

**O2. 「No departure from the spec was found」（`test-plan.md:130`）不成立。信心：高**
- `E/spec.en.md:204-205` 寫的是「without the libraries' frames (**same type**, no cause or context)」。
- 計畫多做兩件事：丟掉函式庫的訊息；某些型別改成 `RuntimeError`。`matrix-carrying.txt:163-180` 就顯示 `UnicodeEncodeError` 變成 `RuntimeError`。
- 丟掉訊息是使用者看得到的改變。給使用者的說明只說「仍印 Textual 的 traceback，但不含 token 和 proxy 密碼」，沒提訊息會消失。依計畫第 5 行，使用者看得到的設計和規格偏離都留給使用者。
- 定案：列入 Readings 並問使用者。

**O3. Reading 4（port 超出範圍改印 `--url` 那行）也該由使用者決定。信心：中高**
- 計畫自己承認票上的 Comment「asks for no line there」（`test-plan.md:128`），卻放在由 session 決定的 Readings。做法我認為合理，問題在決定權。

**O4. 第 21、22 列不屬於這張票。信心：高（查無紀錄）**
- 兩列引用「T-0055's check, gap 1/2」。我在 T-0055 的票、`E/reports/T-0055/` 和 T-0055 handover 都找不到，T-0054 的票也沒提。「Acceptance criterion」欄填的也不是任何 AC。
- **缺少的輸入：** 那次檢查的紀錄，以及把它交給 T-0054 的決定。否則應移到 `0000-maintenance`。

**O5. 第 20 列說 proxy 那項「stay」，但其中一句會變錯。信心：高**
- `docs/site/tui.md:125`：「entries such as `fe80::/10` or `[::1]` make the TUI crash」。做完後是印一行、狀態 1，不是當掉。zh-tw 鏡像同樣要查。

**O6. 沒有一列管 docstring。信心：高，影響小**
- `cantus/tui/client.py:9-11` 說會丟 `UnicodeEncodeError`，`:171-177` 的 Raises 也會過時。T-0052 當時有一列 P 專管這件事。

---

## 2. 假設

| 假設 | 狀態 | 若不成立 |
|---|---|---|
| Textual 用 `show_locals=True` 印當機 | 已讀證實（`SP/textual/app.py:3290-3292`） | — |
| `CancelledError`、`KeyboardInterrupt`、`SystemExit` 不會被 Textual 印 | 已讀證實（`worker.py:371-384`、`app.py:3515`，都只接 `Exception`） | — |
| app 自己的 frame 不會印 URL | 已讀證實（`App.__rich_repr__`，`app.py:1610-1619`，沒有 url 或 client） | 反而使 O16 成立 |
| step (c) 的 `InvalidURL` 只可能來自 `--url` | 已讀證實，兩版相同（0.29.0 `_client.py:206, 1399-1400`；0.27.0 `:179, 1428-1429`） | — |
| step (d) 失敗只可能是 proxy | 已讀，成立（c 與 d 只差 `trust_env`） | — |
| step (b) 的 `OSError` 只可能是憑證 | **不成立**，見 O7 | 怪錯設定 |
| 重做例外的程式本身不會失敗 | **未驗證**，見 O9 | 祕密整串印出 |
| `cls.__new__` 加 `args` 夠用 | 部分成立，見 O11 | 呼叫端的 `except` 接不到 |
| 新例外沒有 `__context__` | **有條件**，見 O10 | 第 9 列無法照字面變綠 |
| 封閉的固定文字集合可安全辨識原因 | 成立，找不到誤判途徑 | — |

**O7. `SSLKEYLOGFILE` 壞掉時會被說成憑證問題。信心：高（機制）、低（發生頻率）**
- Python 的 `ssl.create_default_context` 在同一步開啟 `SSLKEYLOGFILE`（`<home>/.local/share/uv/python/cpython-3.13-macos-aarch64-none/lib/python3.13/ssl.py:723-727`）。httpx 0.29.0 呼叫它（`_config.py:33-40`），0.27.0 自己也做（`_config.py:171-173`）。
- 路徑不能寫時丟 `OSError`，使用者會看到「check SSL_CERT_FILE and SSL_CERT_DIR」，而真正的原因沒被提到。
- 定案：`SSLKEYLOGFILE=/nonexistent/x cantus tui`。
- 可選做法：放進「Not covered」，或經使用者同意改訊息。

**O8. Proxy 的 port 超出範圍沒有設計。信心：高（設計沒涵蓋）、中（實際輸出）**
- 設計 5 只檢查 `--url` 的 port。`httpx.Proxy` 不檢查範圍（`SP/httpx/_config.py:201-224`），所以 `HTTP_PROXY=http://127.0.0.1:99999` 建得起來，第一次請求才當掉。
- 使用者會看到 `RuntimeError: ExceptionGroup at anyio…` 或 `OverflowError at …`，同樣的錯字放在 `--url` 卻有一行說明。不洩漏，但不一致。
- 第 5 列「a bad port」沒說是哪種，量過的只有 `abc`（`matrix.py.txt:18`）。
- 定案：跑一次；然後加檢查，或明寫不管。

**O9. 替換失敗時會洩漏，而且沒有列。信心：中**
- 原型在 `except` 裡呼叫 `_without_values(exc)`（`prototype.diff:129-134`、`175-179`）。它自己若丟例外，新例外的 `__context__` 就是帶著所有 httpx frame 的舊例外，Rich 會沿著 `__context__` 印（`SP/rich/traceback.py:587-595`）。
- 真正的記憶體不足在規格範圍外（`spec.en.md:276`），所以主要風險是這段程式日後有 bug。
- 建議：替換失敗時改丟固定的 `RuntimeError`，並在 `except` 結束後才 raise；加一列「替換函式自己丟例外」。
- 定案：把 `_of_type` 換成會丟例外的版本，看 S1 是否找到祕密。

**O10. 呼叫端本身在 `except` 裡時，`__context__` 不會是空的。信心：高**
- Python 會把呼叫端正在處理的例外設成 `__context__`，協程和 eager task 也一樣。第 9 列測這個情況，卻沒寫預期值；契約清單直接寫「no `__cause__` or `__context__`」。
- 應改成：「`__context__` 是空的，或是呼叫端自己的例外，絕不是被替換的那一個」。
- 定案：`try: raise KeyError` / `except KeyError: IntrospectionClient(壞 URL)`，印 `__context__`。

---

## 3. 推理缺口

### 證據與搜尋方式

**O12. 「New: no secret in any of the 108 runs」沒有量使用者名稱。信心：高**
- 計畫把使用者名稱列為祕密，但 `matrix.py.txt:13` 只數 token、密碼（兩種寫法）和 base64。
- 反證就在輸出裡：`matrix.txt:20, 74` 印出 `URL('socks4://student:[secure]@…')`，四個計數裡密碼三格都是 0。httpx 只遮密碼、不遮名稱。
- 測試要用隨機的使用者名稱並單獨計數；`student` 可能和路徑相撞。也要有「只有名稱、沒有密碼」的 proxy，這時 base64 是 `name:`。

**O13. 祕密被函式庫切成兩段時，搜尋整串找不到。信心：高（定義有漏）、中（影響）**
- `http://student:前半/後半@h` 會被切在 `/`（`SP/httpx/_urlparse.py:115`），訊息是 `Invalid port: '前半'`（`:408-411`）。
- 「Searched for as」沒有「分隔符兩側的片段」。第 4 列靠比對整句文字擋得住，但第 11、13、14b 列只靠搜尋。
- 第 5 列也沒有「proxy 密碼含未編碼的 `/`」，這是最自然的打錯方式。
- 定案：mutation「訊息抄進新文字」配上含 `/` 的密碼，看第 13 列會不會紅。

**O14. 「Each row about a secret has a control … must print it」和自己的資料矛盾。信心：高**
- 對照組在以下格子全是 0：`none` 模式的 socks5、socks4、`NO_PROXY`（`matrix.txt:154, 155, 157`），憑證兩種（`:104-105, 158-159`），port 99999（`:108`）。`bearer` + socks5 的密碼也是 0（`:100`）。票上早寫過這些「are no controls for this criterion」。
- 計畫用「自帶祕密的例外」補的是注入點，不是第 4 至 6 列這些真實設定。
- 需要一張「設定 × 模式 × 哪個祕密」的表，沒有對照的寫原因（V2-14）。socks4 可以用使用者名稱當對照（O12）。

**O15. 自帶祕密的例外證明的東西比計畫說的少。信心：中高**
- `one.py.txt:7-8` 不論模式都把 token 和密碼塞進例外。`matrix-carrying.txt:136` 的 `none` 模式也印出 token 5 次，但這個模式根本不送 token。
- 它證明「Textual 會印例外的參數、cause、notes」，不能證明「這個位置本來會洩漏」。每列應註明對照屬於哪一種。

**O20. 3.10 + httpx 0.27.0 沒有對照組。信心：高**
- `matrix-python310-httpx0270.txt` 只有 `new`，0 次可能只是沒偵測到。計畫沒說明。補跑 `old` 或 `control` 即可。

**O21. 三項宣稱沒有輸出檔。信心：高**
- socks 手動執行的「password three times; new: 0」、原型上跑過的七個測試檔、3.4 ms，`probes/` 都沒有結果。socks 那項尤其要補，因為 stage 8 情境 6 靠它。

### 紅燈與 mutation

**O16. 第 13b 列混了兩種東西，標成 G 不對。信心：高**
- `on_mount`、按鍵、窗格更新三種情況，frame 裡沒有 client 也沒有 URL（見第 2 節）。所以列出的兩個 mutation（`repr` 不遮、保留 `url`）都不會讓它們變紅，不符合 `docs/agents/workflow.md:124-127`。
- `timeout` 的 `ValueError` 剛好相反：現有程式的 `url` 是該 frame 的區域變數（`client.py:180-193`），base 就會印出密碼，所以這是 R 列。它也不在 S2：`CantusTUI` 不傳 `timeout`。
- 建議拆開；前三種用真的會紅的 mutation，例如在 `on_mount` 留一個區域變數 `url`。

**O17. 其他 G 列缺少會咬的 mutation。信心：高**
- 5c、10 沒有指名任何 mutation。11 只有 redirect 有，其他三種（被拒、逾時、錯的 scheme）沒有。

**O18. 切片順序會讓最重要的 R 列先變綠。信心：中高**
- S1 的檢查會走遍每個 frame 的變數，而 token 是 `_auth_headers` 的區域變數（`client.py:112`）。所以第 1 列要綠，建構子就得先有替換機制；第 3 列要綠，請求也得先有。那麼第 7、8 列輪到時多半已經是綠的。
- 第 13 列排在 8 之後，幾乎確定是綠的；14b 的狀態 1 需要第 15 列的程式，之後 15 會先綠。
- 計畫有「改成 G」的退路，但結果是三個粗體核心列都沒有自己的紅燈。
- 建議順序：7、9、8（或直接從 13 開始）先做，再做各個原因。

**O19. Stage 8 唯一的真實當機沒有 token 對照。信心：高**
- 前言說情境 1 至 6 在舊 wheel 上「the secret has to appear, but for the two marked (c)」；情境 6 又說 token 沒出現，卻沒有標記。
- 如果 O8 決定不加檢查，`HTTP_PROXY=http://student:…@127.0.0.1:99999` 是更好的真實當機：不必改程式也不需 `socksio`。經 proxy 連線時，base 同時印出 token 和 base64 密碼（`matrix.txt:11, 38`，注入的 `MemoryError`）。真的這樣跑會不會一樣，要在 `945850b` 的 wheel 上跑一次。

### 重做例外的後果

**O11. 做不出來的型別一律變 `RuntimeError`，會破壞現有的 `except ValueError`。信心：高**
- `UnicodeEncodeError` 是 `ValueError`，換成 `RuntimeError` 後就接不到了。文件寫 proxy 設定壞掉丟 `ValueError`（`client.py:172`）；proxy 變數含無法解碼的位元組時，會變成帶著 proxy 說明的 `RuntimeError`。
- 這和計畫拒絕「one type for all」的理由（callers catch the documented types）矛盾。
- 較好的做法：沿 `__mro__` 找第一個做得出來的父類別。成本是一個迴圈和一列測試。

**O24. 訊息全丟，留下的線索偏少。信心：中**
- 使用者需要的四種情況已有固定說明，這點沒問題。
- 但沒料到的例外只剩一個位置，計畫自己也承認中間的 frame 遺失（`test-plan.md:147`）。`module:line` 和 `errno` 數字都不含祕密，可以全部留下，見第 4 節 B。

**O25. 契約清單的缺漏。信心：高**
- 例外的屬性會不見（`errno`、`filename`、`name`、`request`）；重做的 httpx 例外讀 `.request` 會是 `AttributeError`（`SP/httpx/_exceptions.py:96-100`）。
- `__context__` 的說法要改（O10）。
- 「`UnicodeEncodeError` for the token is `ValueError` now」以外，URL 或 proxy 的 `UnicodeEncodeError` 變成 `RuntimeError` 也要寫，除非採用 O11。

### 仍可能到螢幕的途徑（問題 1）

背景 worker、asyncio 的「never retrieved」、離開流程、`run_tui` 的 frame，我讀過都找不到洩漏。剩下兩條很窄的：

**O22. 使用者名稱可經 app 的區域變數出現。信心：高（讀得出來）、機率很低**
- `--url student:pw@host` 時，`FetchResult.error` 會寫 `unsupported protocol 'student://'`（`probe-313.txt:13`）。計畫說 TUI 不畫這段文字，但它是 `CantusTUI._fetch` 的區域變數 `snap`（`app.py:257`）；app 若剛好在那裡當掉就會印出來。嚴格說違反「user name 不出現」。

**O23. argparse 會原樣印出打錯位置的網址。信心：高（行為）、低（重要性）**
- 忘了寫 `--url`，或把 `--` 打成 `—`，會得到 `unrecognized arguments: http://student:pw@…`，狀態 2。使用者剛自己在上一行打過同樣的字，多半不值得改，但應列進「Not covered」。

**O26. 沒料到的失敗會讓 client 建兩次。信心：高、影響小**
- `run_tui` 失敗後由 app 重建（設計 7）。只失敗一次的情況，第二次會成功，app 正常執行。14b 應寫明注入的失敗是持續的。

---

## 4. 替代方案

**反對此設計最有力的論點：** 它保護的是「client 丟出的例外」，不是「畫面」。新的 frame、子類別、注入的 client、`FetchResult`（O22）都在保護之外，每次改動都要重新證明。替換程式本身失敗時也往洩漏的方向倒（O9）。

| 方案 | 得到 | 代價 |
|---|---|---|
| **A. 在 app 邊界多加一層：** `CantusTUI` 自己印當機畫面，不印區域變數。packet 的拒絕清單沒有這項 | 子類別、注入的 client、O16 與 O22 的情況一次涵蓋 | 要覆寫 Textual 的私有方法 `_fatal_error`；**違反 AC-14／TR-56 要求的「frame with local variables」**，必須由使用者改決定；例外的文字仍會印，所以不能取代現在的設計 |
| **B. 新例外留下完整的 `module:line` 路徑、`errno` 和 cause 的型別名** | 找缺陷的人拿回大部分線索，仍無祕密 | 幾行程式；文字變長，契約清單要改 |
| **C. 找最近的父類別代替 `RuntimeError`**（O11） | 現有的 `except ValueError`／`OSError` 不壞 | 一個迴圈、一列測試 |
| **D. 只留替換機制，不做四步驟分辨** | 程式更少 | 使用者選定的訊息做不出來，不可行；所以四步驟並不多餘 |

我的看法：B、C 便宜，值得做。A 不建議現在做，但應寫進「Not chosen」並附上理由。

---

## 5. 建議判定

**有條件。** 開始寫測試前：

1. **交給使用者決定：** O1（控制字元）、O2（丟訊息、換型別）、O3（port 超出範圍的那一行）。同時改掉「No departure from the spec was found」。
2. **修搜尋方式：** 使用者名稱隨機且單獨計數（O12）；加上被切開的片段（O13）。
3. **修對照：** 列出沒有對照的格子和原因（O14、O15、O19），補 3.10／0.27.0 的對照（O20）。
4. **修列的種類與順序：** 拆 13b（O16），補 5c、10、11 的 mutation（O17），把 7、8、13 提前（O18），寫清楚第 9 列的預期值（O10）。
5. **補設計：** 替換失敗時不洩漏並加一列（O9）；決定 O7、O8、O11。
6. **範圍與頁面：** 第 21、22 列移出，或附上來源與決定（O4）；第 20 列納入 `fe80::/10` 那句（O5）；加 docstring 一列（O6）。

O21 至 O26 可以在過程中處理，不必擋住開工。

會改變這個判定的觀察：任何一次執行顯示新程式仍印出祕密（最可能是 O9 或 O13），判定降為「不建議進行」，直到機制修正。
