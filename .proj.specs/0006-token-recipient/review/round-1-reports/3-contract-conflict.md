# Epic 0006 規格審查：第 3 軸（Contract conflict），第 1 輪

## 1. Inputs read

版本證據：這個 worktree 的 `HEAD` 指向 `refs/heads/specs/0006-token-recipient`，該 ref 是 `5831c3bc12d73d7ccc68b7ee4e9600c18459c65b`，與派工訊息一致。我只有讀檔工具，**沒有**自己計算 `prompt.md` 的 SHA-256，也沒有自己確認工作目錄乾淨；這兩項請 parent 核對。

| # | 檔案 | 狀態 |
|---|---|---|
| 1 | `spec.en.md` | read |
| 2 | `traceability.md` | read |
| 3 | `requirement.md` | read |
| 4 | `docs/adr/0019-no-token-over-http-by-default.md` | read |
| 5 | `reports/probe/README.md` | read |
| 6 | `reports/probe/probe.py` | read |
| 7 | `reports/probe/baseline.txt`、`prototype.txt` | read |
| 8 | `AGENTS.md` | read（由 session 載入全文） |
| 9 | `CONTEXT.md` | read |
| 10 | ADR-0018、ADR-0013、ADR-0002 | read |
| 11 | `docs/agents/review.md` | read |
| 12 | `docs/agents/workflow.md` | read（全文） |
| 13 | `.proj.specs/_reports/committee-2026-12-29-epic-0006/README.md` | read |
| 14 | `OPEN-QUESTIONS.md` 的 OQ-026 到 OQ-028 | read（1085 行到檔尾） |
| 15 | `cantus/tui/client.py`、`_tls.py`、`_text.py`、`__init__.py` | read |
| 16 | `cantus/tui/app.py`、`widgets.py` | read |
| 17 | `cantus/cli.py`、`cantus/serve/_guard.py` | read |
| 18 | `tests/tui/test_no_secret.py`、`test_crash.py`、`leaks.py` | read |
| 19 | `docs/site/tui.md`、`pyproject.toml` | read |

另外讀了：
- 本 epic：`reports/probe/run-linux.sh`、`reports/probe/prototype.diff`（只當可行性證據）、第二個委員會的 `round-1/prompt.md`。
- 其他規格與票：`0005-tui-availability/spec.en.md`（95 到 318 行）；它的 `traceability.md`、`requirement.md`、`review/chain-analysis.md` 只看 grep 命中的行；T-0077、T-0079。
- 文件：`docs/agents/runtime.md`、`language.md`、`domain.md`；`docs/site/quickstart-desktop.md`（85 到 199 行）；`docs/site/protocols/serve.md`（184 到 191 行）。
- CI：`.github/workflows/cross-platform-install.yml`。
- 套件原始碼：httpx 0.29.0 的 `_urlparse.py`（全文）與 `_models.py`（兩行）；textual 8.2.8 的 `app.py`（panic 與當機報告相關片段）。

## 2. Completion status

**complete**。凍結 prompt 列出的檔案都讀到了。有一份被引用的紀錄不在這個 commit 裡，但它不在必讀清單上，見 F13。

## 3. Findings

共 20 項：P0 0 項、P1 6 項、P2 14 項。沒有找到與 ADR-0002、ADR-0013 的牴觸。Charter 要求的「完整流程、CHANGELOG 與 migration guide」由 AC-14 涵蓋。

### P1

**F1. TR-70 要刪掉的 `NO_PROXY` 建議，同一頁的 `curl` 指令仍然需要**
- 位置：`traceability.md:133`（TR-70）、`:134`（TR-71），AC-10。
- 違反的要求：審查對象不得與現有公開文件互相矛盾；epic 目標是 token 不送到 proxy（`requirement.md:9`）。
- 證據：
  - TR-70 要求 TUI 頁「no advice to set `NO_PROXY` for a server on this machine」，沒有例外。
  - `docs/site/tui.md:131` 教讀者用 `curl` 帶 token 去打 `http://127.0.0.1:8765/introspection`，並寫明「`curl` uses a proxy from your environment as well, so with an `http://` URL set `NO_PROXY` first」。這個 epic 不會改變 `curl` 的行為。
  - TR-71 要求 serve 頁關於 proxy 與 `localhost` 的句子「agree with 3.1」。但 `docs/site/protocols/serve.md:188` 講的是 `curl`：它會把 token 送到 proxy，macOS 上還會先試 `[::1]`，與 3.1 相反。
- 影響：照字面做，會刪掉仍然必要的安全指引，讀者照頁面操作會把 token 交給 proxy。
- 建議方向：把 TR-70、TR-71 限定為「關於 `cantus tui` 與 `IntrospectionClient` 的句子」，並明列 `curl` 的句子要保留。
- 信心：high。**P1**

**F2. TR-28 與「another computer」的定義、ADR-0019、AC-03、AC-04 互斥**
- 位置：`traceability.md:83`（TR-28）對 `:13`、`:75`；`spec.en.md:72-73`；`docs/adr/0019-…:14-15`。
- 違反的要求：同一輸入只能有一個期望結果。
- 證據：
  - 定義寫「Every other host is **another computer**」，ADR-0019 也寫「every host but `localhost` and a loopback IP literal」。`http://` 沒有主機時，httpx 解析出的 host 是空字串，既不是 `localhost` 也不是 loopback，所以有 token、沒有 flag 時應該是 PLAIN（AC-03）。
  - TR-28 卻要求 flag「either」時 client 照樣做得出來，並顯示 `down (server unreachable)`。
  - TR-28 指向 AC-04，但 AC-04 列出的四種「PLAIN 不會出現」的情況（有 flag、沒有 token、`https`、本機）都不包含它。
  - `prototype.diff` 的 `_no_plain` 對空 host 也會給 PLAIN（讀碼，未執行）。
- 影響：實作者照定義做就違反 TR-28，照 TR-28 做就違反定義與 ADR。
- 信心：high。**P1**

**F3. TR-37 的「1 個字元的 token、報告裡沒有 token」與 TR-47 互斥**
- 位置：`traceability.md:96`（TR-37）對 `:113`（TR-47）、`:111`（TR-51）；`spec.en.md:75`（AC-06）對 `:78`（AC-08）。
- 違反的要求：列與列不得互斥。
- 證據：TR-37 要求對「tokens of 1 and of 32 characters」，報告「no token」；AC-06 寫「prints no token」。TR-47 與 AC-08 要求原始碼行、檔名與 TUI 自己的字不變，「also when the token is such a word」。任何報告都含有原始碼行，所以 1 個字元的 token 必然出現在報告裡。`requirement.md:40` 的 D7 有加限定（「no report … has it **from the client**」），traceability 與 AC-06 把限定拿掉了。
- 影響：照字面沒有任何實作能通過。做測試的人只能自己改判準。
- 建議方向：把 D7 的「from the client」帶回 TR-37 與 AC-06，並說明 1 個字元時怎麼判斷。
- 信心：high。**P1**

**F4. AC-15 的有效條件「every case ran」與 probe 自己的紀錄衝突，macOS 永遠無法成立**
- 位置：`spec.en.md:86-87`（AC-15）、`traceability.md:137`（TR-74），對 `reports/probe/README.md:15-17`、`probe.py:167`、`:216`、`:245-261`。
- 違反的要求：審查對象之間不得矛盾；`workflow.md:65-69` 的 vacuity 規則。
- 證據：
  - AC-15 要「every case of `probe.py`」在 macOS 與 Linux 都通過，而且「a run counts only when … every case ran … Otherwise the result is not verified」。
  - README 記錄 macOS 只跑 39 個案例，Linux 才是 49 個。`127.8.9.10`、另一個使用者帳號與八個 `--remote` 案例，在 macOS 上由程式碼直接排除。
- 影響：照字面，每一次 macOS 執行都算 not verified，AC-15 關不掉。
- 建議方向：寫明每個平台應該跑的案例數或清單。
- 信心：high。**P1**

**F5. Stage 8 偏離 ADR-0018，但 spec 沒有明說**
- 位置：`spec.en.md:86-87`（AC-15）、`reports/probe/README.md:7`、`probe.py:104-105`；對 `docs/adr/0018-…:25`。
- 違反的要求：`review.md:82-84`「A spec that overrides an ADR is allowed, but it must say so explicitly」；`domain.md:49-53`。
- 證據：
  - ADR-0018 的表要求 `cantus tui` 對著「that server process」執行，也就是真的 `cantus serve`（`:24-25`）。
  - 這個 epic 的 harness 用自己行程裡的假 server 與假 proxy。它也不執行 `cantus` 指令，而是 `python -I -c "from cantus.cli import main; …"`。
  - 本 epic 的 `spec.en.md`、`traceability.md`、`requirement.md` 與 probe README 都沒有出現「ADR-0018」。
  - 前例：epic 0005 的 spec 第 260-262 行寫明「**This departs from ADR-0018**」，並且另外跑一次真的 `cantus serve`。
- 影響：無聲地覆寫 ADR。也沒有任何列要求拿修改後的 TUI 對真的 `cantus serve` 跑一次 `bearer` 與 `api-key`。
- 信心：high。**P1**

**F6. requirement 承諾讀者會在 TUI 頁與 guide 看到每一項殘餘風險，traceability 只承接了 K4**
- 位置：`requirement.md:54-63` 對 `traceability.md:133`（TR-70）、`:135`（TR-72）、`:142-153`（第 4 節）；`spec.en.md:80-81`（AC-10）。
- 違反的要求：requirement 寫「A reader learns of each on the TUI page and in the guide for 0.7.3」；`review.md:164-167` 要求例外記錄寫明「where a reader of the product learns of it」。
- 證據：
  - TR-70 只列 K4 與「遮蔽了什麼、沒遮什麼」。TR-72 只要求第 4 節的十項變更。
  - 下列風險沒有任何列要求寫到頁面上：`127.0.0.1` 還沒接受過連線時，`[::1]` 會收到 token（K3/J2 殘餘）；加了 flag 後，沒有 `@host` 的登入資訊會送到以使用者名稱為名的主機（J6 殘餘）；`--url` 裡沒有 token 陪同的登入資訊，仍以 `http://` 送出。
  - 第 4 節第 7 項只說 `localhost` 的順序與反向情形，沒說 `[::1]` 上的程式會拿到 token。
- 影響：全部 AC 通過之後，使用者接受這些風險時依據的「讀者會知道」仍可能不成立。
- 信心：medium-high。**P1**

### P2

**F7. flag 的說明文字沒有照委員會決議開頭**
- 位置：`traceability.md:29` 對 `requirement.md:74`（Q1）與委員會 README 第 7 行。
- 違反的要求：Q1 決議：「The help begins with "not needed for this computer"」、「說明第一句寫『連本機不需要』」。
- 證據：定稿文字第一句是「Send the token over http:// to another computer.」，「Not needed for a server on this computer.」是第二句。
- 影響：精確文字與決議不一致，之後會分不清哪一個有效。
- 信心：high。**P2**

**F8. TR-73 漏了 J9**
- 位置：`traceability.md:136` 對 `requirement.md:65`。
- 違反的要求：requirement 列出要重讀的舊條件是 K5、J6、J7、**J9**（「what a trace says: a masked value only」）。
- 證據：TR-73 只寫 OQ-026 的 K5 與 OQ-028 的 J6、J7。OQ-028 的 J9 重開條件含「what a trace says changes」（`OPEN-QUESTIONS.md:1363`），而 TR-40 會改變 Inspector 的步驟文字。
- 影響：close-out 或發版時漏讀一項已觸發的條件。
- 信心：high。**P2**

**F9. AC-11、AC-12 寫「raises `ValueError`」，第 2.2 節對 `run_tui` 與 `CantusTUI` 的規定不同**
- 位置：`spec.en.md:82-83`、`traceability.md:123`（TR-61），對 `traceability.md:33`；現行契約 `cantus/tui/__init__.py:56-62`。
- 違反的要求：公開介面的失敗方式要一致。
- 證據：2.2 規定只有 client 的建構式丟 `ValueError`；`run_tui` 是一行 stderr 加 `SystemExit(1)`；`CantusTUI` 是 status 1 加當機報告。AC-11 不分入口。現行 `run_tui` 對錯誤的 `poll_interval` 丟 `ValueError`，錯誤的 `auth_mode` 卻會變成 `SystemExit`。BOOL 也有同樣的問題。
- 影響：測試計畫可能寫出互相矛盾的斷言；`run_tui` 的 docstring 也需要改，但沒有列提到。
- 信心：high（措辭衝突）、medium（影響）。**P2**

**F10. 推翻 epic 0005 的當機報告契約，沒有指名**
- 位置：`spec.en.md:59`、`:76`、`:100`；對 `.proj.specs/0005-tui-availability/spec.en.md:130-134`（AC-14）、`traceability.md:200`（TR-56）、`tests/tui/test_crash.py:156`。
- 違反的要求：覆寫既有契約要明說。
- 證據：0005 的 AC-14 規定，只有輸出含 `cantus/tui/client.py` 的 frame「with local variables」時，那次執行才算數。0006 規定報告「no variables at all」。spec 只說「Tests of 0.7.2 that want variables … are changed」，沒有說 0005 的 AC-14 與 TR-56 因此失效。
- 影響：舊的有效性規則失去依據，之後對照 0005 的人會誤判為退化。
- 信心：high。**P2**

**F11. client 保存 token，與目前寫明的契約「never stored on the client」相反，沒有列要求更新**
- 位置：`spec.en.md:57`、`requirement.md:39`（D6）；對 `cantus/tui/client.py:28-29`、`:284-291`、`:9-11`。
- 違反的要求：既有公開契約改變時要同步所有寫明處。
- 證據：模組 docstring 寫「sent as a header, and never stored on the client」；類別 docstring 寫 token「read from the environment at every request」，並說請求可能因 token 改變而丟 `ValueError`。spec 有說明新行為，但沒有指出它反轉了這項保證，TR-70 到 TR-73 也沒有涵蓋 docstring。
- 影響：Python 使用者看到的文件會與行為相反。
- 信心：high。**P2**

**F12. AC-16 沒有標明是 stage-5 證據，也對不上現有的 CI job**
- 位置：`spec.en.md:88-89`（AC-16）、`traceability.md:138`（TR-75）；對 `requirement.md:90`、`docs/adr/0018-…:47-55`、`:79-87`、`.github/workflows/cross-platform-install.yml:63-90`。
- 違反的要求：ADR-0018 只有在 CI job 符合列出的條件時才承認它是 stage-8 證據。
- 證據：
  - requirement 明說這是「stage-5 evidence」。AC-16 沒說，且緊接在「Stage 8」的 AC-15 之後，並用 vacuity 規則的寫法。
  - 「the CI job that runs the real program there」是 `leaving` job。它在 checkout 內用 pytest 只跑 `tests/tui/test_leaving.py`，所以必須改 workflow，spec 沒有提到。
- 影響：可能被當成 Windows 的 stage-8 證據。
- 信心：medium-high。**P2**

**F13. ADR-0019 引用的決議紀錄與 T-0080 都不在這個 commit**
- 位置：`docs/adr/0019-…:18`、`requirement.md:4`、`spec.en.md:109`。
- 違反的要求：引用的依據要能讀到（`review.md:23-29`）。
- 證據：`.proj.specs/_reports/committee-2026-12-29-before-0003/` 不存在。requirement 有說明它隨 T-0079 進 `main`，ADR 沒有這個但書；T-0079 的 Deliverable 也沒有提到這份紀錄。`T-0080` 在整個 repo 只出現在 spec 這一行，沒有票檔。D4 的票數「4 : 1」、「3 : 1」因此無法核對。
- 影響：如果 specs PR 先合入，ADR 會指向不存在的紀錄；spec 的前置條件也無法追蹤。
- 信心：high。**P2**

**F14. ADR-0019 已標為 `accepted`，但內文說要等使用者核准；落地後的更新沒有列承接**
- 位置：`docs/adr/0019-…:2`、`:18-19`、`:21-23`；對 `docs/agents/domain.md:57-61`。
- 違反的要求：ADR 狀態應反映實際狀態。
- 證據：內文寫「the user approves it with the pull request that brings this record」，所以現在還沒核准。同 repo 尚未定案的 ADR-0004、0015、0016 用 `proposed`。另外「Manual until the tickets of epic 0006 land. Then `tests/tui` checks …」表示之後要改 frontmatter 並讓測試引用回來，但沒有 TR 或 AC 帶著這件事。
- 影響：ADR 可能長期停在 `manual`，與實際控制不符。
- 信心：medium（合併當下 `accepted` 會變成正確）。**P2**

**F15. 「Login」的定義與 TR-25 不一致**
- 位置：`traceability.md:14` 對 `:80`（TR-25）；參照 `cantus/tui/client.py:138-144`。
- 違反的要求：traceability 的名詞要能推出各列。
- 證據：定義是「a user name or a password in front of the `@` of the URL」。`http://stu:12345/ab@host` 有 `@`，前面是 `stu:12345/ab`，照字面是 login。配 bearer token 時，第 2.2 節的順序是 LOGIN 先於 PLAIN，會得到 LOGIN。TR-25 卻要求 PLAIN（以 httpx 解析，`@` 在 path 裡）。現有的 `_masked` 也把最後一個 `@` 之前全當成 login。
- 影響：定義沒有像「Host」那樣寫明「以 HTTP library 的解析為準」，實作者可能沿用 `_masked` 的讀法。
- 信心：high（文字）、medium（影響）。**P2**

**F16. 「至少 8 個字元」有兩種算法**
- 位置：`traceability.md:15`（Masked）對 `spec.en.md:77`（AC-07）、`requirement.md:41`（D8）、`traceability.md:151`。
- 違反的要求：同一門檻只能有一種定義。
- 證據：Masked 是去掉開頭空白之後才算 8 個字元。AC-07、D8 與第 4 節寫「a token of at least 8 characters」。`bearer` 允許開頭有空白（`client.py:216-222`），所以「一個空白加 7 個字元」的 token，AC-07 說要遮，定義說不遮。
- 影響：邊界測試會有兩種答案，頁面的承諾也不精確。
- 信心：high。**P2**

**F17. LOGIN 與 SCHEME 的文字以 `--url` 開頭，與現有「Python 例外不帶旗標名稱」的做法相反**
- 位置：`traceability.md:33`、`:38-39`；對 `cantus/tui/client.py:85`、`cantus/tui/__init__.py:79-84`。
- 違反的要求：與既有公開訊息的慣例一致。
- 證據：0.7.2 的 client 丟「url is not an address…」，指令才補上 `--`。2.2 規定建構式「raises `ValueError` with the text alone」，所以只用 Python 的人會看到「--url holds a user name…」。
- 影響：同一個 client 有兩種稱呼方式，學生會看到自己沒用過的旗標。
- 信心：high（事實）、low（嚴重性）。**P2**

**F18. 「規則同 `cantus serve`」沒說明怎麼共用，與 `cantus tui` 不依賴 serve extra 的約束相碰**
- 位置：`spec.en.md:50`、`requirement.md:36`（D3）；對 `cantus/serve/_guard.py:44-49`、`:184`、`cantus/cli.py:40-42`。
- 違反的要求：「`cantus tui` … work in an install without it」。
- 證據：
  - `is_loopback_host` 所在模組一載入就 import `fastapi`，TUI 不能直接用它，只能搬家或複製。spec 沒有寫，也沒有列要求兩份規則保持一致。
  - 定義也不完全相同：traceability 列的是 `::1`；`is_loopback_host` 對帶 zone 的 `::1%lo` 也會回 True（推論，未執行）。
- 影響：可能破壞只裝 `[tui]` 的環境，或日後兩份規則漂移。
- 信心：medium。**P2**

**F19. 新 flag 會讓 `cantus tui --a …` 這個縮寫失效，與 AC-13「options behave as in 0.7.2」不符**
- 位置：`traceability.md:25`、`:125`（TR-63）、`spec.en.md:84`（AC-13）；對 `cantus/cli.py:88-91`、`:175-208`。
- 違反的要求：Charter 把 CLI flags 列為契約表面；AC-13。
- 證據：parser 沒有設 `allow_abbrev=False`，argparse 接受唯一的前綴。0.7.2 的 `tui` 只有 `--auth-mode` 以 `--a` 開頭；加入 `--allow-token-over-http` 後，`--a` 變成有歧義，會以 status 2 結束。`--au` 不受影響。（讀碼推論，未執行）
- 影響：很小，但不在第 4 節的十項變更裡。
- 信心：medium。**P2**

**F20. 「Seams, all existing」用的不是 `CONTEXT.md` 的 Seam**
- 位置：`spec.en.md:96`；對 `CONTEXT.md:28-33`。
- 違反的要求：`docs/agents/domain.md:43-47`，名詞依 glossary 使用。
- 證據：glossary 的 Seam 是「讓學生程式碼替換一項行為的具名位置」。spec 列的是測試介面（client 對 loopback server、headless app、子行程、`tests/docs`）。`workflow.md` 與 0005 的 spec 也這樣用，所以比較像 glossary 沒收錄第二義。`spec.en.md:64` 又寫「`CONTEXT.md` gets no new term」。
- 影響：只有用詞問題。
- 信心：medium。**P2**

## 沒有回報的事項
- 使用者四個未答問題（Q3、Q4 與兩個班級情況）依 prompt 視為已知。Q3、Q4 縮小使用者的 K2、K3，requirement 已明說，不算無聲衝突。
- 語言同步規定要求的 `spec.zh-TW.md` 目前沒有，符合 `docs/agents/language.md:55`（審查通過後才產生）。

本報告沒有執行任何程式；標「讀碼」或「推論」的地方都未實測。
