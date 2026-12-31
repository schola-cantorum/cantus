**1. 拆成 `build` 與 `publish`：approve with changes**
- 贊成：現在 `pip`、`build`、`twine`、backend 都和 token 在同一個 job，任何一個被接管就能以 cantus 的名義發佈。拆開後，它們碰不到 token。
- 反對：壞掉的 build 工具仍能改套件，連雜湊一起算成「正確」；拆開擋的是 token，不是套件內容。這部分靠鎖定雜湊來降低風險。
- 修改 A：現有的 `test_neither_release_job_names_another_commit` 檢查 `version` 與 `publish` 的 checkout，搬家後要改查 `version` 與 `build`，並加「`build` 的 checkout 多了 `ref`」的變異。否則可能檢查了 tag，卻打包另一個 commit。

**2. 上傳步驟：image**
- 差別的價值：中等，但正是這張票要解決的。`commit` 擋不住 registry 的 tag 被移動，準則 1 也不成立。兩者都信任同一批作者今天的程式，`image` 多擋的是「日後被接管」。
- 反對：作者沒有說明這種用法，升版要自己查 digest，也還沒試過。
- 壞掉那天：`image` 若拉不到或輸入不對，會停下，通常什麼都沒上傳，但 tag 已存在，要修好 workflow 再重建 tag 或換版號。`commit` 平常較不易壞，但 image 被換掉時會照常執行，沒有人知道。前者麻煩，後者危險。
- 修改 B：除了八個輸入，再寫 `password: ""`。憑記憶，上傳腳本開了 `set -u` 並讀取 `INPUT_PASSWORD`；原 action 會傳空值，直接用 image 則沒有這個變數，可能中止。我沒有查證，實作前請讀該版的 `twine-upload.sh`。多寫這一行無害。

**3. TestPyPI：needed**
- 贊成：輸入、token、attestation 都只從原始碼推論，不該讓正式發佈當第一次測試。
- 反對：要使用者同意，也可能要設定 publisher，且用掉一個測試版號。
- 就算沒有 publisher，也值得跑一次：若停在「publisher 不符」，仍能證明 image 拉得到、輸入有效、能取得 token，只差上傳與 attestation。
- 完全不能跑時，仍選 `image`，因為它失敗時會停下。紀錄要寫明「沒有試過」，簽核清單要寫好失敗後的做法。

**4. 測試列：approve with changes**
- 贊成：各列對得上準則，也有變異。
- 反對：第 1 列用禁止清單（`pip install`、`curl`），漏掉 `uvx`、`npx`、`wget` 就會放行。
- 修改 C：第 1 列改為允許清單：`publish` 只能依序有下載、比對、兩個互斥的上傳，共四步；唯一的 `run` 是第 4 列測的那段比對。加「多一個任意步驟」的變異。
- 沒有多餘的列；1b 可併入第 1 列，但不必為此修改。

```json
{"1":{"verdict":"approve with changes","changes":["A: test_neither_release_job_names_another_commit checks the checkout of `version` and `build` (no `ref`, no `repository`), with a mutation that adds `ref` to the checkout of `build`"]},"2":{"choice":"image","without_testpypi":"image"},"3":"needed","4":{"verdict":"approve with changes","changes":["B: row 1b: both upload steps also write `password: \"\"` beside the eight inputs, after reading twine-upload.sh of that version; mutation: `password` left out","C: row 1: `publish` has exactly four steps in order (download, compare, two mutually exclusive uploads) and its only `run` is the comparison of row 4, instead of a list of forbidden commands; mutation: any additional step"]}}
```
