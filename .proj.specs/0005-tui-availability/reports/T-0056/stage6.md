# T-0056: stage 6 findings and dispositions

2026-12-23. Two fresh `harness-reviewer` invocations, one per axis, on `bae95fb` against base `60371a8`; each review was then checked by an
independent agent that tried to refute every finding by running code. Stage 7 ran at the same time (`review/security-T-0056.md`). `claude-opus-5-6`
throughout. The user delegated the gates of this epic's tickets on 2026-12-22, so the dispositions are the session's.

**The main result:** the first build did not keep its promise. A table had no limit for its sum, because it had only been measured with text
that is all ASCII. The session's own repeated measurement, F-01 and S-01 of stage 7 found it independently of each other.

## Standards axis

| Id | Finding (as reported; ` …` where it is shortened) | Severity and verdict of the check | Disposition |
|---|---|---|---|
| F-01 | 被截斷的儲存格比沒截斷時更慢，計畫中「1 MiB 不可能讓表格比 0.36 s 更慢」的說法在這個 build 上不成立；約 2000 個剛好超過上限的儲存格，推估一次刷新會停住超過 1 秒。 | high, confirmed | fixed in `014d1f4` and `b3a4000`: 50,000 for the sum of a table, 500 for a value |
| F-02 | 表格裡的數字欄沒有經過 `Bounded`，所以不受 2,000 字上限約束，也不會出現通知；這與計畫、模組 docstring、頁面的說法不符。 | medium, confirmed | fixed in `014d1f4` |
| F-03 | 兩頁都說 `· long text cut` 表示沒有任何項目被省略，但 Tools 的引數名稱是整個省略後用同一個通知，所以這句話不正確。 | medium, confirmed | fixed in `014d1f4` |
| F-04 | 測試計畫沒有經過使用者核准就開始寫測試，而引用的授權範圍是到 v0.7.1 為止，是否涵蓋 epic 0005 並不清楚。需要使用者裁定。 | medium, unclear | the plan says that the user has not read it; the pull request puts the numbers first, and merging is their decision |
| F-05 | 計畫的量測表宣稱數字出自 baseline.txt，但多處對不上，其中包括決定上限的關鍵數字；也有幾格沒有任何量測可以重現。 | medium, confirmed | fixed in `014d1f4` |
| F-06 | 出貨程式碼的註解說超過 PANE_LIMIT 就會讓按鍵停住超過一秒，這與量測不符。 | low, confirmed | fixed in `014d1f4` |
| F-07 | 兩個 docstring 沒有準確描述程式的行為。 | low, confirmed | fixed in `014d1f4` |
| F-08 | Health 的 32 字上限不能保證五行都在畫面內：數量變成五位數時，80×24 的終端機上最後的 auth 值會被擠出去。 | low, confirmed | fixed in `014d1f4`: 24, tested with 100,000 runs |
| F-09 | 測試名稱說「更新失敗」，內容卻沒有任何更新失敗，只是直接呼叫 `mark_malformed()`；`monkeypatch` 參數也沒用到。 | low, confirmed | fixed in `014d1f4` |
| F-10 | 速度測試以 1 秒的絕對門檻判定，在較慢的 Linux runner 搭配 Python 3.10 時可能不穩定；「不受 coverage 影響」也取決於 pytest-cov 的版本。 | low, refuted | dropped (refuted): six times faster than the limit on Python 3.10 |
| F-11 | 參數中的 `"steps": None` 是死資料：放進去之後馬上被拿掉，讀者會以為測了 `steps` 為 null 的情況。 | low, confirmed | fixed in `014d1f4` |
| F-12 | 三處斷言過鬆或過繞，可能在錯誤的理由下通過。 | low, confirmed | fixed in `014d1f4` |
| F-13 | 測試名稱與門檻和計畫第 20 列不一致，而且同一個寬鬆門檻套用到四個文字 pane。 | low, confirmed | fixed in `014d1f4` |
| F-14 | 這個測試只檢查數字出現在頁面某處，沒有檢查數字和它的適用對象配對。 | low, confirmed | fixed in `014d1f4` |
| F-15 | 對高中生來說，上限的說明有幾處不清楚：80 字是每個值各自的上限，不是整行；字數是以顯示後的代碼計算；標題欄用 `1` 當例子，沒有說數字會變。 | low, confirmed | fixed in `014d1f4` |
| F-16 | 量測腳本的說明與程式不符，而且記憶體數字只在 macOS 正確。 | low, confirmed | fixed in `014d1f4` |
| F-17 | run.py 的執行時間改成約三分鐘，README 仍寫兩分半，兩處說法不一致。 | low, confirmed | fixed in `014d1f4` |
| F-18 | 計畫說這個既有測試的名稱「says what it now shows」，但名稱與註解仍保證不截斷，與新行為相反。 | low, confirmed | fixed in `014d1f4` |
| F-19 | （判斷題）Feature Envy／Duplicated Code：兩個呼叫端各自從外部改寫 `Bounded` 的狀態，並重複同一段「放不下就加 `, …`」的邏輯。 | low, confirmed | fixed in `014d1f4` |
| F-20 | （判斷題）Duplicated Code：七個類別各有一行只差類別名稱的相同 CSS。 | low, confirmed | fixed in `014d1f4` |
| F-21 | （判斷題）Duplicated Code：Sessions 的列上限在兩個地方各切一次，兩者必須一致，游標才會對到正確的 run。 | low, confirmed | fixed in `014d1f4` |
| F-22 | （判斷題）Middle Man：四個公開 helper 都只剩一行轉呼叫，並丟掉「是否截斷」的資訊。 | low, refuted | dropped (refuted): the public signatures stay |
| F-23 | 測試讀取 Textual 的私有屬性，與規格的測試決定不一致。 | low, confirmed | accepted: one helper, `screen()`; Textual has no public way to read the drawn text with its borders |
| F-24 | 流程格式有兩處與 workflow.md 不同：計畫表少了 Seam 與 Scope 欄；審查已經開始，票的狀態仍是 `processing`。 | low, confirmed | the seams are named above the table; the status was not set to `review` while the reviews ran |
| F-25 | 大數字通知只在 Sessions 驗證，沒有涵蓋 TR-77 要求的其他 pane。 | low, confirmed | fixed in `014d1f4` |

Named by the checker as missed, both fixed with F-01: the table is as slow without any cut when each value holds one Chinese character, and
`wide-text` had avoided the slow path, so stage 8 would have passed by mistake.

## Spec axis

| Id | Finding (as reported; ` …` where it is shortened) | Severity and verdict of the check | Disposition |
|---|---|---|---|
| S-01 | Sessions 的 `events` 欄與 Queue 的 `depth` 欄沒有套用 2,000 字元上限，被畫出的長數字也不會讓標題出現 `· long text cut`。這違反測試計畫的「2,000 for one value：a table cell」、第 16 列「every column of the tables」與第 20 列「2,001 in a cell」。 | medium, confirmed | fixed in `014d1f4` |
| S-02 | 選定 100,000 的理由與入庫的證據不符。計畫說 200,000 會超過 1 s（1.06 s），但它引用的 baseline.txt 是 0.97 s，沒有超過。 | medium, confirmed | fixed in `014d1f4` |
| S-03 | 頁面說 `· long text cut` 代表「沒有東西被省略」，但 Tools 的引數名稱是整個名稱被省略，標題顯示的正是這個提示。 | low, confirmed | fixed in `014d1f4` |
| S-04 | 同一個 pane 既有隱藏項目又有被截短的值時，標題只顯示 `N hidden`。頁面沒說明這個優先順序，`…` 的意思也只寫在 `long text cut` 那一列。 | low, confirmed | fixed in `014d1f4` on the pages; the order of the notices is the plan's |
| S-05 | 引數儲存格最多可達 2,004 個字元，超過計畫第 20 列的「2,001 in a cell」。 | low, confirmed | fixed in `014d1f4` |
| S-06 | 第 20 列的測試把計畫的上限從 100,200 放寬成 100,300，沒有說明；而 100,200 本身在最壞情況也不成立。 | low, confirmed | fixed in `014d1f4` |
| S-07 | 在 80×24 上，若 runs 那一行因數字較大而換行，再加上長的 depth 與 auth_mode，Health 需要 6 行，但只有 5 行，最後的 auth 值會被擠出畫面。第 19 列要求「push nothing out of view」。 | low, confirmed | fixed in `014d1f4` |
| S-08 | 第 5 列與 TR-45 要求的「an update that raises」沒有真的測到：測試沒有讓任何更新拋出例外，只是直接呼叫 `mark_malformed()`。 | low, confirmed | fixed in `014d1f4` |
| S-09 | 第 18 列要求 helper 與標題給出相同的 N，但 100,000 字元上限只在 Inspector／format_replay 測過，Dataflow 沒有對應的測試。 | low, confirmed | fixed in `014d1f4` |
| S-10 | 計畫說這個測試的名稱會說明它現在顯示什麼，第 22 列也要求「full, untruncated」的說法全部消失，但測試名稱與註解仍寫 untruncated，diff 也沒有改這個檔案。 | low, confirmed | fixed in `014d1f4` |
| S-11 | `wide-text` 只要求出現 ` hidden`，沒有檢查確切的 N；TR-63 的其他 hidden 情境都寫出數字。 | low, confirmed | fixed in `014d1f4` |
| S-12 | `wide-cell` 與 `wide` 的檢查文字只來自 Health，不能證明 Sessions 的長儲存格或 Tools 的列真的有畫出來。票的 Stage 8 要求每個情境都有「a text that shows that its data was drawn」。 | low, confirmed | fixed in `014d1f4` |
| S-13 | 說明寫「100,000 Chinese characters that are all distinct」，實際只有 20,000 個不同的字，每個重複 5 次。 | low, confirmed | fixed in `014d1f4` |
| S-14 | measure.py 的說明描述了程式裡不存在的行為。 | low, confirmed | fixed in `014d1f4` |
| S-15 | harness 的 README 沒有跟著更新：執行時間與 run.py 不同，跳脫後變長的情境仍寫成待加的範例。 | low, confirmed | fixed in `014d1f4` |
| S-16 | 還原標題的測試中，`"steps": None` 這個條件沒有生效，等於沒測到 Inspector 的 steps 不是清單的情況。 | low, confirmed | fixed in `014d1f4` |
| S-17 | [contract list] 公開 helper `format_step` 的 index、kind、type、summary 現在各自在 2,000 個顯示字元處截短並加上 `…`。規格的 12 項沒有列出這個 helper。 | low, confirmed | recorded in the ticket's contract list |
| S-18 | [contract list] `format_replay` 與 `format_dataflow` 的變更比規格第 9 項多：除了最多 1001 行與 edge 值 80 字元，還有總長 100,000 字元，以及步驟欄位、節點 label 與 kind 的 2,000 字元上限。 | low, confirmed | recorded in the ticket's contract list |
| S-19 | [contract list] 公開 helper `format_inspector_header` 把 source 與 status 各截短為 80 個字元並加 `…`。 | low, confirmed | recorded in the ticket's contract list |
| S-20 | [contract list，R2-8] 每個 pane 現在自己管理 `border_title`：每次更新都從類別屬性 `BORDER_TITLE` 重設。外部或子類別設定的 `border_title` 會在下一次更新時被蓋掉；自訂標題要改用 `BORDER_TITLE`。 | low, confirmed | recorded in the ticket's contract list |
| S-21 | [contract list] 七個 pane 類別都用 `DEFAULT_CSS` 帶有邊框。規格第 10 項只列 Tools、Dataflow、Inspector，沒有列 Permissions；放進其他 app 的 Sessions、Queue、Health 也是新增邊框。 | low, confirmed | recorded in the ticket's contract list |
| S-22 | [contract list] `CantusTUI.CSS` 不再含 `#sessions`、`#queue`、`#health` 的邊框規則，邊框改來自 pane 的預設 CSS。 | low, confirmed | recorded in the ticket's contract list |
| S-23 | [contract list] 畫面文字的變更超出規格第 9、10 項：新的標題提示 `· long text cut`；Permissions 也會有 `· N hidden`；儲存格 2,000 字元；引數名稱以整個名稱截止並接 `, …`；`gated_routes` 100,000 字元；Permissions 的 `auth_mode` 80 字元；Health 的版本、auth、depth 32 字元。 | low, confirmed | recorded in the ticket's contract list |
| S-24 | [contract list] 舊名稱 `SkillsPane` 與 `update_skills` 仍可用，但一併得到新行為：預設邊框、1000 列上限，以及每次更新都重設為 `Tools…` 的標題。 | low, confirmed | recorded in the ticket's contract list |

Named by the checker as missed: a refusal's reason of 120 characters pushes Health's last lines out of view on 80×24, as in 0.7.1. Accepted, in the
plan's "Not covered".

## Delta review of `014d1f4`

One fresh `harness-reviewer` (`claude-opus-5-6`), reading only: no high finding, three medium.

| Id | Finding (shortened) | Severity | Disposition (all in `b3a4000`) |
|---|---|---|---|
| D-01 | the rule "four marks on a letter" misses other characters without a width: spacing marks, extended old Hangul, fillers, skin tones | medium | the rule is gone; with 500 a value it was not needed, measured |
| D-02 | the plan does not say that AC-11, TR-44 and TR-46 are read differently now | medium | fixed: the table of departures |
| D-03 | the changed numbers had not passed the challenger's gate again, and `gated_routes` was not measured | medium | fixed: second challenge, and two shapes in `measure.py` |
| D-04 | "four numbers" in the plan are five | low | fixed |
| D-05 | the English sentence on marks is not exact; "the number" has nothing to refer to | low | gone; reworded |
| D-06 | the test of sideways scrolling could not fail for the time | low | gone with the rule |
| D-07 | "steps that are no list" was still not tested | low | fixed: a test of its own |
| D-08 | `wide-text` does not fill every pane | low | fixed: it does, with values that all differ |
| D-09 | `as_count` has no caller; a line too long | low | fixed |
| D-10 | the name of a mutation says something else | low | fixed |

A second agent attacked `014d1f4` by running it. It was stopped when `b3a4000` replaced that commit, without a report; its raw output showed 0.7 s for one
standstill at most, and up to 1.85 s in all for one refresh with every pane full, the cursor on another row and answers after 20 ms. That
supported the lower limit. The mutation run of `014d1f4` had one survivor, `auth_mode` in Permissions cut at 500; its limit is 500 now, with an exact assertion.

## Review of and attack on `b3a4000`

One fresh `harness-reviewer`, reading, and one agent that attacked the code by running it, both `claude-opus-5-6`. **No defect in `cantus/`.**

| Id | Finding (shortened) | Severity | Disposition (all in `bda3e0e` unless noted) |
|---|---|---|---|
| F-01 | the "worst known" left out the cursor on another row | medium | fixed: two shapes in `measure.py`. A third was written after the attack, but it was not the attack's own shape, and gave 0.64; that one came with `163b48e` (`measure/slowest.txt`) |
| F-02 | stage 8 looks mostly at a lighter tab | medium | fixed: `wide-permissions` |
| F-03 | the page says that `/introspection` has everything; the steps are elsewhere, and a browser sends no token | medium | fixed, corrected again after G-01 |
| F-04 | four departures are missing from the plan | medium | fixed |
| F-05 | printing a hostile answer with `curl` skips the TUI's protection | low | fixed: the command saves to a file |
| F-06, F-08, F-09 | values of the test data repeat; one shape does not scroll; a wrong docstring | low | fixed |
| F-07 | 100,000 was measured with 1.8 MiB only | low | fixed: every body is below 1 MiB, and 100,000 still needs up to 1.56 s |
| F-10 | the final numbers have not been before a third challenge | low | said at the top of the plan |
| A-1 | attack: one refresh stands still for up to 0.92 s in all, over 1 s on a busy machine | low | recorded in the plan; the three requests for the trace are T-0049's and T-0055's |
| A-2 | attack: an edge whose source is no node leaves no trace | low | as in 0.7.1; in "Not covered" |

The attack tried 15 commands: shapes of text, six terminals and keys, 157 rounds of random answers with checks of limits, titles, rows and
selection, and 24 refreshes for memory. No limit was passed, nothing was hidden without a notice, and memory stayed level.

## Review of `bda3e0e`

One fresh `harness-reviewer` (`claude-opus-5-6`) on the pages, the plan, one test and the measuring script; `cantus/` did not change.

| Id | Finding (shortened) | Severity | Disposition (in the commit of this record) |
|---|---|---|---|
| G-01 | the page's header is wrong for a server with `api-key` | P1 | fixed: both headers, and the table of the modes |
| G-02 | the plan says the final numbers were checked, and no record shows it | P1 | the section above |
| G-03 | TR-52's lists and the Inspector's header are not in the table of departures | P2 | fixed |
| G-04 to G-07 | the columns of the measured table differ in their data; figures; "two" are three | P2 | fixed |
| G-08, G-09 | the address has to be one's own; "This" has nothing to refer to | P2 | fixed |
| G-10 | the command is not for PowerShell | P2 | dropped: as in the other commands of the page |

The fix of G-01, G-08 and G-09 is one paragraph on each page. The parent checked it against `cantus/serve/security.py` and the table on the same page;
no further review was made.

## After the user's approval

The third challenge judged the final limits (its objections and answers are at the end of the plan). For it, the slowest shape went into `measure.py` and stage 8. The
first run of `many-cells` failed on both builds, with keys not handled: the stub server needed over 5 s to make its answer, and keys wait for a
request on this branch (T-0049). With the stub repaired the scenario passes. These changes are in the harness, the measuring script and the records only;
the parent checked them by running them, and no further review was made.

## The outside check of pull request 102

2026-12-23. The coordinating session had `0a99ec1` checked by two agents of its own (`claude-opus-5-6`), who ran the suite, the scenarios and 35 mutations of their own. No defect in `cantus/`, no P0;
three P1 and nine P2, all in tests and records. Their reports are local, in `.scratch/t0056-verify/` of the worktree `nifty-jones-d24def`.

| Id | Finding (shortened) | Severity | Disposition |
|---|---|---|---|
| F1 | "with room" is not true, and the figures of the attack are in no file | P1 | "with room" and the raw output in `163b48e`; repeated runs with their load: `stage8/repeated.txt` |
| F2 | TR-36 and AC-09 are not among the departures | P1 | added, with a test, and a note in T-0055 |
| F3 | the branch says that the user has not read the plan, the pull request that they approved | P1 | the approval in `163b48e`; then with its scope; since then the user approved the rest too, see the plan |
| F4 | `8793f26` changed both pages without a fresh review | P2 | reviewed together with this change, see below |
| F5 | the version that Health cuts is at `/health` | P2 | fixed on both pages |
| F6 | measurements and mutations do not name their build | P2 | `measure.py` prints the place, a digest of the code and the load; `mutations.txt` names its commit |
| F7 | one run of `wide-cell` | P2 | the outside check ran it nine times: 0.09 to 0.27 s, all passed; the baseline over 1 s in four of four. Here, on a quiet machine: 0.09 to 0.14 s in five runs, the baseline 0.81 to 1.09 s in three (`stage8/repeated.txt`) |
| F8 | more rows that promise the run's header | P2 | added |
| F9 | the coverage report was written after stage 6 | P2 | true, and not to be undone; `workflow.md` wants it before |
| F10 | gaps in the contract list | P2 | added |
| F11 | old figures in the security review | P2 | corrected |
| F12 | the page does not say that the server decides what is left out | P2 | added |
| gaps in the tests | the selected run and the text limit; marks and zero-width characters; a number before a cut; a cut in the header | - | six tests, six mutations |

## Review of the changes for that check

One fresh `harness-reviewer` (`claude-opus-5-6`) read the page section of `8793f26` and `353f797`: no P0, two P1, nine P2; nothing against pages or tests that would stop them.

| Id | Finding (shortened) | Severity | Disposition |
|---|---|---|---|
| D5-01 | the approval is still written too wide | P1 | fixed: what was named to the user, and that every other row was not |
| D5-02 | the plan refers to mutations that `mutations.txt` does not hold yet | P1 | fixed: the run of all 42 |
| D5-03, D5-04 | AC-09's header; "every place" is too much | P2 | fixed |
| D5-05 | the new test lets the selected row grow too, and the table names only the others | P2 | fixed |
| D5-06 to D5-08 | the address; opening the file; the token among the arguments of `curl` | P2 | fixed on both pages |
| D5-09 | the delegation's reach is in doubt | P2 | said in the plan; the user is asked |
| D5-10, D5-11 | wording of the note in T-0055 and of row 24 | P2 | fixed |

These fixes are wording, and one line of a test. The parent checked them; no further review was made.

## The freeze path of the outside check

It came later the same day, on `0a99ec1` (same `cantus/tui` as now). Titles, kept rows and memory: 288 checks, none bad. Its main result, run again here and confirmed:

| Finding | Disposition |
|---|---|
| after `r` a digit takes over 1 s, 20 of 25 | confirmed, `measure/refresh-key.txt`. Not repaired here: the plan no longer claims it, and T-0049 has it as a criterion |
| the plan names one cause of three | all three are named |
| the longest standstill is 0.30 to 0.45 s, not 0.25 s, with 1000 rows | right; the plan gives 0.30 to 0.43 for the slowest shape |
| "the first number that holds with room" | gone before; now also "on an idle M1", which was still too much |
| `wide-text` never presses `r`, and keeps the cursor on the first row | right; a scenario for it is in T-0049, where it can pass |
| four behaviours without a test; the number of failures on `60371a8`; 50,586 characters in a pane | the first two were done with the findings above; the table of limits now names the 600 |

## The second round of the outside check

2026-12-23, on `2c0a32e`: two agents of the coordinating session, each checked by another. No P0, nothing wrong in `cantus/`. Their reports are local, in `.scratch/pr102-verify2/` of the worktree `nifty-jones-d24def`.

| Finding (shortened) | Severity | Disposition |
|---|---|---|
| the 1 s for an automatic refresh has no size, no definition of "quiet", and no terminal measurement at 80x24 | P1 | `measure/keys.py`, which defines it and prints the machine's state; the plan gives what it measured |
| T-0049's criterion was in a comment only, without a rule for passing | P1 | in its acceptance criteria, with the rule |
| the pull request and the ticket do not name the 600 characters more | P1 | named |
| figures of the pull request that are in no file | P1 | `measure/capacity.py` and its output; 4.64 for 4.86 |
| seven mutations that no test notices | P2 | tests, and six mutations |
| a timing test by the wall clock; stale figures | P2 | processor time; corrected |

## Review of the changes for that round

One fresh `harness-reviewer` (`claude-opus-5-6`), reading `d7d8443` only: no P0, four P1, eleven P2.

| Id | Finding (shortened) | Severity | Disposition |
|---|---|---|---|
| F1 | the test without a trace took another branch, so its mutation would live | P1 | fixed |
| F2 | an `r` that does nothing would count as passed | P1 | fixed: the script looks for the refresh |
| F3 | a run could be repeated until it passes | P1 | fixed: the rule in T-0049 counts the repeats and keeps every output |
| F4 | the coverage report is older than the tests | P1 | corrected, and run again |
| F5 to F13 | the script: endless waits, left processes, a time that is a little short, no build in the output, one key only, conditions not checked, wording | P2 | fixed |
| F14, F15 | two sentences | P2 | fixed |

## `main` with 0.7.1 and T-0052 merged in

2026-12-24, merge `7b1af9e`. Conflicts: two rows of the TUI pages, imports of a test, the Comments of T-0053. 3596 passed, 3 skipped; 15 scenarios of stage 8 pass on its wheel. One fresh `harness-reviewer` (`claude-opus-5-6`), reading only: no
P0, one P1, four P2; the code behaves rightly together.

| Finding (shortened) | Severity | Disposition |
|---|---|---|
| the page does not say that the limits come after 0.7.1 | P1 | fixed on both pages; T-0057 has the note |
| a refusal's reason is cut at 120 without a mark; a large answer can be the cause of `timed out` | P2 | said on both pages |
| `_text.py` speaks of the size limit, which T-0053 brings | P2 | left: true with T-0053, the next to merge |
| two combinations with `timed out` have no test | P2 | left: read as right by the reviewer; T-0053 tests all 49 pairs |
