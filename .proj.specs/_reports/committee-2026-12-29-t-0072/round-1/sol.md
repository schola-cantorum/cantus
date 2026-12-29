**A｜A1，信心高。** 保留 FastAPI 的 `HEAD` 行為，驗證 cantus 的存取控制與淘汰通知。兩處失敗都把 `/skills` 的 `HEAD` 寫死為 405。`/skills` 與 `/tools` 共用 handler 和驗證依賴，請求也先經過 guard。計畫漏讀了遷移指南，指南確實把 `HEAD` 列在 405 的例子裡。我將這句解讀為當時的行為，因為規格要求舊路由與主路由一致。應補上版本差異的說明。若維護者確認 405 是相容性承諾，或實測新版會繞過驗證，我會改判。`tests/legacy/test_alias_routes.py:247,413`、`cantus/serve/dashboard.py:64`、`cantus/serve/_aliases.py:86,105`、`docs/migrations/MIGRATION_v0.6.0_to_v0.7.0.md:1037`、`.proj.specs/0001-tool-rename-phase-one/spec.en.md:113`。

**B｜B1，信心高。** 等 3.13 的 Linux 測試、三平台安裝和稽核通過，再加 3.13 classifier。`requires-python = ">=3.10"` 保留到 v0.8.0。維護者六點核准了測試範圍與安裝建議的先後，classifier 是本輪判斷。3.14 已有 `pip` 選到舊 `outlines` 後無法匯入的紀錄。若 3.14 的 `runtime` 在 `pip`、`uv` 和三平台安裝與匯入都通過，我會改選 B2。`pyproject.toml:10,20`、`PYTHON-RECORD/README.md:7`、`PYTHON-RECORD/facts.md:117,121,123`、`scripts/smoke_install.sh:165`。

**C｜S，信心高。** 另開輕量票先合入，其他 PR 更新基底後重跑。現行 PR 的 pytest 每次重新解析相依套件。依協調者的版本對照，推論這次失敗會跨票出現。拆票可先恢復共同基線，T-0072 再處理矩陣、稽核與文件。若新證據顯示現行 PR 的安裝仍能穩定避開 0.170，或兩項修正已能在同一時間通過驗收，我會重估 T。`.github/workflows/test.yml:3,46,64`、`docs/agents/workflow.md:277,296`。

**D｜accept with changes，信心高。** 保留兩段驗證、stage 7、checkout guard 與 `serve` wheel 的舊 `h11` 升級實測。第 6、7 列可共用現有的 checkout 掃描與反例。若修訂版已明定以下驗收條件，我會改判 `accept`。`tests/test_guardrail_config.py:461,589`、`T-0072-TEST-PLAN.md:48,72`。

1. **第 9 列移到先行票。** 用獨立 FastAPI GET 路由判定是否支援 `HEAD`。兩組舊名與主路由在舊版驗 405，新版驗有效憑證 200、缺少或錯誤憑證 401，並確認 Host／Origin 拒絕與淘汰標頭、首次 log。保留其他方法的 405 斷言。第 8 階段對已安裝的 `cantus serve` 讀取原始 HTTP 回應，確認標頭後沒有內容。`tests/legacy/test_alias_routes.py:247,413`、`docs/adr/0018-stage-8-runs-the-real-process.md:24`。
2. **第 1、2、5 列要證明測試有執行。** 3.15 的失敗對照記錄 pytest 步驟失敗、workflow 成功，並能從摘要看見失敗。macOS 兩版本各要求記憶體測試六個案例與兩個對照全數通過。Linux 3.13 已有退出碼 `-11` 的實錄，若重現，列為安裝建議的阻擋項並交獨立票處理。`tests/tui/test_client_answers.py:475`、`CI-CRASH-LOG.txt:43,55`。
3. **第 3 列驗證版本真的傳到執行步驟。** 安裝 smoke 核對三平台的 3.12／3.13 與實際 `SMOKE_PYTHON`。稽核核對各 job 的 Python、平台與 extras，保留 `openhands` 的 3.12。依各組實際裝到的 Pillow 版本調整認列，並驗證保留舊版本認列時仍會報錯。`.github/workflows/cross-platform-install.yml:36,52`、`.github/workflows/supply-chain.yml:95,138,203,249`。
4. **第 4 列縮小每週執行範圍。** 同一 workflow 用一個 3.13 job 重新解析相依套件，跑 `tests/tui`、`tests/serve`，加上這次先行票的 alias 測試。合入前以手動觸發驗證同一路徑，合入後記錄首次排程結果。成本分列 PR、符合路徑篩選的 PR 和排程。新增的三個安裝 smoke 會下載數 GB，16 分鐘應等 Actions 實測。`.proj.tickets/0000-maintenance/T-0072-python-versions-and-package-drift-in-ci.md:24`、`.github/workflows/cross-platform-install.yml:7`、`scripts/smoke_install.sh:21`。
5. **第 10–12 列寫明改頁的門檻。** 等 3.13 測試、三平台 smoke 和稽核通過，再改九份安裝文件，並從空資料夾補跑首頁指向的模型 API quickstart。保留原始 asyncio 警告與重現方式的對照證據；用 README 的原指令實測 3.15，按實際平台與結果描述 `runtime`。ADR 寫全終止支援後的移除期限、跟隨 Colab 所需的 CI 與實跑，以及學期中維持版本的原則。`README.md:26,64`、`PYTHON-RECORD/README.md:9,49`、`T-0072-TEST-PLAN.md:66,78`。

```json
{"A":"A1","B":"B1","C":"S","D":{"verdict":"accept with changes","changes":["第9列移至先行票，依FastAPI行為驗證狀態、存取控制、淘汰通知與實際HTTP回應","第1、2、5列驗證3.15失敗可見且不阻擋、macOS八個案例通過，並處置3.13崩潰","第3列核對實際直譯器、稽核矩陣與各組Pillow認列","第4列縮為3.13的TUI、serve與alias排程，驗證觸發並分列成本","第10–12列明定改頁門檻、補實跑及重現證據，寫全ADR決議"]}}
```