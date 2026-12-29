# Security review：T-0085

- **範圍**：`68e8193...58725e3`，branch `tickets/T-0085/client-keeps-its-token`；沒有未提交的檔案。之後的修正 `58725e3..09a44f7` 由第二輪審查，再之後的由 `../reports/T-0085/stage6.md` 裡的複查涵蓋。
- **做法**：一位 `harness-reviewer`（新的 context，只讀檔）列出所有候選，不受上游門檻限制；另一位獨立的 `harness-reviewer` 逐項過濾，並審查修正。兩位都沒有執行程式；標「執行過」的由主 session 執行。
- **威脅模型**：server、proxy 或中間的任何人可能有惡意；學生會把當機報告分享出去；TUI 的可用性算在內。輸入指令的人可信。之後的 Textual 8.x 改變印報告的方式也算在內。
- **結論**：沒有 HIGH 或 MEDIUM。內建的 client 保存的 token、網址與 proxy 的登入資訊，沒有找到進入報告、log 或另一台 server 的路徑；server 自己把 token 送回來的情形屬於 T-0088。**T-0085 不能單獨發佈，要等 T-0088。**

| 編號 | 內容 | 嚴重度，信心（過濾後） | 處置 |
|---|---|---|---|
| C-01 | 之後的 Textual 若用 `error_console.print_exception()` 或 `log()`，變數會印出 | LOW，0.95 | **已修正**，先紅後綠 |
| C-02 | 例外的訊息很長時，Rich 上色的時間隨長度平方增加，期間按鍵無效 | LOW，0.9，以前就有 | 移到 T-0088，列為驗收條件。內建 client 的例外很短，走不到；自己寫的 client 或 app 把整份回答放進例外才會 |
| C-03 | 不帶參數的 `panic()` 放行整個佇列 | LOW，0.95 | **已修正**，由 mutation 證明 |
| C-04 | 子類別覆寫 `panic()` 時，會自己繪圖的例外繞過我們的報告 | LOW，0.95 | **已修正**，先紅後綠 |
| C-05 | 學生從 callback 或 thread 印的文字被換成 LEFT-OUT | LOW，0.95，不洩漏 | **已修正**，先紅後綠 |
| C-06 | 錯誤數量的附註可以夾帶別的內容 | LOW，0.9 | **已修正**：只取數字 |
| C-07 | stderr 沒有人讀時，`SystemExit` 離開 `run()` | LOW，0.9，以前就有 | **已修正**。執行過：process 的結束代碼是 120，和 0.7.2 相同，由 Python 收尾時決定 |
| C-08 | 訊息裡的跳脫序列原樣到終端機 | LOW，0.9，以前就有 | T-0088（reading 12） |
| C-09 | 打開 `httpcore` 的 `DEBUG` log 時，SOCKS proxy 的登入資訊以明文寫出 | LOW，0.95，以前就有 | T-0089：頁面談 log 的那句。攻擊者打不開這個 log |
| C-10 | `aclose()` 之後 client 仍保有 token | INFO，0.95 | 接受：同一個 process 不是信任邊界，關閉後不再送出 |
| C-11 | 放行清單不清空 | INFO，0.95 | 接受：以物件本身比對，內容是我們的報告或程式自己的字 |
| D-01 | 鍵盤 thread 失敗時，Textual 8.2.8 今天就把自己的 traceback 交給 `panic()`；沒有變數，結束代碼 0 | LOW，0.95，和以前一樣 | 接受：無法和學生自己印的 `Traceback` 分辨。執行過：0.7.2 與本票都印出、都沒有變數。寫進 T-0089 要告訴使用者的風險 |
| D-02 | 之後的 Textual 若經 callback 或 thread 印自己的報告，會放行 | LOW，機制 0.95，發生 0.1 | 接受，並列進同一項風險；這是 C-05 的代價 |
| D-03 | 印 LEFT-OUT 取代 `log()` 時，stderr 的錯誤會離開 | LOW，0.9 | **已修正**，有 mutation |
| D-04 | `panic()` 的判斷依賴 Textual 先設定結束代碼 | LOW，發生 0.05 | 接受：今天的順序正確，沒有變數；T-0088 決定是否也遮罩 |
| D-05 | 壞掉的 pipe 之後 console 保持安靜 | INFO | 接受 |
| D-06 | 當掉過的 app 再次執行沒有實際功能 | INFO，執行過 | **已修正**：拿掉那段程式，docstring 請人建立新的 app |
| D-07、D-08 | 從別的 thread 呼叫 `panic()` 時可能取到別項；D-02 沒有測試 | INFO | 接受：佇列裡沒有含變數的報告；D-02 沿用委員會對「第十三種方式」的決定 |

兩個測試的小點（`TEXTUAL*` 沒有清掉、隨機 token 出現在測試名稱裡）已修正；都是假的 token。

## 沒有涵蓋

- 審查者只讀了 Textual 8.2.8。8.0.0 由測試與 stage 8 執行過。Windows 的輸入與舊式 console、`textual_dev`、notebook 的顯示、套件弱點掃描沒有查。本票沒有改相依。
