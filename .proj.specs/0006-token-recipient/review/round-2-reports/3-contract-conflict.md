# Epic 0006 規格對抗式審查：第 3 軸 Contract conflict，第 2 輪

## 1. Inputs read

以 dispatch 指定的 worktree 為準（commit 5ee1a3c）。我只有讀檔工具，所以沒有自行核對 HEAD，也沒有核對 prompt 的 SHA-256，請由 parent 核對。

| # | 檔案 | 狀態 |
|---|---|---|
| 1 | `spec.en.md` | read |
| 2 | `traceability.md` | read |
| 3 | `requirement.md` | read |
| 4 | `docs/adr/0020-no-token-over-http-by-default.md`（prompt 寫 0019，依 dispatch 改讀） | read |
| 5 | `reports/probe/README.md` | read |
| 6 | `reports/probe/probe.py` | read |
| 7 | `baseline.txt`、`prototype.txt` | read |
| 8 | `AGENTS.md` | read（由執行環境載入全文） |
| 9 | `CONTEXT.md` | read |
| 10 | ADR-0018、ADR-0013、ADR-0002 | read |
| 11 | `docs/agents/review.md` | read |
| 12 | `docs/agents/workflow.md` | read（全文） |
| 13 | `_reports/committee-2026-12-29-epic-0006/README.md` | read |
| 14 | `OPEN-QUESTIONS.md`，OQ-026 到 OQ-028 | read |
| 15 | `cantus/tui/client.py`、`_tls.py`、`_text.py`、`__init__.py` | read |
| 16 | `cantus/tui/app.py`、`widgets.py` | read |
| 17 | `cantus/cli.py`、`cantus/serve/_guard.py` | read |
| 18 | `test_no_secret.py`、`test_crash.py`、`leaks.py` | read |
| 19 | `docs/site/tui.md`、`pyproject.toml` 的 `tui` extra | read |

**另外讀的檔案**
- 專案文件：`docs/agents/runtime.md`、`language.md`、`domain.md`；`run-linux.sh`、`prototype.diff`（只當可行性參考）；T-0079 的票。
- Epic 0005：`traceability.md` 全文、`spec.en.md` 第 50 到 339 行、`review/chain-analysis.md` 的部分搜尋結果。
- CI：`cross-platform-install.yml` 全文，`test.yml` 部分。
- 產品文件（部分）：`CHANGELOG.md`、0.7.1 到 0.7.2 的 migration guide、`docs/site/protocols/serve.md`、`docs/quickstart-desktop.md`、`docs/tui.md`、`llms.txt`。
- 安裝的套件（部分）：textual 8.2.8（`app.py`、`worker.py`）、httpx 0.29.0（`_urlparse.py`、`_utils.py`、`_models.py`）、httpcore 1.0.9（`http_proxy.py`、`connection_pool.py`）。

沒有開啟 `review/round-1.md` 與 `review/round-1-reports/`。沒有執行任何程式，以下證據都來自讀檔。

## 2. Completion status

`complete`。必要輸入都讀到了。

## 3. Findings

沒有 P0；P1 一項，P2 十項。

### F1（P1，信心高）連 `127.0.0.1` 遇到 deadline 之後能不能再試 `[::1]`，規格給了相反的答案

- **位置：** `traceability.md` TR-19（第 77 行）對上同檔第 18 行、TR-08（第 76 行）、TR-15（第 72 行）；`requirement.md` D2（第 35 行）；`spec.en.md` 第 52 行。
- **違反的要求：** 受審檔案之間不得矛盾。`review.md` 第 164 到 167 行要求例外由使用者具名接受，並記下使用者被告知了什麼。
- **證據：**
  - 不得再試：第 18 行說 deadline 不算 refused。TR-08 把「no answer until the deadline」列為「fails in another way than refused」。TR-15 說之前有一次以 refused 以外的方式結束，這次被拒絕時就不連 `[::1]`。D2 也寫 deadline 之後不試，而且「never sends to `[::1]` again」。
  - 可以再試：TR-19 說被 deadline 放棄的嘗試「decides nothing for later requests」。
  - 同一個輸入（第一次等到 deadline，第二次被拒絕），TR-15 要求 `ConnectError`，TR-19 則允許把 token 送到 `[::1]`。AC-02 的「came to an end」沒有說 deadline 算不算。
  - TR-19 自己標了「(accepted)」。但 `requirement.md` 第 56 到 64 行請使用者接受的風險表沒有這一項，D2 給使用者看的仍是絕對的「never」。
- **影響：** 這是安全行為，兩張票或測試與實作可能各選一邊。使用者也不會知道這個例外存在。
- **建議：** 選定一種並讓四處一致。若保留 TR-19，D2 要寫出例外，並放進風險表。

### F2（P2，信心高）ADR-0020 與 D3 沒有寫 zone 的例外

- **位置：** `docs/adr/0020-…md` 第 14 到 15 行；`requirement.md` D3（第 36 行）；對上 `spec.en.md` 第 50 行、`traceability.md` 第 13 行、TR-18、TR-77。
- **違反的要求：** 規格與 ADR 不一致時必須明說。
- **證據：** ADR 說另一台電腦是「every host but `localhost` and a loopback IP literal, the rule of `cantus serve`」，D3 也說就是 `is_loopback_host`。spec 與 traceability 則把 `[::1%lo0]` 算成另一台電腦。`cantus/serve/_guard.py` 第 184 到 202 行沒有排除 zone；依 Python `ipaddress` 的行為，`::1%lo0` 是 loopback（推論，未執行）。空 host 也一樣：ADR 算另一台電腦，traceability 說「neither」。
- **影響：** ADR 是長期紀錄，之後照 ADR 改程式會改掉 TR-18。
- **建議：** ADR 與 D3 各補一句例外。

### F3（P2，信心中高）何時讀 proxy 設定，「as 0.7.2」與第 2.2 節相衝

- **位置：** `traceability.md` 第 56 行、第 13 行、TR-27、TR-28；`spec.en.md` AC-01、AC-05、AC-13；`requirement.md` D6。
- **違反的要求：** 受審檔案之間不得矛盾。
- **證據：**
  - 第 56 行只對另一台電腦檢查 proxy 設定，空 host 是「neither」，所以不檢查。
  - TR-27（沒有 token 的其他 scheme，例如 `ws://localhost`、`192.168.1.20:8765`）與 TR-28（沒有 host）要求「as 0.7.2」。0.7.2 建立 client 時一律讀 proxy 設定（`client.py` 第 330 行），壞掉的 proxy 會得到那一行錯誤。
  - AC-01 又說本機一律不讀，`ws://localhost` 因此同時落在兩條規則下。
  - AC-05 的「Proxy settings are read as in 0.7.2」與 D6 的「at every request as before」都沒有限定另一台電腦，字面上違反 AC-01 與 D1。TR-35 有限定。
- **影響：** 邊界輸入加上壞掉的 proxy 時，兩種實作都能說自己符合規格。
- **建議：** 在第 2.2 節寫明空 host 與其他 scheme 讀不讀，AC-05 補上「for another computer」。

### F4（P2，信心高）偏離 ADR-0018 的說明不完整

- **位置：** `spec.en.md` 第 94 行；`traceability.md` 第 186 行；`requirement.md` 第 19 行；`reports/probe/README.md` 第 7 行；對上 ADR-0018 第 25 行與第 72 到 78 行。
- **違反的要求：** 覆寫 ADR 必須明說。ADR 要求在終端機跑「the real `cantus tui` command」，對象是真的 `cantus serve`。
- **證據：** spec 只說明 server 是 harness 自己的。`probe.py` 第 167 到 170 行跑的是 `python -I -c "… from cantus.cli import main …"`，只有 `script=True` 的 `real-server` 用到 `cantus` 指令。多個案例還在同一個程序裡替換 `getproxies`、`getaddrinfo` 或 app 的方法。traceability 第 186 行卻寫「runs the installed command」。spec 只用「One case, `real-server`, runs the `cantus` command」暗示。
- **影響：** AC-15 的 stage-8 紀錄會被讀成所有案例都跑了真的指令。
- **建議：** 在第 94 行加上「其餘案例經由 `main()` 啟動，部分在程序內替換函式」，並改正另外三處。

### F5（P2，信心高）spec 說 harness 有案例拿掉 hook，實際上沒有

- **位置：** `spec.en.md` 第 62 行；對上 `probe.py` 第 579 到 580 行；`traceability.md` TR-38。
- **違反的要求：** 受審檔案之間不得矛盾。
- **證據：** spec 寫「a case of the harness takes the hook away」。`k7-crash-textual-changed` 沒有移除或停用 `_fatal_error`，而是直接把一份 `Traceback(show_locals=True)` 加進 `_exit_renderables`，註解也寫「whatever hook the app has」。
- **影響：** TR-38 括號裡的「the private method is gone, or not called」沒有直接證據，只驗了等效的結果。
- **建議：** 改寫這句話，或補一個真的讓 hook 不被呼叫的案例。

### F6（P2，信心中）AC-06 的「same report」比 TR-37、TR-51 與 D9 寬

- **位置：** `spec.en.md` AC-06（第 76 到 77 行）；對上 `traceability.md` TR-37、TR-51；`requirement.md` D9。
- **違反的要求：** spec 由 traceability 派生，不得互相矛盾。
- **證據：** AC-06 沒有限定條件：「Two runs that differ in the token only print the same report, for a token of 1 and of 32 characters」。TR-37 只對 `IntrospectionClient` 自己的失敗點這樣要求。TR-51 與 D9 則說，server 送回的 7 個字元以下的 token，以及使用自製 client 時的任何 token，都可能出現在報告裡，兩次執行的報告就會不同。
- **影響：** 照字面測 AC-06，會與已接受的行為相衝。
- **建議：** AC-06 補上「在 TR-37 的情況下」。

### F7（P2，信心中）「What it replaces of epic 0005」漏了 0005 的指令契約

- **位置：** `spec.en.md` 第 95 行；對上 `.proj.specs/0005-tui-availability/traceability.md` 第 87 行（§2.4）與第 202 行（TR-83）。
- **違反的要求：** 取代既有契約時要說明。
- **證據：** 0005 §2.4 規定當掉後 stderr 是「Textual's traceback」，TR-83 引用它。本 epic 改成自己的報告或 LEFT-OUT。spec 只列出 AC-14 與 TR-56。`run_tui` 的 docstring（`cantus/tui/__init__.py` 第 60 到 61 行）也寫「Textual has printed the traceback」，這一點由 TR-76 涵蓋。
- **影響：** 之後讀 0005 的人會以為 §2.4 仍然有效。
- **建議：** 在第 95 行補上 §2.4 與 TR-83。

### F8（P2，信心高；`docs/quickstart-desktop.md` 的部分信心中）改完後 `llms.txt` 仍會叫人為本機的 `cantus tui` 設 `NO_PROXY`

- **位置：** `traceability.md` TR-71、TR-70；對上 `llms.txt` 第 213 行、`docs/quickstart-desktop.md` 第 172 行。
- **違反的要求：** 不得與已公開的介面說明矛盾。
- **證據：**
  - `llms.txt` 寫，使用 proxy 的電腦連 `http://127.0.0.1:8765` 前要先設 `NO_PROXY`，「otherwise the proxy can receive the token」。D1 之後這句話不成立，而 TR-71 的頁面清單沒有它。
  - `docs/quickstart-desktop.md` 是網站頁以外的另一份檔案，有同樣的句子。TR-71 只寫「the desktop quickstart … and their mirrors」，在 `language.md` 裡 mirror 指 zh-tw，所以不確定是否包含這一份。
- **影響：** 公開文件與新行為相反，也與 TR-71 自己的規則不一致。
- **建議：** TR-71 列出確切檔案，加上這兩份。`README.md` 第 98 行說的是 `curl`，可以不改。

### F9（P2，信心中）stage 1 的 gate 沒有通過的紀錄，ADR 卻已標為 `accepted`

- **位置：** `requirement.md` 第 3 到 5 行；`docs/adr/0020-…md` 第 2 行與第 18 到 19 行；對上 `AGENTS.md` 的 Pipeline 表第 1 列、`workflow.md` 第 46 行、`domain.md` 第 58 到 59 行。
- **違反的要求：** stage 1 的 gate 是「the user confirms shared understanding」。
- **證據：** requirement 寫「Stage 1 was not a grilling」，公開介面的改變「nobody has approved them before」，使用者要到合併 specs PR 時才看。三份文件都沒有說這偏離 `workflow.md`。ADR 的 `accepted` 也早於使用者核准，而專案有 `proposed` 可用。四個回答還沒拿到是已知的事，這裡指的是沒有把 gate 的偏離寫出來。
- **影響：** 之後查紀錄的人會以為照流程確認過；Q3 若改變，已是 accepted 的 ADR 也要改。
- **建議：** 在 requirement 或 spec 寫明這項偏離由誰同意；ADR 在合併前用 `proposed`，或註明狀態於合併時生效。

### F10（P2，信心低）ADR 編號跳過 0019，沒有說明

- **位置：** `docs/adr/0020-…md`；對上 `docs/agents/domain.md` 第 61 行「Number new ADRs after the highest existing one」。
- **證據：** 這個 commit 裡最高的既有編號是 0018，沒有 0019。packet 的文件除了凍結的 prompt 以外都沒有提到 0019。
- **影響：** 很小。若 0019 屬於另一條 branch，合併順序會決定這條規則是否成立。
- **建議：** 在 PR 或 requirement 註明 0019 由誰使用。

### F11（P2，信心低）信任邊界表說報告會遮住 `@` 前的內容「as before」，但新的報告不會再印 URL

- **位置：** `spec.en.md` 第 46 行；對上 AC-06、TR-37、第 60 行。
- **證據：** 0.7.2 的報告出現 URL，是因為它印出變數，經由 client 的 `repr` 顯示。AC-06 之後不印任何變數，TR-37 還要求只差在 login 的兩次報告逐位元組相同。
- **影響：** 讀者會以為報告仍有遮蔽過的 URL。這張表也是 stage 3 紅隊與收尾分析的起點。
- **建議：** 改成「a report has no URL of the client」，把遮蔽說明留給 `repr`。

### 查過、沒有發現衝突的部分

- **Charter：** 規格走完整流程，並要求 CHANGELOG 與 migration guide；是否超出範圍也查過。
- **`CONTEXT.md`：** 沒有用到要避免的詞，也沒有重複定義。
- **ADR-0002：** 規格沒有要求攔截或吞掉 base-tier 例外，TR-57 維持原行為。
- **ADR-0013：** 發版條件一致。
- **K2、K3 的縮小：** Q3 與 Q4 已明說並等使用者回答，除了 F1 的 deadline 例外。
- **OQ-026 K5，OQ-028 J6、J7、J9：** 重新檢視條件都由 TR-73 接手。
- **第 2.1、2.2 節的簽名與文字：** 與 `cli.py`、`run_tui`、`CantusTUI`、`IntrospectionClient` 的現況相容；`--a` 的歧義已列為破壞性變更。
- **AC-16：** `leaving` job 確實存在，有 Windows，Python 是 3.10 與 3.13，與規格一致。
