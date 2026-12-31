# Epic 0003 async core：Adversarial spec review

Axis 3（Contract conflict），Round 2，packet commit `ad1fe33e`

## 1. Inputs read

| # | 項目 | 狀態 |
|---|---|---|
| 1 | `spec.en.md` | read（全文） |
| 2 | `traceability.md` | read（全文） |
| 3 | ADR-0016、ADR-0015（含 amendments） | read |
| 4 | `requirement.md` | read |
| 5 | `reports/user-questions.md` | read |
| 6 | prototype-loop 的 `README.md`、`runner.py`、`results-caller.txt`、`results-kernel.txt` | read |
| 7 | prompt-trial `README.md` | read |
| 8 | windows-ctrl-c-probe `README.md` | read |
| 9 | `AGENTS.md`、`CONTEXT.md` | read |
| 10 | ADR-0013、0017、0018、0019 | read |
| 11 | `docs/agents/review.md`、`docs/agents/workflow.md` | read |
| 12 | OQ-010、011、013、015、019、022 | read |
| 13 | `cantus/core/{agent,observation,registry}.py`、`cantus/protocols/{tool,debug,_common}.py` | read |
| 14 | `cantus/model/{bridge,chat,loader}.py`、`providers/mlx.py` | read |
| 15 | `cantus/serve/app.py`、`introspection.py`、`cantus/adapters/`（全部檔案） | read |
| 16 | 三個測試檔 | read |
| 17 | `core/agent.md`、`identity.md`、`analyzer.md`、`pyproject.toml`、`test.yml` | read |

**額外讀過：**
- ADR-0001、0002、0003、0004、0010、0012、0014；`docs/agents/{runtime,language}.md`；OQ-014、OQ-020、OQ-021。
- `cantus/grammar/tool_call.py`、`core/event_stream_persistence.py`、`inspect.py`、`identity/soul.py`、`protocols/memory_auto.py`、`model/chat_template.py`、`model/providers/_translate.py`；`cantus/__init__.py`（以 grep 讀）；`cantus/workflows/`（只看 grep 命中行）。
- `tests/serve/channels/test_exception_policy.py`；`tests/docs/pages.py`（節錄）。
- `reports/reading-rule/`（README、`compare.py`、`results.txt`）。
- `docs/site/` 的 `model-providers`、`quickstart-agent`、`cookbook/{errors,patterns,tips}`、`core/{event-stream,inspector}`、`protocols/{memory,workflows,tool,validator,serve}`。README、CI workflow 與其餘頁面只看 grep 命中行。

**揭露：**
- 沒有開啟 `review/round-*.md` 或 `review/round-*-reports/`；檔案列表只顯示了檔名。
- host 自動載入了專案記憶索引，沒有任何 finding 依據它。
- 我只有讀取工具，沒有用 Git 自行核對 checkout 的 HEAD，以 dispatch 的說明為準。

## 2. Completion status

`complete`。以下所有陳述都是 *read*，沒有執行任何程式。

## 3. Findings

共 14 項：P0 0 項、P1 4 項、P2 10 項。

### F1 [P1] 數個公開行為改變不在 breaking changes 表，CHANGELOG 與 migration guide 會漏掉

- **位置：** `spec.en.md:142-164`；`traceability.md:227`（K5），對照 `:42`、`:122`、`:167`、`:177`。
- **違反：** `AGENTS.md` Charter 第 2 項：public symbols 的改變需要 CHANGELOG entry 與 migration guide。
- **證據（read）：** K5 只要求兩份文件涵蓋「B 表的每一行」與「section 2 的每個 new name」。下列改變兩邊都不在：
  1. **`Tool.validate_args`**：section 2 標為「values differ」，不是 new name。B2、B3 只談 body 與 hooks。0.7.3 回傳 `model_dump()`（`cantus/protocols/tool.py:103-113`），自行呼叫它的人會改拿到 instance。
  2. **`MLXChatModel` 的回覆**：會在第一個 `<end_of_turn>` 或 `<|im_end|>` 處截斷（`traceability.md:167`）。這會改變不經 Agent、直接呼叫 `chat()` 的使用者拿到的文字。規格也沒說 `stream()` 是否同樣截斷，兩個方法的結果可能不一致（`cantus/model/providers/mlx.py:74-113`）。
  3. **I17**：model 或 seam 拋出的 `StopIteration` 變成 `RuntimeError`。0.7.3 原樣離開 `run()`（`cantus/core/agent.py:226`）。用 `next(...)` 寫的 scripted model 會碰到。
  4. **P8**：`JSONDecodeError` 以外的讀取錯誤與非 `str` 回覆，由「離開 `run()`」變成 `json_syntax`。0.7.3 的 `json.loads(raw)`（`agent.py:364`）也接受 `bytes`，這類回覆原本可用，新版會被拒絕。
- **影響：** AC-20 會通過，但使用者在 guide 找不到這些改變。
- **信心：** high（第 4 點的 `bytes` 部分為 medium）。

### F2 [P1] 「換行已跳脫，as in 0.7.3」不成立：多行 `repr` 會原樣進入 prompt

- **位置：** `spec.en.md:76`；`traceability.md:243`（row 5）、`:246`（row 8）、`:248`。
- **違反：** 規格自己的 trust boundary 陳述，以及它宣稱維持的 0.7.3 行為。
- **證據（read）：**
  - 規格說 Tool 的 results and errors「with line breaks escaped」，機制是 `repr`，並說「as in 0.7.3」。
  - 0.7.3 是 `json.dumps({"events": [repr(e) ...]})`（`agent.py:322-329`），跳脫換行的是外層 JSON，對任何 `repr` 都有效。
  - 新格式 `Result of <tool>: <repr of the result>` 沒有外層 JSON。`repr` 只會跳脫 `str` 內的換行。NumPy array、pandas DataFrame 或自訂 `__repr__` 的多行輸出會原樣進入。
- **影響：** 這類結果可以產生看起來像獨立一行的內容，例如仿造 `Reply with one JSON object.`。規格把一個只對文字成立的保護寫成全稱。stage 3 與 close-out chain analysis 會以這張表為起點，前提就錯了。
- **信心：** high。

### F3 [P1] macOS／Linux 的 stage-8 可行性探測排在 spec 凍結之後，與 stage 2 gate 衝突且未說明

- **位置：** `spec.en.md:138`（AC-21，「Before the ticket of (a) and (b) starts, its protocol runs once on 0.7.3's build」）。
- **違反：**
  - `docs/agents/workflow.md:65-69`：沒跑過的 stage-8 surface，要在「before the spec freezes」以 baseline build 跑過一次，並附預期會失敗的 control。
  - `docs/adr/0018-stage-8-runs-the-real-process.md:79-87`：CI job 要算 stage-8 證據，須先有探測證明它會失敗，並依 workflow.md stage 2 的規則。
- **證據（read）：**
  - prototype-loop `README.md:4` 寫明沒有跑過 Windows 與 Linux。
  - `windows-ctrl-c-probe/README.md:12` 自述「it does not test cantus itself」，用的是 Python 3.10 與 3.13。AC-21(b) 要求 I1、I2、I8 在 3.12 與 3.13。
  - 規格沒有說自己偏離這條規則。
- **影響：** Linux runner 的中斷協定要到 ticket 階段才知道能否成立，屆時 AC 可能要改，但 review 已經結束。
- **信心：** medium。Windows 有部分探測，是否算「已跑過」可以討論；Linux 部分為 high。

### F4 [P1] W1、W3、W7 的「under `arun()`」與 R11 矛盾，in-process model 的執行緒沒有唯一答案

- **位置：** `traceability.md:80`（R11）對 `:87-88`（W1、W3）、`:92`（W7）；`spec.en.md:85-86`；`docs/adr/0016-async-core-with-sync-run-wrapper.md:104`、`:108`。
- **違反：** under review 的檔案彼此一致（prompt axis 3 最後一句）。
- **證據（read）：**
  - R11：在 cantus 的 loop 上 `await agent.arun()` 時，「synchronous code goes to the caller of the enclosing `run()`」。Terms（`:13`）把 `generate` 算進 synchronous code。
  - W1 無條件地說 `arun()` 下「a new daemon thread for each call」。
  - W3 無條件地說 in-process `generate` 在 `arun()` 下用「one daemon thread per model object」。
  - W7 說 `arun()` 下 `sqlite3` 一定得到 `ProgrammingError`，但依 R11 它會在 caller 執行，能正常運作。
  - ADR-0016 amendment 也無條件地寫「a daemon thread of its own per call」，且只為 MLX 談專用執行緒。W3 則擴及所有 in-process model，包括學生自己的 handle。
- **影響：** 巢狀 `arun()` 配 MLX 時，R11 與 W3 給出不同執行緒，實作者只能擇一。模型載入與 random state 都與執行緒有關。AC-02 與 AC-03 可能各自要求相反的結果。
- **信心：** high（矛盾本身）；medium（實際影響）。

### F5 [P2] 「no Gemma epic」靜默覆寫 ADR-0017 的交付順序

- **位置：** `spec.en.md:202-203`、`:210`；`requirement.md:25`。
- **衝突文件：** `docs/adr/0017-rename-skill-to-tool.md:88-89`（accepted）。第 5 項是 Gemma prompt epic，條件是「only if the prompt-assembly default of 0003 cannot make Gemma run the loop」。
- **證據（read）：** requirement 第一節說「No probe, no Gemma epic」。規格寫「Gemma 3 1B ended 3 of 12 runs as wanted」。它的 Out of Scope、K9 與 ADR 工作都沒有提到 ADR-0017 第 5 項已取消或延後。
- **影響：** 下一個 epic 的 stage 1 要依 ADR-0017 的順序確認位置（該 ADR 的 `## Enforcement`），會讀到一個條件看似成立、但使用者已取消的 epic。
- **信心：** high。

### F6 [P2] K9 在 ticket 中修改 Charter，未走 Charter 規定的途徑

- **位置：** `traceability.md:231`（K9）；`spec.en.md:183`。
- **衝突文件：** `AGENTS.md`，Project Charter 的 Gate 段落：「Change the Charter itself through `/grill-with-docs`.」
- **證據（read）：** K9 要求把 Charter 中兩句標為 deferred，驗收是 AC-20，沒有提到 `/grill-with-docs`，也沒說這是例外。`OPEN-QUESTIONS.md:712-714` 記錄使用者同意「marked as deferred」，所以內容有依據，缺的是途徑。同檔 `:721-723` 並註明改動時機的安排不是使用者的話。
- **影響：** 執行 ticket 的 agent 會違反其中一份文件。
- **信心：** medium。

### F7 [P2] 規格把「The loop」定義為 event loop，與詞彙表及 ADR 的 agent loop 衝突

- **位置：** `traceability.md:11`；`spec.en.md:13`、`:18`、`:85`。
- **衝突文件：** `CONTEXT.md:35-39`（Loop step：「the agent loop is divided into … the loop runs its steps in a fixed order」）；ADR-0015 `:83`。
- **證據（read）：** 規格內兩義並用。`spec.en.md:13`「the loop is synchronous」和 `:18`「The loop becomes asynchronous inside」指 agent loop；`:85`「never runs on the loop」指 event loop。使用者會看到的 T3 寫「no longer calls from its loop」（agent loop），T5 寫「runs on cantus's event loop」。
- **影響：** 頁面與錯誤訊息照抄時，學生會把兩個 loop 混在一起。
- **信心：** high。

### F8 [P2] B9 說「in a row」，與計數規則 N1、N3、N5 不符

- **位置：** `spec.en.md:154` 對 `traceability.md:210`、`:212`、`:214`。
- **證據（read）：** B9 寫「the fourth counted failure of one Tool in a row ends the run」。N1 說「other steps between them or not」。N5 說中間的 body exception 不重設計數。N3 說只有成功會重設。所以不必連續。B9 又說 0.7.3「any value is accepted」，但 N8 說「accepted or a late error」。
- **影響：** K5 要求 guide 依 B 表撰寫，錯誤的說法會進到 guide。
- **信心：** high。

### F9 [P2] 對 requirement 與已 resolved 的 OQ 的偏離沒有交代完整

- **位置：** `spec.en.md:89-103`。
- **證據（read）：**
  1. **再次驗證的範圍**：`requirement.md:139-142` 與 OQ-010 Resolution（`OPEN-QUESTIONS.md:382`）說 `pre_hook` 之後「validated again」。`spec.en.md:96` 改為只驗證變動的值。它有說明理由，但不像另外四個段落標「For the user to confirm / decide」，也沒提 OQ-010 的決議因此過時。
  2. **Pydantic AI**：`requirement.md:161-162` 要求說明與 Pydantic AI 的差異，「the spec says so」。在 `spec.en.md` 與 `traceability.md` 搜尋「Pydantic AI」沒有結果。
  3. **丟棄 roles 是暫時做法**：`requirement.md:118-120` 要求 `generate(str)` 丟棄 roles 一事「documented as temporary」。D2 與頁面清單都沒有這一點。
  4. **OQ-022**：規格說它「is closed by this」，但 `OPEN-QUESTIONS.md:1042` 仍是 open，K 表也沒有更新它的項目。
- **影響：** 使用者不會被問到第 1 點，OQ 與規格會各說各話。
- **信心：** high（第 2 至 4 點）；medium（第 1 點是否需要使用者確認）。

### F10 [P2] K6 與 AC-20 要求每頁程式碼都在 CI 執行，與 ADR-0003 的範圍衝突

- **位置：** `traceability.md:228`（K6）；`spec.en.md:137`、`:168-183`。
- **衝突文件：** `docs/adr/0003-documentation-code-blocks-run-in-ci.md:50-60`（需要 provider key 或 live server 的 block 永久 skip，skip 總數有 ratchet）與 `:61`（zh-tw 頁「compared, not executed」）。
- **證據（read）：** `tests/docs/pages.py:28-44` 的 `IN_SCOPE_PAGES` 不含頁面清單中的 `protocols/identity.md`、`debug.md`、`adapters.md`、`model-providers.md`、`overview.md`、`quickstart.md`、`tui.md`。其中 `quickstart.md` 是 Colab quickstart，`identity.md` 的範例用到未定義的 `m` 與外部的 `SOUL.md`。
- **影響：** 照字面做不到，或必須大量加 skip 並提高 baseline，而規格沒有說要這樣做。
- **信心：** medium（「its code」可以解讀為只指 in-scope 頁面）。

### F11 [P2] 頁面清單漏掉會變成錯誤的既有句子

- **位置：** `spec.en.md:166-183`。
- **違反：** ADR-0003 防止文件漂移的目的；K6 只驗收清單列出的內容。
- **證據（read）：** 0.8.0 之後不再正確、但清單沒點名的句子：
  - `docs/site/core/agent.md:58`：「Call `step()` to get an `Action`」。清單只提到 O7。
  - `docs/site/core/agent.md:74`：數千位數字的回覆會讓 `agent.run` 拋例外。P8 改變了它。
  - `docs/site/cookbook/errors.md:236-246`：預設 prompt「one bare JSON string … no instruction about the output format」。該頁的清單只有兩個新 observation 與 P2、P3。
  - `docs/site/cookbook/errors.md:216`、`:254`：建議用 `outlines`，沒說要裝新的 extra（B11）。
- **影響：** AC-20 通過時，頁面仍可能與程式矛盾。清單有「at least」但沒有完整性檢查。
- **信心：** high。

### F12 [P2] 安裝頁列「Python 3.12」，與 ADR-0019 的推薦版本 3.13 容易衝突，且漏了 `quickstart-agent.md`

- **位置：** `spec.en.md:181`、`:179`。
- **衝突文件：** `docs/adr/0019-python-versions.md:20-24`、`:44`（3.13 is declared and recommended；推薦版本在學期中不變）。
- **證據（read）：** 清單只寫「Python 3.12」，沒說是最低版本、推薦仍為 3.13。現行句子是「Python 3.13 is recommended; 3.10 or newer works … A project that already runs with 3.10 to 3.12 can stay」（`quickstart-desktop.md:9`、`quickstart-providers.md:26`）。同一句也在 `quickstart-agent.md:9`，但該頁那一列只提 `max_retries`、`pre_hook` 與 dicts。K1 只以「install pages」概括。
- **影響：** 可能誤把推薦版本改成 3.12，或留下「3.10 can stay」。
- **信心：** medium。

### F13 [P2] D4 保證「one `system` message」，但 D7 只合併相鄰的訊息

- **位置：** `traceability.md:159`（D4）對 `:162`（D7）。
- **證據（read）：** 學生的 assembler 若回傳 `[user, system]`，`ChatModelAsHandle(chat, system="x")` 會得到 `[system x, user, system]`，不是 D4 說的一則。D4 只寫「without one from the assembler, `x` alone」，沒處理 system 不在開頭的情況。
- **影響：** AC-13 以整份 list 比對，此情況沒有唯一的期望值。
- **信心：** medium。

### F14 [P2] ADR-0016 不設 MLX seed，規格沒有列為對 requirement 的偏離

- **位置：** `docs/adr/0016-async-core-with-sync-run-wrapper.md:108`；`spec.en.md:91-92`、`:180`。
- **衝突文件：** `requirement.md:84`（MLX 專用執行緒「loads the model and seeds its state」）；ADR-0016 原文 `:40-41`。
- **證據（read）：** ADR amendment 寫「cantus sets no seed on it」。requirement 第一節的「What no longer holds」表沒有這一項。規格只在頁面清單提到 `mx.random.seed` 傳不到 `arun()`，沒有說這改變了 requirement，其他偏離則都有說。
- **影響：** 紀錄不完整，行為本身已由 ADR 明訂。
- **信心：** medium。

## 已檢查、沒有發現衝突的項目

- **ADR-0002：** 規格讓 `SystemExit` 與 `KeyboardInterrupt` 通過或在清理後重拋，並明說該 ADR 不變。
- **ADR-0015：** `RunEnd`、`PromptAssembler` 的形狀與建構子，和 section 2 一致。
- **OQ-013：** 同步的 `_dispatch_tool` 覆寫在定義類別時報錯，與決議一致。
- **OQ-011、OQ-019 與 ADR-0016：** channel 頁不動，HTTP 驗證與 hooks 留給 epic 0004，A6 的例外已由 ADR-0016 amendment 說明。
- **ADR-0019：** 最低 3.12、3.14 必過、3.15 可失敗，與 K1、AC-19 一致。
