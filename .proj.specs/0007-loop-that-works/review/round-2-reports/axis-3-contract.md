# Epic 0007 對抗式審查報告：第 3 軸（契約衝突），第 2 輪

封包：commit `226d3ef3`。我讀了 worktree 的 HEAD 參照與 reflog，HEAD 指向 `specs/0007-loop-that-works`，reflog 有該 commit。我沒有 shell，沒有逐檔比對 blob。
我沒有執行任何東西。下文的 *read* 是我讀到的；「*run*（作者紀錄）」是封包內已存的輸出，不是我跑的。

## 1. Inputs read

| # | 項目 | 狀態 |
|---|---|---|
| 1 | `spec.en.md` | read |
| 2 | `traceability.md` | read |
| 3 | `requirement.md` | read |
| 4 | `reports/user-questions.md` | read |
| 5 | `reports/README.md`；`reports/prototype/` 的 `patch.py`、`checks.py`、`results-checks.txt`、`surface.py`、`results-surface-prototype.txt`、`results-mlx.txt` | read |
| 6 | `reports/trial-2026-12-31/README.md`、`reports/reading-rule/README.md` | read |
| 7 | `AGENTS.md`、`CONTEXT.md` | read |
| 8 | ADR-0002、0013、0015、0017、0018、0019（含 amendment） | read |
| 9 | `docs/agents/review.md`；`docs/agents/workflow.md`（全文） | read |
| 10 | `OPEN-QUESTIONS.md` 的 OQ-010、OQ-013、OQ-015、OQ-022 | read |
| 11 | `cantus/core/agent.py`、`observation.py`、`registry.py`；`cantus/protocols/tool.py`、`debug.py`、`_common.py`；`cantus/grammar/tool_call.py` | read |
| 12 | `cantus/model/bridge.py`、`chat.py`、`loader.py`、`providers/mlx.py` | read |
| 13 | `cantus/adapters/_remote_tool.py`、`cantus/serve/introspection.py` | read |
| 14 | `tests/test_agent_tools.py`、`tests/legacy/test_dispatch_override_guard.py`、`tests/test_tool.py` | read |
| 15 | `docs/site/core/agent.md`、`protocols/identity.md`、`protocols/analyzer.md`；`pyproject.toml`；`.github/workflows/test.yml` | read |

**額外讀取，全文：**
- `reports/prototype/` 的 `repairs.py`、`results-repairs-prototype.txt`、`results-repairs-0.7.3.txt`、`bodyguard.py`
- ADR-0001、0003、0004、0014、0016；`docs/agents/runtime.md`
- `docs/site/` 的 `overview.md`、`quickstart.md`、`model-providers.md`、`core/event-stream.md`、`core/inspector.md`、`cookbook/{patterns,errors,tips}.md`、`protocols/{tool,validator,memory,adapters,workflows,debug}.md`
- `cantus/__init__.py`、`cantus/core/event_stream_persistence.py`、`cantus/core/_legacy_events.py`、`cantus/protocols/{skill,analyzer,validator,memory_auto}.py`
- `tests/docs/runner.py`、`tests/docs/test_skip_ratchet.py`；`.github/workflows/{release,supply-chain,cross-platform-install}.yml`

**額外讀取，部分或只有搜尋結果：** `docs/site/protocols/serve.md`、`docs/site/quickstart-{agent,desktop,providers}.md`、`docs/site/tui.md`、`cantus/serve/app.py`、`tests/docs/pages.py`、`tests/test_guardrail_config.py`、`tests/test_failure_handling.py`、`MIGRATION_v0.7.2_to_v0.7.3.md`、OQ-011、OQ-012。

**獨立性揭露：**
- 沒有開啟 `review/round-*.md`、`review/round-*-reports/`、`.scratch/`。列目錄時看到前兩者的檔名。
- 主機自動載入了專案指示與使用者記憶索引。本報告沒有把記憶內容當證據。

## 2. Completion status

`complete`

## 3. Findings

共 18 項：P0 0 項，P1 6 項，P2 12 項。

### P1

**1. V13 的兩個條件互相矛盾，照字面實作會弄壞已發佈的 pre_hook／post_hook 食譜**
- **位置：** `traceability.md:149`（V13），連同 `:144`（V8）、`:141`（V5）；spec AC-07（`spec.en.md:127`）。
- **違反：** 已建立的公開行為，文件在 `docs/site/cookbook/patterns.md:20-38`；也違反封包內部一致性。
- **證據（*read*）：**
  - V13：「a Tool returns an object that it received → `post_hook`, the stream and the model get it **as plain data, as in 0.7.3**」。
  - 物件若來自 `pre_hook`，這兩件事不能同時成立。0.7.3 把 `pre_hook` 的非 dict 回傳值原樣交給 Tool（`cantus/core/agent.py:518, 522`），再把 Tool 的回傳值原樣交給 `post_hook`（`agent.py:536`）。所以 `post_hook` 收到的是**物件**。
  - 食譜 1 正是這個形狀：`parse_book` 回傳 `Book`；`lookup_book` 寫 `return text  # the pre_hook turns the raw string into a Book first`；`post_hook` `ensure_isbn` 讀 `book.isbn`。
  - 照 V13 的「plain data」，`ensure_isbn` 會收到 dict，`book.isbn` 失敗。
  - 原型看來就是這樣做：`patch.py:469-471` 把該值放在第一個參數名下；`patch.py:316-323` 的 `back()` 對任何 `is` 相同且名字在 `model_fields` 的值做 `model_dump()`。這是 *read*，不是 *run*。
  - V5 的「the hook's own object goes on」在 `Any` 參數上有同樣問題。`results-repairs-0.7.3.txt:21`（*run*，作者紀錄）顯示 0.7.3 的 Tool 收到 hook 給的 `Target` instance。
  - `repairs.py:30-37` 的 V13 段落只試了來自模型的物件，沒有試 hook 給的物件。
- **影響：** AC-07 要求 V13 在兩版印出相同結果，又要求 V13 逐字成立，兩者不能都通過。使用者的 `@analyzer` 加 `@validator` 組合會從可用變成 `post_hook AttributeError`，而 breaking changes 表沒有這一條。該頁的 CI 只直接呼叫 hook，不經 agent（`patterns.md:40-41`），所以抓不到。
- **可能的解法：** V13 限定為「由 cantus 從模型引數建出的物件」。
- **信心：** 高（規格文字矛盾）；中（原型實際結果，未執行）。
- **等級：** P1。它其實符合「照字面無法實作」，但一個限定詞就能在 ticket 內解決，所以不要求 P0。

**2. 「hook 仍收到 plain data」「只有一種情況沒有錯誤」與 V13 自己的「lets through」矛盾**
- **位置：** `spec.en.md:28`（User Story 7）、`:88`、`:156`、`:169`；`traceability.md:133`；對照 `traceability.md:149`（V13）。
- **違反：** 封包內部一致性；Charter 要求把契約變更寫進 CHANGELOG 與遷移指南（`AGENTS.md`「What it must do」第 2 點）；`docs/site/protocols/validator.md:35-45` 的既有行為。
- **證據（*read*）：**
  - 規格四處這樣說：
    - `spec.en.md:28`：「One case gives no error: a guard inside a Tool that was written for a dict (V15)」。
    - `spec.en.md:88`：「A guard in a hook sees what it saw; a guard inside a Tool may not」。
    - `spec.en.md:156`：「hooks still receive it: these three are not breaking」。
    - `traceability.md:133`：舊 guard 在 `pre_hook` **或 `post_hook`** 仍看到原來的東西。
  - V13 卻說：「*Lets through:* one inside something else (`[book]`, `book.author`, an f-string) stays an object, or its text」。
  - 在 0.7.3，Tool 收到的是 dict（`cantus/protocols/tool.py:112`），所以 `return [book]` 讓 `post_hook` 拿到 `[{...}]`。在 0.8.0 它拿到 `[Book(...)]`。
  - 為 dict 寫的 `post_hook` guard（例如 `{"path": "/etc", ...} in result`、`isinstance(r, dict) and ...`）因此同樣無聲失效。覆寫 `_dispatch_tool` 後檢查 `observation.result` 的舊程式也一樣。
  - 頁面表要 `validator.md` 說「hooks get plain data」。對 `post_hook` 這是錯的：該頁自己的 `fetch_book` 回傳自建的 `Book`，validator 讀 `book.isbn`。
- **影響：** B2、U9 與指南只警告「Tool 內」的 guard。第二種無聲失效沒有任何 breaking-change 列，還被明說為「not breaking」。使用者確認 U9 時拿到的資訊不完整。
- **信心：** 高。
- **等級：** P1

**3. 請使用者確認的 `allow_tool` 說明，對 imported Tool 仍然不成立**
- **位置：** `spec.en.md:64-65`；對照 `traceability.md:75`（C12）、`:147`（V11）、`:145`（V9）；`requirement.md:28`（U1）。
- **違反：** 封包內部一致性。這段話正是用來取代「the sentence that was false」（`spec.en.md:62`）。
- **證據：**
  - 規格說：「cantus … gives the values that came from the model to **nobody else**. Only code of your own can still change an object: `allow_tool` itself, or another thread that your code lets hold the same object, through a `pre_hook`, a default value or a validator」。
  - C12 說：「Imported Tools: the stream shares it, as in 0.7.3」。
  - *read*：`cantus/adapters/_remote_tool.py:64` 是淺拷貝 `dict(args)`，巢狀 dict／list 與 stream 裡 `CallToolAction.args` 是同一個物件。
  - *run*（作者紀錄）：`results-checks.txt:58` 顯示「in the stream, imported Tool that changes its argument: {'d': {'k': 'changed'}}」。
  - 所以 cantus 確實把模型給的值交給了 stream。持有 `state` 的程式也拿得到，例如新的 `prompt_assembler` 透過 `PromptContext.state`（`traceability.md:31, 111`）、覆寫的 `step`、覆寫的 `_dispatch_tool`。這些途徑都不在句中列舉的三條裡。
  - 自訂 `validate_args` 的 Tool 若回傳原物件，情況相同。
- **影響：** 使用者會第二次確認一句不成立的安全陳述。它還會逐字出現在頁面上（`spec.en.md:166`）。`spec.en.md:67` 之後的七點「What it does not cover」也沒有這項例外。
- **信心：** 高。
- **等級：** P1

**4. 數個 AC 點名 ADR-0018 的真實表面，卻沒有 installed build、協定、identity 或 vacuity 規則**
- **位置：** AC-08／E1（`spec.en.md:128`、`traceability.md:156`）；AC-03／C13（`spec.en.md:123`）；AC-07／V14（`traceability.md:150`）；AC-09（`spec.en.md:129`）；AC-13（`spec.en.md:133`）。
- **違反：**
  - ADR-0018 `:24-25`：`cantus serve` 與 `cantus tui` 要跑真實程序。
  - ADR-0018 `:47-55`：pytest 結果不算 stage 8。
  - ADR-0018 `:74-78`：criterion 點名表中表面就要跑 stage 8；SHA、`cantus.__file__`、Python、OS 都要記錄；source tree 不可匯入。
  - `docs/agents/workflow.md:65-69`：未試過的 stage-8 表面在規格凍結前要有 feasibility probe 與 vacuity rule。
- **證據（*read*）：**
  - E1 的案例就是 `GET /introspection/workflows/{run_id}` 與 TUI，但 AC-08 的 Criterion 欄是空白。
  - `reports/README.md:16-24` 的腳本清單沒有任何 serve 或 TUI 的執行。
  - 這個協定不是顯而易見的。`cantus/serve/app.py:415-432` 只為 HTTP 呼叫自建 stream，裡面只會有 `ToolErrorObservation` 或 `ToolObservation`。一般的 `cantus serve` 程序永遠不會出現兩個新 observation，要有 host script 把 stream 交給 `session_tracker` 才行。
  - AC-09 只說「the finished code」，沒說是裝好的 wheel。
  - AC-13 只要求記錄 `mlx-lm`、`mlx`、Python 版本，缺 commit、`cantus.__file__` 與 OS。AC-10 與 AC-14 有這些項目。
- **影響：** ticket 可能只用 `TestClient` 或 pilot 就宣稱通過，之後在 ADR-0018 的 landing gate 被擋下。也可能在不知情下違反該 ADR。規格沒有說它要覆寫 ADR-0018。
- **信心：** 高（E1、AC-13）；中（C13、V14）。
- **等級：** P1

**5. 規格要求 Memory 頁寫一句假話：`delete` 會寫入**
- **位置：** `spec.en.md:170`：「its Tools `create`, `str_replace` and `delete` write: `allow_tool`」。
- **違反：** 既有公開契約，見 `cantus/protocols/memory_auto.py:94-109`（description「Deletes nothing…」，`run` 只做 `len(self._backend.recall(query))`）；`docs/site/protocols/memory.md:129`（「`delete` removes nothing」）；`docs/site/protocols/adapters.md:120`（「The `delete` tool deletes nothing」）。
- **證據：** 以上皆 *read*。
- **影響：** AC-12 要 reviewer 確認頁面說了清單所列的內容，同時又要求沒有頁面含假話。這一列讓兩者無法同時成立。學生可能以為 `delete` 真的刪除了資料，而現有頁面特別花篇幅防止這個誤會（`adapters.md:120` 說明要刪除必須換檔）。
- **信心：** 高。
- **等級：** P1

**6. 「頁面上的新程式在 CI 執行」與 `Careful` 範例的 `input()`，和 ADR-0003 的 harness 對不上**
- **位置：** `traceability.md:212`（K7：「code that is new on a page runs in CI」）；`spec.en.md:32-41, 43, 134, 166`；另外 `:167`（新頁）、`:171-172`。
- **違反：** ADR-0003 `:41-60`、Charter 第 4 點。
- **證據（*read*）：**
  - `core/agent.md` 在 `IN_SCOPE_PAGES` 內（`tests/docs/pages.py:32`），它的區塊會被串接並執行。
  - `tests/docs/runner.py:324-332` 啟動子程序時沒有提供 stdin。頁面若真的跑 `agent.run(...)` 並走到 `input()`，拿不到答案。若 stdin 是空的，`EOFError` 會依 C4 離開 `run()`，頁面以非零狀態結束。
  - 改用 skip marker 就等於不在 CI 執行，違反 K7；還會撞上 `tests/docs/test_skip_ratchet.py:60-89` 的總數與每頁上限。ADR-0003 要求提高 baseline 時寫下理由。
  - 範例裡的 `model`、`find_book`、`delete_file`、`Book` 都未定義，而 AC-14 要求「as printed on the page」。
  - `identity.md`、`adapters.md`、`debug.md` 與新的 assembler 頁都不在 `IN_SCOPE_PAGES`。它們的新程式要在 CI 執行，得先擴大該清單，規格沒有提。
- **影響：** K7、AC-14 與 ADR-0003 的現行機制不能直接同時滿足。需要一個規格沒有點名的決定：harness 供應輸入、範例改寫，或明確跳過。
- **信心：** 中到高。
- **等級：** P1

### P2

**7. V13 對 `Base64Str` 這類型別與「Object」「Plain data」的定義衝突**
- **位置：** `traceability.md:12-13`（定義）、`:139`（V3）、`:149`（V13）；`spec.en.md:141`（B2）。
- **違反：** 封包內部一致性。
- **證據（*read*）：**
  - 「Object」是「the attribute of the validated model」，所以 `Base64Str` 參數的 Object 是 `"hi"`。「Plain data」對它是「the encoded text」。
  - Tool 直接 `return b` 時，V13 逐字要求 stream 得到 `"aGk="`，與 0.7.3 相同。
  - 原型不會這樣做：`patch.py:318` 只處理有 `model_dump` 的物件、dataclass 與容器，字串原樣傳回。
  - 若真的對字串套用「is」判斷，字串與小整數的物件共用會讓不相干的值也被轉換。
- **影響：** 實作者要自己猜 `return b` 的結果是 `"hi"` 還是 `"aGk="`。B2 沒有說明這個輸出差異。
- **信心：** 中。
- **等級：** P2

**8. C22 與 C4、S1、ADR-0002 對 `KeyboardInterrupt`／`SystemExit` 的說法衝突**
- **位置：** `traceability.md:85`（C22）、`spec.en.md:94`；對照 `traceability.md:67`（C4）、`:194`（S1）。
- **違反：** ADR-0002 `:7-10`，production code 不得吞掉 base-tier signal。
- **證據（*read*）：**
  - C4 明列 check 拋出的例外包含「`KeyboardInterrupt` and `SystemExit` included」。
  - C22 無限定地說內層 check「raises … becomes the `ToolErrorObservation` of the outer Tool」。`spec.en.md:94` 同義。
  - 現行 `cantus/core/agent.py:525` 只有 `except Exception`，base-tier 例外會穿過外層 `run()`。
  - 作者只試了 `OSError`（`checks.py:423`、`results-checks.txt:179`）。
- **影響：** 逐字實作 C22 需要 `except BaseException`，會違反 ADR-0002，也讓學生在內層 `input()` 按 Ctrl-C 時停不下來。不逐字實作，則 C22 為假。加上「ordinary exceptions」即可。
- **信心：** 高。
- **等級：** P2

**9. K9 沒有涵蓋它自己點名的 open questions**
- **位置：** `traceability.md:214`（K9）；`spec.en.md:112`。
- **違反：** OQ-010（`.proj.specs/OPEN-QUESTIONS.md:400-403`）、OQ-015（`:704-707`）、OQ-022（`:1052-1058`）。
- **證據（*read*）：**
  - K9 的 Item 列有 OQ-022，Expected 欄一個字都沒提它。
  - OQ-010 有三個選擇：`max_retries` 如何生效、`pre_hook` 可否改變向模型要求的型別（schema 來自 hook）、body 收到 instance 還是 dict。K9 要寫的只有「hooks get plain data, a changed value is read again」，漏了 `max_retries` 與 schema 那題。
  - OQ-015 另記兩項「for the fix」。`model-providers.md` 已在頁面表；`Agent._parse_action` 裡「a grammar enforces the non-empty answer at decode time」的註解（`cantus/core/agent.py:412-413`）沒有任何列涵蓋。
- **影響：** AC-12 可以在 OQ-010、OQ-022 沒有真正結案時通過，錯誤註解也會留下。
- **信心：** 高。
- **等級：** P2

**10. 保留 `_dispatch_skill` guard 的原文，會把學生導向規格自己不建議、而且 0.9.0 會再壞一次的方法**
- **位置：** `spec.en.md:105, 107, 158`；`traceability.md:214`。
- **違反：** OQ-013（`OPEN-QUESTIONS.md:525-526, 532-534`），以及規格內部的指引一致性。
- **證據（*read*）：**
  - guard 文字說「Rename the method to `_dispatch_tool`, call `super()._dispatch_tool(action)`」（`cantus/core/agent.py:151-157`），並連到 v0.7.0 的指南。
  - 規格說新程式不需要 `_dispatch_tool`，該用 `allow_tool`；`_dispatch_tool` 在 0.9.0 必須改成 `async def`。
  - 因此在 0.8.0 才從 0.6 升級的學生會改兩次。這和 `:158`「one change for each, not two」不合。
- **影響：** 同一版對「在哪裡寫檢查」給出兩種相反的建議。規格有明說保留文字，但沒有說出這個後果。
- **信心：** 中。
- **等級：** P2

**11. 接受 ADR-0015 時，`allow_tool` 會成為該 ADR 沒有列出的第三個攔截點**
- **位置：** `spec.en.md:81-82`；`traceability.md:214`（K9「ADR-0015 is accepted with the first seam, with its `## Enforcement`」）。
- **違反：** ADR-0015 `:42-44`（「Only `PreToolUse` and `PermissionRequest` may block or change what happens」）、`:73-75`（把 subclass 覆寫當主要形狀已被否決）；Charter 說 seam inventory 與 lifecycle events 記錄在 ADR-0015。
- **證據（*read*）：**
  - 規格誠實說它「is no seam in the sense of ADR-0015」，這點沒有問題。
  - 但 K9 只要求 ADR-0015 改成 accepted 並補 `## Enforcement`，沒有要求把 `allow_tool` 記進去。ADR-0015 的 2026-12-31 amendment（`:90-99`）也沒提到它；只有 ADR-0017 `:104` 說「a central check before each Tool」。
- **影響：** 被接受的 ADR 會和已出貨的公開方法不一致。之後的 permission epic 讀 ADR-0015 時，看不到要和 `allow_tool` 排定順序。
- **信心：** 中。
- **等級：** P2

**12. 「It works unchanged when epic 0003 comes」與 `main` 上的 ADR-0016 不合，規格沒有說明**
- **位置：** `spec.en.md:81, 158`。
- **違反：** ADR-0016 `:14-16, 39-41, 64-66`。ADR-0016 是 proposed，但 ADR-0017 `:105` 仍以它為 0003 的依據。
- **證據（*read*）：**
  - ADR-0016 規定 `run()` 把每次呼叫交給背景 event-loop thread，同步 Tool 走 `asyncio.to_thread`。
  - 照這個設計，`allow_tool` 裡的 `sqlite3` 連線與 `input()`（S3、S4）不會在呼叫者的 thread 上，不能說「unchanged」。
  - `user-questions.md:21` 顯示使用者已同意換一種做法，但它不在 `main` 的 ADR-0016 裡。
- **影響：** 規格與頁面替未來 epic 作出承諾，而 `main` 上唯一的契約文件說的是相反設計。建議縮小承諾，或指明以 ADR-0016 的 amendment 為前提。
- **信心：** 中。0003 的證據在別的 branch 是已知事項，這裡報告的只是規格沒有交代和 ADR-0016 的關係。
- **等級：** P2

**13. K1「History stays」與 AC-11「no hit … stays but in a sentence about 0.7.3」互相排斥**
- **位置：** `traceability.md:206`（K1）；`spec.en.md:131`（AC-11）。
- **違反：** 封包內部一致性。
- **證據（*read*）：** K1 點名的檔案裡，有些 3.10／3.11 命中合理且不是關於 0.7.3：
  - `AGENTS.md:193`：「Python 3.11 or later」跑 `verify-project.py`，因為需要 `tomllib`。
  - `.github/workflows/test.yml:130`：「With the 3.10.11 that setup-python has for macOS…」，是量測紀錄。
  - `.github/workflows/repo-hygiene.yml:40`：`tomllib` 的說明。
- **影響：** 逐字執行 AC-11 要刪改 K1 說要保留的歷史。照 K1 做，AC-11 就不通過。
- **信心：** 高。
- **等級：** P2

**14. 閱讀規則偏離使用者決定的 N+（end marker），沒有列入「請使用者確認」的表**
- **位置：** `traceability.md:89, 95`（P3）；`requirement.md:17` 與 `:26-36`（U1–U9）。
- **違反：** `requirement.md` 自己的規則「Where the spec departs from a decision, for the user to confirm」。
- **證據（*read*）：**
  - `reports/reading-rule/README.md:6-7` 定義 `N` 為「only white space, a closing fence **and the model's end marker**」，`N_plus_brackets` 是 N 加上括號。
  - 現在的 P3 拒絕「an end marker as text」。理由寫在 `traceability.md:89`（由 L3 處理），但 L3 只涵蓋 `MLXChatModel`。其他 handle 若把 marker 當文字送回，會被拒絕。
  - `requirement.md:17` 仍寫成單純「the rule N+」已由使用者決定。
- **影響：** 使用者沒有從 U 表得知這項差異。實際影響可能很小，試驗也用這個形式。
- **信心：** 高（事實）；低（實際影響）。
- **等級：** P2

**15. 頁面清單漏了會變成假話的既有句子**
- **位置：** `spec.en.md:132`（AC-12：「No page holds a sentence that this epic makes false: the list names those known」）、`:160-176`。
- **違反：** 新介面（`traceability.md:32`，`generate_messages`）與既有頁面的一致性。
- **證據（*read*）：**
  - `docs/site/quickstart-desktop.md:77`：「`Agent` only speaks the Tier 1 `.generate(prompt) -> str` protocol」。D1 之後 agent 會優先呼叫 `generate_messages`。該頁只因 Python 版本出現在 K1。
  - `docs/site/quickstart-agent.md:41`：「`Agent` asks its model for one thing: a `generate(prompt) -> str` method」。清單對該頁只提 `max_retries`、`pre_hook` 與 dict。
  - `docs/site/core/event-stream.md:75`：「the stream holds the very object that the tool returned」。V13 讓收到又回傳的物件以 plain data 進 stream，所以有例外。清單對該頁只提兩個新 observation 與 P2、P3。
- **影響：** 逐列照清單做的 ticket 會留下假話。zh-tw mirror 同樣受影響。
- **信心：** 中到高。
- **等級：** P2

**16. 「Live objects are never copied」說得過滿**
- **位置：** `spec.en.md:104`。
- **違反：** `cantus/core/observation.py:73-76` 的契約（`partial_state` 是 deep copy）；`docs/site/core/agent.md:74`。
- **證據（*read*）：** `cantus/core/agent.py:302` 在 `max_iterations` 用盡時 `copy.deepcopy(state.stream)`，會複製 Tool 結果裡的 live object。遇到不能複製的（例如 `threading.Lock`），`run()` 會拋錯。規格沒有說要改這點。V13 的 `[book]` 還會讓更多物件進入 stream。
- **影響：** 該句應限定為「引數送往 Tool 途中」。否則實作者可能去動 `partial_state` 的隔離保證，或頁面寫出假話。
- **信心：** 中。
- **等級：** P2

**17. A2 沒有說 hook 事後回傳 coroutine 時的訊息前綴，與已發佈的前綴契約關係不明**
- **位置：** `traceability.md:154`（A2）、`:153`（A1）、`:52`（T8）。
- **違反：** `docs/site/protocols/analyzer.md:119`（`"pre_hook <ExcType>: <msg>"`）、`docs/site/protocols/validator.md:85`（`"post_hook <ExcType>: <msg>"`）。
- **證據（*read*）：**
  - A1 給出完整格式「`TypeError: ` and T8」。A2 只說 T8 with "returned a coroutine"。
  - 原型對 A2 的 pre_hook 與 post_hook 加上 `pre_hook ` 與 `post_hook ` 前綴（`patch.py:457-462, 500-503`），對 Tool 不加（`:490-492`）。
  - `traceability.md:40` 要求「The rows are checked for the whole text」。
- **影響：** 測試作者要自己猜全文。
- **信心：** 中。
- **等級：** P2

**18. ADR-0017 對 ludus 的安排在這次 breaking release 中沒有被提到**
- **位置：** 整份規格與 `traceability.md`，沒有任何一列提 ludus。
- **違反：** ADR-0017 `:35-39, 109`（不要 pin `cantus<0.8`，「such a pin would hold ludus back for no reason」，且對 v0.8.0 與 v0.9.0 都成立）；ADR-0018 `:26` 把 ludus 列為 stage-8 表面。
- **證據（*read*）：** 當初「no reason」的前提是 v0.8.0 只帶著 aliases 出貨。現在 v0.8.0 有 B1 到 B15，包括最低 Python 3.12、Tool 收到物件、`pre_hook` 改過的值會重讀。ludus 是否受影響，封包內沒有證據。
- **影響：** 既有 ADR 告訴相依專案不要 pin，本 epic 卻沒有檢查、也沒有說不檢查。一句「not verified: ludus」即可。
- **信心：** 低到中。
- **等級：** P2

## 4. 查過、沒有發現衝突的部分

- **`CONTEXT.md` 用詞：** Tool、Registry、Seam、Loop step、Prompt assembler 都一致。`traceability.md:11` 也說明了 Dispatch 涵蓋數個 loop step。
- **ADR-0015 amendment 的介面：** `prompt_assembler=`、`PromptContext`、`list[Message]`、同步方法，都與規格相符。`RunEnd` 用於 `max_retries` 用盡也相符。
- **ADR-0017 amendment：** 順序與 v0.8.0 的內容相符。
- **ADR-0019：** 最低 3.12、建議 3.13、3.14 不宣告、3.15 可失敗、`outlines` 獨立 extra 與下限，都相符。
- **ADR-0013／ADR-0014：** 0.7.4 的描述走完整 gate，合入與發佈都要使用者。`release.yml` 確實檢查 tag 與版本相符。與 0.7.3 指南「no later repair either」（`MIGRATION_v0.7.2_to_v0.7.3.md:641-642`）的衝突，規格已明說並列為 U8。
- **ADR-0001：** K4 要求 audit 涵蓋新的 `outlines` extra。
- **對使用者決定的偏離：** 除第 14 項外，都在 `requirement.md` 的 U 表中揭露。
- **AC 與 row 的雙向對應：** `spec.en.md` 的 Rows 欄與 `traceability.md` 的 AC 欄逐列一致。
