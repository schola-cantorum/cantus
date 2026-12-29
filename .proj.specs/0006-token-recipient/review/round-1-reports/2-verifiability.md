# Epic 0006 對抗性審查：axis 2（Verifiability），round 1

## 1. Inputs read

路徑都相對於 repository root。

| # | 檔案 | 狀態 |
|---|---|---|
| 1–3 | `spec.en.md`、`traceability.md`、`requirement.md` | read（全文） |
| 4 | `docs/adr/0019-no-token-over-http-by-default.md` | read |
| 5–7 | `reports/probe/README.md`、`probe.py`、`baseline.txt`、`prototype.txt` | read（全文） |
| 8–9 | `AGENTS.md`、`CONTEXT.md` | read（`AGENTS.md` 由 host 自動載入全文） |
| 10 | ADR-0018、ADR-0013、ADR-0002（`0002-base-exception-guard-scope.md`） | read |
| 11–12 | `docs/agents/review.md`、`docs/agents/workflow.md` | read（全文） |
| 13 | `.proj.specs/_reports/committee-2026-12-29-epic-0006/README.md` | read |
| 14 | `OPEN-QUESTIONS.md` 的 OQ-026 到 OQ-028 | read |
| 15–16 | `cantus/tui/` 的 `client.py`、`_tls.py`、`_text.py`、`__init__.py`、`app.py`、`widgets.py` | read |
| 17 | `cantus/cli.py` 的 `tui` 部分；`cantus/serve/_guard.py` 的 `is_loopback_host` | read |
| 18 | `tests/tui/test_no_secret.py`、`test_crash.py`、`leaks.py` | read |
| 19 | `docs/site/tui.md`；`pyproject.toml` 的 `tui` extra | read |

**額外讀的檔案**
- `docs/agents/runtime.md`、`reports/probe/run-linux.sh`、`reports/probe/prototype.diff`（只當可行性證據）
- `.github/workflows/cross-platform-install.yml`；`test.yml` 只搜尋 Python 版本
- textual 8.2.8：`app.py`、`worker.py` 的相關段落
- httpx 0.29.0：`_urlparse.py`；anyio 4.16.0：`_core/_sockets.py` 的 `connect_tcp`

**限制**
- 我只有讀檔工具，沒有執行任何程式。
- 我無法自行計算 prompt 的 SHA-256，也無法確認 HEAD，這兩項請 parent 核對。
- 下面說「會通過／會失敗」的地方都是讀碼推論。標明 baseline 結果的地方，出自 `baseline.txt`。

## 2. Completion status

**complete**

## 3. Findings

沒有要求 P0 的項目。規範文字裡沒有找到「appropriately／reasonably／as needed／where possible」這類用詞。共 13 個 P1、10 個 P2。

### P1

**F1. AC-15 的「every case ran」在 macOS 上照字面不可能成立**
- 位置：`spec.en.md:86-87`（AC-15）、TR-74；`probe.py:167`、`:216`、`:245-261`、`:344`
- 違反：通過條件要能直接判定。
- 證據：
  - AC-15 要求「every case of `probe.py` passes … on macOS」，而且「a run counts only when … every case ran」。
  - `k2-127.8.9.10-HTTP_PROXY` 在非 Linux 是 `None`。`k3-squatter-of-another-user` 在非 root 是 `None`。八個 `j3-*`／`j6-*` 案例只在有 `--remote` 時才存在。
  - 所以 macOS 是 39 案、Linux 是 49 案（`README.md:15-17`）。程式默默略過這些案例，輸出不列名。
- 影響：照字面，macOS 永遠是「not verified」。若放寬解讀，又沒有規定該有幾案，少跑幾案也看不出來。需要寫明每個平台的案例數或名單。
- 信心：high

**F2. 「lowest and newest supported Python」與「oldest and newest Textual」沒有固定值**
- 位置：`spec.en.md:86`（AC-15）、`:75`（AC-06）
- 違反：通過條件依賴 spec 沒有固定的值。
- 證據：
  - `requires-python = ">=3.10"` 沒有上限。classifiers 與 `test.yml:52` 到 3.12，`cross-platform-install.yml:71` 用 3.13，probe 用 3.13.14。
  - Textual 的 extra 是 `>=8,<9`，「最新」會隨日期改變。
  - AC-15 沒有寫 Linux 的 Python 版本，也沒有寫要搭配哪些 httpx／Textual 版本。README 的三次執行其實刻意換了這些版本（httpx 0.27.0／0.29.0、textual 8.0.0／8.2.8）。
- 影響：兩個人可以用不同環境都宣稱通過，最舊相依版本的那次執行也可以省掉。
- 信心：high

**F3. stage-8 harness 只涵蓋一部分的列，spec 沒有說明哪些列不在內**
- 位置：`spec.en.md:86-91`（AC-15 與「Not verified by this epic」）、TR-74；ADR-0018
- 違反：每個 AC 要說得出由哪個 surface 判定；沒有在真實 surface 跑過的要標成未驗證。
- 證據：對照 `probe.py`，下列各列沒有任何案例。

| 範圍 | 沒有案例的列 |
|---|---|
| localhost | TR-07、TR-08、TR-09、TR-12、TR-13、TR-16、TR-17、TR-18；TR-06 的後半（下一次先回試 `127.0.0.1`）；TR-10 的「另一個名字被拒」；TR-14 的 `[::1]` |
| proxy | TR-02 的「before the start」；TR-03 的 `fe80::/10` 與缺 `socksio`；TR-04 的壞設定 |
| 位址與 scheme | TR-20 的 IPv6、`localhost.`、`0.0.0.0`、`127.1`；TR-26 除 `ws` 以外的；TR-28 |
| 選項 | TR-60 的 `=yes` |

  這些都是 `cantus tui` 看得到的行為，但「Not verified」清單只列 Windows、真實 proxy、第二台電腦和系統 proxy。
- 影響：AC-02 到 AC-04 可以被報成「stage 8 已驗證」，實際上多數邊界只有 stage-5 證據。需要一張 row → case 對照，或明說其餘只有 stage 5。
- 信心：high

**F4. harness 量不到 AC 要求的「沒有連線」「沒有查詢」**
- 位置：`probe.py:59-72`、`:162`、`:194`、`:240-243`、`:248`；`spec.en.md:68`、AC-01、AC-02、AC-03；TR-01、TR-05、TR-20
- 違反：spec 自訂「judged at listeners that record every byte」。
- 證據：
  - `Server.one` 只在收到完整 header 後才寫入 `heads`。只建立 TCP 連線、送一半就斷、TLS 握手失敗，都不留紀錄。
  - `proxy_not_asked`、`other_not_asked`、`nothing_sent` 都只看 `heads`。
  - `j6-user-name-as-host-refused` 的 listener 不在那個 host 上，所以 `nothing_sent` 恆為真。`baseline.txt:26` 在 baseline 上也是 `nothing_sent=yes`。
  - 沒有任何案例觀察名稱查詢，也沒有案例計算 `getproxies` 是否被呼叫（TR-02「the system is not asked」）。
- 影響：會先連 `[::1]` 再放棄、會查詢名稱才拒絕、會讀系統 proxy 但不用的實作，都會通過 stage 8。
- 信心：high

**F5. `k7-crash-textual-changed` 不檢查 LEFT-OUT，可能什麼都沒驗到**
- 位置：`probe.py:316`、`:319`；AC-06、TR-38；`spec.en.md:60-61`（「a case of the harness takes the hook away」）
- 違反：AC-06「When Textual makes its report in another way, LEFT-OUT is printed in its place」。
- 證據：
  - 案例用 `vars(a.CantusTUI).get('_handle_exception') and delattr(...)`。若實作的 hook 叫別的名字，這行什麼也不做。
  - `the_right_crash` 對 `changed` 直接豁免，只要求報告非空而且沒有 token。
  - 印出一般遮蔽報告也會 PASS，完全不印 LEFT-OUT 也會 PASS。
  - TR-38 的第二種情況（方法還在，但 Textual 不呼叫）沒有案例。
- 影響：「fails closed」這個承諾沒有驗收出口。
- 信心：high

**F6. AC-06 的「prints no token」對短 token 無法判定，也和 AC-08／TR-47 互斥**
- 位置：`spec.en.md:75`（AC-06）、TR-37（「tokens of 1 and of 32 characters」）、TR-47、TR-51
- 違反：AC 要能判定，而且不可與另一條 AC 互斥。
- 證據：
  - 報告會印原始碼、檔名、型別。單一字元的 token 幾乎一定會出現在裡面，搜尋不到「沒有」。
  - TR-47 又要求原始碼、檔名與 TUI 自己的字「unchanged, also when the token is such a word」，此時 AC-06 必然失敗。
  - TR-51 允許 server 送來的短 token 出現在訊息中，AC-06 沒有這個例外。
  - D7 的原意是「no report has it **from the client**」，這個限定詞在 AC-06 與 TR-37 都不見了。
- 影響：照字面沒有實作能通過 1 字元那一列。對照組「finds the token」在 1 字元時也恆真，沒有鑑別力。需要改成例如「兩次只差 token 的執行，報告完全相同」。
- 信心：high

**F7. AC-06 的對照組「without the protection」沒有定義要關掉什麼，現有對照組會失效**
- 位置：`spec.en.md:76`；`tests/tui/test_no_secret.py:73-92`、`test_crash.py:137-144`
- 違反：vacuity rule 要可執行。
- 證據：
  - 本 epic 之後有兩層保護：client 換掉例外，以及報告不印變數。
  - 現有對照組只關掉 `_without_values`，靠報告裡的變數找到 token。`plain` 的例外本身不帶 secret。
  - 報告不再印變數後，同一個對照組就找不到 token。
- 影響：實作者要自行決定關哪一層。若兩層一起關，某一層單獨失效時測試看不出來。
- 信心：high

**F8. 「no variables」沒有判定方法，harness 也不檢查**
- 位置：AC-06、TR-37（「no variables at all」）、D9；`probe.py:319`
- 違反：stage-8 案例要對應 AC 的宣稱。
- 證據：
  - 所有 `k7-crash-*` 只找 token 的片段。
  - 一個仍印變數但把 token 遮掉的實作，會通過 32 字元、短 token、group 等全部案例。這正是 Q5 否決的做法。
  - spec 沒有說怎麼認定「沒有變數」，例如放一個不是 token 的哨兵值。
  - TR-37 的「no login of the URL or of a proxy」也沒有寫進 AC-06 的文字，harness 的 crash 案例也沒有帶 login。
- 影響：AC-06 的主要承諾之一沒有被 stage 8 檢查。
- 信心：high

**F9. AC-07 的 harness 不能證明每個 pane 都畫過，也沒有 vacuity rule**
- 位置：AC-07、TR-40；`probe.py:293-301`、`:142-144`
- 違反：對「沒有出現」的判定，必須先證明該處有畫出來。
- 證據：
  - 判定是整份輸出「沒有 token 片段」加上「某處有 `***`」。
  - 若 Inspector 停在 `(loading…)`，或某個分頁沒切換成功，仍會 PASS，因為 Dashboard 已經有 `***`。
  - baseline 的 FAIL 也只代表「至少一處畫出 token」，不代表七個 pane 都畫過。
  - AC-07 要求「`***` stands where it was」，沒有逐欄檢查。
- 影響：單一 pane 漏掉遮蔽或沒畫，stage 8 看不出來。
- 信心：high

**F10. AC-07「`***` stands where it was」與 TR-41「masked first, then cut」互斥**
- 位置：`spec.en.md:77`、TR-41；`cantus/tui/widgets.py:66-72`（`short_id` 先切 8 字元）
- 違反：同一輸入要有唯一的預期結果。
- 證據：
  - run id 是 6 個字元加 token 時，先遮再切 8 字元，畫面是 6 個字元加 `**`。
  - 值在第 500 字元附近接上 token 時，`***` 會被切掉一部分，甚至完全不見。
  - 這些結果符合 TR-41，但不符合 AC-07。
- 影響：TR-41 的邊界測試不知該斷言什麼。probe 沒有碰到這個邊界（`'y'*480` 與 `'x'*100` 都還放得下 `***`）。
- 信心：high

**F11. TR-28 與「另一台電腦」的定義、AC-03／AC-04 的文字矛盾，prototype 看來也不符合**
- 位置：TR-28、section 1「This machine」、`spec.en.md:72-73`（AC-03、AC-04）；`prototype.diff:352-355`
- 違反：判定要唯一。
- 證據：
  - TR-28 說有 token、任一 flag 時，沒有 host 的 `http://` 要顯示 `down (server unreachable)`，和 0.7.2 相同。
  - section 1 說「Every other host is another computer」，AC-03 因此要求 PLAIN。
  - AC-04 列出 PLAIN 不出現的四種情況（有 flag、沒有 token、`https`、本機），不含這一種，卻又引用 TR-28。
  - 讀碼：httpx 0.29.0 把它解析成 scheme `http`、host 為空字串，prototype 的 `_no_plain` 會拋出 PLAIN。probe 沒有這個案例，所以「every case passes」掩蓋了它。
- 影響：同一輸入有兩種合格結果，spec 說 prototype 示範了全部也不成立。
- 信心：矛盾 high；prototype 的行為 medium（未執行）

**F12. `127.0.0.1` 對 SYN 沒有回應時，TR-06 與 TR-09 給出不同判定**
- 位置：TR-06、TR-09；D2；AC-02
- 違反：邊界要封閉。
- 證據：
  - TR-06 的條件是「has not accepted … and does not now」，預期 `[::1]` 收到請求。這個條件不只包含「拒絕」，也包含「沒有回應」（防火牆丟棄、backlog 滿）。
  - TR-09 說 deadline 涵蓋兩次嘗試，連線中逾時就是 `ConnectTimeout`。依序嘗試時，第一次會用完整個 deadline，`[::1]` 永遠不會被問。
  - spec 沒有寫第一次嘗試是否另有上限。
- 影響：「各給一半時間」與「第一次可用完全部」兩種實作都能主張通過。
- 信心：medium-high

**F13. AC-16 沒有在 baseline 跑過，通過條件也不完整**
- 位置：`spec.en.md:88-89`、TR-75；`requirement.md:90`；`reports/probe/README.md:33`；`workflow.md` stage 2「Untried stage-8 surfaces」
- 違反：從未跑過的協定，要在 spec 凍結前於 baseline 乾跑一次，並有預期失敗的對照組。
- 證據：
  - README 明列 Windows 未跑。requirement 說它是 stage-5 證據，但 AC-16 本身沒有說，只說「in the CI job that runs the real program there」。該 job 目前只跑 `test_leaving.py`。
  - AC-16 的 vacuity 只管 listener 有沒有啟動，不要求同一測試在 `2580608` 上失敗。
  - 4 s 門檻只說「goes back to the user」，沒有說 4 到 5 s 時 AC 算通過還是不通過，也沒有說量幾次、在哪個 Python 量。
  - 依 `requirement.md` 自己「一次拒絕約 2 s（未量測）」的估計，TR-07 兩次都被拒約 4 s，接近 5 s deadline。結果可能是 `ConnectTimeout`，而不是 TR-07 要的 `ConnectError`。被記錄的卻只有 TR-06 的時間。
- 影響：Windows 的結果可能不穩定，而且沒有判定規則。
- 信心：high（沒有 baseline）；medium（TR-07 的時間）

### P2

**F14. AC-08「Textual's log gets the type of an error only」照字面不成立**
- 位置：`spec.en.md:78`，對照 TR-52「what **the TUI** writes」；textual 8.2.8 `worker.py:378-381`
- 證據：worker 失敗時，Textual 自己會執行 `app.log.worker(self, "failed", repr(error))`，再寫一份 `Traceback()`。app 的請求都在 worker 裡跑。
- 影響：檢查整份 log 的測試會失敗，只檢查 TUI 自己寫入的會通過。AC 的文字要縮成 TR-52 的範圍，或明說 Textual 自己寫的不在內。
- 信心：high

**F15. 「percent-encoded」「as `repr` writes it」沒有定義是哪一種形式**
- 位置：AC-08、TR-46
- 證據：
  - `quote(t)` 會保留 `/`，`quote(t, safe="")` 不會。client 另外把 `.` 換成 `%2E`。十六進位也可以是小寫。
  - `repr` 對 `'` 的跳脫取決於整個外層字串，不只取決於 token。
  - 「8 characters in a row of it」指原 token 還是編碼後的字串，也沒有說。
- 影響：同一份輸出可以判成通過或不通過。應在 traceability 列出確切形式。
- 信心：high

**F16. AC-07 的範圍寫成「any pane 不得出現 8 個連續字元」，比列的承諾更寬**
- 位置：AC-07，對照 TR-40、TR-45；`widgets.py:670-677`
- 證據：
  - token 若等於 TUI 自己的字，例如 `completed`、`Sessions`、`unreachable`，pane 一定會畫出來。報告有這個例外（TR-47），pane 沒有。
  - server 在一欄送完整 token、另一欄送截短的 token 時，AC-07 判失敗，TR-45／AC-10 則說不承諾。
- 信心：high

**F17. 有四個案例在 baseline 上失敗的原因不對，沒有鑑別力**
- 位置：AC-15 的 vacuity；`baseline.txt:27-29`、`:51`；`probe.py:250-259`、`:329-336`
- 證據：
  - `j3-address-with-the-flag`、`j3-name-with-the-flag`、`j3-flag-keeps-the-proxy` 在 baseline 失敗，看來只是因為 argparse 不認得 flag（`up=NO status_0=NO`）。
  - `j3-flag-is-a-bool` 在 baseline 走的是「unknown argument」。
  - TR-21 要的是「as 0.7.2」，合適的對照是 baseline 不帶 flag 的執行。
- 影響：「baseline 如預期失敗」不能證明這四案測得出錯誤。
- 信心：high

**F18. AC-15 的 vacuity 比 README 的規則弱**
- 位置：`spec.en.md:86-87`，對照 `reports/probe/README.md:21-22`
- 證據：README 說 baseline 上「應該通過」的案例若失敗，那次執行不算數。AC-15 只要求 `baseline.txt` 的失敗案例要失敗。
- 影響：baseline 執行環境壞掉時，照 AC-15 仍可算數。
- 信心：high

**F19. harness 的證據不符合 ADR-0018 對 `cantus tui` 的要求，spec 沒有說明偏離**
- 位置：AC-15；ADR-0018 的表（`cantus tui` 列）；`probe.py:104-105`、`:349`
- 證據：
  - ADR 要求對真正的 `cantus serve` process 執行，並記錄按鍵與「the screen as captured text or a screenshot, not a description」。
  - harness 全部用自製的假 server，用 `-c` 呼叫 `main()` 而不是 `cantus` 指令，只輸出 yes／NO。
  - 「Not verified」清單沒有列出「未對真正的 `cantus serve` 跑過」。`run-linux.sh` 需要的 image 也沒有建置方式。
- 影響：第三者無法從紀錄重新判讀畫面，也不知道改過的 `Host`／`localhost` 行為與真 server 是否相容。
- 信心：medium-high

**F20. 沒有任何一列要求報告的正面內容**
- 位置：AC-06、AC-08、section 1 的「Report」定義，對照 D9（「prints the type, the places in the code and the message」）
- 證據：一個永遠只印 LEFT-OUT 的實作，符合 AC-06 的所有負面條件。只有 TR-38 的 `__rich__` 列間接要求「a report as for any other exception」。probe 對 `client` 案例也豁免 `the_right_crash`。
- 影響：報告退化成沒有用處時，AC 不會失敗。
- 信心：medium

**F21. 有幾列的預期沒有出現在它所屬 AC 的文字裡**
- 位置：
  - TR-35（proxy 設定每次請求重讀）→ AC-05，但 AC-05 只談 token。
  - AC-11、AC-12 只說「raises `ValueError`」，但 section 2.2 對 `run_tui` 是 `SystemExit(1)`，對 `CantusTUI` 是當機報告。
  - AC-13「that no other row names」包含 TR-63 的 `--url`，但 TR-18、TR-20、TR-25、TR-26、TR-28、TR-62 都另外提到它。
- 影響：只看 AC 驗收會漏判，或對 `run_tui` 誤判。
- 信心：high

**F22. 頁面與文件類 AC 沒有固定判定者與清單**
- 位置：AC-10、AC-14；TR-70、TR-71、TR-73
- 證據：
  - 「no sentence that is true for 0.7.2 only without saying so」「agree with 3.1」「brought up to date」「say what this epic changed」都需要解讀。除了 PLAIN／LOGIN／SCHEME 的比對測試，沒有寫明這些屬於 `workflow.md` 的 P 列、由 stage 6 reviewer 判定。
  - `requirement.md:65` 還列了 OQ-028 的 J9，TR-73 只列 J6、J7。
- 影響：驗收標準會隨 reviewer 改變。
- 信心：medium

**F23. 錯誤文字與測試位置有未固定的部分**
- 位置：TR-07、TR-15、TR-16 的 `ConnectError: …`；TR-37 的「break **today**」；`probe.py:239-243`、`:263`、`:325`
- 證據：
  - `…` 沒有說是任意文字還是要與 0.7.2 相同。TR-07 又寫「as 0.7.2」。
  - 「today」指的測試檔會被本 epic 的 ticket 修改（`spec.en.md:99-100`），應綁定 `2580608`。
  - harness 對拒絕訊息只找 `--url`、`https://` 或 flag 名稱。`t77-login-beside-bearer` 就算印出 SCHEME 或「--url is not an address…」也會 PASS。確切文字只剩 stage-5 判定。
- 信心：medium-high

### 查過且沒有問題的部分
- AC-15 的協定確實在 baseline 與 prototype 各跑過，三個環境的紀錄齊全，案例數與 README 相符（10／39、8／31、8／31）。
- AC-15、AC-16 都寫有 vacuity 段落，缺口見 F1、F13、F17、F18。
- section 2.2 的檢查順序與固定文字、section 2.1 的簽名、TR-20 與 TR-18 的枚舉、TR-44 的 7／8 字元邊界，都可以直接判定。
