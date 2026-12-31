---
synced_from: spec.en.md
synced_from_sha: 55adb08a250845819a891b813fcfd5f126d8777b
---

# 規格：the loop that works

- Epic：`0007-loop-that-works`
- 狀態：在 `226d3ef3` 通過 stage 3，P0 為 0（`review/round-2.md`）。**本文不是當時那一份，之後又改過。** 先由一位新的 agent 攻擊改過的部分（`review/attack.md`）；使用者決定拿掉「工具收到物件」（2026-12-31，「維持 dict」）。`allow_tool` 會顯示什麼，在那之後又攻擊了一次（`review/attack-2.md`）；檢視拆票時又發現 D10
- 各列、介面形狀與訊息文字，以 `traceability.md` 為準
- 需求與決定：`requirement.md`
- 比較基準：`main` 的 `6293b0a5`，其中 `cantus/` 就是 0.7.3；以下的改變都是和 0.7.3 相比
- 發佈：v0.8.0，在寒暑假發佈，並通過 ADR-0013 的發版檢查

## 問題

學生的 agent 接上本機模型就跑不起來：prompt 從來沒有說明該怎麼回答；會先思考的模型，回答一律被拒絕；回答被截斷時，看起來就像答錯。用 Qwen3 1.7B 實測，0.7.3 在 16 題裡一題都沒有照預期完成（`reports/trial-2026-12-31/`）。除了改寫一個私有的方法，學生沒有辦法更換 prompt。`max_retries` 可以設定，但沒有作用。「這個工具可以執行嗎？」這個問題，也沒有一個簡單的地方可以寫。

## 解決方式

loop 維持 0.7.3 的同步寫法。預設的 prompt 會說明回答格式；回答前面有思考內容，或外面包著 code fence，不再算錯。組合 prompt 的部分可以由學生換掉。`max_retries` 會結束一直犯同樣錯誤的執行。學生只要寫一個方法 `allow_tool`，每次執行工具之前就會先被問到。

## User Stories

1. 身為使用本機模型的學生，我希望不必自己寫格式說明，agent 就會回答，這樣我的第一個 agent 就能跑。
2. 身為學生，我希望工具在刪除或送出東西之前先問我，而且所有工具只要寫在一個地方。
3. 身為想了解 agent 怎麼運作的學生，我希望能用自己的 class 換掉組合 prompt 的方式。
4. 身為學生，當模型一直送出錯誤的參數時，我希望執行會結束，並告訴我原因。
5. 身為學生，當模型的回答被截斷時，我希望收到提醒，也能把上限調高。
6. 身為有 0.7 舊 notebook 的學生，我希望 Ctrl-C、`input()`、`sqlite3` 連線、自己寫的 `_dispatch_tool`，以及寫在工具和 hook 裡的檢查，都和以前一樣能用；如果我的程式會被略過，就要出現錯誤，並告訴我新的寫法。

## 範例

```python
if not hasattr(Agent, "allow_tool"):
    raise RuntimeError("allow_tool needs cantus-agent 0.8.0 or later")

class Careful(Agent):
    def allow_tool(self, tool_name, args):
        return input(f"Run {tool_name!r} with {args}? (y/n) ") == "y"

agent = Careful(model, tools=[find_book, delete_file])
agent.run("...")            # 每次執行工具前都會問；不是 y 的話，模型會讀到 "not allowed"
```

每一頁的這個範例都要有最前面兩行和 import。0.7.3 不會呼叫 `allow_tool`，也不會有任何提示；而使用 Python 3.10 或 3.11 的學生，`pip` 會裝到 0.7.3。沒有那兩行的話，檔案不會先問就被刪掉（兩件事都實際執行過）。`!r` 讓工具名稱在問題裡維持在一行內。

```python
class Pirate(DefaultPromptAssembler):
    def assemble(self, context):
        return [Message("system", "Talk like a pirate."), *super().assemble(context)]

agent = Agent(model, tools=[find_book], prompt_assembler=Pirate())
```

## 執行工具前的檢查

說明頁會這樣介紹 `allow_tool`。這段話取代先前那句不正確的說法，要請使用者確認：

> agent 每次執行工具之前，都會先問 `allow_tool`。只有它回傳 `True`，工具才會執行，而且收到的就是 `allow_tool` 看到的那些值：模型給的參數，依工具的型別標註檢查過，經過你的 `pre_hook`，並補上預設值。（匯入的工具不會檢查，見第 3 點。）cantus 在中間不會更動任何東西。只有你自己的程式還能改變它們：`allow_tool` 本身，或另一條握有同一個物件的執行緒。

不可以寫成「和模型送出的一樣」：別名已經換成欄位名稱，工具不認得的參數和 `exclude` 的欄位已經不見，`"7"` 也已經變成 7（實際執行過，`prototype/dictline.py`）。

為什麼直接交出同一份，而不是複製一份：複製可以擋住「別的執行緒修改」的情況，但如果工具要把資料寫進 `pre_hook` 給的 list，就會寫進複本，而且沒有任何提示；資料庫連線則根本無法複製（`reports/README.md`）。如果檢查想用設定 `args` 某個鍵的方式改變工具收到的值，會出現錯誤，因為那樣不會有效果。

**它管不到的情況。** 原則是：只有 `Agent._dispatch_tool` 會問它，其他地方都不會。

1. 由其他東西執行的工具：經由 HTTP 的 `cantus serve`、MCP 伺服器、其他框架、`cantus.workflows`、你自己的程式、另一個工具，或沒有呼叫 `super()` 的 `_dispatch_tool` 改寫。在工具裡執行的 agent，問的是它自己的 `allow_tool`。
2. 在它之前執行的東西：Pydantic 的驗證器，以及那個工具的 `pre_hook`。
3. 匯入的工具在它那一側做的事。cantus 不檢查它的參數：`allow_tool` 看到的是模型送出的值，另一側仍可能把 `"yes"` 變成 `True`，並補上自己的預設值。只放行你認得的值，例如 `args.get("force") in (None, False)`。自己寫了 `validate_args` 或 `__call__` 的工具也一樣。
4. 沒有寫成類別方法的檢查：方法名稱拼錯，永遠不會被問到；設在物件上的，經過 `dataclasses.replace` 就不見了；兩個沒有呼叫 `super()` 的 mixin，只會問第一個；中間的類別如果有 `__init_subclass__` 卻沒有呼叫 `super()`，順序寫錯時就不會出現錯誤。
5. 你的程式不小心給出的「可以」：在 `if` 裡呼叫 `async def` 的輔助函式卻忘了 `await`，會被當成「可以」。
6. 你看不到的內容：`print(args)` 會遮住 `SecretStr`，iterator 也只會顯示物件而不是內容；很長的參數會把工具名稱推出畫面，參數的結尾也可能長得像問題本身。請標註 `list[...]`，不要用 `Iterable[...]`；檢查從 iterator 讀走的內容，工具就收不到了。
7. 再問一次：模型讀到「not allowed」之後，可能一直要求同樣的呼叫，直到 `max_iterations`。只要有一次按了 `y` 就會執行；太早按下的 `y` 會回答到下一個問題。
8. 0.7.3 和更早的版本：完全不會問這個方法，也沒有任何提示。

檢查本身出錯時，執行會結束，而且拿不到 `AgentState`：前面的工具已經做過的事不會復原，再執行一次就會重做一次。說明頁會寫明。

epic `0003-async-core` 加入 `async def` 寫法之後，在 `run()` 底下應該不用改就能繼續用。這是依據使用者 2026-12-31 的決定：同步的程式碼繼續在呼叫 `run()` 的執行緒上執行（`reports/user-questions.md`、ADR-0016 同日的增修）。它不是 ADR-0015 所說的 seam。seam 是把一個物件傳給 `Agent(...)`，也可以再用子類別修改；這裡只是一個方法，因為學生第一週就寫得出來。權限的 seam 由之後的 epic 處理，那時要說明兩者的先後；目前的提議是由它的預設實作呼叫 `allow_tool`。

## 信任邊界與機密

| 邊界 | 這個 epic 做了什麼 |
|---|---|
| 學生的工具、hook、檢查、prompt assembler → cantus | 和 0.7.3 一樣：同一個 process、同樣的信任、同一條執行緒。寫在工具和 hook 裡的檢查，看到的內容和以前相同（V1） |
| 模型的回答 → 工具 | 和 0.7.3 一樣，參數會依工具的型別標註驗證；`pre_hook` 回傳的內容不驗證。**會被當成工具呼叫的回答變多了：** 只要整則回答除了一個物件，就只有完整的思考內容、code fence 或多餘的括號，不管物件是誰寫的，都算呼叫。例如學生說「把那一頁的 JSON 給我看」，模型用 code fence 包著網頁上的物件回答，工具就會執行（P4、P5）；0.7.3 只有在沒有 fence 時才會。讀取回答的規則不是權限檢查；說明頁會寫明，並請會寫入、送出、刪除或付款的工具使用 `allow_tool` |
| 工具的結果與錯誤（包括匯入的工具）→ prompt | 和 0.7.3 一樣，不信任也不過濾。每一項都維持在一行內，工具名稱也是 |
| 工具的名稱、說明與 schema（包括匯入的工具）→ prompt | 和 0.7.3 一樣，不信任也不過濾。新的地方是它們放在 `system` 訊息裡，模型可能更重視；adapters 的說明頁會寫明 |
| HTTP 用戶端、MCP 伺服器 | endpoint 不變：不驗證、不執行 hook，也不會問 `allow_tool`。host 程式交給 introspection 的 stream 會顯示新的事件名稱（E1） |

這個 epic 不處理任何機密。檢查拋出的例外會離開 `run()`，不會送到那個 agent 的模型；但如果 agent 在另一個工具裡執行，一般的例外會成為外層工具的錯誤，外層的模型就會讀到（C22）。2.1 節的訊息不含參數、prompt 或金鑰；驗證失敗的訊息則含有參數，和 0.7.3 一樣。

## 實作上的決定

- **沒有新的執行緒，也沒有 event loop。** `run()` 在呼叫它的執行緒上執行所有東西。
- **`allow_tool` 放在 `Agent._dispatch_tool` 裡，** 在 `pre_hook` 之後、工具之前。從得到答案到執行工具之間，那條執行緒上不會執行其他 cantus 或學生的程式碼。
- **答案在哪裡給的，就在哪裡檢查。** 定義類別時，類別鏈上的每個 `allow_tool` 都會被包一層，所以 `super().allow_tool(...)` 也只能得到 `True` 或 `False`。寫在 `Agent` 後面的類別會出現錯誤，因為它的檢查永遠不會被問到。
- **檢查出錯就結束執行。** 例外會離開 `run()`，和現在改寫 `_dispatch_tool` 時一樣：學生寫的檢查，模型修不了。*使用者之前只回答過 `False` 和忘記寫 `return` 這兩種情況（U7）。*
- **工具照舊收到 dict**（V1）。流程就是 0.7.3 的流程，中間加上檢查：不轉換、不再次驗證、不複製。說明頁會教 `book = Book.model_validate(book)`。
- **`step`、`_parse_action` 和 `_dispatch_tool` 不變，** 學生的改寫繼續有效。`step` 和 `_dispatch_tool` 會在 0.9.0（epic 0003）改變：到時改寫 `step` 會出現錯誤，`_dispatch_tool` 則要寫成 `async def`。升版指南會寫明。新的程式不需要改寫這兩個，因為 `prompt_assembler` 和 `allow_tool` 會一直保留。
- **`_build_prompt` 移除，** 但名稱會保留，呼叫時出現錯誤並說明新的寫法；事後才換上的版本，會在 `step` 執行時被發現。
- **對 `_dispatch_skill` 的防護保留**（OQ-013），訊息改成建議用 `allow_tool`，這樣從 0.6 升級的人就不會寫出一個到 0.9.0 又要改的方法。
- **能用訊息列表時，agent 就用訊息列表。** `generate_messages` 從型別上找；如果 `generate` 被改寫或替換過，就用 `generate`，學生自己包的一層不會被略過（D3）。agent 使用 Tier 2 的 `Message` 型別；model 模組裡說它不認識 Tier 2 的句子會修改。
- **`async def` 的工具或 hook 在呼叫時拒絕，而且什麼都還沒執行；** 不在定義時拒絕，因為學生自己的程式現在可能就會 `await` 這種工具。0.9.0 會支援。
- **驗證失敗有自己的類別，** 是 `ToolErrorObservation` 的子類別，計算次數時就不必讀文字。
- **`MLXChatModel` 會停在模型 chat template 放在回答後面的那個 token，** 前提是它屬於 tokenizer 另外加入的 token；不會裁切文字。一般的 token 不能算：有些 template 會在文字後面放換行，那樣每則回答都會停在第一行。
- **`_action_name` 留在** grammar 模組，維持私有（OQ-022）。
- **套件：** ADR-0019 與 K1 到 K5。

## 驗收條件

每一條列出的列，都要照 `traceability.md` 的寫法成立；「標準」這一欄只補充列裡沒有寫明的部分。標示 *lets through* 的列，都有測試實際示範。

| AC | 標準 | 列 |
|---|---|---|
| 01 | 「同一個物件」用 `is` 判斷。工具沒有執行，是看它會寫入的 list | C1 到 C4、C7 到 C12 |
| 02 | 不需要建立 agent，錯誤在 `class` 敘述就出現 | C5、C6 |
| 03 | C13：「Tried」裡列出的每一種途徑各有一個測試，檢查回傳 `False`，工具照樣執行；CI 沒有安裝的框架用替身代替，並在紀錄寫明是哪一個。由測試套件判定：這些途徑沒有改變，只是示範它們不會問 | C13 到 C23 |
| 04 | 使用 `reports/prototype/checks.py` 中 `reading` 案例的回答，工具是 `a(n: int)` | P1 到 P12 |
| 05 | 第 4 節的固定 stream 與 fixture，逐字比對。出現 T6 時沒有呼叫模型。`fields(Agent)` 是 `model`、`tools`、`soul`、`prompt_assembler`；model、Registry 和 Soul 相同的兩個 agent 相等 | M1 到 M13、K10、第 4 節 |
| 06 | 比對送到 chat model 的整個列表 | D1 到 D9 |
| 07 | V1：`repairs.py`（標示 `==` 的段落）、`bodyguard.py`（八種檢查，分別放在 `pre_hook`、工具和 `allow_tool` 裡）和 `as-before/` 在 0.7.3 與完成後的程式上印出相同內容，只有該列寫明的差異；票裡保留兩份輸出。V3 與 V4：`dictline.py`，同樣在兩個版本上執行。以上都在 `reports/prototype/` | V1 到 V4 |
| 08 | E1 另外要從 `127.0.0.1` 上真正的 `uvicorn` 取得，做法同 `reports/prototype/intro.py`，使用安裝好的 wheel；TUI 顯示同一份回應的文字，由測試套件判定 | A1 到 A3、E1、N1 到 N8 |
| 09 | 測試套件用替身的 `mlx_lm`；另外在 macOS、arm64、3.13 上，用安裝好的 wheel 執行 `reports/prototype/mlxcheck.py`，搭配 `mlx-lm` 0.32.2 和最新版，因為替身只會照作者寫的回答；D10 用 `reports/prototype/sysrole.py`。如果 L3 要用的清單原本就有那個標記，結果**無效** | L1 到 L7、D7、D10 |
| 10 | 用安裝好的 wheel，在 macOS 的 3.12 和 3.13 上執行 `reports/prototype/surface.py`，並在 0.7.3 上再跑一次：S1 和 S7 用 script，S2 到 S6 用 `jupyter_client` 操作的 Jupyter kernel。工具開始 1 秒後送出中斷，之後再觀察 0.5 秒。不能匯入到原始碼目錄；紀錄要寫明 commit、`cantus.__file__`、Python 與系統。在 0.7.3 上，與 `allow_tool` 有關的幾行不會出現問題，工具照樣執行，也沒有 prompt assembler；其他都相同。在完成後的程式上，如果對照組和實驗組結果相同、沒有送出中斷，或 S4、S5 的問題沒有出現，結果**無效**。2026-12-31 已在 0.7.3 和 prototype 上，用 3.12、3.13、3.14 從原始碼目錄跑過 | S1 到 S7 |
| 11 | 讀取建好的 wheel 的 metadata；搜尋 K1 列出的檔案，每個留下來的 `3.10` 或 `3.11` 都要列在票裡，理由只能是三種之一：講的是 0.7.3 或更早的版本、過去的量測、其他程式的需求；K2 用 `reports/prototype/pipcheck.sh`；K1 的 `pip install` 要附輸出；CI 方面，測試、三個系統的安裝檢查與相依套件稽核在 3.12 和 3.13 通過，測試在 3.14 通過，3.15 會執行但可以失敗 | K1 到 K5 |
| 12 | 每一條破壞性變更和每個新名稱，在兩份文字裡都找得到，有程式碼改變的要附新舊寫法。每一頁由審查者確認下方清單要求的句子（P 類）。票要在 `docs/site/`、兩份 README、`llms.txt`、`notebooks/` 和 `cantus/` 的 docstring 中搜尋英文版列出的字詞，把每個結果列為「已修改」或「仍然正確」 | K6 到 K9 |
| 13 | **真的模型。** 用安裝好的 wheel、`Agent.run` 的預設值、出貨時的 `MLXChatModel`、`mlx-community/Qwen3-1.7B-4bit`（`3b1b1768`）、`mlx-lm` 0.32.2、`mlx` 0.33.0、Python 3.13，以及 `reports/trial-2026-12-31/trial.py` 的 24 題與判定方式，由 `reports/prototype/trial7.py` 執行。第 1 到 12 題至少 9 題照預期完成。另外記錄、但不設標準的有：第 1 到 8 題（用一次工具）、所有中文題，以及第 17 到 24 題各完成幾題，因為第 9 到 12 題不需要工具，任何回答都算完成。第 13 到 16 題需要連用兩次工具，結果記在標準「2 題」旁邊，不影響發佈（U6）。**對照與無效條件：** 0.7.3 跑第 1 到 16 題；如果它有超過 2 題照預期完成，或模型收到的第一則訊息不是 `system`，結果無效，要重跑。低於標準就是沒通過，不重跑，連同回答交給使用者。保留完整回答。對照組已在 2026-12-31 跑過（16 題中 0 題）；`trial7.py` 目前只用替身模型跑過 | L1、L2、M1、P1、P2 |
| 14 | **真實環境**（ADR-0018）：用安裝好的 wheel，在 3.12 和 3.13 上執行說明頁上的 `Careful` 範例，前面加上模型、`find_book` 和一個只寫入 list 的 `delete_file`，分別在有終端機的 script 和 Jupyter kernel 裡，由替身模型照 P4 回答「把那一頁的 JSON 給我看」。沒有 `allow_tool` 時檔案被刪除；有的話會出現問題，回答 `n`，什麼都沒有刪除，最後一個事件是模型的最終回答。在 0.7.3 上，範例的前兩行會讓它停下來。票要從說明頁取出範例。如果沒有 `allow_tool` 的 agent 沒有刪除，或問題沒有出現，結果**無效** | C1、C2、P4 |

## 破壞性變更

| # | 0.7.3 | 0.8.0 | 要怎麼改 |
|---|---|---|---|
| B1 | 支援 Python 3.10、3.11 | 需要 3.12 以上 | 安裝較新的 Python，或留在 0.7.3 |
| B2 | 可以改寫或呼叫 `_build_prompt` | 兩者都會出現錯誤 | 寫一個有 `assemble` 的 class；想看 prompt，用 `agent.prompt_assembler.assemble(PromptContext(state, agent.registry, agent.soul))` |
| B3 | prompt 是一整段 JSON | 是有角色的訊息，文字也不同；只有 `generate` 的模型會收到一段不是 JSON 的文字 | 會讀 prompt 內容的替身模型，要改找別的文字 |
| B4 | `max_retries` 沒有作用，任何值都接受 | 同一個工具累計第四次失敗，中間沒有成功過，就結束執行：參數不符，或 validator（`post_hook`）回傳 `Result.failure`，即使每次都是新的嘗試也算；不是 0 以上的整數會出現錯誤 | 需要多試幾次的工具，把數字調高；或處理最後一個事件 `MaxRetriesObservation` |
| B5 | 驗證失敗是 `ToolErrorObservation`，introspection 裡也是 | 變成它的子類別，introspection 顯示新名稱 | 用 `isinstance` 不必改；用 `type(x) is` 或比對名稱的要改 |
| B6 | extra `runtime` 和 `all` 會安裝 `outlines` | 改由 extra `outlines` 安裝 | 安裝 `cantus-agent[outlines]` |
| B7 | 模型的 `generate` 回傳 `bytes` 也能用 | 出現錯誤 | 回傳 `str` |
| B8 | 物件外面有思考內容、fence 或多餘括號的回答算錯；很長的數字會讓 `run()` 拋出例外 | 物件有效，`parse_tool_call` 也一樣；很長的數字算是答錯 | 使用 agent 的人不必改；自己依 `parse_tool_call` 執行動作的程式，要先問過 |
| B9 | `fields(Agent)` 有三個名稱 | 有四個；`dataclasses.replace` 會把 `prompt_assembler` 傳給自己寫的 `__init__` | 接受這個參數 |
| B10 | `async def` 的工具或 hook 顯示「成功」，其實從來沒有執行 | 出現說明原因的錯誤 | 改用 `def` |
| B11 | `Agent` 子類別裡叫 `allow_tool` 或 `prompt_assembler` 的東西，以及模型物件上的 `generate_messages`，沒有特別意義 | 第一個會成為檢查或出現錯誤；第二個會出現錯誤；第三個會取代 `generate` 被呼叫 | 改名 |
| B12 | `MLXChatModel` 在 256 個 token 停下，回報 `end_turn`；`verbose=` 會印出內容 | 上限 1,024，回報 `max_tokens`，agent 會提醒；會停在回答結束的地方；`verbose=` 會出現錯誤 | 想用舊的上限，設 `max_tokens=256` |
| B13 | 回答被截斷的提醒文字、解析錯誤裡的預覽 | 提醒多一句；所有換行都顯示成 `\n` | 比對整段文字的 filter 或測試要改 |

沒有改變：工具、hook 和 `validate_args` 收到與回傳的內容。

**epic 0003 之後會改什麼。** `_dispatch_tool` 和 `step` 會在 0.9.0 改變，只影響改寫過它們的學生，而且各只改一次。這裡新增的東西都會保留：用 `def` 寫的檢查、prompt assembler、hook 和工具，`max_retries`，以及 prompt 的文字。

## 要修改的說明頁

都在 `docs/site/`，`zh-tw/` 有對應的頁面。每一頁至少要說明下表列出的內容，新的行為都要標明「0.8.0 起」。頁面跟著改變行為的那張票一起修改。

| 頁面 | 要說明什麼 |
|---|---|
| `core/agent.md` | 檢查：範例與它的前兩行、緊接著標明「0.8.0 起」、上面那段說明、八點管不到的情況，以及檢查出錯時會怎樣；N1、N1b、N3、N5；P2 到 P5，附上「把那一頁的 JSON 給我看」的例子。從此不正確的句子：`max_retries`「可以設定但沒有作用」、「有幾千位數的數字」、`max_iterations=12` 的建議 |
| 新增一頁：prompt assembler | M2、M7、D1 到 D4、D6、`Pirate` 範例、伺服器上的模型不接受 `system` 角色時可用的 assembler |
| `protocols/tool.md` | 參數標註為 `book: Book` 時收到的是 dict；V3 的那一行，旁邊寫明 V4 的全部限制與 `populate_by_name`；編輯器和型別檢查工具會照標註判斷，接受那一行，但會把 `book["title"]` 標成錯誤（用 mypy 實際執行過）；T8；會寫入、送出、刪除或付款的工具要用 `allow_tool` |
| `protocols/analyzer.md`、`protocols/validator.md`、`protocols/debug.md` | hook 回傳的內容不會驗證，所以 `pre_hook` 要用 `raise` 擋下呼叫，不能用 `Result.failure`；N1b；T8 |
| `protocols/memory.md` | `create` 和 `str_replace` 會寫入，要用 `allow_tool`；`delete` 仍然不會刪除任何東西 |
| `protocols/identity.md` | 用 assembler 取代 `_build_prompt`；Soul 放在 `system` 訊息裡，在規則之前、`ChatModelAsHandle` 的 `system=` 之後；其中的「Output format」指的是 `final_answer` 裡的文字，不是整則回答 |
| `protocols/adapters.md`、`protocols/workflows.md`、`protocols/serve.md` | C13、C23；匯入工具的說明會放在 `system` 訊息裡；`serve.md` 另加 E1 |
| `core/event-stream.md`、`cookbook/errors.md` | 兩種新的 observation；P2、P3。`errors.md` 從此不正確的句子：prompt 是一段沒有格式說明的 JSON、使用 `outlines` 的建議（要裝新的 extra）、`max_iterations=12` 的建議 |
| `cookbook/patterns.md`、`overview.md`、`quickstart.md`、`quickstart-agent.md`、`quickstart-desktop.md` | 提到 `max_retries` 的地方；「agent 只會向模型呼叫 `generate(prompt)`」不再正確 |
| `model-providers.md` | `MLXChatModel` 的上限，以及 `mlx` 現在會回報回答被截斷；格式說明已經在 prompt 裡；小模型常常無法連續使用兩次工具，並附上數字（2026-12-31 的實測是 4 題中 1 題，之後換成 AC-13 的結果）；小模型可能把繁體的名稱寫成簡體，工具就查不到：中文 5 題完成 2 題，英文 8 題完成 8 題；Python 在同一次執行期間只顯示一次截斷提醒 |
| K1 列出的頁面 | Python 3.12 |

另外還有 K1 的檔案，以及自動產生的 `docs/api/`。教讀者在 Colab 上使用 cantus 的頁面，要寫明 0.8.0 沒有在那裡驗證過：兩份 README、`quickstart.md`、`quickstart-agent.md`、`notebooks/README.md`；只是順帶提到 Colab 的頁面不改。channel 的頁面不改（OQ-011）。

## 測試的決定

- 測試看的是 stream、例外和訊息，不看私有的函式；呼叫 `Agent.run` 和 `step`，傳入工具、hook、檢查、assembler 和替身模型。
- 在多個 Python 版本上執行的結果，由 script 比對，並把判定寫進紀錄。
- 可參考的既有測試：`tests/test_agent_run.py`、`tests/test_agent_tools.py`、`tests/legacy/test_dispatch_override_guard.py`、`reports/prototype/`。

## `main` 往前走之後，怎麼修補 0.7.3

這個 epic 的程式碼第一次合入之後，`main` 就需要 Python 3.12，也包含破壞性變更，而 v0.8.0 要等到寒暑假。所以 0.7.3 的安全修補要有自己的 branch `release/0.7.x`，需要的那一天才建立。它從這個 epic 合入前 `main` 的最後一個 commit 開始（由第一張票記下來），而不是從 tag `v0.7.3`：兩者的 `cantus/` 和 `pyproject.toml` 相同（用 `git diff` 執行過），但只有前者包含 T-0103 加強過的發佈流程。修補時從那裡開票的 branch，並對它發 PR；測試、稽核與檢查的 workflow 在每個 PR 上都會執行，使用該 branch 的 Python 版本（只讀過設定，沒有執行）。接著把版本改成 0.7.4，通過 ADR-0013 的發版檢查（比較 `v0.7.3` 之後的差異），然後才在那個 branch 打 tag；同樣的修補再用另一個 PR 合入 `main`。兩次合入和發佈都要使用者同意，和以前一樣。

**這超出了已經公開的說法。** 0.7.3 的 CHANGELOG 和升版指南寫明，它是支援 Python 3.10 和 3.11 的最後一版；指南還說「之後也不會再有修補」。發佈 0.7.4 會比承諾的更多，也需要更正這兩份文字。真的發現這種問題時，由使用者決定（U8）；不同意的話就在 v0.8.0 修正。

## 這個 epic 沒有驗證的事

- Colab，以及在那裡執行 4-bit 的 Gemma 4（OQ-015）。ADR-0015 的目標仍然延後。
- 預設 prompt 搭配 HTTP 後面的模型，或實測過的兩個模型以外的模型。Gemma 3 1B 在較早的規則下，12 次執行只有 3 次照預期完成。所以說明頁在各系統上都推薦的 Ollama，還沒有試過。伺服器上的模型如果不接受 `system` 角色，會回傳它自己的錯誤（D10 只適用於 `MLXChatModel`）。有些 template 會自己先寫出思考的開頭，回答裡就只剩 `</think>`，這種回答會被拒絕（P3）。
- 繁體中文：只需要一次工具的題目，Qwen3 1.7B 在英文 8 題完成 8 題，中文 5 題只完成 2 題（上限 1,024 token）；沒完成的三題，都把名稱寫成了簡體字。不知道較大的模型會不會這樣。
- 模型多常把網頁上的物件照抄成會被當作呼叫的樣子。
- 模型自己的清單缺少結束 token 時（Gemma 3）的 L3：只用 Qwen 的 tokenizer 試過。
- 依賴 cantus 的 ludus：還沒有人用這一版試過（K9）。
- 當規則前面的 Soul 要求用一般文字回答時，模型是否仍會照規則回答。
- 完成後的程式在 Linux 和 Windows 上的 S1 到 S4。0.7.3 的 S1 在那裡跑過（epic 0003，`reports/ctrl-c-probe/`），而這個 epic 沒有改動中斷訊號會經過的地方。
- Hugging Face loader 的 256 token 上限；它維持不變，也不會提醒。

## 不在範圍內

`arun()`、執行 `async def` 的工具、背景 loop（epic `0003-async-core`）；MCP adapter、HTTP 上的驗證與 hook（epic `0004-async-surfaces`）；有規則或紀錄的權限 seam（ADR-0015）；讓工具收到物件，之後也許由學生自己選擇（`reports/objects-three-ways.md`）；原生的 tool calling（OQ-004）；streaming；移除 0.7 的別名。
