### Q1. Epic 0003 前置作業篩選與排程

**查核依據**：已檢視 T-0032~T-0079 票卡全文、`docs/agents/workflow.md:277-282, 298-317`、`docs/adr/0017-rename-skill-to-tool.md:80-94`。本輪未貼出 `.proj.specs/0001-tool-rename-phase-one/review/retrospective.md`（故 T-0032 內含細項為推論）。

**結論**：
- **T-0032（before）**：輕量分類票，只產出處置紀錄與最多 3 張 maintenance 票（`T-0032:19-26`）。趁 0003 尚未大改核心前把 Epic 1 殘留帳清完，避免過期腐爛。
- **T-0033（before）**：純文件事實錯誤修正（含 zh-TW，排除 OQ-015 文法項，`T-0033:15-22`），學生現正閱讀 0.7.2 文件，成本低、效益直接。
- **T-0034（before）**：加入 `lowest-direct` CI job（`T-0034:18-24`），能在 token epic、T-0076/77 與 0003 期間提早抓出下限不相容（可在 Python 3.12/3.13 跑，不必在將淘汰的 3.10 折騰）。
- **T-0043（before）**：狀態已是 `review`，僅差新 Claude Code session 跑完 stage 8（`T-0043:5, 28-29, 40`），落地後立刻強化後續 review 品質。
- **T-0065（later）**：需完整 spec 與全流程，且涉及幾乎沒在課堂用的 LINE/Discord channel（`T-0065:7, 26-30`），延至 0004 之後的 OQ-011 epic（`docs/adr/0017:90`）。
- **T-0076（before）**：`cantus serve` 每次啟動皆建 `httpx.AsyncClient`（`cantus/serve/app.py:185`），proxy 寫錯或缺 `socksio` 會直接噴 traceback 甚至印出密碼（`T-0076:17-19`），屬 0.7.2 已知問題且課堂常用 `serve`。
- **T-0077（before）**：私有 API 韌性與 `client.py` 驗證缺口都在 TUI 模組（`T-0077:15-25`），趁 Q2 與 token epic 正處理 TUI 時一併收斂（其中 auth 兩小項併入 token epic，見 Q3d）。
- **T-0078（later）**：皆為低風險 channel 細節且多與 OQ-011 連動（`T-0078:7, 15-31`），延至 bots epic。
- **T-0079（before）**：流程規則將直接約束 token epic 與 0003（`T-0079:18-26`），應最先定案。

**分支、session 與相依順序**：依硬規則 1 與 `workflow.md:277`「一票一分支」，不可共用 ticket branch（除非 T-0077 的兩項 auth 細節併入 token epic 的票）。同一協調 session 可依序推進多張獨立輕量票（如 T-0032、T-0033；T-0043 則明定需新 Claude Code session）。相依順序：**T-0079、T-0043 最先**；**T-0034 須等 T-0072 合併**（避免 `.github/workflows/` 衝突並沿用新矩陣與 `h11>=0.16`，`T-0072:24-27`）；**T-0077 須與 Q2 及 token epic 協調**（共用 `_tls.py`/`client.py`）；T-0076 獨立於 TUI，可與 token epic 平行；T-0065、T-0078 等 OQ-011。

**信心度**：0.85。
**改變想法的條件**：若 T-0034 在現有下限套件上大量失敗需大改相依，改為 `later`（待 0003 升 Python 3.12 後一併校準）；若 T-0032 內含大量將被 0003 重寫的項目，則直接於 T-0032 標記 `drop`/`defer`。

---

### Q2. `cantus tui` 結束時 SIGSEGV（-11）當機

**查核依據**：已檢視 `CI-CRASH-LOG.txt:1-56`、`cantus/tui/_tls.py:3-4, 31, 68-69, 122-133`、`tests/tui/test_leaving.py:35-66, 123-144, 214-226`、`cantus/tui/client.py:100, 512-521`、`cantus/tui/__init__.py:63-88`、`cantus/cli.py:488-520`、`.proj.specs/0005-tui-availability/review/security-T-0069.md:10, 20`。本輪未貼出 `cantus/tui/app.py`（故 `on_unmount` 細節為推論）。

**結論**：
- **(a) 最可能成因與證據判讀**：最可能成因是 **C 層 `exit()` 執行 OpenSSL 的 `OPENSSL_cleanup()` 時，與仍在 `SSL_do_handshake()` 內運算的 `cantus-tui-tls` daemon thread 競態**（釋放全域 `OSSL_LIB_CTX`/provider/lock 導致 use-after-free 或 SIGSEGV，即 `security-T-0069.md:10` 的 C1）。
  - **支持證據**：(1) 終端機已完整還原（`settings: True, screen: True`，`CI-CRASH-LOG.txt:46`）且 `thread: '1'`，證明 Textual 結束後連 Python `atexit` 的 `left()`（`test_leaving.py:42-47`）都已跑完，此時 daemon thread 仍活著；(2) `fatal` 檔案為空（`CI-CRASH-LOG.txt:30, 40`），強烈指向當機發生在 `Py_FinalizeEx()` 卸除 `faulthandler`（`_PyFaulthandler_Fini()`）**之後**的 C 層結束階段（推論自 CPython 關機流程）。
  - **2.7 s 的異常時間（對比其餘 4 次 0.31–0.35 s，`CI-CRASH-LOG.txt:45-52`）**：這對「瞬間競態即當」構成疑問，但有兩個合理成因：(i) Linux 收到 SIGSEGV 後由 `apport`/`systemd-coredump` 透過 `core_pattern` 處理核心傾印，拖慢行程真正退出 1–2 秒（推論）；或 (ii) `OPENSSL_cleanup()` 與正在執行 10,000-bit DHE 的 thread 在鎖/provider 清理上互等或受 CI 2-vCPU 資源競爭拖延後才存取已釋放記憶體。至於 3.12 arm64 重現 0/57 並不矛盾：以 1/95（~1.05%）計，57 次零命中的機率高達 ~55%，且 CI 使用的是較新的 OpenSSL 3.5.5（`CI-CRASH-LOG.txt:45`）。
  - **低成本驗證法**：寫 20 行無 Textual/PTY 的獨立腳本（daemon thread 跑 10,000-bit DHE `SSLObject.do_handshake`，主執行緒立刻 `sys.exit(0)`），在相同 Linux Python 3.13 + OpenSSL 3.5.5 環境跑 300 次並以 `gdb -batch -ex run -ex "thread apply all bt"` 抓回溯與時間戳，同時以 `os._exit(0)` 作對照組；若回溯顯示主執行緒在 `OPENSSL_cleanup`、背景執行緒在 `libcrypto/libssl` 且對照組 0 當機，即可低成本定案。
- **(b) 修正方案：選 (A)**（終端還原並 flush stdout/stderr 後，若 `cantus-tui-tls` thread 仍活著則以 `os._exit(status)` 離開）。
  - 關鍵依據：`_ThreadedTLSStream` 只把**記憶體內** OpenSSL CPU 運算丟進 thread，不碰 socket（`_tls.py:127-133`、`security-T-0069.md:20`）。正常握手僅需數毫秒，在 Textual 還原終端（~0.3 s）前早就結束，因此正常使用幾乎永不觸發 `os._exit()`，所有 `atexit` handler 照常運作；唯獨遇極慢/惡意 DHE 才觸發，能即時保有正確 `status`（0/1）而不當機。(B) 有限等待會讓按 `q` 變鈍且超時仍會競態；(C) 子行程在 Windows 與 IPC 上過度設計；(D) 無法解決 `main` CI 持續紅燈。
  - **邊界約束**：`os._exit(status)` **絕不可放進 `IntrospectionClient` 或程式庫 API**，只限 CLI 入口路徑（留意 ADR-0002 `main()` 回傳 `int` 的契約，`cantus/tui/__init__.py:71`、`cli.py:508`：可在 console script 入口包裝層處理，或明確記錄 `cantus tui` 在活著的 TLS thread 下跳過其餘 `atexit`；Windows 上 `_exit()` 同樣略過 CRT `atexit` 且須用 `test_leaving.py` 實測 console 模式還原）。對 `IntrospectionClient` 程式庫使用者則於文件說明此退出邊界。
- **(c) 跳過 stage 2、3**：**`yes`**。屬局部行為修補、不更動公開 API/flag/seam，經維護者明確同意比照 T-0066/67/69 省略 spec 與對抗審查，但完整保留 stage 5 測試計畫、stage 6、stage 7 及 stage 8（含 Linux 3.13/OpenSSL 3.5.5 與 Windows console 實測）。

**信心度**：0.82（根因 0.80，方案與流程 0.85）。
**改變想法的條件**：若 gdb 證明當機發生在 `Py_FinalizeEx()` 內（例如 Python 3.13 某個 C 擴充套件 bug 而非 `OPENSSL_cleanup()`），或 Windows 上 `os._exit()` 導致 console/DLL 異常，需改採針對性修法或改僅於 POSIX 啟用 (A)。

---

### Q3. Token Epic（OQ-027）設計決策

**查核依據**：已檢視 `.proj.specs/OPEN-QUESTIONS.md:1294-1347`、`0002/review/chain-analysis.md:118-130`、`0005/review/chain-analysis.md:46-59`、`cantus/tui/client.py:53, 104, 208-236, 301-370, 460`、`docs/site/tui.md:156-164`、`cantus/serve/app.py:171-177`、`T-0076`、`T-0077`。

**結論**：
- **(a) J3 選 (C)**（非 loopback 的 `http://` 位址帶 auth 時預設拒絕送出 token，除非明確加旗標允許）。
  - 理由：高中生極易把 `https://` 誤打成 `http://`，明文傳 token 本就危險；(C) 一次根除 J3（`http://` 僅剩 loopback，且 K3 固定 `127.0.0.1`→`[::1]` 不走外部 DNS；遠端改走 `https://` 有憑證保護）、明文外洩，以及誤打帳密主機名的 J6（`0005/chain-analysis.md:55`）。實作極小，直接比照 `cantus serve` 的 `--allow-unauthenticated-remote` fail-closed 模式（`app.py:171-177`），避免為 (A)/(B) 深入勾連 httpcore 內部 DNS 解析（與 T-0077 去耦合目標背道而馳）。
- **(b) K4 選 (A)**（連線中斷後不再送出 token，直到使用者按鍵恢復，例如 `r`）。
  - 理由：共享電腦在 `cantus` 威脅模型內（K3 已採納）。在 TUI 輪詢層遇連線失敗（`ConnectError` / 無法連線，避免把 server 跑慢工具的 `TIMED_OUT` 誤判成換人）且 `auth_mode != "none"` 時，暫停自動輪詢並顯示明確提示，改動小、不影響 `IntrospectionClient` 契約、也不動 `cantus serve` 協定；同時在文件誠實註明「單次輪詢間隔內的瞬間搶 port」不在防護範圍。
- **(c) K7 選 (A)**（在 TUI 繪製的所有伺服器回傳文字中遮蔽已知 token）。
  - 理由：可防止錯誤設定的 proxy/server 在課堂投影時意外回顯 token（修正過去 `tui.md` 宣稱不印出明文的落差，`0002/chain-analysis.md:126`）。關鍵實作細節：**必須在截斷之前遮蔽**（否則如 `0005/chain-analysis.md:56` 版本欄位只留 24/43 字元會比對失敗），並設最短長度下限（例如 `>= 6` 或 `>= 8` 字元）避免短測試字串把整個畫面遮壞；文件仍說明此舉不防惡意 server 改碼回傳。
- **(d) T-0076 / T-0077 納入範圍**：**T-0076 不納入**（屬 `cantus/serve/` 啟動與 Discord log，與 TUI 憑證流向無關）。**T-0077 納入其中兩項 auth 缺口**（`T-0077:23-24`）：(1) 無效 `auth_mode`（如 `"Bearer"`）應報錯而非靜默不送 token（`client.py:210, 312`）；(2) `--url` 內嵌帳密（`user:pass@`）應拒絕或明確處理，避免靜默蓋過 token 並連動收斂 J6。兩項皆屬公開契約變更，併入此 epic 可共享同一份 spec 與 migration guide；其餘 httpcore/anyio 私有 API 韌性與 UI 訊息留回 T-0077。
- **(e) 規模與拆票**：依既定決策與 Charter 契約變更規則，為**單一小型 epic（含 spec 與對抗審查）**，建議拆成 **4～5 張票**：(1) K2/K3/J3 網路與非 loopback `http://` 拒絕（含旗標）；(2) T-0077 兩項 auth 驗證＋K7 截斷前遮蔽（若需拆細可將 K2/K3 與 J3 分開，即 5 票）；(3) K4 TUI 斷線暫停輪詢；(4) 雙語文件、CHANGELOG 與 migration guide 收尾。

**信心度**：0.88。
**改變想法的條件**：若課堂大量依賴區域網路純 `http://`（無 HTTPS）且覺得多加旗標太擾民，Q3a 需評估僅對「非 IP 主機名」拒絕或退回 (D)；若 K4 在實測中因短暫網路抖動造成頻繁暫停，則限縮觸發條件為連線被拒（`ConnectionRefusedError`）。

---

### Q4. Channel 文件（`docs/site/channels/`）處理方式

**查核依據**：已檢視 `docs/site/channels/line.md:100-138`、`telegram.md:103-135`、`discord.md:119-168`、`google-chat.md:92-127`、`.proj.specs/OPEN-QUESTIONS.md:408-452`、`cantus/serve/app.py:119-135`、`cantus/serve/channels/line.py:60, 100`、`discord.py:283-284, 321`、`googlechat.py:145, 190, 197`。

**結論**：**選 (A)**（開一張輕量文件票：LINE 與 Telegram 換成 0.7.2 可運作的同行程 `serve()`＋uvicorn＋worker 範本，Discord 與 Google Chat 註明目前不可行處與原因）。

理由：
1. 現有四頁都在教學生另開 shell 跑 `python scripts/worker.py`，因為 queue 在記憶體內（`line.py:60`）且 `send()` 需同行程 `mount(app)`（`line.py:100`），這違反 Charter「文件程式碼可執行（ADR-0003）」且會讓自學的 PyPI 使用者白費數小時，因此 (C) 不可取。
2. 比較 (A) 與 (B)：兩者都要開一張輕量文件票、改動四頁×雙語（8 檔）並走完 stage 5/6/8/9，固定流程成本幾乎相同；既然已驗證 0.7.2 用公開的 `serve()`（`app.py:119-135`）搭同行程 uvicorn 跑假 LINE 收發皆正常，(A) 不增任何新公開 API（也不搶佔 OQ-011 未來正式入口設計），就能讓 LINE、Telegram 立刻可用，並對 Discord（interactions 回覆 `/callback` 與 `event["interaction"]` 壞掉，`discord.py:283-284, 321`）與 Google Chat（`send()` 的 `_app` 未綁定與 `spaces/` 重複前綴，`googlechat.py:190, 197`）誠實標示限制，性價比最高。實作時須以假 Telegram 同樣驗證過再放上文件，並註明未來 OQ-011 將提供正式 worker 入口。

**信心度**：0.83。
**改變想法的條件**：若該同行程 uvicorn 寫法在 Windows/Ctrl+C 關機時不穩定、或維護者完全不想先維護一套暫時性範本，則退為 (B)（僅加一段明確警告）。

---

### Q5. T-0079 九項流程規則逐題建議

**查核依據**：已檢視 `.proj.tickets/0000-maintenance/T-0079-rules-that-the-release-review-questioned.md:14-38`、`docs/agents/workflow.md:142-150, 188, 199-211, 267-291, 298-317, 328-329`、`scripts/check_no_dev_paths.sh:35-60, 100-112`。本輪未貼出 `docs/adr/0012-lightweight-path.md`、`docs/adr/0014-commit-and-landing-authority.md`、`docs/DOCS_RELEASE_SIGNOFF.md`（故第 3、7 題依據票卡描述推論）。

**結論**（以「零或極低每票成本」為原則）：
1. **委派測試計畫保留項：`yes`** — 在 `workflow.md` stage 5 不可委派清單補上「workflow、相依宣告、guard script 變更與任何被接受的安全發現」，與 stage 7 邊界對齊，對一般票零額外成本。
2. **由啟動作者的 session 拍板：`yes`** — 維持 `workflow.md:143-144` 現狀；若禁止協調 session 拍板，委派便失去省時意義，且高風險變更已由第 1 題收歸使用者。
3. **ADR-0012/0014 補註日期行：`yes`** — 在兩份 ADR 各補一行含日期的交叉參照，說明測試計畫核准可依 `workflow.md` stage 5 委派，合併與發佈權仍專屬使用者（一次性修正，零持續成本）。
4. **改動 agent 規則/設定時跑 stage 7：`change`** — 僅對可執行或授予權限/工具的設定（`.mcp.json`、hook/權限設定與 `.claude/`、`.agents/`、`.codex/` 下的腳本）要求 stage 7；純散文規則檔（`AGENTS.md`、`docs/agents/`、skill/agent markdown）不跑 stage 7，避免每次微調流程文字都付兩輪安全審查成本。
5. **stage 6/7 後第二輪修補覆核：`yes`** — 在 `workflow.md:208-210` 補上「workflow、相依宣告或 guard script」變更時同樣重跑覆核，僅觸發於少數關鍵檔案。
6. **硬規則 6 寫明 head commit 與核准來源：`change`** — 硬規則 6 補上「landing 核准須載明目標 head commit（或 PR head SHA），且由使用者直接向執行的 session 給予，不經跨 session 轉述」；不對一般歷史決策強加調閱原始逐字稿的負擔。
7. **發佈檢核表補 OQ-027 與簽核人：`yes`** — 在 `docs/DOCS_RELEASE_SIGNOFF.md` 補入未關閉的 OQ-027，並明寫僅維護者本人可簽核（僅發佈時執行，零單票成本）。
8. **擴大 `check_no_dev_paths.sh`：`no`** — 維持現狀（全 repo 掃家目錄、`docs/site` 掃憑證樣式）；腳本自身註解（`check_no_dev_paths.sh:42-45`）已說明測試 fixture 含假 token，擴大至暫存目錄與全 repo 只會製造大量誤報與例外清單維護成本，全 repo 實金鑰防漏交由 GitHub secret scanning 即可。
9. **版本字串一致性測試：`yes`** — 新增輕量 pytest 檢查，比對明列之現行版本檔案是否一致（排除歷史 changelog、舊 migration guide 與刻意釘版的 Colab badge，`T-0079:28`），每次測試僅數毫秒卻能防呆發佈漏改。

**信心度**：0.87。
**改變想法的條件**：若團隊導入外部貢獻者頻繁修改 `.claude/` 提示詞（有 prompt injection 風險），第 4 題改為全納 stage 7；若曾多次發生測試外檔案意外提交真實憑證且 GitHub secret scanning 未涵蓋自訂 token 格式，第 8 題改採排除 `tests/` 與 `.proj.*` 的窄範圍掃描。

---

### Q6. 議程遺漏且應在 Epic 0003 前決定或完成的三件事

**查核依據**：已檢視 `docs/adr/0017-rename-skill-to-tool.md:78, 94-96`、`.proj.specs/OPEN-QUESTIONS.md:449-450, 1343`、`0005/review/chain-analysis.md:54`、`T-0072:16, 29`、`T-0079:24, 28` 與 `AGENTS.md` Project Charter。本輪未貼出 `OPEN-QUESTIONS.md` 的 OQ-026、OQ-028 全文及 `pyproject.toml`。

**結論**（最多三點）：
1. **決定是否在 0003（最低 Python 3.12、v0.8.0）前先發佈 `v0.7.3`**：前置作業包含 Q2 當機修正、OQ-027 token epic、T-0076、T-0077 與 Q4 文件；若不先切一版支援 Python 3.10/3.11 的 `v0.7.3`，既有 3.10/3.11 環境在 0.8.0 升版門檻後將完全拿不到這批安全與穩定修正。
2. **確認 Google Colab 的 Python 版本與清理/rebase 既有的 `specs/0003-async-core` 分支**：Charter 要求支援 Colab 執行，但 `T-0079:28` 顯示 Colab 目前暫不支援 `main`；在 0003 鎖定最低 Python 3.12 前須確認 Colab 預設版本已達 3.12+（並確認 `T-0072:16` Python 3.15 `runtime` 裝不起來的打包策略）。同時 `docs/adr/0017:95-96` 與 `OPEN-QUESTIONS.md:449-450` 指出 `specs/0003-async-core` 分支早已存在，須在啟動前對齊 0.7.2 後的 `main` 與 ADR-0015/0016。
3. **拍板 K5（OQ-026）在 Python 端讀取 token 的策略，並確認 OQ-028 的歸屬**：Q3 要求閱讀 K5 卻未列為決策題，而 `0005/chain-analysis.md:54` 指出 0.7.2 改為每次請求重讀環境變數使 Python API 的 K5 變寬，`OPEN-QUESTIONS.md:1343` 亦註明 K5（OQ-026）可併入 OQ-027 epic，應趁 token epic 一併定案；另須清點 `T-0079:24` 提及但本輪未貼出的 OQ-028 是否須在 0003 前處理。

**信心度**：0.84。
**改變想法的條件**：若維護者已確認所有課堂與 Colab 環境皆在 Python 3.12+ 且不打算發 0.7.3，則第 1 點可省；若 `specs/0003-async-core` 僅存少量草稿、打算從頭重開分支，第 2 點只需確認 Colab Python 版本即可。

```json
{"Q1":{"T-0032":"before","T-0033":"before","T-0034":"before","T-0043":"before","T-0065":"later","T-0076":"before","T-0077":"before","T-0078":"later","T-0079":"before"},"Q2a":"Py_FinalizeEx() 結束後，C 層 exit() 執行 OpenSSL 的 OPENSSL_cleanup() 與仍在執行 DHE 握手的 cantus-tui-tls daemon thread 競態導致 SIGSEGV（-11）；2.7 s 異常耗時推測來自 Linux core dump/apport 處理或清理鎖競爭。","Q2b":"A","Q2c":"yes","Q3a":"C","Q3b":"A","Q3c":"A","Q3d":"T-0077 的無效 auth_mode 驗證與 --url 內嵌帳密兩項；T-0076 不納入。","Q3e":"單一小型 epic（含 spec 與對抗審查），約 4-5 張票。","Q4":"A","Q5":{"1":"yes","2":"yes","3":"yes","4":"change","5":"yes","6":"change","7":"yes","8":"no","9":"yes"},"Q6":["決定是否在啟動 epic 0003（最低 Python 3.12、v0.8.0）前先發佈最後一版支援 3.10/3.11 的 v0.7.3","確認 Google Colab 的 Python 版本是否達 3.12+，並盤點/rebase 早已存在的 specs/0003-async-core 分支與 ADR-0015/0016","拍板 K5（OQ-026）在 Python IntrospectionClient 重讀環境變數的行為是否併入 OQ-027 epic，並確認 OQ-028 是否需於 0003 前處置"]}
```
