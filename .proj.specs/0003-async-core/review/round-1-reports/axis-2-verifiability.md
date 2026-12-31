# Stage 3 規格審查：epic 0003-async-core，軸 2（Verifiability），第 1 輪

Packet commit：`c52989a3426e22f474ca6f6f4de354191efc1403`。已核對 branch ref `specs/0003-async-core` 指向這個 commit。我沒有 shell，看不到 working tree 有沒有未 commit 的變更。

**結論：P0 0 件、P1 14 件、P2 16 件。**

以下 `T` 指 `.proj.specs/0003-async-core/traceability.md`，`S` 指同目錄的 `spec.en.md`。全部是 *read*，我沒有執行任何東西。引用 prototype 的輸出時，寫明是哪個檔案記錄的 *run*。

## 1. Inputs read

| # | 狀態 |
|---|---|
| 1 `spec.en.md` | read |
| 2 `traceability.md` | read |
| 3 ADR-0016、ADR-0015（含 amendments） | read |
| 4 `requirement.md` | read |
| 5 `reports/user-questions.md` | read |
| 6 `prototype-loop/`：README、`runner.py`、`results-caller.txt`、`results-kernel.txt` | read |
| 7 `prompt-trial/README.md` | read |
| 8 `windows-ctrl-c-probe/README.md` | read |
| 9 `AGENTS.md`、`CONTEXT.md` | read |
| 10 ADR-0013、0017、0018、0019 | read |
| 11 `review.md`、`workflow.md` | read |
| 12 OPEN-QUESTIONS：OQ-010、011、013、015、019、022 | read（OQ-015 讀到第 739 行） |
| 13 `core/agent.py`、`observation.py`、`registry.py`、`protocols/tool.py`、`debug.py`、`_common.py` | read |
| 14 `model/bridge.py`、`chat.py`、`loader.py`、`providers/mlx.py` | read |
| 15 `serve/app.py` 的 `_register_tool_endpoint`、`serve/introspection.py`、`adapters/` 全部 11 個檔 | read |
| 16 `tests/test_agent_tools.py`、`tests/legacy/test_dispatch_override_guard.py`、`tests/test_tool.py` | read |
| 17 `core/agent.md`、`identity.md`、`analyzer.md`、`pyproject.toml`、`test.yml` | read |

**另外讀的檔案**
- `prototype-loop/`：`child.py`、`child2.py`、`kernel.py`、`agentp.py`、`suite.py`、`results-script.txt`、`results-other.txt`
- `prompt-trial/`：`loop.py`、`trial.py`、`results-loop.txt`、`results-single.txt`
- `windows-ctrl-c-probe/`：`ctrl_c_child.py`、`ctrl_c_parent.py`、`results.txt`
- `cantus/grammar/tool_call.py`、`cantus/core/event_stream.py`、`docs/agents/runtime.md`、`cross-platform-install.yml`、`supply-chain.yml`
- 用 Grep 查了 `docs/site/`、`README*`、`CHANGELOG.md`、`docs/`、`scripts/`、`tests/`

**揭露：** host 自動載入了 CLAUDE.md、AGENTS.md 與 auto-memory 索引。沒有任何 finding 以 memory 為依據。我沒有開啟 `review/round-*`。

## 2. Completion status

`complete`。

## 3. Findings

AC 表裡沒有「appropriately／reasonably／as needed／where possible」這類字。最接近的是許可句與「不承諾」，見 F9。我認為下列各點都能在 ticket 或一次修訂內解決，所以沒有要求 P0。

### P1

**F1. AC-14 的真模型門檻沒有可用的 protocol，而且它的依據是用別的解析規則量的**
- 位置：S:128（AC-14）、S:98-99；`prompt-trial/README.md:28-37`；`prompt-trial/loop.py:28-52`；T:148-157（P2 到 P5）
- 違反：pass 條件依賴規格沒有固定的值；stage-8 protocol 沒有在 prototype 上跑過（workflow.md stage 2「Untried stage-8 surfaces」）。
- 證據（*read*）：
  1. README 寫明 11/12 用的是「an earlier form of the reading rule, the first object behind a thinking block, **wherever it stands**」。`loop.py:42` 取 `</think>` 之後第一個 `{`，前面有文字也收，沒關閉的 thinking 也收。定稿規則 P4、P5 正好拒絕這兩種。S:99 卻寫「ends 11 of 12 as wanted **with it**」。定稿規則在完整 run 的成績沒有人量過，門檻 9 沒有依據。
  2. `loop.py` 在完成的程式上會壞。第 52 行是同步的 `s.stream.append(a._dispatch_tool(o))`，`_dispatch_tool` 改成 `async def` 後會 append 一個 coroutine，`EventStream.append` 會丟 `TypeError`（`event_stream.py:25-29`）。它也自己組訊息、自己跑迴圈，不經過 `Agent.run` 或 `DefaultPromptAssembler`。
  3. AC 沒寫：最多幾回合（`loop.py` 是 5，`run()` 預設 8）、thinking 開或關、每則回覆的 token 上限、greedy、量化版與 revision、「as wanted」的判定式。這些只散落在 README 與腳本裡。
- 影響：同一份實作，換 5 或 8 回合、換 token 上限，就可能一次過一次不過。
- 信心：high。等級：**P1**

**F2. AC-14 的對照組沒有跑過，vacuity rule 也含糊**
- 位置：S:128「Vacuous when the control on 0.7.3 ends any run as wanted」
- 違反：stage 2 要求 dry run 附對照組。
- 證據（*read*）：`results-loop.txt` 的「parser strict 0/12」用的是**新**wording `turns_remind` 配舊 parser，不是 0.7.3。真正 0.7.3 prompt（`today`）只有 20 題單次回覆 0 分，而且 thinking 關閉（`results-single.txt:1`、README 第 8 行）。「control on 0.7.3」可以是 0.7.3 的 `Agent.run`，也可以是舊 parser 配新 prompt，規格沒說。另外，12 題裡有 4 題只要出現任何 final answer 就算對（`loop.py:15,54`，`want is None`），對照組碰巧答對一題，整條就變成無效。
- 影響：驗證時可能選錯對照組，或因一題巧合而無法下判斷。
- 信心：high。等級：**P1**

**F3. AC-14「equal section 4's for its fixed streams, character by character」：section 4 沒有任何 fixed stream**
- 位置：S:128；T:207-232
- 違反：pass 條件依賴規格沒有固定的值。
- 證據（*read*）：section 4 只有對照表與 rule，沒有輸入 stream，也沒有預期輸出。逐字比對還缺這些：
  - 第 1 列「one line of JSON per Tool」沒說是否 ASCII-escape，第 3 列卻特別說了。中文說明的 Tool 會有兩種結果。
  - 「in the order of the Registry」可以是登記順序，也可以是 `spec_for_llm()` 的字母序（`registry.py:194`）。
  - 「what JSON does not know as text」可以是 `str()` 或 `repr()`。
  - 「the Soul's text」沒有指名 `to_system_prompt()`。
- 影響：測試作者自己決定預期值，這條就變成自我驗證。
- 信心：high。等級：**P1**

**F4. T5 照字面輸入不會動，但 AC-16 要求「typed as written, works」**
- 位置：S:130（AC-16）；T:47（T5）；對照 S:49-51
- 違反：兩個都已固定的內容無法同時成立。
- 證據（*read*）：T5 只給 `async def _dispatch_tool(self, action)` 與 `obs = await super()._dispatch_tool(action)`，沒有 `return obs`。照打會回傳 `None`，`EventStream.append(None)` 會丟 `TypeError`（`event_stream.py:26-29`）。spec 的範例有 `return await ...`，T5 沒有。O5 的訊息也要沿用 T5 的寫法。
- 影響：不是 AC-16 失敗，就是審查者自己補上 `return` 而放行。學生照錯誤訊息改，也會得到新錯誤。
- 信心：high。等級：**P1**

**F5. AC-04 的 vacuity rule 可能讓真的失敗被判成「無效」；照直覺做的回報方式還會改變受測條件**
- 位置：S:118（AC-04）；T:96（I1）、T:99（I4）
- 違反：vacuity rule 必須能區分「沒測到」與「失敗」。
- 證據（*read*）：
  1. 規則要求「the child reports that the signal arrived」，沒說怎麼回報。最自然的回報是 child 收到 `KeyboardInterrupt`，但那正是 I1、I2、I3、I5、I8 要驗的結果。實作若吞掉訊號，child 就不回報，於是記成 vacuous 而不是 fail。
  2. 若 child 改裝自己的 SIGINT handler 來回報，I1 的前提「SIGINT's handler is Python's own」就不成立，實際測到的是 I4（「another handler is installed」）。`runner.py:108-112` 正是依 handler 走不同分支。
- 影響：最重要的 Ctrl-C 行為（user story 3）可能退步而不被判為失敗。
- 信心：high（邏輯）。等級：**P1**
- 建議：由父行程記錄送出訊號，或用 `signal.set_wakeup_fd` 這類不換 handler 的方法。

**F6. AC-08 的 2 s 分不出規格要求的作法與它否定的作法**
- 位置：S:122（AC-08）；T:77（W1）、T:111（I16）
- 違反：pass 條件依賴規格沒有固定的值（CPU 數量）；沒有 vacuity rule 或對照組。
- 證據：`results-caller.txt:6,50` 記錄（*run*）：被否定的 `to_thread` 是 2.01 s，每次一條 daemon thread 是 0.51 s，在 12 條 thread 的電腦上。asyncio 預設 pool 是 `min(32, CPU+4)`（*read*，Python 標準行為），所以 10 核以上時 40 個只要 3 輪，約 1.5 s，用 pool 也通過。「13 個不返回，第 14 個在 1 s 內回答」同理：10 核以上的 pool 有 14 條以上，不會塞滿。加上 S:171 允許放寬三倍（6 s），第一項完全沒有鑑別力。只剩「process ends within 1 s」可能抓到。
- 影響：實作退回 pool 仍可能大多通過；結果隨機器改變。
- 信心：high。等級：**P1**
- 建議：上限改成遠低於 2 s、卡住的數量依 CPU 數計算，或直接檢查每次呼叫的 thread 是新的。

**F7. AC-08、AC-09、AC-06、AC-02 只寫幾個例子，沒說「each row holds」，指到它們的列有一部分沒有 pass 條件**
- 位置：S:116、120、122、123；T:64、74-88、95-109
- 違反：每一列都要能由它的 AC 判定。
- 證據（*read*），沒有被 AC 文字涵蓋的列：
  - AC-08：W7 的 arun 半邊（`ToolErrorObservation` 含 `ProgrammingError`）、W2 的 arun 半邊、W13 的順序與「never two at once」、I9 的 `CancelledError`、I10 的「at once」。
  - AC-09：W12（取消能結束等待，其他呼叫繼續等）、W3 的「which also loads it when it is not loaded」。
  - AC-06：I13 的「`SystemExit` from `run()`」、I14 的「the run goes on」。AC 只看第二次 `run()`。
  - AC-02：只說「returns the same result」，沒說與什麼相同；R4「side by side」、R7「holds up that loop」沒有判準。
- 影響：AC 可以打勾，而這些列從未驗證。W12 是 S:90-91 請使用者確認的重要後果，卻沒有判準。
- 信心：high。等級：**P1**

**F8. I10「`CancelledError` at once」沒有數字，也沒固定取消怎麼送達；packet 自己的紀錄顯示有一條路徑不成立**
- 位置：T:105（I10）；S:122（AC-08）；S:188
- 違反：pass 條件依賴規格沒有固定的值。
- 證據：`results-kernel.txt:11,24,37,50,63,76,89` 記錄（*run*）：在 Jupyter 對 `await arun()` 按中斷、同步 Tool 執行中時，`CancelledError` 要 2.7 到 2.8 s，`daemon` 模式也是 2.7 s，不是約 1 s。`prototype-loop/README.md:29-31` 也寫「took effect only when the running Tool had ended」。在 script 裡則是 1.01 s（`results-caller.txt:44`）。用 `task.cancel()` 測會過，用 Jupyter 停止鈕測會不過。S:188 只列 Windows 與 Linux 的停止鈕未驗證，沒提 macOS 已經量到這個結果。
- 影響：同一條可判過或不過；已知限制也沒寫進規格。
- 信心：high。等級：**P1**

**F9. 有些列寫的是許可或「不承諾」，無法判為失敗**
- 位置：T:86（W14）、T:88（W8 的 arun 欄）、T:181（O7）；AC-12、03、17
- 違反：「judged pass or fail without interpretation」。
- 證據（*read*）：
  - W14「**may** be called by both at once: its own state is the student's to protect」：同時呼叫或不同時呼叫都符合，AC-12 卻要求「Each row holds」。
  - W8 的 arun 欄「works; **not run, not promised**」：同一格既說會動又說不承諾。
  - O7「not noticed」：沒說那個方法接著會被使用、跳過或出錯。例如在 instance 設一個同步的 `_dispatch_tool`，loop `await` 它的回傳值會怎樣。
- 影響：這些列永遠算通過，不提供證據。
- 信心：high。等級：**P1**（W14 最接近 prompt 所說的「unjudgeable」；因為只影響個別列，我沒有要求 P0）

**F10. AC-21 的「one complete run with a real model」沒有 pass 條件，也沒有 vacuity rule**
- 位置：S:135（AC-21）
- 違反：judged without interpretation；沒有 vacuity rule；protocol 沒跑過。
- 證據（*read*）：沒寫哪個模型、問題、要不要呼叫 Tool、「complete」是什麼。以 `MaxIterationsObservation` 結束的 run 也算完成嗎？本機只剩 SmolLM-135M，它不產生 JSON（`prototype-loop/README.md:70-71`）；另外兩個模型已刪除，再下載要再問使用者。AC-14 寫了「without them this half is not verified」，AC-21 沒寫。真模型經過 `arun()` 從未跑過；`results-other.txt` 只試了 MLX 換 thread。
- 影響：user story 1、5 唯一的真實證據可以是一個 8 次都解析失敗的 run。
- 信心：high。等級：**P1**

**F11. AC-21 的 Linux 與 Windows 表面，stage-8 protocol 沒有在對應條件下試跑過**
- 位置：S:135；`windows-ctrl-c-probe/ctrl_c_child.py:18-28`；`prototype-loop/README.md:3-5`
- 違反：workflow.md stage 2 要求凍結前先試跑一次；ADR-0018 要求 CI job 有已證明會失敗的 probe。
- 證據（*read*）：
  1. prototype README 寫「Not run: Windows, Linux」，packet 裡沒有任何 Linux 紀錄。AC-21 卻要在 Linux 跑 AC-02、03、04，也沒說是哪台機器或 CI job。
  2. Windows probe 的 child 是主 thread 用 0.1 s 輪詢等待 loop 上的 `asyncio.sleep(60)`，形狀像 I2。它沒有測 I1（同步 Tool 在**主 thread** 上執行），那是 2026-12-31 改設計之後才有的情況；也沒有測 I8。probe 用的是 Python 3.10、3.13，不含 3.12。
  3. 「AC-02, 03 … in a script」做不到：R3 與 W8 需要 Jupyter kernel。
- 影響：Windows 與 Linux 的 Ctrl-C 可能到 ticket 階段才發現 protocol 不可行或沒有鑑別力。
- 信心：high。等級：**P1**

**F12. AC-19 的 K2 在發佈前必然通過，而且 wheel metadata 顯示不出多數列**
- 位置：S:133（AC-19）；T:200-203（K1 到 K4）
- 違反：沒有 vacuity rule；判定方法與內容不符。
- 證據（*read*）：
  - K2「`pip install` on 3.11 takes 0.7.3」：0.8.0 上 PyPI 之前，pip 本來就只能拿到 0.7.3，任何實作都通過。要有意義，需要一個同時有兩版的 index。0.8.0 上傳後才判斷則已太晚。
  - AC 說「Metadata of the built wheel shows each row」，但 K1 含 CI、工具的 target version 與安裝頁，K4 含「imports it nowhere」，metadata 都不會顯示。
  - K1「named **nowhere** as supported」沒有範圍。CHANGELOG 的舊條目、舊遷移指南、`docs/guide.md:115` 與 `scripts/verify-project.py:4` 的「Python 3.11+」、`notebooks/*.ipynb` metadata 的 `"3.10"` 都會命中。
- 影響：K2 給出假的保證；K1 的通過與否由審查者解釋。
- 信心：high。等級：**P1**

**F13. S:171 的「三倍」讓所有時間條件都有兩個上限，後半句也讀不通**
- 位置：S:171；影響 AC-02、04、06、08、09
- 違反：pass 條件依賴規格沒有固定的值。
- 證據（*read*）：「A test may allow three times as much, never **less** than the control needs to tell the two apart.」上限放得越**寬**越分不出來，所以應該是「不得寬到」，現在寫反了。具體衝突：
  - AC-04 的 3 s 放寬成 9 s，會超過對照組「still running after 3 s」的界線。
  - AC-09 的 T9「between 5 and 6 s」是區間，三倍怎麼算沒有定義。
  - 沒說三倍適用於 stage 8 的正式判定，還是只適用於 pytest。AC-21 的 Windows CI 並不是「idle computer」。
- 影響：同樣 2.5 s 的結果，可判過也可判不過。
- 信心：high。等級：**P1**

**F14. AC-20 只要求頁面「is changed」，不判內容；頁面範圍也自相矛盾**
- 位置：S:134（AC-20）、S:163-165；T:206（K6）
- 違反：judged without interpretation。
- 證據（*read*）：
  - 任何一字的 diff 都滿足「each page of the list is changed」。R7、W7、I10、A5、O7 說的「named in the pages／the guide」與 S:187 的 guide 範例，沒有一條要求檢查內容。
  - S:165「Pages that name Colab say that it was not verified」沒有 AC。`cookbook/tips.md:134`、`core/inspector.md:3`、`protocols/debug.md:5` 都提到 Colab（Grep），卻不在 S:163-164 的清單裡。
  - 「with old and new code」對 B1（Python 版本）與 B14（what to do: nothing）不適用，照字面無法達成。
  - 新的 prompt assembler 頁沒有名稱，也沒有要求它的程式碼在 CI 執行（Charter 第 4 點、ADR-0003）。
- 影響：使用者遷移最依賴的說明，可以內容錯誤而仍算通過。
- 信心：high。等級：**P1**

### P2

**F15. S:111 定義了「Run」，但沒有任何 AC 以這個意思使用它**
- 證據：S:111「"Run" names a real process on an installed build」。AC 表裡只有 `run()`、「runs」和「one complete run」。
- 影響：看不出 AC-01、05 到 13 需不需要真實行程（ADR-0018），或 pytest 就夠。
- 信心：high。**P2**

**F16. 除了 AC-04、AC-14，沒有 AC 寫 vacuity rule；「as in 0.7.3」也沒要求跑基準**
- 證據（*read*）：否定式或時間式的條件（AC-01 的 thread 數、AC-06、AC-08「no further step」）都沒寫什麼結果算無效。至少 19 列以「as in 0.7.3」為預期（R9、R10、I1、I6、I7、I15、I17、A8、P1、P4、P6、P7、P9、V2、V7、V9、O5、O6、O7），沒有一個 AC 說要在 `6293b0a5` 上跑同一個 protocol（workflow.md stage 8 要求有基準時要跑對照）。AC-01 只比 `run()` 與 `arun()`，兩者一起錯時仍相等。
- 影響：「behaves as before」（S:18）沒有直接證據。AC-09 例外：`in_process=False` 的一半就是它的正向對照。
- 信心：high。**P2**

**F17. Budgets 表沒有 AC，而且「Measured 0.1 to 0.3 ms」與紀錄不符**
- 證據：`results-script.txt:43` 記錄（*run*）Python 3.14、caller 模式 0.86 ms，3.12 與 3.13 約 0.3 ms。S:179 寫 0.1 到 0.3 ms，沒說明排除 3.14。上限 1 ms 在 3.14 只剩很小的餘量。S:180 的 0.1 s 也沒有 AC。
- 信心：high。**P2**

**F18. AC-04 的「1 s after the start」沒說是什麼的 start**
- 證據（*read*）：`child.py:9,18` 在呼叫 `run()` 前才啟動計時器。若改由父行程在 child 啟動後 1 s 送訊號，載入 cantus 較慢時訊號會落在 `run()` 之前，一樣得到 `KeyboardInterrupt`，I1 就假通過。Windows probe 用 READY 行解決了這點，AC 沒寫。
- 信心：medium。**P2**

**F19. I4 的預期結果不完整**
- 證據（*read*）：T:99 說「the run is cancelled, then that handler is called, once」，沒說 `run()` 對呼叫者丟什麼。「cancelled」是送出取消還是已經結束也不清楚：`runner.py:112` 先送取消再立刻呼叫 handler，此時 run 尚未結束。標 *P* 的紀錄只印出 `KeyboardInterrupt`（`results-caller.txt:22`、`results-script.txt:259-270`），沒量「once」或「installed again」，也沒有試過 uvicorn。
- 信心：high。**P2**

**F20. I6 的預期只寫「not this run's: as in 0.7.3」**
- 證據：沒有說會看到什麼（主 thread 得到 `KeyboardInterrupt`？那個 run 繼續？多久？）。packet 裡也沒有基準紀錄：`results-other.txt:1-3` 只測了主 thread 的 `run()`。
- 信心：high。**P2**

**F21. I8 沒固定 Tool 的種類，可能與 I3 衝突**
- 證據（*read*）：AC-04 要求 I8 在中斷後 1 s 內結束行程。若 Tool 是忽略取消的 `async def`，I3 允許 2 到 2.2 s 後才丟 `KeyboardInterrupt`，1 s 就做不到。
- 信心：medium。**P2**

**F22. I2 的「may clean up for 2 s」沒有判準**
- 證據（*read*）：AC-04 只限制 3 s 內丟出 `KeyboardInterrupt`。不給任何清理時間、立刻丟出的實作也通過。需要一個例如清理 1.5 s 且確認做完的案例。
- 信心：high。**P2**

**F23. AC-09 的「a model」身分沒有定義**
- 位置：S:123；T:16、79、81
- 證據（*read*）：`in_process` 可由 handle 或裡面的 chat model 表示。兩個 `ChatModelAsHandle` 包同一個 `MLXChatModel` 時，鎖以 handle 或以 chat model 計，結果相反，而包 chat model 正是文件教的用法（`bridge.py:26-31`）。AC-09 用哪種設定會決定過或不過。
- 信心：medium。**P2**（若 round 1 其他軸也指出，可考慮升為 P1）

**F24. T9「comes once」的單位沒有定義**
- 證據（*read*）：可以是每次等待一次、每個模型一次或每個行程一次。Python 預設的 warnings 過濾會依位置去重，第二次等待可能看不到，而 pytest 會全部記錄，測試與實際使用的結果不同。
- 信心：medium。**P2**

**F25. 訊息裡有些填空值沒有固定**
- 證據（*read*）：T6 的 `<what>`（空 list、非 list、含非 `Message` 元素時各是什麼）、T8 的 `<framework>`（各 adapter 的名稱）、T3 到 T5 的 `<guide>` 檔名、O5 改後的全文都沒寫。`tests/legacy/test_dispatch_override_guard.py:87-93` 目前逐字比對 O5 那段訊息。M6 的 `TypeError` 也沒有文字。
- 信心：high。**P2**

**F26. AC-02 說 T1「is raised」，R6 卻說外層照一般例外處理**
- 證據（*read*）：在 `async def` Tool 裡呼叫 `run()` 時，外層會得到 `ToolErrorObservation`，T1 變成 `RuntimeError: ...` 的一部分；在 async seam 裡則從 `run()` 丟出。AC 沒說在哪裡看。`step()` 版的 T1 文字也只用括號描述。
- 信心：medium。**P2**

**F27. I11 的 *P* 沒有證明「the cause is the original object」；I12 的「as it is」也沒說比 identity 還是型別**
- 證據（*read*）：`results-script.txt:73-99` 只印出 cause 的**型別**。`runner.py:128-132` 接的是 `fut.result()` 丟出的例外，不是 Tool 丟的那個物件。所以 AC-05 的這個條件還沒有被示範過。
- 信心：high。**P2**

**F28. D4 會產生兩則連續的 `system` 訊息，是否合併沒有說**
- 證據（*read*）：T:142 說 `system="x"` 是第一則，後面接 assembler 的訊息，第一則也是 `system`。T:222 說同角色相鄰會合併，但只針對 `DefaultPromptAssembler`。AC-13 逐則比對 list，兩種讀法結果不同。
- 信心：medium。**P2**

**F29. P8 與 3.5a 的前綴規則缺少固定值**
- 證據（*read*）：P8 沒說 `json_syntax` 的 `detail` 內容（現有格式寫死 `JSONDecodeError`，`agent.py:370`），也沒給「nested too deeply」的深度，而觸發深度可能隨 Python 版本不同。3.5a 的「white space」沒說是 JSON 的四種還是 Python `\s`（全形空白 U+3000 是否算）；trial 用的是 `\s`（`trial.py:81`）。
- 信心：medium。**P2**

**F30. AC-19 的「the audit pass」可能不涵蓋被移走的 `outlines`**
- 證據（*read*）：`supply-chain.yml:41-46` 的 `main` 群組透過 `all` 包含 `runtime`，目前因此稽核到 `outlines`。K3、K4 把它移到不在 `all` 裡的 extra 後，沒有任何群組會裝它，稽核照樣綠燈。AC 沒說新 extra 要被稽核。
- 信心：medium（可能也屬 Completeness）。**P2**

## stage-8 protocol 試跑狀況

| 範圍 | 有無紀錄 |
|---|---|
| R1、R3 到 R6、R8、W1、W7（`run()` 與 `arun()`）、W8（`run()`） | prototype，macOS |
| I1、I2、I5、I7、I8、I13、I14、I16 | prototype，macOS |
| I3 | 只有「blocks its thread」；「ignores the cancel」沒有 |
| I4、I10、I11 | 只有部分，見 F19、F8、F27 |
| W3 的專用 thread、W5、W6、W11、W12、T9（模型鎖） | 沒有，`runner.py` 裡沒有鎖 |
| I1、I2、I8 在 Windows | 只有接近 I2 形狀的 probe，見 F11 |
| Linux 全部 | 沒有 |
| AC-14、AC-21 的真模型 | 用不同的規則與腳本，或沒有，見 F1、F2、F10 |

## 相關檔案

- `<checkout>/.proj.specs/0003-async-core/spec.en.md`
- `<checkout>/.proj.specs/0003-async-core/traceability.md`

存進 repo 前請把上面兩個絕對路徑改成相對路徑：frozen prompt 說報告不應含機器路徑，而我的角色設定要求回傳絕對路徑。
