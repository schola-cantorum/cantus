# T-0089: the risks that stay, and what the user was told of each

For `OPEN-QUESTIONS.md` and for the user's answer before the epic is closed. "Accepted" quotes the user's answers; those of 2026-12-29 with their questions are in `ticket-rules.md`, section 1. The four risks named there were part of the question, not of the answer. Where a ticket named a risk for its merge but no record holds the answer, the cell says so. What was not told then was asked with the question below. The answers at the merges and to that question, relayed by the coordinating session:

- **#148,** 2026-12-29: 「都照建議並核准合入」.
- **#152,** 2026-12-29: 「核准合入並啟動」, to 「要核准依序合入 PR 151（`4452795`）、150（`81b5e23`）和 152（`9b94175`），並在合入後啟動新的 session 實作 T-0087 嗎？」.
- **#153,** 2026-12-30: 「核准合入並全部接受」, to 「要核准合入 PR 153（`77e8534`）、接受 T-0088 的五件事，並啟動新的 session 實作 T-0088 嗎？」.
- **#155 and the ten points at the end,** 2026-12-30: 「核准合入並全部接受」, to 「要核准合入 PR 155（head `b437046`）並接受它的兩項風險、把五個測試缺口交給 T-0089，同時接受上表 10 項風險嗎？」.

- **#156,** 2026-12-30: 「核准合入並全部接受」, to 「要接受這三件事，並核准在 CI 全綠後合入 PR 156（head `2f62c43`）嗎？」. The three: `FetchResult.data`, widgets and clients of one's own still show a token that a server returns, as in 0.7.2; the example of a login in the address in the guide, with which the acceptance of risks 9 and 16 stays; the `[b]` that is missing in the report of a mistake in CSS, known and not repaired. The user was also told the correction at the end of this file.

**What the user saw of the ten points:** a shortened table. It said which three parts the committee had not seen, and that each point is on the TUI page or in the guide. It did **not** show the column "when to look again", and point 8 said that a report can print the token without saying that 8.2.8 does not. So the last column of the table here is the project's condition, not the user's words.

**What was told with the questions about the earlier merges,** as the coordinating session relayed it from its transcript on 2026-12-30: with #148, that a token which a server returns can stand in a report until T-0088, that an app object does not start again, and one hang with stderr closed; with #152, about 8 s on Windows with `localhost`, and that a proxy on purpose is passed over; with #153, that with the flag everyone on the way can read the token and the screen does not say so, and that on a Mac, beside a server on `0.0.0.0`, another program can hold `127.0.0.1` and get the token.

**What was told with #155:** a library that shortens a text first, through code of the student's own, can leave a part of the token in a crash report, the built-in tabs do not; a report with three hundred exceptions takes one to two seconds, and a circle of exceptions in a worker stops Textual itself.

| # | Risk | Accepted | Reopens when |
|---|---|---|---|
| 1 | Whoever takes the port of a server that stopped gets the token (K4) | 2026-12-29 (#136), 「都照建議並核准合入」, and 「B 不會」 | a server can be recognised, or a class uses computers with several people logged in |
| 2 | With `localhost`, a program on `[::1]` gets it as long as `127.0.0.1` refused every attempt, for each client anew | the same answer. Windows also refuses when the server's queue is full: point 1, 2026-12-30 | as 1, or a page recommends `localhost` |
| 3 | The server listens on `[::1]` or the network's address only, and another program is on `127.0.0.1`: that one gets it. On macOS also beside a server on `0.0.0.0` | the macOS half was told with the question about #153, 「核准合入並全部接受」. The first half: point 1, 2026-12-30 | as 1 |
| 4 | With the flag, everyone on the way reads the token and can run every tool; nothing on the screen says that the flag is on | 2026-12-29 (#136), 「都照建議並核准合入」; that the screen does not say so was told with the question about #153, 「核准合入並全部接受」. The tools: point 2, 2026-12-30 | a page recommends the flag outside a network that the teacher controls, or `cantus serve` gets `https` |
| 5 | A token that is short, split, shortened or encoded is shown; `FetchResult.data`, widgets and clients of one's own mask nothing | the token: 2026-12-29 (#136), 「都照建議並核准合入」. `FetchResult.data`, widgets and clients of one's own: 2026-12-30 (#156), 「核准合入並全部接受」 | what is masked, or the shortest length, changes |
| 6 | A library shortens a text before the mask sees it, and a part of the token stands in a report; needs code of the student's own | 2026-12-30 (#155) | as 5 |
| 7 | `panic()` and `exit(message=…)` mask nothing; a report has limits | #153, 「核准合入並全部接受」, one of the five things (T-0088's test plan) | what a report shows changes |
| 8 | Textual's log and its development tools, and `INFO` logging of `httpx`, write messages, a URL and a run id unmasked; with `DEBUG` of `httpcore` the login of a SOCKS proxy | the ten points, 2026-12-30 | the TUI or a page switches one on |
| 9 | A login without `@host`, with the flag, goes to a computer with the user's name; the same mistake in a proxy's address; a login without a token goes over `http://` as before, to a proxy too, and so does that of `http://user:12345`, where `@` and the host were forgotten. (C-08 of `security-T-0086.md`, a URL without a host sends its login to a proxy, did not reproduce on 2026-12-30: the proxy gets a connection without a byte; `reports/T-0089/login_without_host.txt`) | the ten points, 2026-12-30 | a page shows a login in `--url`, or how a URL is read changes |
| 10 | A connection made in the moment in which its request is cancelled goes unnoticed, so a later refusal can lead to `[::1]` | the ten points, 2026-12-30 | requests are cancelled more often, or that rule changes |
| 11 | A server on `[::1]` only is not reached with `localhost` where `127.0.0.1` answers nothing | the rule was confirmed (reading 1, 2026-12-29), this result: point 10, 2026-12-30 | somebody reports it |
| 12 | Two `CantusTUI(url=…)` in one program use the token of the moment they run | the ten points, 2026-12-30 | a page shows two dashboards in one program |
| 13 | `localhost` in a proxy's address: a program on `[::1]` can take the proxy's place | the ten points, 2026-12-30 | a page shows a proxy's address |
| 14 | A word that turns into `***` tells what the token is | the ten points, 2026-12-30 | a placeholder token is seen in real use (K12) |
| 15 | A later Textual 8.x could hand a report of its own with variables to `panic()` or `exit(message=…)`, or print it through another console, a callback or a thread; cantus would let it through. 8.2.8 does the first already when its keyboard thread fails, without variables. 0.7.3 is the last release for Python 3.10 and 3.11. The committee: named, not built, 3 to 2 | point 8, 2026-12-30 | a new Textual 8.x, by the weekly test |
| 16 | A tool that prints the variables of a Python frame can show the password of `http://user:12345` | point 4, 2026-12-30 | as 9 |
| 17 | A report with hundreds of exceptions takes seconds; a circle of causes in a worker never ends, in Textual itself | 2026-12-30 (#155) | the number of exceptions gets a limit |

## 給使用者的問題（主 session 縮短後轉達，2026-12-30 全部接受）

第三稿，依委員會的意見重寫（`.proj.specs/_reports/committee-2026-12-30-t-0089/`）。對應上表：1 是風險 2、3；2 是 4；3 是 8；4 是 9、16；5 是 9；6 是 10、13；7 是 14；8 是 15；9 是 12；10 是 11。風險 6、17 在 #155 的問題裡，不在這裡重問。

> epic 0006 關閉前，還有 10 項風險要請你決定。建議全部接受：多數是設定、打錯字或別的程式造成的，cantus 沒辦法全部擋下。委員會五位也這樣建議，但有三處是後來補上的，他們沒有看過：第 2 項、第 1 項的 Windows 情況、第 4 項的除錯工具。每一項都會寫進 TUI 頁或升級指南。
>
> 下面的「這台電腦」有兩個位址：`127.0.0.1` 和 `[::1]`。用 `localhost` 時，TUI 先連 `127.0.0.1`，被拒絕才改連 `[::1]`。
>
> | # | 什麼時候會發生 | 誰會拿到什麼 | 什麼時候重新檢視 |
> |---|---|---|---|
> | 1 | 兩種情況：TUI 連 `127.0.0.1` 或 `localhost`，但 server 只開在別的位址，而 `127.0.0.1` 上剛好有別的程式；或在 Windows 上用 `localhost`，server 太忙而拒絕第一次連線，而 `[::1]` 上剛好有別的程式 | 那個程式會拿到 token | 課堂上多人同時登入同一台電腦時 |
> | 2 | 老師加了 `--allow-token-over-http`。你已接受同網路的人看得到 token；這次補充後果 | 拿到 token 的人，可以執行 server 上的每一個 tool | 文件建議在老師管不到的網路用這個旗標時 |
> | 3 | 有人自己打開套件的詳細紀錄（log） | 看得到紀錄的人，可能看到 token、完整網址，以及裡面的帳號密碼 | TUI 或文件打開這種紀錄時 |
> | 4 | 含帳號密碼的網址少打了 `@` 和後面的主機 | server 網址打錯又加了旗標時，名稱剛好是那個帳號的電腦會拿到 token；proxy 網址打錯時，它會拿到原本給 proxy 的內容。某些除錯工具也會顯示密碼 | 文件出現含帳號密碼的網址時 |
> | 5 | 把帳號密碼寫在 `http://` 網址裡，但沒有用 token。和以前一樣，不會被擋下。請不要這樣放密碼 | 同網路的人和 proxy 看得到帳號密碼；網址漏寫主機時，proxy 也會收到 | 同上 |
> | 6 | 兩種少見的情況：請求在連上的瞬間被取消，之後 server 又停掉；或 proxy 的網址寫 `localhost` | 在 `[::1]` 上的別的程式，會拿到 token，或拿到原本給 proxy 的內容 | 文件寫出 proxy 網址，或 TUI 更常取消請求時 |
> | 7 | token 是常見的字，server 又送回那個字 | 看畫面的人看到它變成 `***`，就能猜出 token。頁面會建議用隨機的 token | 發現真的有人用這種 token 時 |
> | 8 | 以後的 Textual（畫面用的套件）改了當機報告的做法 | 報告可能繞過遮罩，印出含 token 的變數；現在的 8.2.8 不會。委員會以 3 比 2 決定先不做防護。0.7.3 是 Python 3.10 和 3.11 的最後一版，這些使用者可能等不到修正 | 每週測試發現新版改了做法時 |
> | 9 | 同一個 Python 程式做出兩個 TUI、連兩台 server，執行前沒有換 token | 其中一台會收到另一台的 token。請一個程式只開一個 TUI | 文件示範這種寫法時 |
> | 10 | server 只開在 `[::1]`，而 `127.0.0.1` 完全沒有回應 | 沒有人拿到 token，只是用 `localhost` 連不上；改寫 `http://[::1]:8765` 就好 | 有人回報時 |
>
> 10 項都接受嗎？如果有不接受的，請告訴我編號；那幾項會另外開票，epic 等它們處理完再關閉。

**Noted on 2026-12-30, after the answer, at point 5:** the draft above says 「網址漏寫主機時，proxy 也會收到」. The user accepted a shortened table made from it (「核准合入並全部接受」); the coordinating session says that the wider wording stood there. It is wider than what happens: with no host at all, such as `http://user:pw@/`, the proxy gets a connection and not a byte. It does get the login of `http://user:12345`, where `@` and the host were forgotten. The table above is left as the user's question was made from it.
