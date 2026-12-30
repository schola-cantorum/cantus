1. **approve with changes**。第 2 列會把每次重啟都關 tunnel 寫成測試要求，卻可能放過漏寫 Telegram `secret_token` 的版本。原案的優點是已把檢查定位到雙語頁面的對應步驟，沿用現有測試即可。
2. **shared only**。每次關閉教學用的臨時 tunnel，學生就得換網址、重設 webhook。自己的電腦可以保留 tunnel 快速重啟，但若別的程式在空檔佔用 port，仍可能收到 bot 的訊息，Telegram 還可能送出 `secret_token`。替換段落開頭，保留後面的風險、重做第 7 步和單獨測試 `answer()` 的說明。
3. **change**。換網路後，同一個 IP 可能指向別台電腦，也可能根本沒有裝置使用。原句的警告方向正確，前文也已用「可能」說明位址會重新分配，改這一句就夠。

```json
{
  "1": {
    "verdict": "approve with changes",
    "changes": ["第 2 列改為檢查兩種語言的 LINE、Telegram 第 8 步是否說明共用電腦重啟前先關 tunnel、自己的電腦快速重啟可保留、做完要關、重開後須用新網址重做第 7 步，以及 Telegram 的 secret_token 可能外洩。"]
  },
  "2": {
    "choice": "shared only",
    "sentence": "用共用電腦時，請在重啟 bot 前先關掉 tunnel，等 bot 準備好再開。用自己的電腦快速重啟時，可以先讓 tunnel 開著。做完就把 tunnel 關掉。"
  },
  "3": {
    "verdict": "change",
    "changes": ["雙語 TUI 頁與升級指南，將換網路後同一個位址一定是別台電腦的說法改成「換到別的網路，例如回到家裡，同一個 IP 位址可能指向別台電腦，所以別把這個旗標寫進 alias。」"]
  }
}
```