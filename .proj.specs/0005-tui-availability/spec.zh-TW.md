---
synced_from: spec.en.md
synced_from_sha: ab5241545e78ef4b5feeb7c25102c3170a0b6132
---

# Spec：TUI availability

本檔是 `spec.en.md` 的稽核用譯本，正文以英文版為準。所有驗收條件（AC）都由
[traceability.md](traceability.md) 推導而來，traceability 是唯一的事實來源。Review 第 2 輪之後 spec
不再修訂；該輪的 finding（[review/round-2.md](review/round-2.md)）由 ticket 承接，不在本文內。

- Epic：`0005-tui-availability`
- 狀態：依 review 第 1 輪（`review/round-1.md`）修訂，供第 2 輪審查
- 列與驗收條件的事實來源：`traceability.md`（本 spec 由它推導，第 1 節定義本文使用的名詞）
- 需求：`requirement.md`（stage 1，2026-12-22 確認）
- 基準：`main` `e4d6957`；契約變更以 0.7.1 為基準描述
- 發行：0.7.1 之後的某個 release。版號由使用者在準備該 release 時決定（`requirement.md` 的未決問題）；
  該 release 要通過 ADR-0013 的 gate。

## 問題陳述

老師或學生用 `cantus tui` 觀看一個 `cantus serve`。Server，或 server 與 TUI 之間的任何東西，都可能很慢、
故障或懷有惡意，而目前 TUI 會跟著受害。如果回應一次只來一個 byte，在啟動時、按下 `r` 之後，以及在
Sessions 中移動時，任何按鍵都沒有反應，連 `q` 也一樣。一個很小的壓縮回應可以膨脹成數百 MB。45 kB 的
dataflow 可以變成一百萬行，250 kB 的極小項目會讓畫面凍結好幾秒。更新還在等待時選取另一個 run，
Inspector 最後可能又顯示原本那個。這些都有實測（`requirement.md` E1–E11；`reports/stage8-probe/`）。

## 解法

不論 server 在時間與大小上怎麼做，`cantus tui` 都能繼續使用。等待時按鍵仍有反應。每個 request 總共五秒，
每個回應最多 1 MiB，每個表格與文字分頁最多 1000 列或行，沒顯示的數量寫在分頁標題旁。Health 與 Inspector
用各自的文字說明出了什麼問題：逾時、太大、被壓縮。Inspector 顯示選取的 run，或顯示它正在載入，絕不會在新的
選取底下顯示前一個 run 的步驟。無法送出的 token 會清楚回報；這種情況和當掉時都不會印出 token。

## 使用者故事

1. 身為觀看慢速 server 的老師，我希望每個按鍵都持續有反應，這樣我就能切換分頁、暫停或離開，不必強制關閉終端機。
2. 身為 tunnel 很慢的學生，我希望知道 request 是逾時，而不是 server 連不上，這樣我才會往正確的方向找問題。
3. 身為連到學生 server 的老師，我希望過大與被壓縮的回應會被拒絕並清楚說明，這樣沒有 server 能耗盡我電腦的記憶體。
4. 身為使用清單很長的 server 的人，我希望看到前 1000 筆與其餘的數量，這樣畫面仍然流暢，我也知道有東西沒顯示。
5. 身為在 Sessions 中移動的使用者，我希望 Inspector 跟著我最新的選取，並在載入時告訴我，這樣我不會把一個 run 的
   步驟當成另一個的。
6. 身為使用者，我希望即使 request 進行到一半，`q` 也能乾淨離開，這樣我的終端機不會留下錯誤訊息。
7. 身為貼錯 token 的學生，我希望看到清楚的訊息與失敗的 exit status，這樣我不必把 token 給任何人看就能修正。
8. 身為以 `CantusTUI` 或它的 client 為基礎開發的學生，我希望 migration guide 列出改變的行為，這樣我能調整程式。

## 驗收條件

T 是 client 的期限：client 的測試中是 2 秒，條件提到 T/2 時是 4 秒。「扣住」表示測試先不送出回應；「立刻」的定義在
traceability 第 1 節。

### Client：時間

- **AC-01** 三種 request 在已連線、但整個回應到 T 時還沒收完的情況下，都會在 T 到 T + 1 秒之間回傳 `TIMED_OUT`，
  不論 server 是沉默、慢慢送 header 或 body，還是從不停頓太久；重用的連線也一樣。在 T 之前收完的回應是正常結果。
  T 預設 5.0 秒；`timeout` 不是大於 0 的有限數字時丟出 `ValueError`。（TR-01–05、TR-69–70）
- **AC-02** 到 T 時還沒連線的 request，在 T + 1 秒內回傳，`error` 以 `ConnectTimeout: ` 開頭，經過 HTTP proxy 也一樣。
  這種結果、被拒絕的連線，以及 body 傳到一半中斷的連線，`status` 都是 `None`，並顯示為 unreachable。
  （TR-06–08、TR-68）

### Client：大小與編碼

- **AC-03** 1,048,576 bytes 的 body 會被接受，1,048,577 bytes 則得到 `TOO_LARGE` 與該回應的 status；每種 request、有沒有
  `Content-Length`、錯誤回應與 trace 的 404 都一樣。Client 計算實際收到的量，不採信宣告的量，並且會停止讀取：
  server 之後沉默時，client 在 T/2 內就回傳；要送 100 MB 的 server 送不出其中的 20 MB。Client 不保存 cookie。
  （TR-09–14、TR-71）
- **AC-04** 每個 request 只要求 `Accept-Encoding: identity`。`Content-Encoding` 含有 `identity` 以外任何值的回應，不論
  status 為何，都得到 `COMPRESSED` 與該 status；body 很慢時也在 T/2 內回傳。（TR-15–18）

### 分頁

- **AC-05** 對 traceability TR-19 的全部 49 種組合，Health 顯示 traceability 2.2 與 0.7.1 的文字，不因 status 而異；只有
  兩個 request 都連不上時才顯示 `— down (server unreachable)`。`/introspection` 失敗時，除了 Health，由它提供資料的
  分頁都不變。（TR-19–20、TR-72）
- **AC-06** 當 trace 逾時、太大、被壓縮或連不上時，Inspector 在 run 的標題下方顯示 traceability 2.2 的文字，不因 status
  而異。（TR-21、TR-72）

### 背景工作

- **AC-07** 任何一個 request 被扣住時，不論在啟動時、按 `r` 後、移動游標後或按 Enter 後，按鍵 `1` 到 `5`、`p`、`q` 都有
  作用；按 `r` 後與移動游標後，`Down` 也能移動取得焦點的 Sessions 表格的游標。啟動時 Health 顯示 `(connecting…)`。
  第一次 `/introspection` 失敗時不會要求 trace，下一次更新會補上各分頁。（TR-22–24、TR-73）
- **AC-08** 進行中的更新與 Inspector request 各最多一個。更新期間的 `r` 或定時觸發不送出任何東西；更新不論以何種方式
  結束，之後的下一次都會開始新的更新。被扣住的 Inspector request 不會讓計時器停下。暫停時，進行中的更新仍會畫出
  結果，定時觸發不送出任何東西，`r` 與選取仍有作用。子類別自己的 exclusive worker 不影響這兩者。
  （TR-25–29、TR-74）

### 選取與 Inspector

- **AC-09** 一次選取送出一個 trace request，並取消進行中的那個；較早選取的回應絕不會畫出來，兩列 id 相同時也一樣。
  Enter 會開啟 Inspector 分頁。表格重建不算選取：更新之後，為游標所在的 run 送出一個 request，若該 run 的 request 還在
  進行中則不送，而且不會為它顯示 `(loading…)`。只要那一列的 id 相同，游標就留在原列，否則跟著 id 走。標題永遠顯示
  游標所在列的值。（TR-29–37、TR-75–76）
- **AC-10** 不論是因為選取或表格重建，只要游標所在的是另一個 run，Inspector 就立刻顯示該 run 的標題與 `(loading…)`，
  不留下前一個 trace 的任何一行，並送出一個 request；在已經顯示的那一列按 Enter，內容會保留到新的回應到達。
  沒有可用 id 的列顯示 `?`，完全沒有列時顯示 `(no session selected)`，兩者都不送 request。（TR-38–43）

### 清單

- **AC-11** Sessions、Tools、Queue 依序畫出前 1000 筆。超過時，上框線中的標題以 ` · N hidden` 結尾，N 是確切數字；在
  140×40 與 80×24 的終端機上不必捲動就看得到，原因消失後它也消失。Health 的計數與 `active` 標記仍使用整份清單。
  （TR-44–48、TR-77）
- **AC-12** `format_replay` 與 `format_dataflow` 最多回傳前 1000 行，再加一行 `… N more not shown`；它們所在分頁的標題
  顯示與 AC-11 相同形式的 N。Dataflow 把節點與 edge 的行合併計算。在 edge 行中，edge 的 label 與目標各截斷為 80 個字元；
  其他值都不縮短。Traceability TR-51、TR-80、TR-81 的最壞情況在 CI runner 上各少於 1 秒，TR-78 的輸出少於 110 萬個
  字元。（TR-45、TR-49–52、TR-77–81）

### 離開與當掉

- **AC-13** Request 被扣住時按 `q` 或 `ctrl+q`，app 以 return code 0 結束，先取消 request，再關閉 client 一次，之後不送出任何
  東西。在 TLS handshake 完成前、header 到達前或 body 傳到一半時取消 client 的呼叫，會在 1 秒內丟出 `CancelledError`，
  並在 1 秒內關閉連線，CI 執行的每個 Python 版本都一樣。（TR-53–54）
- **AC-14** Client 丟出未預期的例外或 `MemoryError` 時，app 仍會結束，return code 是 1，`cantus tui` 接著以 status 1 結束。
  在連線、送出、讀取或解碼時當掉所印出的 traceback 不含 token，`bearer` 與 `api-key` 都一樣；只有當輸出含有帶區域變數的
  `cantus/tui/client.py` frame，而且 TR-56 的對照組確實印出 token 時，這次測試才算數。無法使用的 token 會讓指令印出
  traceability 2.4 的訊息並以 status 1 結束，也會讓 client 丟出 `ValueError`；兩者都不顯示 token。
  （TR-55–56、TR-82–83）

### 文件與紀錄

- **AC-15** TUI 頁面與它的 zh-tw 版本含有 traceability TR-57 到 TR-59 列出的文字與說明，引用的文字與畫面完全相同，由
  `tests/docs/test_tui_page.py` 檢查。`cantus/tui/` import 的每個第三方 module 都由 `tui` extra 宣告。
  （TR-57–60、TR-84）
- **AC-16** `CHANGELOG.md` 的 `[Unreleased]`，以及 `docs/migrations/` 中從 0.7.1 到本 epic 所屬 release 的 migration guide，
  列出下方「契約表面」的每一項。兩者都在 T-0042 進入 `main` 之後，由 stage 4 指定的票撰寫；沒有它們，epic 就不關閉。
  （TR-61）

### 真實終端機（stage 8，ticket build）

使用的 harness 是 `reports/stage8-probe/`，除非條件另有說明，都在 Python 3.13 上執行。紀錄要寫明 commit、機器與版本，
並保留擷取的畫面；較慢的機器不承諾數字。「1 秒內有反應」指的是每一次按鍵，每個情境在預設輪詢間隔下至少按 20 次
數字鍵，再加上 `q`。

如果同一次執行中 `control` 沒有通過，或 server 的 log 沒有該情境要測的 request（harness 會印出 `VACUOUS`），該情境就是
**未驗證**，並保持未結案。在已驗證的情境中，該出現的文字或提示沒有出現，就是**失敗**。

- **AC-17** 面對每秒送一個 byte 的 server，在啟動時（`/introspection` 與 `/health`）、按 `r` 後、移動游標後與按 Enter 後，
  每次按鍵都在 1 秒內有反應；慢速 request 開始 6.5 秒後，畫面上有 traceability TR-62 為它指定的文字。（TR-62）
- **AC-18** 面對 traceability TR-63 的九種 server，每次按鍵都在 1 秒內有反應，並且畫面上有該處指定的提示。面對 gzip 回應與
  1 MiB + 1 byte 的回應也一樣，而且 Health 顯示對應的文字。（TR-63–64）
- **AC-19** 當 run r0 的第一個 trace 晚三秒到達時，擷取的畫面在出現過 r1 之後都不再出現 r0。四個 `quit-` 情境中，`q` 都在
  1 秒內以 status 0 結束，沒有 traceback，Python 3.13 與 3.10 都一樣。面對真實的 `cantus serve`，五個分頁顯示
  traceability TR-67 列出的內容，兩個不同的 run 各自顯示自己的步驟。無法使用的 token 依 traceability 2.4 結束。
  （TR-65–67、TR-85）

## 實作決策

- **Client。** 三種 request 共用一條以串流讀取 body 的路徑：先依 header 檢查編碼，計算原始 bytes，再解析。一個整體期限
  涵蓋整個呼叫。期限到時，由 request 當時是否已連線來決定是「逾時」或「連不上」，而不是看兩個相同的計時器誰先
  觸發；httpx 的 `trace` extension 提供這項資訊（已在 probe 中確認）。它也會回報 proxy 的 `CONNECT`，那不算數。Client 的
  cookie 儲存區拒絕所有 cookie。
- **期限的實作方式。** 必須能在沒有 `asyncio.timeout` 的 Python 3.10 上運作，而且絕不吞掉外來的取消；據報
  `asyncio.wait_for` 在 3.10 上會這樣。httpx 本來就相依的 anyio 在 probe 中通過了這兩項檢查；如果直接 import 它，就由
  `tui` extra 宣告。
- **App。** Message handler 只啟動背景工作就返回。共有兩個位置：更新（一次一個，第二個會被丟棄；不論更新如何結束，位置
  都會空出來）與 Inspector request（新的選取會取代它）。更新不會取代同一個 run 的 Inspector request：如果 trace 比輪詢
  間隔慢，每次輪詢都取消上一個，就永遠看不到結果。每個 Inspector request 都帶有序號，只有目前的那個可以畫出結果。
  兩者都在自己的 worker group 中執行，子類別在預設 group 中的 exclusive worker 因此不會影響它們。
- **一次更新中的兩個 request 維持依序執行，** 與現在相同。因此兩者都慢的 server 最多要 10 秒才會被回報；這段期間鍵盤
  仍有作用。
- **表格重建不發出事件。** Sessions 表格重建時不發出 highlight 事件；其他任何游標移動都是選取，包括子類別呼叫的
  `move_cursor`。
- **錯誤** 的攔截範圍不比 0.7.1 更廣：client 丟出的未預期例外或 `MemoryError` 仍會結束 app（D7），繪製分頁時丟出的例外
  仍以 `?` 留在該分頁（0002 的 AC-10）。`run_tui` 把當掉轉成 exit status 1，不必修改 CLI module。
- **清單。** 分頁與 helper 到 1000 就停止產生，並由長度算出 N，不建立其餘內容。提示放在上框線的分頁標題旁：Tools、
  Dataflow、Inspector 的高度與內容相同，最後一行與下框線都在畫面外，也沒有按鍵能捲過去。標題只含一個數字與固定
  文字，因此它的 markup 解析不會碰到 server 的文字。
- **相乘的情況。** 只畫一次的值不會超過 body 上限。Dataflow edge 行的兩個值各可能被畫上千次，所以要截斷。節點 id 的索引
  不對 server 選擇的整數做 hash：Python 的整數 hash 可以預測，字串 hash 則不行。
- **機密。** Textual 當掉時會印出區域變數，而套件的 frame 持有 header。因此離開 client 的例外不帶套件的 frame（型別
  相同，沒有 cause 或 context；已確認 token 消失、型別保留）。新程式碼不把 token、header 對照表或 request 物件留在區域
  變數中；`trace` callback 會收到 request，但只讀取它的 method。無法使用的 token 在 client 存在之前就會被拒絕。

### 契約表面（Charter 第 2 項），以 0.7.1 為基準

0.7.1 有 `FetchResult.status`；`error` 的值有 `HTTP <status>[: <detail>]`、`invalid JSON`、`invalid run id` 與
`<exception>: <message>`；`FetchResult` 的相等比較包含 `status`。本 epic 改變：

1. 新的 `error` 值與匯出的常數 `TIMED_OUT`、`TOO_LARGE`、`COMPRESSED`。讀取逾時原本是 `ReadTimeout: …`，現在是
   `timed out`，即使 header 已經到達，`status` 仍是 `None`。Trace 的 404 如果太大或被壓縮，就是錯誤。
2. `IntrospectionClient(timeout=)` 限制整個 request，而不是每次讀取；只接受大於 0 的有限數字（之前 `None` 與
   `httpx.Timeout` 都能用）。
3. `IntrospectionClient` 要求 `identity`，拒絕經過編碼的回應與超過 1 MiB 的 body，不保存 cookie，遇到無法使用的 token 時
   丟出 `ValueError`。它丟出的未預期例外不再帶有套件的 frame。
4. `CantusTUI` 在第一次更新完成前就已經 mount。`action_refresh` 在更新完成前就返回，而且已有更新進行中時不做任何事。
   在這兩者之後立即讀取分頁的子類別與 headless 測試必須等待更新完成。
5. 表格重建不送出 `RowHighlighted` 訊息；一次更新最多要求一個 trace，而不是最多三個。子類別呼叫 `move_cursor` 仍算選取。
6. 更新之後，只要那一列的 id 相同，游標就留在原列；之前會移到第一個有該 id 的列。選取的 run 消失時，Inspector 為第一列
   顯示 `(loading…)`。
7. App 會啟動自己的背景 worker，因此子類別的 `on_worker_state_changed` 會看到它們，`workers.cancel_all()` 會結束它們。
8. Health 與 Inspector 的新文字，以及匯出的 `LOADING_TEXT`。`update_health(reachable=False)` 現在表示兩個 request 都連不上，
   而不是沒有任何完整的回應。
9. 每個表格最多 1000 列；`format_replay` 與 `format_dataflow` 最多回傳 1001 行，`format_dataflow` 把 edge 行的兩個值各截斷
   為 80 個字元。
10. Tools、Dataflow、Inspector 有框線，分頁標題可能以 ` · N hidden` 結尾。
11. `cantus tui` 當掉或 token 無法使用時以 status 1 結束；此時 `run_tui` 丟出 `SystemExit`。
12. 如果程式碼 import anyio，`tui` extra 會宣告它。

注入的 client 必須自備期限：它要多久，app 就等多久，這段期間不會開始其他更新。

## 測試決策

- 測試斷言呼叫者、使用者或 server 看得到的東西：結果、收到的 request、分頁文字、游標位置、exit code。不讀取 worker、
  序號或 private attribute。
- Seam，由高到低：真實終端機中已安裝的指令（stage 8）；透過 Textual pilot 驅動的 `CantusTUI`，搭配可以扣住回應的注入
  client；分頁 widget 與匯出的 format helper；`IntrospectionClient`。Client 保留針對 status 與 header 的 respx 測試，並新增
  一個 seam：控制時間與 bytes 的 loopback HTTP server，因為 respx 一次就給出整個回應。
- 有一個測試檢查預設的 T。Pilot 測試用 event 扣住回應，不用 sleep。
- 依賴契約清單第 4、5、6 或 10 項的既有測試隨之修改，包括 `tests/tui/test_malformed_data.py` 中針對重複 id 的兩個游標
  斷言；其他既有斷言應該都不需要改。
- 既有範例：`tests/tui/test_client.py`、`test_app.py`、`test_failed_answers.py`、`test_malformed_data.py`、
  `tests/docs/test_tui_page.py`（頁面引用的文字），以及 T-0041 的 stage 8 harness。
- Stage 8 在 ticket build 上執行 probe 的 harness。**這與 ADR-0018 不同，** 它的表格要求 `cantus tui` 面對真實的
  `cantus serve`：AC-17、AC-18 與部分 AC-19 使用 stub，因為無法讓真實的 server 這樣異常。AC-19 也會執行真實的 server。
  T-0041 的做法相同。

## 範圍外

- `cantus serve` 端的上限或分頁，以及它的壓縮功能。
- 終端機程式本身的 CPU 與記憶體用量。
- T-0041 放棄的顯示項目（C1–C5、N3）。
- 用來調整這些上限的命令列 flag 或設定。
- 只畫一次的值的長度上限（E9）。
- 用鍵盤捲動 Tools、Dataflow 與 Inspector。0.7.1 也做不到，滑鼠滾輪可以。這是另一項變更。
- 主機名稱查詢還在進行時，讓 `cantus tui` 提前返回。
- 針對較慢的機器、其他終端機，或比預設更短的輪詢間隔，承諾反應時間的數字。
- 在真正的 `MemoryError` 之後繼續執行。

## 其他說明

- **使用者確認的介面與 seam。** 2026-12-22 在 `/to-spec` 時：S1 三個匯出的常數作為 `error` 值，`FetchResult` 不加新欄位；
  S2 提示放在表格的下框線，已由 S5 取代；S3 匯出的 format helper 截斷自己的輸出；S4 loopback 測試 server。同日 review
  第 1 輪之後：S5 提示放在上框線的標題旁，Tools、Dataflow、Inspector 加上框線；S6 dataflow edge 行中重複的 label 截斷為
  80 個字元；S7 無法使用的 token 會被回報，當掉時以失敗的 status 結束且不印出 token；S8 進行中的主機名稱查詢可能延後
  離開，並寫在頁面上；S9 不保存 cookie。
- **S6 的寫法比當時提給使用者的範圍更廣：** edge 自己的 label 與目標的 label 都會截斷，因為共用 id 的節點會以同樣的方式
  重複它（實測：0.03 MB 讓畫面凍結 2.6 秒）。
- **本 spec 與 `requirement.md` 不同之處。** M1：程式移動游標也算選取，不只使用者的動作；某個 run 的 trace request 還在進行
  時，輪詢不再送出；表格重建讓另一個 run 位於游標處時，會顯示 `(loading…)`。D5 與 E9：S6。M7：S5。M8 的 `q` 在 1 秒內：S8。
- **撰寫本 spec 時決定、** 開放審查的事項：Inspector request 與更新分開（TR-27、TR-34）；重新載入時 Enter 保留已顯示的 trace
  （TR-40）；被壓縮或過大的 404 是錯誤（TR-14、TR-17）；不使用宣告的 `Content-Length`（TR-13）。
- **誠實的大小（M9）。** 100 個 run 加上 200 個有三個參數的 Tool，roll-up 是 191 kB，約 15 kB 加上每個 Tool 0.9 kB；大約
  1,100 個這樣的 Tool 會達到 1 MiB（`reports/tunnel-probe/`）。超過的 server 完全無法顯示，Health 會說明原因。
- **接受的代價。** 透過本來會壓縮的 tunnel 時，TUI 每次輪詢都收到完整大小：200 個 Tool 的實測是 191 kB，而不是 9 kB，
  要在期限內收完大約需要 0.3 Mbit/s；0.7.1 能用的更慢連線，現在只會逾時。被 proxy 壓縮的錯誤頁會回報為被壓縮，不顯示
  status。良好的資料要等慢速的 `/health` 結束才會畫出，與 0.7.1 相同。忙碌的 server 淘汰選取的 run 之後，第一列是最舊的
  run，也會是下一個被淘汰的。按住方向鍵會為每一列開啟並關閉一條連線（M2：沒有 debounce）。
- **已知限制。** 一個 900 kB 的儲存格加上 999 個小列，在 headless 執行中讓畫面凍結 0.8 秒；暫停時翻閱這樣的清單，八頁就讓
  記憶體從 70 MB 增加到 320 MB，翻完全部估計約 1 GB。它有上限，AC-18 會量測時間（`wide-cell`）。
- **5 秒的依據（M10）。** 經過 tunnel 最慢的完整回應花了 0.53 秒。
- **信任邊界。** 惡意、故障或緩慢的 server，或它與 TUI 之間的任何東西（proxy 或 tunnel），控制每個回應的時間、大小、編碼、
  header 與內容。任何能呼叫 server 的 Tool 的人，都控制 run 的數量與部分 trace 內容；用大約 1 MB 的參數名稱，他們可以讓
  自己 run 的 trace 大到無法檢視。要保護的是：使用者機器的鍵盤、記憶體與 CPU，環境變數中的 token，以及使用者以為自己
  正在看的是哪個 run。Token 的發現更正了 T-0041 security review 的 C8。
- **工作順序。** T-0042 進入 `main` 之前，本 epic 不動那張票會修改的檔案，包括 CLI module、CHANGELOG 與 migration guide
  （AC-16）。產品變更能不能在 0.7.1 打 tag 之前合併，由使用者在 stage 4 決定。
