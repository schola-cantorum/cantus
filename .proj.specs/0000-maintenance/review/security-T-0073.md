# Stage 7 安全審查（簡短）：T-0073

- 日期：2026-12-27；分支 `tickets/T-0073/colab-later-manual-off-site`
- Base＝merge-base＝`50ab0c9`；審查時變更尚未 commit
- 方法：`.claude/skills/security-review/SKILL.md`，一位獨立的 `harness-reviewer` 做候選審查（只讀檔，沒有執行）

## 範圍

`package.json` 移除兩個 `pre*` hook 與 `sync:interactive`；刪除 `scripts/sync_interactive.mjs` 與
`docs/site/public/interactive/`；`docs/site/.vitepress/config.ts` 的導覽與文字；`cantus-manual.html` 多一段固定文字；
新的唯讀測試；其餘是 Markdown。

## 結論

沒有可利用的 finding（HIGH 0、MEDIUM 0）。

| 候選 | 嚴重度 | 處置 |
|---|---|---|
| 說明請讀者留在 0.7.1，卻沒說這一版收不到之後的安全修正 | LOW（文件） | 已修：Colab 頁、兩份 README 與 `notebooks/README.md` 的註記都寫明。依據是 `SECURITY.md` 的「Supported versions」。直接修正，所以沒有另做 false positive 過濾 |
| notebook 從 Git tag 安裝，能改寫 tag 的人可以換掉內容 | 資訊 | 既有行為，需要 repo 寫入權限；不在這張票處理 |
| 舊的 Cloudflare Pages 部署網址可能仍有 `/interactive/` | 資訊 | 推論，沒有查。內容只是過時；搜尋常見 key 格式與開發者路徑，0 筆 |
| 審查用的 diff 沒有包含 `public/interactive/` 的刪除 | 資訊 | 擷取時刻意排除；刪除已在 commit 中，新測試也會檢查 |

## 沒有涵蓋

npm 相依套件掃描、Cloudflare 與 GitHub 的後台設定、在 Colab 上實際執行。`h11`、webhook 大小等 0.7.1 已知問題是既有的，只影響執行 `cantus serve` 的人。
