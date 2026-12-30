# T-0089: the risks that stay, and what the user was told of each

For `OPEN-QUESTIONS.md` and for the user's answer before the epic is closed. "Accepted" quotes the user's words; those of 2026-12-29 with their questions are in `ticket-rules.md`, section 1. Where a ticket named a risk for its merge but no record holds the answer, the cell says "words needed". **Whatever stays without words is put to the user as well.**

| # | Risk | Accepted | Reopens when |
|---|---|---|---|
| 1 | Whoever takes the port of a server that stopped gets the token (K4) | 2026-12-29, 「接受上述風險…」 (#136), and 「B 不會」 | a server can be recognised, or a class uses computers with several people logged in |
| 2 | With `localhost`, a program on `[::1]` gets it as long as `127.0.0.1` refused every attempt, for each client anew | the same; that Windows also refuses when the server's queue is full: named for #152, words needed | as 1, or a page recommends `localhost` |
| 3 | The server listens on `[::1]` or the network's address only, and another program is on `127.0.0.1`: that one gets it. On macOS also beside a server on `0.0.0.0` | not named on 2026-12-29; the macOS half named for #153, words needed | as 1 |
| 4 | With the flag, everyone on the way reads the token and can run every tool; nothing on the screen says that the flag is on | 2026-12-29 (#136); the tools and the screen named for #153, words needed | a page recommends the flag outside a network that the teacher controls, or `cantus serve` gets `https` |
| 5 | A token that is short, split, shortened or encoded is shown; `FetchResult.data`, widgets and clients of one's own mask nothing | 2026-12-29 (#136) | what is masked, or the shortest length, changes |
| 6 | A library shortens a text before the mask sees it, and a part of the token stands in a report; needs code of the student's own | named for #155, words needed | as 5 |
| 7 | `panic()` and `exit(message=…)` mask nothing; a report has limits | 2026-12-30, 「核准合入並全部接受」, to 「要核准合入 PR 153（`77e8534`）、接受 T-0088 的五件事，並啟動新的 session 實作 T-0088 嗎？」, relayed by the coordinating session (T-0088's test plan) | what a report shows changes |
| 8 | Textual's log and its development tools, and `INFO` logging of `httpx`, write messages, a URL and a run id unmasked; with `DEBUG` of `httpcore` the login of a SOCKS proxy | not named | the TUI or a page switches one on |
| 9 | A login without `@host`, with the flag, goes to a computer with the user's name; the same mistake in a proxy's address; a login without a token goes over `http://` as before, and with a URL that has no host it goes to a proxy (C-08 of `security-T-0086.md`) | not named | a page shows a login in `--url`, or how a URL is read changes |
| 10 | A connection made in the moment in which its request is cancelled goes unnoticed, so a later refusal can lead to `[::1]` | not named | requests are cancelled more often, or that rule changes |
| 11 | A server on `[::1]` only is not reached with `localhost` where `127.0.0.1` answers nothing | the rule was confirmed (reading 1, 2026-12-29), this result not named | somebody reports it |
| 12 | Two `CantusTUI(url=…)` in one program use the token of the moment they run | not named | a page shows two dashboards in one program |
| 13 | `localhost` in a proxy's address: a program on `[::1]` can take the proxy's place | not named | a page shows a proxy's address |
| 14 | A word that turns into `***` tells what the token is | not named | a placeholder token is seen in real use (K12) |
| 15 | A later Textual 8.x could hand a report of its own with variables to `panic()` or `exit(message=…)`, or print it through another console, a callback or a thread; cantus would let it through. 8.2.8 does the first already when its keyboard thread fails, without variables. 0.7.3 is the last release for Python 3.10 and 3.11. The committee: named, not built, 3 to 2 | named for #148, words needed | a new Textual 8.x, by the weekly test |
| 16 | A tool that prints the variables of a Python frame can show the password of `http://user:12345` | named for #153, words needed | as 9 |
| 17 | A report with hundreds of exceptions takes seconds; a circle of causes in a worker never ends, in Textual itself | named for #155, words needed | the number of exceptions gets a limit |

## 給使用者的問題（由主 session 轉達）

**先補原話再送出。** 表中寫「words needed」的（2 的一部分、3 的一部分、4 的一部分、6、15、16、17），找不到使用者的回答時，就加進下面的問題。15 不論如何都列入。

> epic 0006 關閉前，還有下面幾項風險沒有逐項問過你。建議全部接受：前五項要有特別的設定、打錯字或別的程式配合才會發生，再擋下去會讓正常的用法變難；第六、七項目前只能提醒。如果有哪一項不接受，OQ-027 就不結案，那一項另外開票處理。每一項都會寫進 TUI 頁或升級指南。
>
> | # | 什麼時候會發生 | 誰會拿到什麼 | 什麼時候重新檢視 |
> |---|---|---|---|
> | 1 | server 只開在 `[::1]` 或只開在區網位址，而這台電腦的 `127.0.0.1` 上有別的程式。在 Mac 上，server 開在 `0.0.0.0` 時也可能發生 | 那個程式會拿到 token | 能辨認 server 的真假時，或課堂上多人同時登入同一台電腦時 |
> | 2 | 有人自己打開 Textual 或 HTTP 套件的詳細紀錄 | 看得到紀錄的人，可能看到 token、網址和 proxy 密碼 | TUI 或文件打開這種紀錄時 |
> | 3 | 網址或 proxy 網址裡的帳號密碼打錯，少了 `@` 和主機；server 的網址要加了旗標才會送出 token | 名稱剛好是那個帳號的電腦，會拿到 token | 文件出現含帳號密碼的網址時 |
> | 4 | 網址裡有帳號密碼，但沒有設定 token；和以前一樣，不必加旗標就會送出 | 同一個網路上的人和 proxy，看得到帳號密碼 | 同上 |
> | 5 | 用 `localhost`，而且請求剛好在連上的瞬間被取消，之後 server 又停掉；或 proxy 的網址寫 `localhost` | 在 `[::1]` 上的程式，會拿到 token，或拿到原本要給 proxy 的內容 | 請求更常被取消，或文件寫出 proxy 網址時 |
> | 6 | token 是常見的字，server 又把那個字送回來 | 看畫面的人，從 `***` 就能猜出 token。頁面會請大家用隨機的 token | 發現真的有人用這種 token 時 |
> | 7 | 以後的 Textual 8.x 改了印當機報告的方式。現在的 8.2.8 在鍵盤功能故障時就會印自己的報告，但裡面沒有變數 | 看得到報告的人，可能看到 token。0.7.3 是 Python 3.10 和 3.11 的最後一版，那時不會再有修正。委員會以 3 比 2 決定只提醒、不另外防護 | Textual 出新版時，由每週測試檢查 |
>
> 還有兩項：（8）同一個 Python 程式做出兩個 TUI、連到兩台 server 時，兩個都用執行那一刻的 token，所以其中一台會收到另一台的 token；文件示範這種寫法時重新檢視。（9）不會洩漏 token，只是連不上：server 只開在 `[::1]`，而 `127.0.0.1` 完全沒有回應時，`localhost` 連不上，要改寫 `http://[::1]:8765`；有人回報時重新檢視。
