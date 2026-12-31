1. **approve with changes**。用祖先 commit 加上交付檔案比對，可以容許補登紀錄，又攔住舊證據。第 4 列卻會漏掉純文字票的 G 列，只有標頭的空紀錄也會過關。補兩個反例即可，證據內容仍由審查者判讀。

2. **C**。沿用已在數十次檢查中找出問題的獨立 clone，讓 wrapper 攔住已發生過的跨 clone 誤寫，省下維護新角色與伺服器。直接呼叫 shell 或其他工具仍可越界。以可信任審查者的誤操作為防護目標，這個限制可以接受。

3. **no**。只放行本次測試指定的 loopback 連接埠。曾有審查者打到另一個本機服務，全面開放也會碰到本機 proxy 或瀏覽器除錯埠。代價是 `cantus serve` 和 C-08 的探針得先指定連接埠。

4. **fine**。T-0102 在自己的分支實跑即可驗證真實紀錄，無須在 squash 後重建歷史。第 12 列適合人工核對規則。主要代價是 macOS 的隔離仍需實機驗證。

```json
{"1":{"verdict":"approve with changes","changes":["第 4 列加入純文字票含 G 列的反例，缺 coverage 或 mutation 紀錄就回傳 1。","第 2 列把空標頭視為缺件，coverage 須有資料列，mutation 須有結果，contract 須列一項或明示 none。"]},"2":{"choice":"C","sentence":"採用 B 的分工與限制，審查命令透過 sandbox-exec wrapper 執行，直接使用其他工具仍仰賴審查者遵守 brief。"},"3":"no","4":{"verdict":"fine","changes":[]}}
```