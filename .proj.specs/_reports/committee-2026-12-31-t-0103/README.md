# 委員會：T-0103 的測試計畫（2026-12-31）

五個模型各自審查，彼此看不到答案。審的是[草稿 1](plan-draft-1.md)，題目在 [prompt.md](prompt.md)。

| 題目 | astra | sol | neon | sonnet | opus | 結果 |
|---|---|---|---|---|---|---|
| 1 拆成 `build` 與 `publish` | 通過 | 修改後通過 | 修改後通過 | 修改後通過 | 修改後通過 | **修改後通過，5:0 贊成拆開** |
| 2 上傳步驟 | image | image | commit | image | image | **image，4:1** |
| 3 合入前在 TestPyPI 試跑 | 需要 | 需要 | 有用 | 需要 | 需要 | **需要，4:1** |
| 2 無法試跑時 | twine | twine | commit | commit | image | **未決**：真的無法試跑時再問一次 |
| 4 測試列 | 修改後通過 | 修改後通過 | 修改後通過 | 修改後通過 | 修改後通過 | **修改後通過，5:0** |

## 要改的地方

1. 雜湊清單經由 `env:` 傳進 `publish`，用加引號的變數讀取；`run:` 裡不可直接展開 `${{ needs.… }}`，並有一個 mutation（sol、neon）。
2. 第 1 列改成允許清單：`publish` 只能依序有下載、比對、兩個互斥的上傳，唯一的 `run` 是比對那一段。多一個任意步驟，或改回用 commit 固定的 PyPA action，都要失敗（sonnet、opus、sol、astra）。
3. 比對雜湊的步驟不可刪除、移到上傳之後，或設成 `continue-on-error`（astra）。
4. 現有的 `test_neither_release_job_names_another_commit` 改查 `version` 與 `build` 的 checkout，mutation 是在 `build` 的 checkout 加上 `ref`（opus）。
5. 實作前先讀該版的 `twine-upload.sh`，確認要不要多寫 `password: ""`（opus，憑記憶提出，未查證）。
6. 第 5 列併入第 2 列，沿用 T-0093 的測試（sol）。
7. `DOCS_RELEASE_SIGNOFF.md` 寫明：更新 image digest 時，記下對應的 commit 與查法，並在打 tag 前重跑 TestPyPI；上傳成功，而且看得到 attestations，才算通過。也寫明發佈當天失敗時怎麼做：先查 PyPI 收到哪些檔案；要改 workflow 就得用新的版號，因為舊的 tag 仍會執行舊的 workflow（sonnet、astra、sol）。

## 少數意見與留下的疑慮

- 拆開只保護 token：壞掉的建置工具仍能改套件內容，雜湊也會跟著「正確」。這部分只靠鎖定版本與雜湊來降低（五位都提到）。
- sonnet 認為比對雜湊的步驟沒有作用，應該刪掉，讓 `publish` 完全沒有 `run`；其他四位保留。
- neon 認為用 commit 固定就夠，剩下的風險是 PyPA 的 image tag 被移動。
- 用 digest 直接呼叫 image，作者沒有說明過這種用法，以後更新時可能失效。
