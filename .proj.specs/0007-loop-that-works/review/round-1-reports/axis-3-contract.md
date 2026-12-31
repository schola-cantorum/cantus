# Epic 0007 第 3 階段對抗式審查：Axis 3（Contract conflict），Round 1

- Packet：commit `da2cfa28`（派工訊息指定）。我只有讀檔工具，無法自行用 Git 確認 HEAD。
- 本報告全部是 *read*，沒有執行任何程式。引用 prototype 輸出時，是「讀到的紀錄」。
- 路徑相對於 repo 根目錄。`spec` 是 `.proj.specs/0007-loop-that-works/spec.en.md`，`trace` 是同資料夾的 `traceability.md`。

## 1. Inputs read

| # | 項目 | 狀態 |
|---|---|---|
| 1 | `spec.en.md` | read |
| 2 | `traceability.md` | read |
| 3 | `requirement.md` | read |
| 4 | `reports/user-questions.md` | read |
| 5 | `reports/README.md`；`prototype/` 的 `patch.py`、`checks.py`、`results-checks.txt`、`surface.py`、`results-surface-prototype.txt`、`results-mlx.txt` | read |
| 6 | `trial-2026-12-31/README.md`、`reading-rule/README.md` | read |
| 7 | `AGENTS.md`、`CONTEXT.md` | read |
| 8 | ADR-0002、0013、0015、0017、0018、0019 與其 amendments | read |
| 9 | `docs/agents/review.md`、`docs/agents/workflow.md` | read |
| 10 | `OPEN-QUESTIONS.md`：OQ-010、OQ-013、OQ-015、OQ-022 | read |
| 11 | `cantus/core/{agent,observation,registry}.py`、`cantus/protocols/{tool,debug,_common}.py`、`cantus/grammar/tool_call.py` | read |
| 12 | `cantus/model/{bridge,chat,loader}.py`、`cantus/model/providers/mlx.py` | read |
| 13 | `cantus/adapters/_remote_tool.py`、`cantus/serve/introspection.py` | read |
| 14 | `tests/test_agent_tools.py`、`tests/legacy/test_dispatch_override_guard.py`、`tests/test_tool.py` | read |
| 15 | `docs/site/core/agent.md`、`docs/site/protocols/{identity,analyzer}.md`、`pyproject.toml`、`.github/workflows/test.yml` | read |

**額外讀的檔案（全文）：**
- ADR-0003、0014、0016；`docs/agents/language.md`
- `cantus/model/factory.py`、`cantus/core/event_stream_persistence.py`；`tests/test_bridge.py`
- `docs/site/protocols/tool.md`、`docs/site/cookbook/errors.md`、`docs/site/model-providers.md`
- `.github/workflows/{cross-platform-install,release}.yml`
- `reports/prototype/results-surface-0.7.3.txt`、`reports/reading-rule/compare.py`、`reports/trial-2026-12-31/trial.py`

**額外讀的檔案（部分段落或搜尋結果）：**
- OQ-004 到 OQ-009、OQ-011、OQ-012；`cantus/serve/app.py`；`cantus/adapters/*`、`cantus/tui/*` 的搜尋結果
- `docs/migrations/MIGRATION_v0.7.2_to_v0.7.3.md`、`CHANGELOG.md`
- `docs/site/protocols/{serve,workflows}.md`；`tests/test_tool_call_grammar.py`、`tests/test_failure_handling.py`
- `.github/workflows/{supply-chain,repo-hygiene,docs}.yml`；2026-12-29 委員會紀錄的搜尋結果

沒有開啟 `review/round-*`，也沒有讀 `.scratch/`。

## 2. Completion status

`complete`。

## 3. Findings

共 20 項：**P0 0 項，P1 4 項，P2 16 項。**

### F1. 0.7.4 的修補計畫，違反已發佈的「0.7.3 之後不再有修補」
- **位置：** `spec:164-168`（Repairs of 0.7.3 while `main` is ahead）；相關 `spec:122`（B1）、`trace:184`（K2）。
- **違反的契約：** 已發佈的 0.7.3 遷移指南、CHANGELOG，以及委員會決議 D9。
- **證據（read）：**
  - `docs/migrations/MIGRATION_v0.7.2_to_v0.7.3.md:641-642`：「A project on 3.10 or 3.11 keeps working with 0.7.3, but **gets no later version of cantus, and that means no later repair either**」。同檔 `:15`、`:634-635`（「no later cantus will ask for them there」）、`:637` 說法一致。
  - `CHANGELOG.md:13`、`:47`：「0.7.3 是支援 Python 3.10 和 3.11 的最後一版」。
  - `OPEN-QUESTIONS.md:718-719`、`:1364`；`_reports/committee-2026-12-29-before-0003/README.md:21`（D9，5：0）；`docs/adr/0020-no-token-over-http-by-default.md:16`。
  - spec 卻寫「A security repair of 0.7.3 therefore gets a branch `release/0.7.x` … Then version 0.7.4」，並用「the Python versions of that branch」（即 3.10 起）跑 CI。它沒有說自己推翻了上述承諾。
- **影響：**
  - 停在 3.10／3.11 的使用者與老師，已被告知不會再有修補。發出 0.7.4 會讓已發佈文件變成錯的。
  - 照承諾不發，這一節就無法執行。
  - 這也不在 U1 到 U6 裡，所以使用者看不到這個改變。
- **信心：** high。**等級：P1。**

### F2. P10 與現有公開函式 `parse_tool_call` 的契約不相容，也與 P8 互相矛盾
- **位置：** `trace:93`（P10），對照 `trace:91`（P8）；AC 04（`spec:106`）。
- **違反的契約：** `cantus.grammar.tool_call.parse_tool_call` 的既有行為、測試與文件。
- **證據（read）：** P10 說「P1 to P9 through `parse_tool_call`：the same objects count；everything else is a `GrammarError`」。兩個 parser 今天接受的物件並不同：

| 回覆 | `Agent._parse_action` | `parse_tool_call` |
|---|---|---|
| 沒有 `thought` | 接受（`agent.py:384`，`data.get("thought","")`） | `GrammarError`（`tool_call.py:162-163`；測試 `test_tool_call_grammar.py:197`） |
| `thought` 不是字串 | 接受，轉成 `str` | `GrammarError`（`tool_call.py:165-166`；測試同檔 `:198`） |
| `args` 不是物件 | 接受，改成 `{}`（`agent.py:449-451`） | `GrammarError`（`tool_call.py:194-195`） |
| `final_answer` 只有空白 | 拒絕，`non_empty_final_answer`（`agent.py:414`） | **接受**，只檢查長度（`tool_call.py:174`） |

  - 最後一列還是文件明寫的行為：`docs/site/cookbook/errors.md:256`，「a length check, not `strip()`」。
  - `checks.py` 的 `reading` 案例沒有這四種輸入，所以 P10 的 *P* 標記沒有涵蓋它們。
- **影響：**
  - 照字面實作 P10，要嘛改 `parse_tool_call`，要嘛改 `_parse_action`。兩者都是破壞性變更，都不在 B1 到 B15，並會弄壞現有測試。
  - 不改的話，AC 04 照字面就不通過。
  - P10 想說的多半只是「外層包裝的讀法相同」，但沒有這樣寫。
- **信心：** high。**等級：P1。**

### F3. 照 B2 的遷移建議改 Tool，同一個 Tool 在 HTTP、匯出到其他框架與 workflows 就會壞
- **位置：** `spec:123`（B2，「`book.title` for `book["title"]`」）、`spec:77`（「HTTP clients, MCP servers：Not touched」）、`trace:121`（V1）、`trace:70`（C13）。
- **違反的契約：** `POST /tools/{name}` 端點與 `expose_as_*` 的既有行為。Charter 第 2 點（`AGENTS.md:54-56`）把 HTTP endpoints 列為 contract surface。
- **證據（read）：**
  - `cantus/serve/app.py:415` 是 `tool_instance.run(**body)`，不經 `validate_args`。`adapters/dspy.py:98` 與 `adapters/huggingface.py:97` 也直接呼叫 Tool。
  - 文件也這樣寫：`docs/site/protocols/tool.md:7`、`docs/site/protocols/serve.md:64`。
  - 在 0.7.3，`book: Book` 經 Agent 收到 dict（`tool.py:112` 的 `model_dump()`），經 HTTP 也收到 dict，所以 `book["title"]` 兩邊都能用。
  - 在 0.8.0，Agent 給 `Book`，HTTP 仍給 dict。把內文改成 `book.title` 之後，HTTP 呼叫會得到 `AttributeError`，也就是 500。
- **影響：**
  - 端點的程式沒動，但同一個 Tool 不再能同時服務兩條路徑，「Not touched」會誤導讀者。
  - B2、「Pages that change」與「Out of Scope」都沒有說出這個後果。C13 只談檢查與 hooks，沒談值的型別。
  - 最少需要在 B2、指南、`tool.md` 與 `serve.md` 說明，並給一個兩邊都能用的寫法。
- **信心：** high。**等級：P1。**

### F4. 第 4 節的列格式，與它自己的保證「名稱不能開新的一行」矛盾
- **位置：** `trace:202-204`（第 5、6、7 列）對 `trace:207`；也對 `spec:75`（「each stands on one line」）。
- **違反的要求：** `trace:207`：「Each JSON text and each `repr` stands on one line, **so that nothing in a Tool's text or name opens a new one**」。
- **證據（read）：**
  - 只有 JSON 文字與 `repr` 會轉成一行。第 5 列的 `<tool>`、第 6 列的 `<tool>`、第 7 列的 `<validator_name>` 都是原樣放入，既不是 JSON 也不是 `repr`。
  - prototype 也是這樣：`patch.py:131`、`:133`、`:138` 只對結果或訊息呼叫 `_one_line`，沒有對名稱呼叫。
  - `Registry` 只要求名稱非空（`cantus/core/registry.py:136`、`:171`），`_RemoteToolBase` 原樣採用遠端名稱（`_remote_tool.py:45`）。匯入的 Tool 名稱在 `spec:76` 被列為「Not trusted」。
- **影響：**
  - 照列實作會違反保證；照保證實作則不符「character by character」的 fixture 規則（AC 05）。實作者必須自己選一邊。
  - 第 4 節列出的 fixture 沒有「名稱含換行」這一種，測試不會發現。
- **信心：** high（矛盾本身）；medium（實際遇到這種名稱的機會）。**等級：P1。**

### F5. `allow_tool` 只能用 subclass 覆寫，與 ADR-0015 的 seam 形式不同，spec 沒有明說
- **位置：** `spec:67`、`spec:84`、`trace:24`。
- **違反的契約：** ADR-0015。
- **證據（read）：**
  - `0015:17-18`：每個 seam 是 `Protocol` 加 default class，傳給 `Agent(...)`，舉的例子就是 `permissions=...`。
  - `0015:73-75`：「Subclass `Agent` and override methods as the only mechanism. Rejected as the primary shape … It remains allowed **on top of the injected defaults**」。這裡沒有可注入的 default。
  - `0015:31`：Tool permissions 的 default 是「Allow every call **and record it**」。
  - Charter `AGENTS.md:52`：「extend it through named seams」。ADR-0015 的清單沒有 `allow_tool`。
  - spec 只說「the permission seam of ADR-0015 can call it as its default」，並承諾「Everything new here stays」（`spec:138`）。
- **影響：**
  - ADR-0017 的 amendment（`0017:103`）與使用者都同意要有集中的檢查，所以這不是重開決定。
  - 沒說出的後果是：`allow_tool` 成為永久契約，將來會與 `permissions=` 並存，而誰先誰後沒有定義。依 review 規則，spec 可以偏離 ADR，但必須說出來。
- **信心：** medium。**等級：P2。**

### F6. AC 10 與 3.7 節宣稱已跑過的範圍，超過證據
- **位置：** `trace:167`（「S1 to S5 are *P* and the same on 0.7.3 (`surface.py`)」）、`spec:112`（「The protocol was run on 0.7.3 and on the prototype … (`surface.py`)」）。
- **違反的要求：** `docs/agents/workflow.md:65-69`（未跑過的 stage-8 surface 要先試跑）；packet 內部一致。
- **證據（read）：**
  - 「the same on 0.7.3」不成立。`results-surface-0.7.3.txt:9-10` 的 `Check` 兩列沒有出現問題，回答 `n` 時 Tool 仍執行；`results-surface-prototype.txt:9-10` 則有詢問，`n` 會擋下。`reports/README.md:20` 自己也說兩者在有 `allow_tool` 時不同。
  - S3 要求 Tool、hook、check、assembler 四處都能用另一個 cell 的 `sqlite3`。`surface.py:63` 只試了 Tool。hook 與 check 在 `checks.py` 的普通直譯器裡跑過，不是 kernel。**assembler 在兩支腳本裡都沒有試過。**
  - S5「without `super()`」與 S6 只在 `checks.py`，不在 kernel。但 AC 10 要求 S2 到 S6 用 kernel。
- **影響：** AC 10 的可行性紀錄比實際範圍大。「在 0.7.3 上再跑一次」對 S3、S4 的 check 部分，也必然得到不同結果，這點沒有寫明。
- **信心：** high。**等級：P2。**

### F7. S7 用 test suite 當證據，與 ADR-0018 不合；它也沒有節首所說的 control
- **位置：** `spec:112`（「the suite for S7」）、`trace:177`（S7 的 Control 欄是空的）、`trace:167`（「Each with a control」）。
- **違反的契約：** `docs/adr/0018-stage-8-runs-the-real-process.md:47-55`（pytest 不算表中 surface 的證據，也不得用 in-process test 取代）與 `:42-45`（每次執行都要記 SHA、`cantus.__file__`、Python 與作業系統）。
- **證據（read）：**
  - 「agent 在 Tool 裡」與「兩個 thread 各跑 `run()`」都屬於「Python API in a script」surface。
  - AC 10 的 vacuity 規則是「the control does not differ from the case」。S7 沒有 control，無法套用。
  - 只有 AC 14（`spec:116`）寫了要記的身分資料，AC 10 與 AC 13 沒有寫。
- **影響：** S7 不是算 stage 5，就是證據不合規。spec 沒有說是哪一種。
- **信心：** medium（AC 10 沒有自稱是 stage 8）。**等級：P2。**

### F8. 「檢查的例外不會到模型」在巢狀 agent 不成立
- **位置：** `spec:79`、`spec:86`；對照 `trace:70`（C13）與 `trace:177`（S7）。
- **違反的要求：** spec 自己的句子「An exception of the check leaves `run()` and does not reach the model, so its text is not sent to a provider」。
- **證據（read）：**
  - C13 說 agent 在 Tool 裡會問自己的檢查。它的例外離開內層 `run()` 之後，就是外層 Tool 的例外。
  - 外層 `_dispatch_tool` 以 `except Exception` 把它包成 `ToolErrorObservation(message="<型別>: <文字>")`（`agent.py:525-529`）。`trace:203` 再把這段文字放進給模型的 prompt。
- **影響：**
  - 機密保證說得太滿，例如檢查裡的資料庫錯誤文字會送到 provider。
  - 內層檢查忘了 `return` 時，T1 也不會停止外層的執行。
- **信心：** high。**等級：P2。**

### F9. T6 會印出 prompt 內容，與「沒有任何文字包含 prompt」矛盾
- **位置：** `trace:46`（T6，「a Message with role `<repr>`」）對 `spec:79`（「No text of this epic holds an argument, a prompt or a key」）。
- **證據（read）：** `Message` 是位置參數 dataclass（`cantus/model/chat.py:46-47`），spec 的範例也用位置參數（`spec:44`）。學生把順序寫反，成為 `Message("Talk like a pirate.", "system")`，T6 就會印出整段文字當作 role。
- **影響：** 保證不正確。可以截短 `repr`，或修改那個句子。
- **信心：** high。**等級：P2。**

### F10. 請使用者確認的那段話（U1），與矩陣的 C18、V5 不一致
- **位置：** `spec:51-65`、`requirement.md:28`（U1）；對照 `trace:75`（C18）、`trace:125`（V5）、`trace:76`（C19）。
- **違反的要求：** 兩份送審檔案應一致。U1 正是因為舊句子不正確才重問。
- **證據（read）：**
  - C18 的情況沒有出現在「What it does not cover」的五點裡，而 `core/agent.md` 只要求寫「the paragraph and the five points」（`spec:146`）。C18 是：檢查在定義之後才設定，或中間類別的 `__init_subclass__` 沒有呼叫 `super()`。
  - 後者會讓站在後面的 mixin 完全不被詢問，也沒有錯誤。`results-checks.txt:34` 的 Tool 照樣執行。
  - 「A value that came from the model is held by nobody else」也過頭：V5 的 `pre_hook` 會收到這些物件本身，C19 的 Pydantic validator 也先執行，兩者都能留下參考。句中只承認「which your `pre_hook` **put in**」，沒有包含「留下來的」。
- **影響：** 使用者會第二次確認一段不完整的話，學生也不會從頁面得知 C18。
- **信心：** high（C18 的遺漏）、medium（後半句）。**等級：P2。**

### F11. 「Soul 是 `system` 訊息的開頭」與 D4 矛盾
- **位置：** `spec:149` 對 `trace:112`（D4）。
- **證據（read）：** 用 `ChatModelAsHandle(chat, system="x")` 時，D4 把 `x` 放在最前面，Soul 在其後。這是文件教的用法（`docs/site/model-providers.md:51`、`identity.md:87`）。
- **影響：** AC 12 要 reviewer 確認的句子，在常見用法下是錯的。
- **信心：** high。**等級：P2。**

### F12. 預設規則與 `Soul` 的「Output format」段落會給出相反的指示，spec 沒有提到
- **位置：** `trace:198`（第 1 列）、`trace:211-218`（規則）。
- **違反的契約：** `Soul` 六段格式的既有介面（`docs/site/protocols/identity.md:34-35`、`:47`）。
- **證據（read）：**
  - 文件的範例 Soul 寫「## Output format：Plain prose with bullet points for lists」。它現在與「exactly one JSON object and nothing else」同在一個 `system` 訊息裡，而且在前面。
  - OQ-015（`OPEN-QUESTIONS.md:676-677`）指出，過去唯一能給格式指示的就是 Soul，所以有些 Soul 可能已自帶格式指示。
  - spec 對 `identity.md` 的要求與 B5 都沒有提到這一點，試驗用的 agent 也沒有 Soul（`trial.py`）。
- **影響：** 照文件寫 Soul 的學生，可能讓本機模型又回到純文字回答。頁面需要說明這一段指的是 `final_answer` 的內容。
- **信心：** medium（模型會怎麼反應沒有測過）。**等級：P2。**

### F13. B14 說 `MLXChatModel` 會警告，但警告只來自 `ChatModelAsHandle`
- **位置：** `spec:135`（「after 1,024, with a warning」）對 `trace:157`（L1）、`trace:115`（D7）。
- **證據（read）：** L1 與 D7 只改 `stop_reason`，由 bridge 發出 T10。`model-providers.md:77` 明寫「The warning comes from `ChatModelAsHandle` only」。直接呼叫 `chat()` 或 `stream()` 的人看不到警告。
- **影響：** K6 會把 B14 抄進 CHANGELOG 與指南，兩處都會不準確。
- **信心：** high。**等級：P2。**

### F14. OQ-015 指定「隨修正處理」的項目，以及會變成錯誤的頁面敘述，沒有列進 spec
- **位置：** `spec:140-156`（頁面清單）、AC 12（`spec:114`）。
- **違反的契約：** OQ-015（`OPEN-QUESTIONS.md:701-707`）；Charter 第 4 點。
- **證據（read）：** 這個 epic 採用了 OQ-015 的候選修法（在 prompt 加格式指示），但以下各處沒有被點名：
  - `Agent.run` docstring 建議 E2B 使用者用 `max_iterations=12`，而 `tests/test_failure_handling.py:282-286` 斷言了它。
  - `_parse_action` 的註解說 grammar 會在 decode 時保證答案非空（`agent.py:412-413`）。
  - `cookbook/errors.md:242`：「`Agent` sends one bare JSON string with … no instruction about the output format」。0.8.0 起是錯的。spec 只要求這一頁寫「the two new observations; P2, P3」。
  - `core/agent.md:74`：把「數字有數千位」列為 `run` 會拋例外的例子，被 P9 與 B10 推翻，也沒有點名。
- **影響：** AC 12 只核對清單上的句子，所以頁面可以通過，同時仍留著錯誤敘述。
- **信心：** high。**等級：P2。**

### F15. 名詞衝突：「The check」有兩個意思，「Dispatch」與 `CONTEXT.md` 不同
- **位置：** `trace:10`、`trace:11`、`trace:204`。
- **違反的契約：** `CONTEXT.md:35-38`（Loop step）。
- **證據（read）：**
  - 第 1 節定義「**The check** = the method `allow_tool`」。第 4 節第 7 列給模型看的文字卻是「`The check <validator_name> failed`」，指的是 `post_hook` 的 validator。
  - `CONTEXT.md` 把「validating arguments」與「dispatching a Tool」列為兩個不同的 loop step。`trace:11` 的 Dispatch 則包含查找、驗證、`pre_hook`、檢查、執行與 `post_hook`。ADR-0017（`:87`）讓 epic 0004 依賴「the dispatch loop step」，所以這個差別會傳下去。
- **影響：** 文件、訊息與後續 epic 的用語會混淆。
- **信心：** high（第一點）、medium（第二點）。**等級：P2。**

### F16. spec 的 AC 表與矩陣的 AC 欄對不上，AC 13 在矩陣裡沒有任何列
- **位置：** `spec:115-116` 對 `trace` 的 AC 欄。
- **違反的要求：** `trace:3`（single source of truth，不一致時先改矩陣）。
- **證據（read）：**
  - AC 13 列出 L1 到 L3、M1、P2，但矩陣中這些列只指向 09、05、04，沒有一列指向 13。
  - AC 14 列出 C1、C2、P4，但 C1、C2 在矩陣只寫 01，只有 P4 寫了 14。
  - AC 13 的門檻（12 題至少 9 題、對照組超過 2 題則無效、模型 revision）只存在 spec。
- **影響：** 由矩陣派生票或測試計畫時，會漏掉真實模型與真實 surface 的驗收。
- **信心：** high。**等級：P2。**

### F17. 規則「N+」在兩份檔案裡定義不同，差異沒有列為偏離
- **位置：** `trace:80`、`trace:86`（P3：「an end marker as text」被拒絕）、`requirement.md:17`；對 `reports/reading-rule/README.md:6-7`。
- **證據（read）：**
  - README 定義 `N` 容許「the model's end marker」，`N_plus_brackets` 是「N, and stray `}` and `]`」，並註明「In the spec since round 1」。`compare.py:14`、`:20` 也先切掉 end marker。
  - 現在的規則拒絕它，理由是「the end marker of a model never reaches this rule, because the model stops there (L3)」。但 L3 只管 `MLXChatModel`；L4 的情況、學生自己的 handle 與其他本機 server 不受它保證。`spec:175` 也承認 Gemma 3 沒有驗證。
  - `trial.py` 的 `read()` 同樣稱為 N+，卻不切 end marker。所以同一個名稱在證據裡有兩種定義。
- **影響：** `requirement.md` 說使用者決定的是「N+」，讀者無法判斷是哪一個版本。「never reaches」的說法也比證據強。需要註明差異，或把那句限定在 `MLXChatModel`。
- **信心：** medium。**等級：P2。**

### F18. 0.7.4 的步驟順序，與 ADR-0013 相反
- **位置：** `spec:167`：「Then version 0.7.4, the tag on that branch, the gate of ADR-0013 …」。
- **違反的契約：** `docs/adr/0013-release-gate.md:26-28`：「checks the four items **before creating the release tag** … does not tag or publish until the maintainer approves」。
- **證據（read）：** spec 的列舉把 tag 放在 gate 前面，接在「Then」之後，會被讀成順序。
- **影響：** 緊急修補時照做，會在 gate 通過前就打 tag。
- **信心：** medium（可能只是列舉，不是順序）。**等級：P2。**

### F19. 有些行為改變寫在矩陣，卻沒有進破壞性變更表
- **位置：** `spec:118-136`；`trace:127`（V7）、`trace:131`（V11）、`trace:50`（T10）；另見 `cantus/serve/introspection.py:379-382`。
- **違反的契約：** Charter `AGENTS.md:54-56`（契約改變要有 CHANGELOG 與指南）。K6（`trace:188`）只涵蓋 B 表與新名稱。
- **證據（read）：**
  - V7：錯誤訊息「as in 0.7.3 **but for the words**」。
  - V11：匯入的 Tool 原地修改參數時，stream 的內容不再跟著變。
  - T10：既有 `UserWarning` 的文字變長，用全文比對的 filter 會失效。
  - introspection：`ToolArgumentsErrorObservation` 是子類別，`_summarize_event` 會輸出「`ToolErrorObservation tool=…`」，同一步的 `type` 卻是新名稱。文件 `serve.md:491` 沒有提到。這只影響自行把 agent 的 stream 交給 `SessionTracker` 的人，因為 HTTP dispatch 不會產生這種事件。
- **影響：** 使用者看不到這些小改變，introspection 的兩個欄位也會互相不一致。
- **信心：** high（前三點）、low（introspection 的實際影響）。**等級：P2。**

### F20. spec 沒有說它解決或移交了哪些 open questions
- **位置：** spec 全文；只有 OQ-004、011、015、022 被提到。
- **違反的契約：** OQ-010（`OPEN-QUESTIONS.md:400-408`）與 OQ-013（`:532-534`）。
- **證據（read）：**
  - OQ-010 的三個選擇，這個 epic 都給了答案：`max_retries` 生效、`pre_hook` 的回傳值不驗證、Tool 收到物件。spec 沒有提到 OQ-010，它的狀態仍是「open」並指向 async-core epic。
  - OQ-013 要求在迴圈改變時決定 `_dispatch_tool` 與 `_dispatch_skill` guard 的去向，並更新 guard 的訊息。spec 只說 `_dispatch_tool` 不變、0.9.0 會改，沒有提到 `_dispatch_skill` guard 是否保留。
  - ADR-0017（`:108`）說 ADR-0015 可在 0007 落地第一個 seam 時改為 accepted。沒有任何一列負責這件事。
- **影響：** epic 0003 的 stage 1 會讀到過時的問題，可能重新決定已經定案的事。
- **信心：** medium。**等級：P2。**

## 4. 檢查過、沒有發現衝突的部分

- **ADR-0002：** 檢查的例外原樣傳出（含 `KeyboardInterrupt`、`SystemExit`），與 guard 的規則相容。
- **ADR-0015 的 2026-12-31 amendment：** `prompt_assembler=`、`PromptAssembler`、`DefaultPromptAssembler`、`PromptContext` 與 `list[Message]` 名稱一致；`max_retries` 以終止 observation 結束也一致。
- **ADR-0016 與 ADR-0017 的 amendment：** 範圍、版本與順序一致。
- **ADR-0019：** 最低 3.12、建議 3.13、`outlines` 獨立 extra 並提高下限，都一致。
- **`CONTEXT.md` 的 Prompt assembler、Tool、Registry：** 用法一致。
- **Charter 對 Gemma 與 Colab 的要求：** spec 明說延後（`spec:172`、K8），不是默默推翻。
- **使用者決定的偏離：** U1 到 U6 都有列出。本報告只針對沒有列出的後果。
