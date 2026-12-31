1. **拆分 `build` 與 `publish`：`approve with changes`**
- **最強支持**：把 `pip`、`build`、`twine`、建置後端與原始碼移出持有 `id-token: write` 的 `publish`，符合 PyPI 最小權限建議，消除 C4 主攻擊面，且僅增一個 job 與 artifact 傳遞。
- **最強反對**：跨 job 傳遞輸出形成新信任邊界；若 `publish` 在 `run:` 直接展開 `${{ needs.build.outputs.* }}`，被攻陷的 `build` 可藉 shell 注入取得 `id-token`，多行雜湊也易中斷執行。
- **變更**：`publish` 須經 `env:` 讀取 `build` 雜湊輸出，禁止於 `run:` 展開 `${{ }}`。

2. **上傳步驟：`commit`（無 TestPyPI 亦為 `commit`）**
- **最強支持**：以完整 commit SHA 釘版是 PyPA 官方支援做法，保留 `action.yml` 預設值與 attestations，適合單人維護專案。
- **最強反對**：底層仍以可移動的 GHCR tag 拉取映像，無法防範 PyPA 的 GHCR 遭駭或重推 tag，須將此列為已接受的殘餘風險。
- **差異價值與失效後果**：拆 job 後，`image` 比 `commit` 多防的僅是「GHCR tag 遭單獨竄改」的極低機率事件，對單人教學套件的邊際安全收益不值得換取未公開 `docker://` 介面的維護風險。`commit` 失效時，若舊 tag 被刪會明確中止、更新 SHA 即可；若 GHCR 遭駭則有套件被竄改風險。`image` 失效時，除未測先發恐在建好 git tag 後失敗，未來升版若上游新增參數（如缺省視為開啟），更可能靜默改動行為而非報錯。

3. **合併前跑 TestPyPI：`useful`**
- **最強支持**：workflow 改為三 job 並新增 artifact 與跨 job `sha256sum` 校驗，實跑 TestPyPI 可端到端驗證管線。
- **最強反對**：需維護者核准並確認 TestPyPI Trusted Publisher 設定，同版號亦不可重傳；採 `commit` 並於本地測過建置與雜湊校驗後，不應強行卡關。

4. **測試列：`approve with changes`**
- **最強支持**：涵蓋權限、雜湊釘版、隔離建置、實測比對腳本與 T-0093 回歸，結構完整。
- **最強反對**：第 1b 列（八個手寫 inputs）專為 `image` 而設，改採 `commit` 後屬多餘列；且第 1 列未擋下 `publish` 在 `run:` 內嵌 `${{ needs.` 的注入風險。
- **變更**：刪除第 1b 列；第 1 列新增變異，確保 `publish` 的 `run:` 直接展開 `${{ needs.` 時失敗。

```json
{"1":{"verdict":"approve with changes","changes":["publish 須經 env: 讀取 needs.build.outputs 的雜湊輸出，禁止在 run: 直接展開 ${{ }}"]},"2":{"choice":"commit","without_testpypi":"commit"},"3":"useful","4":{"verdict":"approve with changes","changes":["刪除第 1b 列（改採 commit 後無須手動列出八個 inputs）","第 1 列新增變異：publish 的 run: 直接展開 ${{ needs. 時測試須失敗"]}}
```
