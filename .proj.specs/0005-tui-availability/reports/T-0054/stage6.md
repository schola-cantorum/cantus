# T-0054, stage 6: code review

Base `945850b`, reviewed at `9b6a8bd`. Two fresh `harness-reviewer` runs (`claude-opus-5-6`), one axis each, reading only. No high finding on either axis. The fixes are in `ff9fe08`; S-1, S-15 and F18 are in the commit after it. "Test" names the new or changed one.

## Dispositions: Standards

| Id | Finding | Disposition |
|---|---|---|
| S-1 | `_Failed` passes ADR-0002's guard, not its policy | the user approved the reviewers' form on 2026-12-26 (question and answer in the plan, departure 3): `_run_to_the_end` returns the status, `run_tui` raises `SystemExit` with it, the CLI returns it, and nothing is caught |
| S-2 | the doubled replacement: reason incomplete and not written down | fixed: written down in `_without_values`. The guard stays with the callers: the settled design asks for callers that are safe whatever the replacement does |
| S-3 | "0.7.1 prints a report in all these cases" is untrue | fixed on both pages |
| S-4 | "`NO_PROXY` alone does not help" is untrue for a bad `NO_PROXY` | fixed: only when the proxy itself cannot be used; the settings of the system are named |
| S-5 | no coverage report before stage 6, status `todo` | right; the same as in T-0055. Both are in the ticket now, too late |
| S-6 | records and tests of other tickets on this branch | stays: the brief of the coordinating session asks for all three (T-0055's merge note, the note in OQ-027, the two tests); named in the pull request |
| S-7 | one word for certificate and credential on the zh-tw page | fixed: 「TLS 憑證」 |
| S-8 | "not the original message" is said of every crash | fixed: only for errors of the connection |
| S-9 | old httpx ignores a wrong path | fixed: said on both pages |
| S-10, S-11, S-12 | docstrings, a needless condition, a type with members that is no group, an unreadable line | fixed. Test: `test_what_only_looks_like_a_group_keeps_its_type` |
| S-13 | the mode is asked in several places | dropped: each is one line, and "bearer" is an exception in two different rules |
| S-14 | a reason is recognised by its text | dropped: a closed set of fixed texts is what makes it safe to print; settled design |
| S-15 | the status is said in three ways | fixed with S-1: `main()` returns the value of the internal function |
| S-16 | a comment that is not quite true | fixed |
| S-17 | tests that know private names | dropped: row 3b asks that each step is broken by itself |
| S-18 | the drag test can pass without testing | fixed: from Textual 8.2.8 on it has to select. 8.0.0, 8.1.0, 8.2.0 and 8.2.4 select nothing |
| S-19 | fixed waits | fixed: the programs go on as soon as the app has crashed. 60 processes, four at a time, take about 30 s |
| S-20, S-21 | repeated texts, names, a page test run twice, no `importorskip`, skipped cases | fixed, but for the texts: each file states what it expects by itself |
| S-22 | docstring and a weak assertion of the harness | fixed |
| S-23 | special cases for `socks-crash` | fixed. `bad-token` stays: TR-85 names it |
| S-24 | a mutation's needless call; the contract list is not in the ticket | fixed |

## Dispositions: Spec

| Id | Finding | Disposition |
|---|---|---|
| F1 | as S-3 | fixed |
| F2 | TR-56's places are not all run in the app | fixed: connecting, sending, body and JSON in all modes; closing, the proxy step and the head with `api-key` |
| F3 | no control is an assertion | fixed. Tests: `test_every_form_of_a_secret_is_found`, `test_without_the_replacement_the_frames_show_the_secrets`, `test_without_the_replacement_an_exception_shows_what_it_carries` |
| F4 | `NO_PROXY=*` does help | fixed: the pages say "naming your server in `NO_PROXY`" |
| F5 | step (d) is not tested as row 1 asks | fixed: `proxy` is a step of its own, all modes, both kinds of exception |
| F6 | row 8: no connection, modes, types | fixed. Test: `test_nothing_is_sent_while_the_client_is_made` |
| F7 | row 9: `no_proxy`, modes, a user name alone with SOCKS | fixed |
| F8 | rows 3, 3b, 3c at a request; `Ctrl+C` at `errno` and members | fixed |
| F9 | mutations of rows 6c and 11b | fixed: both added |
| F10 | a wrong flag of `cantus tui` | fixed. Test: `test_a_wrong_argument_ends_with_status_2` |
| F11 | a login without `@` is not masked | not changed, recorded below: `http://student:secret` is a host and a port. `cantus tui` prints only its line |
| F12 | an address without `http://` gets no line | fixed: said on both pages |
| F13 | as S-8; a report can show what the server sent | fixed: said on both pages |
| F14 | an `OSError` that has nothing to do with the two variables | not changed, recorded below |
| F15 | `user:` in base64; docstring | fixed |
| F16 | the contract list lacks the new lines | fixed |
| F17 | as S-19 | fixed |
| F18 | as S-1; the departure is not recorded | as S-1; recorded in the plan |
| F19 | building the request is relied on to decode the host | not changed: a mutation showed that reading the host again does nothing in httpx 0.27.0 and 0.29.0, and `xn--a` has a test that would turn red |

**Added to "Not covered" of the plan:** F11 and F14.

## First review of the fixes, `9b6a8bd..6b09ef3`

One fresh `harness-reviewer`, both axes. No high finding, no new error in the product. It is the third report below. Fixed in the commit after `6b09ef3`, with the fix of stage 7's S1.

| Id | Finding | Disposition |
|---|---|---|
| D-1 | the ticket has neither coverage report nor contract list, against what S-5 and S-24 say here | right; both are written with the last measurements, before the pull request |
| D-2 | TR-56's control is not asserted in the app, at "sending" | fixed. Test: `test_without_the_replacement_the_same_crash_prints_the_secrets` |
| D-3 | the case "a key" passes without the key | fixed, and it had not tested the key at all: Textual calls `on_mount` of the subclass and of its base, so it crashed there. A mutation that was not caught showed it |
| D-4 | `import textual` before `importorskip` | fixed, in `test_crash.py` too |
| D-5 | a loosened assertion with a doubtful reason | fixed: the strict one holds at both places, on 3.13 and 3.10 |
| D-6 | no mutation for `ConnectTimeout` | fixed, with a result of that kind in the test |
| D-7 | `CONNECT` is not run in the app | fixed |
| D-8, D-9 | docstrings | fixed |
| D-10 | a password of digits without `@host` is not masked and the TUI starts | right: "Not covered" corrected; as S3 of stage 7 |
| D-11 | a comment in `tests/test_internal_paths_silent.py:388` names `run_tui` | not changed: the approval covers one test. The comment is out of date by one name |
| D-12 | the version check of the drag test | fixed for pre-releases; 8.2.5 to 8.2.7 were not run |
| D-13 | a sentence of the zh-tw page | fixed |
| D-14 | no `noqa` | dropped: the locked ruff does not ask for it |
| D-15 | two statements without evidence | the real 0.7.1 was run against a loopback server: with a line break and with a space at the end of the token it shows `down (server unreachable)`, with the same token alone `up`. The time of a full harness run is measured in stage 8 |

**A test that depends on the order.** `tests/cli/test_auth_mode_mapping.py::test_bearer_kebab_maps_to_bearer_enum` fails when `tests/serve` runs before `tests/cli`. The same on `945850b`: 1 failed and 1389 passed in that order, 1390 passed in the usual one. Not of this ticket.

## The reports, as returned

Only headings are demoted and paths shortened.

### T-0054 stage 6 審查：STANDARDS 軸

範圍：base `945850b` → HEAD `9b6a8bd`，依 manifest。我只有讀檔工具，沒有跑測試、mutation 或 git；凡是「實測」都引自票裡的紀錄。
共 24 項：high 0、medium 6、low 18。標「判斷」的是 smell，其餘是有明文的規則或不實敘述。

#### 先回答四個指定問題

1. **ADR-0002**：guard 的字面有過，政策的字面沒有，意圖大致符合。見 S-1。
2. **`client.py` 兩處重複**：理由只對一半（只有「helper 自己丟例外」時才成立），而且沒有寫下來。見 S-2。
3. **兩個 TUI 頁**：中英內容一致，沒有中國大陸用語；但有兩句兩邊都不實（S-3、S-4），另有一處用詞歧義（S-7）。
4. **HTTP header 的形式**：公開內容沒有新增說法。頁面只有使用者核准的那句 `holds a character that cannot be sent in an HTTP header`。最接近的是常見原因「token 結尾有看不見的換行或空白」，這是該訊息的直接推論，我不列為 finding。較細的規則（`bearer` 開頭可以有空白）只在私有的 `_try_token` docstring 與測試裡。

#### Medium

**S-1 `_Failed` 繞過 ADR-0002 的 guard，沒有滿足政策** — `cantus/tui/__init__.py:21`、`cantus/cli.py:499`
- 規則：ADR-0002 第 7–10 行，禁止吞掉 base-tier signal，「permits exactly two forms: cleanup then re-raise, and a narrow absorb of the cancellation of a child task」。
- hunk：`class _Failed(SystemExit)`；`except _Failed: … return 1`。
- 證據：
  - `_Failed` 就是 `SystemExit`，handler 接住後沒有再拋出，不屬於那兩種形式。
  - guard（`tests/serve/channels/test_exception_policy.py:224-244`）只比對名稱的最後一段，所以看不見子類別。同檔第 220–223 行正是在防「改個寫法就能避開」。
  - 對意圖有利的事實：只接自己剛丟出的訊號，別處的 `SystemExit` 照樣通過，結束狀態也保留。
- 影響：留下一個沒有紀錄的前例，任何 base-tier catch 都可以靠私有子類別通過 guard。`_Failed` 的 docstring 沒提 ADR；`test-plan.md:51` 仍寫「turns that `SystemExit` into the value」，沒有記下後來的改法。
- 不必有 handler 的做法：私有函式回傳 `int` 狀態，`run_tui` 在非 0 時丟 `SystemExit`，CLI 直接用回傳值。這樣 traceability 2.4 與 K2-2 都成立，也不必跨模組 import `_Failed`。否則應修訂 ADR，並讓 guard 認得子類別。
- 信心：事實 high，等級 medium。

**S-2 例外替換的重複：理由不完整，也沒寫下來（Duplicated Code，判斷）** — `cantus/tui/client.py:320-325` 與 `:389-393`
- hunk（兩處同形）：`clean = None` / `with suppress(Exception): clean = _without_values(…)` / `del failed` / `raise RuntimeError(_NOT_DESCRIBED) if clean is None else clean`。
- 證據：
  - helper 若是「回傳」新例外，它的 frame 不會進入後來 `raise` 的 traceback。只有 helper 自己丟例外時才會。
  - 必須留在呼叫端的只有 `del failed` 與 `raise`。`suppress` 與 `clean = None` 可以收進 `_without_values`，讓它失敗時回傳 `None`；`RuntimeError` 仍在 `del` 之後由呼叫端建立，雙重失敗的性質不變。
  - 收進去之後，`test_no_secret.py:235` 把 `_without_values` 整個換掉的案例會失去對象，要跟著改。
  - `_without_values` 的 docstring（188–190 行）只列出呼叫端的義務，沒說有兩份、必須同步，也沒說為何不抽出。
- 影響：下一個人可能只改一份，或「順手」抽成會洩漏的 helper。
- 信心：high（推理，未執行）。

**S-3 頁面說 0.7.1「這些情況都會」印出錯誤報告，不實** — `docs/site/tui.md:43`、`docs/site/zh-tw/tui.md:43`
- hunk：「Version 0.7.1 prints a report in all these cases」／「0.7.1 遇到這些情況都會印出錯誤報告」。
- 證據：表格第一個原因就是 token 結尾的換行或空白，但 `test-plan.md:76` 寫舊版「a space or a line break at the end ends nothing there」，第 99 行「the old code does not crash」，第 207 行「used to say `unreachable`」。
- 影響：0.7.1 使用者遇到最常見的 token 錯誤時看到的是 `unreachable`，頁面卻說會看到報告。
- 信心：medium-high（紀錄量的是 base，不是 0.7.1 的 wheel）。

**S-4 「只設 `NO_PROXY` 在這裡沒有用」對同一格的另一個原因不成立** — 兩頁第 38 行
- hunk：「Setting `NO_PROXY` alone does not help here」。
- 證據：同一格的原因包含「`NO_PROXY` 裡有 `fe80::/10` 或 `[::1]`」。這時重設 `NO_PROXY` 就是正確解法，第 140 行也是這樣教的。
- 影響：學生可能放棄正確的修法。另外，訊息提到「the proxy settings of the system」，這一格卻沒有說系統設定要怎麼處理。
- 信心：high。

**S-5 缺 stage 5 coverage report，票的狀態也沒更新** — `.proj.tickets/0005-tui-availability/T-0054-no-token-in-a-crash.md:5` 與 Comments
- 規則：`workflow.md` stage 5「coverage report table produced before stage 6」；stage 9「Set `status: review` on the branch when stages 6–8 begin」。
- 證據：`status: todo`；Comments 與 `reports/T-0054/` 都沒有這張表。T-0055 的票第 74 行記著同樣的遺漏（該票 S-1），這次重犯。
- 信心：high。

**S-6 這個 branch 帶了別張票的紀錄與工作** — `.proj.specs/OPEN-QUESTIONS.md:1286-1294`、`T-0055-inspector-says-loading.md:90`、`tests/tui/test_inspector.py`
- 規則：`workflow.md`「One branch, one ticket」：「A record that belongs to something else (an open question, another ticket's note) goes on its own lightweight ticket.」
- 證據：OQ-027 加了 10 行、T-0055 的合入紀錄（`fa0bb12`），還有兩個 T-0055 的測試（計畫 row 20、21，計畫第 202 行自己承認）。
- 影響：違反明文規則。計畫只寫了 row 20、21 是協調 session 的要求；兩筆紀錄沒有寫例外理由。
- 信心：high；是否可接受由使用者決定。

#### Low

**S-7 「憑證」在同一頁有兩個意思** — `docs/site/zh-tw/tui.md:32,39` 對 `:75,137`
第 137 行「token 就是憑證」指 credential；新的一節「token、URL、proxy 設定或憑證不能用時」指 certificate。建議寫「TLS 憑證」。信心 high。

**S-8 「不含函式庫原本的訊息」說得太滿** — 兩頁第 41 行
只有離開 `client.py` 的例外會被清掉。Textual 或 app 自己的程式當掉時，`app.py` 沒有替換例外，原本的訊息會印出來。信心 medium-high。

**S-9 憑證路徑錯誤不一定有這一行** — 兩頁第 39 行
`test-plan.md:49` 記載 httpx 0.27.0 會忽略不存在的路徑，而 extra 允許 `httpx>=0.27`。信心 high，影響很小。

**S-10 `client.py` 的 docstring 有遺漏或不準** — `cantus/tui/client.py:13-16, 162, 273-282`
- 模組說新例外「says why … or only the type and the places」。實際上還有 `errno`，以及型別不同的 `RuntimeError("a failure that could not be described")`。
- class 的 Raises 沒列這個 `RuntimeError`。「The second can also come from…」靠數順序，很容易失準。
- `_described` 沒提 `errno`。

信心 high。

**S-11 `_of_type` 的兩個小問題** — `cantus/tui/client.py:146-151`
- `base is BaseException or not issubclass(base, Exception)` 的前半多餘，因為 `issubclass(BaseException, Exception)` 本來就是 False。
- docstring 說「不顯示 text 就換基底型別」，但 `if members:` 分支直接 return，沒有做這項檢查。非 group、卻有 `exceptions` tuple 的類別會得到 `args=(text, members)`。

信心 high；實際發生的機率低。

**S-12 難讀的一行（判斷）** — `cantus/tui/client.py:191`
`_of_type(type(exc), *((reason, []) if reason else _described(exc, _DEPTH)))`，把條件式展開成引數。信心 medium。

**S-13 對 `auth_mode` 重複分支（Repeated Switches，判斷）** — `cantus/tui/client.py:194-221`
`_TOKENS`、`_token`、`_try_token`、`_auth_headers` 各自判斷模式，`"bearer"` 的特例出現兩次。信心 medium。

**S-14 用訊息文字辨認錯誤（Primitive Obsession，判斷）** — `cantus/tui/__init__.py:53-56`
`if reason in _REASONS`，再用 `flag = "--" if reason == _NO_URL else ""` 拼出 `--url`。依賴 sibling 模組的兩個私有常數，而且 `_NO_URL` 必須剛好以 `url` 開頭。信心 medium。

**S-15 結束狀態有三種說法** — `cantus/tui/__init__.py:42,62`、`cantus/cli.py:500`
docstring 說一定是 1，程式丟 `app.return_code`，CLI 又固定回傳 1。目前三者結果相同。信心 high。

**S-16 註解不完全對** — `cantus/tui/__init__.py:58`
「The app makes the client again, and Textual prints the traceback.」第二次成功時 app 會正常執行，`test_crash.py` 的 `once` 就在測這件事。信心 high。

**S-17 測試綁在實作上** — `tests/tui/test_no_secret.py:20-22, 68, 235-255, 373`
- 用私有函式名參數化（`_without_values`、`_of_type`、`_described`、`walk_tb`），還替換模組裡的 `RuntimeError` 與 `os`。
- 依賴 httpx 與 httpcore 的私有名稱（`_init_transport`、`httpcore._async`）。
- 約 212 行與 238–243 行的測試內有條件分支。

重構或相依套件升級時，行為沒變也可能紅。部分有正當理由，因為要逐步弄壞每一步。信心 high。

**S-18 放寬後的斷言可能空過** — `tests/tui/test_inspector.py:1100-1103`
`assert selected is None or …`。在 Textual 8.2.8 上如果什麼都沒選到，測試也會過，那時就沒有測到 guard。計畫 row 21 核准「接受兩者」；依 Textual 版本分開斷言會更強。信心 medium-high。

**S-19 固定等待時間，測試偏慢且可能不穩** — `tests/tui/test_crash.py:91, 142-145, 197-201`
- 共 50 個子行程（11＋12＋24＋3），靠 `pause(0.3)`、`pause(1)`、`pause(2)` 等待。
- 刷新還在進行時按 `r` 沒有作用。`BAD_TOKEN` 的 `later` 在按 `r` 後只等 1 秒，等不到 2 秒一次的自動刷新，所以慢的 CI 上可能得到 `0`。
- `test_no_secret.py:637` 起的 proxy 測試是 6×5×3＝90 組全排列。
- 我沒找到執行時間的紀錄。

信心：慢為 medium，不穩為 low-medium。

**S-20 測試裡的重複（Duplicated Code，判斷）**
- `test_crash.py:219` 的 `REASONS` 與 `test_no_secret.py:540,624` 等處各寫一份相同訊息。
- `test_crash.py:70` 重寫變數名，沒用已 import 的 `VARIABLES`。
- `test_tui_page.py:159` 的 `token` 與 `bearer token` 兩組，替換後是同一行，等於測兩次。

信心 high。

**S-21 其他測試細節**
- `test_no_secret.py` 經由 `CantusTUI` 需要 textual，卻沒有 `importorskip("textual")`；同資料夾的 `test_inspector`、`test_bounds`、`test_background` 等都有。沒裝 extra 時會變成 collection error。
- `test_no_secret.py:84` 永遠 skip 兩組，應直接從參數排除。
- 約 531 行，在 httpx 0.27 上只建立 client 就 return，沒有明確斷言。

信心 medium-high。

**S-22 `verdict.failure` 的 docstring 不實** — `.proj.specs/0005-tui-availability/reports/stage8-probe/verdict.py:219` 附近
說「has to say that … and nothing else」，程式只檢查 `in said` 與沒有 `Traceback`，多印別的內容也會 PASS。`test_harness.py` 約 433 行的 `in (A, B)` 接受兩種結果，斷言偏弱。信心 high。

**S-23 stage 8 harness 的結構（Shotgun Surgery，判斷）** — `.proj.specs/0005-tui-availability/reports/stage8-probe/run.py:159, 381-382` 與 `main()`
`socks-crash` 不在 `FAILURES`，所以在 `measure`、`known`、`wanted`、pool 四處寫特例；用一個「只在點名時執行」的欄位即可。另外：
- `token-wide` 與既有的 `bad-token` 在 `bearer` 下測同一件事。
- 檔頭寫「once in each auth mode」，但 token 的兩個情境只跑兩種模式。
- README 的「about three minutes」在加了 13 個情境後沒看到重新量測的紀錄。

信心 medium-high。

**S-24 紀錄的小問題**
- `.proj.specs/0005-tui-availability/reports/T-0054/mutations.py:42` 有一個沒有作用的 `.replace("suppress(Exception)", "suppress(Exception)")`。
- `ticket-rules.md` 第 2 節要求 contract list 放在票的 Comments；目前只在 `test-plan.md:204-213`，T-0057 照規則找會漏掉。

信心 high。

#### 讀了什麼、沒讀什麼

**讀過**
- packet 四個檔案。
- `docs/agents/` 的 workflow、review、runtime、language；CONTEXT.md；ADR-0002、0003、0018；ticket-rules.md；smell-baseline。AGENTS.md 由系統載入。
- `cantus/tui/` 的 client.py、app.py、`__init__.py`；`cantus/cli.py` 第 440 行以後。
- 兩個 TUI 頁全文。
- `test_exception_policy.py`、`held.py`、`tests/tui/conftest.py`、`test_cli_tui.py`、`test_tui_extra.py`。
- T-0054 的票、`test-plan.md`、`red-green.txt`；OQ-027；`run.py` 第 165–584 行。

**沒讀**
- `challenger.md`（只看到搜尋結果的一行）、兩份計畫草稿、`probes/`。
- `server.py`、stage8-probe README 全文、`loopback.py`、其餘既有的 TUI 測試、`widgets.py`、`_framing.py`。
- spec 與 traceability 全文（只看搜尋結果）、commit message 的內文。
- 其他 ADR。

`review.md` 對 S-1、S-6 這類取捨的規定是由使用者裁決。

### T-0054 stage 6 審查：SPEC 軸

結論：機制（例外替換、四個步驟、一行說明、狀態 1）符合定案的計畫。
- **祕密外洩：** 在計畫承諾的範圍內，`cantus tui` 指令沒有找到會把 token、使用者名稱或密碼印到終端機的路徑。只有直接用 `CantusTUI` 時有一個窄例（F11）。
- **印錯說明行：** 只有罕見情況（F14）。
- **主要問題：** 兩頁文件有不符事實的句子（F1、F4），以及測試沒有做到 TR-56 與計畫寫明的條件（F2、F3、F5）。

全程只讀，沒有執行任何測試；下面的「符合」是讀測試與程式碼得出的，不是我跑過。

#### 逐列判定

縮寫：NS = `tests/tui/test_no_secret.py`，CR = `tests/tui/test_crash.py`。
「對照」：測試檔裡沒有任何一列把對照寫成斷言，見 F3，表中不再重複。

| 列 | 判定 | 證據與缺口 |
|---|---|---|
| 1 | 部分 | NS `test_nothing_that_fails_while_the_client_is_built_shows_a_secret`、`test_a_step_gives_its_reason_only_for_what_means_that`。別步驟的型別都齊；步驟 (d) 條件不齊（F5） |
| 2 | 符合 | NS `test_nothing_that_fails_during_a_request_shows_a_secret`：8 個點、3 條路徑、2 種例外、3 個模式 |
| 3 | 符合 | NS `test_nothing_hangs_on_the_new_exception`、`test_a_caller_that_handles_an_exception_finds_only_its_own`（後者只測建構，F8） |
| 3b | 部分 | NS `test_a_replacement_that_fails_shows_nothing`、`…_fails_twice…`、`test_a_reason_that_cannot_be_put_into_words…`。「有 reason」只測建構（F8） |
| 3c | 大致符合 | NS `test_an_interrupted_replacement_is_not_chained…`：4 個步驟、兩處；沒有 `errno` 與群組成員（F8） |
| 3d | 符合 | NS `TYPES` 的 args raises、text without a hash、number of a type of its own |
| 4 | 符合 | NS `test_the_type_stays_or_becomes_its_nearest_base`、`test_an_error_of_tls_reads_as_its_text`、`test_an_id_that_is_far_too_long…` |
| 4b | 符合 | 同上，own arguments、UnicodeEncodeError、str raises |
| 4c | 符合 | NS 三個 group 測試與 `test_a_port_that_no_proxy_can_have_is_named_by_its_type` |
| 5 | 部分 | CR `test_a_crash_prints_its_traceback_without_a_secret`、`test_the_app_ends_with_the_reason…`。缺點位與模式（F2）。eager tasks 成立：Textual `app.py:2282` 在 `run` 路徑上 |
| 6 | 符合 | NS `test_the_client_shows_its_url_without_the_login`，邊界齊 |
| 6b | 符合 | NS `test_a_refused_timeout…`、`test_a_url_that_is_no_text_is_not_shown` |
| 6c | 大致符合 | CR `test_a_crash_of_the_app_does_not_show_the_login_of_the_url`，三處齊；「按鍵動作」缺 mutation（F9） |
| 7 | 符合 | NS `test_a_token_that_cannot_be_sent_is_refused`、`test_a_space_before_the_token…` |
| 7b、7c、7d | 符合 | NS `test_every_printable_character…`、`test_only_the_token_of_the_mode_counts`、`test_the_app_does_not_look_at_the_token…`、`test_a_token_that_can_no_longer_be_sent…` |
| 8 | 部分 | NS `test_a_url_that_cannot_be_used`、`test_a_login_that_makes_the_url_unusable`、`test_a_url_that_can_be_used`（F6） |
| 9 | 部分 | NS `test_a_proxy_that_cannot_be_used`、`test_an_exception_from_the_proxy…`（F7） |
| 9b、9c | 符合 | NS `test_the_url_is_blamed_before_the_proxy`、`test_no_result_shows_a_secret` |
| 10 | 符合 | NS `test_certificates_that_cannot_be_loaded`，四種都有，先問 httpx |
| 11 | 符合 | NS `test_a_url_without_a_scheme…`；`client.py:436-439` |
| 11b | 大致符合 | NS `test_no_result_shows_a_secret`；mutation 不全（F9） |
| 12 | 符合 | CR `test_a_setting_that_cannot_be_used_is_one_line`：stderr 完全相等，stdout 沒有 "the app began"。四句文字與票的 Comment 一致 |
| 13、13b、14 | 符合 | CR `test_a_crash_ends_with_a_failing_status`、`test_leaving_ends_with_status_0` |
| 15 | 部分 | CR 同上；缺 extra 與 `--help` 在 `tests/tui/test_cli_tui.py`；`tui` 的錯誤旗標沒有測試（F10） |
| 16 | 未判定 | T-0049 的測試沒有改動；packet 沒有「連同 mutation 重跑」的紀錄 |
| 17 | 符合 | `tests/docs/test_tui_page.py::test_the_page_quotes_why_the_tui_does_not_start`，兩頁、五行 |
| 18 | 部分 | 兩頁要求的內容都在，但有不實句（F1、F4、F12、F13） |
| 19 | 符合 | `client.py:9-16, 273-281`、`tui/__init__.py:41-45`；`main()` 的 docstring 原本就對 |
| 20、21 | 符合 | `test_inspector.py` `test_up_between_two_rows_with_one_id_is_a_selection`；拖曳測試接受兩種結果 |
| 22 | 大致符合 | `run.py` `FAILURES`、`verdict.failure` 與測試；計數形式少一種（F15） |
| 23 | 尚待 | 計畫列的情境都已在 harness |

#### 發現

**F1（中，信心高）兩頁說 0.7.1「遇到這些情況都會印出錯誤報告」，不是事實**
- 要求：列 18；票「兩頁敘述要為真」。
- 位置：`docs/site/tui.md:43`；`docs/site/zh-tw/tui.md:49`。
- 證據：同節表格第一列的頭兩個原因是 token 結尾的換行或空白。`reports/T-0054/probes/badtoken.txt:13-14, 16-17, 19-20, 22-23` 對舊碼的實測是 `return code 0 | Traceback False`。`test-plan.md:99, 207` 也寫舊碼不會當掉，而是顯示 `unreachable`。
- 影響：0.7.1 的學生看到 `unreachable` 時，會照這頁排除 token 的問題。

**F2（中，信心高）TR-56 要求的當掉點，在 app 子行程裡沒有測全**
- 要求：`traceability.md:200`（TR-56：app in a subprocess，`bearer` 與 `api-key`，connecting／sending the headers／reading the body／decoding the JSON）；`spec.en.md:131-134`（AC-14）；計畫列 5「one place of each kind of row 1 and 2 … all modes」。
- 位置：`tests/tui/test_crash.py:103-104`。
- 證據：`CRASHES` 只有 `sending` 與 port 99999 跑三個模式；token、certificates、http、the head、the JSON 只跑 `api-key`；connecting、the body、`CONNECT`、closing 都沒有。
- 影響：那些點只在 S1 證明過，AC-14 點名的「app 的整個輸出」對連線與讀內容沒有證據，解碼缺 `bearer`。S1 的 helper 比較嚴格，所以實際外洩的機率低。

**F3（中，信心高）測試裡沒有任何對照斷言，`leaks.py` 也沒有自己的測試**
- 要求：`test-plan.md:112`「a control is an assertion of its own」；票的 V2-14；AC-14「the run counts only if … the control of TR-56 does print the token」。
- 位置：`tests/tui/leaks.py:54-94`；NS、CR 全檔。
- 證據：所有 `found(...)` 斷言都是 `== set()`。沒有一處證明 `found` 或 `shown` 真的找得到祕密。對照只在 `red-green.txt`（一次性紀錄）與要手動執行的 `mutations.py`。
- 影響：Rich 的輸出格式改變或 `found` 壞掉時，兩個檔案的「沒有祕密」斷言仍會全綠，CI 不會發現。

**F4（低到中，信心高，只讀未跑）「只設 `NO_PROXY` 沒有用」對 `NO_PROXY=*` 不成立**
- 要求：列 18（計畫本身也這樣寫）。
- 位置：`docs/site/tui.md:38`；`docs/site/zh-tw/tui.md:44`。
- 證據：httpx `_utils.py:51-56` 遇到 `*` 時直接 `return {}`，`_client.py:244-247` 就不會建立任何 `Proxy`，所以壞掉的 proxy 變數不會被解析，TUI 會啟動。
- 影響：「只要有一個 proxy 變數不能用，TUI 也無法啟動」是過度的全稱句，還漏掉一個可行的解法。

**F5（中低，信心高）列 1 的步驟 (d) 條件不齊**
- 要求：列 1「`MemoryError` and a carrying exception, in each of the steps (a) to (d); all modes; secrets in URL and proxy」。
- 位置：NS:67-71, 588-619。
- 證據：
  - `break_http` 會先在步驟 (c) 失敗，因為 (c) 也呼叫 `_http`，所以三模式的矩陣從未走到 (d)。
  - (d) 只在 `test_a_step_gives…` 測到：只有 `api-key`；沒有 `.set(monkeypatch)`，環境裡沒有 token；沒有設定 proxy；只有 carrying 例外。
- 影響：proxy 的登入資訊真正進入 frame 的那一步，未預期例外沒有依計畫的條件測過。列 9 測的是有 reason 的情況。程式碼路徑和 (c) 相同，風險低。

**F6（低，信心高）列 8 有三個條件沒有斷言**
- 位置：NS:564-577。
- 證據：
  - 「No connection to a loopback server」沒有測試。
  - 密碼含原始 `/` 或 surrogate 時只測 `none`，計畫要 all modes。
  - 同一個測試不檢查型別，計畫要求 `httpx.InvalidURL` 或某種 `ValueError`。

**F7（低，信心高）列 9 不齊**
- 位置：NS:628-656。
- 證據：
  - `NO_PROXY` 兩個值只測 `none`，沒有小寫 `no_proxy`。
  - 「只有使用者名稱」只配 port `abc`，沒有配 `socks4`／`socks5`。計畫的對照表指出，`socks` 正是舊碼印出使用者名稱的情況。

**F8（低，信心高）列 3、3b、3c 的請求端缺口**
- 位置：NS:137-143, 263, 502-507。
- 證據：
  - 替換失敗且有 reason（token 後來變壞）只測建構；3b 要求兩處都測。
  - 呼叫者自己在 `except` 裡的情況只測建構。
  - 3c 沒有在讀 `errno` 與處理成員時中斷。

**F9（低，信心高）計畫點名的 mutation 有缺**
- 位置：`reports/T-0054/mutations.py:65-66, 85`。
- 證據：
  - 6c 要求三處各一個 mutation，「按鍵動作的 frame 保留 URL」沒有。
  - 11b 要求「the URL put into each text」，只改了 `HTTPError` 那句，沒有 `TIMED_OUT` 與 `ConnectTimeout`。
- 另外，執行結果目前沒有檔案；應該隨 coverage report 補上。

**F10（低，信心高）`cantus tui` 的錯誤旗標沒有測試**
- 要求：列 15「`--help` and a wrong flag still raise `SystemExit` (G)」。
- 證據：`test_cli_tui.py` 只有 `--help`；對應的 mutation 借用 `tests/cli/test_serve_args.py`，那是 `serve`。

**F11（低，行為信心高，是否算違反不確定）沒有 `@` 的登入資訊不會遮蔽**
- 要求：票 R2-6「masked wherever the client shows its URL」。
- 位置：`client.py:133-138, 505-510`。
- 證據：`http://student:secret`（忘了 `@host`）或 `…:pw%40host` 在 `repr` 裡原樣出現。直接用 `CantusTUI(url=…)` 時，建構失敗的 traceback 會畫 `self = IntrospectionClient(url='http://student:secret', …)`。
- 影響：`cantus tui` 走 `run_tui`，只印一行，不受影響。若不處理，建議寫進「Where the promise ends」。

**F12（低，信心高）頁面暗示所有不能用的 URL 都會有一行說明**
- 位置：`tui.md:32`；`zh-tw/tui.md:32`。
- 證據：`localhost:8765`、`htp://…` 不能用，但 TUI 會啟動並顯示 `down (server unreachable)`（`test-plan.md:222`）。兩頁都沒有說少了 `http://` 會怎樣。

**F13（低，信心高）「報告不含函式庫原本的訊息」只對經過 client 的例外成立**
- 位置：`tui.md:41`；`zh-tw/tui.md:47`。
- 證據：app 自己或 Textual 的例外沒有經過 `_without_values`，原文與變數都照印。這時 `snap` 變數也會畫出 server 送回的內容（CR:311 正是檢查 `snap = FetchResult(`）；頁面沒有說報告裡也可能有 server 回傳的 token。

**F14（低，信心中）步驟 (b) 的 `OSError` 不一定是憑證設定的問題**
- 位置：`client.py:310`。
- 證據：檔案描述元用完（`EMFILE`），或 `certifi` 的檔案不見，兩個變數都沒設時，仍會印「check SSL_CERT_FILE and SSL_CERT_DIR」。這是計畫的設計，與已記錄的 `SSLKEYLOGFILE` 同類，但「Not covered」只寫了後者。
- 其他印錯行的情況沒有找到。

**F15（低，信心高）stage 8 harness 的兩處落差**
- 位置：`stage8-probe/verdict.py:201-211, 219, 230-232`。
- 證據：
  - 計畫的「Searched for as」包含 base64 的 `user:`，`times` 只找 `user:password`。
  - `failure` 的 docstring 說除了那一行「and nothing else」，程式只檢查那一行在不在、有沒有 `Traceback`，多出來的輸出不會被抓到。

**F16（低到中，信心中）契約清單少了使用者看得到的文字**
- 要求：`ticket-rules.md:40`「every changed public behaviour」；同檔 43 行把新文字算作 contract surface。
- 位置：`test-plan.md:204-213`。
- 證據：清單寫了 `SystemExit(1)`，沒有寫 `run_tui`／`cantus tui` 會在 stderr 印出四種固定說明、而且 TUI 不會啟動。T-0057 只從清單寫 CHANGELOG，會漏掉。

**F17（低，信心高）子行程測試靠固定的等待時間**
- 要求：`spec.en.md:251`「Pilot tests hold answers with events, not sleeps」。
- 位置：CR:91-95, 141-144, 197-201。
- 影響：CI 很慢時，`pause(2)` 結束前若還沒當掉，`exit()` 會讓狀態變成 0，測試會偶發失敗。不會造成誤判通過。

#### 指定要判斷的兩點

**J1：`_Failed(SystemExit)` 與 `except _Failed`**（`cantus/tui/__init__.py:41-42, 69, 74`；`cantus/cli.py:499`）
- 行為符合：`run_tui` 仍丟出 `SystemExit`（TR-83、2.4），`main()` 回傳 1（K2-2），狀態是 1。它也比計畫的設計 8 窄，不會吞掉別人的 `SystemExit`。
- **F18（中低，信心中）仍有兩個問題：**
  - ADR-0002 的規則是不得吞掉 base-tier 訊號，只允許兩種形式，這裡兩種都不是。守門測試只比對名稱（`test_exception_policy.py:224-244`），所以是換名字才沒被掃到，並不是規則允許。不牴觸的寫法是：內部函式回傳狀態碼，`run_tui` 才轉成 `SystemExit`，CLI 直接用回傳值。
  - 這項偏離只在 commit message 裡，計畫的「Readings and departures」與票都沒有記。
- 附帶：設計 8 說把 `SystemExit` 的值轉成回傳值，程式固定回傳 1。目前 `CantusTUI` 只會有 0 或 1，沒有實際差別。

**J2：步驟 (c) 只靠建立 request 來檢查 host**（`client.py:330-335`）
- 目前正確：httpx `_models.py:455` 的 `Request._prepare` 會讀 `self.url.host`，因此解碼 `xn--`。
- **F19（低，信心高）** 這是 httpx 的私有副作用，而 `pyproject.toml` 允許 `httpx>=0.27,<1`；計畫寫的是「reads its host and port」。httpx 改掉時會漏檢，但 `xn--a` 的測試會變紅。明確讀一次 `url.host` 就能去掉這個依賴。

#### 沒人要求的行為
沒有找到有意義的多餘行為。`_NOT_DESCRIBED`、深度與成員上限都在計畫裡。

#### 讀了什麼、沒讀什麼
- **完整讀過：** `manifest.txt`、三份 diff、`test-plan.md`、票與全部 Comments、`ticket-rules.md`、`client.py`、`tui/app.py`、`test_no_secret.py`、`test_crash.py`、`leaks.py`、`red-green.txt`、`badtoken.txt`、`natural-crash.txt`、`docs/site/tui.md`、ADR-0002、`review.md`、`runtime.md`。
- **讀了部分：** `spec.en.md` 120-269、`traceability.md` 15-104 與相關的 TR 列、`cli.py` 470-516、`run.py`、`verdict.py`、zh-tw 頁（diff 與搜尋）、CHANGELOG 與 OPEN-QUESTIONS（搜尋）、本機 `.venv` 的 httpx（`_config`、`_utils`、`_urlparse` 及 `_urls`、`_client`、`_models` 的相關段落）與 Textual `app.py` 的相關段落。
- **沒讀：** `challenger.md`、計畫的前兩稿、`prototype.diff`、`matrix*.txt`、`edge*.txt`、`receivers.*`（只看到搜尋出的幾行）、httpx 0.27.0 的原始碼、anyio 與 httpcore 的原始碼。所以 Python 3.10／httpx 0.27.0 的行為只依計畫的紀錄。

### T-0054：stage 6 之後修正的 delta review（Spec 軸＋Standards 軸）

範圍：`fixes-after-stage-6.diff`（`9b6a8bd` → `6b09ef3`，依 manifest）。我只有讀檔工具，沒有執行測試、mutation、ruff 或 git；以下都是讀程式碼與紀錄得出的。

#### 結論

- **high 0 項、medium 2 項、low 13 項。**
- **產品程式碼（`client.py`、`tui/__init__.py`、`cli.py`）沒有找到新的錯誤。**
  - 祕密：沒有找到新的外洩路徑。
  - 型別：`_of_type` 的新檢查 `str(group).startswith(text)` 對真正的 group 不變；對只是有 `exceptions` 的類別，會改走單一引數的做法，型別保留。我也推過 `OSError`、`SSLError`、`ImportError` 與自訂 `__new__`，結果都對。
  - 結束狀態：說明行回傳 1；當掉回傳 `app.return_code`；`q` 回傳 0；`run_tui` 只在非 0 時丟 `SystemExit`。
  - `KeyboardInterrupt`：處理與之前相同，仍然沒有人接。
  - ADR-0002：不再有任何 handler 接 base-tier 訊號，字面與意圖都符合。
- **`tests/test_install_hints.py` 沒有超出使用者的核准**：只換了被替換的函式，替身回傳 0，兩個斷言不變。
- **兩頁內容一致，沒有找到不實的句子**，用語只有一處要改（D-13）。
- 主要問題是有幾項標為「fixed」的處置實際上不成立，或只做了一部分。

#### Medium

**D-1（S-5、S-24 的處置不實）票裡沒有 coverage report，也沒有契約清單**
- 位置：`.proj.specs/0005-tui-availability/reports/T-0054/stage6.md:13, 29`；`.proj.tickets/0005-tui-availability/T-0054-no-token-in-a-crash.md:62-131`
- 證據：
  - S-5 寫「Both are in the ticket now, too late」。票的 frontmatter 確實是 `status: review`，但 Comments 全文到 2026-12-26 為止沒有 coverage report。
  - S-24 的 finding 包含「the contract list is not in the ticket」，處置寫「fixed」。契約清單仍只在 `test-plan.md:207-217`，票裡連指向它的連結都沒有。
  - manifest 寫明沒有待提交或未追蹤的檔案，所以不是還沒 commit。
- 違反：`ticket-rules.md:40-42`（契約清單放在票的 Comments，T-0057 據此寫 CHANGELOG）；hard rule 2（coverage report table）。
- 影響：T-0057 照規則去票裡找，會漏掉整份清單；stage 6 紀錄寫了沒有發生的事。
- 信心：high

**D-2（F3 只修了一半）TR-56 點名的對照仍然不是斷言**
- 位置：`tests/tui/test_crash.py:113-140`；`stage6.md:37`
- 證據：
  - `traceability.md:200` 的 TR-56 是「app in a subprocess」，並要求「Control: the same crash with the exception let through unchanged at "sending" prints the token」。`spec.en.md:132-134`（AC-14）寫「the run counts only if … the control of TR-56 does print the token」。
  - 新增的三個對照都在 `test_no_secret.py`，用的是 S1 的 helper（`shown`，不截長度）。沒有一個在 app 子行程裡跑，也沒有一個在 "sending" 這個點。
  - 子行程的對照只存在於手動執行的 `mutations.py:33`。
- 影響：Textual 的輸出形式改變、不再畫出會洩漏的變數時，S2 的「沒有祕密」仍會全綠。`"self = IntrospectionClient(url=" in ended.err` 只證明 `client.py` 的 frame 有畫變數，不證明換掉替換後找得到 token。
- 信心：缺口 high，等級 medium 偏低

#### Low

**D-3（新引入）"a key" 這個案例，不按鍵也會通過**
- 位置：`tests/tui/test_crash.py:300-303, 308-311`
- 證據：原本用 `action_toggle_pause`，只有 `p` 會走到。現在改在 `_start_refresh`，條件是 `_refreshing is not None`；但 `app.py:221-224` 的 `_tick` 每 2 秒也會呼叫它，而 `crashed()` 會等到 30 秒。所以 `r` 完全沒作用時，2 秒後仍會當掉，斷言照樣成立。
- 影響：row 6c 的「in a key's action」沒有被斷言。`mutations.py:62`（`action_refresh` 留著 URL）只在 `r` 於 2 秒內處理時才抓得到，機器很慢時可能漏掉。
- 建議：比照同一測試的 `snap = FetchResult(`，加上 `"action_refresh" in ended.err`。
- 信心：high

**D-4（新引入）`import textual` 放在 `importorskip` 前面**
- 位置：`tests/tui/test_inspector.py:12, 14`
- 證據：第 12 行先 `import textual`，第 14 行才 `pytest.importorskip("textual")`。沒裝 extra 時第 12 行就丟 `ModuleNotFoundError`，變成 collection error，第 14 行失去作用。這正是 S-21 要修的問題，卻在另一個檔案重新出現。改用 `textual = pytest.importorskip("textual")` 即可。
- 附帶：`tests/tui/test_crash.py:21` 經由 `leaks.py:19` import `rich`，也沒有 `importorskip`，同樣可能是 collection error（既有問題）。
- 影響：CI 有裝 tui extra，不會紅；只影響沒裝 extra 的人。
- 信心：high

**D-5 放寬後的斷言比原來弱，理由也可疑**
- 位置：`tests/tui/test_no_secret.py:197`
- 證據：建構端原本斷言 `linked(raised) == [raised, own]`，現在兩端都接受 `[raised]`。訊息寫「a task of asyncio has no caller」；但 `challenger.md:78` 記著「協程和 eager task 也一樣」會帶上呼叫端的例外，而且 `asyncio.run` 是在同一個 thread 的 `except` 裡執行。
- 影響：核心意圖（不鏈到被替換的例外）仍有測到。建構端失去原本的精確度。
- 建議：兩端各寫各的期望值。
- 信心：變弱 high；理由不實 medium（未執行）

**D-6（F9 只補了一部分）11b 還缺 `ConnectTimeout` 的 mutation**
- 位置：`mutations.py:82-84`；`stage6.md:43`；`cantus/tui/client.py:461`
- 證據：F9 點名「沒有 `TIMED_OUT` 與 `ConnectTimeout`」，處置寫「both added」，但只加了 `TIMED_OUT`（第 83 行）。`test_no_result_shows_a_secret` 也沒有任何結果是 `ConnectTimeout`。
- 影響：計畫 11b 要求的「the URL put into each text」沒有做到。
- 信心：high

**D-7（F2）`CONNECT` 仍沒有在 app 裡跑，紀錄也沒說**
- 位置：`tests/tui/test_crash.py:114-115`；`stage6.md:36`
- 證據：F2 點名缺 `CONNECT`。處置列了其他各點並寫「fixed」，沒有提它。TR-56 本身不要求 `CONNECT`，但計畫 row 5 寫「one place of each kind of row 1 and 2」。
- 影響：S1 已測過（`https through a proxy`），風險低。應補上，或寫明不補的理由。
- 信心：high

**D-8（S-2）`_without_values` 的 docstring 給的理由不完整**
- 位置：`cantus/tui/client.py:195-198`
- 證據：
  - 寫「The guard is not in here … were anything raised in one, its frame would show `exc`」。但 guard 若收進 `_without_values` 並在失敗時回傳 `None`，一般例外不會從那裡丟出。而且現在被 `KeyboardInterrupt` 打斷時，`_without_values` 自己的 frame 已經有 `exc`。所以這個理由只解釋得了「不要把 `raise` 也抽進去」。
  - 真正的理由在 `stage6.md:10` 與設計 2：呼叫端必須在替換整個失敗時也安全（row 3b）。docstring 沒寫。
  - 「the four lines」：兩處實際上都是五個敘述行（`clean` 宣告、`with`、賦值、`del`、`raise`）。
- 影響：下一個人會認為理由不成立而改掉它。
- 信心：medium-high

**D-9（S-10 只補了一部分）class 的 `Raises` 仍沒有 `RuntimeError`**
- 位置：`cantus/tui/client.py:283-291`
- 證據：S-10 點名「class 的 Raises 沒列這個 `RuntimeError`」。只有模組 docstring（第 16-17 行）補了。
- 影響：只讀 class 文件的呼叫者不知道會有這個型別。
- 信心：high

**D-10（F11 不改的理由有例外）「`cantus tui` prints only its line」對純數字密碼不成立**
- 位置：`stage6.md:45, 55`；`test-plan.md:227`
- 證據：`http://student:secret` 會因 port 不是數字而印出說明行。但 `http://student:1234`（漏了 `@host`，密碼是 0 到 65535 的數字）是合法的主機與 port，client 建得起來，TUI 會啟動。之後若在請求時當掉（例如 proxy 的 port 是 99999），traceback 會畫 `self = IntrospectionClient(url='http://student:1234', …)`，使用者名稱與密碼都在上面。
- 影響：需要兩個錯誤同時發生，機率很低，也不是這次修正造成的；但「Not covered」的敘述應改正。
- 信心：行為 high（讀 httpx `_urlparse.py` 與 `_masked`，未執行）

**D-11 `test_internal_paths_silent.py` 的註解因這次修正而過時**
- 位置：`tests/test_internal_paths_silent.py:388`
- 證據：註解寫「`_cmd_tui -> run_tui -> CantusTUI(...)`」。現在 `_cmd_tui` 呼叫的是 `_run_to_the_end`，不經過 `run_tui`。測試本身仍然正確（替換的是 `CantusTUI.run`，`None or 0` 得到 0）。
- 影響：只有註解不實。使用者的核准只涵蓋 `test_install_hints.py`，要改這行請先說明。
- 信心：high

**D-12 拖曳測試的版本判斷有兩個弱點**
- 位置：`tests/tui/test_inspector.py:1102`
- 證據：
  - `int()` 遇到預發行版（例如 `8.3.0b1` 的 `0b1`）會丟 `ValueError`，測試變成錯誤而不是失敗。
  - 8.2.5 到 8.2.7 沒有紀錄；在那些版本上斷言會靜靜略過。註解只提 8.2.4。
- 影響：目前鎖定 8.2.8，不受影響。S-18 本身算修好。
- 信心：high

**D-13 zh-tw 的一句用語不通順**
- 位置：`docs/site/zh-tw/tui.md:41`
- 證據：「任何當掉的報告都可能出現 server 送來的內容」讀起來像是「報告當掉了」。
- 建議：「不論是哪一種當掉，報告裡都可能有 server 送來的內容，分享之前請先看過。」
- 影響：只有可讀性；意思與英文頁一致，沒有中國大陸用語。
- 信心：medium

**D-14（不確定）`test_no_secret.py` 的 import 沒有 `# noqa: E402`**
- 位置：`tests/tui/test_no_secret.py:22-33`
- 證據：`pyproject.toml:380` 選了 `E4`。同資料夾的檔案在 `importorskip` 之後都寫 `# noqa: E402`，這個檔案沒有。我記得較新的 ruff 不把 `pytest.importorskip` 算進 E402，鎖定的 0.17.8 應該不會報；但 `pyproject.toml:233` 允許 `ruff>=0.5`。
- 影響：至少寫法不一致；用較舊的 ruff 可能會紅。
- 信心：low，請以實際的 `ruff check .` 為準

**D-15（不確定）兩個沒有看到證據的敘述**
- 0.7.1 那句：`tui.md:43` 與 `zh-tw/tui.md:43` 說 0.7.1 遇到 token 結尾的換行或空白會顯示 `down (server unreachable)`。`probes/badtoken.txt:13-24` 量的是 base `945850b`，只證明狀態 0、沒有 traceback；沒有記下畫面文字，也不是 0.7.1 的 wheel。推論上合理。信心：缺證據 high，句子為真 medium-high。
- 「about three minutes」：`stage8-probe/README.md:32` 與 `run.py:6` 仍這樣寫。S-23 第三點指出加了 13 個情境後沒有重新量測，處置寫「fixed」，我沒看到量測。信心 medium。

#### 處置逐項核對

| 判定 | 項目 |
|---|---|
| 成立 | S-1、S-3、S-4、S-7、S-8、S-9、S-11、S-12、S-15、S-16、S-19、S-20、S-22；F1、F4、F5、F6、F7、F8、F10、F12、F13、F15、F16、F17、F18 |
| 成立但有附註 | S-2（D-8）、S-18（D-12）、S-21（D-4、D-14）、S-23（D-15） |
| 部分成立 | S-10（D-9）、F2（D-7）、F3（D-2）、F9（D-6） |
| 不成立 | S-5 的 coverage report、S-24 的契約清單（都在 D-1） |

「dropped／not changed」的理由：
- S-6、S-13、S-14、F14、F19 成立。
- S-17 只成立一半：「row 3b 要求逐步弄壞」解釋得了 `client.py` 的私有名稱，解釋不了對 httpx、httpcore 私有名稱的依賴；這次又多了一個 `_init_proxy_transport`（`test_no_secret.py:122`）。row 1 要求逐步弄壞 (d)，所以做法可以接受，只是理由要補。
- F11 有例外（D-10）。

#### 測試會不會空過或偶發失敗

- `crashed()` 可靠：Textual `app.py:3263-3296` 在同一個同步步驟裡設定 `_return_code` 並畫好 traceback，之後立刻 `exit()` 不會弄丟報告。`CantusTUI.exit` 會保留狀態。當掉之後立刻按 `q` 也不會卡住，因為 `_wait_for_screen` 看到 `_exception_event` 就返回。
- 等待最多 30 秒，子行程上限 60 秒，夠用。60 個行程的數目與程式碼相符。
- `break_proxy` 只會在步驟 (d) 觸發，因為 (c) 用 `trust_env=False`，沒有 proxy。
- 其他新測試（`looks_like_a_group`、三個對照、`wrong_argument`、`nothing_is_sent`、`errno`／`members` 的中斷）讀起來都有測到所說的事。

#### 讀了什麼、沒讀什麼

- **完整讀過：** 修正的 diff、`manifest.txt`、`stage6.md`、`test-plan.md`、T-0054 的票、`ticket-rules.md`、`mutations.py`、`verdict.py`、`run.py`、`client.py`、`tui/__init__.py`、`tui/app.py`、`cli.py`、兩個 TUI 頁、`leaks.py`、`test_no_secret.py`、`test_crash.py`、`test_cli_tui.py`、`test_install_hints.py`、`test_tui_page.py`、`tests/tui/conftest.py`、`test_exception_policy.py`、ADR-0002、`review.md`、`runtime.md`、`badtoken.txt`、`edge.txt`。AGENTS.md 由系統載入。
- **讀了部分：** `test_inspector.py`（開頭與結尾）、`test_internal_paths_silent.py:375-407`、`workflow.md` 的「Fixes after stage 6 or 7」附近、`spec.en.md` 與 `traceability.md` 的 AC-14／TR-55、56、82、83、本機 `.venv` 的 httpx（`_urlparse`、`_utils`、`_client` 片段）與 Textual 8.2.8（`pilot.py`、`app.py` 片段）。`red-green.txt`、`challenger.md`、`test_harness.py`、probe README、CHANGELOG 只看搜尋結果。
- **沒讀：** httpx 0.27.0 與 0.7.1 的原始碼、`loopback.py`、`held.py`、commit message 內文、其餘 probes。沒有看到 mutation 或完整測試在 `6b09ef3` 上的執行紀錄。
