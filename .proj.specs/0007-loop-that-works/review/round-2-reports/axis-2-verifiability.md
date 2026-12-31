# Stage 3 對抗式審查：epic 0007，軸 2（Verifiability），round 2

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
| 8 | ADR-0002、0013、0015、0017、0018、0019（含 amendments） | read |
| 9 | `docs/agents/review.md`、`docs/agents/workflow.md` | read |
| 10 | `.proj.specs/OPEN-QUESTIONS.md`（OQ-010、013、015、022） | read |
| 11 | `cantus/core/{agent,observation,registry}.py`、`cantus/protocols/{tool,debug,_common}.py`、`cantus/grammar/tool_call.py` | read |
| 12 | `cantus/model/{bridge,chat,loader}.py`、`cantus/model/providers/mlx.py` | read |
| 13 | `cantus/adapters/_remote_tool.py`、`cantus/serve/introspection.py` | read |
| 14 | `tests/test_agent_tools.py`、`tests/legacy/test_dispatch_override_guard.py`、`tests/test_tool.py` | read |
| 15 | `docs/site/core/agent.md`、`docs/site/protocols/{identity,analyzer}.md`、`pyproject.toml`、`.github/workflows/test.yml` | read |

**額外讀取：**
- `reports/prototype/` 的 `mlxcheck.py`、`patch_mlx.py`、`repairs.py`、`bodyguard.py`、`v2.py`、`carry.py`，以及 `results-{surface-0.7.3,repairs-prototype,repairs-0.7.3,bodyguard,carry}.txt`
- `reports/trial-2026-12-31/` 的 `trial.py`、`results-{control,new-256,new-1024}.txt`
- `docs/agents/runtime.md`、`docs/site/cookbook/errors.md`、`tests/docs/runner.py`（前 420 行）
- 用 Grep 查過的部分內容：`llms.txt`、`docs/site/**`、`notebooks/`、`.github/workflows/`、`cantus/serve/app.py`、`cantus/workflows/`、`tests/providers/test_mlx_adapter.py`、含 Python 版本字樣的檔案

**版本證據：** 工作樹的 HEAD 指向 `specs/0007-loop-that-works`，reflog 有 `226d3ef3…` 這個 commit（*read*）。我沒有 Git 工具，無法確認工作樹沒有未 commit 的變更。

**隔離揭露：** 沒有開啟 `review/round-*.md` 與 `review/round-*-reports/`，只在 Glob 結果看到檔名。host 自動載入了 CLAUDE.md、AGENTS.md 與記憶索引；下列 findings 都不以它們為證據。

## 2. Completion status

`complete`。派工沒有給 clone，所以我沒有執行任何東西，下列對程式行為的陳述都是 *read*。引用 `results-*.txt` 時，指「讀到別人執行的輸出」。

## 3. Findings

共 19 項：P0 0 項，P1 9 項，P2 10 項。AC 裡沒有「appropriately／reasonably／as needed／where possible」這類字；最接近的是第 1 項的「far deeper」。

### P1

**1. V16 的「Far deeper ones」沒有數值，而且照字面與既有輸出矛盾**
- **位置：** `traceability.md:152`（V16）、AC-07；相關 `traceability.md:101`（P9）。
- **違反：** 通過條件依賴 spec 沒有固定的值；AC 要求「each row holds as written」（`spec.en.md:117`）。
- **證據（*read*）：**
  - V16 說 300 層會執行，「Far deeper ones are a failed validation」，但沒有說多深。
  - `results-checks.txt:71-76`（Python 3.13）：600 層仍執行；2000 層是 `ToolArgumentsErrorObservation`；50000 層是 `ValidationErrorObservation`，也就是在讀取時就被拒絕，不是 failed validation。`:167-169` 同樣。
  - `reports/README.md:18`：3.12 與 3.13 相同，只有 3.14 在驗證時才拒絕 50,000 層。
- **影響：** 測 2,000 層會過，測 50,000 層在 3.12／3.13 會失敗、在 3.14 會過。兩種結果的類別不同，是否計入 `max_retries` 也不同（N1 對 N5）。
- **建議：** 寫明測試深度，並說明再往上可能是哪兩種 observation。
- **信心：** high。**要求等級：P1**（一句話可修；若把「far deeper」視同不可判定用語，則會落到 P0 規則）。

**2. AC-10 的 vacuity 規則使它自己要求的 0.7.3 執行必然無效**
- **位置：** `spec.en.md:130`（AC-10）、`traceability.md:197`（S4）、`:190`。
- **違反：** criterion 要正確陳述 vacuity rule（prompt 軸 2；`workflow.md:65-69`）。
- **證據（*read*）：**
  - AC-10 要求「once more on 0.7.3」，同時規定「Vacuous … when a question of S4 or S5 did not appear」以及「when a control shows what its case shows」。
  - `results-surface-0.7.3.txt:21-23`：`Check, answer y`／`Check, answer n` 都沒有 `[asked …]`，結果與控制組 `Agent, no check` 完全相同，兩條 vacuity 條件都成立。
  - `traceability.md:190` 有說 0.7.3「there no check is asked」，但 AC-10 的 vacuity 句沒有例外。
- **影響：** 照字面判，baseline 執行永遠是 vacuous，AC-10 無法通過；不照字面判就需要解讀。
- **建議：** vacuity 只套用在 finished code，或寫明 0.7.3 的 S4-check 預期「沒有問題出現」。
- **信心：** high。**要求等級：P1**

**3. S6 三個情形有兩個不在 AC-10 指定的腳本裡，「在 0.7.3 與 prototype 都跑過」沒有證據**
- **位置：** `spec.en.md:130`、`traceability.md:190`、`:199`（S6）。
- **違反：** stage-8 protocol 必須在 baseline 或 prototype 跑過一次。
- **證據（*read*）：**
  - S6 列出 `step` overridden、`_parse_action` overridden、`step(state)` called。`surface.py:41-42,78` 只有 `OwnStep` 覆寫 `step`；`_parse_action` 在 `surface.py` 沒有任何命中（Grep），也沒有直接呼叫 `step(state)`。
  - `_parse_action` 的覆寫只在 `checks.py:401-403`。該檔第 11 行匯入 `MaxRetriesObservation`，在 0.7.3 會匯入失敗，所以沒有 0.7.3 的結果。
  - `traceability.md:190` 卻宣稱「All are *P* on 0.7.3 and on the prototype with the same result」。
- **影響：** 用指定腳本做 AC-10 時，S6 的兩個情形和它們的 control 不會被執行，紀錄卻可能寫成通過。
- **信心：** high。**要求等級：P1**

**4. AC-13：試驗腳本保存回覆的方式會讓 finished code 改走另一條投遞路徑；完整 protocol 也沒在 prototype 跑過**
- **位置：** `spec.en.md:133`（AC-13）；`traceability.md:123`（D3）；`trial.py:68-77`。
- **違反：** 量測方法沒有固定；stage-8 protocol 未試跑。
- **證據（*read*）：**
  - AC-13 要「`Agent.run` with its defaults」、「Full replies are kept」，並以 `trial.py` 的 test 判定，但沒說如何保存回覆。
  - `trial.py` 唯一經過 `Agent.run` 的路徑（`control`，`:69-71`）定義 `class Saved(ChatModelAsHandle)`，只覆寫 `generate`。
  - 依 D3，下層類別覆寫 `generate` 時 agent 用 `generate`；依 D2，此時內容合併成一段文字、角色丟掉。所以照抄這個腳本，量到的是沒有 `system` 角色的單一文字，不是 M1／D1 的預設路徑，紀錄上也看不出來。
  - `new` 路徑（`:72-77`）自己組訊息、自己跑迴圈，沒有用 `Agent.run`。`carry.py` 只證明「讀法」與「prompt 文字」相同。AC-10 和 AC-14 都寫了在哪裡跑過，AC-13 沒有寫。
- **影響：** 發佈前最重要的真模型驗收，可能通過或失敗在錯的路徑上。
- **建議：** 寫明在 `ChatModel.chat` 這一層保存回覆，並把「模型收到的第一則訊息是 `system`」列入 vacuity。
- **信心：** high（D3 的效果是照規格文字推得，未執行）。**要求等級：P1**

**5. AC-09 指定的 `mlxcheck.py` 沒有 L7，量的也不是 L2 說的數字，且沒有固定版本**
- **位置：** `spec.en.md:129`（AC-09）；`traceability.md:181`（L2）、`:184`（L5）、`:186`（L7）。
- **違反：** 通過條件依賴 spec 沒固定的值；protocol 未跑過；沒有 vacuity rule。
- **證據（*read*）：**
  - AC-09 說「L7 is run there」。`verbose` 在 `reports/prototype/` 沒有任何命中；L7 沒有 *P*，「`TypeError` from `mlx-lm`」沒有執行紀錄。
  - L2 說 1,024 個新 token，「counted as `mlx-lm` counts `generation_tokens`」。腳本印的是 `c._model.i`，即 scripted model 逐 token 前向的次數（`mlxcheck.py:14,25-27`）。輸出是 1025／9／17（`results-mlx.txt:5-7`），對應上限 1024／8／16。照字面比對，每一項都多 1。
  - L5 後半（文字剛好填滿上限、下一個才是 end token）不在腳本裡，`:28` 只測 end token 是最後一個。
  - AC-09 只說「the real `mlx-lm`」，沒有版本、沒有 tokenizer 的 revision；`pyproject.toml:241` 允許 `mlx-lm>=0.31,<1`。
  - 腳本只印值，沒有判定。AC 也沒說哪種結果算 vacuous，例如模型自己的 end token 清單已含該標記時，L3 什麼也沒證明。
- **影響：** 照寫的方式執行，L7 不會被驗證，L2 會被判成失敗或靠解讀過關。
- **信心：** high。**要求等級：P1**

**6. 訊息全文比對，但 `<Class>` 在 T2、T4、T5、T11 指哪個類別沒有定義**
- **位置：** `traceability.md:18`、`:40`、`:45`、`:47-48`、`:55`；AC-01、02、05。
- **違反：** 「The rows are checked for the whole text」，但文字中的變數沒有固定。
- **證據（*read*）：**
  - 第 18 行只說 `<Class>` 是 `__name__`；只有 T1 說明是哪個類別。
  - 例：`class M: async def allow_tool…`；`class A(M, Agent)`。T2 該寫 `M` 還是 `A`？C5 說「in a class that the agent's class consists of」，兩者都說得通。
  - prototype 的做法不一致：T2、T11 用定義它的類別（`patch.py:361,370` 的 `c.__name__`）；T5 用新類別（`:358` 的 `cls.__name__`）；T4 與 M10 用執行中 agent 的類別（`:383,482`）。
  - M10 把 `_build_prompt` 設在 `Agent` 上而 agent 是子類別時，T5 也有兩種讀法。
- **影響：** 兩個都符合規格的實作會有不同文字，測試只會照其中一個寫；mixin 正是學生最需要看到正確名稱的情形。
- **信心：** high。**要求等級：P1**

**7. AC-12「No page holds a sentence that this epic makes false」是沒有邊界的全稱否定句**
- **位置：** `spec.en.md:132`（AC-12）、`:160-178`。
- **違反：** 必須能不靠解讀就判 pass／fail。
- **證據（*read*）：**
  - AC 自己說「the list names those known」，也就是清單不完整；它沒有說如何找其餘的句子（搜尋詞、檔案範圍、由誰讀），所以無法判定何時做完。
  - 已找到清單沒點名的句子：`llms.txt:153`「The default prompt does not state this shape」，本 epic 之後為假。`llms.txt` 只因 Python 版本列在 K1。
  - `docs/site/core/agent.md:22`（handle 的介面只有 `generate`）與 `:26`（`step` 建一個 prompt 交給模型）是否算「false」則要靠解讀。
  - 「page」是否含 README、`llms.txt`、docstring 也沒定義。
- **影響：** reviewer 可以永遠判過，或永遠找得到反例。
- **建議：** 改成固定的搜尋詞與檔案範圍，每個命中都有處置。
- **信心：** high。**要求等級：P1**

**8. AC-11 的搜尋規則與 K1 的「History stays」互斥，檔案集合也不封閉**
- **位置：** `spec.en.md:131`（AC-11）、`traceability.md:206`（K1）。
- **違反：** 通過條件要靠解讀。
- **證據（*read*）：**
  - AC-11：「no hit for `3.10` or `3.11` stays but in a sentence about 0.7.3」。K1：「History stays」。
  - K1 範圍內與 0.7.3 無關的命中：`.github/workflows/test.yml:130`（python.org 的 3.10.11 量測紀錄）；`AGENTS.md:193`（`verify-project.py` 要 3.11 以上）。
  - 「the tests that name them」的 them 是 CI job 還是 Python 版本不清楚。若是版本，則含 `tests/tui/test_client_answers.py:482-484`、`tests/tui/test_crash_report.py:929`、`tests/tui/test_which_server.py:696`、`tests/providers/test_real_sdks.py:375`、`tests/docs/test_page_runner.py:654`、`tests/test_lowest_versions.py:59` 等。
  - `tests/serve/channels/test_ed25519.py:186` 斷言 docstring 含「CPython 3.10」。那個 docstring 在 `cantus/serve/channels/_ed25519.py:20-23`，不在 K1 名單，所以改測試會要求改一個沒列出的檔案。
- **影響：** 照字面搜尋一定失敗，或要逐一判斷哪些算歷史。
- **信心：** high（矛盾）／medium（測試檔範圍）。**要求等級：P1**

**9. E1、C13、V14 點名了 `cantus serve` 與 TUI，卻沒有 stage-8 protocol、vacuity rule 或試跑**
- **位置：** `traceability.md:156`（E1）、`:76`（C13）、`:150`（V14）；`spec.en.md:123,127-128`（AC-03、07、08，其中 AC-08 的 Criterion 空白）。
- **違反：** ADR-0018 第 74-75 行（criterion 點名表中 surface 的票都要跑真實程序）與第 47-55 行（in-process 測試不能代替）；`workflow.md:65-69`（沒跑過的 surface 在 spec 凍結前要試跑）。
- **證據（*read*）：**
  - 規格只把 AC-10、AC-13、AC-14 寫成真實 surface。E1 的 surface 是 `GET /introspection/workflows/{run_id}` 與 `cantus tui`，兩者都在 ADR-0018 的表內。
  - E1 沒有 *P*。`patch.py:229` 改了 introspection，但 prototype 腳本沒有一個呼叫它。V14 的 *P* 只限「for a direct call」；C13 沒有 *P*。
  - E1 的 stream 要由 host code 交給 introspection（`spec.en.md:92`）。`app.py:408-432` 只記錄 HTTP 呼叫 Tool 的 run，所以需要一支自訂 host 程式，規格沒有描述。
- **影響：** 到 stage 8 才會發現沒有 harness，或以 `TestClient` 代替而違反 ADR-0018。
- **建議：** 寫明 protocol 並試跑一次，或在規格明說這幾列由 CI 判定並說明為何不算 surface。
- **信心：** medium-high。**要求等級：P1**

### P2

**10. V5 的「unchanged」與「reading changes nothing」沒有定義比較方式**
- **位置：** `traceability.md:141`、AC-07。**違反：** 判定條件未固定。
- **證據（*read*）：** AC-01 定義了「same object」是 `is`，V5 的「unchanged, compared with…」沒有定義。prototype 的 `_same` 是「同一物件，或最外層 type 相同且 `==`」（`patch.py:278-282`）。所以 hook 把 `[1]` 改成 `[True]` 時算沒改，`Any` 或 `list[Any]` 參數的 Tool 收到 `[1]`；最外層 `1` 改成 `True` 則算有改。純 `==` 的實作在後者會不同。`nan` 或 `__eq__` 會拋例外的物件也沒說。
- **影響：** hook 的修改可能無聲消失，而測試無法判定對錯。
- **信心：** medium。**要求等級：P2**（若認為這是可觀察的契約，可升 P1）

**11. AC-07 指定的腳本沒有涵蓋它點名的 V4、V9**
- **位置：** `spec.en.md:127`；`traceability.md:140,145`。**違反：** protocol 與列不對應。
- **證據（*read*）：**
  - AC-07 說 V9 由 `repairs.py` 的 `==` 段落在兩版印出相同內容。V9 有三種：自訂 `validate_args`、匯入的 Tool、Registry 裡不是 `Tool` 的物件。`==` 段落只有第一種（`repairs.py:38-47`）；匯入的 Tool 只在 `##` 段落以沒有 hook 的 `Remote` 出現（`:84-87`）；第三種在所讀腳本中都沒有。
  - V4 要求八種 guard 寫在 `pre_hook` 仍會擋下。`bodyguard.py:16-19` 把 guard 寫在 Tool 內；`reports/README.md:32` 說紅隊自己的腳本重跑過，但那些腳本與輸出不在 `reports/prototype/`。
- **影響：** 這兩列的 *P* 無法從 packet 重現。
- **信心：** high。**要求等級：P2**

**12. AC-10 的試跑紀錄缺 AC-10 自己要求的身分欄位**
- **位置：** `spec.en.md:130`；`results-surface-*.txt`。**違反：** ADR-0018 第 42-45 行、AC-10「The record names commit, `cantus.__file__`, Python and system」。
- **證據（*read*）：** `surface.py` 沒有印這四項，兩份結果檔也都沒有。`reports/README.md:14` 說 prototype 是改過的 checkout，沒有說裝成 wheel。AC-10 沒有要求原始碼樹不可匯入，只有 ADR 有。
- **影響：** 直接照用腳本會產生不合格的紀錄；若 kernel 匯入到 checkout，看不出來。
- **信心：** high（缺欄位）／medium（影響）。**要求等級：P2**

**13. AC-14 的 kernel 部分沒試跑，「as printed」與「the file is deleted」不夠明確**
- **位置：** `spec.en.md:134`、`:32-41`。**違反：** surface 須試跑；通過條件要明確。
- **證據（*read*）：**
  - AC-14 要在終端機與 Jupyter kernel 各跑一次，並說只在終端機跑過。`surface.py` 的 kernel 路徑用另一個類別 `Check`，不是 `Careful`，也沒有 fence 回覆與第一行的 `assert`。
  - 範例用到未定義的 `Agent`、`model`、`find_book`、`delete_file`，必須另加前置程式，「as printed」的邊界沒說。
  - prototype 的 `delete_file` 只是寫進 list（`surface.py:103-107`），AC 說的是「the file is deleted」。
- **影響：** 是否要真的刪檔、可以加哪些程式，要靠解讀。
- **信心：** high。**要求等級：P2**

**14. K7「code that is new on a page runs in CI」對 `Careful` 可能空轉**
- **位置：** `traceability.md:212`（K7）、AC-12；`tests/docs/runner.py:83-90,324-332`。**違反：** 沒有 vacuity rule。
- **證據（*read*）：** 頁面 runner 的 `cantus_docs_model()` 每次都回 final answer，所以以它執行 `Careful` 時 `allow_tool` 不會被呼叫，測試照樣通過。若改用會呼叫 Tool 的 scripted model，runner 沒有提供 stdin，`input()` 應會失敗（推論，未執行）。
- **影響：** 最重要的範例在 CI 變綠，卻沒有證明它會問。
- **信心：** medium-high。**要求等級：P2**

**15. K2 沒有試跑紀錄**
- **位置：** `traceability.md:207`（K2）、AC-11；`spec.en.md:43`。**違反：** 沒跑過的 surface 須在凍結前試跑（`workflow.md:65-69`）。
- **證據（*read*）：** K2 說「by its own script」，但在 `reports/` 搜尋 `pip install`、`index-url`、`find-links` 沒有命中。「`pip` takes 0.7.3 on 3.11」與「`dev` version, which `pip` passes over」沒有 *run*／*read* 標記。`spec.en.md:43` 句尾的 (*run*) 沒說明是否也涵蓋 pip 那一半。
- **影響：** 「3.10／3.11 的學生會拿到不問 `allow_tool` 的 0.7.3」這個安全理由有一半沒有證據。
- **信心：** high。**要求等級：P2**

**16. K9、K5、K1 有三處沒有可判定的預期**
- **位置：** `traceability.md:214`、`:210`、`:206`；AC-11、12。
- **證據（*read*）：**
  - K9 的 Item 列了 OQ-022，Expected 沒有提到它；「the first two」只有 OQ-010 與 OQ-013。
  - K5「`0.8.0.dev0` from the first merge of this epic on」沒有終點。發佈 commit 必須是 0.8.0，在 epic 結束與發佈時判定會不同。
  - K1「the README's sentence on 3.14 follows one `pip install`」要做一次安裝才知道句子，但 AC-11 列的判定手段（metadata、搜尋、K2 腳本、CI）沒有這一次安裝，也沒說兩種結果各寫什麼。
- **信心：** high。**要求等級：P2**

**17. P11 要求「on Linux and macOS, on each Python that CI tests」，但沒有 job 能判定 macOS**
- **位置：** `traceability.md:103`（P11）、AC-04。**違反：** 判定手段不存在。
- **證據（*read*）：** `test.yml` 的 `test` job 只跑 `ubuntu-latest`；macOS 的 `memory` job 只有兩個 Python 版本，且只跑 `tests/tui/test_client_answers.py -k memory`（`:133-140,178`）。3.15 允許失敗，P11 是否包含它沒說。AC-04 也沒說 macOS 由誰、在哪些版本跑；*P* 是三個輸入合計量測（`checks.py:350`）。
- **影響：** macOS 部分可能沒人驗證而被記成通過。
- **信心：** high。**要求等級：P2**

**18. C4、A2 與第 4 節有開放或無法比對的條件**
- **位置：** `traceability.md:67`、`:154`、`:251`；AC-01、05、08。
- **證據（*read*）：**
  - C4「that exception out of `run()`, the same object」包含簽章錯誤的 `TypeError` 和無限 `self.run()` 的 `RecursionError`。這兩個例外由 Python 產生，測試沒有可以用 `is` 比對的原物件。
  - A2「one that cannot be recognised before, **such as** a `def` that returns a coroutine」是開放清單。回傳 async generator、Future 或其他 awaitable 算不算沒說；prototype 只認 `inspect.iscoroutine`（`patch.py:326-330`），其餘會算成功。C3 對檢查函式則明寫「another awaitable」。
  - 第 4 節「where an older Pydantic orders it differently, the test compares the parsed JSON」沒說何時才能用較鬆的比對，測試可以永遠用鬆的那一種，AC-05 的「character by character」就落空。
- **信心：** medium-high。**要求等級：P2**

**19. AC-13 的環境未固定、未達標時的狀態不明、數字的時序有循環**
- **位置：** `spec.en.md:133`、`:162`、`:175`。
- **證據（*read*）：**
  - 模型 revision 固定，但 `mlx-lm`、`mlx`、Python 只要求記錄，不要求等於試驗時的 0.32.2；換版可能改變 greedy 輸出。
  - 「A run that misses the mark is not repeated: it goes to the user」沒說 AC 此時是 fail 還是待決，也沒說 vacuous 之後可否重跑（`workflow.md:265` 說要重跑）。
  - `model-providers.md` 要寫「the number of AC-13」，沒說是哪一個數字（1-12、13-16 或兩者）。又規定頁面跟著改變行為的票走（`:162`），但該數字要 finished code 完成後才有。
- **影響：** 事後需要解讀；頁面票無法在合入時滿足 AC-12。
- **信心：** medium。**要求等級：P2**

### 查過、沒有問題的部分

- 「As in 0.7.3」有可執行的定義（`traceability.md:4`），我不視為模糊用語。
- AC-13、AC-14 有 control 與 vacuity rule；0.7.3 的 control 確實低於門檻（0/16，`results-control.txt`）。
- 標 *lets through* 的列都有具體的不良輸入可測。
- N1 至 N8、P1 至 P9、D1 至 D9 的預期可以直接寫成斷言。
