1. **approve with changes**。第 2 列只驗操作順序，刪掉 Telegram 會洩漏 `secret_token` 的警語，測試仍會過。反方最有力的理由是第 5 列已有人審文字，但兩個平台的後果不同，值得單獨驗。
2. **shared only**。第 8 步鼓勵每次修改都重啟，照原稿做，LINE 每次都得回 Console 更新、驗證網址。個人電腦要有另一個程式在空檔佔用 port 才會出事，值得讓學生知情選擇。反方最有力的理由是個人電腦也有其他程式，重啟失敗時空檔還會延長，Telegram 甚至可能洩漏 `secret_token`。
3. **change**。換網路後，同一個 IP 也可能沒人用，原稿說得太肯定。反方最有力的理由是前一句已寫「可能」，學生仍能理解警告。

```json
{"1":{"verdict":"approve with changes","changes":["第 2 列在兩種語言的 Telegram 第 8 步檢查佔用 port 的程式可能收到 secret_token，並依第 2 票調整關閉 tunnel 的條件。"]},"2":{"choice":"shared only","sentence":"共用電腦上，每次重啟 bot 前都要先關掉 tunnel。自己的電腦上，馬上重啟時可以讓 tunnel 開著，但如果別的程式趁機佔用同一個 port，網際網路上的人就能連到它，它也可能收到傳給 bot 的訊息。用 Telegram 時，它還可能收到你的 `secret_token`。不再測試或重啟失敗時，請關掉 tunnel。等 bot 準備好再重開 tunnel，並照第 7 步更新 webhook 網址。"},"3":{"verdict":"change","changes":["TUI 頁與升級指南的中英文同步改為「換到別的網路，例如回到家裡，同一個 IP 位址可能是別台電腦在用，所以不要把這個旗標寫進 alias。」"]}}
```