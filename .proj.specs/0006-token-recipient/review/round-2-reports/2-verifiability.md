# Epic 0006 spec review：軸 2（Verifiability），Round 2

Packet：commit `5ee1a3c1421443376c5f4e23a97e52a55d9765f9`。以下路徑都相對於 repo 根目錄；`trace` = `.proj.specs/0006-token-recipient/traceability.md`，`spec` = 同目錄 `spec.en.md`，`probe` = 同目錄 `reports/probe/probe.py`。

## 1. Inputs read

| # | 檔案 | 狀態 |
|---|---|---|
| 1–3 | `spec.en.md`、`traceability.md`、`requirement.md` | read |
| 4 | `docs/adr/0020-no-token-over-http-by-default.md`（dispatch 說明已改號） | read |
| 5–7 | `reports/probe/README.md`、`probe.py`、`baseline.txt`、`prototype.txt` | read |
| 8–9 | `AGENTS.md`、`CONTEXT.md` | read |
| 10 | ADR-0018、ADR-0013、`docs/adr/0002-base-exception-guard-scope.md` | read |
| 11–12 | `docs/agents/review.md`、`docs/agents/workflow.md` | read（全文） |
| 13 | `.proj.specs/_reports/committee-2026-12-29-epic-0006/README.md` | read |
| 14 | `OPEN-QUESTIONS.md` OQ-026 到 OQ-028 | read |
| 15–16 | `cantus/tui/` 的 `client.py`、`_tls.py`、`_text.py`、`__init__.py`、`app.py`、`widgets.py` | read |
| 17 | `cantus/cli.py`（`tui` 的 parser 全段，`_cmd_tui` 只看搜尋結果）、`cantus/serve/_guard.py` | read |
| 18 | `tests/tui/test_no_secret.py`、`test_crash.py`、`leaks.py` | read |
| 19 | `docs/site/tui.md`、`pyproject.toml` | read |

另外讀了：
- `review/prompt.md`、`docs/agents/runtime.md`、`reports/probe/run-linux.sh`、`prototype.diff`（只用來判斷可行性）
- `.github/workflows/cross-platform-install.yml`；`test.yml` 只看搜尋結果
- `tests/tui/test_bounds.py`
- textual 8.2.8 `app.py`（部分）、rich 14.2.0 `traceback.py`（部分）
- httpx 0.29.0 `_urlparse.py`、`_urls.py`、`_client.py`、`_utils.py`、`_models.py`（部分）
- httpcore 1.0.9 `http_proxy.py`、`connection_pool.py`（部分）

沒有開 `review/round-1.md` 與 `review/round-1-reports/`。我只有讀檔工具，所以沒有自己算 prompt 的 SHA-256，也沒有核對 HEAD，也沒有執行任何程式。下面的「run」數字都引自 packet。

## 2. Completion status

`complete`

## 3. Findings

沒有 P0：AC 裡沒有 "appropriately"、"reasonably" 這類字眼。AC-15 的 stage-8 protocol 已在 baseline 跑過，三個環境的紀錄都在，AC-15 與 AC-16 都寫了 vacuity 規則。共 4 個 P1、15 個 P2。

### P1

**1. 連 `127.0.0.1` 時遇到 deadline，之後能不能再試 `[::1]`，spec 有兩個相反答案**
- 位置：trace:18（Refused）、:72（TR-15）、:76（TR-08）、:77（TR-19）；spec:52、:72（AC-02）；requirement:35（D2）
- 違反：pass／fail 必須不靠解讀。
- 證據：
  - 「不可再試」：Refused 的定義說 deadline 不算 refused。TR-08 把「no answer until the deadline」歸為「fails in another way than refused」。TR-15、spec:52 與 D2 說，只要有一次 "ended otherwise than refused"，這個 client 就不再連 `[::1]`。
  - 「可以再試」：TR-19 說 attempt 因 deadline 被放棄時，"decides nothing for later requests"。
  - AC-02 的「came to an end」沒說被 deadline 放棄的 attempt 算不算結束。
- 具體輸入：第一個請求在 `127.0.0.1` 沒有回應到 deadline，第二個請求被 refused，`[::1]` 有人在聽。照 TR-15，`[::1]` 收不到連線；照 TR-19，`[::1]` 收到 token。
- 影響：同一個實作可以被判 pass 或 fail，而差別正是誰收到 token。
- 信心：medium-high。要求等級：P1。一句定義就能解決，所以沒有列 P0。

**2. TR-59「masking looks at no more of a value than its limit needs」沒有會失敗的檢查，而且「is drawn」沒有量**
- 位置：trace:127（TR-59）；spec:59、:79（AC-07）；probe:519-524（`k7_costly_answer`）
- 違反：criterion 要能分辨對錯；AC-07 自己要求 costly answer "is drawn"。
- 證據：
  - 唯一的數字門檻是 `q` 在 1 s 內結束。spec:59 自己的量測說，被禁止的做法（整段遮蔽）一個 answer 是 0.3 s，正確做法是 0.01 s。0.3 s 仍然低於 1 s，所以違規的實作也會通過（由 spec 的數字推論，未執行）。
  - 這個 case 只檢查 `server_got_token`、離開時間、status 0，不檢查 Dataflow 有沒有畫出標籤。`cantus/tui/app.py:354-358` 會吞掉 pane 的例外並改畫 `?`，所以 mask 一丟例外，case 反而更快通過。
  - baseline 也通過這個 case，所以 baseline 對照不會揭露這點。
- 影響：epic 0005 的成本上限可以退步而沒有任何檢查變紅。
- 建議：用計數或字元數判定，或把門檻設在 0.01 s 與 0.3 s 之間，並確認那一行真的畫出來。
- 信心：high（未檢查 drawn）；medium-high（1 s 分不出來）。要求等級：P1。

**3. 第 5 節說 stage 8 涵蓋的 row，harness 只跑了一部分；AC-07 的 pane 規則漏了三個 pane**
- 位置：trace:188-198（第 5 節表格與「Every other row is shown by tests … only」）；spec:79（AC-07）；probe:488-516
- 違反：證據要對得上它聲稱的 criterion；AC-07「Each pane is seen with the mask in it; a pane that was not drawn does not count」。
- 證據：表格對部分 row 註明了範圍，例如 TR-08（reset at once）、TR-26（`ws`）、TR-20（address, name）。下列 row 沒有註明，讀起來是整列：
  - **TR-40**：`k7-every-pane` 只看 key `2345`（probe:511）。Dashboard 的 Sessions、Queue、Health 只由 `k7-every-field` 間接看，而它只要求整個輸出某處有 `***`（probe:497）。Queue 沒畫或只畫 `?` 仍會通過。
  - **TR-41**：沒有切在 80 字元處的 token（harness 的 source 是 `tool:` 加 35 字），也沒有「旁邊是被 escape 的字元」。
  - **TR-43**：只有 401 的 `detail`，沒有 library message 與 written forms。
  - **TR-44**：沒有「一個空白加 7 個字元」。
  - **TR-02**：只有執行中才打開 proxy，沒有啟動前。
  - **TR-03**：沒有 `fe80::/10`，也沒有缺 `socksio` 的 SOCKS。
  - **TR-10**：沒有「憑證是別的名字就拒絕」。
  - **TR-46**：沒有 notes。
- 影響：epic 的紀錄會照這張表，把沒跑過的邊界寫成 stage-8 已驗證。
- 信心：high。要求等級：P1。

**4. TR-42 與它的判準 oracle 在 count 欄位上給出不同答案（`***` 或 `?`）**
- 位置：trace:125（TR-40）、:128（TR-42）；spec:79（AC-07 "exactly as 0.7.2 would show the masked value"）
- 證據：遮蔽後的值是字串 `***`。0.7.2 的 `Bounded.count` 對不是整數的值畫 `?`（`cantus/tui/_text.py:102-107`）。這影響 `event_count`、`depth` 與 Health 的 max queue depth（`cantus/tui/widgets.py:394`、`:477`、`:675`）。照 AC-07 應該是 `?`，照 TR-42 的「masked」應該是 `***`；prototype 畫的是 `***`。另外，數字只是「含有」token 而不等於 token 時也沒寫。
- 影響：8 位以上純數字 token 的測試沒有唯一期望值。
- 信心：high。要求等級：P1。

### P2

**5. AC-15 允許的 skip 沒涵蓋實際的 skip 原因**
- 位置：trace:186；spec:88；probe:355-356；`baseline.txt:61`、`:111`
- 證據：第 5 節說只有 "for the system or because `--remote` is missing" 才 skip。但 `k3-squatter-of-another-user` 是因為不是 root 才 skip（`os.geteuid()`）。
- 影響：照字面，以一般使用者跑的 macOS run 永遠不算數，AC-15 只能是 not verified。
- 信心：high。

**6. `k3-reset-at-once` 只跑一次，在 macOS 上分辨力很弱**
- 位置：trace:76、:191；spec:53；probe:299-306
- 證據：spec 自己量到，「接受後立刻 reset」被看成「沒連上」的比例在 Linux 是 82/100，在 macOS 是 20/100。一個錯把「沒連上」當 refused 的實作，在 macOS 第一次嘗試約有八成會先看到連線成功，從此不再試 `[::1]`，於是通過。baseline 失敗是因為別的原因（先連 `[::1]`），所以對照也看不出這點。spec 沒有規定重複次數。
- 信心：medium（推論，未執行）。

**7. baseline 對照只比 PASS／FAIL，不看為什麼失敗**
- 位置：spec:88-89；probe:639-643
- 證據：case 自己丟例外（`the case itself failed: …`）也記成 FAIL。所以 harness 壞掉的 case 可以滿足「fails the cases that `baseline.txt` lists as failing」。AC-15 沒要求失敗的 fact 要與 `baseline.txt` 相符。
- 信心：high。

**8. 兩個 crash case 的 `the_right_crash` 永遠是 yes**
- 位置：probe:591（`or how in ("client", "syntax")`）；spec:77（"It names the type and the place"）
- 證據：`k7-crash-in-the-client`、`k7-crash-short-token`、`k7-crash-syntax-error` 都不檢查例外類型。`fails` 裡任何別的例外也會通過。
- 影響：這三個 case 不能證明報告有型別。
- 信心：high。

**9. AC-16 的「It has failed once on `2580608`」沒說哪些 row 要紅、因什麼而紅**
- 位置：spec:91；trace:165（TR-75）
- 證據：TR-06 與 TR-07 在舊版本來就會通過（`baseline.txt` 的 `k3-http-only-::1` 是 PASS）。照字面，只要 TR-01 紅一次就算，TR-05、TR-08、TR-15 在 Windows 上可以從沒證明會失敗。因新參數造成的 `TypeError` 也算「failed」。
- 信心：medium-high。

**10. AC-16 要求 TR-08 整列，但 TR-08 有「no socket left」**
- 位置：trace:76、:165；spec:90
- 證據：AC-16 以「each listener received」為紀錄方式。耗盡 socket 在 CI runner 上很難用真的 listener 造出來。spec 沒說 Windows 上要跑 TR-08 的哪些子情形，也沒說可不可以模擬。
- 信心：medium。

**11. AC-15 沒說「the installed build」是哪個 commit 的 build**
- 位置：spec:88；`docs/adr/0018-stage-8-runs-the-real-process.md:74-76`
- 證據：ADR-0018 的 Amendment 要求每份 spec 寫明 ticket build 或 branch build，以及怎麼證明跑的是哪個 cantus。spec 只寫了 baseline。harness 的 label 是手打的，新舊 build 又都自報 0.7.2。前面幾張票要通過哪些 case 也沒寫。
- 信心：high。

**12. AC-06「Tried with the oldest and the newest Textual」沒說哪些 row 要這樣試**
- 位置：spec:77；trace:112-119、:195
- 證據：TR-53、55、56、57、58、39 不在 probe 裡，只有 stage-5 測試；`test.yml` 只安裝一組解析結果。因此看不出是 `k7-crash-*` 跑兩版就夠，還是全部 row 都要。
- 信心：medium。

**13. TR-38「whatever the reason」沒有可列舉的邊界**
- 位置：trace:112；spec:61-62、:77；probe:579-580
- 證據：harness 只模擬一種情形：Textual 把 `Segments` 放進 `_exit_renderables`，再由 `error_console` 印出。spec:62 說這個 case "takes the hook away"，其實沒有移除 hook，而是繞過它。報告若走別的輸出路徑，仍屬「whatever the reason」，卻沒有判準。
- 信心：medium。

**14. TR-43 的「fixed values (`timed out`, …)」是開放清單**
- 位置：trace:129；`cantus/tui/client.py:457`、`:460`、`:469`
- 證據：沒說 `ConnectTimeout: not connected within 5 s`、`UnsupportedProtocol: …`、`ConnectError: the proxy settings cannot be used`，以及 library message 前面的型別名算不算 fixed value。token 剛好是 `ConnectError`（12 字元）時，期望是 `ConnectError: …` 還是 `***: …`，無從判定。
- 信心：medium-high。

**15. Written forms 重疊時，哪個先換沒有定義**
- 位置：trace:16-17、:132；spec:80（AC-08）
- 證據：已知 token 以 `\` 結尾、訊息裡是 `\\` 的形式時，先換原形得 `***\`，先換加倍形得 `***`。兩者都能說是「every written form … masked」，但測試要比對精確文字。TR-37 的 32 字元 token 正好含 `\`、`'`、`"`。
- 信心：medium。

**16. TR-77 的「a list of hosts」沒有給清單**
- 位置：trace:166；spec:50
- 證據：兩條規則「equal for a list of hosts」，用什麼 host 由測試作者決定，清單只有 `localhost` 也會通過。可以直接指名 TR-14、TR-18、TR-20 的 host。
- 信心：high。

**17. AC-14 的「a test compares」沒有 oracle**
- 位置：spec:87；trace:162
- 證據：第 4 節是英文散文，CHANGELOG 是中文，guide 又有自己的文字。只有第 1 項有精確字串（指令）。其他 10 項要比項數、關鍵字還是 id，沒有寫。
- 信心：medium-high。

**18. TR-63／AC-13 的「as 0.7.2」沒列輸入，`--url` 又與別的 row 衝突**
- 位置：trace:147；spec:86
- 證據：malformed 與 at a limit 都只寫「as 0.7.2」，沒指名哪些值或哪些現有測試。`--url` 帶 token 而沒有 scheme 時，TR-26 要 SCHEME，並不是 0.7.2 的行為；TR-63 沒說例外。
- 信心：medium。

**19. 三處小的判準問題**
- trace:110（TR-36）：`copy` 與 `pickle`「not promised to work」，期望欄卻是「no token」。若 pickle 成功，看的是還原後的 `repr` 還是 pickle 的 bytes，沒說。信心 low-medium。
- trace:132 與 :135（TR-46、TR-47）：`SyntaxError` 顯示的那行若來自原始檔，TR-46 要遮，TR-47 說原始碼行不變。信心 medium。
- trace:162：指向「spec, after AC-16」，那段現在在 AC-17 與兩段說明之後（spec:97）。信心 high。

以上 findings 5 到 19 要求等級都是 P2。
