**1. 測試計畫：approve with changes**
兩處修改：
(a) 第 4 列加上 N3。兩份紀錄的草稿都寫了「停止或重新啟動 server 或 bot」，卻沒有測試要求它，刪掉也會通過。
(b) 第 2 列的 tunnel 斷言改配第 2 題的句子。
贊成的最強理由：其餘各列指定了要檢查哪一行，Discord 也有反向守門。反對的最強理由：只比對字詞，擋不住意思寫反的句子，仍要靠 stage 6 人工讀。

**2. tunnel 句子：shared only**
贊成的最強理由：每改一次程式就要重做第 7 步，學生很可能乾脆不照做，連其他警告也一起忽略；而在自己的電腦上，能搶 port 的惡意程式通常已能用其他方式取得資料（這是我的推斷，未驗證）。反對的最強理由：學生未必判斷得出電腦算不算「自己的」，一律關掉最不會出錯。
這會改動使用者已接受的說法，合入前應把重啟成本告訴使用者，由他決定。

**3. 其他句子：change（一處）**
TUI 頁 `ssh -L` 那一項的「Health 顯示 `down` 時也一樣」，會讓人以為看到 `down` 再離開就安全。TUI 會自動刷新，token 可能早已送出。升級指南的同一句一併改。
贊成的最強理由：避免學生誤以為沒事而繼續用舊 token。反對的最強理由：句子變長，而且多數斷線並沒有程式在搶 port。

```json
{"1":{"verdict":"approve with changes","changes":["第 4 列加上 N3 斷言：CHANGELOG 的風險段落須含「停止或重新啟動 server 或 bot」，升級指南的「What stays a risk」須含「stop or restart the server or a bot」","第 2 列 LINE 與 Telegram 的 tunnel 斷言改為：有別人也能使用的電腦要先關 tunnel、bot 好了再開；自己的電腦可開著但寫明風險；停止工作時關掉；重做第 7 步。兩種語言都檢查"]},"2":{"choice":"shared only","sentence":"zh-TW（LINE；Telegram 在「傳給 bot 的訊息」後加「和你的 `secret_token`」）：如果這台電腦別人也能使用，例如學校的共用電腦，重新啟動 bot 之前請先關掉 tunnel，等 bot 準備好再打開。tunnel 連到的是那個 port，不是你的 bot：bot 沒有在跑的時候，如果別的程式佔用了那個 port，從網際網路就連得到它，它也會收到傳給 bot 的訊息。只有你自己使用的電腦，可以開著 tunnel 快速重啟，但這段空檔仍有同樣的風險。停止工作時，請把 tunnel 關掉。重開的 tunnel 會有新的網址，要重做第 7 步。想少重啟幾次，可以先照第 4 步，不開 server 單獨試每次的修改。 ／ English (LINE; on Telegram add \"and your `secret_token`\" after \"the messages to your bot\"): If other people can use this computer too, such as a shared one at school, close the tunnel before you restart the bot, and open it again when the bot is ready. The tunnel leads to the port, not to your bot: while the bot is down, another program that takes the port can be reached from the internet and gets the messages to your bot. On a computer that only you use, you may leave the tunnel open for a quick restart, but the same risk is there in that short gap. Close the tunnel when you stop working. A new tunnel has a new URL, so then repeat step 7. To restart less often, try each change first without the server, as in step 4."},"3":{"verdict":"change","changes":["zh-TW：「所以關掉 `ssh` 之前，請先結束 TUI；Health 顯示 `down` 時也一樣。」改為「所以關掉 `ssh` 之前，請先結束 TUI。看到 Health 顯示 `down`，也請馬上結束；TUI 會自己刷新，token 可能已經送出去了，不確定時請換一個新的。」 English: \"So quit the TUI before you close `ssh`, and also when Health shows `down`.\" → \"So quit the TUI before you close `ssh`. If Health shows `down`, quit at once. The TUI refreshes by itself and may already have sent the token, so if you are not sure, set a new one.\""]}}
```
