**1. 測試計畫：approve with changes**
贊成的最強理由：每列都對著實際的頁面文字，先在 `main` 上看到紅燈；第 3 列找不到指令會失敗，Discord 的 guard 也有 mutation。
反對的最強理由：第 2 列把「每次重啟都先關 tunnel」寫死了。第 2 題若改選，照原計畫測試會逼頁面寫回舊句。所以只改這一處。

**2. tunnel：shared only**
贊成的最強理由：每改一次程式就要重設 webhook，LINE 還得進 Console 操作。代價高、風險低，學生多半會整段略過，連共用電腦上真正該做的也不做。在自己的電腦上，要剛好有別的程式在空檔佔用 port 才會出事。
反對的最強理由：空檔不一定短。程式改壞時 bot 起不來，tunnel 卻還開著；「一律先關」也比較好記。所以句子要補上「起不來就關」。

草稿另有一個漏洞：「照第 4 步單獨試」沒說在哪裡試。bot 佔著原本的終端機，學生會先停掉 bot 再慢慢試，空檔反而變長。應該在另一個終端機試，bot 繼續跑；那裡也要設好第 2 步和第 4 步的變數，否則 `import bot` 會失敗。

使用者當初同意的是「重啟前先關」，所以這個改動和它的代價要明白告訴使用者，由使用者確認。

**3. 其他句子：fine**
贊成的最強理由：離開 TUI、`ssh -L`、IP 換主人、Tool 不給陌生人，都說了原因和做法，也和 N1 到 N4 相符，16 歲讀得懂。
反對的最強理由：TUI 頁本來就很長，再加字更難讀；但這是舊問題，不該由這張票處理。

我只讀了檔案，沒有執行測試。

```json
{"1":{"verdict":"approve with changes","changes":["Row 2, LINE and Telegram, both languages: replace 'the step on talking to the bot says to close the tunnel before, open it after, and to repeat step 7' with: 'the paragraph in step 8 says (a) on a computer that other people use, close the tunnel before each restart, open it when the bot is ready, and repeat step 7; (b) on your own computer it may stay open for a quick restart, with the risk named (another program that takes the port can be reached from the internet and gets the messages; on Telegram also the secret_token); (c) close it when the bot does not start again or when you stop working; (d) try a change in another terminal while the bot runs'. Each is asserted in that paragraph, not anywhere on the page."]},"2":{"choice":"shared only","sentence":"zh-TW（LINE）：tunnel 連到的是那個 port，不是你的 bot：bot 沒有在跑的時候，如果別的程式佔用了那個 port，從網際網路就連得到它，它也會收到傳給 bot 的訊息。電腦如果有別人在用，每次重新啟動 bot 之前都要先關掉 tunnel，等 bot 準備好再打開；新的 tunnel 會有新的網址，所以要重做第 7 步。在只有你使用的電腦上，馬上就會重新啟動的話，可以讓 tunnel 開著，但上面說的風險仍然在。bot 如果沒有順利啟動，或你要停止工作了，就關掉 tunnel。想少重啟幾次，可以讓 bot 繼續跑，另開一個終端機，設好第 2 步和第 4 步的變數，再照第 4 步單獨試 `answer()`。 | zh-TW（Telegram）：同上，但「它也會收到傳給 bot 的訊息」改成「它也會收到傳給 bot 的訊息和你的 `secret_token`」。 | English (LINE): The tunnel leads to the port, not to your bot: while the bot is down, another program that takes the port can be reached from the internet and gets the messages to your bot. On a computer that other people use, close the tunnel before each restart of the bot, and open it again when the bot is ready; the new tunnel has a new URL, so repeat step 7. On a computer that only you use, you may leave the tunnel open if you start the bot again at once, but the risk above remains. If the bot does not start again, or when you stop working, close the tunnel. To restart less often, let the bot run, open another terminal, set the variables of steps 2 and 4 there, and try `answer()` alone as in step 4. | English (Telegram): the same, but 'gets the messages to your bot' becomes 'gets the messages to your bot and your `secret_token`'."},"3":{"verdict":"fine","changes":[]}}
```
