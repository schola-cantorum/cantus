# T-0088 test plan (settled by the committee; the user accepted the five decisions)

Ticket: `.proj.tickets/0006-token-recipient/T-0088-mask-the-token.md`. Base: `main` at `dc1d806`, with T-0086 and T-0087 in it. Rules: `../../ticket-rules.md`; readings are its section 2. The objections to both drafts and the answers: `challenger.md`.

**Settled by the committee** on 2026-12-29, at `49cf792`: approved 2 (Neon, Sonnet), approved with changes 3 (Astra, Sol, Opus). Its seven changes are in the text below, listed under "Changes of the committee"; the record is `.proj.specs/_reports/committee-2026-12-29-t-0088/`. Question that delegates it: 「要核准合入 PR 134（`ae76df9`），並且九題都照建議嗎？」, row 3 below it 「之後才開的票，測試計畫也由委員會審定，到 epic 0003 開始為止」; answer 「核准合入，九題都照建議」 (2026-12-29, relayed by the coordinating session; T-0079).
What the briefs to the authors held: the order of the tickets, a reading by a challenger, rows 16 and 17; for draft 2 also a measurement that broke draft 1's report, and the coordinating session's preference among the challenger's alternatives. **The user has not read it.**
The coordinating session wrote the briefs, so it only collected the votes.
**It took effect with the user's answer to the next section** (`docs/agents/workflow.md`, stage 5: a departure from a spec, a design that users see), 2026-12-30, relayed by the coordinating session. Question: 「要核准合入 PR 153（`77e8534`）、接受 T-0088 的五件事，並啟動新的 session 實作 T-0088 嗎？」. Answer: 「核准合入並全部接受」. Number 3 as told to the user: three lines for each CSS mistake, ten at most, only whole ones, and how many were left out.

## 使用者決定的事（五題都接受，2026-12-30）

第一個測試寫下去之前要回答。這裡說的「當機報告」，是 `cantus tui` 當掉時印在終端機上、學生會貼給別人看的那一段文字。

| # | 決定 | 建議 | 接受的代價 | 不接受會怎樣 |
|---|---|---|---|---|
| 1 | 限制報告的長度：每則訊息最多 10,000 個字元；一個例外附加的備註（note）合計也是；全部訊息合計 50,000，超過之後每則只留 80；`SyntaxError` 指出的那一行最多 500。切掉的地方用 `…` 表示 | 接受 | 超過約 100 行的訊息，後面看不到 | 維持 0.7.2：訊息很長時，程式可能卡住很久，按鍵都沒有反應 |
| 2 | 報告裡的訊息不再上顏色；程式碼的部分照舊有顏色 | 接受 | 訊息裡的數字和網址、`SyntaxError` 的那一行不再特別標色 | 短短一則特製的訊息也可能讓程式卡住很久，只限制長度擋不住 |
| 3 | CSS 寫錯時，每個錯誤改用三行文字說明：在哪裡、錯在哪、那一行 CSS（每行最多 500 字元），一次最多列十個錯誤；只列完整的，並寫出省略了幾個 | 接受 | 看不到那一行的前後兩行，也沒有補充說明 | 照原本的畫法，長行會先被切斷，token 可能剩下一截沒遮到 |
| 4 | 例外互相指來指去時（A 的原因是 B，B 的原因又是 A），每個只畫一次 | 接受 | 沒有 | 維持 0.7.2：程式永遠停在那裡。在背景工作（worker）裡發生時，是 Textual 自己先卡住，接受了也擋不到 |
| 5 | 學生自己用 `panic()` 或 `exit(message=…)` 印出來的話，不遮 token，並在頁面寫明 | 接受 | 把 server 的回應直接印出來，token 就會出現 | 要遮就得改掉程式自己要印的文字，和 0.7.2 不同 |

委員會對五題的建議都是接受（5：0；第 3 題 4：1，另一票的建議已經採用）。

仍有的限制，不需要另外決定，但請知道：
- 太短、被拆開、截短或換過編碼的 token 不會遮（#136 已接受）。
- 遮住也會洩漏一點：畫面上的字變成 `***`，就等於告訴別人猜中了。所以 token 要用隨機產生的長字串，不要用單字或 8 位數字。
- 例外的個數沒有限制：一次當掉有三百個例外時，報告要一到三秒。
- 放在例外群組（exception group）裡的 CSS 錯誤，沒有第 3 題的說明。

## Changes of the committee

1. Rows 1 to 3 are judged by the text on the screen, with the type of the field kept (the measure above the rows, row 3).
2. Row 9: with the token `completed`, Health still counts the runs that have ended.
3. Row 14: the notes of an exception never have more than 10,000 characters together; the 80 are only for what comes after the 50,000 of the report.
4. Row 14 names the cases that the 2 s are for. The chain of 300 is recorded and not judged.
5. Row 14: inputs that are not public are in no test, no CI and no file of the repository. The coordinating session runs them at stage 8.
6. Row 15: members of a group that are each other's cause.
7. Row 18: only whole mistakes are listed, and the number of those left out is right.

What the members leave as a doubt: the report rests on the inside of Rich and Textual, and a new version is noticed by our CI, not on a student's computer; and changing the exceptions for a moment is what the design gains least from.

## What changes

1. **A mask** is made with the token, once, and hangs beside the header in the private object that T-0085 made. It is two functions, so nothing that prints it shows the token. The token is masked without the spaces at its start, when it then has 8 characters or more.
   - *For values that are drawn:* the plain token, from left to right, and no more of the value than the limit needs (reading 7).
   - *For messages:* the whole text, each written form (reading 9), the longest first.
2. **The seven panes.** The app gives each of its panes the mask of its client. A pane makes its text through one object (`Bounded`), which masks first, then escapes and cuts. The id of a run is masked where it is shortened to 8 characters. Numbers are masked as their text (reading 6). What the app does with a value goes by the value that came; whether the header of the Inspector has to be drawn again goes by the text that is drawn.
   The public helpers, a pane that a program makes itself, and an app with another client get no mask (TR-50). A client that never ran its constructor has none either (reading 15).
3. **`FetchResult.error`:** the `detail` of a refusal and the message of a library are masked before they are cut. The fixed texts, the type in front and `HTTP 401` are not (reading 8). `FetchResult.data` is as it came.
4. **The messages of a report,** those of every exception that is drawn, its notes, the members of a group, the line and the message of a `SyntaxError`: masked, then escaped as on the screen, then cut at 10,000 characters, never inside an escape, with `…`. Line breaks stay, a tab becomes spaces (readings 10 to 12). All notes of an exception together have 10,000 as well, all messages of a report 50,000; only what comes after those 50,000 gets 80 each. The outermost come first.
   The line of a `SyntaxError` is cut at 500, because laying it out is slow on the lowest version of Rich.
5. **Rich prints them as they are.** A message goes to Rich as a `Text` of our own that has no colours and refuses to be searched for them. Rich takes such an object where it takes a string. The arrow under a `SyntaxError` follows its place in the masked line.
6. **A mistake in CSS** is told from the fields of Textual's error, before anything is drawn: for each mistake the place, the sentence and the line of CSS, each masked and cut at 500 characters. Ten mistakes at most, and only whole ones: when the next does not fit into the 10,000 characters of a message, the list ends with `and N more`. Tags of markup are taken out of the sentence, and it is masked before and after that, because they can stand inside the token. The same for a mistake that led to another exception; not for one in a group. This replaces the drawing of reading 11.
7. **A circle of exceptions:** the link that closes it is taken away while the exceptions are read, and put back, also when that fails. `raise e from e`, which Rich handles, is left alone.
8. A client whose `_credential` is not ours, because a subclass has an attribute of that name, has no known token, as in reading 15.

**Interface.** Points 1 to 3 and the masking in 4 are items 8 and 9 of section 4 of the matrix and the readings, approved by the user with #136. The rest is in the section above. No new name, option or dependency. New private ground: the `copy`, `highlight_regex` and `rstrip` of Rich's `Text`, the fields `read_from`, `start`, `code` and `errors` of two classes of Textual. If one changes, a report is LEFT-OUT or coloured, and rows 12 and 14 fail in our CI.

## Measured

A throwaway prototype on `main` at `3ace1e6`: `probes/mask.diff` and `probes/crash.diff`. macOS; the newest packages (Python 3.13, Rich 15.0.0, Textual 8.2.8) and the lowest (3.10, 14.2.0, 8.0.0). These are measurements of the shapes named, no proof for every text; that is what the limits are for.

- **What masking looks at** (`mask.*`), tokens of 8, 32 and 200 characters, limits of 80 and 500: for a value that is almost the token again and again L + n; for one that is nothing but tokens (L / 3 + 1) n. Both within reading 7. At most 0.11 ms for one value.
- **A report** (`report_cost.*`): fifteen kinds of text of 1 MB, and seven crafted ones that two challengers found, as a message, in notes, in a `SyntaxError` and in CSS, at a width of 100: at most 0.18 s. Widths of 1, 2 and 300: at most 0.11 s.
  With colours, as in 0.7.2 and in draft 1, a short message can take very long, so a limit on the length alone does not help.
  10,000 notes 0.02 s; a group of 100 raised members with 1 MB each 0.51 s; 40 groups in each other with a long message each 0.16 s; a chain of 300 raised exceptions with 1 MB each 1.4 s, on the lowest 2.7 s.
- **The token across every cut,** at 228 places, in both kinds of CSS mistake and in a message: no piece of 6 characters is left. With a tag of markup inside it, it is not put together again.
- Both circles have a report with each exception once, and the exceptions are as before, also one that refuses to be changed; `raise e from e` has its report. A message of exactly 10,000 characters has no `…`. `SyntaxError()` has a report; today it is LEFT-OUT.
- The pane with 999 edges that lead to a label of 900,000 characters: 10 ms with the mask, 7 ms without (`cost.py.txt`).
- **The harness** (`harness.txt`): all 23 `k7-*` pass on both sets. **`k7-costly-answer` is not settled:** on a busy computer (load 56 to 76 on 8 cores) `q` took 0.3 to 0.8 s with the mask and 0.3 to 0.5 s without, in turn, and once 1.4 s. Stage 8 runs it on a quiet computer, in turn with `main`. On 3.10 Rich draws no members of a group, so `k7-crash-exception-group` says less there. Not run: Linux.

## Rows

New file: `tests/tui/test_masked.py` (M); reports go into `test_crash_report.py` (C), in a process where the app has to run. "A server that repeats" answers with the token that it got, in every field. A pane counts only when it was drawn with the mask in it. Tokens are random, 8 to 32 characters, if a row says nothing else.
**The measure of rows 1 to 3:** what stands on the screen. A field of text is drawn as the same pane without a mask draws the same value with `***` in place of the token. For a number the expected text is written out, `***` or `9***9`: a count that was made text before it reaches the pane would be drawn `?`.

| # | Kind | Test intent | Where | AC, TR, finding | Boundary conditions, mutation |
|---|---|---|---|---|---|
| 1 | R | Each field of each of the seven panes is drawn with `***` | M, headless | AC-07, TR-40 | a table of every field that a pane reads, names of arguments, both ends of the arrows of Dataflow: the value is the token, holds it once, and twice. Mutations: each of the seven panes gets no mask |
| 2 | R | Masked before cut and escaped | M | AC-07, TR-41 | the token across character 8 of a run id, 24, 80, 500, and 120 of a `detail`; beside an escape; `***` cut in the middle; a `source` that changes behind character 80 of the raw value but inside what is drawn: the header follows. Mutations: cut first; the header compares raw text |
| 3 | R | A number is masked as its text, in a column for counts too | M | TR-42, reading 6, V2-4 | `12345678` and `9123456789` as `int`, in every column for counts; as `float` in the fields that take one; never `?`; the depth in Health. Counts that the TUI makes itself are not masked. Mutation: a masked number counts as malformed |
| 4 | R | Which tokens are masked | M | AC-07, TR-44 | 8; 7; a space and 7; a space and 8 (`bearer`); `api-key`; no token. Mutation: the spaces count |
| 5 | R | Masking looks at no more than the limit needs | M, at the pane | reading 7, V2-2, C2-13 | a `str` that counts what `find` passes over, stays itself through `str()` and slices, and raises at every other way to read it; both kinds of value; a token at the end of the limit; the pane and a `detail` are full of `***` up to their limit. Mutations: `replace` on the whole value first; the search starts anew at each character; `Bounded` asks for the whole value |
| 6 | R | The costly answer is drawn, and `q` ends the program within a second | M, in a process, run alone | AC-07, TR-59, V2-2 | the label almost the token again and again, 999 edges; the second holds on Linux and macOS, 3.10 to 3.13, on a computer that is not busy. Red today because the mask is not there. Mutation: as in 5, the first |
| 7 | R | `FetchResult.error`: `detail` and the message of a library | M, a server that speaks bad HTTP | AC-07, TR-43, C2-8, C2-13, V2-14 | a header line that h11 quotes as `repr`; tokens with `\`, `'` and both; the token across character 500. **Never changed:** `timed out`, `client closed` and the other fixed texts with a token that is that text; the type in front, with the token `RemoteProtocolError`; `HTTP 401`. Mutations: only the plain form; the whole line is masked |
| 8 | R | The written forms | M | reading 9, V2-15, C2-9 | as it is, `\` doubled, `'` as `\'`, percent-encoded, `.` as `%2E`; one form that holds another, with a token that begins with `\` and one that begins with `'`. A `repr` of a `repr` is not promised: the test says so. Mutation: the shortest first |
| 9 | G | What the TUI does goes by the value that came | M | AC-09, TR-48 | the id is the token: the request has it, the row stays selected through a refresh, two ids that look alike when masked are two runs; `active` with a Tool named like the token; edges between nodes whose ids are the token. Tokens that are words of the protocol: `completed` (the run has ended, and Health counts it), `timed out` and `response too large` (not asked again). Mutations: the app keeps the masked id; `active` compares masked names; the edges are joined by masked ids; "ended" and "too large" are read from masked text |
| 10 | G | `FetchResult.data` is as it came | M | AC-09, TR-49, C2-13 | all three calls. Mutation: the body is masked |
| 11 | G | Where no token is known nothing is masked | M | AC-09, TR-50, readings 14, 15, R2-12 | the public helpers; a pane made by hand; a pane that a subclass adds; a client of one's own, and one that wraps an `IntrospectionClient`; a subclass that did not call its constructor, and one with a `_credential` of its own: the app runs. Mutations: the mask is for all panes of the process; any `_credential` is taken for ours |
| 12 | R | A report has `***` and no piece of the token, wherever a message stands | C | AC-08, AC-06, TR-46, 55; readings 10, 12; R2-2, R2-10, V2-19 | message; notes; cause; context; member of a group and of a group in it (3.11 and later: Rich draws none before, and the test says so); `SyntaxError`, its line and its message, with the arrow under the same character as before; an exception with `__rich__`; before `on_mount` with a client that was given; escape sequences around and inside the token (then the pieces show); a line break stays; a tab. Notes of a cause are never drawn by Rich. **Control, the third of AC-06:** without the masking the token stands there. Mutations: each place left out; the arrow keeps its old column |
| 13 | R | The TUI's own words, file names and lines of source stay, also when the token is such a word; in a message it is masked | C | AC-08, TR-47 | the tokens `Traceback`, `dashboard`, `on_mount`; a token in the source shows. Red: the message. Mutation: the finished report is masked |
| 14 | R | No text makes a report slow, and a long one is cut | C | the ticket; C-02 of `security-T-0085.md` | **the way:** nothing asks Rich to look for colours in a message, in none of the five places: Rich's own search is replaced by one that counts, and is seen to be called for the rest of the report. **The cut:** exactly 10,000 is whole and has no `…`, one more has it, with line breaks too; a token across it; inside an escape; notes keep their line breaks and share one limit, also a first of 9,998 and a second of 200 characters; the sixth long message of a chain has 80; the line of a `SyntaxError` 500, with the arrow behind the cut as well. The lengths that Rich gets are checked, not the time. **The time,** under 2 s each on Linux, macOS and Windows, 3.10 to 3.13: one message of 1 MB of each kind in `report_cost`, the same as notes, as the line and the message of a `SyntaxError` and in CSS; the `SyntaxError` once more with the lowest Rich (the job of T-0034). The chain of 300 took 2.7 s on the lowest and is recorded in stage 8, not judged. Mutations: a plain string is given to Rich, for each place; cut before masking; each of the four limits gone; the 80 also for notes; no `…`; a `…` too early |
| 15 | R | Exceptions that lead back to themselves | C, with a limit of time | the coordinating session's check of #148 | by cause and by context, of two and of three: each once, status 1, and links and `__suppress_context__` as before; one that begins behind the first exception; one that refuses to be changed half-way: put back all the same; a long chain without a circle is whole. **G:** `raise e from e` has its report, as today; two members of a group that are each other's cause (3.11 and later) are drawn once each, in time, and the links stay. In a worker Textual itself loops, before us: not promised. Mutations: no look; the link is not put back; not put back after a failure; an exception that is its own cause counts as a circle |
| 16 | G | Three changes of T-0085 that no test noticed | C | the same check | several words given to `panic()` at once are all printed; `[brackets]` in the text of `exit(message=…)` are printed as they are (`panic()` reads markup, as Textual's does); the terminal rings at a crash. Mutations: `[-1:]` in place of the number of words; the console reads markup; no bell |
| 17 | R | Nothing shows the token of a client, the new parts included | `test_token_kept.py`; M | AC-06, TR-36 | red: `body` and what one copies from a pane have `***`. Held already: `repr` and `vars` of the client, of its private object, of the mask and of each pane. Mutation: the forms stand in an attribute |
| 18 | R | A mistake in CSS | C | reading 11 as changed; R2-2 | the twelve cases of today: place, line, column, sentence, the line of CSS. The token in the line, in the sentence and in both kinds of error, at every distance around 500 characters and at a width of 80 columns; one with `;`; 1 MB of CSS; eleven short mistakes: ten and `and 1 more`; eleven with lines of nearly 500 characters: only whole ones, each with its three lines, and the right number behind them; a mistake in a variable; a mistake that is the cause of another exception; `[b]`, `[/]` and `[]` inside the token. No address of an object, no tag of markup. Mutations: Textual's drawing; cut before masking; not masked again after the tags are gone; only the first exception is looked at |
| 19 | R | A `SyntaxError` without words | C | found by a challenger | `SyntaxError()`, `SyntaxError(5)`, a line that is `bytes`: a report; LEFT-OUT today. Mutation: the value goes to Rich as it is |
| 20 | R | The pages say what is masked and what is not | `tests/docs/test_tui_page.py` | AC-10, TR-70, 45, 47, 50, 51; R2-1, R2-3 | "from version 0.7.3 on", both languages; see "Texts" |
| 21 | P | the texts below | - | AC-10 | - |
| 22 | R | A host is judged as it is looked up | `test_no_token_over_http.py` | AC-03; check of #153 | `xn--127-.0.0.1`, read as `127.0.0.1`, `localhost` and `::1`: refused, nobody asked. With `idna` 2.8 by hand. Mutation: the decoded host |
| 23 | G | `IntrospectionClient`, `CantusTUI` and `run_tui` refuse without the argument | the same | AC-04; check of #153 | both modes. Mutations: each default is True |
| 24 | G | No variable of the environment stands in for it | the same | AC-04; check of #153 | our code reads the token's variable and no other. Mutation: another one is read |

Rows 22 to 24 were added on 2026-12-30. They are from the coordinating session's check of #153, which asked for them in this branch in its brief for the implementation, each with a test; the committee has not seen them. Tests of time count seconds of the processor since stage 6 (`stage6.md`, S-02).

TR-52, which the ticket lists under AC-08, is covered by T-0085's test of the log.

### Tests that change on purpose

- `test_crash_report.py::test_the_drawing_of_a_css_mistake_has_no_colour_code` calls the function that goes; row 18 takes its place. The other 75 cases of that file, and all of `test_token_kept.py`, pass with the prototype.
- All of `tests/tui` ran with the masks on T-0087's prototype: 76 cases of 14 tests fail, the same that T-0087's plan lists (`probes/failing.txt`). They run again on this ticket's base before the first test is written.

**Tests that could go on passing and show nothing:** those that look for a token in a pane, a result or a report and are glad not to find it. Each has a control today that finds it; a control in which a **server** sends the token would find `***` from now on. Every control is run by itself before the product changes, and `stage6.md` lists them.

## Texts (row 21)

- `docs/site/tui.md` and its mirror: the item "On the screen" and the list "These can still be in it" of a crash report. Masked: at least 8 characters, whole, as it was sent. Not masked: split, shortened, in other case or encoded; `FetchResult.data`; widgets and clients of one's own, a subclass that makes its own `FetchResult` included; `panic()` and `exit(message=…)`; a report that Python itself prints, when a client of one's own fails while the app ends; names of types and of files in a report.
  It does not say that a token which was split looks split: some characters inside it are invisible.
- **What masking tells:** whoever watches the screen sees whether a guess was right, so use a long random token, no word and no number, of letters, digits, `-` and `_` only: a worker of Textual quotes a message once more, and with `\` or `'` the token is then not found. With a command that makes one. The advice for 0.7.2 or older stays.
- The page on reports: messages without colours, the limits; CSS mistakes in three lines.
- Docstrings: `client.py`, `_text.py`, `_crash.py`, `CantusTUI`, `HealthPane` and `PermissionsPane` ("never contains a token").
- The contract list in the ticket's Comments: item 8 and the rest of 9, and points 4 to 7 above; `FetchResult.error`.

## Stage 8

The ticket build, three environments, control `2580608`: every `k7-*`, and the cases of T-0085 to T-0087. `k7-costly-answer` runs alone. New case, also run on the control: `k7-crash-long-message`, 1 MB of letters in an exception, the report within 2 s; the control is stopped after 20 s.
**The inputs that are not public** are run by the coordinating session, outside the repository, with the newest and the lowest Rich. The record has the versions, how many there were and the slowest time; without that run it says "not verified". `cantus tui` on Windows is not run.

## Risks and what stays open

- Accepted by the user with #136: a token that is shorter, split or encoded is not masked. Masking shows a weak token.
- A server that knows the token can make a pane full of `***`. It could fill it with anything before.
- **The number of exceptions in one report is not limited,** nor the time that Rich needs for the lines of source of each. No way was found for a server to raise many.
- While the exceptions are read, another thread, or the `__str__` of one of them, does not see the link that closes a circle.
- Textual is asked to make the CSS error before we see it, and `run_test()` hands the exception on; what they need for a long text is theirs.
