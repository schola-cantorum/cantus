# T-0068, stage 6: code review

Base `1d5e8e4`, reviewed at `bab78e5` (2026-12-26). Two fresh `harness-reviewer` runs (`claude-opus-5-6`), one axis each, reading only. No high finding on either axis, 7 medium, all in records, harness and the contract list. The fixes are in `9b6da31`, `a7df7bd` and `98c1f91`, those of records in the commit that adds this file.

## Dispositions: Standards

| Id | Finding | Disposition |
|---|---|---|
| S-1, S-16 | `challenger.md` is kept, in Chinese; the first draft is not | stays: the brief of the coordinating session asks for it, as in T-0049, T-0054 and T-0055. The rule in `claude-orchestration.md` and the practice differ; for the retrospective |
| S-2 | the zh-TW section of the ticket leaves out most of the scope | fixed |
| S-3 | the contract line contradicts itself | fixed, see F2 |
| S-4 | only `/introspection` was counted | fixed: any request |
| S-5 | the record does not show the command that ran | fixed |
| S-6 | the reason for 0.01 on Windows does not hold | corrected in the plan, "Changes since the approval" |
| S-7, S-8, S-11, S-14, S-15 | outdated or missing words in records | fixed |
| S-9 | row 12 was taken out after the approval | stays out; told to the user in the summary and the pull request |
| S-10 | three mutations were said to cover row 3 | fixed: the labels say row 1, and row 3 has two of its own |
| S-12 | no output of the coverage run | the command is in the ticket; the output is not kept |
| S-13 | some rows were not red one at a time | true; written into `red-green.txt` |
| S-17, S-18, S-20 | the pages do not say that the usage comes first; different examples; wording | fixed |
| S-19 | "When `cantus tui` does not start" does not name the interval | dropped: this ticket may touch the sentences about `--poll-interval` only; the cell of the flag says it |
| S-21 | T-0057 is not blocked by T-0068 in its ticket | its ticket belongs to another session; told to the coordinating session |
| C-1 to C-3, C-5, C-6 | docstrings, dead code, `perl` not named | fixed |
| C-4 | the helper's docstring does not name the one deadline | dropped: the comment stands at the deadline |
| Smells 1, 4, 7 | the check, the verdict and the mutation runner resemble others | dropped: each says what it needs by itself, and the ticket is to stay small |
| Smells 2, 5 | 0.01 stands in four texts; a `dict` in the harness | dropped: tests hold the texts; the `dict` is local |
| Smells 3, 6 | a name; the flow in `run.py` | fixed: `_INTERVAL_RULE`; one assignment |

## Dispositions: Spec

| Id | Finding | Disposition |
|---|---|---|
| F1 | `1e300` refreshing without a pause would pass | fixed: at most once |
| F2, F3, F12 | the contract lines: wrong, ambiguous, `bool` and the version sentence missing | fixed |
| F4, F13 | docstrings do not state the rule for types; tiny values | fixed |
| F5 | the harness does not check the usage nor that nothing was drawn | usage: fixed. Drawing: no request stands for it; row 1 checks that the app is not run |
| F6 | a command that cannot start is a FAIL | fixed |
| F7 | the rate cannot be read from the record | fixed: seconds are printed |
| F8 | the test of row 5 allows a wide range of rates | dropped: it is T-0049's; stage 8 asks for 20 refreshes |
| F9 | row 6 could pass although the package needs Textual | fixed: a process of its own, with a mutation |
| F10 | `-inf` with a space gets argparse's own words | in the contract list |
| F11 | the lists of the two pages differ | fixed |
| F14 | a blocked event loop could hide a late close | dropped: improbable, and a wall-clock assertion would make the test unsteady |
| F15 | the hanging programs disturb other scenarios | fixed: said in the README |

## Reviews of the fixes

- `bab78e5..a7df7bd`, both axes and the pattern: nine minor findings. Fixed in `98c1f91`, but for the minimum of 20 refreshes (its second), which stays with its reason written beside it.
- `a7df7bd..98c1f91`, wording only: product behaviour unchanged; four minor findings. The two about the harness's comments are fixed. The two about the words of docstrings in `cantus/` are not, so that `cantus/` stays what stage 8 ran.

## The reports as returned

Only the levels of the headings and paths of the machine were changed.

### T-0068 第 6 階段審查：STANDARDS 軸

**範圍：** base `1d5e8e4` → HEAD `bab78e5`，沒有待處理變更。我只有讀檔工具，沒有執行測試、mutation、git 或 harness。以下都是讀程式碼並對照已提交紀錄得到的。

**結果：** 高 0、中 5、低 16，另有判斷性的 smell 7 項。產品程式碼沒有違反明文標準。中級發現都在紀錄、票與 harness。

路徑以 `<repo>/` 為根目錄。縮寫：
- `R68/` = `.proj.specs/0005-tui-availability/reports/T-0068/`
- `S8/` = `.proj.specs/0005-tui-availability/reports/stage8-probe/`
- `票` = `.proj.tickets/0005-tui-availability/T-0068-poll-interval-that-cannot-work.md`

---

#### A. 明文標準與紀錄正確性

##### 中

**S-1. `challenger.md` 整份入庫，違反兩條規則。信心：高（條文）、中（是否要改，因為有先例）**
- 位置：`R68/challenger.md:1-215`
- 規則一：`docs/agents/claude-orchestration.md:64-65`「The report stays in the conversation and is not saved as a review record」。`CLAUDE.md:15-16` 也這樣寫。
- 規則二：`docs/agents/language.md:15` 規定 `reports/<ticket-id>/*.md` 用英文，這份報告從第 27 行起是中文。
- 先例：T-0049、T-0054、T-0055 都有同名檔案，所以實務和規則已經分開。
- 建議：請使用者選一種。一是改規則，寫明可以提交並允許原文語言；二是只留英文的「Answers」表。

**S-2. 票的 zh-TW 段落沒有寫出使用者要稽核的主要內容。信心：高**
- 位置：`票:36-39`
- 規則：`language.md:79-82`，這一段要寫「what this ticket does and what done looks like」，並與正文同一次修改。
- 證據：這一段只講負數會卡死、之後會被拒絕。缺少：
  - 下限 `0.01`，以及 0.7.1 能用的較小值會被拒絕；
  - `0` 與 `inf` 也被拒絕；
  - Python 端會丟 `ValueError`（A4）；
  - 與間隔無關的 A6（遮蔽使用者名稱）與 A7（取消測試）。
- 影響：使用者只看這一段，不會知道票的範圍比原決定大。
- 建議：補三到四句。

**S-3. 給 T-0057 的契約列自相矛盾，會寫進 CHANGELOG。信心：高**
- 位置：`票:51` 對 `票:50`
- 證據：第 51 行說「Refused now although they ran in 0.7.1: numbers above 0 and below 0.01」。第 50 行說 `1e-9` 在 0.7.1 會卡死，`intervals.txt` 最後一段也證實。`5e-324` 在 0.7.1 會畫，但從不自動刷新。
- 規則：ticket-rules 第 2 節的 Contract list，T-0057 直接照它寫 CHANGELOG 與遷移指南。
- 建議：改成「大約 `1e-7` 以上、0.01 以下的值在 0.7.1 能跑，現在被拒絕；更小的會卡死或不刷新」。`1e-7` 是實測到能跑的最小值。

**S-4. `interval` 判定說「任何請求之前」，實際只數 `/introspection`。信心：高（讀碼）、中（影響）**
- 位置：`S8/run.py:548`、`S8/verdict.py:252, 264`、`R68/test-plan.md:87`
- 證據：`requests` 是 `len(run.starts(ROLL_UP))`，而 `ROLL_UP = "/introspection"`。訊息卻是「N requests reached the server」，docstring 是「before any request」，計畫寫「no request at the server」。只送了 `/health` 的版本不會被抓到。
- 規則：hard rule 4，驗證要如實說明涵蓋範圍。
- 建議：拒絕值改數 log 裡所有 `start` 行，或把文字改成「no roll-up request」。

**S-5. `interval` 的第 8 階段紀錄寫的不是真正執行的命令列。信心：高**
- 位置：`S8/run.py:535-537, 555-556`；`tell()` 在 `:370`
- 證據：真正執行的是 `exec perl -e 'alarm 25; exec @ARGV' … tui …`。結束後 `run.tui = shown` 換回沒有包裝的版本，才由 `tell()` 印出。
- 規則：ADR-0018 的表要求 `cantus tui` 紀錄「the command line」；ticket-rules 第 3 節也要求。
- 影響：讀紀錄的人不知道有 25 秒的 `alarm`。被 SIGALRM 結束的程式會被誤讀。
- 建議：刪掉還原那一步，或在 note 加「under `alarm 25`」。

##### 低

**S-6. Windows 的理由和程式碼對不上。信心：中高（讀碼，沒在 Windows 執行）**
- 位置：`R68/test-plan.md:30, 34, 35`
- 計畫說 Windows 上 1.5 ms 以下「does not wait at all」，所以 `0.001` 在 Windows 不行，也以此推出 0.01 有「七倍」餘裕。
- 但 `textual/_time.py:28` 在 Windows 一定 `await asyncio.create_task(win_sleep(secs))`，即使是 `no_sleep_coro` 也會讓出一輪給事件迴圈。challenger 的 O7（`challenger.md:122`）已經說過同一件事。
- 影響：這是下限選 0.01 而不是 0.001 的理由之一，也是使用者核准時看到的說明。
- 建議：在「Changes since the approval」更正。0.01 仍可保留，理由改成「未在 Windows 驗證，留餘裕」。

**S-7. 對 O2 的回答已經過時。信心：高**
- 位置：`R68/challenger.md:16`「the coordinating session settles it, and the PR says that the user has not read the plan」
- 使用者後來在 `eab4108` 核准了計畫（`test-plan.md:5`、`票:47`）。照這句寫 PR 會寫錯。
- 建議：加上「overtaken: approved by the user on 2026-12-26」。

**S-8. 引用了計畫裡沒有的字。信心：高**
- 位置：`R68/test-plan.md:98`「The plan had it as "if cheap"」
- 第 12 列（`:74`）的原文是「if one more parameter does it」。
- 建議：引用原文。

**S-9. 核准後拿掉第 12 列，沒有使用者再次核准的紀錄。信心：中**
- 位置：`R68/test-plan.md:98`
- hard rule 2 規定測試計畫由使用者核准。變更有揭露，計畫也留了條件，但條件是「多一個參數做得到就做，已經綠就當 G」，沒有寫「可以刪除」。A6 仍有第 11 列。
- 建議：在 PR 或對話裡向使用者明說這一項。

**S-10. 三個 mutation 標成涵蓋第 3 列，紀錄只證明第 1 列。信心：高**
- 位置：`R68/mutations.py:33-35, 42, 67`；`R68/mutations.txt:4-6, 13`
- 證據：pytest 用 `-x`，第一個失敗就停，三行的失敗測試都是第 1 列的。「the constructor does not check」標「3, 4」，但 `-k run_tui_refuses` 只跑第 4 列。
- 影響小：第 3 列是 R，有 red-green 紀錄。
- 建議：改標籤，或對第 3 列另跑一次。

**S-11. coverage 表的 mutation 數量掛錯列。信心：高**
- 位置：`票:59-60`
- 第 1、2、6、7 列只有 10 個 mutation（3＋2＋3＋1＋1）。「12」包含第 3、4 列的 2 個。
- 建議：改成 10 與 2。

**S-12.「every line and branch」沒有紀錄。信心：高（沒找到輸出）**
- 位置：`票:59`
- `R68/` 裡沒有 coverage 輸出，也沒寫量測命令。`票:66-67` 的 4870 與 890 個測試也一樣只有數字。
- 建議：附上命令與結果行。

**S-13. 有些紅燈不是一次一列。信心：中高**
- 位置：`R68/red-green.txt:22-33`、`:34-39`
- 規則：hard rule 2 與 workflow 第 5 階段，「one seam, one failing test, one minimal implementation」，R 列「fails for the reason it names」。
- 證據：第 8 列先紅，接著第 11、12 列紅，最後一起綠。第 10 列的紅只是 collection error，沒有顯示判定本身失敗的原因。
- 建議：在紀錄註明這兩處偏離。第 10 列可補一個 mutation。

**S-14. CPU 數字漏講一個干擾因素。信心：高**
- 位置：`R68/test-plan.md:11`
- 計畫只說按鍵讓 CPU 偏高。`intervals.txt:1` 還寫著最多四個值同時執行，所以 CPU 只是近似值。
- 建議：把這句抄進計畫。

**S-15. `callers.txt` 沒寫是哪個 build。信心：高**
- 位置：`R68/probes/callers.txt:1-11`
- `intervals.txt` 有 commit、Python 與 Textual 版本，這份完全沒有，卻是計畫 decision 2 的依據。ADR-0018 只約束第 8 階段，所以列為低。
- 建議：補一行檔頭。

**S-16. challenger 審的第一稿沒有保存。信心：中**
- 位置：`R68/challenger.md:3`、`test-plan.md:7`
- 報告一直引用第一稿的內容與行號，讀者無法核對。T-0054、T-0055 都留有 `test-plan-draft-1.md`。
- 建議：如果 S-1 決定保留報告，就補上第一稿。

**S-17. 兩份頁面都說「印出一行說明」，實際還有 usage。信心：高**
- 位置：`docs/site/tui.md:28`、`docs/site/zh-tw/tui.md:28`、`票:39`
- 證據：argparse 先印 usage（`callers.txt` 顯示兩行），最後才是說明。A1 自己也寫「the usage, one line with the reason」。
- 影響：初學者看到三行，會不確定要看哪一行。
- 建議：「先印出用法，最後一行說明原因」／"prints the usage and, in the last line, the reason"。

**S-18. 中英頁面列的情況不同。信心：中**
- 位置：同上兩行
- 英文是「a value that is not a finite number」，中文是「無限大、`nan` 或文字」。中文比較具體，英文讀者不知道文字與 `nan` 也算。`nan` 對高中生也沒有解釋。`language.md:31` 說中文頁是 mirror。
- 建議：英文補例子，例如「such as `inf`, `nan` or a word」。

**S-19.「無法啟動時」一節沒提到間隔。信心：中**
- 位置：`docs/site/tui.md:30-43`、`docs/site/zh-tw/tui.md:30-43`
- 這一節只講結束代碼 1 的四種情況。因為間隔而無法啟動（代碼 2）的人，會在這裡找不到答案。
- 建議：加一句連回旗標表。

**S-20. 中文措辭。信心：中**
- `票:38`「只能從別的地方強制結束」不清楚，建議「只能從另一個終端機強制結束它」。
- `docs/site/zh-tw/tui.md:28`「如果設得更小，或設成無限大、`nan` 或文字」連用兩個「或」，建議「如果設成更小的值、無限大、`nan` 或文字」。
- 沒有發現中國大陸用語。

**S-21. 票與票之間的關係沒有完整記錄。信心：高（事實）**
- `T-0057-changelog-and-migration-guide.md:6` 的 `blocked_by` 沒有 T-0068，但使用者決定的順序是先 T-0068。依 `issue-tracker.md:108` 算出的 frontier 會說 T-0057 不受這張票阻擋。challenger O16 已指出，`challenger.md:30` 說交給另一個 session。
- `.proj.specs/0005-tui-availability/ticket-rules.md:3-4` 的適用清單也沒有 T-0068，票卻說它適用。
- A6、A7 依票自己的說法「have nothing to do with the interval」（`票:48`），與 workflow 第 9 階段「One branch, one ticket」有出入。使用者已隨計畫核准，所以只是記錄。
- 建議：合併前確認 T-0057 的邊有人補上。

---

#### B. 小的程式碼與註解問題（低，屬判斷）

- **C-1. docstring 說得比事實多。** `cantus/tui/__init__.py:25-28` 說被拒絕的值是「Textual's timer cannot keep」、極小值「never waits」。但 0.001 到 0.01 都能用（`intervals.txt` 有實測），拒絕是為了留餘裕。建議寫出 0.01 是刻意取的安全下限。信心：高。
- **C-2. docstring 語意不明。** `cantus/cli.py:76`「this exception type only」沒有先說是哪個型別。建議直接寫 `ArgumentTypeError`。信心：高。
- **C-3. `run_tui` 的 docstring 沒說順序。** `cantus/tui/__init__.py:55-57`：token 與間隔都錯時，先得到 `SystemExit`，不是 `ValueError`。計畫（Design 第 3 點）有寫，公開文件沒有。信心：高。
- **C-4. 測試 helper 的說明沒跟著改。** `tests/tui/test_client_deadline.py:340` 沒提到新的「兩者合計 1 秒」，`:344` 的 `# for both` 太短。信心：中。
- **C-5. 死程式碼。** `R68/probes/intervals.py:65` 的 `"no effect" if end.seconds is None` 走不到，因為前面已經 return。信心：高。
- **C-6. README 沒寫需要 `perl`。** `S8/README.md:54-55` 只說 kernel 會結束程式，沒說 `interval` 依賴 `perl`。信心：中。

---

#### C. Smell baseline（判斷性，不是違規）

1. **Duplicated Code：** `cantus/tui/__init__.py:30-36` 與 `cantus/tui/client.py:309-315` 的檢查只差下限與名稱，連註解都一字不差。可抽成 `_check_seconds(name, value, …)`。計畫是刻意沿用同一規則，所以共用更合理。信心：高。
2. **Shotgun Surgery：** 有 `_SHORTEST_INTERVAL`，但 `0.01` 又寫死在 `cli.py:207`、`__init__.py:53`、`app.py:178`。說明文字至少可用 f-string。信心：高。
3. **Mysterious Name：** `_INTERVAL`（`__init__.py:21`）是錯誤訊息，旁邊的 `_SHORTEST_INTERVAL` 卻是數字。建議 `_INTERVAL_RULE`。信心：中高。
4. **Duplicated Code：** `S8/verdict.py:257-269` 幾乎重做 `failure()` 的 `:228-243`（126/127、缺行、traceback、沒結束、狀態碼）。信心：高。
5. **Primitive Obsession：** `S8/run.py:532` 與 `verdict.py:248` 用 `dict[str, Any]` 傳 `output`、`end`、`requests`、`screen`、`presses`。這個模組其他地方多用 frozen dataclass。信心：高。
6. **流程不易讀：** `S8/run.py:535-555` 對 `run.tui` 指派三次，`'--poll-interval={value}'` 組了兩次。S-5 就是這樣來的。信心：高。
7. **Duplicated Code：** `R68/mutations.py:54-82` 的執行骨架與 T-0049、T-0052 到 T-0056 的 `mutations.py` 相似，已是第七份（只比對了結構）。屬既有慣例。信心：中。

---

#### D. 核對後相符的部分

- `test-plan.md` 的「Measured today」表逐列對過 `intervals.txt`，數字都相符，包括 `wide-text`、變慢的 tick 與 Python 3.10。
- 17 個 mutation 加 3 個 control，與程式和輸出一致。control 的 70 與 19 個測試也對得上。
- `red-green.txt` 的 13、23、18、41、42 與參數數量相符。119 個 harness 測試與票相符。
- 取消時間「at most 0.11 s」與 `cancel_time.txt` 的 0.1036 s 相符。
- `S8/run.py:165` 的「watched for 17」算得出來（3＋2＋6＋6）。
- ADR-0002：新程式只有 `except ValueError`，不碰 base-tier 例外。
- ADR-0015：沒有動到 seam。契約變更已列給 T-0057。
- 第 5 階段 gate：核准日期、問題與回答都有；coverage 表在第 6 階段前完成；`status: review` 正確。
- `CONTEXT.md` 用詞沒有衝突。

#### E. 讀取紀錄

- **讀完：** `manifest.txt`、`all.diff`、`shipped.diff`；`workflow.md`、`review.md`、`runtime.md`、`language.md`、`issue-tracker.md`、`claude-orchestration.md`；ADR 0002、0015、0018；`CONTEXT.md`、`ticket-rules.md`、`smell-baseline.md`；`cantus/cli.py`、`cantus/tui/__init__.py`、兩份 TUI 頁面、`tests/docs/test_tui_page.py`、`S8/run.py`、`S8/verdict.py`、`S8/README.md`；T-0054 的票；Textual 的 `_time.py`、`_win_sleep.py`。`AGENTS.md` 由系統載入。
- **讀部分：** `cantus/tui/app.py`、`cantus/tui/client.py`、`test_client_deadline.py`、`test_no_secret.py`、`test_background.py`、`loopback.py`、Textual 的 `timer.py`。`test_harness.py` 只看 diff 與搜尋結果。
- **沒讀：** 其他 ADR（含 0012、0013、0014）、`spec.en.md`、`traceability.md`、commit 內文。我沒有 shell，所以無法檢查 commit 是否經由 `/tw-emoji-commit` 產生，也無法比對計畫在 `eab4108` 的原樣。
- **輸入完整性：** 這一軸指定的必要輸入都有，沒有缺件。

### T-0068 第 6 階段審查：SPEC 軸

**範圍：** base `1d5e8e4`，HEAD `bab78e5`，沒有未提交的變更。
**限制：** 我只有讀檔工具，沒有執行任何測試、突變或 harness。下面的判斷都是讀碼加上既有紀錄。

**已讀的輸入：**
- 規則與流程：AGENTS.md（隨附）、runtime.md、review.md、ticket-rules.md
- 需求：T-0068 票、test-plan.md、spec／traceability 的 AC-13 與 TR-54（只看搜尋到的行）
- 封包：manifest、shipped.diff、all.diff（第 750 至 860 行直接讀原檔）
- 產品碼：`cantus/cli.py`、`cantus/tui/{__init__,app,client}.py`、兩份 TUI 頁面
- harness：`run.py`、`verdict.py`、`server.py`、README，以及 `test_harness.py` 第 400 行之後
- 測試：`test_cli_tui.py`、`test_client_deadline.py`，以及 `test_no_secret.py`、`test_background.py`、`held.py`、`loopback.py`、`test_install_hints.py` 的相關段落
- Textual 的 `timer.py`、`_time.py`、`_win_sleep.py`
- 0.7.1：已安裝在 scratchpad 的 `v071`（只看 `app.py` 與 client `repr` 的片段）
- T-0054、T-0057 票的相關段落

**封包裡沒有的：** 第 8 階段的執行紀錄。`interval` 情境、0.7.1 對照、Python 3.10，以及 `run_tui(poll_interval=-1)` 腳本，都沒有結果可審。

#### 結論

- **沒有發現高嚴重度問題。** A1、A2、A4、A6、A7 的產品行為與核准的計畫一致。
- 中嚴重度 2 項（F1、F2），都在 harness 或契約列，不在產品碼。其餘為低。
- 沒有未核准的範圍。A6、A7 不屬於間隔，但使用者已連同計畫核准。

以下路徑省略 `<repo>/`。`stage8-probe/` 與 `T-0068/` 都在 `.proj.specs/0005-tui-availability/reports/` 之下。

#### 發現

##### F1（中，信心高）harness 不檢查 `1e300`「沒有自行刷新」，可能誤判 PASS
- **位置：** `stage8-probe/run.py:164`、`stage8-probe/verdict.py:270-273`
- **要求：** test-plan.md:92，`1e300`「no refresh by itself is expected」。
- **證據：** `RUNNING_INTERVALS["1e300"] = 1` 只是下限，判定式是 `requests >= least`。如果計時器對極大值不停觸發，請求數上千也會是 PASS。計畫自己（test-plan.md:37）擔心的正是這種失敗，也就是 Windows 上接近 `1e300` 的值。
- **影響：** 紀錄會印出次數，人眼看得到，但 PASS 不能證明表格的這一格。
- **建議：** 加上上限，例如 `{"0.01": (5, None), "1e300": (1, 1)}`，並在 `test_harness.py` 加一列「太多次刷新」。

##### F2（中，信心高）給 T-0057 的契約列有兩句不正確或有歧義
- **位置：** T-0068 票第 51、53 行
- **要求：** ticket-rules.md 第 2 節（CHANGELOG 與 guide 由這些列產生）；票第 49 行寫明「against 0.7.1」。
- **(a) 第 51 行：**「Refused now although they ran in 0.7.1: numbers above 0 and below 0.01」。
  - 0.7.1 的 `1e-9` 會卡死，`5e-324` 會啟動但從不自行刷新（`T-0068/probes/intervals.txt` 的 0.7.1 段落）。
  - 這也和第 50 行「`1e-9` hung the TUI」矛盾。
  - 0.7.1 有量到能跑的是 `1e-7` 到 `1e-3`。
- **(b) 第 53 行：**「`0` and `float("inf")` … raise; a large number does the same」。
  - 可以讀成「很大的數字也會 raise」，與事實相反。
  - 若照原意（大數字可以停用自動刷新），計畫第 37 行又說接近 `1e300` 的值在 Windows 依計算會不停觸發。`_win_sleep.py:75` 支持這個推論：`int(-1e307)` 截成 64 位元後是 0。
- **影響：** 學生照 guide 替換 `inf` 時可能選錯值，或以為大數字也被拒絕。
- **建議：**
  - (a) 改成「below 0.01，除了已經會卡死或不刷新的極小值；量到能跑的是 1e-7 到 1e-3」。
  - (b) 改成「用一個大的有限數代替，例如 `1e9`」，不要暗示越大越好。

##### F3（低，信心高）契約列漏了 `True`
- **位置：** T-0068 票第 53 行
- **證據：** 該行寫「anything that is not an `int` or `float`」，但 `bool` 是 `int` 的子類別，也會被拒絕（`cantus/tui/__init__.py:32`）。`True` 以前能跑：`T-0068/probes/callers.txt` 記錄「runs, polling every 1s」，test-plan.md:39 也列為代價。
- **建議：** 補上「or is a `bool`」。

##### F4（低至中，信心高）docstring 沒說型別規則，照字面讀不成立
- **位置：** `cantus/tui/__init__.py:53,56`、`cantus/tui/app.py:178`
- **要求：** 計畫決定 2（只收 `int`／`float`，不收 `bool`、字串、`Decimal`）與第 9 列。
- **證據：**
  - `run_tui` 的參數說明是「a finite number, at least 0.01」，`ValueError` 是「anything else」。
  - `Fraction(1, 2)`、`Decimal("0.5")`、`numpy.int64(2)`、`numpy.float32(0.5)` 都是不小於 0.01 的有限數，卻會丟 `ValueError`。
  - 錯誤訊息也只說「has to be a finite number of seconds, at least 0.01」，對 `numpy.int64(2)` 會讓人困惑。`numpy.float64` 是 `float` 的子類別，可以通過。
  - `IntrospectionClient` 的 docstring 寫得正確：「not a finite int or float above 0」（`client.py:285`）。
- **建議：** 兩處 docstring 改成「a finite int or float, at least 0.01」。訊息是核准過的文字，可以不動。

##### F5（低，信心高）harness 沒有判定「nothing drawn」與 usage
- **位置：** `stage8-probe/run.py:548-554`、`stage8-probe/verdict.py:262`
- **要求：** A1「the usage, one line with the reason … nothing drawn」。
- **證據：**
  - `drew` 只在程式沒有結束時印出，沒有傳給 `verdict.interval`。先畫再以狀態 2 結束、而且還沒送出請求的版本會是 PASS。
  - usage 完全不檢查。
- **減輕因素：** 計畫的第 8 階段表格只要求「the line, status 2, no request」，單元測試第 1 列有檢查 usage 與 app 沒有執行。
- **建議：** 檢查輸出含 `usage: cantus tui`。畫面部分可在啟動期間輪詢是否出現 `─ Queue`；否則在紀錄註明「沒有畫」是由「沒有請求」推得。

##### F6（低，信心中高）命令無法啟動時會是 FAIL，不是 NOT VERIFIED
- **位置：** `stage8-probe/run.py:537`、`stage8-probe/verdict.py:259`
- **證據：** `perl -e 'alarm 25; exec @ARGV'` 的 `exec` 失敗時，Perl 會繼續執行到結尾並以狀態 0 結束，不會是 126 或 127。所以 `cantus` 這個 script 缺少或 shebang 壞掉時，得到的是「the line is missing; exit status 0, not 2」。只有找不到 `perl` 時才會走到 126／127。`test_harness.py:504` 用假的 `127` 測，看不出這個差別。
- **影響：** 是錯誤的失敗，不是錯誤的 PASS。
- **建議：** 改成 `exec @ARGV or exit 127`。

##### F7（低，信心高）harness 無法證明「at that interval」
- **位置：** `stage8-probe/run.py:541-545`
- **要求：** A3「refreshes by itself at that interval」。
- **證據：** `0.01` 只要求 5 次請求，也沒有記錄經過的時間。每 0.2 至 0.3 秒刷新一次的版本也可能通過，而且看紀錄算不出頻率。計畫的表格只要求「more than one refresh by itself」，所以沒有違反計畫。
- **建議：** `tell` 的那一行加上觀察秒數或每秒次數。

##### F8（低，信心高）第 5 列指定的測試，單獨看幾乎不限制頻率
- **位置：** `tests/tui/test_background.py:330-337`
- **要求：** 計畫第 5 列與 A3。
- **證據：** 間隔設 0.1 秒，卻只要求 15 秒內至少 3 次請求。實際間隔到約 7 秒都會通過，包含「一律用 2.0」。突變用的 86400 是最容易抓到的一種。
- **減輕因素：** `held.py:137-140` 只在 `set_interval` 收到 `EVERY`（60）時記下 callback。所以把數字寫死成 2.0，會讓其他呼叫 `app.tick()` 的測試失敗。沒被抓到的只剩「把小的值拉高」這類錯誤。
- **建議：** 把時間上限縮到約 2 秒，或直接斷言 `set_interval` 收到的數字等於 `poll_interval`。

##### F9（低，信心中）第 6 列測試看不出「`cantus.tui` 本身 import 了 Textual」
- **位置：** `tests/tui/test_cli_tui.py:124-134`
- **證據：** 測試只把 `sys.modules["textual"]` 設成 `None`。`cantus.tui` 在同一個 process 多半已經載入，不會重新 import。如果日後在 `cantus/tui/__init__.py` 頂端加入 `import textual`，這個測試仍可能通過，但沒裝 extra 的使用者會看到 traceback。`tests/test_install_hints.py:86-91,132-140` 的 `_block` 同樣沒有移除 `cantus.tui`。
- **現況：** 目前的產品碼正確，這是測試的缺口。
- **建議：** 測試中也用 `monkeypatch.delitem` 移除 `cantus.tui*`，或在子行程執行。

##### F10（低，信心高）用空白分隔的負值，印出的那一行不會說明原因
- **位置：** `docs/site/tui.md:28`、`docs/site/zh-tw/tui.md:28`
- **證據：** 頁面說「it prints a line that says so」／「印出一行說明」。但 `--poll-interval -inf`、`-nan`、`-1e5`（空白分隔）得到的是 `expected one argument`（`callers.txt`；test-plan.md:46 已知）。狀態仍是 2，也不會啟動。
- **影響：** 很小。文字是核准過的，可以接受不改。
- **建議：** 若要處理，在 T-0057 的契約列加一句「負的特殊值要用 `=`」。

##### F11（低，信心高）中英頁面列舉的範圍略有不同
- **位置：** 同上兩行
- **證據：** 英文是「a value that is not a finite number」，涵蓋空值。中文列舉「無限大、`nan` 或文字」，沒有空值。A1 有要求空值。
- **建議：** 可以接受。要改的話，中文用「或設成不是有限數字的值（例如 `inf`、`nan`、文字）」。

##### F12（低，信心中）T-0057 不會被提醒處理頁面新增的版本句
- **位置：** T-0068 票第 49 至 54 行；T-0057 票第 48 至 49 行
- **證據：** T-0057 的 Comments 逐一列出發版時要改的「release after 0.7.1」句子。這張票新增了一句「This check comes with the release after 0.7.1」，契約列沒有提到。T-0057 的 `blocked_by` 也沒有 T-0068；challenger O16 已知，並交給另一個 session。
- **建議：** 契約列加一條「發版時把 `--poll-interval` 那一格的版本句換成版號或拿掉」。

##### F13（低，信心高）`_check_interval` 的 docstring 對極小值不完全正確
- **位置：** `cantus/tui/__init__.py:27-28`
- **證據：** 寫「a tiny one the timer never waits」。但 `5e-324` 會讓 `timer.py:163` 的 `int(inf)` 溢位，計時器停止，效果和 0 一樣；0.7.1 量到「0.0 refreshes/s」而且按鍵有效。`1e-5` 到 `1e-3` 也不會卡死。
- **建議：** 改成「can be too short for the timer to wait」之類的說法。

##### F14（低，信心中）A7 的測試沒有用時鐘斷言總時間
- **位置：** `tests/tui/test_client_deadline.py:344-347`
- **證據：** 共用期限的做法正確，四個階段都涵蓋。但若取消時事件迴圈被同步程式碼卡住超過 1 秒，`asyncio.wait` 醒來時 request 可能已經完成，`all_closed(0)` 也會回報已經關閉的連線，兩者都是 `True`。
- **影響：** 只有同步阻塞的情況會漏掉，機率低。
- **建議：** 回傳前再加上 `time.monotonic() <= until + 小容差`。

##### F15（低，信心中）對照組可能干擾同時執行的情境
- **位置：** `stage8-probe/run.py:112,716-717`
- **證據：** `interval` 和 `TOGETHER`、`SPECIAL` 在同一個 8 執行緒的 pool 執行。在 0.7.1 上，每個會卡死的值會佔滿一個 CPU 約 17 秒，`0.01` 也用約 60% 到 76%。`control` 之後才單獨執行，所以看不出這段干擾。
- **影響：** 舊版上別的情境可能出現假的「太慢」。只跑 `control`、`real-server`、`interval` 時風險很小。
- **建議：** README 註明在舊版上 `interval` 要單獨跑，或把它移到單獨執行的那一組。

#### 逐條核對

| 項目 | 結果 | 依據 |
|---|---|---|
| A1 | 符合 | `cli.py:75-84,203-208`；第 1 列測試比對 usage、最後一行全文、狀態、stdout 空白、app 沒有執行 |
| A2 | 符合 | 下限 0.01；`0.00999`、`1e-9`、`5e-324` 有測 |
| A3 | 程式碼符合，實機未驗證 | 第 2 列、`test_background.py`；見 F7、F8 |
| A4 | 符合 | `app.py:179` 在 `super().__init__()` 之前檢查。token 或 URL 壞掉時 `run_tui` 先報那一項，計畫第 57 行已寫明 |
| A5 | 符合 | `--help` 與兩頁都寫 0.01；見 F10、F11 |
| A6 | 符合 | `client.py:141`；兩個新例子加上原有的 `HTTPS://` |
| A7 | 符合 | TR-54 的四個階段共用一個 1 秒期限；見 F14 |
| 頁面對 0.7.1 的說法 | 成立 | `intervals.txt`：0.7.1 的 `-1` 對數字鍵、`q`、Ctrl+C、Ctrl+Q 都沒反應；`-inf` 對數字鍵與 `q` 沒反應 |
| 契約列「0.7.1 did not mask at all」 | 成立 | `v071` 的 `__repr__` 直接印出 `self._base_url` |
| 第 12 列移除 | 有記錄 | 計畫原本就寫「if one more parameter does it」 |

#### 繞過檢查的嘗試

- **argparse 縮寫**（`--poll=-1`）：解析到同一個 action，照樣檢查。
- **預設值 2.0：** 不是字串，不經過 `type`，但建構子會檢查。
- **`nan`、`1e999`、`10**400`：** 都被上下限的連續比較擋下。
- **很大但在範圍內的 int**（如 `10**300`）：接受。讀碼看來在 macOS／Linux 只會等很久。
- **`numpy.float64`：** 可以通過，值正確，行為也正確。
- **覆寫比較運算的 `float` 子類別、直接改 `app._poll_interval`：** 可以繞過，但屬於呼叫者刻意為之，不建議處理。

#### `_masked` 的剩餘情況

- 使用者名稱剛好是 `http` 或 `https` 時會留下來，A6 的文字允許。
- 沒有 `@` 的帳密（忘了寫主機）仍原樣顯示。T-0054 的 stage6.md:403 已經提過，不是這次的範圍。

#### harness 對卡死的版本能不能用

可以。每個卡死的值最多觀察 3 + 2 + 6 + 6 = 17 秒，低於 `alarm` 的 25 秒；`alarm` 在 `exec` 之後仍有效，離開時還會 `kill-server`。0.7.1 的每個值都會得到各自的失敗原因：`abc` 與空值是「the line is missing」，`0` 與 `inf` 會有 1 次請求，`nan` 會有很多次。若 `0.01` 的按鍵完全沒反應，按鍵要等 36 秒，程式會先被 `alarm` 結束；判定仍是 FAIL，只是附帶的原因會變多。

#### 合入前還缺的證據

1. 票的 wheel 與 0.7.1 對照的 `interval` 紀錄，Python 3.13 與 3.10，連同 `control`、`real-server`。
2. 計畫第 94 行的 `run_tui(poll_interval=-1)` 腳本。harness 沒有包含它，要另外執行並留下紀錄。
