1. **T-0093：approve with changes。** 獨立的 `version` job 能在要求核准、建置及取得發佈權限前攔下錯誤。最強反對理由是多一個 job，且檢查本身出錯時，正式 tag 已經存在。第 1 列須補兩項，否則即使版本檢查失敗，或建置了另一份程式碼，測試仍可能通過。

2. **T-0093：A2。** 手動與自動發佈共用同一條規則，避免未建立 tag 就占用無法替換的 PyPI 版本號。若 PyPI 當機且尚未上傳，恢復後可重新執行原 run，或指定原 tag 手動發佈，無須改版。最強反對理由是若錯在 workflow 本身，原 tag 無法直接套用修正。

3. **T-0034：approve with changes。** 實測已找出兩個影響 Ctrl-C 結束行為的相依套件下限，值得修正。最強反對理由是提高下限會使部分既有環境無法升級，合併前應如計畫告知使用者。另有一項缺口，`lowest-direct` 仍可能因其他套件的限制而選到較新版，例如宣告 `pydantic>=2.0`，實測卻裝到 2.7.0。只印出版本，CI 仍可能在沒測到目標下限時顯示成功。

4. **T-0034：A1。** 保留 FastAPI 相容範圍，以獨立測試判定預期狀態碼，並確認未授權時不執行路由。最強反對理由是不同版本的呼叫端會收到不同拒絕碼。差異僅限 `/included`，`/extra-param` 應維持原有的 400 與回應內容檢查。

```json
{"1":{"verdict":"approve with changes","changes":["第 1 列確認 publish 不得在 version 失敗時執行，加入 if: always() 的變異測試。","第 1 列確認 version 與 publish 均 checkout 同一事件的 commit，加入 publish 改取 main 的變異測試。"]},"2":"A2","3":{"verdict":"approve with changes","changes":["第 2 列在 lowest job 核對實際安裝的 FastAPI、Textual、websockets、uvicorn 版本等於各自宣告的下限，任一被解析為較新版即失敗。"]},"4":"A1"}
```