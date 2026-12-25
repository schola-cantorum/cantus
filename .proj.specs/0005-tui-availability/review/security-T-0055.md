# Security review：T-0055

- **範圍**：`ec8de4c...8a731e4`（base 與 merge-base 都是 `ec8de4c`），branch `tickets/T-0055/inspector-loading`；沒有未提交或未追蹤的檔案。
- **做法**：一位 `harness-reviewer`（`claude-opus-5-6`，新的 context，只讀檔）列出所有候選。C1 由本票的 session 以測試重現；C2 到 C9 由本票的 session 對照程式判斷，**沒有**第二位獨立 reviewer 逐項過濾，因為沒有一項被當成誤報丟掉。
- **威脅模型**：server 或中間的任何人可能有惡意，能控制每個回應的時間、大小、順序與內容。本 epic 把可用性算在內。
- **結論**：沒有 HIGH 或 MEDIUM。沒有找到洩漏 token、把請求送到別的主機、把一個 run 的步驟畫在另一個 run 底下，或記憶體無上限成長的路徑。

| 編號 | 內容 | 嚴重度，信心 | 處置 |
|---|---|---|---|
| C1 | 在 Inspector 用滑鼠選取文字，內容變短之後按 `Ctrl+C`，TUI 會當掉（`IndexError`，根因在 Textual 的 `Selection.extract`）。舊版就有，但 `(loading…)` 讓「內容剛好 3 行」變成每次換 run 都會出現，誠實的 server 也會遇到 | LOW，高（已重現） | **已修正**：新內容在選取的位置沒有文字時，pane 會丟掉那個選取，`Ctrl+C` 就和沒有選取時一樣，不會動到剪貼簿。第一個修法會把剪貼簿清空，由統籌 session 與 delta review 發現。例外：在沒有文字的地方拖曳後按 `Ctrl+C`，剪貼簿會被清空。行尾右邊本來就這樣；從文字下方的左邊框開始拖，或拖曳時內容變短，以前是當掉。這項防護只涵蓋文字 pane：Textual 自己的標題列放大後，由讀碼推得還有一條相同的當機路徑，舊版就有，本票不處理。測試先紅後綠：`test_the_mouse_selects_nothing_that_is_gone`、`test_the_text_gets_shorter_while_the_mouse_selects`，另有 6 個 mutation |
| C2 | 有滑鼠選取時不用保留的排版，每次 refresh 完整排版兩次，可能超過 1 秒 | LOW，中 | **已修正**：選取範圍也是保留排版的條件之一，所以選取沒變時，refresh 不必重排步驟。拖曳選取或取消選取時仍會整份重排，那由使用者自己觸發。測試與 mutation 在第 6d 列；有選取時的按鍵速度沒有量測 |
| C3 | 1 秒上限還沒有在最終的程式上量過 | LOW，高（驗證缺口） | stage 8 以最後的 wheel 量測，見票的 Comments |
| C4 | app 會留著一份解析後的回應，最多 1 MiB，估計佔 25 到 30 MB | INFO，高 | 接受：有上限，不會累積；計畫的「Not covered」已寫明 |
| C5 | 沒有選取 run 時，pane 仍留著上一個 run 的排版 | INFO，高 | 接受：不會畫出來，下一次會先比對文字 |
| C6 | server 能決定 refresh 後選到哪個 run；標題只有 id 的前 8 個字元 | INFO，高 | 接受：TR-38。只會多一個送往同一台 server 的 GET，內容仍屬於標題所指的 id |
| C7 | server 每次都換 run id，就能一直停在 `(loading…)` | INFO，高 | 接受：這是 T-0049 的 C1 修正後的樣子，標題正確，沒有別的 run 的步驟；每次 refresh 最多一個請求；兩份頁面都有寫 |
| C8 | 頁面兩句話在邊界情況不準確 | INFO，中 | 已修正 |
| C9 | 頁面沒說 0.7.1 等待時會顯示上一個 run | INFO，中 | 已補上一句 |

## 查過、沒有發現問題

- 標題的每個值都會跳脫控制字元與換行，不會偽造新的一行；新的 `Content` 不解析標記，沒有連結或動作。
- 答案要同時通過「worker 沒被取消」與「游標移動次數和 id 都沒變」才會畫；換 run 時，保留的步驟在送出請求之前就清掉。
- 空字串、很長、重複、型別不對的 id，以及變短、變空、不是清單的 `sessions`，都能處理。
- server 無法假造使用者的選取。一次 refresh 最多送一個 trace 請求，比舊版少。
- `client.py` 沒有改動；新的狀態與 log 都不含 token。公開頁面沒有揭露新的、尚未發佈的安全問題。

## 沒有涵蓋

- 相依套件掃描（本票沒有改相依）、Windows、tmux 以外的終端機。
- C1 與 C2 的修正由 stage 7 之後的 delta review 檢查，見 `reports/T-0055/stage6.md`。
