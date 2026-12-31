# T-0076 安全審查（stage 7）

**範圍：**`c59936f`，base `4f7b95c`，branch `tickets/T-0076/serve-messages-without-secrets`。由全新 context 的 `harness-reviewer` 找候選，只讀程式與套件原始碼；C1、C2、C5 由主 session 實測。
**結果：**一個中度問題（C1）與一個低度問題（C2）是這次新程式沒涵蓋到的地方，都已修正並有測試。其餘是低度，修正或列為界線。

| # | 位置（`c59936f`） | 嚴重度／信心 | 內容 | 處理 |
|---|---|---|---|---|
| C1 | `googlechat.py:78` | 中／0.9，**實測成立** | proxy 網址帶 `?` 或 `#` 時，cantus 判斷可用，但 gRPC 會拒絕並把整個網址印到 stderr。實際會發生的例子：密碼開頭是數字、後面有沒編碼的 `#`（`http://student:2024#…@proxy`） | 已修：有 `?` 或 `#` 就當成不能用；加六個案例，其中兩個執行真的 gRPC |
| C2 | `_googlechat_internals.py:93` | 低／0.85，**實測成立** | 帳密含有 latin-1 以外的字元時，`requests` 丟出 `UnicodeEncodeError`（`repr` 有整個密碼）；SOCKS 網址含有某些全形字元時丟出 `ValueError`（文字裡有網址） | 已修：`ValueError` 也換成只有類型的 `TransportError`。目前 `serve()` 沒有把 HTTP client 給這個 channel，所以 `send()` 到不了這裡 |
| C3 | `_googlechat_internals.py:82` | 低／0.8，原本就有 | 把 service account 的 JSON 內容當成路徑時，Python 的錯誤會引用它 | 列為界線；建議併入 T-0078 |
| C4 | `googlechat.py:396` | 低／0.8 | 設了 `PUBSUB_EMULATOR_HOST` 時，gRPC 仍可能印出 proxy 網址 | 列為界線，寫進 CHANGELOG；emulator 是開發用途 |
| C5 | `googlechat.py:72` | 低／0.6，**實測成立**，原本就有 | `GRPC_ADDRESS_HTTP_PROXY` 不是 `ip:port` 時會被印出來，關掉 proxy 查詢也一樣 | 列為界線：這個變數不放帳密 |
| C6 | `telegram.py:130`、`discord.py:346` | 低／0.75，原本就有 | `httpx` 例外的 `.request.url` 含有 token；例外的文字沒有 | 列為界線 |
| C7 | `_outbound.py:75` | 低／0.8 | Telegram 的檔案網址與 Discord 的 webhook 網址沒有遮住 | 已修，並加測試；審查修正後也涵蓋不含版本號的 webhook 網址，以及 `discordapp.com` 和 `canary` 等子網域 |
| C8 | `cli.py:457` | 低／0.6 | 學生的模組在 import 時自己建立 HTTP client，錯誤會比 cantus 的檢查早出現 | 列為界線：那是學生自己的例外；先檢查 proxy 會蓋掉 registry 的錯誤 |

**false positive 檢查：**C1、C2、C5 直接實測，不需要另一位 reviewer 判斷。C3、C4、C6、C8 接受為真，只是不修。C7 照讀碼結果修正。
**其他確認：**Discord 的 log 只取數字與憑證原因；兩個正規表示式都沒有回溯爆炸；全域的 `httpx` filter 只加一次，不會丟掉紀錄；不經過 proxy 的連線仍使用 TLS，帳號自己簽 token。
**沒有涵蓋：**DEBUG 與 `GRPC_TRACE` 的輸出、相依套件的已知漏洞、可用性、Windows、其他版本的 grpcio。
