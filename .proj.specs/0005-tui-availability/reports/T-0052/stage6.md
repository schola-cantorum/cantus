# T-0052: stage 6 findings and dispositions

2026-12-22. Two fresh `harness-reviewer` invocations, one per axis, on the staged work on `8d9f370` (tree `14c43fef`) against base
`60371a8`; each review was then checked by an independent agent that tried to refute every finding by running code. Stage 7 ran at the
same time (`review/security-T-0052.md`). `claude-opus-5-6` throughout. The user delegated the gates of this ticket on 2026-12-22, so the
dispositions are the main session's.

## Standards axis

| Id | Finding (shortened) | Severity, after the check | Disposition |
|---|---|---|---|
| S-1 | `_get()` 的 `except asyncio.CancelledError as exc:` handler 內沒有任何 `raise`（只有 `cancelled = exc` 與 `scope.cancel()`），re-raise 放在迴圈外的 163 行。ADR-0002 的 guard 只看 handler body，所… | high, confirmed | fixed: the wait and the `raise` are inside the handler |
| S-2 | 進入 stage 6 時沒有 coverage report table，也沒有任何 G row 的 mutation 紀錄；red-green.txt 還是較早版本測試檔的輸出。 | medium, confirmed | fixed: the ticket's Comments have the coverage report; the mutations were recorded only later, see the fourth delta review |
| S-3 | 數個測試沒有自己的外層時限：260 行直接 `await client.snapshot()` 兩次；279-280 行的 `while sum(...) < min(count, 100)` 沒有上限；320 行 `front.reached(1)` 與 339 行 `server.reached(2)` 沒包 wait_for；123… | medium, confirmed | fixed |
| S-4 | T 設為 1 s，數個測試只剩約 0.25 s 餘裕：row 2 要在 0.75 s 的 proxy 延遲後於 0.25 s 內完成 TLS handshake 才會得到 TIMED_OUT；row 4 有 0.75 s 的 sleep，必須在 1 s 內收完；row 5 要求 `took_five < 5.9`；row 11「timed… | low, confirmed | fixed: T is the spec's 2 s |
| S-5 | row 13 與 row 15 用固定 sleep（0.15 s、0.2 s）假設 request 已走到「headers」「body」或「handshake behind a proxy」階段，但從未驗證；`server.reached()` 只代表 TCP 已 accept。 | low, confirmed | fixed |
| S-6 | row 14 的斷言 `request.cancelled() == was_running` 在 request 已先結束時是 False == False，也會通過；測試沒有要求至少有一輪真的在 deadline 那一刻取消到執行中的 request。 | low, confirmed | fixed |
| S-7 | `peer.closed.set()` 放在 `finally`，不論 script 因什麼原因結束都會設定，所以 `all_closed()` 不一定代表「client 已關閉連線」。此外 `relay` 沒有取消另一個 `_pump`：後端先關閉時，`peer.reader` 還有 pump 在等，隨後 `until_closed()… | low, confirmed | fixed |
| S-8 | 測試在模組層 import `cryptography`，但 pyproject 沒有任何 extra 宣告它，只是經由 `serve` 的 google-cloud-pubsub、google-auth 間接裝到；test_client_deadline.py 也沒有 importorskip。 | low, confirmed | fixed: declared in `dev` |
| S-9 | 註解說 httpcore「before 1.0.6 those failed behind a SOCKS proxy」，與本票自己的量測不符。 | low, confirmed | fixed |
| S-10 | `rich>=14.2` 沒有上限也沒有說明，同一 extra 的其他四項都有上限。另外上方「neither Textual nor httpx participates in the websockets resolution split」一句沒有涵蓋新增的三個套件。 | low, refuted | dropped (refuted): Textual sets the same floor and no cap |
| S-11 | `update_health` 的 docstring 說 `reachable=False` 代表「neither request reached the server」，app.py:52 的 `_reached` 說「Whether a server was there」。但已連上、在 body 中途斷線的 request（Read… | low, confirmed | fixed |
| S-12 | 模組 docstring 與 `FetchResult` docstring 不完整或過度保證：(1)「A request that ends early leaves no connection behind」與已知例外不符，且後半句「so every request has a connection of its own」因果不清；(… | low, confirmed | fixed |
| S-13 | `IntrospectionClient` 的建構契約改了（timeout 語意改變、非法值丟 `ValueError`），docstring 只補一句 timeout，沒有 Args，也沒寫會丟 ValueError、可接受的型別與預設 5 秒；`aclose` 也沒寫最多等 1 秒。 | low, confirmed | fixed |
| S-14 | `aclose()` 等待超過 `_CLOSING_LIMIT` 時直接返回，丟掉 `asyncio.wait` 回傳的 pending 集合，沒有任何訊號說明仍有 request 沒結束。 | low, refuted | dropped (refuted): a bounded wait is the decision |
| S-15 | 變數 `answered` 與失敗訊息「got as far as the handshake」計的其實是 proxy「收到」的 CONNECT，不是已回應的。 | low, confirmed | fixed |
| S-16 | row 18 宣稱的 `TIMED_OUT` 在 `__all__` 沒有任何測試檢查。 | low, confirmed | fixed |
| S-17 | row 13 與 row 15 各自用字串 `stage` 重複同一套選擇：相同的 `{"headers": ..., "body": ...}.get(stage, ...)` 字典、`stage in ("headers", "body")` 與 `stage == "handshake behind a proxy"` 分支。 | low, confirmed | dropped: two small tables with different defaults |
| S-18 | 數個測試建立 client 後沒有關閉，或只在成功路徑關閉。 | low, confirmed | fixed where a request is left; the rest dropped: a client without a request holds nothing |
| S-19 | 數個名稱看不出意圖：`test_whole_and_broken_seconds_are_accepted` 的「broken seconds」指小數秒；helper `one`、`timed`、`call` 過於籠統；`stage_reached: float` 看似布林值但其實是等待秒數；`_switching` 用 `iter(ra… | low, confirmed | the two misleading names fixed, the rest dropped (taste) |
| S-20 | `_fetch` 連續三次以 `resp is None and ...` 判斷結束原因；app.py 則在 `_reached`、`_problem`、`_trace_problem` 三處各自以 `result.error == TIMED_OUT` 比對字串。 | low, refuted | dropped (refuted) |
| S-21 | 新測試檔幾乎全靠真實等待，時間成本還沒有量測紀錄。單是預設 deadline 的測試就固定 6 秒。 | low, confirmed | fixed: measured in the coverage report |
| S-22 | 已進入 stage 6，但票的 frontmatter 仍是 `status: processing`。 | low, confirmed | not fixed: no commit of this branch has the status `review`; it went from `processing` to `done` |
| S-23 | 證據文件有被截斷的殘句，並引用已不存在也未解釋的東西。 | low, confirmed | fixed in two steps: the sentence and the header in `82f05dc`; three headings of `design-probes.md` were still cut and one was wrong until the fourth delta review |
| S-24 | baseline 表格宣稱 `poll-slow` 在 `e4d6957` 上為「FAIL, text missing」，但 repository 中沒有這次執行的紀錄。 | low, confirmed | fixed: `stage8/baseline.txt` |

Named by the checker as missed:

- low: 'reached the server' is untrue for an http:// URL behind a proxy. With HTTP_PROXY pointing at a silent proxy and the URL http://nowhere.example, the client returns error='timed out' although only the proxy was reached (run on loopback; the proxy saw 'GET http://nowhere.example/introspection'). This matches the definition of 'Connected' in traceability.md line 15, so the behaviour is as specified. But the comment…

## Spec axis

| Id | Finding (shortened) | Severity, after the check | Disposition |
|---|---|---|---|
| F-1 | row 10 指名的 mutation「connected remembered from the first」殺不掉這個測試，這一列等於沒有證明力。 | low, confirmed | fixed: row 10 has the mutation that kills it, row 12 the other |
| F-2 | row 18 承諾檢查「`TIMED_OUT` is in `__all__`」，但沒有任何測試檢查。 | medium, confirmed | fixed |
| F-3 | 契約項目「A request that was never connected has an `error` that starts with `ConnectTimeout: `, also behind a proxy that does not answer」說得太寬，有兩種情形不成立。 | medium, confirmed | fixed: contract item reworded |
| F-4 | `reachable=False means that neither request reached the server` 不正確，app.py 的 `_reached` docstring 與票 Comments 的契約項目也有同樣的錯。 | medium, confirmed | fixed |
| F-5 | 頁面對 Inspector 兩種文字的說明不完整，「沒連上」這種情形被說錯。 | medium, confirmed | fixed |
| F-6 | timed out 那一列說了原因，但沒有說使用者該做什麼，也沒有明說期限是「每個請求」各 5 秒且含連線時間。 | low, confirmed | fixed |
| F-7 | row 11 只測握手階段的未完成請求，沒有測在 `CONNECT` 尚未得到回答時取消或逾時的超過 100 個請求。 | low, confirmed | fixed: cancelled and timed out, in `CONNECT` and in the handshake |
| F-8 | 「behind a proxy」的握手案例沒有確認請求真的經過 proxy，繞過 proxy 時測試也會通過。 | low, confirmed | fixed |
| F-9 | 計畫宣稱每個測試都有自己的外層時限，實際上不是。 | low, confirmed | fixed |
| F-10 | README 把 `poll-slow` 列進 baseline（`e4d6957`）結果表的「FAIL, text missing」，但沒有附上這次執行的紀錄。 | low, confirmed | fixed, see S-24 |
| F-11 | packet 內的 red-green 證據不涵蓋整份測試計畫，也不是最終測試檔的結果。 | medium, confirmed | fixed, see S-2 |
| F-12 | 契約項目說「the floor of httpcore is new」，漏了 `anyio>=4,<5` 也是新的版本限制。 | low, confirmed | fixed |
| F-13 | 新增的公開 error 值 `"client closed"` 不在 spec 的契約清單，也沒寫在 test plan；`FetchResult` 的 docstring 沒有提到它，常數也沒有匯出。 | low, confirmed | recorded: docstring and contract list; not exported, because the TUI is the only caller after `aclose()` |
| F-14 | 測試用 T = 1 s，與凍結 spec 指定的 2 s 不同，而且沒有把這個偏離寫成票上的解讀。 | low, confirmed | fixed, see S-4 |
| F-15 | `aclose` 的等待上限就是 1.0 s，最壞情況會略超過 AC 的 1 s。 | low, confirmed | fixed: 0.5 s |
| F-16 | `_closes` 的 docstring 說 client 關閉時會返回，但只要緩衝區有未讀資料，它就不會返回。 | low, confirmed | fixed: the function is gone |
| F-17 | httpx client 現在每次請求都重建，建構時失敗並在 crash 輸出印出 token 的路徑，從「只在啟動時」擴大到「每次輪詢」，票沒有把這點交給 T-0054。 | low, confirmed | fixed by C-1; also noted for T-0054 |

Named by the checker as missed:

- Low, contract list and docstrings (ticket Comments, client.py:5-8 and 213-215): when a proxy variable becomes invalid after the client was built, `workflow('r1')` returns `error='invalid run id'` for a valid id, because InvalidURL from the per-request `_http()` falls into workflow()'s except clause; the Inspector then shows `?`. An unsupported scheme makes `snapshot()` raise ValueError, although the module docstring…
- Low, evidence for C2-17 (AC 'the client's tests also pass once on httpx 0.27'; the plan's 'By hand, once'): neither the packet nor reports/T-0052/ holds a record of that run. The criterion itself holds: on Python 3.10 with httpx 0.27.0 and httpcore 1.0.9 I got 41 passed for tests/tui/test_client_deadline.py, and 50 passed with 1 skipped for tests/tui/test_client.py plus test_tui_extra.py (the skip is test_tui_extra.p…

All three are fixed: the wording says "sent", not "reached the server"; a proxy that cannot be used is a failed request; the run on httpx 0.27.0 is recorded.

## Delta review of the fixes (tree `14c43fef` to `348be36c`)

One fresh reviewer, then an agent that checked each finding and attacked the client again: no new behavioural defect.

| Id | Finding (shortened) | Severity | Disposition |
|---|---|---|---|
| D-1 | [standards/spec] 建立 HTTP client 外面的 except 太寬。`RuntimeError` 沒有對應的已知原因，卻會接住 `RecursionError` 與 `NotImplementedError`。`ValueError` 也包含 token 編碼失敗的 `UnicodeEncodeError`，而 t… | medium | fixed: only ImportError, ValueError and InvalidURL, and not the token's UnicodeEncodeError |
| D-2 | [standards] 註解「Only the proxy settings are read anew」不正確。同一次修正也把 token 改成每個請求重讀。 | low | fixed |
| D-3 | [spec] 新的錯誤原因「the proxy settings cannot be used」不會出現在任何畫面，也沒有寫進 log。 | low | fixed on both pages |
| D-4 | [spec] token 改為每個請求重讀，是 `IntrospectionClient` 的可見行為改變，docstring 沒有寫清楚。 | low | fixed: docstring and contract list |
| D-5 | [standards] `_get` 修掉 S-1 後不再承受第二次取消。第二次 `CancelledError` 會打斷第 169 行的等待，`_get` 就在請求還沒收尾、連線還沒關時返回，與 docstring「wait until nothing is left of it」不符。 | low | fixed: the wait goes on after a second cancellation |
| D-6 | [security] C-7 只修了一半。參照循環隨 `cancelled` 變數一起消失，但呼叫者被取消、而 `_fetch` 同時以例外結束時，那個例外仍然沒有人取用。 | low | dropped: the cancellation wins, and asyncio logs the exception |
| D-7 | [spec] F-7 只補了一半：新增了「CONNECT 未回應時取消」，沒有「CONNECT 未回應時逾時」的超過 100 個請求案例。 | low | fixed |
| D-8 | [standards] row 11 的兩個 cancelled 案例現在要等 120 個 CONNECT 全部到達。換成共用連線池的舊設計時，測試會在 helper 逾時，而不是在宣稱的斷言失敗。 | low | fixed |
| D-9 | [spec] F-1 在測試中沒有解決：row 10 仍然殺不掉計畫指名的 mutation「connected remembered from the first」。 | low | fixed in the plan, see F-1 |
| D-10 | [standards] `FetchResult` 新的 error 清單對 `<exception>: <message>` 的說明不完整，它不只代表「沒連上或連線斷了」。 | low | fixed |
| D-11 | [standards] `IntrospectionClient` 的 `Raises` 只列 timeout 的 `ValueError`，沒有列出 URL、proxy 或 token 不能用時建構子也會丟例外。 | low | fixed |
| D-12 | [standards] 新增的 `# noqa: E402` 看來沒有作用；另外 `TIMED_OUT` 的公開名稱測試放在這個檔案，會在 Python 3.10 整個略過。 | low | fixed |
| D-13 | [standards] `anyio>=4.16` 的下限就是目前 lock 檔解析到的版本，2026-11-01 才發佈，對使用者的環境限制較緊。 | low | recorded in the contract list |
| D-14 | [standards] 新增的 `cryptography>=42` 沒有說明用途，也會經由 `all` extra 帶給一般使用者。 | low | the purpose in `82f05dc`; the floor lowered to google-auth's in `ccfb114` |
| D-15 | [standards] 有幾項判定為 confirmed 的測試可讀性 finding 沒有修或只修一部分：S-17、S-18、S-19。 | low | dropped, see S-17 to S-19 |

## Second delta review (`348be36c` to `82f05dc`)

One fresh reviewer, reading only. No high finding, one medium.

| Id | Finding (shortened) | Severity | Disposition |
|---|---|---|---|
| F1 | `workflow()` calls a token that became unusable an invalid run id | medium | fixed in `d6c8b8d`, red first |
| F2, F3, F4 | the new tests count a server task, can miss 20 of 120 requests, and check the reason last | low | fixed. The `MemoryError` case was green before as well: it guards against a wider clause |
| F5, F6, F10, F13 | docstrings and comments incomplete | low | fixed |
| F7 | the suppressed second cancellation is not the kind ADR-0002 describes | low | comment added: the first one is raised again, so no signal is lost, and the guard passes |
| F8 | on Python 3.10 a cancellation can be lost when the caller itself uses an anyio scope and both arrive together | low | dropped: the TUI does not; anyio cannot tell them apart there |
| F9 | the wait after a cancellation has no limit of its own | low | dropped: nothing was found that could hold it, and leaving early would leave a connection open |
| F11 | an exception that meets a cancellation is only logged | low | dropped, see D-6 |
| F12 | the page names only the system's proxy settings | low | fixed. That a proxy which cannot be used ends the TUI at its start is older and T-0054's |

## Third delta review (`82f05dc` to `d6c8b8d`)

One fresh reviewer: no blocking finding, three low ones, all fixed in `8e19ffc` (a docstring, one word of the English page, one more
assertion in a test; no behaviour). It also points out that `workflow()` still calls a redirect with an odd `Location` an invalid run id: known
as R2-1, which T-0053 takes.

## Where the fixes are

Those of the two axes and of the first delta review: `82f05dc`. Of the second: `d6c8b8d`. Of the third: `8e19ffc`. The trees `14c43fef` and
`348be36c` were index states that were reviewed before the first commit; they are not on the branch.

## Independent verification of pull request 100, and the fourth delta review (`d6c8b8d` to `ccfb114`)

2026-12-23. The coordinating session had the pull request checked by four agents of its own (checks, 57 mutations, review, hostile
servers): no P0. Its points became the rows v1 to v5 of the test plan, `mutations.txt`, the corrected dispositions above, the screens in `stage8/`,
a docstring, a contract item and the lower floor of `cryptography`, all in `ccfb114` and the commit of this record. One fresh
`harness-reviewer` (`claude-opus-5-6`) then read everything outside `.proj.*` that no review had seen: no P0, no P1.

| Id | Finding (shortened) | Severity | Disposition |
|---|---|---|---|
| G-1 | the module docstring promised a `FetchResult` "whatever the server or the network does" | P2 | fixed. Checked by running: a damaged TLS record after the handshake raises `ssl.SSLError` out of the client, in 0.7.1 too; handed to T-0053. A server that asks for a client certificate gives `ReadError`, not an exception |
| G-2 | on a slow machine a request that is to be cancelled can meet its 2 s deadline first | P2 | fixed: 10 s |
| G-3 | 0.3 s is too short for three new cases | P2 | fixed: T |

The fixes of G-1 to G-3 (`fab80ee`) are a docstring and two time limits in tests.

## Second independent verification, and the review of `fab80ee`

2026-12-23. The coordinating session's agents (`claude-opus-5-6`) checked `a8657a8..6d2355d` in clones of their own; their reports are
`.scratch/t0052-verify/delta2/report.md` and `.scratch/t0052-verify/mutants2/report.md` in the worktree `nifty-jones-d24def`, local and not committed. **That check is the
fresh review of `fab80ee`**, which had none: it read the whole diff and found it correct, with no assertion weakened. The two limits are the
timeout of the client in the test, not the bound of an assertion; old and new limits passed ten of ten runs, also under load. 13 of the 14 mutants
that had survived are caught now.

| Id | Finding (shortened) | Severity | Disposition |
|---|---|---|---|
| H-1 | `fab80ee` changed files outside `.proj.*` without a fresh review | P2 | closed by that check |
| H-2 | C-6 is not in the ticket's contract list | P2 | added |
| H-3 | the comment on `cryptography` is not exact for Python 3.14, and nobody had run the tests with 38.0.3 | P2 | comment corrected; the 58 tests of `test_client_deadline.py` pass with 38.0.3 on Python 3.10 |
| H-4 | the mutant "50 seconds" on the English page survives | small | accepted, see the end of `mutations.txt` |
| H-5 | `assert closed` says nothing when it fails | small | messages added |
| H-6 | the docstring of `client.py` contradicts the known `ssl.SSLError` | small | the docstring names the exceptions that T-0053 removes |

The changes for H-3, H-5 and H-6 were read by one more fresh `harness-reviewer` (`claude-opus-5-6`) before their commit: no P0. It found the first wording
for H-6 wrong (P1): a `Location` that cannot be parsed gives an error result; it is one that can be parsed but not used that raises. Also that
`workflow()` differs, and that the TLS case is not only damaged records (P2). All three are corrected, and the redirects were run again to check the
sentence. The assertions and the comment in `pyproject.toml` had no finding.
