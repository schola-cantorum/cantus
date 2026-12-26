# Security review：T-0068

- **範圍**：`1d5e8e4...bab78e5`（base 與 merge-base 都是 `1d5e8e4`），branch `tickets/T-0068/poll-interval-that-cannot-work`；沒有未提交或未追蹤的檔案。之後的修正（到 `98c1f91`）由兩次複查涵蓋。
- **做法**：一位 `harness-reviewer`（`claude-opus-5-6`，新的 context，只讀檔）列出所有候選，不受上游門檻限制；另一位獨立的 `harness-reviewer` 逐項過濾。兩位都沒有執行程式。
- **威脅模型**：server 或中間的任何人可能有惡意；終端機的輸出會被別人看到；本 epic 把 TUI 的可用性算在內。輸入指令的使用者可信。
- **結論**：沒有 HIGH 或 MEDIUM，也沒有依上游門檻要列入的漏洞。這次變更沒有讓 `cantus tui` 多顯示任何 token、網址或密碼。

| 編號 | 內容 | 嚴重度，信心 | 處置 |
|---|---|---|---|
| C1 | `run_tui`／`CantusTUI` 的 `ValueError`，frame 裡有沒遮蔽的 `url`；只有會列出變數的工具（如 `pytest -l`）才看得到 | LOW，高（可利用性低） | 不改，寫進計畫的「Not covered」。T-0054 的承諾只涵蓋 client 與 `cantus tui`；`run_tui` 既有的 `SystemExit` 也一樣。候選提議把檢查移到 `super().__init__()` 之後，反而會讓 Rich 印出 `url` |
| C2 | Windows 上極大的間隔：約 1e28 秒起立刻觸發；`1e300` 約 17 次後以 `OverflowError` 停止 | LOW（可用性），中（讀碼與計算） | 不改：使用者核准不設上限，0.7.1 也一樣。計畫原本說「不停觸發」不正確，已更正；給 T-0057 的契約建議用 `1e9` |
| C3 | 檢查早於 `super().__init__()`，Rich 帶變數的 traceback 畫不出來 | INFO，高 | 不改：目前的順序對保密有利，見 C1 |
| C4 | 不分大小寫比對時，`ſ` 被當成 `s`，`httpſ://` 會留下來 | INFO，高 | **已修正**：`re.ASCII`；測試先紅後綠，另有 mutation |
| C5 | `0.01` 秒時每秒有許多連線 | INFO，中 | 不改：由使用者自己選。允許的最高刷新頻率比 0.7.1 低；每個請求用新連線是 T-0052 已接受的代價 |
| C6 | 開發用探針把參數放進 shell 字串 | INFO，高 | 不改：輸入來自執行探針的開發者，也不在套件裡 |

## 誤報過濾

另一位獨立的審查者對照程式逐項判斷：六項的事實都成立，都不需要升級，C4 的修正正確且足夠，沒有漏掉新的漏洞。它更正了三處說法（C1 的理由、C2 對 `1e300` 的描述、C5 與 0.7.1 的比較），上表已照改。

## 沒有涵蓋

- Windows 與 Linux 都沒有執行。相依套件掃描由 CI 的 `pip-audit` 執行；本票沒有改相依。

## 候選報告（原文，只降低標題層級並縮短路徑）

### T-0068 第 7 階段安全審查：候選階段報告

#### 結論

- 沒有發現 High 或 Medium。候選共 6 項：3 項 Low、3 項資訊性。
- 這次變更沒有讓 `cantus tui` 指令多顯示任何 token、URL 或 proxy 密碼。
- 唯一多出來的資訊暴露面在 Python API：`run_tui`／`CantusTUI` 現在會丟 `ValueError`，而它的 frame 保有未遮罩的 `url`（C1）。
- 以下全部是讀碼與推理，**我沒有執行任何程式**。引用的實測數字來自作者的紀錄檔，我沒有重跑。

#### 範圍

| 項目 | 內容 |
|---|---|
| Checkout | `<repo>/` |
| Base（也是 merge-base） | `1d5e8e40243a672224871da4494b7f6449a01f1b` |
| HEAD | `bab78e54df5fe58c99c4be00ad2dd1c9250b7539`，branch `tickets/T-0068/poll-interval-that-cannot-work` |
| pending／untracked | 依派工說明為無。我沒有 Git 工具，無法自行確認 |

**整份讀過：**
- `manifest.txt`、`all.diff`、`shipped.diff`
- security-review 的 `SKILL.md` 與 `references/upstream-security-review.md`、`docs/agents/review.md`、`docs/agents/runtime.md`
- `cantus/tui/__init__.py`、`app.py`、`client.py`

**讀了相關段落：**
- `cantus/cli.py`、`stage8-probe/run.py`、`tests/tui/test_no_secret.py`、`tests/tui/loopback.py`
- epic 0005 的 `spec.en.md`（第 195 行以後）、T-0054 的 `test-plan.md`（第 20 行以後）
- `.venv` 內 Textual 的 `timer.py`、`_time.py`、`_win_sleep.py`、`reactive.py`、`app.py`，以及 Rich 的 `traceback.py`、`pretty.py`

`AGENTS.md` 的內容由 session 載入。票的內容取自 `all.diff`。

#### 候選

##### C1. 間隔錯誤的 `ValueError` 帶著含登入資料的 `url` frame 離開 `run_tui`

- **位置：** `cantus/tui/__init__.py:61`、`:84`；`cantus/tui/app.py:179`
- **類別／嚴重度：** 敏感資料暴露／**Low**
- **信心：** 事實 0.9；實際造成外洩 0.3
- **攻擊者前提：**
  - 看得到終端機、CI log 或錯誤回報服務。
  - 呼叫者用 `run_tui("http://user:pw@host", poll_interval=<不合法>)`，或直接呼叫 `CantusTUI(url=…)`。
  - traceback 由會列出變數或參數的工具印出，例如 `pytest -l`、`pytest --tb=long`、IPython `%xmode Verbose`、會收集 frame 變數的錯誤回報工具。
- **資料流：** `url` 參數 → `run_tui` 與 `_run_to_the_end` 的區域變數 → `CantusTUI.__init__` 的參數 → `_check_interval` 丟例外 → 三個 frame 都掛在 traceback 上，`url` 沒有經過 `_masked`。
- **證據：**
  - 同一個 epic 對相鄰的參數已有保護。`client.py:304-306` 寫明「First of all, because a traceback shows the variables of this frame」，並先 `del url`，之後才丟 `timeout` 的 `ValueError`。
  - `test_no_secret.py:428` 的 `test_a_refused_timeout_does_not_show_the_login_of_the_url` 守著那個行為。`poll_interval` 沒有對應的處理或測試。
  - 這是新路徑。以前 `-1` 是卡死；`0`、`inf` 會照常啟動，不丟例外。票自己也指出，有人會用這兩個值關掉自動刷新，所以這條路徑在 headless 測試裡碰得到。
- **不會洩漏的部分：**
  - Python 預設的 traceback 不列變數，例外訊息也是固定文字。
  - 預設 traceback 會印出呼叫者自己的那行原始碼。URL 若直接寫在那一行就看得到，但任何例外都是如此。
  - `client` 這個變數顯示的是已遮罩的 `repr`。
  - token 不在這些 frame 裡。
- **既有承諾：** T-0054 test plan 的「Where the promise ends」只對 `IntrospectionClient` 與 `cantus tui` 作保，沒有納入 `run_tui`。因此這是與既有做法不一致，不是違反已寫下的承諾。
- **建議（擇一）：**
  1. 在 `run_tui` 與 `CantusTUI.__init__` 丟例外之前，先讓 `url` 不再是該 frame 的變數，並加一個與 timeout 對稱的測試。`_run_to_the_end` 的 frame 也要處理。
  2. 接受現況，把這點補進「Not covered」。

##### C2. Windows：沒有上限，極大的間隔會讓計時器不停觸發或死掉

- **位置：** `cantus/tui/__init__.py:34`（上限是 `sys.float_info.max`）
- **類別／嚴重度：** 可用性／**Low**
- **信心：** 0.7（讀碼與手算，沒有在 Windows 執行）
- **攻擊者前提：** 沒有攻擊者。使用者在 Windows 自己輸入約 1.7e28 秒以上的值。
- **控制流：** `set_interval` → `Timer._run` → `_win_sleep.py:75` 的 `LARGE_INTEGER(int(sleep_for * -10_000_000))`。
  - **約 1.7e28 到 1.8e301 秒：** 乘積是 2^64 的倍數，ctypes 截成 64 位元後變成 0，計時器立刻到期。每次到期都呼叫 `_tick`，前一次刷新一結束就再發下一次。
  - **約 1.8e301 秒以上：** 乘積是 `-inf`，`int(-inf)` 丟 `OverflowError`，而 `Timer._run_timer` 只攔 `CancelledError`，所以計時器的 task 會死掉。`Timer._stop_all` 在離開時 await 同一個 task，也只攔 `CancelledError`，因此按 `q` 時可能冒出 traceback。這一種在 `test-plan.md` 沒有提到。
  - **約 9.2e11 到 1.7e28 秒：** 截斷後的值不規則，多半是等很久，少數可能立刻到期。
- **影響：** 對 server 連續發送請求（同一時間最多一個刷新）、CPU 偏高。事件迴圈仍會讓出控制權，所以按鍵應該還有作用，`p` 也能停止。
- **證據：** 計畫已把 `1e300` 列為「Not covered」，使用者也核准不設上限；上限問題本身是已知並接受的。這裡補充的是 `OverflowError` 那一段。另外 `run.py` 把 `1e300` 列為「應該正常執行」，在 Windows 上不成立。
- **不是新引入：** 0.7.1 也接受這些值。
- **建議：** 把上限設成 `1e9` 之類的值，約 31 年，三個平台都在安全範圍內，票建議的替代值 `1e9` 仍然可用。若維持現狀，在「Not covered」補上 `OverflowError`。

##### C3. 檢查早於 `super().__init__()`，Rich 帶變數的 traceback 畫不出這個錯誤

- **位置：** `cantus/tui/app.py:179-180`
- **類別／嚴重度：** 錯誤處理／**Low**（接近資訊性）
- **信心：** 0.7（讀碼）
- **前提：** 呼叫者使用 `rich.traceback.install(show_locals=True)`，或在另一個 Textual app 的 handler 裡建立 `CantusTUI`。
- **控制流：**
  1. frame 裡的 `self` 尚未初始化。
  2. Rich 的 `pretty.traverse(self)` 呼叫 `App.__rich_repr__`，讀取 `self.title`。
  3. `reactive.py:299-302` 因為物件沒有 `id` 而丟 `ReactiveError`。
  4. `rich/pretty.py:667` 的 `list(...)` 沒有保護，所以畫 traceback 這件事本身失敗。
- **影響：** 使用者會先看到一段與間隔無關的錯誤，之後才由 Python 補印原本的例外。沒有祕密外洩；在這條路徑上，C1 的 `url` 反而不會被 Rich 印出來。
- **建議：** 若處理 C1，一併考慮把檢查放到 `super().__init__()` 之後。單獨來看可以不修。

##### C4. `re.IGNORECASE` 沒有限定 ASCII，`httpſ://` 會被當成 `https://` 保留

- **位置：** `cantus/tui/client.py:141`
- **類別／嚴重度：** 遮罩不精確／**資訊性**
- **信心：** 行為 0.9；有實際危害 0.05
- **說明：** Unicode 模式下，`s` 不分大小寫時也匹配 `ſ`（U+017F）。因此 `httpſ://pw@h` 顯示成 `httpſ://***@h`，舊的 pattern 會整段遮成 `***@h`。這是我找到**唯一**一種新 pattern 比舊的多顯示內容的輸入。
- **影響：** 多出來的只有固定的 `httpſ` 五個字元。使用者名稱要剛好等於它才算洩漏。它與 A6「只保留 `http://` 與 `https://`」的字面略有出入。
- **建議：** flags 加上 `re.ASCII`。`.` 與 `DOTALL` 的行為不受影響。

##### C5. 接受 `0.01` 時，單一 TUI 每秒可對 server 開約 180 到 270 條新連線

- **位置：** `cantus/tui/__init__.py:20`
- **類別／嚴重度：** 資源消耗／**資訊性**
- **信心：** 0.8（數字由作者的紀錄推算）
- **前提：** 使用者自己選 `0.01`。server 無法改變這個值。
- **推算：** `intervals.txt` 在 `main` 量到每秒約 90 次刷新。每次刷新有 `/introspection` 與 `/health`，有選取的 run 時再加一次 trace。每個請求都用新連線（`_http()` 每次重建），經過 tunnel 還要再加 TLS 交握。
- **限制因素：** 同一時間最多一個刷新，前一個沒結束就不會開始下一個。server 若回得慢，頻率會跟著下降。
- **比較：** 這次變更是改善。0.7.1 接受 `1e-5`，量到每秒 161 次。使用者也核准了這個下限。
- **建議：** 不必改程式。可以在頁面提醒，對別人的 server 或經過 tunnel 時不要設得這麼短。

##### C6. 開發用探針把命令列參數放進 shell 字串

- **位置：** `.proj.specs/0005-tui-availability/reports/T-0068/probes/intervals.py:41`、`:44`；同類的寫法在 `stage8-probe/run.py:537`
- **類別／嚴重度：** 命令注入／**資訊性**
- **信心：** 事實 0.9；可利用 0.02
- **說明：** `value` 只用單引號包住，之後由 tmux 交給 shell；`:44` 的 `value` 與腳本路徑連引號都沒有。值含單引號或路徑含空白時，指令會被拆開。
- **為什麼風險極低：** 輸入來自執行探針的開發者本人。`run.py` 的 `interval` 只用檔案內的常數。這些檔案都不在 `cantus/` 套件目錄下。
- **建議：** 若之後重用 `intervals.py`，改用 `shlex.quote`。

#### 查過、沒有問題的部分

**`_masked`**
- **不會少遮。** 新舊 pattern 都遮到最後一個 `@`，差別只在前面保留什麼。輸入以 `http(s)://` 開頭時兩者相同，其他情況新的什麼都不保留。C4 是唯一例外。
- **各種形式推演過：** `user://pw@h`、`htp://…`、`//user:pw@h`、`http:/user…`、前置空白、大寫 scheme、IPv6、密碼含 `/`、`@` 或換行，都不會露出登入資料。`^` 沒有搭配 `MULTILINE`，所以換行不能製造第二個起點。
- **效能是線性的。** `.*` 只回溯一次，沒有巢狀量詞；加上可省略的群組最多掃兩遍。輸入也來自可信的使用者。
- **既有限制，不是這次引入：** 沒有 `@` 的字串不會遮，例如 `http://user:1234` 或 `alice://part`；`%40` 也不算 `@`。前者的 `http://` 形式已寫在 T-0054 的「Not covered」。

**`_check_interval` 與 `_poll_interval`**
- `nan`、正負無限大、`-0.0`、極小值、`bool`、字串、`None`、`Decimal`、`10**400` 都會被拒絕。Python 比較 int 與 float 是精確比較，不會丟 `OverflowError`。
- `float(text)` 對任何字串只會丟 `ValueError` 或其子類別，所以不會漏出 traceback。
- CLI 訊息是固定文字，不再重複使用者輸入的值，比以前的 `invalid float value: '…'` 更安全。usage 也不含 `--url` 的值。
- `cantus.tui` 頂層只 import `sys`，所以缺少 `tui` extra 時檢查仍然有效。

**錯誤路徑與已建立的 client**
- `run_tui` 先回報 token、URL、proxy、憑證的問題，再檢查間隔。這些訊息都是固定文字。
- 若 client 因未預期的原因建立失敗，接著又遇到不合法的間隔，`ValueError` 是在 `except` 之外丟出，不會串接前一個例外。
- 丟出 `ValueError` 時 client 已經建好但沒有關閉，這無妨：建構子不送出請求，`_running` 是空的，沒有連線要收。
- 在 CLI 路徑上，值早在 argparse 就被擋下，不會走到這裡。

**接受的間隔是否還會卡死（macOS、Linux）**
- `Timer._run` 略過過期的觸發後，下一次到期落在一到兩個間隔之後。間隔 0.01 秒時，每輪都會真的 `asyncio.sleep` 並讓出控制權，與單次 tick 花多久無關。
- 惡意 server 只能讓單次刷新變慢或變重，不能讓計時器停止等待。
- `1e300` 在這兩個平台只是等很久。

**測試與 harness**
- 新的單元測試替換掉 `CantusTUI.run`，不會啟動計時器，也不會連線。
- `test_client_deadline.py` 的修改只是收緊期限。傳入 0 秒時 `all_closed` 仍會先跑一輪事件迴圈。
- `interval` 情境用 `alarm` 加 `exec`，Python 沒有處理 `SIGALRM`，所以卡死的程式會被終止；`Run.__exit__` 另外會關掉 tmux server。這個情境沒有使用任何憑證。
- `mutations.py` 不經過 shell，子程序有 100 秒逾時，並使用縮減過的環境變數。
- 新增的紀錄檔裡沒有看到 token、密碼或本機家目錄路徑。

#### 涵蓋限制

- 沒有執行測試、探針或 mutation，也沒有在 Windows、Linux 上驗證。
- 沒有做相依套件的漏洞掃描；這份 diff 沒有更動相依。
- 沒有審查 epic 其他票已合入的程式，只在追蹤資料流時讀過。跨票的串連分析屬於 epic close-out。
- 這是候選階段，還沒有經過獨立的誤判過濾。依 upstream 的報告門檻（HIGH／MEDIUM、信心 0.8 以上），六項都不會進正式報告。C1 與 C2 屬於派工指定的威脅模型（終端機輸出、TUI 可用性），建議仍交給使用者判斷。
