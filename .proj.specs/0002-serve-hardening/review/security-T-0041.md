# Security review：T-0041（TUI 以純文字顯示 server 的值，格式錯誤的資料不再讓它當掉）

- 範圍：分支 `tickets/T-0041/tui-renders-server-values-as-text`，base `main` `3ac4c51`（= merge-base），審查快照 HEAD `84c1d13`（7 個 commit，工作樹乾淨）。之後的修正 `60bfb05` 另有 delta review，含 Security 軸，記在 `reports/T-0041/stage6.md`。
- 方法：專案 `security-review` skill。一個 `harness-reviewer` 列出所有候選（不套門檻），共 11 個；另外三個獨立的 `harness-reviewer` 依主題分工過濾誤報，最後一個檢查有沒有遺漏，也重新判斷過濾時新提出的項目。都沒有 shell，判定是讀程式碼的推論。實際執行過的是 stage 8（`reports/T-0041/stage8/`）。
- 信任邊界：server，以及任何能呼叫它的 Tool 的人（後者只能控制請求 JSON 的 key，經過 `repr` 後出現在 Inspector）。要保護的是使用者的終端機、剪貼簿、環境變數裡的 token，以及 TUI 程式本身。

## 結果

達到報告門檻（HIGH，或 MEDIUM 且信心 ≥ 0.8）的 finding：**0**。沒有找到任何路徑能讓 server 的值被當成 markup、觸發動作、以控制序列到達終端機、把 token 送到別處，或讓 run id 離開它的路徑區段。

> **更正（2026-12-23，epic 0002 close-out）**：下表 C8 的「誤報」判定是錯的。實測有多種情況會讓 `cantus tui` 當掉並把憑證印在畫面上，結束狀態是 0：`--url` 無效、token 含非 ASCII 字元、環境裡的 proxy 或 TLS 設定，以及 `api-key` 模式下 server 回應轉到 `//xn--a/` 的轉址（`security-T-0042.md`；`reports/close-out/processes-main.txt` 的 K6）。0.7.0 也有。0.7.1 的 CHANGELOG 列為已知問題（`CHANGELOG.md:65-72`）。修正在 T-0054：狀態是 `todo`，屬於 epic 0005，依使用者決定在 0.7.1 之後；該票還沒有寫到 `SSL_CERT_FILE` 與 `api-key` 的轉址。原表保留當時的判定。

| id | 類別 | 過濾結果 | 處置 |
|---|---|---|---|
| C1 長的值自動換行，續行看起來像另一行 | 畫面偽造 | 既有，low（0.7）。只能在自己的 run 裡多加假步驟，不能藏掉真的；修正前可以直接用換行字元做到，這次已擋下 | 不改；記在 test plan 的「Not verified」 |
| C2 不在跳脫範圍的空白或隱形字元（Hangul filler、variation selector、非 ASCII 空白、私用區等） | 畫面偽造 | 強化項，low（0.9）。不影響終端機狀態。跳脫它們會弄壞正常內容：全形空白在中文說明裡很常見，U+FE0F 是 emoji 需要的 | 不擴大範圍；頁面原本寫「看不見的字元」都會顯示成代碼，說得太滿，已改成控制字元與格式字元 |
| C3 emoji 寬度與終端機不一致，同一列右側錯位 | 畫面完整性 | 既有，low（0.6） | 不改；已列在「Not verified」 |
| C4 由右到左的文字重排 | 畫面偽造 | 既有，low（0.6）；計畫已說明是內容，不是控制字元 | 不改 |
| C5 反斜線不跳脫 | 畫面偽造 | 誤報，low（0.9）；D33 的取捨，偽造者得不到新能力 | 不改 |
| C6 沒有整體逾時，慢速回應讓 TUI 沒有反應 | 可用性 | 既有，low（0.8） | 移到後續票 |
| C7 回應大小沒有上限 | 可用性 | 既有，low（0.75） | 移到後續票 |
| C8 當掉時 traceback 印出區域變數，`X-API-Key` 不會被遮掉 | 資料外洩 | 誤報（0.85）：找不到能讓持有 token 的 frame 出現在 traceback 的路徑 | 不改 |
| C9 傳輸錯誤的文字沒有跳脫，與 docstring 不符 | 契約 | 誤報（0.9）：TUI 不顯示這段文字 | 已修（`60bfb05`） |
| C10 空白 run id 會請求集合路徑 | 路徑 | 既有，low（0.9），沒有安全影響 | 已修（`60bfb05`）：不送出請求 |
| C11 輪詢與選取重疊，Inspector 短暫顯示前一個 run | 完整性 | 既有，low（0.85） | 移到後續票 |
| N1 拒絕原因跳脫後最多變長十倍，把下一行擠出畫面 | 畫面完整性 | 屬實，這次引入，low（0.85） | 已修（`60bfb05`）：以畫面上的 120 字為限 |
| N2 dataflow 的節點 id 重複時，輸出是節點數 × 邊數 | 可用性 | 既有，low（0.8） | 移到後續票 |
| N3 疊加的組合符號蓋到上下行 | 畫面完整性 | 既有，low（0.5） | 不改；整類跳脫會破壞越南文、注音等正常內容 |

stage 8 實測：0.7.0 會把 OSC 52 寫到終端機並改掉剪貼簿；這個分支的 wheel 面對同樣的字串，寫到終端機的原始位元組裡沒有 OSC 52，剪貼簿也沒有變。

## 給 epic 收尾 chain analysis 的輸入

- C6、C7、C11、N2：惡意或故障的 server 仍能讓 TUI 變慢、沒有反應，或耗盡記憶體。這些都早於本票。
- C1、C2：能呼叫 Tool 的人可以在自己的 run 裡放進看起來像其他步驟、或看起來空白的文字；不影響終端機。

## 沒有涵蓋的範圍

- 相依套件掃描（這張票沒有改相依）。
- tmux 以外的終端機、Windows 與 Linux。
- 這份報告不代表整個專案是安全的。
