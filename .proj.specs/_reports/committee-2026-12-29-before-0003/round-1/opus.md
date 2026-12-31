**程序說明（先揭露）**：我查 Python 版本時執行了 `python3 -V`，而這台機器把 `python3` 設成 `uv run` 的別名，所以它在 clone 裡產生了 `.venv/`、`cantus_agent.egg-info/`、`uv.lock`。三者都被 gitignore，追蹤中的檔案沒有變動。uv 解析時可能連過套件索引。這違反「唯讀、不安裝」。其他委員可能正在使用同一個 clone，所以我沒有刪除，請協調者處理。以下結論都來自讀檔，我沒有跑任何測試或重現。

## Q1

**查了什麼**：九張票的全文、`docs/agents/workflow.md:277`（一個 branch 只放一張票）、`:298-317`（輕量路徑）、`.claude/agents/harness-challenger.md:5-6`、`cantus/serve/channels/line.py:68`、`discord.py:236`。

**結論**

| 票 | 決定 | 理由 |
|---|---|---|
| T-0032 | before | 只做一次分類。清單是 epic 0001 的，頁面已改寫多次，拖越久越對不上。預設放掉，只留會誤導學生的項目 |
| T-0033 | before | 學生會讀到的事實錯誤。票上的行號已過時，要用內容去找 |
| T-0034 | before | 0003 會動相依套件與最低 Python，先有下限檢查才看得出是誰弄壞的 |
| T-0043 | before | 設定已在 main（effort `xhigh`），只差 stage 8：在新 session 委派一次並記錄 |
| T-0065 | before | 清單裡唯一的 medium。沒有憑證的人就能讓 server 吃掉數百 MB。用固定上限，不加設定欄位，就不會多出公開介面 |
| T-0076 | before | 密碼可能印在終端機，範圍小，也有 T-0054 的做法可照抄 |
| T-0077 | later | 套件真的改版才會發生，而且不外洩 token。T-0072 的每週測試會先發現。`auth_mode` 那一點除外，見 Q3d |
| T-0078 | later | 都是 low，多數等 OQ-011，課堂也幾乎不用 bot |
| T-0079 | before | 只需要使用者回答，文字一次改完 |

**合併與順序**
- 一票一 branch 是現行規則，所以「合併」指同一個 session 接著做，不是共用 branch。
- T-0032 → T-0033 同一個 session。
- T-0072 → T-0034 依序做，兩者都改 workflow。T-0034 要等 T-0072。
- T-0065 與 T-0076 同一個 session，但各自一個 branch。
- T-0043 可在任何新 session 順手完成。
- Q2 的當機要先修，再讓 3.13 成為會擋合入的檢查，否則 CI 會偶爾變紅。

**信心**：0.75。

**什麼會改變我的看法**：T-0034 試跑發現大量下限失效時，改成跟 0003 的最低版本一起處理。T-0065 如果一定要新增設定欄位，就需要 spec，可以延後。

## Q2

**查了什麼**：`CI-CRASH-LOG.txt`、`cantus/tui/_tls.py:63-78`、`tests/tui/test_leaving.py:35-66`、`:131`、`:206-228`、`cantus/tui/__init__.py:68-88`、`cantus/cli.py:488-504`、T-0069 的 Comments（已記下「不能排除有一次結束得不好」）。

**a) 最可能的原因**：主執行緒結束時，libc 的 exit handler 執行 OpenSSL 的清理，釋放全域資料，而 daemon thread 還在不持有 GIL 的情況下計算握手，於是讀到已釋放的記憶體。這是推論，沒有 core dump 可以證明。

支持的證據：
- `thread: '1'`：Python 的 atexit 執行時，執行緒還活著。
- `faulthandler` 的檔案是空的：它在直譯器收尾時會被關掉（憑記憶），所以當機多半在那之後。這也讓「Python 收尾時釋放 SSL 物件」較不可能。
- 終端機已還原、沒有多餘輸出：Textual 已正常離開。

不完全吻合的地方：
- 2.7 秒。正常是 0.33 秒，而測試說計算約 1 秒。`seconds` 是量到行程被回收為止（`:123-131`），所以可能包含系統寫 core dump 的時間。這是推論，也可能是主執行緒曾經卡住。
- 另一個候選：執行緒算完後要拿 GIL，被 Python 3.13 強制結束，途中執行 OpenSSL 的執行緒清理而當掉。修法 A 對兩者都有效。
- 1/95 對 0/96 在統計上分不出差別，不能說只有 Linux 3.13 會發生。

便宜的證明（未試過）：
1. 在 Linux 上、`import ssl` 之前，用 ctypes 呼叫 `__cxa_atexit` 登記 `sleep(3)`。handler 是後進先出，它會在 OpenSSL 清理之後才執行，把空窗從極短拉長到 3 秒。
2. 假設正確的話，應該幾乎每次都當掉。
3. 對照組：不啟動執行緒，以及改用 `os._exit`，都應該是 0 次。
4. 同時開 core dump，看當掉的執行緒停在哪個函式。

**b) 選 A，只放在命令列**
- `_cmd_tui` 拿到狀態碼後，如果還有名為 `cantus-tui-tls` 的執行緒活著，就 flush stdout 與 stderr，再 `os._exit(status)`。沒有這種執行緒時，照原路結束。
- `run_tui()` 與 `IntrospectionClient` 不能這樣做，因為會殺掉學生自己的程式、跳過他們的 atexit。這兩者用一句文件說明。
- 代價：命令列在這種情況會跳過 atexit。cantus 裡沒有登記任何 atexit（已搜尋）。
- 狀態碼 0 與 1 都保留。Windows 上 `os._exit` 也有效（推論），要由現有的三系統 CI 確認。
- 不選 B：一次計算實測最長 1.7 秒，等待有上限就仍可能當掉，按 `q` 也會變慢。不選 C：太大。D 會讓 CI 一直偶爾變紅。
- 注意：現有測試靠 atexit 寫 `end` 檔（`:42-47`）。改 A 之後它不會執行，測試要換方式證明執行緒還活著，否則會寫成「沒看到」而失敗或略過。

**c) yes**。範圍是一個函式、沒有新的公開介面，也有 T-0069 的先例。但 `workflow.md:298` 規定執行期行為不能走輕量路徑，所以需要使用者明確同意，並記在票裡。

**信心**：a 0.75，b 0.8，c 0.85。

**什麼會改變我的看法**：拉長空窗後仍不當掉，或 core dump 停在別處。

## Q3

**查了什麼**：OQ-027 全文、0002 的 K2 到 K7、0005 的 J1 到 J3、`cantus/tui/client.py`（每次請求建立新的 client 與連線、每次重讀 token）、`_text.py:42-100`、`docs/site/tui.md:156-165`。

**a) J3：D，只寫文件**
- TUI 頁與 0.7.2 的 CHANGELOG 已寫明原因與避免方法：用 `https://`、`127.0.0.1` 或直接寫 IP。
- 分析也指出，能改變名稱指向的人，多半本來就能讀到明文 `http`（推論）。鎖住第一個位址擋不了這種人，卻會讓 server 換位址後連不上。
- C 才碰到根本問題，但要新增公開 flag，也會擋掉教室區網的正當用法。
- 做法是把 J3 改記成接受的風險，並寫明重新檢視的條件。

**b) K4：B，只寫文件**
- A 補不完整。TUI 預設每 2 秒刷新，別的程式如果在兩次刷新之間接手，TUI 看不到斷線，照樣送出 token。
- 代價卻落在正常用法上：學生改程式時常重啟 server，每次都要多按一個鍵。
- 頁面已寫：先結束 TUI 再停 server，重啟時換 token。

**c) K7：B，只寫文件**
- 會把 token 送回來的 server 早就有 token，遮住只保護旁觀畫面的人。
- 遮罩也不可靠：server 可以拆開或換編碼，值會先被截短（`_text.py:52-62`），太短的 token 還會誤遮正常文字。
- 頁面已在「On the screen」說明。這一題我最不確定。

**d) T-0076 不放進來**：它是 server 端的訊息，另外做。**T-0077 只放兩點**：
- 不存在的 `auth_mode` 要丟 `ValueError`。現在會靜靜地不送 token（`client.py` 的 `_token`）。
- `--url` 裡的帳密取代 token 時要說明。
- 私有名稱那部分留在原票。

**e) 一個 epic，加一份短 spec**
- 理由：這是「誰會收到憑證」的行為，proxy、位址、`http` 或 `https`、IPv4 或 IPv6 的組合適合用追溯矩陣列出。`localhost` 加上 `https` 的順序也還沒量測（OQ-027 自己寫明）。
- 約 3 張票：
  1. K2：本機位址不走 proxy。
  2. K3：`localhost` 先試 `127.0.0.1`，再試 `[::1]`。兩個位址共用同一個 5 秒期限；第一個已連上就不再換，也不能把 token 送給兩邊。
  3. 上面兩個小點、CHANGELOG、頁面，以及 J3、K4、K7 的接受紀錄。

**信心**：a 0.6、b 0.7、c 0.55、d 0.75、e 0.75。

**什麼會改變我的看法**：老師常把 TUI 投影、又連到學生的 server，K7 就改 A。課堂固定用主機名稱走 `http://`，J3 就改成啟動時印一行警告。

## Q4

**查了什麼**：`docs/site/channels/line.md:102-138`、`:160`、`discord.md:119-168`、`google-chat.md:120-121`、`cantus/serve/app.py:182-205`、`line.py:60`、`:94-106`、`discord.py:230`、`:285-286`、`:317-324`、`googlechat.py:145`、`:190-199`、OQ-011。

**結論：A**
- 頁面現在的步驟一定失敗。另一個 process 會自己建立一個空的 queue，`send()` 也會因為沒有 mount 而丟錯。`line.md:138` 卻說幾秒內會看到回覆，`:160` 的排錯還叫人檢查 worker 有沒有在跑，會把學生帶往錯的方向。
- 可行的做法只用現有的公開 API：`serve()` 加 uvicorn，由學生自己的 script 啟動迴圈。gateway 仍然不執行 agent，符合 Charter。
- LINE 與 Telegram 兩頁改成可行的寫法，中英文都改。

**Discord 與 Google Chat 的註記要寫準**
- Discord 的一般訊息：`mount()` 會設定 `_app`，所以同一個 process 裡回覆應該可行（讀碼推論，沒有跑過）。
- Discord 的 slash command 不行：放進 queue 的是原始 payload，沒有頁面所讀的 `interaction` 這個 key；而且 handler 已經先回了 type 5。
- Google Chat 收得到但不能回覆：`_app` 從來沒有被設定，`send()` 一定丟錯。

**限制**：這是過渡寫法，不預先決定 OQ-011 的正式入口，頁面不要承諾它會是長期介面。用假的 LINE 端點把頁面上的程式碼放進測試，符合 ADR-0003；真的平台沒有驗證，要寫明。

**順序**：可以獨立進行。如果 T-0065 會改同一頁的已知問題，就排在它前後，不要同時改。

**信心**：0.85。

**什麼會改變我的看法**：可行的 script 必須用到私有名稱，或長到高中生看不懂，就改選 B。

## Q5

**查了什麼**：T-0079、`workflow.md` 的 stage 5、6、7、9 與輕量路徑、ADR-0012、ADR-0014、`docs/DOCS_RELEASE_SIGNOFF.md`、`scripts/check_no_dev_paths.sh`、`tests/test_distribution_config.py:180-186`。

原則：只在能擋住真實風險、每張票又幾乎不多花時間時才加規則。

| 題 | 答 | 建議文字（一行） |
|---|---|---|
| 1 | change | 計畫若放寬 workflow 的權限或 secret、新增相依套件、放寬 guard script，或接受一項安全發現，交給使用者。只加測試版本這類改動仍可委派 |
| 2 | yes | 維持現行規則；核定者在紀錄裡寫一句「我的 brief 沒有給出計畫內容」 |
| 3 | yes | 兩份 ADR 各加一行有日期的註記，指向 workflow.md 的「A delegated approval」 |
| 4 | change | 只有改到權限、hook、MCP server、可用工具，或核准與合入規則時才跑 stage 7；一般文字修改不用 |
| 5 | yes | 把「changes code or tests」改成「changes code, tests, a workflow or a dependency」 |
| 6 | change | 要求核准時寫出 PR 與 head commit，合入前核對沒有變；轉述的答覆要附原問題與原答覆，不另外要求回原 session 讀 |
| 7 | yes | 清單改成重讀 OQ-026、OQ-027、OQ-028，並寫明「只有使用者能勾選與簽核」 |
| 8 | no | 不擴大；script 的註解已說明全 repo 掃描會誤報測試用的假 token。真的發生外洩時再開票 |
| 9 | change | 已有測試比對 `pyproject.toml` 與 `__version__`；只再加一個測試，核對 README 兩份、`llms.txt` 與 serve 頁的目前版本，不掃整個 repo |

第 7 題補充：token epic 關閉 OQ-027 之後，它的條件應併入 OQ-026 或 OQ-028，清單就能再少讀一條。

notebook 的 `main` 那一句：等 Colab 恢復支援時再改，現在不動。

**信心**：第 3、5、7 題 0.85；第 1、2、6、8、9 題 0.7；第 4 題 0.6。

**什麼會改變我的看法**：曾有 agent 規則的文字修改造成越權的實例，第 4 題就改 `yes`。

## Q6

**查了什麼**：T-0072、OQ-015 的標題與相關條目、ADR-0017 的 Amendment、0005 的 chain-analysis（J10、J11）、0.7.2 CHANGELOG 的預告與已知問題。

1. **先決定這批工作要不要以 0.7.3 發佈。** v0.8.0 預計要 Python 3.12 以上，還在 3.10 或 3.11 的人拿不到 0.8.0 裡的修正。T-0065、T-0076、離開時的當機與 token epic 都是給現有使用者的修正。我建議發一次 0.7.3，把它當成 3.10 與 3.11 的最後一版，並寫明之後不再修正。這也決定 CI 的 3.10 與 3.11 何時移除。

2. **0003 開工前，用現在的 `main` 重新核對它的需求。** 需求與 ADR-0016 的修訂都還在 `specs/0003-async-core` branch，不在 `main`（OQ-011 與 ADR-0017 都這樣寫），我也看不到內容。之後 0002、0005 都已合入，至少要補進三項：
   - Tool 在 server 的 event loop 裡執行，會擋住其他請求（J10）。
   - 讀不出內容的呼叫會一直顯示為 running（J11 的第三種）。
   - 背景執行緒在程式結束時的規則。0003 會加入背景 loop runner，Q2 的教訓直接適用。

3. **決定 0003 的 Gemma 驗證在哪裡跑。** Charter 要求每個 seam 的預設實作能在 Colab T4 上用 4-bit Gemma E2B 跑完整個迴圈，但 OQ-015 記錄它目前沒有任何輸出，Colab 支援也已暫停。`workflow.md` 的 stage 2 規定，沒跑過的 stage 8 環境要在 spec 定案前先試跑一次。要在開工前決定：恢復 Colab 試跑、改用別的環境，或把這項要求明確移出 0003。

**信心**：0.75。

**什麼會改變我的看法**：0003 的 branch 已經處理第 2、3 點，或維護者確定沒有人還在用 3.10 與 3.11。

```json
{"Q1":{"T-0032":"before","T-0033":"before","T-0034":"before","T-0043":"before","T-0065":"before","T-0076":"before","T-0077":"later","T-0078":"later","T-0079":"before"},"Q2a":"最可能是行程結束時 OpenSSL 的全域清理與仍在握手的 daemon thread 競爭（推論，信心 0.75）；用 __cxa_atexit 登記 sleep 拉長空窗，加上 core dump 來證明","Q2b":"A，只限命令列 _cmd_tui；run_tui 與 IntrospectionClient 的使用者只寫文件","Q2c":"yes","Q3a":"D","Q3b":"B","Q3c":"B","Q3d":"T-0076 不放；T-0077 只放不存在的 auth_mode 要報錯，以及 --url 帳密取代 token 時要說明","Q3e":"一個 epic，加短 spec，約 3 張票","Q4":"A","Q5":{"1":"change","2":"yes","3":"yes","4":"change","5":"yes","6":"change","7":"yes","8":"no","9":"change"},"Q6":["決定是否先發 0.7.3，作為 Python 3.10 與 3.11 的最後一版","用現在的 main 重新核對 0003 的需求，納入 J10、J11 與背景執行緒結束時的規則","決定 0003 的 Gemma 驗證在哪裡跑，spec 定案前先試跑一次"]}
```
