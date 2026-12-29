# Security review：T-0034（CI 測最低版本，提高套件下限）

- 範圍：分支 `tickets/T-0034/lowest-declared-versions`，base `816ff15`，候選清單看 `f97fd58`。
- 方法：專案 `security-review` skill。一個 `harness-reviewer` 列候選，另一個獨立複核；兩者都沒有 shell。複核看的是 `8c0ad6c`：沒有 HIGH 或 MEDIUM，修正沒有帶來新的安全問題。
- 信任邊界：GitHub Actions（pull request、`main`、排程）、PyPI 上的舊套件、升級 `cantus-agent[serve]` 的使用者、`cantus serve` 的 remote gate。

## 結果

沒有 HIGH 或 MEDIUM。Job `lowest` 碰不到 secret，權限仍是 `contents: read`，沒有 cache 或 artefact，action 的版本寫法與其他 job 相同。

| id | 內容 | 嚴重度 | 處置 |
|---|---|---|---|
| S1 | 既有行為，只發生在很舊的相依版本，條件很窄 | low | 不是這張票造成的，這裡也不改。細節不公開，已私下交給協調 session |
| S2 | 最低環境裝到的 Starlette 0.38.6 有已公布的弱點（`pip-audit`，2026-12-29）；舊環境升級 cantus 時可能留著它 | low，既有 | 交給協調 session：是否比照 `h11` 宣告下限。`cantus/` 沒有用到表單、`UploadFile`、`StaticFiles` 或 `FileResponse`（只讀過，沒有執行）；使用者自己加的 route 不在此限 |
| S3 | 惡意的舊套件理論上可以寫入其他 workflow 使用的 cache | low | 不改：其他 job 已有同樣的情況，而且到不了 `release.yml` |
| S4 | 有套件要求 `websockets<14.1` 時，安裝工具可能改裝舊版 cantus | low | 已在 CHANGELOG 說明 |
| S5 | PyNaCl 1.5.0 內含舊的 libsodium | info，既有 | 不改：沒有找到會用到問題函式的路徑（只讀過，沒有執行） |
| S6 | `mutate.py` 會刪除指定資料夾裡的副本 | info | 已修：資料夾不是空的就停止 |
| S7 | Job 沒有時間上限 | info | 已修：40 分鐘 |

`/included` 的測試沒有放寬安全性：每個 FastAPI 版本只接受一種狀態碼和完整的回應內容，並確認 route 沒有執行。

## 沒有涵蓋

`runtime`、`memory`、`mcp`、`langchain`、`dspy`、`openhands`、`mlx` 的最低版本，以及最低與最新之間的版本。
