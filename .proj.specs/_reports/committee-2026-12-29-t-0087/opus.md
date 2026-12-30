**先說明查證範圍**:我讀到的 clone(`f3660fa`,上一個 commit 是 `8267080`)沒有 T-0086 的產品碼,也沒有 `tests/tui/test_which_server.py`。第 4、7 列和引用該檔的部分,我只能依計畫、`prototype.diff` 和 `urls.txt` 判斷。計畫已寫明 base 要含 #152,動工前請確認。

**1. approve with changes(一項)**

贊成的最強理由:檢查只看連線會用的同一段網址、同一個 parser,而且排在讀 proxy 設定之前。42 個網址的實測結果都符合矩陣。redirect 不跟隨、run id 不會離開路徑,各有 mutation 守住。我沒有找到不加旗標就把 token 明文送到另一台電腦的路。會因「提早被拒絕」而假通過的測試,也已點名修正。

反對的最強理由:改動的舊測試多(14 個測試、76 個 case),可能悄悄失去原意。計畫要求動工前逐一檢視並記入 `stage6.md`,我認為足夠。

要改的一項:計畫只說頁面會寫「`http:/host` 顯示 `down`」,沒說寫在哪裡,第 16 列也不檢查。使用者看到 `down (server unreachable)`,會去查 Health 表的那一列,而那列現在只說檢查 URL,還會把人引去查 proxy。

**2. A**

贊成的最強理由:不會送出 token,也符合已核准的 TR-28。B 只在有 token 時才有幫助,沒有 token 時打錯仍顯示 `down`,行為反而不一致;為此再改一次規格並請使用者決定,不划算。

反對的最強理由:少打一條斜線,和少打 `http://` 是同類錯誤,後者有明確訊息,前者卻像 server 沒開。高中生可能花很久查錯方向,也不一定會去看文件。所以 A 要成立,上面那項修改是必要的。

```json
{"1":{"verdict":"approve with changes","changes":["第 18 列與第 16 列:在 docs/site/tui.md 及其鏡像的 Health 表「— down (server unreachable)」那一列,寫明 http:/127.0.0.1:8765(只有一條斜線)沒有 host,會顯示這一行,要改成 http://127.0.0.1:8765;第 16 列的測試檢查兩種語言的這一列都有這個錯誤寫法和正確寫法"]},"2":"A"}
```
