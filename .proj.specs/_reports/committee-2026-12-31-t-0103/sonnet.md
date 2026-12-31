**1. 拆成 `build` 與 `publish`：同意，但要修改**
- 最強理由：build、twine、setuptools 出問題時碰不到 token。
- 最強反對：壞掉的建置工具仍能改套件內容，再由乾淨的 `publish` 上傳；拆 job 只保護 token。
- 修改一：刪掉「比對雜湊」那一步，`publish` 只留下載與上傳，完全沒有 `run`。雜湊和檔案都來自 `build`，擋不到壞掉的 `build`；傳輸完整性交給 artifact 本身的 digest 檢查，雜湊紀錄由 `print-hash` 留下。
- 修改二：在 `docs/DOCS_RELEASE_SIGNOFF.md` 寫明，換 image digest 時要記下它對應的 commit 與查法，並在打 tag 前重跑 TestPyPI。通過條件是以 trusted publishing 上傳成功，而且看得到 attestations。

**2. 上傳步驟：`image`**
- 最強理由：三者中只有它不多帶套件，又符合驗收條件 1。`commit` 抓的 image tag 不必改本 repo 就能被換掉。
- 最強反對：作者沒有描述過這種用法，也還沒試過。
- 和 `commit` 的差距不大：只有 pypa 或其 registry 被接管、誤推或刪檔時才有分別；但一旦發生，後果是別人拿到發佈權。
- 出事那天：`image` 多半是拉不到或跑不起來，發佈失敗。此時 tag 已存在，而 workflow 取自該 tag，要修就得移動 tag 或換版號。`commit` 遇到 tag 被換，則可能照常成功，沒人發現。
- 沒有 TestPyPI 就選 `commit`，並照實改寫驗收條件 1，不要讓正式發佈當第一次試跑。

**3. 合併前跑 TestPyPI：`needed`**
- 最強理由：`with:` 的傳法、OIDC 變數和 attestations 目前只讀過程式，測試檔證明不了。
- 最強反對：需要使用者同意，可能還要設定 trusted publisher，而且那個版號在 TestPyPI 用掉就不能再傳。

**4. 測試列：同意，但要修改**
- 修改三：第 1 列改成允許清單。有 token 的 job 只能有指定的幾個 `uses`（完整 commit 或 digest），任何 `run` 都失敗。黑名單抓 `pip`、`curl` 會漏掉 `wget`、`python -c` 之類，錯的結果會通過。
- 多出的是第 4 列，隨比對步驟一起刪掉。
- 最強理由：測試更小也更嚴。
- 最強反對：少一道縱深防護，以後 `publish` 要加任何指令都得改測試。

我沒有連網，所以 image digest、action 內部行為和 runner 原始碼都是沿用計畫的說法，未自行查證。

```json
{"1":{"verdict":"approve with changes","changes":["Drop the hash comparison step (and the hash output): publish has only download and the two upload steps, no run step.","DOCS_RELEASE_SIGNOFF: when the image digest is raised, record its commit and how it was read, and rerun TestPyPI before tagging; pass means a trusted-publishing upload succeeds and attestations are shown."]},"2":{"choice":"image","without_testpypi":"commit"},"3":"needed","4":{"verdict":"approve with changes","changes":["Row 1 becomes an allowlist: a job with id-token: write has only the named uses, each a full commit or image digest, and any run step fails; delete row 4."]}}
```
