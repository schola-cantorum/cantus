# Stage 3 對抗式審查：軸 2（Verifiability），Round 1，packet `da2cfa28`

我只有讀檔工具，沒有執行任何程式。以下對程式行為的敘述全部是 *read*。引用 `reports/` 的結果，是讀別人留下的輸出，我沒有重跑。checkout 的 commit 由派工訊息給定，我無法自行用 Git 核對。

## 1. Inputs read

| 項 | 狀態 |
|---|---|
| 1 `spec.en.md` | read |
| 2 `traceability.md` | read |
| 3 `requirement.md` | read |
| 4 `reports/user-questions.md` | read |
| 5 `reports/README.md`、`prototype/patch.py`、`checks.py`、`results-checks.txt`、`surface.py`、`results-surface-prototype.txt`、`results-mlx.txt` | read |
| 6 `trial-2026-12-31/README.md`、`reading-rule/README.md` | read |
| 7 `AGENTS.md`、`CONTEXT.md` | read |
| 8 ADR 0002、0013、0015、0017、0018、0019（含 amendments） | read |
| 9 `docs/agents/review.md`、`workflow.md` | read |
| 10 OQ-010、OQ-013、OQ-022 | read |
| 10 OQ-015 | read 到 `OPEN-QUESTIONS.md:730`，「Choices still open」之後的尾段沒讀，不影響本軸 |
| 11 `cantus/core/` 三檔、`cantus/protocols/` 三檔、`cantus/grammar/tool_call.py` | read |
| 12 `bridge.py`、`chat.py`、`loader.py`、`providers/mlx.py` | read |
| 13 `_remote_tool.py`、`serve/introspection.py` | read |
| 14 三個測試檔 | read |
| 15 三個頁面、`pyproject.toml`、`test.yml` | read |

**額外讀的檔案**
- 全檔：`docs/agents/runtime.md`；`prototype/` 的 `mlxcheck.py`、`patch_mlx.py`、`carry.py`、`v2.py`、`results-carry.txt`、`results-surface-0.7.3.txt`；`trial-2026-12-31/` 的 `trial.py`、`endtoken.py`、`results-control.txt`、`results-new-1024.txt`、`results-endtoken.txt`；`cantus/adapters/mcp.py`、`mcp_server.py`；`tests/providers/test_mlx_adapter.py`；`.github/workflows/cross-platform-install.yml`、`supply-chain.yml`。
- 部分：ADR-0016 第 66 到 78 行、`tests/docs/runner.py`、`tests/adapters/test_mcp_server.py`。
- 只用 grep 看：其他頁面、notebooks、`llms.txt`、`scripts/`、`tests/`。

沒有開啟 `review/round-*`，也沒有讀 `.scratch/` 下的內容。

## 2. Completion status

**complete**。

## 3. Findings

共 19 條：**P0 0 條，P1 9 條，P2 10 條**。AC 裡沒有「appropriately／reasonably／where possible」這類字（grep `spec.en.md` 與 `traceability.md` 無命中）。

### P1

**1. AC-10 說 protocol 已跑過，但 `surface.py` 沒有涵蓋 S6、S7，S3 只涵蓋一部分；S7 也沒有 control**
- 位置：`spec.en.md:112`；`traceability.md:167`、`:173`、`:176`、`:177`。
- 違反：`workflow.md:65-69`（沒跑過的 stage-8 surface 要先做 probe，且要有 control）；`traceability.md:167` 自己寫「Each with a control」。
- 證據（read）：
  - AC-10 寫「The protocol was run on 0.7.3 and on the prototype … (`surface.py`)」，範圍是 S1 到 S7。
  - `surface.py:61-68` 的 kernel 部分只有 sqlite3 在 Tool 裡、`input()`、`_dispatch_tool` override、`allow_tool` 與停止鈕，沒有任何 `step` override，所以 S6 沒在 kernel 跑過。
  - S3 要求 Tool、hook、check、assembler 四處，`surface.py` 只跑 Tool。`checks.py:260-267` 的 check 真的用了連線，但 `pre_hook` 只記錄 thread id，沒碰連線。assembler 用連線的情況，兩支腳本都沒有。`traceability.md:167` 卻標「S1 to S5 are *P*」。
  - S7 的 Control 欄是空的。AC-10 的 vacuity 規則是「control 與 case 沒有差別」，所以對 S7 無法套用。S7 的 Expected 只有「the results of 0.7.3」，沒說 `run()` 從兩個 thread 跑時比較什麼。
  - S7 用「the suite」判定，但 ADR-0018:47-49 說 pytest 不算 stage-8 證據。
  - AC-10 要求「once more on 0.7.3」，但 S3 的 check 與 assembler、S4 的 check 在 0.7.3 不存在。`results-surface-0.7.3.txt:9-10` 顯示答 `n` 時 Tool 照跑。spec 沒寫這幾格在 0.7.3 的期望值，也與 `:167`「the same on 0.7.3」矛盾。
  - S5「with `super()`」且答 `y` 時，observation 與 control 相同（`results-surface-prototype.txt:7`、`:11`），照字面會被判成 vacuous。
- 影響：stage 8 的執行者會以為 protocol 已驗證可行，S6、S7 和 S3 的一部分其實沒有可執行的判準。
- 信心 high，建議 P1。

**2. AC-14 沒有 vacuity 規則，它的 protocol 也沒跑過**
- 位置：`spec.en.md:116`。
- 違反：`workflow.md:65-69`、`review.md:88-89`。
- 證據（read）：
  - AC-14 要求「a script with a terminal」和 Jupyter kernel 兩個 surface，模型回覆是 P4 的 fenced object。
  - `surface.py:75-80` 的 script 模式只測 Ctrl-C，stdout 是 PIPE，從未回答 `input()`，也沒有 pty。
  - kernel 部分的 scripted model 回的是裸 JSON（`surface.py:8`），不是 P4 的 fence。
  - AC-10 和 AC-13 都寫了 vacuity，AC-14 沒寫，也沒寫 Python 版本要求（只說要記錄）。「不執行」要怎麼判定也沒指明。
- 影響：若 fence 沒被讀成 call，`n` 那組的 Tool 同樣不會跑，最後一個 event 也是 final answer，看起來就像通過。要明寫「沒有 `allow_tool` 那組的 Tool 沒跑，或畫面沒有出現問題，就是 vacuous」。
- 信心 high，建議 P1。

**3. K2 沒有 protocol、control 或 vacuity，而且用 `main` 的 build 測一定假通過**
- 位置：`traceability.md:184`（K2）、`:187`（K5）；`spec.en.md:113`（AC-11）。
- 證據（read）：
  - AC-11 的判定方式是 wheel metadata、搜尋檔案、CI 三種。K2 是「在 3.11 上從一個 index 執行 `pip install`」，三種都不涵蓋。K2 沒標 *P*，`reports/` 也沒有 probe。
  - K5 規定 `main` 從第一次 merge 起是 `0.8.0.dev0`。`pip` 預設不選 pre-release（PEP 440 的一般行為，這點是我的知識，沒有執行）。用 dev wheel 測時，就算 `requires-python` 完全沒改，`pip` 仍會拿 0.7.3。
- 影響：K2 要防的正是 3.10、3.11 的使用者裝到不能用的版本，這個測試可能完全看不出錯。需要指定 wheel 的版本字串，並加 control：同一個 index 在 3.12 上必須拿到 0.8.0。
- 信心 high（沒有 protocol），medium-high（dev 版假通過）。建議 P1。

**4. AC-09 只用 scripted `mlx_lm` 驗證，L1、L3、L5、L7 驗到的是假物件自己的行為；AC-13 也補不上 L3**
- 位置：`spec.en.md:111`、`:115`；`traceability.md:157`、`:159`、`:161`、`:163`。
- 證據（read）：
  - 這幾列的結果由真正的 `mlx-lm` 決定：`finish_reason`、`eos_token_ids` 的停止、`verbose=` 的 `TypeError`（L7 明寫「from `mlx-lm`」）。現有的假模組（`tests/providers/test_mlx_adapter.py:43-70`）接受任何 kwargs，`stream_generate` 只吐裸字串。測試作者怎麼寫假物件，結果就是什麼。
  - 能用真 `mlx-lm` 0.32.2 驗的 `mlxcheck.py` 只跑過 prototype，沒有任何 AC 要求在完成的程式上再跑一次。
  - AC-13 的 Rows 欄列了 L1 到 L3，但它用的 Qwen3 自己的 stop list 本來就有該 token（`results-endtoken.txt:1`「one of mlx-lm's stops: True」），所以 L3 壞了 AC-13 也看不出來。AC-13 的判準只看「as wanted」，不檢查有沒有觸及上限或發出警告，所以也不驗 L1。
- 影響：L1、L3、L5、L7 實作錯誤時所有 AC 仍可能通過。`spec.en.md:175` 只承認缺 Gemma 3，沒說完成的程式完全不用真 `mlx-lm` 驗 L3。
- 信心 high，建議 P1（在 AC-09 加上「以 `mlxcheck.py` 的情況在安裝好的 build 上跑」即可）。

**5. L5 的文字與 prototype 實際驗到的不是同一件事**
- 位置：`traceability.md:161`。
- 證據（read）：
  - 該列寫「the reply ends with the last token that is allowed, the end token behind it → `end_turn`」。照字面，文字用完 N 個 token，end token 是第 N+1 個，已超出上限。
  - `mlxcheck.py:28` 設的是 `max_tokens = n + 1`，end token 本身就在允許範圍內。`results-mlx.txt:8` 的 `end_turn` 只證明這種情況。
  - prototype 靠 `finish_reason == "length"` 判斷（`patch_mlx.py:32`）。文字剛好 N 個且上限為 N 時，推測會得到 `length`，也就是 `max_tokens`，與字面期望相反（推論，未執行）。
- 影響：兩種讀法會寫出結果相反的測試，照字面那種很可能無法用現設計達成。
- 信心 medium-high，建議 P1。

**6. P10 與 P8 對同一輸入要求相反的結果**
- 位置：`traceability.md:91`（P8）、`:93`（P10）。
- 證據（read）：P8 要求「as in 0.7.3」。P10 要求 P1 到 P9 經過 `parse_tool_call` 時「the same objects count; everything else is a `GrammarError`」。但 0.7.3 的兩個 parser 本來就不同：
  - 沒有 `thought` 鍵：agent 接受（`agent.py:384`），grammar 丟 `GrammarError`（`tool_call.py:162-163`）。
  - `final_answer` 是 `"  "`：agent 回 `non_empty_final_answer`（`agent.py:414`），grammar 接受（`tool_call.py:174`）。
  - `args` 不是 dict：agent 當成 `{}` 並成為 call（`agent.py:449-451`），grammar 丟 `GrammarError`（`tool_call.py:194-195`）。
- 影響：P10 若含 P8，就必須改變其中一個 parser 的行為，那又違反 P8，而且這項改變沒列在 breaking changes。`checks.py` 的 `reading` 沒有 P8 的例子，所以 *P* 沒照出這點。若「count」只指 JSON 擷取，應該寫明，並把 P8 排除在外。
- 信心 high，建議 P1。

**7. C9 對「unknown Tool」的期望，在有 Tool 的 agent 上不成立**
- 位置：`traceability.md:66`（C9），對照 `:91`（P8）、`:146`（N5）。
- 證據（read）：
  - C9 說 unknown Tool 的 observation 是 `ToolErrorObservation`。registry 非空時，`agent.py:435-447` 在 parse 階段就回 `ValidationErrorObservation`（`unknown_tool`），根本到不了 dispatch。只有 `tools=[]`，或直接呼叫 `_dispatch_tool`，才會是 `ToolErrorObservation`（`tests/test_agent_tools.py:348-355`、`:438-447` 的註解也這樣說）。
  - `spec.en.md:160` 說測試走 `Agent.run` 與 `step`，不碰私有函式。
  - C9 標了 *P*，但 `checks.py` 沒有「unknown Tool」「驗證失敗」「`pre_hook` raise」配上 `allow_tool` 的案例（`hook_shapes` 只測參數不合）。
- 影響：照 C9 用一般 agent 寫的測試必然失敗，或逼實作者改掉 P8 要保留的行為。
- 信心 high，建議 P1。

**8. AC-03／C13：「每一種途徑一個測試，而且 Tool 照樣執行」對 MCP 無法在真實途徑上判定，途徑數量也沒固定**
- 位置：`spec.en.md:105`；`traceability.md:70`。
- 證據（read）：
  - ADR-0016:72 說 MCP adapters「are broken against MCP SDK v1.x in every environment」。修復不在本 epic（`requirement.md:37`）。所以真實 MCP server 上 Tool 不會執行，AC 要求的「a Tool that runs all the same」只有塞假 SDK 才成立，spec 沒說。
  - 「another framework」沒有列舉。程式裡有 langchain、dspy、huggingface、openhands 四個 `expose_as_*`，CI suite 只裝 huggingface（`test.yml:77`）。測一個算不算通過，沒有答案。
  - 同一列的「An agent inside a Tool asks its own check」是正面要求，與「check returns `False` 而 Tool 照跑」的測法不合。
- 影響：同一份測試可以被判過，也可以被判不過。頁面還會寫出沒人能實跑的說法。
- 信心 high（MCP），medium（列舉）。建議 P1。

**9. AC-12 的頁面判準有缺口：清單沒涵蓋所有要改的頁，「names Colab as a place to run cantus」也要靠解讀**
- 位置：`spec.en.md:114`、`:142-156`；`traceability.md:189`（K7）、`:183`（K1）。
- 證據（read）：
  - AC-12 要 reviewer 確認「the sentence that the list below asks for」。表格外的 `README.md`、`README.zhTW.md`、`docs/quickstart-desktop.md`、`AGENTS.md`、`docs/api/`（`:156`）沒寫要說什麼。
  - Colab 那句沒有列頁名，也沒有對應的 traceability row。grep `Colab` 命中 `cookbook/tips.md:134`、`core/inspector.md:3`、`protocols/debug.md:5`、`protocols/serve.md:141` 等，這些頁順帶提到 Colab cell 或 port proxy，算不算「a place to run cantus」因人而異，而且前三頁都不在表裡。
  - `docs/site/quickstart-agent.md:9` 寫著「3.10 or newer works」，但 Python 3.12 那一列（`:154`）沒列它，它所在的那列（`:152`）只要求 `max_retries` 等。K1 的「install pages」也沒列名。
  - 多列只給主題，沒給句子，例如「what `max_retries` does」「what is counted」。reviewer 沒有對照的 row 或文字，只能自行判斷夠不夠。
- 影響：漏改的頁不會被任何 AC 擋下，兩個 reviewer 可能得出相反結論。
- 信心 high，建議 P1（列出頁名，並讓每列指向 row id 即可）。

### P2

**10. AC-11「each hit that stays has a reason」任何理由都能過，搜尋範圍也不足**
- 位置：`spec.en.md:113`；`traceability.md:183`。
- 證據（read）：沒說理由要符合什麼、由誰判、寫在哪裡。K1 點名「ruff's … versions」，但 `pyproject.toml:402-413` 沒有 `target-version`，所以這項不知道要驗什麼。K1 沒點名、但有命中的還有 `llms.txt:7`、`notebooks/*.ipynb` 的 metadata、`tests/test_guardrail_config.py:333`、`tests/docs/test_quickstart_environment.py:121-145`。
- 影響：可能留下與 3.12 下限矛盾的使用者文字，而 AC 仍判通過。信心 high。

**11. 檢查的幾列互相重疊，沒有寫誰優先**
- 位置：`traceability.md:59-63`、`:67`、`:103`、`:108`。
- 證據（read）：
  - check 先刪掉 `args` 的鍵再回 `False`：C2 要「not allowed」，C10 要 T4。
  - 改了 `args` 又忘記 `return`：C3 要 T1，C10 要 T4。
  - 排在 `Agent` 後面的 mixin 用 `async def allow_tool`：C5 要 T2，C6 要 T3。prototype 先檢查順序（`patch.py:287-290`），spec 沒說。
  - C10 寫「sets a key」就要 T4。prototype 只比 `is`（`patch.py:364`），所以把鍵設成同一個物件不會報錯。
  - `_build_prompt` 來自 mixin 時（M9），T5 的 `<Class>` 是 mixin 還是新定義的類別也沒說。
- 影響：這些輸入的測試沒有唯一正解。信心 high。

**12. 標成「逐字」的文字沒有定義名稱形式，*P* 又掩蓋了文字不同**
- 位置：`traceability.md:37-50`（2.1），C5、C6、C10、M9。
- 證據（read）：
  - `<Class>`、`<type>` 沒說是 `__name__` 還是 `__qualname__`。prototype 的 T1 印出 `only_true.<locals>.A.allow_tool()`（`results-checks.txt:4`），用的是 qualname；T2 印的是 `A.allow_tool`（`:13`）。
  - check 是設在物件上的 lambda（C18）時，「the class whose method gave the answer」沒有答案。
  - 實跑的 T2（`:13`）、T3（`:25`）、T4（`:53`）、T5（`:82`）文字都與表不同，但這幾列標 *P* 而沒有保留說明。只有 D7 註明「but for the added sentence」。
- 影響：精確比對的測試會因命名形式不同而過或不過。信心 high。

**13. 其他 *P* 標記超過實際跑過的範圍**
- 位置：`traceability.md:4`；`reports/README.md:18`。
- 證據（read），逐列對 `checks.py`：
  - C4：沒跑 `KeyboardInterrupt`，也沒驗「the same object」（`attempt` 只印型別與文字）。
  - C2：沒驗 `post_hook` 不執行，也沒驗「不計數」。
  - D3：沒跑「`generate` is set on the object」。
  - N4：沒跑「two runs of one agent」，因為 `go()` 每次新建 Agent（`:329`）。
  - N5：只跑了「a reply that does not parse」，其餘四種沒跑。
- 影響：寫測試計畫的人會把這些列當成已證實可行。信心 high。

**14. AC-13 的確切 protocol 沒跑過，文件沒說；環境也沒固定**
- 位置：`spec.en.md:115`、`:153`；`requirement.md:33`（U6）。
- 證據（read）：
  - AC-13 要求「`Agent.run` with its defaults、`MLXChatModel` as shipped」，也就是 1,024 tokens、`max_retries` 生效、L3 生效。實際的 trial 是手寫迴圈（`trial.py:72-77`），正式那次用 256 tokens，1,024 那次是「exploratory」（`trial README:11`）。`carry.py` 只證明 prompt 與讀法相同。
  - repo 裡的 `trial.py` 沒有任何 `max_tokens` 或 1024，所以 `results-new-1024.txt` 無法由它重現。
  - AC-13 固定了模型 revision，沒固定 `mlx-lm` 版本與 Python，也沒說沒過時能不能重跑。
  - `spec.en.md:153` 把「1 of 4 questions」寫死為頁面內容，U6 卻說要重量並寫在頁面上。重量結果不是 1 時，AC-12 與 U6 衝突。
- 影響：結果可能隨環境變動，頁面數字可能過時卻仍判通過。control 端已跑過（0/16），vacuity 規則也清楚，所以列 P2。信心 high（事實），medium（影響）。

**15. L2 的 token 怎麼數沒定義，證據數字與列不同**
- 位置：`traceability.md:158`。
- 證據（read）：L2 寫 1,024，`results-mlx.txt:5-7` 印的是 1025、9、17，各多 1。計數的是模型被呼叫的次數（`mlxcheck.py:14`、`:25`），推測含一次 lookahead，但沒有任何地方說明。
- 影響：照證據腳本的數法，L2 不通過。信心 medium-high。

**16. L3、L4 的「special token」與「ordinary token」沒有定義**
- 位置：`traceability.md:159-160`；`spec.en.md:93`。
- 證據（read）：spec 說「if it is a special token」，prototype 用的是 `get_added_vocab()`（`patch_mlx.py:18`）。added token 不一定是 special token，兩種判斷對某些 tokenizer 會不同（後半是一般知識，未執行）。
- 影響：template 在文字後放一個 added 但非 special 的 token 時，期望結果未定。信心 medium。

**17. 時間、深度與版本相關的通過條件沒有固定環境**
- 位置：P9 `:92`、P11 `:94`、V12 `:132`、S1 `:171`、section 4 `:222`。
- 違反：`workflow.md:170-173`（斷言時間的測試要寫明系統與 Python；量出的上限要寫明輸入形狀）。
- 證據（read）：
  - P11 的「within 1 s」沒寫系統與 Python。
  - P9 的「nesting that Python's reader refuses」沒給深度。`reports/README.md:18` 說 50,000 層在 3.14 會被讀進來，到驗證才拒絕，observation 因而不同。`<type>` 是值的型別還是例外的型別也沒說：`bytes` 用前者，超長數字用後者。
  - V12 的 300 與 600 層取決於當下的呼叫深度與遞迴上限，kernel、pytest、script 可能不同，列裡沒寫參數標註與形狀。
  - S1「no step of the Tool after it」沒寫觀察多久（prototype 用 0.5 s）。
  - Fixed stream 要求 `args_schema`「character by character」，鍵的順序來自 Pydantic。只在 2.14.4 試過（`reports/README.md:14`），CI 的 `lowest` job 用較舊版本跑同一套測試。這一小項信心 low。
- 信心 medium。

**18. 「as in 0.7.3」沒有可比對的定義，也沒有 AC 要求留下比較紀錄**
- 位置：`traceability.md:4`；P3、P7、P8、V2、V6 到 V8、V10、A2、S6。
- 證據（read）：
  - `:4` 說「always checked by the same test on 0.7.3」，但只有 AC-10 和 AC-13 要求在 0.7.3 上跑。其他列沒說誰跑、結果放哪。import 新名稱的測試檔在 0.7.3 也載入不了。
  - V7 是「as in 0.7.3 but for the words」，新文字沒固定，只給 `TypeError: ...`。
  - S6 的「the result of 0.7.3's kinds」語意不清。
  - P3、P7 要求「the text of 0.7.3」，但 0.7.3 的 preview 只轉換 `\n`（`agent.py:472`），section 4 第 7 列（`:204`、`:207`）要求 preview 在一行內，含 `\r`、U+2028、U+0085。回覆含這些字元時兩者衝突，除非由 assembler 轉換，而 spec 沒說在哪一層做。
- 影響：回歸比較可能沒做，也沒有 AC 會發現。信心 high（V7、P3），medium（其餘）。

**19. 幾個小的判準問題**
- 位置與證據（read）：
  - AC-04（`spec.en.md:106`）說 P4 到 P6 用「one Tool that deletes」和 `checks.py` 的 replies。那些 replies 寫死 `tool_name: "a"`、`args: {"n": 6}`（`checks.py:336`），而且 `checks.py:339-340` 的 Tool 只回傳 `n`，不刪東西。要明寫 Tool 必須叫 `a(n)`，否則會得到 `unknown_tool`。
  - K7（`traceability.md:189`）要求「code that is new on a page runs in CI」。`Careful` 範例呼叫 `input()`，頁面 runner 有 `vv:skip` 機制（`tests/docs/pages.py:63`）。用 skip 算不算「runs」沒說。
  - K8（`:190`）與 AC-12 要求「carry the mark」，標記的文字與兩句的位置沒固定。推定是 `AGENTS.md:49-50` 與 `:51-53`。
  - AC-01 的 `is`（`spec.en.md:103`）對小整數和 interned 字串恆真，沒要求測試用新建的可變物件，所以可能寫出測不到任何東西的測試。
- 信心 medium。

## 總評

沒有找到「照寫就無法正確實作」的 P0。最需要先處理的兩類：
- stage-8 類的 AC（10、14，以及 K2）宣稱或暗示已驗證，實際沒有，或缺 vacuity（1 到 3）。
- 列與列、或列與現有原始碼互相矛盾，測試沒有唯一答案（5 到 7，以及 11）。
