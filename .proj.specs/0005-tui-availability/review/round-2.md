# Adversarial review, round 2: epic 0005 (TUI availability)

## Snapshot

- Branch `specs/0005-tui-availability`, HEAD `140614aadb57a91bf8feecb81027a0cc735b4b84`, working tree
  clean at dispatch and after all four results (checked by the parent).
- Frozen prompt `review/prompt.md`, SHA-256 `55afd9ab34347edef548fda7cd0e4473c876500d608b2282a151d660ddb63c45`,
  the same bytes as in round 1. Of the other 29 inputs, six changed since round 1: `spec.en.md`,
  `traceability.md` and the four files of `reports/stage8-probe/`. Rules and source code did not.
- Launch: four new `harness-reviewer` invocations on 2026-12-22, one axis each, none resumed or forked,
  `model: opus` passed; the transcripts record `claude-opus-5-6` for every turn. The dispatch differed
  from round 1 only in the round and the commit.
- Tools: Read, Glob, Grep. `review/round-1.md` was in the checkout; no reviewer opened it (checked in the
  transcripts), and reviewer 1 disclosed that a search showed one line of it.
- Input hashes were the same before dispatch and after the last result:

| File | SHA-256 |
|---|---|
| `.proj.specs/0005-tui-availability/spec.en.md` | `e1f5c6acf160b9bc81683c3456be6c4092bc083a80d433489dfdee5947e30b22` |
| `.proj.specs/0005-tui-availability/traceability.md` | `8207a10def0f1b80cf379291d51a5ad105d9ffe7a8afba2395a76fc800339a65` |
| `.proj.specs/0005-tui-availability/requirement.md` | `785386e3cba3ecfb376351b5a3316ecdcdfa2cd4c2409605bf6630c22d573a79` |
| `.proj.specs/0005-tui-availability/reports/tunnel-probe/README.md` | `48ba16503b21c02a3ef4f1c0f1c6f0d31df55f6230737668386b2beeb148d2b1` |
| `.proj.specs/0005-tui-availability/reports/stage8-probe/README.md` | `76c1da417027288c9a057fecf18d378fce716a0bee77362da2c5b505853a8457` |
| `.proj.specs/0005-tui-availability/reports/stage8-probe/run.py` | `2bfdaa9e215a46fbe200f482ce49aaf00c98987e352a33db43e1c40b8fb592f1` |
| `.proj.specs/0005-tui-availability/reports/stage8-probe/server.py` | `b0a9c7cd640b9d8708273ca6b3ebd457b5703151657e8c7b10dcf2faaca8e59e` |
| `.proj.specs/0005-tui-availability/reports/stage8-probe/run.txt` | `22abee8142da422685c2b9dd661b54b63e1f657f9b5ec5ad803a6da5578d8854` |
| `AGENTS.md` | `2c28cc9e70c11811ee10c25745ebd3b439d7b998a372f843fc74957dd60bde98` |
| `CONTEXT.md` | `4065017816f32908064873832e59c90ca65fef484b899bf4c94ec7da86f0487e` |
| `docs/adr/0018-stage-8-runs-the-real-process.md` | `edbb132d4ae04e154212abccc2343a7c6371d979ae0a5279910187066d26d4a0` |
| `docs/adr/0013-release-gate.md` | `513242edfb0a9838472bb7809a179640ca6e62a095453d43accb3bf585bb015a` |
| `docs/adr/0003-documentation-code-blocks-run-in-ci.md` | `ec7b7ac05b73e1c385d8873072615119658fa643918287b487ae63539315ed52` |
| `docs/agents/review.md` | `da9d6b1374ac0a86b463c7d0b1dd2d495a4e8a7f2eb1d63502dbfdb195a0f437` |
| `docs/agents/workflow.md` | `3f26d84e97966ae04edc3181b38287d4f131ab6569b52d44cbde38dfe78c2f35` |
| `.proj.specs/0002-serve-hardening/spec.en.md` | `7bcccef65bbc93a7b67d4368b8d49cfd8089b383cb983e9255020fd66fca745f` |
| `.proj.specs/0002-serve-hardening/review/security-T-0041.md` | `9b2ab7a575f515075770de51c947993aaefc3fd10888c97befa2e3588be151f3` |
| `cantus/tui/client.py` | `7130e0dc9ea4b1d93fae0378d2d712130d608233c0b5cfbb43656a2c5f1e8421` |
| `cantus/tui/app.py` | `96533b6ba726e122c142cdd494ba62740a47e58ab8d677f09d4c4db07dbebb06` |
| `cantus/tui/widgets.py` | `a181f24592266fd510dc963d4e5b95aa69b605e872588586526dee33a2804951` |
| `cantus/tui/_text.py` | `bb02bf3d894008feb65d57860bfc8a635a26ff4308bd2daa6e09a155ab9e1ba2` |
| `cantus/serve/introspection.py` | `f606e326ab50176d749900a0ffa735928e74d3dde6490c8bb93f3c5935c944eb` |
| `tests/tui/test_client.py` | `542aa73bf3305cbf7d52858ebb87a1dce83aa709edf3c791e8e70d0e98b51b38` |
| `tests/tui/test_app.py` | `a4354d0ca929ffcb347e61f1aacd5fc33a31e5d04b91a2dc3490952bbfb1adde` |
| `tests/tui/test_failed_answers.py` | `28c911a4d07a11bc501c27f58c33258493c86348eec740ba6d4badeb51e0a52b` |
| `tests/tui/test_malformed_data.py` | `b0255cab2e74929d4800dfd5d39285b46e93dc728ddf86ae1df23250b894b2a7` |
| `tests/docs/test_tui_page.py` | `df4c915a5295aff2ad889a14ca0de6ff59ac10eb4c6f9e1ab3db53a3bf804f90` |
| `docs/site/tui.md` | `e9d781e63851e8dbd8599dc1a3d1fca4f452033b3141c075af3ee6c43a501279` |
| `pyproject.toml` | `e2281d2200eb1b7286776364122409880d27613225acb08591f5152af9754883` |

## Result

All four axes are complete with **zero P0**: the gate of stage 3 is met. Two rounds is the ceiling, so
the spec is not revised again; the findings go into the tickets.

| Axis | P0 | P1 | P2 |
|---|---|---|---|
| 1 Completeness (C2) | 0 | 2 | 15 |
| 2 Verifiability (V2) | 0 | 3 | 16 |
| 3 Contract conflict (K2) | 0 | 1 | 12 |
| 4 Red team (R2) | 0 | 4 | 6 |
| **Total** | **0** | **10** | **49** |

Ids below are the axis and the report's own number, such as `R2-4`. The ten P1 are eight subjects.
**Size signal:** more than five P1 leave round 2, so the user decides whether to split the epic
(workflow.md, stage 3).

## What the parent checked

On the baseline build, Python 3.13.

| Subject | Findings | Result |
|---|---|---|
| A redirect ends the TUI | R2-1 | **Confirmed**: a 302 with `Location: about:blank`, or with 65,531 characters, raises `InvalidURL` out of the client. An ordinary `Location` gives `HTTP 302` |
| Token printed when the client cannot be built | C2-1, R2-2 | **Confirmed** with `ALL_PROXY=socks5://…` and no socksio. The bad-URL variant was **not** reproduced: with `http://[` the program had not ended after 20 s |
| Connections left in the pool behind a proxy | R2-3 | **Confirmed**: 12 requests cancelled during the handshake through a `CONNECT` proxy left the pool full at its limit of 10; without the proxy none were left |
| Values that grow when they are escaped | R2-4 | **Confirmed**: 900 kB of U+007F beside 999 small rows froze a headless app for 2.67 s, against 0.77 s for `x`; as `auth_mode` 1.52 s against 0.41 s. This breaks M4's 1 s within the limits of D2 to D5 |
| Colliding edge ids | C2-2 | **Confirmed**: 0.10 and 0.41 s for 4000 and 8000 edges; quadratic |
| `Set-Cookie2` | R2-5 | Quadratic but small: 0.07 s for 80 kB; 0.005 s with the two policy switches the reviewer names |
| `rich` not declared, missing texts of AC-18, `late-answer` without r1 | V2-1 to V2-3, C2-12, K2-1 | Read: correct |

Everything else is recorded as reported and not checked by the parent.

**R2-4 and the P0 of round 1.** They are alike: a value within every limit still freezes the screen. The
reviewer graded this one P1. It differs in that it is bounded, about four times instead of nine hundred,
and no criterion contradicts another; the fix still needs a limit on what a pane draws, which changes
AC-12's "no other value is shortened" and is therefore the user's decision.

## Dispositions

- **Size signal:** the user decided on 2026-12-22 to keep one epic (「維持一個 epic」).
- **R2-4:** the user decided on 2026-12-22 to limit how much text one pane draws (「加上上限」). What is over
  the limit is not drawn and a notice says so. This is an exception to AC-12's "no other value is
  shortened" and to E9. The ticket that takes it measures the number, with values that grow when they
  are escaped, and puts it to the user in its stage 5 test plan; the spec stays frozen.
- The other findings are assigned at stage 4, with those not taken shown to the user.

## The reports, as returned

Only headings are demoted and absolute paths shortened to `<repo>` and `<env>`.

### Axis 1: Completeness (C2)

#### Stage 3 adversarial review：epic 0005，Axis 1（Completeness），Round 2

結果：0 個 P0、2 個 P1（F1、F2）、15 個 P2。

##### 1. Inputs read

路徑以 `<repo>` 為根。我沒有 shell，無法自行驗證 commit `140614a` 或 prompt 的 SHA-256，請 parent 核對。

| # | 檔案 | 狀態 |
|---|---|---|
| 1–3 | `spec.en.md`、`traceability.md`、`requirement.md` | read |
| 4–8 | `reports/tunnel-probe/README.md`；`reports/stage8-probe/` 的 `README.md`、`run.py`、`server.py`、`run.txt` | read |
| 9–15 | `AGENTS.md`、`CONTEXT.md`、ADR-0018、ADR-0013、ADR-0003、`docs/agents/review.md`、`docs/agents/workflow.md` | read |
| 16 | `.proj.specs/0002-serve-hardening/spec.en.md` | read：AC-10、AC-16、TUI decision 與其前後段落（不是全文） |
| 17 | `.proj.specs/0002-serve-hardening/review/security-T-0041.md` | read |
| 18–22 | `cantus/tui/` 的 `client.py`、`app.py`、`widgets.py`、`_text.py`；`cantus/serve/introspection.py` | read |
| 23–27 | `tests/tui/` 的 `test_client.py`、`test_app.py`、`test_failed_answers.py`、`test_malformed_data.py`；`tests/docs/test_tui_page.py` | read |
| 28–29 | `docs/site/tui.md`、`pyproject.toml` | read |

**額外讀取**
- 全文：`docs/agents/runtime.md`、`cantus/tui/__init__.py`、`docs/tui.md`、`tests/tui/test_cli_tui.py`、`tests/legacy/test_final_exports.py`。
- 片段：`cantus/cli.py` 的 tui 部分、`tests/legacy/test_matrix_w01_w18.py`；`.github/workflows/`、`tests/tui/test_server_values.py`、`docs/site/zh-tw/tui.md` 只看 grep 結果。
- 安裝的來源（片段）：Textual 8.2.8 的 `app.py`、`widgets/_data_table.py`；httpx 0.29.0 的 `_client.py`、`_transports/default.py`；httpcore 1.0.9 的 `http11.py`、`http_proxy.py`（grep）；h11 0.16.0 的 `_connection.py`（grep）。沒有讀 anyio 的原始碼。

**揭露**：`review/round-1.md` 在同一個資料夾，我沒有開啟它。一次全 repo 的 grep 顯示了它的一行（第 275 行，關於 `cantus tui` 的 return code）。該主題已在 spec 內，我沒有用那一行當依據。

##### 2. Completion status

**complete**。所有必要輸入都讀到了。以下是讀文件與原始碼的推論，沒有執行任何程式。

##### 3. Findings

###### P1

**F1. 建立 client 時的例外沒有任何一列，而那個 frame 握有 token**
- 位置：`traceability.md:200`（TR-56）、`:86-87`（§2.4）；`spec.en.md:131-136`（AC-14）、`:203-207`。
- 違反：{crash × 階段 × token} 必須到達 AC。TR-56 與 AC-14 只列 connecting、sending、reading、decoding；TR-82 的建構子只涵蓋不可用的 token。
- 證據：
  - `IntrospectionClient.__init__` 把 `headers=_auth_headers(...)` 傳給 `httpx.AsyncClient`（`client.py:98-102`）。
  - 0.7.1 在 `on_mount` 裡建立 client（`app.py:144-145`），例外會成為 app 的 crash。
  - httpx `_client.py:1353-1410` 的 `AsyncClient.__init__` 以 `headers` 為區域變數，接著可能丟出例外。觸發方式包括：
    - 壞掉的 `--url`，由 `URL(base_url)` 丟出（`:206`）。
    - 環境變數的 proxy scheme 不認得（`_config.py:214`，`ValueError`）。
    - 設了 SOCKS proxy 但沒裝 `socksio`（`_transports/default.py:331-338`，`ImportError`）。
  - Textual `app.py:3290` 以 `show_locals=True` 印 traceback。
- 影響：token 有效、環境只是設了 SOCKS proxy 或打錯 URL 的學生，crash 輸出可能印出 `Authorization` 的值。實作可以通過 TR-56 與 TR-82 的全部測試而仍留著這個洞。spec 第 204 行「An exception that leaves the client」是否包含建構子也不明確。
- 信心：high（洞存在）／medium-high（token 真的被印出，未實跑）。**要求等級：P1**

**F2. 會碰撞的整數 id 只測 node，沒測 edge 的 `source` 與 `target`**
- 位置：`traceability.md:189`（TR-80）、`:223`（TR-63 `collide`）；`stage8-probe/server.py:50`（`"edges": []`）；`spec.en.md:200-202`。
- 違反：{`format_dataflow` × edge.source／edge.target × ids that collide} 沒有列。
- 證據：
  - 現行 `widgets.py:127-130` 以伺服器給的 `e["source"]` 當 `edges_by_source` 的 key，`:140` 以 `target` 查 dict，兩者都會 hash 伺服器選的整數。
  - 1 MiB 約可放近 3 萬個 `{"source": (2**61-1)*i}`，這是與 TR-80 同一量級的平方成本。
  - spec 只說「The index of node ids」不 hash 整數；TR-80 與 `collide` 都沒有 edge。
- 影響：只修 node 索引的實作可通過 TR-80 與 stage 8，但惡意伺服器仍能用 edge 讓畫面凍結數秒，違反 M4。
- 信心：high（沒有列）／medium-high（凍結時間是推算）。**要求等級：P1**

###### P2

**F3. Inspector 從超過上限切到「載入中」「有問題」「沒有選取」時，標題通知沒有列**
- 位置：`traceability.md:179`（TR-45）；AC-11、AC-12。
- 證據：TR-45 的後續狀態只有 within it、not a list、an update that raises。Inspector 還會換成 `(loading…)`、`timed out` 等文字、`(no recorded steps…)`、`(no session selected)`、`?`；Dataflow 還有空圖。
- 影響：新 run 顯示 `(loading…)`，標題卻可能留著上一個 run 的 `· N hidden`，正是本 epic 要避免的誤讀。TR-39 的「no line of the previous trace」不涵蓋標題。
- 信心：high。**P2**

**F4. Inspector request 被 `workers.cancel_all()` 取消後的行為沒有列**
- 位置：`traceability.md:147`（TR-26）、`:162`（TR-34）；`spec.en.md:182-184`、`:230-231`（contract 第 7 項）。
- 證據：TR-26 只規定 refresh 的 slot 會空出來。Inspector 的 slot 沒寫，而 TR-34 規定「在途時不再送」。
- 影響：slot 若沒清掉，Inspector 會停在 `(loading…)`，之後的 refresh 也不補送；暫停時本來就沒有下一次。
- 信心：medium。**P2**

**F5. 逾時 × 非 200 的狀態碼沒有列**
- 位置：`traceability.md:39`、`:44-46`；TR-01、TR-02、TR-13。
- 證據：too large（TR-14）與 compressed（TR-17）都列了 401、404（trace）、500。「headers 已到、狀態是 401／404／500、body 太慢」只在 §2.1 以文字說 `status` 是 `None`。Slow server 的定義也沒說狀態碼。
- 影響：慢的 404 trace 可能被當成「沒有 trace」，沒有測試會發現。
- 信心：high。**P2**

**F6. 名稱解析與 TCP connect 階段逾時沒有列**
- 位置：TR-06、TR-07、TR-68（`traceability.md:106-108`）；AC-02。
- 證據：未連線的情形只有 refused port、TLS handshake、proxy `CONNECT`，以及用 respx 直接丟出的 `ConnectTimeout`（驗證對應，不驗證整體期限）。沒有「名稱查詢掛住超過 T」「名稱查不到」「SYN 沒有回應」。spec 自己知道查詢會掛住（`spec.en.md:273`、S8），但只記在頁面（TR-58）。
- 影響：學生最常遇到的防火牆與 DNS 問題，AC-02 的 T + 1 s 沒有證據。
- 信心：medium-high。**P2**

**F7. 已連線但違反 HTTP 協定的回答沒有列，headers 的大小也沒有**
- 位置：§2.2 `traceability.md:64`；TR-08、TR-63 `informational`。
- 證據：
  - 「not connected, or the connection broke」不涵蓋非 HTTP 的內容、超過上限的 headers（httpcore `http11.py:45` 為 100 KiB，h11 會丟例外）、在 headers 之前就關閉連線，以及 proxy 對 `CONNECT` 回 407 或 502（`http_proxy.py:297` 的 `ProxyError`）。
  - 全速送出無止盡的 `100 Continue`，只在 stage 8 驗按鍵，沒有規定 client 的結果或 Health 文字。
- 影響：依 0.7.1 推得是 `unreachable`，但矩陣沒說，實作可自行選擇。
- 信心：medium。**P2**

**F8. 沒有可用 id 的列，其 header 更新沒有列**
- 位置：TR-76（`traceability.md:167`）；AC-09 最後一句。
- 證據：TR-76 的條件是「keeps its id」。游標停在沒有可用 id 的列、而該列 `source` 或 `status` 改變時，TR-36 只說 index 不變，TR-42 只說「becomes」。AC-09 要求 header 永遠是游標所在列的值。
- 信心：medium-high。**P2**

**F9. rebuild 的邊界：舊列沒有可用 id，且清單縮短到該 index 已不存在**
- 位置：TR-38（`traceability.md:166`）。
- 證據：冒號後列舉的是「舊 id 不在任何顯示列」或「舊列沒有可用 id，而該 index 現在有一個」。該 index 已沒有列時兩者都不符，只能靠前半句「none of TR-36 and TR-37 holds」推得。
- 信心：medium。**P2**

**F10. Sessions 畫成 `?`（不是 list，或更新時出錯）時，缺兩個組合**
- 位置：TR-43、TR-45、TR-42。
- 證據：
  - (a) `update_sessions` 丟例外時，`mark_malformed` 清空 `_rows`（`widgets.py:244-248`）。TR-45 只規定標題，沒規定 Inspector 內容或在途請求是否取消；TR-43 只含「空」與「不是 list」。現有測試也排除了這個組合（`test_malformed_data.py:298`）。
  - (b) 在這種 `?` 列上按 Enter，Textual 仍送出 `RowSelected`；是否開分頁、顯示什麼、送不送請求，都沒有列。游標已在沒有可用 id 的列上再按 Enter，也沒有列。
- 信心：medium。**P2**

**F11. token 不可用 × auth mode 不需要它**
- 位置：TR-82（`traceability.md:201`）、§2.4。
- 證據：只列 `bearer` 與 `api-key`。環境變數留有壞 token、但用 `--auth-mode none` 或另一種模式，沒有列。注入 client 且環境有壞 token 時也沒有。
- 影響：若檢查寫在 `run_tui` 而不看模式，會拒絕本來能用的指令。
- 信心：medium。**P2**

**F12. `tui` extra 目前沒有宣告 `rich`，TR-84 會要求加上，但 contract surface 沒列**
- 位置：TR-84（`traceability.md:212`）；`spec.en.md:239`（第 12 項只提 anyio）。
- 證據：`widgets.py:23` 有 `from rich.text import Text`；`pyproject.toml:194-197` 只有 textual 與 httpx。
- 影響：TR-84 照字面在現況就會失敗，必須新增一個相依。TR-61 依「Contract surface」清單寫 CHANGELOG 與 migration guide，會漏掉它。
- 信心：high。**P2**

**F13. contract surface 有幾項沒有行為列**
- 位置：`spec.en.md:215`、`:225-226`、`:230-232`；`traceability.md:34`、`:65`。
- 證據，沒有列的有：
  - subclass 呼叫 `move_cursor` 仍算選取。
  - rebuild 不送出 `RowHighlighted`（TR-33 只數請求）。
  - subclass 的 `on_worker_state_changed` 看得到新的 worker。
  - `TIMED_OUT`、`TOO_LARGE`、`COMPRESSED`、`LOADING_TEXT` 已匯出（在 `__all__`）。
- 影響：migration guide 會對學生聲明沒有測試的行為。
- 信心：high（沒有列）。**P2**

**F14. 文件列沒有涵蓋不可用的 token，也沒有重看 `— down` 那一列**
- 位置：TR-57 至 TR-59（`traceability.md:208-210`）；User Story 7；contract 第 11 項。
- 證據：
  - 頁面為缺少 extra 的情形引用了完整訊息與 status 1（`docs/site/tui.md:9`），§2.4 的新訊息與結束碼卻沒有任何一列要求寫進頁面。
  - `docs/site/tui.md:60` 說 `— down` 表示「Nothing answered」。新規則下兩個請求都逾時也是沒有完整回答，但不會顯示這一行；TR-59 只改 `— /health unreachable`。
- 信心：medium-high（前者）／low（後者）。**P2**

**F15. `aclose` 出錯或不返回時沒有列**
- 位置：TR-53（`traceability.md:197`）；AC-13。
- 證據：只規定呼叫一次與先後順序。`on_unmount` 會等待它（`app.py:266-268`），注入的 client 也走這條路。它丟例外時的結束碼、會不會有 traceback，沒有規定。
- 信心：low-medium。**P2**

**F16. 選取事件已送出、尚未處理時發生 rebuild 的交錯沒有列**
- 位置：§3.5；TR-29、TR-33、TR-38。
- 證據：`Down` 立即改變游標，`RowHighlighted` 則排隊等待。背景 refresh 可能在兩者之間重建表格；若該 run 剛好消失，稍後處理的舊事件會指向另一列。TR-29 用「全部扣住」的回答，不會產生這個順序。
- 影響：可能多送一次請求或重畫一次 `(loading…)`。最後顯示的 run 仍應正確，因為規則以游標所在列為準。
- 信心：low。**P2**

**F17. 較小的缺口**
- `timeout`（TR-70）沒有 `True`、數字字串，以及大到無法轉成 float 的整數。信心 low。**P2**
- `tui` extra 允許 `httpx>=0.27`，但「是否已連線」依賴 httpx 的 `trace` extension，證據只有 0.29.0；沒有任何一列涵蓋最低版本。信心 low。**P2**
- §4 的決策對照表只有 D 與 M，沒有 S1–S9。S6、S7、S9 可由列內容推得，S8 只到 TR-58，但表上查不到。信心 high，影響小。**P2**

##### 4. 檢查過、沒有發現缺口的部分

- AC-01 至 AC-19 都有列，TR-01 至 TR-85 都出現在 §4 的 AC 表。
- D1–D8 與 M1–M7 都有對應的列；M8 除 F1 外都有。M9、M10 由 tunnel probe 的紀錄支撐。
- Health 的 49 組、三種新文字 × 狀態碼、五個有上限的窗格 × 上限邊界都已涵蓋。例外是 F3。

### Axis 2: Verifiability (V2)

#### Epic 0005 stage 3 review：軸 2（Verifiability），round 2

##### 1. Inputs read

Packet commit `140614aadb57a91bf8feecb81027a0cc735b4b84`。worktree 的 reflog 最後一筆是這個 commit，HEAD 在 `specs/0005-tui-availability`。我只有讀檔工具，**沒有自行計算 prompt 的 SHA-256，也沒有執行 `git status`**，這兩項請 parent 核對。

| # | 檔案 | 狀態 |
|---|---|---|
| 1–8 | `spec.en.md`、`traceability.md`、`requirement.md`、`tunnel-probe/README.md`、`stage8-probe/{README.md, run.py, server.py, run.txt}` | read |
| 9 | `AGENTS.md`（全文由 host 載入；另用 Read 讀了 1–60 行） | read |
| 10–15 | `CONTEXT.md`、ADR-0018、ADR-0013、ADR-0003、`docs/agents/review.md`、`docs/agents/workflow.md` | read |
| 16 | `0002-serve-hardening/spec.en.md` 的 AC-10、AC-16、TUI 決策（以 Grep 讀相關段落） | read |
| 17 | `0002-serve-hardening/review/security-T-0041.md` | read |
| 18–22 | `cantus/tui/{client,app,widgets,_text}.py`、`cantus/serve/introspection.py` | read |
| 23–27 | `tests/tui/test_{client,app,failed_answers,malformed_data}.py`、`tests/docs/test_tui_page.py` | read |
| 28–29 | `docs/site/tui.md`、`pyproject.toml` | read |

額外讀取：
- `docs/agents/runtime.md`、`cantus/tui/__init__.py`、`cantus/cli.py`（`_cmd_tui` 片段）、`.github/workflows/test.yml`
- 已安裝原始碼的片段：Textual 8.2.8（`_data_table.py`、`app.py`、`worker.py`）、httpcore 1.0.9（`_async/http11.py`）
- 套件 metadata：httpx 0.29.0、anyio 4.16.0、h11 0.16.0、rich 15.0.0

Host 自動附上使用者的 auto-memory 與 CLAUDE.md。我沒有拿 memory 當證據。目錄裡有 `review/round-1.md`，我沒有打開。

##### 2. Completion status

`complete`。這是文件審查，沒有執行任何程式。標「推論」的地方是從原始碼或 `run.txt` 推出來的。

##### 3. Findings

**P0：0，P1：3，P2：16。** 19 條 AC 裡沒有「適當地」「合理地」「視需要」這類無法判定的字眼，每條 AC 都至少有一列給了具體輸入與期望值。

###### P1

**1. AC-18 有六個情境只看按鍵，資料沒畫出來也會通過**
- 位置：`spec.en.md:162-164`、`traceability.md:223`（TR-63）、`run.py:163-182`
- 違反：判準必須說明「這次結果什麼都沒證明」的情況（workflow.md stage 2 的 vacuity rule）。
- 證據：
  - 九個 server 只有 `tiny`、`product`、`collide` 指定了畫面文字。`label`、`chunks`、`informational`、`wide`、`wide-inspector`、`wide-cell` 只要求按鍵在 1 s 內生效。
  - vacuity rule（`spec.en.md:155-157`）只檢查 server 有沒有收到請求，不檢查答案有沒有畫出來。
  - 後五個在 baseline 已經通過（`run.txt:34-37,46-51`），`label` 沒跑過。
  - 推論：`chunks` 是 1,048,576 個 1 byte 的 chunk，線上約 6.3 MB。httpcore 每次讀 64 KiB，baseline 每次阻塞最多 0.44 s，全部讀完很可能遠超過 5 s，新版多半會變成 `timed out`。`informational` 則一定逾時。規格沒說這兩個情境的 Health 該顯示什麼。
- 影響：如果 client 誤把 `wide`、`wide-cell`、`label` 判成 too large 或 timed out，或窗格根本沒更新，按鍵只會更快，AC-18 仍判通過。「最大、最密的合法答案也畫得動」就沒有被驗證。
- 建議方向：為每個情境指定一段必須出現的文字，例如 `chunks` 與 `informational` 的 `/introspection timed out`、`wide` 的 `runs 1000`、`label` 在 tab 4 的節點行。沒出現就算失敗或未驗證。
- 信心：high（缺少期望值）；medium（`chunks` 會逾時）。等級：**P1**

**2. AC-19 的 `late-answer`：r1 從未出現時，判準自動成立**
- 位置：`spec.en.md:165-166`、`traceability.md:225`（TR-65）、`run.py:185-204`
- 違反：vacuity rule。
- 證據：
  - 判準是「no captured screen shows r0 after one has shown r1」。如果 Down 沒生效、r1 的請求沒送出，或 Inspector 停在 r0，前提不成立，判準就通過。
  - `VACUOUS` 只在 r0 沒被請求時印出（`run.py:192,202`），沒有檢查 r1 是否被請求或畫出。
  - 字面上也有歧義：Down 之後、按 `5` 之前擷取的是 Dashboard，Sessions 表本來就同時顯示 r0 與 r1。判準沒寫「Inspector 顯示」，要靠讀者自己補。
- 影響：正是這個 epic 要修的「選了 B 卻停在 A」，可以在這條判準下通過。TR-39 的 pilot 測試補得到一部分，但 stage 8 這條本身判不出來。
- 建議方向：改成「Inspector 必須先顯示 `run r1` 與 `trace-of-r1`，之後 4.5 s 內不再出現 `run r0`」，r1 未出現算失敗。
- 信心：high。等級：**P1**

**3. AC-15／TR-84 用現有程式碼判定會失敗，而規格沒有說要補哪個相依**
- 位置：`spec.en.md:141-142,239`、`traceability.md:212`（TR-84）
- 違反：判準須能不靠解讀判定。
- 證據：
  - 判準是「Every third-party module that `cantus/tui/` imports is declared by the `tui` extra」。
  - `cantus/tui/widgets.py:23` 有 `from rich.text import Text`，但 `pyproject.toml:194-197` 的 `tui` extra 只有 `textual` 與 `httpx`。rich 是 Textual 的間接相依。
  - 契約清單第 12 項只提 anyio，三份規格文件都沒有提到 `rich` 套件。
- 影響：照字面，只做規格寫的事（宣告 anyio）會讓 TR-84 失敗。要通過就得加 `rich`，而這是契約清單沒列的變更，連帶 AC-16「name every item」也不完整。若把「declared」解讀成「間接裝得到」，anyio 也一樣裝得到，這條判準就失去意義。
- 信心：high。等級：**P1**

###### P2：stage 8 的 harness 與判準對不上

**4. `startup` 兩個情境的「6.5 s after that request began」量不到**
- 位置：`spec.en.md:159-161`、TR-62、`run.py:85,173,175-176`
- 證據：`start()` 固定睡 3 s 才返回，`since` 從 harness 發現請求時起算。`startup` 與 `startup-health` 的請求在那之前已經開始約 2–3 s，畫面實際約在請求開始後 9 s 才讀。
- 影響：約 8 s 才逾時的實作也會通過這兩個情境。TR-05 補得到預設值，但 AC-17 的數字沒被量到。server log 其實有請求時間戳可用。
- 信心：high。等級：P2

**5. 「every digit key」只量了兩個鍵**
- 位置：TR-62、`spec.en.md:151-153`、`run.py:120-129`
- 證據：`digits()` 只交替按該情境的 tab 鍵（`3`、`4` 或 `5`）與 `1`。`2` 從未被量過，其他鍵只在部分情境出現。
- 影響：TR-62 寫「every digit key and `q`」，照字面沒有證據。
- 信心：high。等級：P2

**6. AC-17 的 `refresh`、`highlight`、`select` 量 `q` 時沒有請求在途**
- 位置：`run.py:178-180`、AC-17
- 證據：註解寫「quit with a fresh slow request in flight」，程式只按了 `1`。這三個情境已先按 `p` 暫停，原本的請求也已在 5 s 逾時，所以 `q` 是在閒置時量的。
- 影響：真正有證據的是四個 `quit-` 情境。AC-17 那三個 `q` 數字會被誤讀成「請求在途時的 `q`」。
- 信心：high。等級：P2

**7. vacuity rule 沒涵蓋 `bad-token` 與 `real-server`**
- 位置：`spec.en.md:155-157`、`run.py:207-249`
- 證據：這兩個情境都不會印 `VACUOUS`。`bad-token` 本來就沒有請求，規則無法套用。`real_server()` 送兩次 `/tools/add` 時吞掉所有 `HTTPError`，也沒檢查請求是否真的抵達。
- 影響：由讀者自行判斷「未驗證」還是「失敗」。`real-server` 的風險較低，因為 `runs 2` 會抓到。
- 信心：high。等級：P2

**8. 「`control` did not pass」沒有定義**
- 位置：`spec.en.md:155`
- 證據：規格沒說 control 通過的條件。README 只寫 baseline 的讀數（`q` status 0、每次按鍵立即生效），harness 也聲明「Nothing is judged here」。
- 影響：control 若量到 0.9 s 或 1.1 s，整批算有效還是未驗證，要靠解讀。
- 信心：high。等級：P2

**9. `label` 沒在 baseline 跑過，而且預設執行會漏掉它**
- 位置：AC-18、TR-63、README:17、`run.py:292-295`
- 證據：baseline 跑的是 `label-small`，README 已公開原因。不帶名稱執行時 `label` 會被跳過；單獨指名時 `control` 又不在同一次執行裡，依規則就是未驗證。AC 與 TR 都沒說要把兩者一起指名。
- 影響：ticket 執行者容易漏跑，或得到依規則無效的結果。
- 信心：high。等級：P2

**10. harness 讀文字的功能沒有正向對照**
- 位置：`run.txt` 全檔、`run.py:32,131-138`
- 證據：baseline 每個情境的 `texts` 都是 `[]` 或 `not read`，`TEXTS` 從未命中過，也就沒證明它抓得到標題列通知或 Health 文字。另外它只印出命中片段（如 `tab 1: timed out`），分不出 `/introspection timed out` 與 `— /health timed out`，必須看保存的畫面。
- 影響：文字沒出現依規則算失敗，所以風險是誤判失敗，不是誤判通過。
- 信心：high。等級：P2

**11. 「keeps the captured screens」與 harness 不符**
- 位置：`spec.en.md:150-151`、`run.py:10-11,120-129,196-201`
- 證據：`late-answer` 迴圈裡的畫面與 `digits` 的畫面都沒有保存，前者只保存最後一張。`texts()` 保存的畫面和用來比對的畫面是兩次不同的擷取。
- 影響：AC-19 說「no captured screen shows…」，但判定所依據的那些畫面不在紀錄裡，事後無法複核。
- 信心：high。等級：P2

**12. 1 s 門檻沒有規定重跑與較慢機器怎麼判**
- 位置：`spec.en.md:150-153`、AC-17 至 AC-19
- 證據：判準看最慢的單次按鍵。baseline 已量到 0.77 s（`wide-cell`）與 0.65 s（`wide-inspector`）。規格只說較慢的機器「promised no number」，沒說在那種機器上超過 1 s 算失敗還是未驗證，也沒說單次超標能否重跑、以哪次為準。
- 影響：同一個 build 可能因機器或雜訊得到不同結論。
- 信心：medium。等級：P2

###### P2：測試層的判準

**13. TR-82 搜尋 token 的方式可能永遠搜不到**
- 位置：`traceability.md:201`、AC-14
- 證據：測試值包含「結尾是換行」的 token。traceback 以 repr 印區域變數，換行會變成 `\n` 兩個字元，照原字串搜尋必定找不到。TR-56 規定了要有 client frame 與對照組，TR-82 的 crash output 沒有這類規則。
- 影響：token 其實印出來了，測試仍會通過。應規定搜尋 token 的可列印片段，並比照 TR-56 要求對照。
- 信心：high。等級：P2

**14. TR-56 的對照只涵蓋四個當掉位置中的一個**
- 位置：`traceability.md:200`、`spec.en.md:131-134`
- 證據：對照只要求在「sending」時印出 token。連線、讀取、解碼三處沒有證據顯示未修正時會印。也沒說 `bearer` 與 `api-key` 是否各要一個對照。Textual 的 traceback 用 `locals_max_length=5`（`app.py:3290-3292`），容器會被截短，所以「沒看到 token」可能只是被截掉。
- 影響：那三處的通過可能不代表什麼。
- 信心：medium。等級：P2

**15. TR-71 沒有 vacuity 條件**
- 位置：`traceability.md:127`、AC-03
- 證據：判準只有「no request carries a `Cookie` header」，沒要求那 12 個答案是正常結果，也沒要求 cookie 是預設 cookie jar 會送回的。h11 的 header 上限是 100 KiB（`http11.py:45`），3000 個 `Set-Cookie` 每個超過約 34 bytes 就會變成協定錯誤，什麼都不會存。
- 影響：可能在請求全部失敗時通過。應要求結果為 ok，並以預設 client 會送 `Cookie` 作對照。
- 信心：medium。等級：P2

**16. TR-27、TR-28 沒有數量或觀察時間**
- 位置：`traceability.md:149-150`、AC-08
- 證據：「refreshes go on at their interval」與「ticks send nothing」都沒說看幾個 tick、允許多少誤差。TR-25 則有寫明 0.5 s。
- 影響：由寫測試的人決定，屬輕微。
- 信心：medium。等級：P2

**17. AC-12 的「less than 1 s each on the CI runner」沒有說明量法**
- 位置：`spec.en.md:120-122`、TR-51、TR-80、TR-81
- 證據：CI 是 `ubuntu-latest` × Python 3.10／3.11／3.12，而且 `pyproject.toml:243` 預設開啟 branch coverage。規格沒說單次或多次取最小值，也沒說是否含 coverage 的額外負擔。
- 影響：可能出現偶發的紅燈，數字本身是固定的。
- 信心：medium。等級：P2

###### P2：文件與基準

**18. AC-15 沒分清哪些由測試判、哪些由人判**
- 位置：`spec.en.md:140-142`、TR-57 至 TR-60
- 證據：AC-15 的「which `tests/docs/test_tui_page.py` checks」看起來涵蓋所有 lines and statements，TR-60 只說它比對引用的行。TR-58、TR-59 的陳述句（例如 `p` 讓清單不跳回、離開後 prompt 可能延遲）沒有逐字文字，也沒標明是 workflow.md 的 P row。
- 影響：可能沒人驗這些陳述，或測試寫成任意的子字串比對。
- 信心：high。等級：P2

**19. 有些期望值依賴尚未固定的 0.7.1 與未定的版號**
- 位置：`spec.en.md:8-10,143-146,211`；TR-19、TR-22、TR-48、TR-50、TR-55 等的「0.7.1 behaviour」
- 證據：0.7.1 還沒發佈（`pyproject.toml:7` 是 0.7.0，T-0042 未合入）。規格同時給了 baseline `e4d6957`，但沒說 0.7.1 若與它不同時以哪個為準。TR-50 直接用「the first 1000 lines of the 0.7.1 output」當期望值。AC-16 的 migration guide 終點版本也未定，已列為 open question。
- 影響：目前可用 `e4d6957` 判定。若 T-0042 動到 TUI 的文字，期望值會跟著變。加一句「0.7.1 指 `e4d6957` 的 `cantus/tui/`」就能解決。
- 信心：medium。等級：P2

##### 4. 本軸指定問題的回答

- **stage-8 protocol 是否在 baseline 跑過一次：** AC-17 跑過。AC-18 除了 `label` 都跑過（finding 9）。AC-19 跑過，四個 `quit-` 在 Python 3.13 與 3.10 都有。預期失敗的對照存在，而且確實失敗。
- **是否寫了 vacuity rule：** stage 8 有一條共用規則，但漏掉「沒畫出來」（finding 1）、「r1 沒出現」（finding 2）與兩個沒有請求可查的情境（finding 7）。AC-14 有自己的規則，只涵蓋 TR-56（findings 13、14）。
- **pass 條件依賴規格沒固定的值：** findings 3、8、12、16、17、19。

### Axis 3: Contract conflict (K2)

#### Epic 0005 stage 3 審查：Axis 3（Contract conflict）、Round 2

##### 1. Inputs read

Packet commit：checkout 的 HEAD 是 `refs/heads/specs/0005-tui-availability`，這個 ref 的內容是 `140614aadb57a91bf8feecb81027a0cc735b4b84`，與派工相符。我沒有 shell，所以沒有自己算 `prompt.md` 的 SHA-256，也沒有確認 working tree 乾淨，請 parent 核對。

| # | 檔案 | 狀態 |
|---|---|---|
| 1–3 | `spec.en.md`、`traceability.md`、`requirement.md` | read |
| 4–8 | `reports/tunnel-probe/README.md`、`reports/stage8-probe/` 的 `README.md`、`run.py`、`server.py`、`run.txt` | read |
| 9–10 | `AGENTS.md`（由 host 載入的全文）、`CONTEXT.md` | read |
| 11–13 | ADR-0018、ADR-0013、ADR-0003 | read |
| 14–15 | `docs/agents/review.md`、`docs/agents/workflow.md`（全文） | read |
| 16 | `.proj.specs/0002-serve-hardening/spec.en.md`（46–260 行，含 AC-10、AC-16、TUI 決策） | read |
| 17 | `.proj.specs/0002-serve-hardening/review/security-T-0041.md` | read |
| 18–22 | `cantus/tui/client.py`、`app.py`、`widgets.py`、`_text.py`、`cantus/serve/introspection.py` | read |
| 23–27 | `tests/tui/` 的 `test_client.py`、`test_app.py`、`test_failed_answers.py`、`test_malformed_data.py`，以及 `tests/docs/test_tui_page.py` | read |
| 28–29 | `docs/site/tui.md`、`pyproject.toml` | read |

額外讀取：
- repo 全文：`cantus/tui/__init__.py`、`tests/tui/test_server_values.py`、`tests/tui/test_cli_tui.py`、`tests/cli/test_exit_codes.py`、`tests/legacy/test_tui_source_bridge.py`、`docs/site/zh-tw/tui.md`、`docs/tui.md`、ADR-0015、ADR-0016、`docs/agents/runtime.md`、`language.md`、`issue-tracker.md`、T-0041 與 T-0042 票、`tunnel-probe/probe.py`。
- repo 部分內容或 grep：`cantus/cli.py`、`cantus/serve/security.py`、`tests/test_internal_paths_silent.py`、`docs/site/quickstart-desktop.md`、0002 的 `traceability.md`、`OPEN-QUESTIONS.md`、`CHANGELOG.md`、`.github/workflows/`、`tests/docs/`。
- 安裝的套件：Textual 8.2.8（`app.py`、`worker.py`、`widgets/_data_table.py`、METADATA）、httpx 0.29.0（`_models.py`、METADATA）、httpcore 1.0.9（METADATA）、anyio 4.16.0（METADATA）、h11（`_abnf.py`）。

`review/round-1.md` 在 checkout 裡，但它是先前的審查，不在 packet 清單內，我刻意沒有讀。

##### 2. Completion status

**complete**。30 個 packet 檔案都讀到了。以下是讀文件與原始碼的推論，沒有執行任何程式。

##### 3. Findings

沒有 P0。共 13 項：P1 1 項、P2 12 項。

**1. AC-15／TR-84 要求宣告 `rich`，contract surface 清單只寫 anyio**
- 位置：`spec.en.md:141-142`（AC-15）、`traceability.md:212`（TR-84），對 `spec.en.md:239`（contract item 12）、`spec.en.md:180-181`。
- 違反的要求：spec 內部一致；Charter item 2 與 AC-16／TR-61 要求 CHANGELOG 和 migration guide 列出每一項 contract 變更。
- 證據：
  - AC-15 說 `cantus/tui/` 匯入的每個 third-party module 都要由 `tui` extra 宣告。
  - `cantus/tui/widgets.py:23` 有 `from rich.text import Text`，而 `pyproject.toml:194-197` 的 `tui` extra 只有 `textual` 和 `httpx`。
  - contract item 12 只說「declares anyio, if the code imports it」，整份 spec 沒有提到 `rich`。
- 影響：TR-84 的檢查在 baseline 就會失敗，原因是 spec 沒預期到的。實作者只能加上清單沒有的相依宣告（release 紀錄因此漏項），或改寫 `DataTable[Text]` 的 import（T-0041 已把它列為 contract item）。
- 信心：high。等級：**P1**。

**2. `cantus.cli.main()` 的 exit code contract 被改變，spec 卻說 CLI module 不受影響**
- 位置：`spec.en.md:194`（「`run_tui` turns a crash into exit status 1, which leaves the CLI module alone」）、`spec.en.md:237-238`（item 11）、`traceability.md:90`。
- 衝突文件：`cantus/cli.py:504-506` 的 `main` docstring：「Returns the int exit code; raises `SystemExit` only when argparse decides to … Internal cantus errors map to exit 1」；`tests/cli/test_exit_codes.py:1-15` 也把 cantus 內部錯誤寫成 `main()` 回傳 1。
- 證據：`_cmd_tui`（`cli.py:489-498`）直接呼叫 `run_tui` 後 `return 0`，沒有攔 `SystemExit`。改完後 `main(["tui", …])` 遇到壞 token 或 crash 會 raise `SystemExit(1)`，不是回傳 1。
- 影響：process 的 exit status 正確，但 `main()` 已寫明的規則變成假話，與同一個 command 缺 extra 時（回傳 1）也不一致。contract item 11 只提 `run_tui`，沒有提 `main()`。
- 信心：high。等級：**P2**。

**3. crash 時 headless 測試收到的例外型別會變，contract surface 沒有列**
- 位置：`spec.en.md:192-194`、`spec.en.md:220-222`（item 3）、`spec.en.md:230-231`（item 7）、`traceability.md:199`（TR-55「as in 0.7.1」）。
- 證據：
  - Textual 8.2.8 的 worker 失敗時呼叫 `app._handle_exception(WorkerFailed(self._error))`（`worker.py:375-384`）。
  - `run_test()` 結束時會 `raise self._exception`（`app.py:2216-2218`）。
  - 0.7.1 在 message handler 或 timer 裡 await client，pilot 測試收到的是原本的 `RuntimeError` 或 `MemoryError`；改成 worker 後收到 `textual.worker.WorkerFailed`，原例外在 `.error`。
- 影響：spec 強調「same type」與「as in 0.7.1」，但這只對 return code 和印出的 traceback 成立。寫 `pytest.raises(RuntimeError)` 的 subclass 測試會壞，照 item 清單寫的 migration guide 不會提到。
- 信心：high（前提是照 item 7 使用 Textual worker，且 `exit_on_error` 用預設值）。等級：**P2**。

**4. 注入的 client 現在會被取消，contract surface 沒有列**
- 位置：`spec.en.md:209-242`，對 AC-09、AC-13（`spec.en.md:100`、`:126-127`）、TR-30、TR-53。
- 違反的要求：`CantusTUI(client=…)` 是公開的 constructor 參數，Charter item 2 要求記錄行為變更。
- 證據：
  - 0.7.1 的 app 不會主動取消 client 呼叫。新設計在換選取、cursor 換 run、列表變空、`q` 時都會取消 `workflow()`、`snapshot()` 或 `health()`。
  - 清單對注入 client 只說「must bring its own deadline」（241 行）。item 7 只提 subclass 看得到 worker。
- 影響：學生自寫的 client 如果用 `except BaseException` 吞掉 `CancelledError`，或在呼叫中途持有資源，行為會變，文件卻沒有說明。
- 信心：medium。等級：**P2**。

**5. 默默縮小 0002 AC-10／TR-64 的保證（400／403 要顯示 status 與 `detail`）**
- 位置：`spec.en.md:73-75`（AC-04）、`traceability.md:44-46`、TR-14、TR-17、TR-72，以及 contract item 1（`spec.en.md:215-217`）。
- 衝突文件：`.proj.specs/0002-serve-hardening/spec.en.md:127-128`「a 400 or 403 from the server shows its status and `detail` in the Health pane」；0002 `traceability.md:213`（TR-64）；`docs/site/tui.md:61`、`:65`。
- 證據：壓縮或超過 1 MiB 的 400／401／403／500 現在一律顯示固定文字，不帶 status 和原因。spec 引用 0002 AC-10 時（193–194 行）只說它「仍成立」的部分。contract item 1 只舉「404 for a trace」。Costs accepted（300–302 行）提到失去 status，但沒說這改寫了 0002 的 AC。
- 影響：行為本身合理，但這是未明說的 override，照 item 1 寫的 migration guide 會漏掉 `HTTP <status>: <detail>` 變成 `compressed response`／`response too large` 的情形。TR-59 也沒有把 `tui.md:65` 列進變成不完整的敘述。
- 信心：high（override 未明說）、medium（實際遇到的機率）。等級：**P2**。

**6. 「selection」的定義在 spec 與 traceability 互相衝突：同一列換欄**
- 位置：`spec.en.md:190-191`「any other cursor movement, including `move_cursor` called by a subclass, is a selection」和 item 5（`spec.en.md:226-227`），對 `traceability.md:20`「moving to another **row** … A click in another column of the row under the cursor … is not a selection」和 TR-75（`traceability.md:161`）。
- 證據：
  - Textual 的 cursor 是（row, column）。同一列換欄時 `cursor_coordinate` 會變，並照樣發出 `RowHighlighted`（`_data_table.py:1193-1204`、`:2694-2700`）。
  - 所以 `move_cursor(column=…)` 或點同一列另一欄，依 spec 是 selection（要送請求），依 TR-75 不是（不送）。
- 影響：只照 spec 的實作者會把每個 `RowHighlighted` 當成選取，違反 TR-75。另外 0.7.1 在這種點擊時會送 trace 請求，這項改變也不在 contract 清單。
- 信心：high。等級：**P2**。

**7. AC-09 的「no `(loading…)` is drawn」與 AC-10、TR-38、TR-41 衝突**
- 位置：`spec.en.md:101-103`，對 `spec.en.md:106-107`；`traceability.md:166`、`:170`；`spec.en.md:291-292`。
- 證據：AC-09 無條件地說 rebuild 後「one request is sent … and no `(loading…)` is drawn for it」。AC-10 說「by a selection **or a rebuild**」換成另一個 run 時要顯示 `(loading…)`。TR-33、TR-37 都限定在 run 沒變的情況，AC-09 的句子沒有這個限定。
- 影響：第一次載入，或選取的 run 消失時，兩條 AC 的字面要求互斥，得靠 traceability 判斷。
- 信心：medium（「for it」可以讀成同一個 run）。等級：**P2**。

**8. AC-07 要求 `r` 之後 `Down` 也要有效，但 traceability 沒有這個要求**
- 位置：`spec.en.md:89-90`「after `r` **and** after a cursor move `Down` also moves the cursor」，對 `traceability.md:144`（TR-23「as TR-22 for the keys」）、`:142`（TR-22 只列 `1`–`5`、`p`、`q`）、`:145`（只有 TR-24 有 `Down`，且限 cursor move 之後）。
- 違反的要求：`traceability.md:3-7`，matrix 是單一真相來源，spec 由它派生，不一致時要先修 matrix。
- 影響：照 TR 寫的 test plan 會漏掉 `r` 期間的 `Down`，而 AC-07 的括號宣稱 TR-22–24 已涵蓋。
- 信心：high。等級：**P2**。

**9. 「Unusable token」的範圍與規定的錯誤訊息不符，也擋掉目前能用的 token**
- 位置：`traceability.md:26`（頭或尾有空白也算）、`:86`（訊息「holds a character that cannot be sent in an HTTP header」）、`:201`（TR-82）；`spec.en.md:220-222`。
- 證據：
  - bearer 且空白在開頭時，header 是 `Bearer  abc`。h11 的 `field_content` 允許中間有多個空白（`_abnf.py:57`），所以送得出去。
  - server 端會對 bearer 值做 `.strip()`（`cantus/serve/security.py:107`）。只要 server 的 token 是 `abc`，0.7.1 的 TUI 可以成功認證。
- 影響：這種設定升級後會直接結束，而且訊息說「不能送」並不正確。contract item 3 沒說明有原本能用的值被拒。尾端空白和 api-key 的頭尾空白確實送不出去，沒有這個問題。
- 信心：medium（由原始碼推論，未執行）。等級：**P2**。

**10. AC-16 與「版本在發版時才決定」的順序衝突**
- 位置：`spec.en.md:143-146`（guide「from 0.7.1 to the release that carries this epic」、「the epic does not close without them」），對 `spec.en.md:9-10`、`requirement.md:81-84`（使用者在 release time 決定版本）。
- 證據：現有慣例的 migration 檔名帶目標版本，例如 `docs/migrations/MIGRATION_v0.6.0_to_v0.7.0.md`，程式和文件會用固定 URL 連到它。
- 影響：版本未定前，guide 的檔名與標題無法定案，AC-16 的票和 epic close-out 會等到發版準備才能完成。stage 4 需要說明用暫名，或把這張票排到版本決定之後。
- 信心：medium。等級：**P2**。

**11. Deadline 的起點與 D2 不同，沒有列入「departs from requirement.md」**
- 位置：`traceability.md:14`（「from the call until the last byte …, including connecting」），對 `requirement.md:41-42`（D2「from sending to the last byte」）；`spec.en.md:290-292` 的 departures 清單。
- 影響：連線慢的 tunnel 可用的時間比 D2 字面上短。可能只是用詞差異，但 spec 自稱已列出所有偏離。
- 信心：low。等級：**P2**。

**12. 「seam」的用法與 `CONTEXT.md` 的定義不同**
- 位置：`spec.en.md:248-252`（Testing Decisions「Seams, highest first」、「one new seam, a loopback HTTP server」）、`:280-286`；`traceability.md:5-6`、`:94`（「seam S4, a small HTTP server in the test」）。
- 衝突文件：`CONTEXT.md:28-33` 把 Seam 定義為「where the framework lets student code replace one behaviour of the harness, shipped with a default implementation」；`docs/adr/0015-seams-with-mainstream-defaults.md:16-21`（狀態 proposed）同義。
- 證據：S4 是測試用的 server，S1、S5、S7 是文字與 exit status，都不是學生可替換的 harness 行為。緩解因素：`AGENTS.md` 和 `workflow.md` 的 pipeline 段落也用「seam」指測試接點，所以這是專案本來就有的雙重用法，traceability §1 的名詞表沒有註明。
- 影響：Charter 把「seam interfaces」列為 contract surface，讀者可能誤以為 S1–S9 是新增的 harness seam。
- 信心：medium。等級：**P2**。

**13. Stage 8 紀錄欄位比 ADR-0018 要求的少，明說的 departure 不含這點**
- 位置：`spec.en.md:150-153`（「The record names the commit, the machine and the versions, and keeps the captured screens」），對 `docs/adr/0018-stage-8-runs-the-real-process.md:25`（command line、server URL、auth settings、按過的鍵）、`:42-45`、`:74-78`（`cantus.__file__`、OS、source tree 不可匯入）；`spec.en.md:260-262` 的 departure 只談 stub server。
- 證據：harness 實際會印出 `cantus.__file__` 和 OS（`run.py:255-256`），所以多半只是文字沒寫全。
- 影響：只照 AC 段落寫紀錄，可能缺 ADR 規定的證據欄位。
- 信心：low。等級：**P2**。

###### 檢查過、沒有發現衝突的部分

- **ADR-0018**：用 stub server 的偏離有明說（`spec.en.md:260-262`）。
- **ADR-0013**：release gate 有引用，沒有牴觸。
- **ADR-0003**：TR-60 說 page runner 與 `docs/api/` 不含 tui 頁，與 `tests/docs/pages.py:28-42` 和 `docs/api/` 的搜尋結果相符。
- **T-0041 的 C8**：更正有明說（`spec.en.md:314`）。
- **0002 AC-10**：`format_*` 回傳 `str`、繪製時的例外留在該 pane，兩點都維持。
- **`language.md`**：zh-TW spec 在審查通過後才產生，目前沒有這個檔案不算違規。
- **數字與對照**：1,000,000、499,000、31,000 的 hidden 數、49 pairs、9 個 server、tunnel 量測值，以及各 AC 括號內的 TR 範圍與 §4 表格，彼此一致。
- **既有測試**：`test_malformed_data.py` 裡依賴 item 6 的 cursor 斷言確實是兩個（239、247 行）。

### Axis 4: Red team (R2)

#### Epic 0005 對抗性審查 — 軸 4（Red team），第 2 輪

- Packet commit：`140614aadb57a91bf8feecb81027a0cc735b4b84`（checkout 由 parent 提供；我沒有 shell，未自行核對 HEAD 或 prompt 的 SHA-256）
- 根目錄：`<repo>`
- 方法：只讀 spec 與原始碼推論，沒有執行任何程式。標為「推估」的時間或記憶體數字都沒有量測。

##### 1. Inputs read

| # | 狀態 |
|---|---|
| 1–8 | read |
| 9 `AGENTS.md` | read（由同一 checkout 自動載入的內容，未另外開檔） |
| 10–15 | read |
| 16 `0002/spec.en.md` | read（以搜尋讀取 AC-10、AC-16 與 TUI 決定及其前後文，未讀全文） |
| 17–29 | read |

額外讀取：`docs/agents/runtime.md`、`cantus/tui/__init__.py`、`cantus/cli.py`（`run_tui` 呼叫處）。
安裝的原始碼（各讀相關段落）：
- httpx 0.29.0：`_client.py`、`_urls.py`、`_urlparse.py`、`_config.py`、`_models.py`、`_exceptions.py`、`_transports/default.py`
- httpcore 1.0.9：`_async/http_proxy.py`、`connection_pool.py`、`connection.py`、`http11.py`、`_backends/anyio.py`、`_trace.py`、`_synchronization.py`
- anyio（版本未能確認）：`streams/tls.py`、`_backends/_asyncio.py` 的 `SocketStream`
- Textual 8.2.8（版本依 dispatch）：`app.py`、`worker.py`、`worker_manager.py`、`widgets/_data_table.py`
- CPython 3.13.11：`http/cookiejar.py`

資料夾裡有 `review/round-1.md`，我沒有開啟。自動載入的記憶內容沒有當作證據。

##### 2. Completion status

`complete`

##### 3. Findings

共 10 項：P0 0、P1 4、P2 6。

###### F1（P1，信心 high）一個 302 回應就能結束整個 TUI
- **位置**：spec Implementation Decisions「Errors are not caught more widely than in 0.7.1」；AC-14；TR-55；對照 `cantus/tui/client.py:104-108`。
- **違反**：Solution「`cantus tui` stays usable whatever a server does…」；Trust boundary 說 server 控制 headers，要保護的包含鍵盤。
- **證據**：
  - 即使 `follow_redirects=False`，httpx 仍會先建立 redirect request（`_client.py:1701-1711`）。
  - `Location: about:blank` 有 scheme、沒有 host，會走 `url.copy_with(host=…)`（`_client.py:532-533`）。這行在 `try` 之外，`validate_path` 因此丟出 `InvalidURL`（`_urlparse.py:429-433`）。
  - 接近 65,536 字元的相對 `Location` 也會在 `join` 後丟出 `InvalidURL: URL too long`（`_urls.py:366`、`_urlparse.py:218`）。
  - `InvalidURL` 繼承 `Exception`，不是 `HTTPError`（`_exceptions.py:271`），所以 `_get` 接不到。
  - 現有的 307 測試沒有 `Location` header（`tests/tui/test_client.py:181`），traceability 也沒有 redirect 的列。
- **影響**：
  - server、proxy 或 tunnel 用一個很短的合法回應，就能在啟動或任何一次輪詢時結束 TUI。照 spec 實作後，這會變成「exit status 1」的規格行為。
  - 同樣的回應用在 trace 時，會被 `workflow()` 當成 `INVALID_RUN_ID`，顯示 `?`，原因是錯的。
  - 這是 0.7.1 既有的行為，但 spec 明文保留了它，等於把一條已知的遠端結束路徑歸為「unforeseen」。D7 的理由只針對 `MemoryError`。
- **建議**：把 client 送出請求後的 `httpx.InvalidURL` 當成失敗的回應，並加一列 `Location` 為 `about:blank` 與超長相對路徑的測試。

###### F2（P1，信心 high）建立 client 時當掉，仍會印出 token
- **位置**：AC-14；TR-56；TR-82；Implementation Decisions「Secrets」。
- **違反**：Solution「neither that nor a crash prints it」；M8；TR-56 只列 connecting、sending、reading、decoding 四個時機。
- **證據**：
  - `IntrospectionClient.__init__` 把含 token 的 mapping 傳給 `httpx.AsyncClient(headers=…)`（`client.py:98-102`）。
  - `AsyncClient.__init__` 與 `BaseClient.__init__` 的 frame 都有區域變數 `headers`（`_client.py:1353-1388`、`189-222`）。
  - 建構子有幾條常見的失敗路徑，token 本身完全合法：
    - `ALL_PROXY=socks5://…` 但沒裝 socksio，丟 `ImportError`（`_transports/default.py:331-338`）。
    - 不支援的 proxy scheme，丟 `ValueError`（`_config.py:214`）。
    - `--url` 格式錯誤，丟 `InvalidURL`。
  - client 在 `on_mount` 建立（`app.py:143-145`），Textual 以 `show_locals=True` 印出 traceback（`app.py:3290-3292`）。
- **影響**：設了 SOCKS proxy 的學生一啟動就會看到自己的 token，貼出錯誤訊息求助就外洩。這是設定錯誤就會發生的路徑，比 TR-56 的 `MemoryError` 更常見。「An exception that leaves the client…」可以解讀成包含建構子，但沒有任何 AC 或列會驗證它。
- **建議**：TR-56 加上「建立 client」這個時機，至少測 `ALL_PROXY=socks5://` 與壞 URL。

###### F3（P1，信心：機制 high、實際頻率 medium）經 HTTP proxy 連 `https` 時，取消與逾時會永久漏掉連線
- **位置**：AC-02；AC-13；TR-54；TR-68；spec「a new selection replaces it」（M2）。
- **違反**：AC-13「closes the connection within 1 s」；User Story 1、2。
- **證據**：
  - CONNECT 得到 200 後，內層 `HTTP11Connection` 的狀態是 `ACTIVE`，沒有人關閉那個 CONNECT 回應（`http_proxy.py:288-317`）。
  - 接著 `start_tls` 若被取消，`except Exception` 接不到 `CancelledError`，socket 沒關（`_backends/anyio.py:77-79`）。即使是一般逾時，stream 關了，狀態仍是 `ACTIVE`。
  - 連線池只移除 closed、expired 或 idle 的連線（`connection_pool.py:284-299`），所以這條連線永遠佔一個位子。
  - 上限是 100（`httpx/_config.py:247`）。滿了之後，新請求只能在池裡等到期限。
  - TR-68 只檢查回傳值；TR-54 的 TLS 情境沒有寫經過 proxy。
- **影響**：
  - 在握手期間用方向鍵快速瀏覽 Sessions，每次取消漏一條，累積約 100 次後，所有請求都顯示 `unreachable`，要重開 TUI 才恢復。
  - proxy 答應 CONNECT 但後端不回握手時，每次 refresh 漏兩條，推估約 8 分鐘用完。之後 server 恢復，TUI 仍說連不到。
  - 0.7.1 只有逾時會漏；這個 epic 新增的「每次選取都取消」讓一般操作也會觸發。
- **建議**：TR-54 與 TR-68 加上經 proxy 的情境，並斷言「連續超過 100 次取消或逾時後，正常的 server 仍能成功」，也斷言 proxy 看到連線關閉。

###### F4（P1，信心：放大倍數 high、凍結秒數 medium）「畫一次的值不會超過 1 MiB」不成立，最多放大約 4 倍，而且有些值畫兩次
- **位置**：Implementation Decisions「Products. A value that is drawn once cannot exceed the body limit」；TR-52；TR-63 `wide-cell`；Known limits；Out of Scope（E9）。
- **違反**：M4「Against any server within D2–D5, a key press takes effect within 1 s」。
- **證據**：
  - DEL（0x7F）在 JSON 字串裡可以直接放，佔 1 byte。它屬於 `Cc`，`_shown` 會變成 `\x7f` 四個字元（`_text.py:40-46`）。
  - `gated_routes` 裡的數字 `1e15`（含逗號 5 bytes）會畫成 `1000000000000000.0, `（20 個字元），同樣是 4 倍，而且 routes 沒有數量上限（`widgets.py:410-411`）。
  - `auth_mode` 同時畫在 Permissions 與 Health（`widgets.py:404`、`471`）；`source` 同時畫在 Sessions 與 Inspector 標頭（`widgets.py:254`、`170`）。
  - stage-8 的 `wide-cell` 只用 `s`，基準已經是最慢 0.77 秒（`run.txt:50`），離 1 秒門檻很近。E9 與 E10 的量測也都沒有放大。
- **影響**：約 1 MiB 的 DEL 會產生約 4 MB 文字，畫兩次就是約 8 MB。依 `wide-cell` 與 `label-small` 的量測推估，凍結約 2–3 秒，而且每 2 秒輪詢一次。Known limits 估的約 1 GB 也可能變成約 4 GB。九個 stage-8 server 都測不到，AC-18 會通過但目標沒達到。
- **建議**：
  - 改寫那句話，並在 `wide-cell` 或新情境改用 DEL。
  - 若要加上限，限制「一個窗格畫出的總字元數」比限制單一值更符合 E9 的決定。

###### F5（P2，信心：parse 會執行 high、耗時 low）拒收 cookie 不等於不解析，`Set-Cookie2` 可能卡住事件迴圈
- **位置**：AC-03「It keeps no cookies」；TR-71；Implementation Decisions「The client's cookie store refuses every cookie」。
- **證據**：
  - httpx 收到 headers 後、把回應交回呼叫端之前，就呼叫 `extract_cookies`（`_client.py:1737`），早於 spec 的任何檢查。
  - 只要同時有 `Set-Cookie`，且 policy 的 `netscape` 沒關，`make_cookies` 就會解析 `Set-Cookie2`（`cookiejar.py:1611-1619`）。
  - `split_header_words` 每讀一個 token 就複製剩下的整串（`cookiejar.py:340-342`、`398-429`），是平方成長。
  - header 緩衝約可到 100 KB 以上（`http11.py:45`）。只拒絕網域的 policy 不會跳過解析。
- **影響**：推估每個回應同步卡住約 0.5–1 秒，不受 5 秒期限中斷。TR-71 的 3000 個 `Set-Cookie` 測不到。
- **建議**：policy 同時設 `netscape=False` 與 `rfc2965=False`，這樣會提早離開、完全不解析。

###### F6（P2，信心 high）當掉時會印出 `--url` 裡的帳號密碼
- **位置**：AC-14；TR-56（要求輸出含 `cantus/tui/client.py` 的 frame 與區域變數）。
- **證據**：區域變數一定有 `self`，而 `__repr__` 直接印出 `_base_url`（`client.py:147-152`）。httpx 支援 URL 裡的 userinfo 作為 Basic auth。
- **影響**：用 `--url https://user:pass@host`（例如前面有 Basic auth 的 proxy）的人，當掉時會印出密碼。spec 只保護環境變數裡的 token，也沒有說明這個限制。
- **建議**：`__repr__` 遮掉 userinfo，或在頁面說明不要把密碼放在 URL。

###### F7（P2，信心 high）連線中斷時，Inspector 說這個 run「沒有紀錄的步驟」
- **位置**：traceability §2.2「not connected, or the connection broke」；AC-06；TR-21。
- **違反**：Solution「Health and the Inspector say what went wrong in their own words」；trust boundary 要保護「which run the user believes they are reading」。
- **證據**：這一格的文字是 `(no recorded steps for this run)`，與真正的 404 相同。
- **影響**：
  - proxy 或 server 只要在 trace 的 body 中途斷線，就能讓使用者以為某個 run 沒做任何事，而 Health 仍顯示正常。
  - 快速移動游標時每列開一條連線，若 tunnel 因此拒絕連線，honest server 也會出現同樣的誤導。
  - 這是 0.7.1 的文字，屬有意保留；但其他失敗現在都有自己的文字，剩下這句更容易被當真。
- **建議**：Inspector 改說 `unreachable`，或在頁面寫明這句話有兩種意思。

###### F8（P2，信心 medium）直接使用匯出的窗格，或改掉邊框的子類別，列表會無聲截斷
- **位置**：AC-11；§2.3；Contract surface 9、10。
- **證據**：
  - 表格的剩餘數量只寫在上邊框的標題，沒有列通知。
  - 目前邊框只在 `CantusTUI.CSS` 以 id 設定（`app.py:88-93`）；spec 沒說新邊框放在 app 還是 widget。
  - `SessionsPane`、`ToolsPane`、`QueuePane` 都在 `__all__`。
- **影響**：
  - 學生把窗格放進自己的 App，或把邊框設為 none，就只看到 1000 列，沒有任何提示。
  - 學生自己設的 `border_title`，也可能在每次更新時被改回固定標題。
- **建議**：邊框寫在 widget 的 `DEFAULT_CSS`，並在 migration guide 寫明標題由窗格管理。

###### F9（P2，信心 low）子類別取消 Inspector 請求後，`(loading…)` 的收場沒有定義
- **位置**：AC-08；TR-26（只涵蓋 refresh）；TR-34；Contract surface 7。
- **證據**：spec 說 `workers.cancel_all()` 會結束這些 worker，但只規定 refresh 的 slot 會釋放。Inspector 的規則是「同一個 run 還在途中就不再送」。
- **影響**：
  - 暫停時取消，畫面會一直停在 `(loading…)`。
  - 實作若用變數記住「在途中的 run id」而沒有在取消時清除，該 run 就永遠不會再載入。
- **建議**：TR-26 加上 Inspector 請求被 `cancel_all()` 取消後，下一次 refresh、Enter 或 `r` 會重新送出。

###### F10（P2，信心 medium）chunk extension 讓 server 送出遠超過 20 MB，仍不觸發大小上限
- **位置**：AC-03「a server offering 100 MB cannot send 20 MB of it」；§1 Body limit「counted without chunk framing」；TR-12。
- **證據**：上限只算 body。每個 1 byte 的 chunk 可以帶接近 100 KB 的 extension（`http11.py:45` 的單一事件上限），所以很少的 body 就能帶大量流量。`informational` 的無限 100 Continue 也屬同一類。
- **影響**：只受 5 秒期限限制，每次輪詢都能耗用頻寬。記憶體仍有界，是意外但影響小的後果。
- **建議**：把 AC-03 的句子限定為 body，並在 Known limits 記一筆 framing 不計。

##### 看過、判定為有意或已記錄的後果（不列 finding）
- 忙碌的 server 或大量呼叫 Tool 的人，會讓被選的 run 被擠掉、游標跳回第一列（Costs accepted）。
- 能呼叫 Tool 的人可以讓自己的 run 的 trace 過大而無法檢視（Trust boundary）。
- 每次移動游標開關一條連線、沒有 debounce（M2）。
- DNS 查詢延後結束（S8）。
- 注入的 client 沒有期限時，refresh 會一直等。
