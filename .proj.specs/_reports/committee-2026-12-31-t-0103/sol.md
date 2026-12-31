1. **有條件核准拆分。** C4 的建置工具會執行第三方程式碼，拆分後它們拿不到發佈用的 OIDC token。代價是多一道產物交接，而且遭入侵的 `build` 仍能同時竄改套件和雜湊。雜湊清單須經環境變數傳入 `publish`，以加引號的變數讀取，避免把 `build` 的輸出直接插入 `run:` 變成 shell 程式碼。

2. **選 `image`。** 完整 commit 仍會拉取可被換掉的映像標籤。堵住這個能在發佈權限下執行任意程式碼的缺口，值得多跑一次 TestPyPI。最大代價是上游沒有記載這種用法，日後可能失效。故障時先停發，查 PyPI 是否已收到任何檔案。若修復須改 workflow，就從修正後的 commit 走新版號與原核准流程，舊 tag 仍會載入舊 workflow。

3. **`image` 合併前需要實跑。** 經維護者同意後，用同一 digest 驗證 OIDC、兩個套件檔與 attestations。成本是可能要先設定 TestPyPI 的 trusted publisher，且測試會占用一個公開版號。無法實跑就記錄原因，改用雜湊鎖定的 `twine`，接受發佈環境多一組依賴，且此路徑缺少 attestations。

4. **有條件核准測試列。** 列 1 改用允許清單，核對下載、雜湊比對與上傳的 action 或命令。`twine` 備案只額外允許依雜湊鎖定清單安裝。只抓 `pip`、`curl` 等字樣會漏掉其他命令，但允許清單會增加調整流程時的維護成本。列 5 多列了，併入列 2 的回歸證據，沿用 T-0093 的版本與 tag 測試。

```json
{
  "1": {
    "verdict": "approve with changes",
    "changes": ["雜湊清單經環境變數傳入並以加引號的變數讀取，避免直接插入 run 腳本"]
  },
  "2": {"choice": "image", "without_testpypi": "twine"},
  "3": "needed",
  "4": {
    "verdict": "approve with changes",
    "changes": ["列 1 改用允許清單核對 action 與命令，twine 備案只額外允許雜湊鎖定安裝", "將列 5 併入列 2 的回歸證據，沿用既有測試"]
  }
}
```