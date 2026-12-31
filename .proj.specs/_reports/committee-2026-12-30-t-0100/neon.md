### 1. 測試計畫：`approve with changes`
- **支持理由**：計畫沿用既有 `tests/docs` 結構、鎖定特定段落避免全文誤判，也為 Discord 加上變異測試，方向正確。但須補兩處防漏檢：(1) Row 2 應改為驗證第 2 題的 `shared only` 規範，否則會鎖死過嚴的 `always` 文句；(2) Row 3「至少找到一筆指令」的防空搜檢查應納入 0.7.3 升級指南，避免指南內的 `ssh -L` 漏匹配仍通過。
- **反對理由**：若第 2 題維持 `always`，現行計畫已能在 `main` 上呈現紅燈並涵蓋主要風險；升級指南的防空搜屬細部強化，不改也可直接 `approve`。

### 2. Tunnel 提醒：`shared only`
- **支持理由**：`cloudflared` 每次重開都會換新 URL，要求高中生每改一次 `bot.py` 就重設 LINE Console webhook 或重跑 Telegram `setWebhook`，課堂摩擦過高，極易造成警報疲勞，反而讓學生忽略真正重要的安全規則。個人筆電在幾秒重啟空窗被本機其他程式搶 port 的風險低，限縮於「多人共用電腦或結束工作時必關」，並在自己電腦快速重啟時誠實說明風險，才兼顧教學可行性與安全感。
- **反對理由**：一律先關最單純、零判斷空間，可避免學生誤判共用環境，或除錯停機過久而拉長空窗（尤其 Telegram webhook 會帶出 `secret_token`）。

### 3. 其他草稿文句：`fine`
- **支持理由**：N1–N4、`serve` 表格與 Tool 提醒均技術正確且中英一致；用「話術」「陌生人」「換成別台電腦在用」取代 prompt injection、DHCP 等術語，16 歲學生能直接看懂並照做。
- **反對理由**：TUI 頁新增的 `ssh -L` 與「下課的時候」讓原本就偏長的風險區塊更沉重，且假設讀者已知 `Health`、`down`、`alias`，對初學者略有閱讀門檻。

```json
{"1":{"verdict":"approve with changes","changes":["Row 2：改為斷言多人共用電腦或結束工作時須先關 tunnel、重開後重做第 7 步；自己電腦快速重啟可暫不關但須寫明空窗風險。","Row 3：將 0.7.3 升級指南（MIGRATION_v0.7.2_to_v0.7.3.md）納入「至少找到一筆指令」的邊界條件，避免空搜通過。"]},"2":{"choice":"shared only","sentence":""},"3":{"verdict":"fine","changes":[]}}
```
