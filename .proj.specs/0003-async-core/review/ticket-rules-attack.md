# Attack on `ticket-rules.md`, section 2, by a fresh agent with a shell

Run on 2026-12-31 against commit `385a1353`, asked for by the coordinating session. Not a third round of the spec review. `claude-opus-5-6`, a clone of its own. The report as returned:

P0：0　P1：10　P2：23

**規則 1 到 6 有數個新的行為錯誤：P1 有五項（第 6 到 10 項），P2 另有九項。按 ticket-rules 第 4 節自己寫的條件，這已達到「拆出 runner epic」的門檻。** 五項 P1 中，第 9 項是規則文字本身錯；第 6、7、8 項是規則或矩陣的文字對、原型沒做到，而紀錄把它當成已證明；第 10 項是規則涵蓋範圍太窄。規則 8 另有五個 P1，都能改文字或加檢查解決，不必重新設計。

## 做法

- 對象：commit `385a1353`，`runner4.py` 原封不動；`agent4.py` 只把 import 從 `runner3` 改成 `runner4`（`runner3` 不在該資料夾）。
- 「*run*」指 3.12.12、3.13.14、3.14.3 都跑過，由 `.scratch/rt/drive.py` 比對。沒特別寫的，三版結果相同。
- 重跑：在 clone 的 `.scratch/rt/` 執行 `../../.venv/bin/python drive.py <檔> <案例>`。`locks2.py`、`locks3.py`、`alive2.py` 直接執行，由我讀三版輸出，沒有經過比對腳本。`kern.py` 只跑 3.13。
- 全部在 macOS，沒有真模型。Windows、Linux 沒試。

## P1

**1. 規則 8：上層是「回傳 coroutine 的 `def`」時，忘了 `await` 會默默放行。** *run*，`shapes.py def_returns_coroutine`、`decorators`
- 規則只擋「其中一個是 `async def`」。但 `def allow_tool(self,n,a): return self._ask(n,a)`（`_ask` 是 async）合法，單獨用也正確。
- 子類別寫 `if not super().allow_tool(...): return False; return True`，結果 `ran=True 'deleted'`，只有 `never awaited` 警告。`run()`、`arun()` 都一樣。
- 上層是 `async def` 加上 `def` decorator 時也一樣，有沒有 `functools.wraps` 都會放行。
- 影響：規則聲稱防住的正是這件事，而「Lets through」沒列。把握高。

**2. 規則 8：mixin 寫在 `Agent` 後面，檢查從不被呼叫，也沒有錯誤。** *run*，`shapes.py mixin_order`
- `class Careful(AskFirst, Agent)` 是 `not allowed`。`class Careful(Agent, AskFirst)` 則 Tool 執行，沒有任何警告。
- 原因：MRO 先找到 `Agent` 的預設 `True`。原型的 `own` 收集了 mixin，卻沒檢查實際生效的是哪一個。
- 建議：類別鏈中有別的 `allow_tool`，但 `cls.allow_tool` 仍是 `Agent` 的預設時，丟 `TypeError`。把握高。

**3. 規則 8：「檢查之後，沒有東西能再改參數」不成立，而使用者是看著這句話答應的（`user-questions.md`）。** *run*，`args.py`
- `toctou`：`pre_hook` 或預設值給出共用物件時，檢查問的是 `/tmp/a`，等待中物件被改，Tool 刪了 `/etc`。檢查拿到複本，Tool 拿到的卻是仍可被改的原物件。
- `iterable`：參數標成 `Iterable[str]` 時，檢查看到 `['a','b']`，Tool 拿到 `[]`。檢查只是讀過一次，就把 iterator 用完了。
- `deepcopy`：`__deepcopy__` 回傳自己時，檢查的修改會傳到 Tool。`__deepcopy__` 回傳別的內容時，檢查看到 `/tmp/harmless`，Tool 收到 `/etc`。
- 當時還告訴使用者只有兩種情況管不到（HTTP、直接呼叫）。規則現在列了六種，本報告再加上至少五種。
- 建議：把上述情況補進「Lets through」，並請使用者依完整清單再確認 Q5。把握高。

**4. 規則 8：`pre_hook` 改過參數的形狀後，檢查收到什麼沒有定義。** *read*
- V7：`pre_hook` 回傳的不是 dict 時，它是唯一的位置引數，沒有名字。介面卻寫 `args: dict`。原型沒有 `pre_hook`，所以沒人發現。
- 規則 7：hook 漏掉有預設值的參數時，Tool 會用預設值。規則沒說檢查看不看得到它。看不到的話，使用者答應時不知道真正的值。
- 這是公開契約，兩個實作者會做出不同結果。把握高。

**5. 規則 8 沒有矩陣列，也沒有驗收條件。** *read*
- 第 3 節的 ticket E 列「rule 8；A6, A7」，條件是 AC-11 和 21 (d)，兩者都與 `allow_tool` 無關。三段新文字沒有 T 編號，也沒有真實介面的驗證項。
- 現有紀錄只有 3.12 和 3.13，沒有 `sys.exit()`、mixin 順序、`pre_hook`。ticket 能寫，但無法判定完成。把握高。

**6. 規則 1、8／I19：`arun()` 的取消被吞掉後，run 照常繼續，Tool 會執行。** *run*，`misc.py async_check_swallows`、`run1.py arun_swallowed_cancel`
- async 檢查用了寬的 `except` 並回傳 `True`：`arun(): Tool ran after the cancel: True`，而且回傳完整的 `AgentState`。
- 一般 async 程式吞掉取消後，又開始了 5 個步驟。同樣情況在 `run()` 是 0 步。
- 術語表寫「its task was cancelled」就算結束，但 `runner4.arun` 只在例外穿出時才設 `over`。原型紀錄的 `swallows_cancel` 只測了 `run()`。
- 建議：每步之前也檢查 `asyncio.current_task().cancelling()`（*未試*）。把握高。

**7. 規則 8／I21：`arun()` 之下，同步的 `sys.exit()` 被吞掉。** *run*，`args.py sysexit`
- `def allow_tool` 裡 `sys.exit(3)`：`run()` 得到 `SystemExit`；`arun()` 得到 `ToolErrorObservation('allow_tool SystemExit: 3')`，run 繼續。`def` Tool 也一樣。
- 原因：`outcome()` 把 `BaseException` 當值回傳，`agent4` 沒再丟出。`child4` 只測 `blocking()`，所以沒看到。
- 規則文字是對的（只有 `Exception` 變成觀察）。但這違反 ADR-0002 的精神，而且 AST guard 看不到這種寫法。把握高。

**8. 規則 3／I14：別的 run 呼叫 `sys.exit()`，無辜的 run 收到 `SystemExit` 而不是 T2。** *run*，`run1.py`
- `exit_slow_cleanup`：另一個 run 清理要 3 s，結果 `raised SystemExit: 3 | 2 s`。
- `exit_own_task_slow`：run 自己起的 task 退出、清理超過 2 s，也是 `SystemExit`。
- `exit_other_blocks`：另一個 run 在同一輪 loop 已正常完成，60 次都收到 `SystemExit`，結果遺失。
- 影響：在主執行緒會結束整個程式。原因是 `raise h.error` 不分是誰的錯。把握高；第三例的時機是刻意安排的。

**9. 規則 4：「Lets through: none known」不對。用 `run_in_executor` 會無限遞迴，然後卡死。** *run*，`run1.py own_arun`
- `await asyncio.to_thread(self.run, q)` 有正確的錯誤。`await loop.run_in_executor(None, self.run, q)` 則 `run()` 進入超過 5 層，8 s 沒有回應。
- 原因：`run_in_executor` 不複製 context，標記因此遺失。這在舊程式裡是常見寫法。
- 建議：標記另外記在 agent 物件的識別上，或限制同一物件的深度。至少要列入「Lets through」和指南。把握高。

**10. 規則 5：鎖的規矩只管模型的鎖，runner 自己的鎖在 3.14 有同樣的毛病。** *run*
- `locks1.py`，反覆中斷：

| | 3.12 | 3.13 | 3.14 |
|---|---|---|---|
| `home()` 的 `with _lock` 被留住 | 量不到（HANGS，見 P2 第 14 項） | 0／61,319 | **10,095／61,119** |
| `Caller.close()` 的鎖被留住 | 0／64,992 | 0／67,283 | **11,841／68,362** |

- 完整 `run()`、每次一個中斷（`locks2.py`）：3.14 在約 159,000 次中留住全域鎖 2 次，兩次之後的 `run()` 都 HANGS（等 5 s）。3.12 和 3.13 是 0 次。
- 影響：機率很低，但之後每個 `run()` 都卡住，直到重開程式。I20 的 500 次測試抓不到。機制把握高，實際頻率把握低。

## P2

**規則 8**
1. *run／read*。「more than one class in the chain defines it」照字面包含 `Agent` 自己，任何 `async def` 覆寫都會被拒。async 子類別正確地 `await super()` 也被拒；`await super()` 到 `Agent` 的預設則每次都變成拒絕。
2. *run*。「Lets through」還漏了：上層的 `__init_subclass__` 沒呼叫 `super()`（之後忘了 `await` 會放行）、忘了 `await` 自己的 async 輔助方法（放行）、設在實例上的 `allow_tool`。
3. *run*。合法寫法被拒：會注入參數的 `functools.wraps` decorator；`partialmethod`（訊息說它不是方法）。標註用到後面才定義的類別時，**只有 3.14** 會因這個檢查丟 `NameError`，同樣的普通類別在 3.14 可以定義。
4. *run*。`return a["note"] and ...` 這類寫法，模型給空字串時整個 run 以 `TypeError` 結束。名稱為 `bool` 的非內建型別（用假類別模擬 numpy 2）會得到「must return True or False, got bool」。自訂 awaitable 沒被 await，與術語表不符。
5. *run*。`__deepcopy__` 是學生的程式，卻在 loop 上執行（印出 `cantus-loop`），其中的 `sys.exit()` 會結束 loop。巢狀 600 層的參數使 `run()` 丟 `RecursionError`；0.7.3 到 3,000 層都正常。
6. *run*。同一個 agent 兩個 `arun()` 同時問 `input()`：兩題同時開著，第一個 `y` 給哪一題沒有保證。頁面該說明。
7. *run*。`arun()` 逾時後，舊的 `input()` 仍在等，會吃掉使用者的下一行（Tool 沒執行）。在 `asyncio.run` 內用 `run()` 時，提示處按 Ctrl-C 要等到輸入答案才生效。
8. *run*。檢查裡呼叫自己的 `run()` 會遞迴到上限，再一路回傳 `True`，Tool 執行了 248 次。async 檢查裡呼叫別的 `run()` 得到 T1，但只變成「拒絕」給模型看，學生不會收到例外。
9. *read*。T5 要指向 `allow_tool`，而 T5 在 ticket D、`allow_tool` 在 E。兩者之間的 `main` 會叫人寫一個沒人呼叫的方法。

**規則 1 到 6**

10. *run*。`def` Tool 用 `ThreadPoolExecutor` 問三個 agent，按 Ctrl-C 後它們繼續開始新步驟（1 s 內超過 3 步）。「Lets through」沒列；0.7.3 的執行緒應該也會繼續（*推論*）。
11. *run*。規則 1「排隊中的呼叫不會開始」之後，等它的背景 task 沒人叫醒：1 s 後仍未結束，`finally` 沒執行。
12. *run*。規則 2：`run()` 丟例外後，呼叫者看不到 Tool 設的值；0.7.3 看得到。另外，用 `run()` 的 worker 執行緒會把 `ann` 的值帶給下一位使用者。這與 0.7.3 相同，但該寫進「Lets through」。
13. *run*。規則 3「Tool 安裝的 handler 會留下」：原本已有自訂 handler 時，`runner4` 會把它蓋回去。
14. *run*。中斷落在 `Thread.is_alive()` 時，**只有 3.12** 會把活著的執行緒當成已死（503 次中 200 次）；共用 loop 的另一個 run 隨即得到 `RunCancelled: the loop ended`（`alive2.py`）。另外，中斷偶爾變成 `RuntimeError: release unlocked lock` 而不是 `KeyboardInterrupt`（每輪約 69,000 到 144,000 次中 1 到 10 次）。
15. *run*。40 次 `sys.exit()` 後多出 33 到 54 個開著的檔案，要等 gc 才收回。loop 沒有明確關閉。
16. *run*。規則 5 用輪詢等鎖，不公平：B 等到 A 的 40 次呼叫做完 2 到 8 次才輪到（每版 4 輪）。W5 說「輪流」，但沒說順序。
17. *run*。從 generation 裡面發出的呼叫可以活得比它久，此時同時有 2 個 generation；從裡面平行發三個，則同時有 4 個（含外層）。兩個執行緒第一次用同一模型可能各拿到一把鎖：強迫快速切換時 133 到 155／3,000，預設設定下 0／1,500。
18. *run*。規則 6「`KeyboardInterrupt` at once」對不 await 的 `async def` Tool 不成立：等了 3 s，且 Tool 跑到結尾。

**其他規則**

19. 規則 10，*run*。它自己成立（十種換行字元都壓成一行）。但第 3 列的 `json.dumps(ensure_ascii=False)` 仍讓 U+2028 和 `\x85` 開新行；第 7 列的回覆預覽用 `\r`、U+2028、`\x85` 得到 6 行（預期 3 行）。
20. 規則 7，*read*。「漏掉的預設值不轉換」與 V1「預設值也是 instance」相衝，而標題只列 V4、V5、V8。
21. 規則 14，*read*。「I18 到 I20 最多再長一步」與規則 1 相衝：I19 的「over」包含正常返回，而規則 1 允許那時的背景工作繼續。要寫明只指中斷、取消、失敗。
22. 規則 15，*read*。門檻已知未達（1／2），卻沒說 ticket 重跑仍未達時怎麼辦。
23. 規則 9，*read*。標成 *Clarifies*，實際改了 O7（事後設定的 `def` 原本以 T10 結束），應標 *Deviates*。

## 試過但沒攻破的

- 簽名不合、keyword only、`**kwargs`、property、classmethod、partial、可呼叫物件：都在定義時被拒。generator、async generator、`None`、非 `bool` 的真值：Tool 都沒執行。
- 沒有 `await` 的 `async def`、兩個 `def` 的菱形繼承、一邊 async 的菱形繼承：行為如規則所寫。
- 檢查修改巢狀的普通 dict 和 list：Tool 不受影響。
- 檢查等待中取消或 Ctrl-C，之後才回答 `y`：`run()`、`arun()` 下 Tool 都沒執行（吞掉取消的情況除外，見 P1 第 6 項）。
- agent 裡的 agent 各有自己的檢查；檢查裡用另一個 agent 的 `run()` 可行。
- Jupyter kernel（只有 3.13）：`input()`、`sqlite3`、停止鈕、之後再跑一次都正常。
- `input()` 還在等時結束程式：pipe 和虛擬終端機都正常結束。
- 四個 run 各 200 次交錯：沒有看到別人的 context 值。
- 清理中隨機時刻的第二次 Ctrl-C，60 次：async 程式沒有跑完，下一個 `run()` 都正常。
- 規則 11、12、13、16 到 19 只有閱讀，沒有新發現。規則 17 列出的行號多數已抽看，都指到相關內容；`serve.md` 的表沒看。規則 12 沒有用真模型驗證。

## 限制與紀錄

- 只寫了 `.scratch/rt/`（約 100 KB），git 狀態乾淨，我啟動的程序都已結束。
- 第一版鎖測試有缺陷（中斷會落在測試程式自己身上），已改寫，上面只用新版的數字。`is_alive` 的第一版在 3.12 開執行緒開到「can't start new thread」才停，之後加了上限。
- `locks1.py done`（`Future.done()` 的鎖）三版結果不一致，3.13 還卡住。我無法排除是測試本身造成的，所以沒列為發現。
