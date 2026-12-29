# T-0095 安全審查

- **日期**：2026-12-29。**範圍**：base `68e8193`、HEAD `73c3eac`，branch `tickets/T-0095/provider-requests-are-accepted`，只有已 commit 的變更。
- **做法**：一位獨立 reviewer 找候選，另一位獨立 reviewer 逐項判斷是不是誤報；兩位都只讀程式碼。C1 與 C4 由主 session 在本機 server 上實際執行確認。
- **結論**：沒有 high 或 medium，沒有一項達到上游方法的回報門檻。C1、C2、C4 仍然修正。

| # | 候選 | 判定 | 處置 |
|---|---|---|---|
| C1 | `google.py`：把 key 誤傳成 `chat(…, api_key=KEY)` 時，pydantic 的錯誤訊息會印出整把 key；以前的 `TypeError` 只有參數名 | 成立，low，本次新增。執行確認：39 個字元全部印出 | 已修（`bf43f64`）：cantus 先檢查名稱，丟出只含名稱的 `TypeError`。同類：值放在 `config={…}` 裡，或已知欄位給錯型別時，訊息仍會含值；前者 0.7.2 就如此，由 SDK 自己驗證，接受 |
| C2 | `try_with_a_key.py`：環境變數的 key 結尾帶換行時，`requests` 的錯誤用跳脫後的文字印出 key，遮蔽對不上（只限 google） | 成立，low，本次新增；腳本不隨套件發佈 | 已修（`bf43f64`）：讀入後去掉前後空白，遮蔽時也比對跳脫後的寫法 |
| C3 | 同一個腳本：無法關閉回顯時，`getpass` 只警告，照樣顯示輸入 | 不成立（標準函式庫的行為） | 仍改成直接停止 |
| C4 | `google.py`：`tools=` 放 Python 函式時，SDK 會自動用模型給的參數執行，`chat()` 回傳前就執行完，cantus 看不到。`Agent` 不走這條路 | 成立但無害，low，入口是新的。執行確認：函式跑了兩次 | 已修（`bf43f64`、`b9fcd70`）：預設不執行，`chat()` 回傳要呼叫哪一個。呼叫端自己設定 `automatic_function_calling`，或把函式放在自己的 `config` 時，照舊執行 |
| C5 | 陌生人可以誘導 `Agent` 每輪都寫滿 16,000 個 token | 不成立（資源耗用，不在回報範圍） | 頁面註明輸入另計，並建議在供應商的帳號設定花費上限 |
| C6 | `bridge.py`：警告會印出呼叫端那一行原始碼，那一行可能寫死 key | 成立但無害：traceback 也會印同一行；經過 `Agent` 時印的是 cantus 自己的程式碼 | 不改 |
| C7 | `google.py`：這次呼叫給的 `http_options` 會整個取代 `config` 裡的，自訂的 `base_url` 因此失效 | 成立但無害，low：兩者都由開發者自己給 | docstring 與頁面寫明「整個欄位取代」 |

**看過、沒有發現問題**：key 送往的位址不變；不可信的輸入沒有路徑進到這些參數；工具結果的角色改成 `user` 後仍在 `function_response` 裡；思考不混進文字；警告不含 prompt、回答或 key；測試 server 只綁 `127.0.0.1`，使用假 key，並清除 key 與 proxy 的環境變數。

**沒有涵蓋**：兩個 SDK 最低版（0.3.0、0.40.0）的原始碼沒有完整讀過；相依套件的弱點由 CI 的稽核負責；沒有用真的 key 呼叫過任何供應商。
