## Q1　哪些工作排在 epic 0003 之前

**查證：** 讀了九張票（`.proj.tickets/0000-maintenance/`、`0002-serve-hardening/`、`0005-tui-availability/`）。

| 票 | 結論 | 理由 |
|---|---|---|
| T-0032 | before | 只是分類；項目多是 0001 留下的頁面、測試、docstring，0003 改動後更難比對 |
| T-0033 | before | 純文件的事實錯誤 |
| T-0034 | before | 升 3.12、動相依之前先有下限檢查 |
| T-0043 | before | 已在 review，只差一次新 session 的 stage 8 |
| T-0065 | before | 不需憑證就能讓 server 佔用數百 MB，開 tunnel 就暴露；做一個小上限就好。它需要 spec，或你明說免 spec |
| T-0076 | later | 要自己打錯 proxy 設定才會發生，外人觸發不了 |
| T-0077 | later | `auth_mode` 打錯、`--url` 帶登入兩點併入 token epic；私有名稱那部分等 T-0072 的每週測試發現再修 |
| T-0078 | later | 多數等 OQ-011 |
| T-0079 | before | 回答成本低，之後每張票都受影響 |

Q2 的當機修正另開一張，也排在前面。

**分支與順序：** hard rule 1 規定一票一 branch，所以只能共用 session。T-0032 → T-0033 可同一個 session；T-0079 與 T-0043 可同一個。T-0034 要等 T-0072 合入（都改 `test.yml`）。T-0065 與 T-0076 若都做，同一 session 依序做。

**信心：** 0.7（T-0065 為 0.55）。**改變想法的條件：** 0003 的範圍不碰這些頁面與測試，T-0032 可延後；沒有學生或使用者開 tunnel 掛 webhook，T-0065 改 later。

## Q2　離開時當機

**查證：** `CI-CRASH-LOG.txt`、`tests/tui/test_leaving.py`、`cantus/tui/_tls.py`、`cross-platform-install.yml:78-90`。

**a) 最可能原因：** 行程結束時 libcrypto 以 C `atexit` 執行 `OPENSSL_cleanup`，daemon thread 還在 handshake，踩到已釋放的資料而 SIGSEGV（清理機制是我的記憶，未在 repo 驗證）。
- **支持：** `end` 寫出 `thread: '1'`。`left` 最早註冊（`test_leaving.py:44-49`），在 Python atexit 裡最後執行，所以當機發生在那之後。終端機已還原（`settings`、`screen` 都是 True）。faulthandler 檔案空白，符合它在直譯器收尾時已被停用（推論）。
- **2.7 s：** 正常為 0.33 s。我推測是寫 core dump 的時間，尚未驗證。它也可能表示卡在別處，是目前最弱的一環。
- **反面：** 只有一次；1/95 與 3.10 的 0/96 在統計上分不出來。其他可能是 CPython 3.13 收尾時的 daemon thread 問題。

**便宜的證法：** 在 `import ssl` 之前用 ctypes 呼叫 `__cxa_atexit(sleep, 3, NULL)`。它比 OpenSSL 早註冊，所以晚於清理才執行，等於把競爭窗口拉長到 3 秒。假設正確就應該幾乎每次重現。同時用 `gdb -batch ... -ex 'thread apply all bt'` 取堆疊。

**b) 選 B。** 在 `_tls.py` 用 `atexit` 對仍存活的 TLS thread 做有上限的 join（合計約 5 s）。
- `_tls.py` 走 anyio 的 memory BIO，thread 裡只做 CPU 運算、不等網路，所以會自己結束；成本是約 1 s 的金鑰交換（`test_leaving.py` 的 docstring）。
- 函式庫使用者（`IntrospectionClient`）同樣受益；exit status、其他 atexit handler、Windows 都不受影響。
- A 的 `os._exit` 只能放在 CLI，救不到函式庫使用者，還會跳過別人的清理。C 太大。
- 要驗證的風險：Python 的 `join` 回傳時，原生 thread 可能還沒完全結束。用上面的重現方式確認。
- 超過上限就照舊，寫進文件。

**c) yes**，比照 T-0069（票第 13、52 行），需要你明說。

**信心：** 原因 0.7、B 0.75。**改變想法的條件：** backtrace 指向 CPython 而不是 libcrypto；或 join 後仍能重現，那就改 CLI 用 A。

## Q3　token epic

**查證：** OQ-027、0005 的 chain-analysis（J1–J4、J8）、`client.py`、`docs/site/tui.md:156-164`。

- **a) C。** `http://` 且目標不是 loopback 時，不送 token，除非加旗標。它一次擋掉 J3、明文竊聽，以及 J1 剩下的部分。A 要自訂 network backend，而且只固定位址，擋不住明文。代價是區網 `http` 使用者要加旗標，屬於公開介面變更，要寫 CHANGELOG 與 migration。信心 0.7。
- **b) B（只寫文件）。** 攻擊者要是同一台電腦上的另一個程式；`tui.md:161` 與 CHANGELOG 已說明。A 會讓「重開 server」這種日常動作多一步，而且兩次輪詢之間換手仍擋不住。信心 0.55；若有多人共用電腦的使用情境就改 A。
- **c) A。** 在 client 取回資料、截斷之前遮蔽已知 token，一處處理 `data` 與 `error`。惡意 server 本來就有 token，這只防畫面與截圖外流，也讓文件的說法成立。信心 0.75。
- **d)** 只收 T-0077 的兩點：`auth_mode="Bearer"` 靜默不送、`--url` 的登入取代 token。T-0076 是 server 端的 log，不收。
- **e) 一個 epic、一份小 spec，約 4 張票：**
  1. K2＋K3
  2. J3 的拒絕與旗標
  3. K7 遮蔽
  4. T-0077 兩點加文件、CHANGELOG、migration

  信心 0.7。

## Q4　channel 頁面

**查證：** `line.md:100-137`、`telegram.md:131`、`discord.md:121-165`、`line.py:94-102`、OQ-011。

**結論：A。** 頁面現在寫的做法一定收不到訊息（queue 在 server 行程的記憶體內），學生照做只會以為自己寫錯。worker 仍由學生寫，不違反「gateway 不跑 agent」。注意兩點：
- 依 ADR-0003，新範例要在 CI 執行，這算在票的成本內。
- 範例改用 `serve()` 加 uvicorn 後，要保留預設的 `127.0.0.1`，並確認 CLI 原有的啟動檢查沒有遺漏（這點我沒查）。

0.7.2 加假 LINE 的實測結果來自題目，我沒重跑；Telegram 能用是推論。

**信心：** 0.75。**改變想法的條件：** 這個寫法依賴非公開介面，或 0004 會很快改掉它，那就改 B。

## Q5　T-0079 九題

**查證：** 票文、`workflow.md` 的 stage 5、stage 6/7 後修正、輕量路徑。

| # | 答 | 一行文字 |
|---|---|---|
| 1 | yes | 代核准不含 workflow、相依、guard script、接受安全 finding，這些仍問使用者 |
| 2 | yes | 維持現狀 |
| 3 | yes | 兩份 ADR 各加一行帶日期的註記 |
| 4 | change | 只有改到權限、hooks、settings、`.mcp.json` 或工具授權時跑 stage 7，純文字規則不跑 |
| 5 | yes | 第二次修正改到 workflow 或相依也要再 review |
| 6 | change | hard rule 6 寫明核准要指名 head commit，head 變了就重問；能讀原始回答時就去讀 |
| 7 | yes | 清單加 OQ-027，並寫明只有使用者能簽 |
| 8 | no | 先不擴大；誤報與例外清單的維護成本高，出過事再做 |
| 9 | yes | 加一個版本字串一致性的測試 |

**信心：** 0.65。**改變想法的條件：** repo 曾出現暫存路徑或憑證外洩（第 8 題改 yes）。

## Q6　議程缺的事

1. **先決定修正怎麼發出去。** 題目說 0.8.0 是下一個大版本；就我所知它要等 Colab 可用才發（未在此 clone 驗證）。建議在 0003 的程式合入 main 之前發一版 0.7.3，否則當機、token 與 webhook 的修正會一起卡住。
2. **pillow 13.1.0 預定 2027-01-02 上游發佈**，T-0072 的票寫明屆時 supply-chain audit 會刻意失敗。離今天只有幾天，T-0072 要一併處理。
3. **一次清掉會被 0003 觸發的條件：** OQ-027 與 T-0065 的期限都是「下一個進 stage 1 或 4 的 epic」。Q1、Q3 定案後，寫回這些紀錄。

```json
{"Q1":{"T-0032":"before","T-0033":"before","T-0034":"before","T-0043":"before","T-0065":"before","T-0076":"later","T-0077":"later","T-0078":"later","T-0079":"before"},"Q2a":"OpenSSL exit cleanup (C atexit) races the daemon TLS thread; prove by delaying exit after cleanup and taking a gdb backtrace","Q2b":"B","Q2c":"yes","Q3a":"C","Q3b":"B","Q3c":"A","Q3d":"only the auth_mode validation and the --url login notice of T-0077; nothing of T-0076","Q3e":"one epic with a small spec, about 4 tickets","Q4":"A","Q5":{"1":"yes","2":"yes","3":"yes","4":"change","5":"yes","6":"change","7":"yes","8":"no","9":"yes"},"Q6":["Release the fixes as 0.7.3 before 0003 code lands on main","Handle the pillow 13.1.0 audit failure expected from 2027-01-02 in T-0072"]}
```
