# 委員會：T-0102 的測試計畫（2026-12-31）

五個模型先各自審查，第 2 題沒有過半，看過彼此的理由後再投一次。審的是 `ca21da5`。題目在 [prompt.md](prompt.md) 與 [round-2-prompt.md](round-2-prompt.md)，第二輪的回答在 [round-2-answers.md](round-2-answers.md)。

| 題目 | astra | sol | neon | sonnet | opus | 結果 |
|---|---|---|---|---|---|---|
| 1 W-4，檢查紀錄的小程式 | 修改後通過 | 修改後通過 | 通過 | 修改後通過 | 修改後通過 | **修改後通過，4:1** |
| 2 W-2，第一輪 | A | C | A | C | B | 沒有過半 |
| 2 W-2，第二輪 | A | A | B | C | C | 沒有過半 |
| 2 W-2，決選（B 票數最少，退出；neon 在 A、C 之間選） | A | A | A | C | C | **A，3:2** |
| 3 開放 loopback | 不要，只開指定的 port | 不要，只開指定的 port | 要 | 要 | 要 | **開放，並寫明風險，3:2** |
| 4 其餘 | 可以 | 可以 | 可以 | 可以 | 改（只在 B 勝出時） | **可以，5:0** |

A 是計畫的做法：新角色沒有 Bash，只能透過自己的小 server 在 macOS sandbox 裡執行。B 是只寫規則。C 是規則加包裝程式。

## 要改的地方

W-4：
1. `cantus/`、`tests/`、`scripts/` 任一有變更，或這張票已經有 `test-plan.md`，就檢查紀錄；計畫有 G 列時，只改文字的票也要有 mutation 紀錄（sonnet、astra、sol）。
2. 計畫裡找不到看得懂的 R、G、P 列時回傳 1（sonnet）。
3. 只有標題或 commit、沒有內容的紀錄算缺少：coverage 至少一列，mutation 至少一筆結果，合約清單至少一項或寫明 `none`（astra、sol）。
4. 紀錄之後又改了 `.proj.*` 以外的檔案時，可以不重跑，改加一行 `holds at <sha>: <理由>`；程式對這個 sha 做同樣的檢查，沒有理由就回傳 1（opus）。

W-2，規則要寫明（五位在第二輪列出的條件）：
5. 環境由主 session 事先裝好，因為 sandbox 裡沒有網路；clone 先移除 `origin`。
6. server 或 sandbox 不能用時就停止執行，不改用 Bash。
7. 不拿來執行陌生人的程式碼，例如外來的 PR 或不明的套件。
8. 擋不住的事：讀得到使用者能讀的檔案，也連得到這台電腦上其他正在執行的程式。
9. 第 9 列在 CI 會略過：server 有變更時，以及發佈前，要在 macOS 上實際跑過並留紀錄。
10. 寫明什麼時候放棄這個做法，例如 macOS 拿掉 `sandbox-exec`。

## 少數意見與留下的疑慮

- sonnet 與 opus 認為 A 對單一維護者太重，C 就夠；neon 在第二輪也認為 B 較划算，決選時才選 A。這個結果很接近，如果一兩個 epic 之後這個角色很少用到，應該重新檢討。
- astra 與 sol 要 loopback 只開測試指定的 port。
- `sandbox-exec` 已被 Apple 標為不建議使用（neon）。

## 後來的改變：放棄 sandbox（同一天，stage 7 之後）

安全審查找到四個中等的漏洞，其中 F4（sandbox 裡聽 `0.0.0.0` 的 server，用這台電腦的區網位址連得到）沒有一行 profile 能關掉。這符合事先寫好的放棄條件，所以再表決一次：題目在 [round-3-prompt.md](round-3-prompt.md)，回答在 [round-3-answers.md](round-3-answers.md)。

| | astra | sol | neon | sonnet | opus | 結果 |
|---|---|---|---|---|---|---|
| A 保留，F4 寫進規則；B 保留但完全沒有網路；C 放棄，只寫規則 | C | C | A | A | C | **C，3:2** |

上面 W-2 的第 5 到 10 點因此失效。規則要寫明：

1. 這是約定，不是技術隔離；絕不拿來執行陌生人的程式碼，例如外來的 PR 或不明的套件（五位）。
2. 只在自己那份移除了 `origin` 的 clone 內寫入（opus、astra）。
3. 只用 PID 停止自己啟動的程式，不用名稱；測試用的 server 只聽 `127.0.0.1`，結束前全部停掉（neon、opus、sonnet）。
4. 遇到超出授權的操作就停下並回報（sol）。
5. 主 session 不在那份 clone 裡執行 git；採用結果之前，親自檢查 clone 以外有沒有被更動（opus；astra、sol、sonnet 也要求檢查）。

少數意見（neon、sonnet）：C 不會讓 F4 消失，F1 到 F3 也不再有技術上的限制；做這次安全審查的審查者只靠書面規則，就違反過一次限制。這個風險由使用者知情接受。
