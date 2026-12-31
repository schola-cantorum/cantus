1. **測試計畫：`approve with changes`**
   - **最強理由**：第二版已完整吸收 challenger 意見（含三平台實測、HTTPS 等待 TLS 鎖時阻斷送出、逾時後取消、不依賴 `serve` extra 與既有代理測試改指 `server.invalid`），設計嚴謹。唯獨 Row 9 宣稱驗證「兩次嘗試共用同一個 deadline（TR-09）」，但現有邊界條件只讓單一連線一直等待，若實作誤將每次嘗試各自重計 `timeout`，測試仍會通過；補上一個分攤延遲案例即可封口。
   - **最強反對理由**：`client.py` 的 `scope` 原就建立在 `_get()` 外層，除非把重試移出 `_exchange()` 否則較難踩錯；為此多一輪修訂計畫略增成本，直接 `approve` 風險不高。

2. **Windows 2.0 秒拒絕連線延遲：`A`**
   - **最強理由**：在「`127.0.0.1` 仍可能回應時絕不連向 `[::1]`」與已核准的 AC-02 前提下，Windows loopback 拒絕需約 2.0 秒是作業系統層級下限，任何記住 `[::1]` 或並行試探都會破壞安全不變量或違反 AC-02，而用 Win32 API 探測又過於脆弱。實測最慢 2.05 秒低於 AC-16 的 4 秒上限，預設聽 `127.0.0.1` 零額外成本，僅聽 `[::1]` 亦可改寫 `http://[::1]:…`，寫進文件並告知使用者最務實。
   - **最強反對理由**：Windows 學生忘記先開 server 時，每次請求從 2.3 秒增至約 4 秒，連續兩次請求的 refresh 體感偏慢；且程式設 `timeout < 2` 秒時會因 reading 1 永久鎖死 `[::1]`，除錯不易。

3. **Windows 紅燈證據：`keep`**
   - **最強理由**：AC-16 與 `ticket-rules.md`（V2-9、V2-10）已明定須在 `2580608` 驗證 TR-01、TR-05、TR-08、TR-15 因預期原因失敗且 TR-06、TR-07 通過，屬已核准規格不應推翻；且 Windows 的 IPv6 優先解析、2 秒拒絕與 Winsock reset 行為異於 Unix，用一次性免 PR 分支跑完即刪，成本低又能防範空轉或逾時誤判。
   - **最強反對理由**：須額外推暫時分支觸發遠端 CI，拉長流程並在 Actions 留下已刪分支紀錄，而核心邏輯已在 Linux/macOS 紅綠與變異測試驗證。

```json
{"1":{"verdict":"approve with changes","changes":["Row 9 補一個共用 deadline 案例與變異測試：A 延遲 0.6×timeout 後拒絕、B 再延遲 0.6×timeout 才回應（兩段皆小於 timeout 但合計超過），斷言回傳 ConnectTimeout 且 B 未收到請求（變異：每次嘗試各自套用完整 timeout）。"]},"2":"A","3":"keep"}
```
