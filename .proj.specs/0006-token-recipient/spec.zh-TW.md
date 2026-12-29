---
synced_from: spec.en.md
synced_from_sha: 81d1a64e2af1f82425833b5b9a0942b6a4a9f332
---

# Spec：誰會收到 `cantus tui` 的 token

> **2026-12-29：** 第 2 輪 review 之後凍結。`ticket-rules.md` 第 2 節與本檔不同時，以 `ticket-rules.md` 為準。使用者已在 2026-12-29 確認 Q3 與 Q4（見該檔第 1 節）。

本檔是 `spec.en.md` 的稽核用譯本，正文以英文版為準。Review 第 2 輪之後 spec 不再修訂；該輪的 finding 怎麼處理，寫在 [ticket-rules.md](ticket-rules.md)，與本文不同時以該檔為準。

- Epic：`0006-token-recipient`
- 狀態：依 review 第 1 輪（`review/round-1.md`）修訂，供第 2 輪審查
- 列與驗收條件的事實來源：`traceability.md`，本文用到的名詞定義在它的第 1 節
- 需求：`requirement.md`
- 基準：`main` 的 `2580608`，其中 `cantus/` 與 0.7.2 相同；所有改變都以 0.7.2 為對照
- 發行：0.7.3，支援 Python 3.10 與 3.11 的最後一版，要通過 ADR-0013 的 gate

## 問題陳述

學生或老師把 token 和 server 的網址交給 `cantus tui`，但 token 也可能被別人收到：

- 電腦使用的 proxy，即使 server 就在同一台電腦上。
- 網址寫 `localhost` 時，在 `[::1]` 上等待連線的程式。
- `http://` 網址沿途的任何人，或網址裡的名稱所指向的電腦。
- 在 Python 裡，另一個 client 的 server。

如果 server 把 token 送回來，TUI 會畫在老師投影的畫面上。還有兩種錯誤沒有任何提示：驗證模式打錯時不會送出 token；網址裡有帳號密碼時，會取代 token。以上都有實測（`requirement.md` 的 E1 到 E6）。

## 解法

token 只送到使用者指名的 server。server 在這台電腦上時，直接連線。`localhost` 先代表 `127.0.0.1`，只有在那裡一直沒有程式等待連線時，才代表 `[::1]`。目標是另一台電腦的 `http://` 網址時，不送出 token；程式用一行說明原因，願意接受風險的人可以加旗標放行。Python 的 client 一直使用建立時的 token。
server 把完整的 token 送回來時，畫面與當機報告都以 `***` 代替。當機報告不再印出變數。上述兩種錯誤會變成明確的錯誤訊息。

## 使用者故事

1. 身為電腦設有 proxy 的學生，我希望 dashboard 直接連到我自己的 server，這樣 proxy 看不到我的 token，我也不必設定 `NO_PROXY`。
2. 身為使用共用電腦的學生，我希望 `localhost` 連到我的 server，而不是別人的程式，這樣沒有人能收走我的 token。
3. 身為把 `https://` 打成 `http://` 的學生，我希望在 token 送出之前就被擋下，這樣我不必換 token。
4. 身為在自己的網路上用 `http://` 看課堂 server 的老師，我希望錯誤訊息告訴我要加什麼、代價是什麼，這樣我一分鐘內就能繼續。
5. 身為投影 dashboard 的老師，我希望 server 送回來的 token 會被遮住，這樣全班不會看到。
6. 身為在同一個 notebook 看兩個 server 的學生，我希望每個 client 都用自己的 token，這樣兩個 server 都不會拿到對方的。
7. 身為打錯驗證模式，或把帳號密碼留在網址裡的學生，我希望看到指出錯誤的訊息。
8. 身為升級的使用者，我希望每個改變都列出來並說明要做什麼，這樣不會有東西無故失效。

## 信任邊界與秘密

| 邊界 | 這個 epic 怎麼處理 |
|---|---|
| `cantus tui` → 環境或系統設定的 proxy | 目標在這台電腦時不會經過；目標是另一台電腦時照舊 |
| `cantus tui` → 這台電腦上的其他程式或使用者 | `localhost` 優先使用 `127.0.0.1`。server 停止後，佔用同一個 port 的程式認不出來（K4，已接受） |
| `cantus tui` → 網路 | 除非放行，否則 token 不經 `http://` 送出；`https` 照舊 |
| server 或它的呼叫者 → 畫面、報告，以及看到的人 | 遮住完整的已知 token；server 送來的其他內容仍不可信 |
| 同一個 process 裡的程式碼 → client | 不算邊界：這種程式碼本來就能讀環境變數 |

| 秘密 | 誰可以收到 |
|---|---|
| token | 網址指名的 server；加了旗標，或經過會解開 `https` 的 proxy 時，還有沿途的人 |
| 網址裡的帳號密碼 | 網址指名的 server，照舊；報告會遮住 `@` 前面的內容，照舊 |

## 實作決定

- **是不是這台電腦，只看網址。** 規則與 `cantus serve` 判斷 loopback 主機的規則相同，只差帶 zone 的位址。client 不能直接 import 那段程式，因為它需要 `serve` extra，所以要搬到共用的地方，或用測試比對兩者。判斷用的是 HTTP 函式庫解析出的主機，因此檢查和連線不會對同一個網址有不同解讀。不會為了判斷去查名稱，因為查到的結果可能改變。
- **目標在這台電腦時，不讀任何 proxy 設定。** 不是讀了再忽略，而是根本不查，所以壞掉的 proxy 設定不會讓 client 無法使用。
- **`localhost` 在 client 裡變成兩個位址。** 只有系統拒絕第一個位址的連線時，才試第二個；第一個位址只要有一次不是以「拒絕」結束，就不再試第二個。少了後半句，等在 `[::1]` 的程式就能在 server 每次重新啟動時拿到 token。
  只看「沒連上」並不夠：連線建立後立刻被重設，看起來也像沒連上（實測：Linux 每 100 次有 82 次，macOS 有 20 次）。不使用函式庫讓 IPv6 與 IPv4 競速的做法，因為先回應的會勝出。請求的 `Host` 標頭仍是 `localhost`，憑證也以 `localhost` 檢查。
- **`http://` 的檢查在建立 client 時進行，** 早於任何名稱查詢或連線。client 的網址不會改變，也不跟隨轉址，所以檢查一次就夠。
- **有 token 時只接受 `http` 與 `https`。** HTTP 函式庫也接受 `ws`，會繞過檢查，以明文送出 token。
- **用一個參數放行，** 預設關閉，只接受真正的 `bool`；指令與 Python 用同一個名稱，沒有對應的環境變數。
- **client 只讀一次 token，** 並存放在自己的 `repr` 與屬性的 `repr` 都不會顯示的地方。0.7.2 的規則不變：例外離開 client 時，不帶各層的變數值。
- **先遮蔽，再截短或跳脫，** 在資料與繪製的交界處進行，而且只處理顯示上限所需要的部分。整段遮蔽很長的值，會讓 epic 0005 限制住的成本重新出現：一個回應要 0.3 秒，現在是 0.01 秒（實測）。app 從 client 取得遮蔽功能，不從環境變數取得。app 保存的資料與查詢用的 id，都維持 server 送來的原樣。
- **報告不印變數。** 如果要遮蔽變數，就得知道 token 在報告裡的每一種寫法，而且蓋不到太短的 token 與網址裡的密碼。訊息則會遮蔽。
- **報告出問題時寧可不印。** 我們的報告取代 Textual 的報告，Textual 就完全不會製作它自己的。替換的位置在 Textual 8 屬於私有介面，而 0.7.3 是兩個 Python 版本的最後一版，所以之後的 8.x 不能讓變數又印出來。最後負責列印的是 app 的公開屬性；它只印我們的報告或一行固定文字，絕不印 Textual 自己產生的報告。
  prototype 已經這樣做，harness 也有一個案例把這個掛點拿掉。
- **至少八個字元** 的 token 才會遮蔽，以免誤遮畫面上的一般文字。這不代表八個字元就夠安全。
- **實測用的 prototype**（`reports/probe/prototype.diff`）證明，以上都能在 client、app 與各個 pane 裡完成，不需要新的相依套件。它不是正式實作。
- ADR-0020 記錄很難收回的決定：預設不經 `http://` 把 token 送到另一台電腦。`CONTEXT.md` 沒有新增名詞。

## 驗收條件

每一條都列出它在 `traceability.md` 對應的列。「收到」以會記錄每個 byte 的 listener 判定，不用 mock。

- **AC-01**（TR-01 到 TR-04、TR-77）：server 在這台電腦上時，proxy 不會收到任何連線；程式不查詢 proxy 設定，結果也不受它影響，啟動時與執行中都一樣。目標是另一台電腦時，proxy 照 0.7.2 運作。
- **AC-02**（TR-05 到 TR-19）：使用 `localhost` 時，只有在這個 client 對 `127.0.0.1` 所有已經結束的嘗試都被拒絕的情況下，`[::1]` 才會收到連線。期限、`Host`、憑證名稱與路徑依各列規定。
- **AC-03**（TR-20、TR-25、TR-26）：沒有旗標時，有 token 又使用另一台電腦的 `http://` 網址，會得到 PLAIN。有 token 而網址不是 `http` 或 `https` 時，不論有沒有旗標都得到 SCHEME。不會查詢名稱，也不會連線。
- **AC-04**（TR-21 到 TR-24、TR-27、TR-28、TR-60、TR-69）：這些列的情況不會出現 PLAIN，由誰收到請求依各列規定。只有完整的旗標、argparse 認得的縮寫，或 `True` 才會放行。
- **AC-05**（TR-30 到 TR-35、TR-64）：client 的每個請求都帶著建立當時的 token；當時沒有 token，就一直不帶，與之後環境變數的變化無關。兩個 client 時，每個 server 只收到自己的 token。proxy 設定照 0.7.2 讀取。
- **AC-06**（TR-36 到 TR-39、TR-53 到 TR-58）：client 的 token 不會出現在它的 `repr`，也不會出現在屬性的 `repr`。報告不印任何變數：當機處區域變數裡的隨機值不會出現在報告中。報告會寫出錯誤的類型與位置。兩次執行只差在 token 時，印出的報告相同，1 個字元與 32 個字元的 token 都一樣。
  Textual 印自己的報告，或我們的報告製作失敗時，以 LEFT-OUT 代替，狀態碼為 1。要用第 5 節最舊與最新的 Textual 測試。**對照組：** 每一種保護各有一個，少了它就會失敗：函式庫訊息裡的帳號密碼（client 去掉變數值）、上述隨機變數（不印變數）、app 例外訊息裡由 server 送來的 token（遮蔽）。
- **AC-07**（TR-40 到 TR-44、TR-59）：七個 pane 與 `FetchResult.error` 顯示 server 的值時，結果與 0.7.2 顯示「遮蔽後的值」完全相同。每個 pane 都要看到遮蔽記號；沒有畫出來的 pane 不算數。TR-59 的高成本回應要畫得出來，而且按 `q` 後 1 秒內結束。
- **AC-08**（TR-46、TR-47、TR-52）：TR-46 所列的文字在報告裡維持原樣，只有已知 token 的每一種寫法被遮蔽。原始碼行與檔名不變。TUI 自己寫進 log 的錯誤資訊只有類型。
- **AC-09**（TR-48 到 TR-50）：TUI 依 server 送來的原值做判斷；`FetchResult.data` 不變；輔助函式、自己加的 widget 與自製的 client 照 0.7.2 繪製。
- **AC-10**（TR-45、TR-47、TR-50 到 TR-52、TR-70、TR-71、TR-76）：頁面與 docstring 寫出各列要求的內容，頁面要有兩種語言。頁面引用那四行訊息，並由測試與程式比對。頁面只承諾：至少 8 個字元的完整 token，照原樣送回時會顯示為 `***`。其餘是文字內容，由 stage 6 的 reviewer 逐句對照各列判定（P 類）。
- **AC-11**（TR-61）：驗證模式不等於三種之一時，得到 MODE。
- **AC-12**（TR-62）：網址裡的帳號密碼與 bearer token 並用時，得到 LOGIN，而且不送出任何東西。與 API key 並用，或沒有 token 時，照 0.7.2 送出。
- **AC-13**（TR-63、TR-65）：`--poll-interval`、`SSL_CERT_FILE`、`SSL_CERT_DIR`，以及各列寫明「照 0.7.2」的部分，行為不變。同時有兩個錯誤時，回報第 2.2 節順序中的第一個。
- **AC-14**（TR-31、TR-72、TR-73）：CHANGELOG 與升級指南列出第 4 節的每一項（第一項附上完整指令）、各項風險，以及沒有驗證的部分；待決問題與 ADR 依 TR-73 更新（除了項目清單由測試比對，其餘為 P 類）。
- **AC-15**（TR-74）：Stage 8：安裝好的 build 在第 5 節的三個環境都通過 `reports/probe/probe.py`。**無效規則：** 只有在 `control` 通過、除了第 5 節允許的案例之外都沒有略過，而且同一個 harness 在同一環境對 `2580608` 的 build，會讓 `baseline.txt` 列為失敗的案例失敗、其餘通過時，這次執行才算數；否則就是未驗證。
  這套流程已在兩個 build 上跑過（`reports/probe/README.md`）。
- **AC-16**（TR-75）：在 `windows-latest` 上，client class 的測試通過所列各列，使用該 job 最低與最新的 Python。這是 **stage-5 證據**，Windows 的 stage 8 仍為未驗證。測試加進安裝 workflow 的 `leaving` job，因此要修改 workflow。**無效規則：** 測試記錄每個 listener 收到的內容；應該存在的 listener 沒有啟動時（例如 runner 沒有 `[::1]`），測試要失敗，不能略過。
  它要在 `2580608` 上失敗過一次。票裡要寫下 TR-06 十次請求中最慢的一次；超過 4 秒就不符合條件，要交給使用者決定，因為期限是 5 秒。
- **AC-17**（TR-66 到 TR-68）：每個入口遇到可能出現的每一種訊息時，都照第 2.2 節的表結束，並把參數傳下去。

**與 ADR-0018 不同的地方。** ADR 要求 `cantus tui` 連到真的 `cantus serve`。這裡的 server 由 harness 自己提供，因為真的 server 不會把 token 送回來，也不會記錄誰被連線。其中 `real-server` 這個案例用 `cantus` 指令，以兩種模式連到真的 server。
**取代 epic 0005 的部分：** 它的 AC-14 與 TR-56 規定，當機報告要有區域變數才算數。這條規則到這個 epic 為止，新的對照組在 AC-06。

這個 epic 不驗證下列項目，CHANGELOG 會寫明：改版後的指令在 Windows 上的表現、真的 proxy 產品、真的第二台電腦、系統真正的 proxy 設定，以及第 5 節只留給 stage 5 的列。

## 測試決定

- 好的測試要為每個不該收到 token 的對象準備 listener，並斷言各自收到什麼。只檢查 HTTP client 如何設定的測試不算。
- 測試介面都是現有的：`IntrospectionClient` 對 loopback 上的 server、headless 的 `CantusTUI` 與它的 pane、獨立 process 裡的指令，以及透過 `tests/docs` 檢查的頁面。沒有新增。
- 「另一台電腦」不經網路測試：拒絕發生在查詢名稱之前；需要查詢的地方則替換查詢函式。
- 既有範例：`tests/tui`（0.7.2）的 loopback server 與秘密檢查工具，以及這個 epic 的 harness。
- 0.7.2 有些測試把 token 與帳號密碼、proxy 與本機，或改變的環境變數與已建立的 client 放在一起，斷言的是舊行為。由改變該行為的票刻意修改，並列在它的測試計畫裡。
- 0.7.2 中要求報告印出變數的測試也照這個方式修改。
- 測試用的 token 隨機產生，因為報告會印出原始碼行；頁面也會這樣提醒使用者。

## 不在範圍內

同 `requirement.md`。特別是：`cantus serve`；server 的訊息（T-0076）；httpcore 與 anyio 私有名稱的使用（T-0077 的其餘部分）；辨認 server 是否被換掉（K4）；遮蔽帳號密碼。

## 其他說明

- **與其他工作的關係。** T-0080 修改 `cantus tui` 離開的方式，在同一個指令函式裡。它是協調 session 的票，檔案還不在 `main` 上。這個 epic 的票要等它合入後才開始。
- **0.7.2 沒有預告這些改變。** 有幾項會讓原本可用的指令或程式在修補版失效。委員會選擇放在 0.7.3，因為 Python 3.10 與 3.11 的使用者之後沒有新版本。
- **等使用者回答：** 縮小 K2 與 K3 的兩項決定（`requirement.md` 的 Q3 與 Q4），以及兩個關於課堂的事實。如果答案改變某一列，這份 spec 會在 pull request 合併之前修改。
