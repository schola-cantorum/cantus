**1. 計畫：`approve with changes`**

贊成理由：三項 URL 檢查都排在查詢、連線與 proxy 之前。第 1、5、8 列在每個不該收到 token 的地方放 listener，各列的 mutation 會抓到預設放行、旗標放過 `ws`、沒往下傳這些錯誤。我沒看出 token 未加旗標仍會明文送到別台電腦的路徑（只讀程式與紀錄，沒有執行）。

最強反對理由：改動的既有測試很多（76 個案例），有些可能只因新的拒絕而照樣通過，失去原本的作用。計畫已點名 `test_crash` 的比較測試，其餘交給 `stage6.md` 逐一記錄，我認為足夠。

要改一處（教學頁面）。現在的「let the server listen on `127.0.0.1`, which `--host 0.0.0.0` includes」，老師容易照前半句改成 `--host 127.0.0.1`，全班就連不上。改成直接給做法，並說明代價。

**2. 單斜線網址：`A`**

最強理由：沒有 host 就不送任何東西，不會洩漏 token；TR-28 已由使用者核准為「照 0.7.2」，為打錯字另改 spec 不划算。頁面寫出這個錯誤，也照計畫告知使用者。

最強反對理由：畫面只顯示 `down (server unreachable)`。程式內部其實知道原因是「the URL has no host」，但 Health 面板不顯示，學生很可能跑去檢查 server，而不是網址。

```json
{"1":{"verdict":"approve with changes","changes":["Texts (row 18), reading 5, both languages: replace 'let the server listen on `127.0.0.1`, which `--host 0.0.0.0` includes' with 'start the server with `--host 0.0.0.0`, which listens on `127.0.0.1` and on the network address (and on every other network of that computer, so keep auth on); do not change it to `--host 127.0.0.1` if other computers have to reach it'."]},"2":"A"}
```
