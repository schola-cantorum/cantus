**1．拆分：approve。** 把建置工具和專案程式碼移出能取得發佈權杖的 job，直接縮小 C4 的風險，值得多一個 job。最強反對理由是遭入侵的 `build` 仍能同時竄改套件和雜湊值，拆分只能保護權杖，不能保證套件可信。

**2．上傳：image。** 這次值得固定到 digest。即使 action 固定到完整 commit，映像檔的 tag 仍可移動，正好留下驗收條件 1 要排除的風險。對單人維護的專案，我願意負擔八個輸入值的維護成本，也能保留 attestations。最強反對理由是上游沒承諾支援這種呼叫方式，更新後可能失效。

失敗當天先查 PyPI 已收到哪些檔案。若尚未上傳且只是暫時故障，可從原 tag 重跑。若須改 workflow，原 tag 仍會執行舊版，應修正後重新走發佈流程。已有部分檔案上傳時，別假設能覆寫重來。

**3．TestPyPI：needed。** 直接呼叫映像檔是整個方案唯一未實跑、又會影響正式上傳的關鍵變更。合併前值得驗證 GitHub runner 傳入八個參數、OIDC、兩種套件和 attestations。反對理由是需要使用者同意、可能得設定 trusted publisher，且仍驗不到正式環境的核准。若無法試跑，我選 **twine**，接受額外相依套件與 attestations 的代價，保住固定內容的要求。

**4．測試列：approve with changes。** 沒有多餘的列。第 5 列沿用既有測試即可。最強反對理由是固定工作流程結構會增加維護成本，但目前有兩個錯誤仍可能過關：

- 第 1 列限定上傳使用指定映像檔的 digest，加入改回完整 commit 的 PyPA action 仍須失敗的變異。
- 第 4 列補測 workflow 刪掉雜湊檢查、移到上傳之後或設 `continue-on-error: true` 都須失敗。單跑 shell 無法證明檢查會擋下上傳。

```json
{"1":{"verdict":"approve","changes":[]},"2":{"choice":"image","without_testpypi":"twine"},"3":"needed","4":{"verdict":"approve with changes","changes":["第 1 列限定指定映像檔的 digest，拒絕改回完整 commit 的 PyPA action。","第 4 列補測雜湊檢查不得刪除、晚於上傳或容許失敗。"]}}
```