---
synced_from: spec.en.md
synced_from_sha: 1a441ddb9971776238d166382d6c3b540c27aeaa
---

# 規格：async core

> **2026-12-31：** 規格在第二輪審查後凍結。`ticket-rules.md` 第 2 節與本檔不同的地方，以 `ticket-rules.md` 為準。**使用者已決定把這個 epic 拆成兩個；本文是紀錄。** 讀的時候請特別留意：B12 已取消；學生在 `_dispatch_tool` 裡的檢查改用新的 `allow_tool`；`MLXChatModel` 依結束的 token 停止，不裁切文字。

- Epic：`0003-async-core`
- 狀態：**已暫停，不能據此開票**（2026-12-31，見 `README.md`）。通過第二輪審查後，這個 epic 拆成兩個，部分內容移到 epic `0007-loop-that-works`
- 各列、名詞、介面形狀與訊息文字，以 `traceability.md` 為準
- 需求：`requirement.md`，其中 2026-12-31 的第一節優先於其他部分
- 比較基準：`main` 的 `6293b0a5`，其中 `cantus/` 就是 0.7.3；以下的改變都是和 0.7.3 相比
- 發佈：本文以 v0.8.0 撰寫；拆分後預計為 v0.9.0，在寒暑假發佈（使用者，2026-12-31），並通過 ADR-0013 的發版檢查

## 問題

學生的 agent 接上真的模型就跑不起來：prompt 從來沒有說明該怎麼回答，試過的兩個模型在 20 則回答裡一則都不對（`reports/prompt-trial/`）。除了改寫一個內部方法，學生沒有辦法改變 prompt。Tool 不能寫成 `async def`；loop 是同步的，所以伺服器不能讓幾個 agent 並行。Tool 的參數寫明要 `Book` 物件，收到的卻是 dict。`max_retries` 可以傳，但沒有作用。

## 解決方式

loop 的內部改成非同步。`agent.run()` 仍然是學生寫的第一行，在 script、notebook 和按 Ctrl-C 時都和以前一樣；伺服器則用 `await agent.arun()`。組合 prompt 的部分可以由學生替換，預設的版本會告訴模型怎麼回答。Tool 可以寫成 `def` 或 `async def`，收到的是參數標註的物件。同一種錯誤一再發生時，`max_retries` 會結束這次執行。

## User Stories

1. 身為使用本機模型的學生，我希望不必自己寫格式說明，agent 就會回答，這樣我的第一個 agent 就能跑。
2. 身為使用 notebook 的學生，我希望 `agent.run()` 在 cell 裡能直接用，不需要 `await` 或 `nest_asyncio`。
3. 身為學生，我希望按 Ctrl-C 或停止鈕時，執行和裡面的 Tool 都會停。
4. 身為學生，我的 Tool 用到上一個 cell 開的 `sqlite3` 連線，我希望它繼續能用。
5. 身為寫 bot 的學生，我想用 `await agent.arun()`，讓一個慢的回答不會拖住其他人。
6. 身為正在學 agent 如何運作的學生，我想用自己寫的 class 替換組合 prompt 的方式。
7. 身為學生，我希望參數寫成 `book: Book` 的 Tool 收到的就是 `Book`。
8. 身為學生，模型一直送錯參數時，我希望執行會結束，並告訴我原因。
9. 身為手上有 0.7 程式的人，凡是我的程式會被略過的地方，我希望看到錯誤與新的寫法，其餘的寫在升級說明裡。

## 範例

```python
# 0.7.3                                        # 0.8.0
@tool                                          @tool
def shelf(book: Book) -> str:                  def shelf(book: Book) -> str:      # 或 async def
    return book["title"]                           return book.title

class MyAgent(Agent):                          class Pirate(DefaultPromptAssembler):
    def _build_prompt(self, state):                def assemble(self, context):
        return "Talk like a pirate." + ...             messages = super().assemble(context)
                                                       return [Message("system", "Talk like a pirate."), *messages]
agent = MyAgent(model, tools=[shelf])          agent = Agent(model, tools=[shelf], prompt_assembler=Pirate())

class Careful(Agent):                          class Careful(Agent):
    def _dispatch_tool(self, action):              async def _dispatch_tool(self, action):
        ...                                            ...
        return super()._dispatch_tool(action)          return await super()._dispatch_tool(action)

state = agent.run("Where is Dune?")            state = agent.run("Where is Dune?")          # script、notebook
                                               state = await agent.arun("Where is Dune?")   # 伺服器
```

seam 的方法用到 notebook 那條執行緒的東西時：

```python
class Notes(DefaultPromptAssembler):
    def assemble(self, context):                       # db 是在上面的 cell 開的
        row = db.execute("select text from notes").fetchone()
        return [Message("system", row[0]), *super().assemble(context)]

agent.run("...")            # 可以：assemble 在等待的那條執行緒上跑，也就是開 db 的那一條
await agent.arun("...")     # arun 會丟出 sqlite3.ProgrammingError：assemble 在另一條執行緒上跑
                            # 請在 assemble 裡面開連線
```

## 信任邊界與秘密

| 邊界 | 這個 epic 做了什麼 |
|---|---|
| 學生的 Tool、hook、seam class → cantus | 同一個 process，信任程度相同。新的是：學生的非同步程式碼和同一個 process 的其他 `run()` 共用一個 event loop。它可以占住這個 loop（W16）。在裡面呼叫 `sys.exit()` 會結束 loop：共用它的 `run()` 會丟出 T2，之後的會得到新的 loop（I13、I14）。在 `arun()` 之下，它會結束使用者的程式（I21） |
| 模型的回答 → Tool | 和 0.7.3 一樣，參數會依 Tool 的標註驗證；`pre_hook` 改過的也會。現在回答的 JSON 物件外面可以有思考內容或程式碼框。**模型照抄網頁上的物件時，有些 0.7.3 會拒絕的形狀現在會變成 Tool 呼叫**（規格列了兩種，實際上更多，見 `ticket-rules.md` 第 11 條）；回答只有該物件本身時，以前就會 |
| Tool 的結果與錯誤（包括遠端的）→ prompt | 和 0.7.3 一樣，不信任、也不過濾。它們以 `user` 角色的訊息進入，換行會跳脫 |
| Tool 的名稱、說明與 schema（包括從 LangChain、smolagents 或 MCP 匯入的）→ prompt | 和 0.7.3 一樣，不信任、也不過濾。新的是：它們放在 `system` 訊息裡，模型可能更看重。adapter 的頁面會說明 |
| HTTP client、MCP server | 除了 A6 以外不動（屬於 epic `0004-async-surfaces`）。經由 HTTP 呼叫時，仍然不做驗證，也不跑 hook |

這個 epic 不處理任何秘密。它的訊息文字都不含參數、prompt 或 key，0.7.3 原本就會顯示的除外（Tool 錯誤的訊息）。

## 實作決定

- **只有一份實作。** loop 的各個步驟都在 `arun`；`run` 和 `step` 把工作交給每個 process 一個的背景 event loop，然後等待。不使用 `nest_asyncio`。
- **學生的程式碼只有一條規則。** 同步程式碼（名詞見 `traceability.md` 第 1 節）從不在 event loop 上執行：在 `run()` 之下，在等待的那條執行緒上跑；在 `arun()` 之下，每次呼叫有自己的 daemon thread。可以 await 的東西才在 loop 上 await。因此 notebook 裡綁定執行緒的物件在 `run()` 之下能用，Ctrl-C 到得了正在跑的程式，
  寫得沒完沒了的 `def` 也擋不住 loop。等待中的執行緒只供自己那個 `run()` 的 loop 使用；其他 loop 上的程式碼會用新的執行緒，否則會等到一個正在忙的呼叫者（R12）。不使用 `asyncio.to_thread`：十三個永遠不返回的 Tool 就會塞滿它的 pool，而且 process 結束前會等它的執行緒。
- **已經結束的 run 不會再開始任何步驟，** 在它裡面開始的 run 也一樣，不管在哪條執行緒（I19）。每個 run 都知道自己是在哪個 run 裡開始的。
- **從不吞掉訊號**（ADR-0002 維持不變）。`SystemExit` 和 `KeyboardInterrupt` 會通過每一個處理的地方，或在清理後重新丟出。所以非同步程式碼呼叫 `sys.exit()` 時 loop 會結束，下一次 `run()` 會建立新的。這個做法的原型通過了 ADR-0002 的防護測試。
- **loop 的步驟**每一輪依這個順序：組合 prompt、呼叫模型、解析；要呼叫 Tool 時再依序查找、驗證、`pre_hook`、驗證它改過的值、執行、`post_hook`。這就是 ADR-0015 要求的拆分：每一步是一個方法，之後的 epic 再把 seam 放進去。這個 epic 公開的只有 `prompt_assembler` 和 `_dispatch_tool`。
- **`_dispatch_tool` 在 event loop 上執行，** 因為它是 `async def`（2026-12-05 的需求）。在裡面用 `input()` 詢問會拖住其他 run，用到 notebook 的 `sqlite3` 連線則會失敗。（規格建議改用 `def` 的 `pre_hook`；現在改為 `allow_tool`，見 `ticket-rules.md` 第 8 條。）
- **在程式裡執行的模型要輪流使用：** 每個模型物件一把鎖，由正在生成的執行緒自己取得和歸還，不需要 loop 幫忙釋放。**沒有寫明 `in_process = False` 的模型，一律當成在程式裡執行：** 猜錯時只會變慢，不會出錯；反過來的話，兩次生成可能同時使用同一份權重，把狀態混在一起，卻沒有任何錯誤。
  有兩種情況看不出來：學生自己包在另一個 handle 外面的 wrapper，以及 Tool 或 seam 直接呼叫 `model.generate`；頁面會說明。*這改變了 2026-12-05 的需求與當天 ADR-0016 的修訂（「每個 model handle 一把鎖」）：每個 handle 都上鎖的話，伺服器一次只能回答一個人。待使用者確認。*
- **Hugging Face 的生成沒有合作式停止。** 在 `run()` 之下，中斷會直接到達 `generate`。取消 `arun()` 之後，那一次生成會跑完，同一個模型的下一次呼叫要等它。**所以一次永遠不結束的生成，會拖住伺服器上這個模型的所有使用者，** 直到重新啟動。*這改變了同樣兩份文件；改用現在的執行緒做法後，原本的理由大多已不存在。沒有用真的 Hugging Face 模型試過。待使用者確認。*
- **seam 的方法適用同一條規則。** seam 可以依賴的是：在一次 run 之中，呼叫依步驟的順序發生，從不同時有兩個。不能依賴的是：在 `arun()` 之下每次都在同一條執行緒，或一個物件供幾個 run 使用時只有自己在用。*這取代了 2026-12-05 需求中的「不換執行緒」。待使用者確認。*
- **`pre_hook` 之後只驗證它改過的值。** 需求寫的是「再驗證一次」；如果每個值都再驗證，會轉換兩次（攝氏 100 度變成 212，再變成 413.6），或拒絕原本正確的值（`Json`、`Base64Str`）。改過的值會當成模型送來的值來讀。
- **回答的物件外面可以有思考內容、程式碼框或多餘的括號，** 其他都不行。`MLXChatModel` 在模型的結束標記處結束。*這不在需求裡。在完整執行中，Qwen3 1.7B 用較早、較寬鬆的規則有 11／12 題符合預期，用 0.7.3 的規則是 0 題。由使用者決定。*（2026-12-31 已同意。）
- **模型能收訊息時就給它訊息。** `generate_messages` 是在型別上查找的；在 class 的繼承鏈中，`generate` 如果在更後面被覆寫，就用 `generate`，所以不會略過學生自己的 wrapper。同一角色的連續訊息會在送出前合併，任何 assembler 都一樣。agent 使用 Tier 2 的 `Message` 型別；`bridge.py` 和 `chat.py` 裡說 agent 不知道 Tier 2 的句子會修改。`in_process` 由 bridge 轉出，所以 agent 不必依型別分支。
- **會被略過的覆寫，在定義 class 時就報錯，** 會檢查整個 class，包括 mixin。`_dispatch_tool` 回傳 coroutine 或 `None` 時，第一次呼叫就丟出 T10。
- **驗證失敗有自己的類別，** 是 `ToolErrorObservation` 的子類別，計數時不必讀文字。
- **沒有人 await 的地方不接受 async Tool：** 匯出用的 adapter 和 `cantus.workflows` 在呼叫時由同一個輔助函式拒絕。`cantus serve` 會 await 它；這讓 epic `0004-async-surfaces` 少了 endpoint 的那一行，ADR-0016 交給它的其餘部分不變。
- **`_action_name` 留在** grammar 模組裡，仍是私有的（OQ-022 就此結案）。
- **打包：** 依 ADR-0019，以及 K1 到 K8。

## 預設的訊息

見 `traceability.md` 第 4 節。寫法和版面來自兩個小模型的實測（`reports/prompt-trial/`）：八種寫法各 20 則固定的單次回答，再用沒有參與調整的問題跑完整流程。規則的最後一行是之後才改的，因為試過的那一行叫模型拿到一個結果就停。兩個結果決定了現在的樣子：附上填好的範例，比只放佔位文字的規則好；在 Gemma 上，把執行過程寫成對話並附上提醒，比一整段 JSON 好，在 Qwen 上則一樣好。

## 驗收條件

每條 AC 列出的列，都要照 `traceability.md` 所寫成立；除非該列另有說明，`run()` 和 `arun()` 都適用。「條件」一欄只補上列裡沒有定的事。「和 0.7.3 一樣」是指在 0.7.3 上跑同一個測試來確認。時間限制以紀錄中寫明的電腦為準；CI 可以放寬為兩倍，但有對照的項目不行。（判定方式的細節另見 `ticket-rules.md` 第 14 到 16 條。）

| AC | 條件 | 列 |
|---|---|---|
| 01 | 0.7.3 的每一種 Tool 路徑（回答、呼叫、不存在的 Tool、驗證失敗、本體與 hook 丟出例外、`Result(ok=False)`、`max_iterations`），用同一個寫好腳本的模型，在 0.7.3、`run()` 和 `arun()` 得到相同的 stream；驗證失敗時，0.7.3 的類別用 `isinstance` 比較。呼叫 `run()` 500 次後，執行緒最多比第一次之前多兩條 | R1、R2、R9 |
| 02 | 「立刻」是 1 秒內；任何一列都不超過 5 秒 | R3 到 R8、R11、R12 |
| 03 | 在 Tool、兩種 hook、assembler、Pydantic validator、`_parse_action` 和 `generate` 裡確認執行緒 | W1、W3、W7、W8、W13 |
| 04 | 程式碼開始 1 秒後，由父行程或計時的執行緒送出中斷。I1、I5、I18 在 1 秒內、I2、I3 在 3 秒內從 `run()` 丟出 `KeyboardInterrupt`；I2 中需要 1.5 秒的清理有做完；I8 的 Tool 需要 10 秒，但 process 在 1 秒後就結束。之後，每一步都會寫入的清單最多再增加一筆。**對照：** 同一個子行程不送訊號時，3 秒後仍在執行；這些限制不放寬。**無效：** 父行程沒有送出訊號的紀錄。收到訊號卻什麼都沒顯示的子行程算失敗 | I1 到 I8、I15、I18 到 I20、I22 |
| 05 | | I11、I12 |
| 06 | 同一個 process 的第二次 `run()` 在 1 秒內傳回結果 | I3、I13、I14、I18、I21 |
| 07 | 「同一個例外物件」是指 `is` | W9、W10、I17 |
| 08 | 同時開始 N = `min(32, os.cpu_count() + 4) + 1` 個 1 秒的 Tool，全部在 2 秒內結束，且每一個都在之前不存在的執行緒上；有 N 個永遠不返回的 Tool 時，再來的一個 agent 仍在 1 秒內回答，主程式結束後 process 在 1 秒內結束。**對照：** 改用 `asyncio.to_thread` 時，後半會等不到回答 | W1、W7、W13、I9、I10、I16、I19 |
| 09 | 由寫好腳本的模型自己計算同時進行的生成數，最多是 1 或 2。也要試兩個 `ChatModelAsHandle` 包同一個 chat model。T9 在等待 5 到 6 秒之間出現。每個出貨 adapter 的 `in_process` 值都要測。模型建立再丟棄 100 次，不留下任何執行緒 | W3、W5、W6、W11、W12 |
| 10 | | A1 到 A5、A8、W4、W16 |
| 11 | | A6、A7 |
| 12 | T6 出現時沒有呼叫過模型。`fields(Agent)` 是 `model`、`tools`、`soul`、`prompt_assembler`；model、Registry 和 Soul 相同的兩個 agent 相等 | M1 到 M8 |
| 13 | 送到 chat model 的清單整份比對 | D1 到 D7、W15 |
| 14 | (a) 第 4 節的固定 stream 與 fixture，逐字比對。(b) 用完成的程式、預設的 `Agent.run`、出貨的 `MLXChatModel` 和 `mlx-community/Qwen3-1.7B-4bit`（`3b1b1768`），跑 `reports/prompt-trial/loop.py` 的十二題，再加四題需要先後用兩個 Tool 的：符合預期的題數，至少是拆票前最後一次實測的紀錄減二。**對照與無效：** 完整的 0.7.3 跑同樣的題目；它符合預期的超過兩題時就無效。下載模型前先問使用者；沒有模型，或沒有最後那次實測，(b) 就算沒有驗證。完整的回答都要保存。（及格線已改為固定值，見 `ticket-rules.md` 第 15 條。） | M1 |
| 15 | V1 在本體裡用 `type(...) is` 測試 | V1 到 V10 |
| 16 | T5 的那幾行照著打就能用 | O1、O2、O5、O6、O8 |
| 17 | | O3、O4、O7、R10 |
| 18 | | N1 到 N8、V5 |
| 19 | 從建好的 wheel 的 metadata 讀取（K2 到 K4、K7、K8），在 K1 列出的檔案裡搜尋，並看 CI：測試、三個系統的安裝檢查與相依稽核在 3.12 和 3.13 通過，測試在 3.14 通過；3.15 會跑，但可以失敗（ADR-0019） | K1 到 K4、K7、K8 |
| 20 | 每一行與每個新名稱在兩份文件裡都找得到，程式有變的附上新舊寫法。每一頁由審查者確認下面清單要求的句子；頁面的程式碼在 CI 執行的清單裡 | K5、K6、K9、A9、M9、V11 |
| 21 | **真實的環境**（ADR-0018）：由該票最後一個改到 `cantus/` 的 commit 建出 wheel，裝在 checkout 以外；每份紀錄寫明 commit、`cantus.__file__`、Python 與系統。(a) macOS 和 Linux 上的 script（CI 的 runner）：R1、R4、W7、I1 到 I5、I8、I13、I18。(b) `windows-latest`，3.12 和 3.13：I1、I2、I8 與對照。(c) macOS 上的 Jupyter kernel，有和沒有 `nest_asyncio`：R3、W7、W8、I1。(d) uvicorn 上的 `cantus serve`：A6。(e) 用 `arun()` 再跑一題需要 Tool 的 AC-14 (b)：回答裡有 Tool 給的事實 | 列出的各列 |
| 22 | | P1 到 P4、P6 到 P9 |
| 23 | 每個新名稱都能從 `cantus` 匯入；父類別、是否 frozen、欄位名稱都和第 2 節一樣 | 第 2 節 |

## 會影響舊程式的改變

| # | 0.7.3 | 0.8.0 | 該怎麼做 |
|---|---|---|---|
| B1 | Python 3.10、3.11 | 3.12 以上 | 安裝較新的 Python，或留在 0.7.3 |
| B2 | 參數 `book: Book`、dataclass、裝著它們的容器，以及這些參數的預設值，收到 dict | 收到物件 | `book["title"]` 改成 `book.title` |
| B3 | hook 收到的這類參數是 dict | 是物件 | 同上 |
| B4 | `pre_hook` 傳回的內容不檢查就交給本體 | 驗證它改過的值；少了參數是錯誤；不認得的名稱會丟掉，除非 Tool 有 `**kwargs` | 傳回所有必要的參數；要改值時，改成模型會送的樣子 |
| B5 | `def _dispatch_tool`，也可以直接呼叫 | 必須是 `async def`，否則報錯；它在呼叫者以外的執行緒上跑 | 照 T5 改；`input()`、`sqlite3` 和 `agent.run()` 改放到 `allow_tool` |
| B6 | 可以覆寫 `step` | 報錯 | 照 T3 改 |
| B7 | 可以覆寫和呼叫 `_build_prompt` | 移除；覆寫會報錯 | 照 T4 改；想看 prompt 時用 `agent.prompt_assembler.assemble(PromptContext(...))` |
| B8 | prompt 是一整段 JSON 文字 | 是有角色的訊息，用詞不同，Tool 列在 `system` 訊息裡 | 程式依賴這段文字時，寫自己的 assembler |
| B9 | `max_retries` 沒有作用，什麼值都接受 | 同一個 Tool 計數到第四次失敗就結束（中間成功會重新計數）；不是 0 以上的整數就報錯 | 調高它，或處理最後一個事件 `MaxRetriesObservation` |
| B10 | 驗證失敗是 `ToolErrorObservation` | 是它的子類別 | 用 `isinstance` 的不必改；用 `type(x) is` 的要改成新名稱 |
| B11 | extra `runtime` 和 `all` 會安裝 `outlines` | 由 extra `outlines` 安裝 | 安裝 `cantus-agent[outlines]` |
| B12 | （已取消：Tool 設定的 context variable 在 `run()` 之後仍然看得到） | | |
| B13 | Tool 傳回它收到的物件時，模型看到 dict | 看到該物件的文字 | 傳回 dict 或文字 |
| B14 | 物件外面有思考內容、程式碼框或多餘括號的回答是錯誤 | 採用該物件 | 不必做什麼 |
| B15 | 兩條執行緒可以同時用學生自己寫的同一個 handle 生成 | 一次一個 | 模型在伺服器上時，在 handle 上設 `in_process = False` |
| B16 | 自己寫的 SIGINT handler 返回後，執行會繼續 | 正在跑的 Tool 結束後，以 `KeyboardInterrupt` 結束 | 在 hook 裡檢查 handler 設的旗標，或在別的執行緒跑 agent |
| B17 | `fields(Agent)` 有三個名稱 | 有四個；`dataclasses.replace` 會把 `prompt_assembler` 交給自訂的 `__init__` | 讓它接受這個參數 |

另外補上的改變見 `ticket-rules.md` 第 13 條。

不影響舊程式、但會寫進升級說明的：所有新名稱；seam 和 hook 可以寫成 `async def`；寫在覆寫的 `run` 裡的檢查，改用 `arun()` 後會被略過，所以應該放到 `arun`；以及 `arun()` 的限制：綁定執行緒的物件會失敗、取消後 Tool 仍會跑完、執行緒數量沒有上限、`sys.exit()` 會結束程式。

## 會修改的頁面

以下在 `docs/site/`，每一頁都有 `zh-tw/` 的對應頁。後面是該頁至少要說明的事。

| 頁面 | 要說明 |
|---|---|
| `core/agent.md` | `arun`；`max_retries` 的作用；Ctrl-C；W5、W16、I10、I15、I16、I21、R7；在 `await arun()` 時按 Jupyter 的停止鈕，要等正在跑的 Tool 結束才生效；O7 |
| 新的 prompt assembler 頁 | M2、M7、M9、D1 到 D7、範例 `Pirate`、給不接受 `system` 角色的模型用的 assembler |
| `protocols/tool.md`、`analyzer.md`、`validator.md`、`debug.md` | `async def`；收到的是物件；V4、V11、A9；哪些會計數 |
| `protocols/identity.md` | 用 assembler 取代 `_build_prompt`；Soul 是 `system` 訊息的開頭 |
| `protocols/adapters.md`、`protocols/workflows.md` | T8；Tool 的說明放在 `system` 訊息裡 |
| `protocols/serve.md` | A6 |
| `core/event-stream.md`、`cookbook/errors.md` | 兩個新的 observation；回答裡可以有什麼 |
| `cookbook/patterns.md`、`overview.md`、`quickstart.md`、`quickstart-agent.md` | 提到 `max_retries`、`pre_hook` 和 dict 的地方 |
| `model-providers.md` | `in_process`；格式說明已經在 prompt 裡；會先思考的模型；`mx.random.seed` 影響不到 `arun()` |
| `quickstart-desktop.md`、`quickstart-providers.md`、`tui.md` | Python 3.12 |

此外還有 `README.md`、`README.zhTW.md`、`docs/quickstart-desktop.md`、`AGENTS.md` 和自動產生的 `docs/api/`。凡是把 Colab 當成執行 cantus 的地方的頁面，都要寫明這個版本沒有在那裡驗證過。channel 的頁面不動（OQ-011）。

## 測試決定

- 測試看的是 stream、執行緒、例外和訊息，不看內部的輔助函式。它們呼叫 `Agent.run`、`arun` 和 `step`，並傳入 Tool、hook、assembler 和寫好腳本的模型；沒有測試伸進 runner 內部。
- 中斷的測試會啟動子行程，先還原 SIGINT 的 handler（shell 的背景工作會忽略它，第一次的原型測試就因此沒有意義），並且一定跑對照。
- Jupyter 的測試用 `jupyter_client` 驅動 kernel；nbclient 就建立在它上面，它還能送出中斷並回答 `input()`。Colab 自己的 ipykernel 版本沒有試過（OQ-015）。
- 可參考的既有測試：`tests/test_agent_run.py`、`tests/test_agent_tools.py`、`tests/legacy/test_dispatch_override_guard.py`、T-0083 的中斷測試、`reports/prototype-loop/`、`reports/windows-ctrl-c-probe/`。

## 額度

| 項目 | 上限 | 實測 | 由誰檢查 |
|---|---|---|---|
| `run()` 比工作本身多花的時間 | 每次 2 ms | 3.13 為 0.1 ms，3.14 最多 0.9 ms | AC-01 的 500 次呼叫 |
| 等待時，至少多久檢查一次訊號 | 0.1 秒 | 依實作 | AC-04 |
| 中斷後的清理時間 | 2 秒 | 依實作 | AC-04 |

## 這個 epic 沒有驗證的事

- Colab（任何版本），以及在那裡用 4-bit 的 Gemma 4（OQ-015）。ADR-0015 的這個目標仍然延後。
- Gemma 能用：Gemma 3 1B 的 12 次執行只有 3 次符合預期。
- 模型多常以前面說的形狀照抄網頁上的物件。
- 預設 prompt 用在 HTTP 後面的模型（Ollama、OpenAI、Anthropic、Google），或實測的兩個以外的任何模型。chat template 不接受 `system` 角色時，模型會丟出例外；說明裡有不使用它的 assembler。
- Windows 和 Linux 上 Jupyter 的停止鈕；Windows 上互動式 Python 的 Ctrl-C；在 request 裡呼叫 `run()` 時 uvicorn 的 handler。
- Hugging Face 在 `run()` 和 `arun()` 之下的生成、中斷時會怎樣，以及取消後會繼續多久。
- 在 `arun()` 之下，Tool 使用圖形介面套件（`turtle`、`tkinter`）：這類套件需要主執行緒（只讀過，沒有執行過）。

## 不在範圍內

MCP adapter、經由 HTTP 的驗證與 hook（epic `0004-async-surfaces`）；bot 介面與 channel 的 cookbook（OQ-011）；原生的 tool calling（OQ-004）；非同步的模型 provider；一輪裡呼叫好幾個 Tool；streaming；codemod（OQ-014）；移除 0.7 的別名。
