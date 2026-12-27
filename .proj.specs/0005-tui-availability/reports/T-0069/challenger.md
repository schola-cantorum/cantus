# T-0069: the challenger's report on the first draft, and the answers

`harness-challenger` (fresh context), 2026-12-27, about the plan with the threads. It read files only. The first draft was not kept; line numbers in the report are those of that draft. The path of the checkout is written as `<repo>`, and the indentation of the hand-over is gone.

## Answers

| Objection | Accepted | What came of it |
|---|---|---|
| O1 a cancelled request makes another one fail | yes, measured | 39 of 1000 with a usual server. A request now waits up to 1 s for a given-up call: 0 of 1000. Row 5 |
| the shared context is used in a thread while httpcore sets its protocols | read, not run | the TLS object takes its copy when it is made, on the event loop, before the thread starts. The values are always the same |
| no thread to be had | yes | a failed connection; row 8 |
| leaving seen with OpenSSL 3.5 only | yes | CI runs other builds; the job of decision 5 comes first |
| O2 row 2 could not turn green | yes | the client's side, and the three calls that compute |
| O3 `aclose()` in row 3 | yes | a case of its own |
| O4 row 4 is no R row | yes | G, with a counter as the mutation; the thread is joined first |
| O5 the mutation of row 6 | yes | two requests that meet in each run |
| O6 texts cannot be written down | yes | compared with httpcore's own `start_tls` in the same run |
| O7 rows 9 and 10 | yes | G; repeated until the thread was alive; noted by `atexit` |
| O8 a cycle of references | checked | `main` leaves as many TLS objects to the collection (20 after 20 requests, both), so nothing changes |
| O9 figures without a script | yes | `behaviour.py`, `frames.py` |
| O10 no point for `start_tls` in the test of secrets | yes | row 8 |
| O11 when Health says `down` | yes | corrected |
| O12 Windows without `pywinpty` | yes | tried first |
| O13 the job as written would fail | yes | options and checkout are in the plan |
| O14 a later anyio | open | decision 2 names both ways; the coordinating session decides |
| O15 leaving first | yes | first step of phase 2 |
| the strongest objection, one lock for the client | recorded | decision 6 |

## The report as returned

只有閱讀，沒有執行任何程式。路徑相對於 worktree 根目錄 `<repo>`；`SP` = `.venv/lib/python3.13/site-packages`，`plan`、`probes/` 在 `.proj.specs/0005-tui-availability/reports/T-0069/`。

### 1. 目標對齊

方向符合目標：OpenSSL 的計算離開 event loop，context、憑證與主機名稱檢查都不變。

**O1（信心高；頻率未知）A5 的「取消如以前」不成立，一般的 server 也會碰到。**
- App 會同時跑 refresh 與 trace；移動游標會取消 trace，並立刻再要一次（`cantus/tui/app.py:358-371`）。
- 若取消時 trace 的 thread 正在計算，等鎖的 refresh 會馬上醒來。它看到 `is_alive()` 為真，就以 `_BUSY` 失敗（`prototype.diff:154-156, 173-175`）。
- 對昂貴的 server，新的 trace 與 refresh 都會立刻失敗。Health 顯示 `down`，Inspector 顯示「沒有 trace」的文字（`app.py:86-97`），最多到下一次更新。
- 沒有量到這一點：`lag.py` 不按鍵；200 次取消之後只試「a later call」；現有的「取消一個不影響另一個」只測 http（`tests/tui/test_client_deadline.py:317-333`）。
- 判定方法：以 https 並行 `snapshot()` 與反覆取消的 `workflow()` 1000 次，數 `ConnectError`，與 `main` 比較。
- 建議：後來者先短暫等被放棄的 thread 結束（有上限），再失敗；並加一列 https 的測試。

### 2. 假設

| 假設 | 狀態 | 若不成立 |
|---|---|---|
| `told.pop()()` 與直接呼叫等價 | 讀過各分支，成立（`SP/anyio/streams/tls.py:201-240`）。唯一差別是 `_broken` 在呼叫後才檢查，結果相同 | – |
| 放棄後沒有第二個 thread 碰 SSLObject | 成立：`standard_compatible=False`，關閉只動 transport（`tls.py:254-262`） | – |
| 共用的 context 可同時使用 | 未驗證。httpcore 每次連線都在 loop 上呼叫 `set_alpn_protocols`（`SP/httpcore/_async/connection.py:147`），此時 thread 可能正在交握。有害的信心低；讀 OpenSSL 與 `_ssl.c` 可定案 | 每次請求用自己的 context |
| thread 一定開得起來 | 未處理。`start()` 的 `RuntimeError` 會一路傳出，讓 app 結束（`app.py:248-256`）。信心中高；monkeypatch `Thread.start` 可定案 | 轉成 `ConnectError` |
| 離開時安全 | 只在 OpenSSL 3.5.x 上看過（`leaving.txt`、`lag.txt`） | 設計要改 |

### 3. 推理缺口

**O2（高）第 2 列照字面永遠不會綠。** `refuse_http_2` 與 httpcore 都在 loop 上呼叫 `selected_alpn_protocol()`（`_framing.py:147-148`、`connection.py:80-84`）。測試 server 也在同一個 loop 裡用 SSLObject（`tests/tui/loopback.py:4, 104`）。若在類別上替換 `sslobject_class`，server 端也會被卡住。應只看 client 端的 handshake、read、write。

**O3（高）第 3 列的 `aclose()` 情形不成立。** 關閉後得到 `client closed`，不是新文字，也不會恢復（`client.py:374-375`）。

**O4（中高）第 4 列不是 R。** `main` 沒有這個 thread，紅只因為掛鉤沒觸發。應改成 G，mutation 是換成計數器。另外，取消當下 thread 還活著，下一個請求前要先 join，否則結果看時間。

**O5（高）第 6 列的 mutation 殺不死。** `asyncio.Lock` 只在有人等待時才綁定 loop（標準庫 `asyncio/locks.py:98-105`）。第一個 `asyncio.run()` 只有一個請求，就不會綁定。兩次都要有競爭。

**O6（高）第 7 列不能寫死 `main` 的文字。** 訊息含 `_ssl.c` 行號，用語也隨 OpenSSL 版本不同。應在同一次執行中，與未替換的 `start_tls` 比較。

**O7（中高）第 9、10 列。**
- 在 `main` 上，status 與終端機也都正確；紅只因為沒有 thread，不是因為 `q` 在等。
- 結果看時間：`leaving.txt` 的 12 次有 4 次 thread 已結束。條件不符時應重試，不該算紅。
- 第 10 列要在 `atexit` 記錄 thread 是否活著。更早記錄的話，非 daemon 的 mutation 也會通過。

**O8（機制高、影響中）原型每次 `SSLWantReadError` 都留下參照循環。** 路徑是 `failed` → traceback → frame → `failed`（`prototype.diff:196-206`）。SSLObject 要等 GC 才釋放；若 write 拋錯，含 token 的請求位元組也是。拋出後 `del` 即可。關掉 GC 數 SSLObject 可定案。

**O9（高）有些數字沒有附證據。** 請求成本、200 次取消、51 萬個答案、離開測試，在 `probes/` 都沒有腳本。

**O10（中）第 8 列說「no secrets」已有測試。** 但 `test_no_secret.py:445-454` 沒有 `start_tls` 或 thread 這個失敗點。

**O11（高）決定 4 不精確。** 兩個請求都失敗，Health 才顯示 `down`（`app.py:307`）。

### 4. 替代方案

**O12 Windows 可以更小，也更有說服力。**
- `pywinpty` 從外面讀不到 console mode，所以無法證明「設定如前」（信心中高）。
- 替代：`subprocess.CREATE_NEW_CONSOLE` 加 `ctypes`，用 `WriteConsoleInputW` 送 `q`，離開前後比較 `GetConsoleMode`。Textual 正是這樣讀輸入與模式（`SP/textual/drivers/win32.py:143-155, 242-259`）。
- 這樣不需要第三方套件。能否在 GitHub runner 上執行：信心中，要試一次。

**O13（高）新 job 照寫會失敗，防護也不足。**
- `addopts` 有 `--cov`（`pyproject.toml:257`），只裝 `pytest` 會直接報錯。
- 這個 workflow 的 checkout 沒有 `persist-credentials: false`（`cross-platform-install.yml:28-29`），守門測試只查 `test.yml`（`tests/test_guardrail_config.py:510-521`）。兩者都要補。

**O14 較新的 anyio 不呼叫該方法時怎麼辦。**
- 照舊執行可以接受，但與現有做法不一致：httpcore 事件改名時，client 是拒絕（`client.py:424-426`）。
- 「我們的 CI 會變紅」只在有 PR 或 push 時成立，`test.yml` 沒有排程；使用者可能先裝到新版。
- 最小的中間做法：`wrap` 之後檢查 `run` 是否被呼叫過，約 3 行，再決定拒絕或告知。
- 若維持照舊執行，CHANGELOG 的「不能再」就是有條件的。

**O15 順序。** 最貴的未知是 Windows 與舊版 OpenSSL 上的離開行為。應先用原型跑那個 job，再寫其他列。

最強的反對意見：整個 client 共用一把鎖與一個「被放棄」狀態，讓互不相干的請求互相影響。O1 是它的直接後果。

### 5. 建議判定

**有條件。** 條件：
1. 解決 O1，並加上 https 的並行取消測試。
2. 修正第 2、3、4、6、7、9、10 列。
3. 處理 thread 開不起來與參照循環。
4. 新 job 補上 `--cov` 與 checkout 設定。
5. 離開測試先在三個系統上跑過。
6. O14 由協調 session 明確決定。

「每個呼叫都進 thread，保留 anyio 的 stream」這個核心選擇站得住：`lag.txt` 顯示只移交握時，重新交握仍占 17 %。
