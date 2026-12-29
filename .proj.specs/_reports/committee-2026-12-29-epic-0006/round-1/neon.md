**Q1**
- **查核**：`cantus/cli.py:152-162` 已有 `--allow-unauthenticated-remote`（30 字元）先例；`PLANS/epic-0006-requirement.md:37-38,72` 明定本機 `http://` 不需此 flag，(a) 未表達這點；Python 端（`cantus/tui/__init__.py:40-45`、`cantus/tui/app.py:185-192`、`cantus/tui/client.py:301-307`）採對應底線命名。
- **結論**：選 **(c)**，`--allow-token-over-remote-http` / `allow_token_over_remote_http`。與既有 flag 等長並沿用 `remote`，避免學生誤以為本機 `http://127.0.0.1` 也需加上而習慣性關閉防護（推論）。
- **信心度**：中高。
- **改主意條件**：若實測顯示高中生不理解 `remote`，或老師與學生輸入負擔過重而更適合 (a)。

**Q2**
- **查核**：`cantus/tui/client.py:235,361-363` 中 `bearer` 用 `Authorization` header，`api-key` 用 `X-API-Key` header。`PLANS/epic-0006-requirement.md:28,73` 與 `PLANS/epic-0006-probe-baseline.txt:23,32-33` 實測顯示 URL login 僅靜默覆蓋 bearer 的 `Authorization`，與 `api-key` 則可並存送出。
- **結論**：選 **(b)**，僅在 bearer token 並存時拒絕。最小幅度解決 E6 的靜默覆蓋問題，不在 0.7.3 patch 版破壞「反向代理 Basic Auth + cantus `api-key`」這個原本可行的用法（推論）。
- **信心度**：高。
- **改主意條件**：若專案決定連 `none` 模式都全面禁止 `--url` 帶帳密，或證實學生在 `api-key` 模式下極常誤放 URL login 造成外洩。

**Q3**
- **查核**：`PLANS/epic-0006-requirement.md:36,74` 指出 `cantus serve` 以 `is_loopback_host`（僅 loopback）判定本機，且 D3/D4 要求連線前不做查詢；`cantus/cli.py:334-354` 亦明示 `cantus serve` 拒絕 `0.0.0.0` 的 `Host` header 並引導改開 `127.0.0.1`。
- **結論**：選 **(a)**，視為其他電腦並拒絕、提示改用 `127.0.0.1`。與 `cantus serve` 規則一致，且換網段或 DHCP 換 IP 後原區網 IP 可能屬於他人（推論）；選項 (b) 須枚舉介面或查主機名，增加跨平台複雜度且無實益（推論）。
- **信心度**：高。
- **改主意條件**：若大量課程環境必須讓學生以區網 IP 或主機名在本機透過 `http://` 連同機 server，且無法改用 `127.0.0.1`。

**Q4**
- **查核**：`PLANS/epic-0006-requirement.md:35,59,75` 與 `PLANS/epic-0006-probe-baseline.txt:21`、`PLANS/epic-0006-probe-prototype.txt:21`（`k3-server-restarts`）實測顯示：採 (a) 時 server 重啟瞬間，常駐 `[::1]` 的程式無須搶 port 就會在下次輪詢（`cantus/tui/app.py:251` 預設 2 秒）收到 token；採 (b) 則不送出且重啟後自動恢復。`cantus/cli.py:106` 預設繫結 `127.0.0.1`。
- **結論**：選 **(b)**。只需一個布林狀態即可堵住學生常見的「重啟 server」外洩視窗，也能避免 Windows 重啟期間每次輪詢多付約 2 秒拒絕連線延遲（依 `PLANS/epic-0006-requirement.md:86` 推論）。
- **信心度**：高。
- **改主意條件**：若有真實教學情境需要在不重啟 TUI 下，把同 port 的 server 從 `127.0.0.1` 改到純 `[::1]`。

**Q5**
- **查核**：`PLANS/epic-0006-requirement.md:40,76`、`PLANS/earlier-resolutions.md:44` 與 `PLANS/epic-0006-probe-prototype.txt:42-46` 顯示，當機報告須涵蓋特殊字元、短於 8 字元 token 與 exception group；`cantus/tui/client.py:193-205,308-310` 與 `cantus/tui/app.py:133-138` 早已因 Textual 印出區域變數而額外防範。
- **結論**：選 **(b)**，不印區域變數並遮蔽訊息。從結構上消除所有 frame 變數外洩（含短 token、特殊字元與 `--url` 密碼，推論），比在多種 `repr`/Rich 轉義格式中逐一比對可靠；學生仍保有標準 traceback 的檔案、行號與訊息。
- **信心度**：高。
- **改主意條件**：若未來 Textual 提供公開且可靠的區域變數脫敏 hook，或實證顯示少了變數值會嚴重阻礙學生除錯 `CantusTUI` 子類別。

**Q6**
- **查核**：比對 `PLANS/epic-0006-requirement.md:40-42,56-63,76`、`cantus/tui/client.py:429-431`、`cantus/tui/app.py:354-358`。
- **結論**：兩項問題凍結前須補齊：
  1. **Textual 私有方法缺防線**：Q5 覆寫 Textual 8 私有方法（`requirement.md:76`），但 D9 與風險表未要求版本上限或 fail-closed 檢查（對照 `client.py:429-431`）。D6 讓 client 持有 token 後，Textual 升級改動該方法會靜默破防（推論）。
  2. **D7/D8 短 token 矛盾與 `self.log` 遺漏**：D7 無條件禁 token 進當機報告，D8 卻將 `reports` 限 `>=8` 字元（`requirement.md:40-41`），短 token 進例外訊息時兩者衝突；且 `app.py:357` 的 `self.log.error` 未遮蔽 `exc!r`。
- **信心度**：中高。
- **改主意條件**：若 spec 補上 Textual 私有方法檢查/風險登錄，並明定短 token 於當機訊息與 `self.log` 的規則。

```json
{"Q1":{"flag":"--allow-token-over-remote-http","argument":"allow_token_over_remote_http"},"Q2":"b","Q3":"a","Q4":"b","Q5":"b","Q6":["D9/Q5 覆寫 Textual 8 私有方法卻未在規格或風險表訂定版本上限與 fail-closed 檢查，升級可能靜默破壞 D7","D7（當機報告絕不含 token）與 D8（含 reports 僅遮蔽 >=8 字元）對短 token 進例外訊息矛盾，且遺漏 app.py:357 的 self.log.error"]}
```
