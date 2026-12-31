# 第二輪與決選的回答（逐字）

## astra

我投 A。Opus 指出最關鍵的沙箱測試在 CI 跑不到，這點最讓我猶豫，但可以要求在 macOS 實測補足。既然防的是疏忽，C 卻仍要審查者每次都記得走包裝程式，我認為值得多維護一個角色，讓它只有一條執行途徑。

```json
{"choice":"A","condition_A":"沙箱或執行工具有變更時，合併前須在 macOS 實測並記錄結果。","condition_B":"明列限制僅靠約定，只限自有分支與已知套件，禁止連線至未指定的本機服務。","condition_C":"由主工作階段預先建好環境，所有審查指令一律經過包裝程式，失效時停止執行，禁止改用裸 Bash。"}
```

## sol

我投 A。Astra 提到審查者已經誤寫過鄰近的 clone，這點最有分量，因為 C 仍要靠審查者每次記得使用 wrapper。

```json
{"choice":"A","condition_A":"由主控工作階段先裝好相依套件。只有一位審查者可透過 MCP 執行指令，伺服器或沙箱失效就停止執行，規則另行禁止存取其他本機服務。","condition_B":"明訂這是行為約定，僅審查專案自有分支及已核可的相依套件。所有指令限在移除 origin 的專用 clone 執行，禁止存取其他本機服務，若有越界就停止並通報。","condition_C":"沿用 B 的限制，由主控工作階段先裝好相依套件。所有指令一律經 wrapper，wrapper 不可用就停止執行，並明訂沙箱只約束經 wrapper 執行的指令。"}
```

## neon

我改投 B，Opus 的論點最具說服力：受審的是自家分支，且三案皆可讀檔、A 仍開放 loopback 而僅能防住過往兩次疏失之一，卻要維護僅限 macOS 且已棄用的 `sandbox-exec` 伺服器、在 CI 跳過關鍵測試並改由主對話預建 venv，得不償失。若 A 勝出，須明定主對話預建 venv、標註不防讀檔與 loopback 及退場條件。若 C 勝出，除預建 venv 外，須明言它非強制隔離且禁止用於外部 PR 或未知套件。

```json
{"choice":"B","condition_A":"主對話預建 venv，明註不防讀檔與 loopback，並定 sandbox-exec 失效退場條件","condition_B":"明言僅為約定非技術隔離，並禁止用於外部 PR 或未知套件","condition_C":"主對話預建 venv，明言未經 wrapper 即無防護，且禁止用於外部 PR 或未知套件"}
```


## sonnet

我維持 C。最有份量的是 Astra 的質疑：C 要審查者每次都記得走 wrapper，忘了就沒有東西擋；再加上 Opus 指出 loopback 仍開放，所以 C 不能當成完整隔離。但 A 要一個人長期維護 server、角色和防護，以目前「手滑而非攻擊」的風險來說仍然太重。

若 A 勝出：關鍵的 sandbox 測試在 CI 會跳過，所以改動 server 或發版前要在 macOS 實跑並留下紀錄，也要寫明擋不住什麼。若 B 勝出：明寫這只是約定、不是技術限制，禁止用於外來程式碼與不明套件，主 session 事後要核對 clone 以外沒有被改動。

```json
{"choice":"C","condition_A":"改動 server 或發版前，在 macOS 實跑 sandbox 測試並留紀錄；明寫 loopback 仍開放、可讀使用者檔案等限制，以及僅支援 macOS。","condition_B":"明寫是約定而非技術限制；禁止用於外來程式碼與不明套件；每次用獨立 clone 並移除 origin；主 session 事後核對相鄰 clone 與 clone 以外未被改動。","condition_C":""}
```


## opus

我改投 C。最有分量的是 Sonnet 的理由：要防的是失手，不是攻擊；兩次失手中，寫進隔壁 clone 那次正是包裝器擋得住的。忘了用包裝器，頂多退回 B 的狀態，所以約 30 行的代價划算，我原先「仍靠信任」的反對不足以否定它。Astra 說得對，C 仍要靠記得；但 A 要多養伺服器、角色和五列測試，最關鍵的一列又不在 CI 執行，對單一維護者偏重。

不論哪案勝出，規則都要寫明：不得用來跑陌生人的程式碼；使用者的檔案仍讀得到；需要網路的安裝由主 session 事先備妥。

```json
{"choice":"C","condition_A":"沙箱那列測試在 CI 略過要明寫，並在 macOS 上於每次修改伺服器或升級系統後手動跑過、留下紀錄；伺服器或 sandbox-exec 失效時就停止執行，不得悄悄改用 Bash；寫明 loopback 是否開放。","condition_B":"明寫這只是約定，不是技術限制；每次用獨立且移除 origin 的 clone，只准寫入該 clone 與指定暫存區，只准連自己啟動的本機程式；結束後由主 session 檢查鄰近 clone 有無多出檔案；再有一次越界寫入就改採 C。","condition_C":"明寫沒經過包裝器的指令不受限制；reviewer 的指令一律經包裝器，例外須在報告列出；包裝器在 sandbox-exec 不可用時直接失敗，不得改為裸跑；寫明 loopback 是否開放；附一個可在 macOS 手動執行的越界寫入檢查。"}
```


## 決選：neon 在 A 與 C 之間

既然 B 已出局，在 A 與 C 之間我選擇 A，因為兩者同樣要承擔 `sandbox-exec` 的 macOS 限制與主 session 預先建置虛擬環境的成本，但只有 A 真正移除 Bash 通道、做到 fail-closed。C 雖然程式碼較少，卻仍仰賴 subagent 記得呼叫 wrapper，一旦遺忘便退回口頭約定，無法在模型疏失時擋下跨 clone 寫入的實際風險。以一次性標準函式庫 MCP server 換取硬性隔離邊界，比維護一層可被繞過的軟性包裝更符合成本效益。

```json
{"choice":"A"}
```
