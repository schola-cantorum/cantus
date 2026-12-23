# T-0053: stage 6 findings and dispositions

2026-12-23. Two fresh `harness-reviewer` invocations, one per axis, on `2130a7b` against base `e4ed572`; each review was then checked by an
independent agent that tried to refute every finding by running code. Stage 7 ran at the same time (`review/security-T-0053.md`). `claude-opus-5-6`
throughout. The dispositions are the session's, under the user's delegation. No finding of these two axes was high.

## Standards axis

| Id | Finding (as reported; ` …` where it is shortened) | Severity and verdict of the check | Disposition |
|---|---|---|---|
| S-01 | 測試計畫不是使用者核准的，是 session 依委任自行採用；引用的委任文字範圍只到 v0.7.1 結束，而本票屬於 0.7.1 之後的 release。計畫還包含一項偏離 spec 契約的決定，使用者同樣沒看過。 | medium, confirmed | the plan says so at its top, and so does the pull request; merging is the user's decision |
| S-02 | `test_the_other_panes_keep_the_last_good_data` 會因錯誤的理由通過：只要 refresh 沒有真的發生，畫面不變，測試就是綠的；唯一能證明 refresh 發生過的 Health，兩邊都被蓋成空字串。 | medium, confirmed | fixed in `36eaada` |
| S-03 | `FetchResult` 的 docstring 說 `status` 是「the whole answer」的狀態，沒有完整 answer 時為 None。本票之後這不再正確：TOO_LARGE 與 COMPRESSED 的 body 都沒收完，卻帶有 status。 | low, confirmed | fixed in `36eaada` |
| S-04 | 模組 docstring 刪掉了「仍會丟例外」的清單，只留 UnicodeEncodeError；但計畫自己記錄了另一個會逸出的例外：SOCKS proxy 的 `socksio.ProtocolError`。 | low, confirmed | fixed in `36eaada` |
| S-05 | `_body` 的 docstring「what the server declares is not believed」與函式本身矛盾：它第一件事就是採信 server 宣告的 Content-Encoding，並據此拒收。 | low, confirmed | fixed in `36eaada` |
| S-06 | `workflow()` 的 docstring「404 maps to ok/data=None」已不完全正確：太大或被壓縮的 404 現在是錯誤。 | low, confirmed | fixed in `36eaada` |
| S-07 | 「An answer has 1 MiB at most」用詞不精確：限制只算 body，headers 不算；而且寫法像在描述 server 的回應，而不是 client 願意收的上限。 | low, confirmed | fixed in `36eaada` |
| S-08 | 轉址那一列只寫 `HTTP 302`，沒說 301、303、307、308 也是同一回事。http 轉 https 很常用 301 或 308，學生看到的數字會和頁面對不上。 | low, confirmed | fixed in `36eaada` |
| S-09 | 英文頁用了整頁沒解釋過的「roll-up」，中文頁沒有對應的詞；對高中生來說，英文這句看不出 roll-up 就是 `/introspection` 的回應。 | low, confirmed | fixed in `36eaada` |
| S-10 | 「很小的壓縮檔」用詞不對：這裡說的是壓縮過的回應，不是檔案；英文是「a small compressed answer」。 | low, confirmed | fixed in `36eaada` |
| S-11 | Inspector 的 `response too large` 與 `compressed response` 只寫了會顯示什麼，沒說該怎麼辦；Health 那列「少註冊 tool、縮短說明」的建議不適用於單一 run 的步驟太大。 | low, confirmed | fixed in `36eaada` |
| S-12 | 「the TUI never follows」缺受詞，不通順。 | low, confirmed | fixed in `36eaada` |
| S-13 | row 13 的兩個參數在修好之後是同一個測試：client 不再要求 gzip，server 兩次都送 `plain`。「compressed when asked to」這一例仍會先造出 120 MB 並壓縮，但那份資料從未送出。 | low, confirmed | fixed in `36eaada` |
| S-14 | 「loop 被占住多久」用 `time.thread_time()` 量，只算 CPU 時間，不算阻塞等待；也沒有檢查 `beats` 真的量到東西，`longest` 停在 0.0 也會通過。 | low, confirmed | fixed in `36eaada` |
| S-15 | 計畫 row 13 寫最後一個 byte 在 0.9 T 送出，測試用的是 0.75 T，兩者不一致，也沒有註記。 | low, confirmed | fixed in `36eaada` |
| S-16 | Set-Cookie2 的測試比較兩組實際耗時，容許差只有 20 ms；在忙碌的 CI（3.10、開 coverage）上有小機率 flaky。 | low, refuted | dropped (refuted): passed eight of eight under load |
| S-17 | 轉址測試的 `mode`（bearer、api-key）參數沒有對應的斷言，只讓案例加倍到 54 個；名稱、docstring 與計畫 row 8 都沒說明為什麼需要它。 | low, confirmed | fixed in `36eaada` |
| S-18 | 測試在檢查「沒有 task 留下」之前先睡 0.1 s，會蓋掉請求結束後仍短暫存在的清理工作。`_body` 提早 return 時沒有關閉 `aiter_raw()` 的 async generator，要靠 event loop 的 finalizer 另開 task 收尾，與 `_get` 的「wait until nothing is left of it」不完全相符。 | low, confirmed | the test looks after three turns of the loop, the docstring promises the connection only. Closing the outer generator alone leaves the same task |
| S-19 | 新的 `redirect` 情境沒有照 README 的規則做：特殊情境要在 verdict.py 有一個判斷函式並附測試，這次把判斷直接寫在 run.py，也沒有加測試。 | low, confirmed | fixed in `36eaada` |
| S-20 | 搜尋金鑰時只去掉換行；金鑰若在 traceback 框線內被折成兩行，中間會夾著框線字元與空白，計數會是 0，得到假的「沒有外洩」。 | low, confirmed | fixed in `36eaada` |
| S-21 | README 的 baseline 表已把 `redirect` 寫成 FAIL，並說「the API key is in its output」，但 repository 沒有這次 baseline 執行的紀錄；計畫也還把這個對照列為待做。 | low, refuted | dropped (refuted): the records come after the review |
| S-22 | 「19,000 answers with random status lines…」這一點放錯段落：它是量測結果，卻落在「Not covered」底下。 | low, confirmed | fixed in `36eaada` |
| S-23 | 計畫與實作的 commit 時間戳完全相同，歷史看不出計畫早於第一個測試，也看不出 red 先於 green。 | low, confirmed | recorded. The final tests on the code of `e4ed572`, run by the outside check with the missing names added: 94 failed, 78 passed |
| S-24 | 已進入 stage 6，票的狀態仍是 `processing`。 | low, confirmed | not done: the status went from `processing` to `done` |
| S-25 | 頁面測試 import 私有常數 `_BODY_LIMIT`，違反 spec 的測試原則。 | low, confirmed | fixed in `36eaada` |
| S-26 | [判斷題：Primitive Obsession／Mysterious Name] `_body` 回傳 `bytes \| str`，用型別區分「內容」與「拒收原因」；之後變數 `body` 可能裝著錯誤文字，並寫成 `error=body`。 | low, confirmed | dropped: a private function with one caller |
| S-27 | [判斷題：Repeated Switches] 對三個 error 常數的分支散在 `_reached`、`_problem`、`_trace_problem` 與 `workflow()`，再加一種原因就得改好幾處。 | low, refuted | dropped (refuted) |
| S-28 | [判斷題：Duplicated Code] 新的 49 對測試與原有的 `HEALTH_LINES`（23 列）大量重疊；「其他 pane 不變」也早已由原測試的 `{**GOOD, HealthPane: lines}` 檢查。`RESULTS` 每一列的第 1、3 個元素又都相同。 | low, confirmed | partly: the checks that could pass without a refresh are gone; the 49 pairs are TR-19 |
| S-29 | [判斷題] autouse fixture `no_proxy_of_the_machine` 靠從另一個測試模組 import 才生效，看起來像未使用的 import；有人清掉它，測試會默默改用機器的 proxy。 | low, confirmed | fixed in `36eaada` |
| S-30 | `.strip()` 是多餘的：`get_list(..., split_commas=True)` 已經對每一項做過 strip。 | low, confirmed | fixed in `36eaada` |

## Spec axis

| Id | Finding (as reported; ` …` where it is shortened) | Severity and verdict of the check | Disposition |
|---|---|---|---|
| SPEC-1 | `FetchResult.status` 的 docstring 對兩個新結果不正確。它說 status 是「完整回應」的狀態碼，沒有完整回應時是 None；但 `TOO_LARGE` 和 `COMPRESSED` 都沒有收完回應，status 卻有值。 | low, confirmed | fixed in `36eaada` |
| SPEC-2 | 轉址那一列只引用 `HTTP 302`，但它給的原因（網址該用 https）在實務上常見的是 301 或 308。頁面沒說其他 3xx 是同一回事。 | low, confirmed | fixed in `36eaada` |
| SPEC-3 | 票要求的是「a 3xx」，測試只用 `302 Found`。301、303、307、308 帶異常 Location 的情況沒有測試。 | low, confirmed | fixed in `36eaada` |
| SPEC-4 | 計畫第 13 列寫的是在 0.9 T 送完，測試卻在 0.75 T 送完，與已採用的計畫不同，也沒有說明。另外，修正後兩個參數案例走同一條路，因為 client 不再要求 gzip。 | low, confirmed | fixed in `36eaada` |
| SPEC-5 | TR-58 和計畫第 19 列要求寫明「每個回應」上限 1 MiB。頁面只在 `/introspection` 那一列提到，沒說 `/health` 和每個 run 的步驟也各有這個上限。測試也只檢查那一列有 `1 MiB` 和數字。 | low, confirmed | fixed in `36eaada` |
| SPEC-6 | Inspector 的 `response too large` 沒有說明該怎麼辦。計畫第 20 列的第三個建議「or its own answer」兩頁都沒有。英文頁的「A roll-up of this size」也用了這一頁沒解釋過的詞。 | low, confirmed | fixed in `36eaada` but for "its own answer", which T-0056 puts on the page |
| SPEC-7 | 模組 docstring 現在讓人以為，請求中只有 token 的 `UnicodeEncodeError` 會丟出。計畫自己記錄了另一個例外：SOCKS proxy 提早關閉或亂回時，會丟出 `socksio.ProtocolError` 並結束 TUI。接手的 T-0054 票也沒有這一項。 | low, confirmed | fixed in `36eaada`; T-0054 has the note |
| SPEC-8 | TR-72 在 Health pane 只測了 `/health` 這一側。`/introspection` 太大或被壓縮、狀態碼是 401、404、500 的畫面沒有測試。 | low, confirmed | fixed in `36eaada` |
| SPEC-9 | 新的 `redirect` 情境沒有照 README 的規則做：判斷直接寫在 `Bench.redirect`，`verdict.py` 沒有對應函式，`test_harness.py` 也沒有測試它或 `server.py` 的新 mode。另外，key 若在 traceback 的外框裡被折成兩行，計數會是 0。 | low, confirmed | fixed in `36eaada` |
| SPEC-10 | 不確定：提早返回 `TOO_LARGE` 時，沒有明確關閉 `resp.aiter_raw()` 這個 async generator，而是交給 asyncio 的 finalizer 另開 task 收尾。這些 task 可能比 `_get` 晚結束，與「wait until nothing is left of it」不完全相符。另外，`bytes(body)` 會短暫多出一份最多 1 MiB 的複本。 | low, confirmed | see S-18 |
| SPEC-11 | 19,000 個隨機回應的量測結果放錯位置：它列在「Not covered」底下，應該屬於「Measured before the plan」。 | low, confirmed | fixed in `36eaada` |

Named by the checker as missed: a number of 1 MiB holds an old Python 3.10 without a limit on digits; see S7-6.

## Delta review and attack of `36eaada`

Two fresh agents (`claude-opus-5-6`), one reading, one running code. The review's verdict: not passed.

| Id | Finding (shortened) | Severity | Disposition (in `8b1a87a`) |
|---|---|---|---|
| D-1, D2-1 | the lines of chunks have the same weakness, and the check does not see them: 7 to 10 s for 90 kB | high | fixed: `_framing.py` follows the framing |
| D-2, D-5, D2-3 | honest JSON with a colon and 1000 spaces is refused; whoever calls a Tool can hide the steps of that run | medium | fixed: a body may hold anything |
| D-3 | the test "in pieces" sends no pieces; so one mutation survived | medium | fixed |
| D-4 | three changes are missing in the contract list | medium | fixed |
| D-6, D-7, D-11 | `ImportError` is caught around everything; HTTP/2 with `h2` installed | low | fixed: the protocol that the server picked is looked at |
| D-8 to D-10, D-12, D-15 | a docstring, two tests that could be flaky, imports of a fixture, a message | low | fixed |
| D-13, D-14 | the check depends on names of httpcore's events; a reference cycle | low | accepted: the tests notice other names; the collector ends the cycle |
| D2-2 | a trusted TLS server with a Diffie-Hellman group of 10,000 bits: 0.8 s | medium | accepted, in "Not covered": as in 0.7.1, and the certificate has to be trusted |
| D2-4 | a task that closes a generator for some turns | low | accepted, see S-18 |

## Delta review and attack of `8b1a87a`

Two more fresh agents (`claude-opus-5-6`): passed with conditions; nothing over medium. The attack raised no exception in 38,000 calls and compared the framing with h11 on over a million answers.

| Id | Finding (shortened) | Severity | Disposition (in the commit of this record) |
|---|---|---|---|
| F1 | behind a SOCKS proxy the check begins with the proxy's greeting, and can be passed | medium | fixed: it begins anew with each request; run against a fake proxy with `socksio` |
| F2, A-2 | many runs of 999 spaces still take 0.3 s | low | fixed: 100 in a row, and 4096 bytes for the line of a chunk |
| F3, A-1 | a header whose name only begins with `transfer-encoding` | low | fixed |
| F4 to F7 | a docstring, the row `unreachable` on the pages, a tight test, figures | low | fixed |
| A-3 | 48 MB for a moment | low | accepted, in "Not covered" |

## Delta review of `5f71ff0`

One fresh `harness-reviewer` (`claude-opus-5-6`), who read and ran nothing: no P0, and no P1 in `cantus/`.

| Id | Finding (shortened) | Severity | Disposition (in `a1560c2`) |
|---|---|---|---|
| F1 | no test guards the limit of 4096, nor that 100 is not 1000 | P1 | fixed: the limits are tested at their edges, and the test of many short runs looks at the reason. The mutation "the line of a chunk may have any length" had survived, as the reviewer expected |
| F2 | the client's `restart()` is tested only with `socksio`, which CI does not install | P2 | fixed: a test without the package, and a mutation |
| F3 | two more places on the pages, and a docstring, do not name an answer that is no proper HTTP | P2 | fixed |
| F4, F5 | two docstrings | P2 | fixed |
| F6 | a tight limit of 0.2 s | P2 | fixed: 0.5 s |

## Delta review of `a1560c2`

Another fresh one (`claude-opus-5-6`), reading only: no P0, no P1. The runtime behaviour is unchanged, and each new test can fail for its reason.

| Id | Finding (shortened) | Severity | Disposition (in `d8f930d`) |
|---|---|---|---|
| P2-1 | the header case is refused for its length before h11 matches the line | P2 | fixed: a length that h11 takes, and the test looks at the reason |
| P2-2, P2-3 | a long line; "refused for its framing" in a docstring | P2 | fixed; the pages keep the short form |
| P2-4 | line numbers in a note of T-0057 | P2 | fixed |

These last fixes are one test, two docstrings and a note. The parent checked them by running the tests and the mutations; no further review was made.

## Review of the repair for CI

The first CI run of pull request 110 failed in row 13 on Python 3.10 and 3.11 (see the notes at the end of the plan). A fresh `harness-reviewer` (`claude-opus-5-6`), reading only, looked at the
repair and at `d8f930d`: no P0, no P1, six P2. The repair hides no delay that a user could have. Wrong or unclear words in two comments and two docstrings, and the missing records, are fixed. Accepted: other tests with a
limit of processor time could meet a collection as well; they make few objects, so that is unlikely.

## The outside check of pull request 110

2026-12-23. The coordinating session had `76979c6` checked by four agents, and each of them by another. Their reports are local, in `.scratch/pr110-verify/` of the worktree `nifty-jones-d24def`. The check of the
framing was not passed in 850,000 random streams; sizes, compression, redirects, the deadline and the recorded figures hold.

| Finding | Severity | Disposition |
|---|---|---|
| a status line of 60 kB makes the TUI keep up to 0.9 GB; the same before this ticket | P1 | confirmed and fixed, row 24. **It was more than that line:** headers with many spaces or tabs do the same (478 MB after 60 answers), which the outside check had not seen. Of 21 shapes tried after the repair none keeps more than 8 MB. `memory.py`, `memory.txt` |
| no test notices a check that knows only the lowercase `transfer-encoding` | P1 | tests and a mutation |
| the plan says 0.9 T for row 13, the test has 0.85 | P1 | fixed in the plan |
| the check is not there when httpcore renames its events | P2 | fixed, row 25. Another method for reading: "Not covered" |
| a refused 400, 401 or 403 does not show its status; 204 and 302 with a `Content-Encoding` read as compressed | P2 | accepted: the spec's order (K2-5, traceability 2.1); the contract list says it |
| HTTP/2 is only simulated | P2 | said in the plan |
| the check costs more than h11 on legal framing; its buffer relies on h11's limit | P2 | accepted, in "Not covered" and in the module |
| differences from the plan that are not noted; tests of row 21 that are guards; three details without a test | P2 | noted; tests and mutations for a head that ends with line feeds and for the end of a chunk's line |
| a comment on T-0057 and the harness are in this pull request | P2 | true; the epic's tickets and harness travel with its pull requests |
| the departure on `ssl.SSLError` is on the ticket only | P2 | it is also under "Design" in the plan, and in the pull request |

## Review of the changes for that check

One fresh `harness-reviewer` (`claude-opus-5-6`), reading `526c0e2` only: no P0, no P1, seven P2. It found no costly line that passes and no normal one that is refused, however the data is cut.

| Id | Finding (shortened) | Severity | Disposition |
|---|---|---|---|
| P2-1 | when only the events of TLS have other names, an `https` request goes out unchecked | P2 | fixed, with a test and a mutation |
| P2-2 to P2-4 | a detail of the cuts without a test; a wrong name of a case; weak proof that nothing was sent | P2 | fixed, with mutations |
| P2-5, P2-6 | words in two comments; the contract item could be read as a limit for every header | P2 | fixed |
| P2-7 | records older than the change | P2 | run again |

## Attack of the changes for that check

A fresh agent (`claude-opus-5-6`) sent about 80 shapes to the client of `526c0e2`, from another process. The limits held, nothing raised an exception, and long realistic headers were taken.

| Finding | Severity | Disposition |
|---|---|---|
| 33,000 one-letter headers keep 150 to 175 MB, also in 0.7.1 | P1 | fixed: 4096 lines, row 26. 200 answers: 233 MB before, 62 MB now, 58 MB for a plain one |
| 1 MiB of nested lists holds the loop for 0.3 to 1.1 s and keeps 42 MB for each result, also in 0.7.1 | P1 | accepted, in "Not covered". Its cause was checked again: on 3.13 the collection comes after the parsing, not in it, so turning it off there does not help. On a quieter machine 0.25 to 0.3 s |
| chunks of one byte keep the processor busy until the deadline | P2 | accepted: the loop goes on, 0.09 s at most |
| the spaces in front of continued lines count, where h11 makes one of them | P2 | accepted: with the later limit of 4096, 512 lines with 8 spaces are taken |

## Review of `402fe58`

One fresh `harness-reviewer` (`claude-opus-5-6`), reading only: no P0, no P1, five P2; the counters are right however the data is cut, and no kind of connection of today's httpcore is refused by mistake.

| Id | Finding (shortened) | Severity | Disposition |
|---|---|---|---|
| P2-1 | behind an HTTPS proxy the TLS to the proxy stands for the one behind it, and `CONNECT` is excepted without need | P2 | fixed as proposed; four cases, a control with an HTTPS proxy that works, two mutations |
| P2-2 | the limit of 4096 lines is not tested at its edge | P2 | fixed |
| P2-3 | records older than the change | P2 | run again |
| P2-4, P2-5 | the module names two of three reasons to keep the check; "Design" does not point at the new limits | P2 | fixed |

These fixes follow the reviewer's own proposal. The parent checked them with the tests and the mutations; no further review was made.

## The outside check of `f076210`

Three agents of the coordinating session, each checked by another. Everything holds on Python 3.13; reports in `.scratch/pr110-delta/` of the worktree `nifty-jones-d24def`.

| Finding (shortened) | Severity | Disposition |
|---|---|---|
| on Python 3.10 a status line of 16,384 bytes still keeps over 300 MB | P0 | confirmed and fixed: limits of 4096, less than a third of the lowest jump on 3.10 to 3.14, and a test that fails on 3.10 with the old limit (264 MB; on macOS only) |
| the module says that lines of 16 kB take little | P1 | fixed |
| the promise not to send is wider than the code: an httpcore without events, or one that is read in another way | P1, not reachable with 1.0.9 | such an answer is not taken now; the plan says what is and is not promised |
| a stream that cannot be changed ends the app | P1, not reachable with 1.0.9 | fixed: a failed connection. Other exceptions still end it, as AC-14 wants |
| nothing tests that a new answer begins without the old one's counters | P1 | a test, six mutations |
| 3000 `Set-Cookie` can be refused by h11's own limit of 100 KiB; many `1xx` heads cost time until the deadline | P2 | true and as before; accepted |

## Review of `0c29ea4`

One fresh `harness-reviewer` (`claude-opus-5-6`), reading only: no P0, one P1, five P2. It found no normal answer that is refused by mistake.

| Id | Finding (shortened) | Severity | Disposition |
|---|---|---|---|
| F-1 | on Linux the peak of a child process begins with its parent's, so the memory test may see nothing in the full suite on CI | P1 | fixed: `VmHWM` there, and a control that has to keep over 100 MB |
| F-2 | one process for all shapes, so a peak can hide the next one | P2 | fixed: a process for each |
| F-3, F-4 | a figure in the module; an acceptance that is older than the limit | P2 | fixed |
| F-5 | `from None` hides an error of our own | P2 | fixed |
| F-6 | an answer without `network_stream` is not checked | P2 | said in the plan |

These fixes are in tests, words and one clause; checked by running, no further review.

**Found by CI on `487ed03`:** the control failed on Linux, on all three versions of Python. h11 keeps no memory there. The findings on memory above, the P1 on `76979c6` and the P0 on `f076210` among them, are true for macOS, where all of them
were measured. The limits stay: many students use a Mac. The test and its control are for macOS only, and the plan says what CI cannot see.
