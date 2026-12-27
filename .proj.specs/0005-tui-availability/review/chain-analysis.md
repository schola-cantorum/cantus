# Epic 0005 — vulnerability chain analysis

Close-out step 1 for epic 0005 (TUI availability), run on 2026-12-27 against `main` at `2e2979f`, after the last ticket (T-0057, #122). The rule is in
`docs/agents/review.md`, "Epic close-out: chain analysis". **Status: prepared for the user. No decision below is taken, no ticket is opened, and the epic is not closed.**

## Result

- **One chain that shows only across two tickets, J13 (P2).** T-0053 accepted that an `https` server can hold the keyboard for about 0.75 s per connection with a dear key exchange. T-0052 gave every request its own connection. So such a server now holds the event loop about half
  of the time, for as long as the TUI watches it: 19 of 40 key presses took over 0.3 s, the slowest 1.6 s. A server that keeps its connections open could do this to 0.7.1 once, at the start; a hostile one closes them and could do it to 0.7.1 for a third of the time.
  So it is a known weakness that got larger, not a new one. `q` still works. It needs a hostile server with a certificate that the computer trusts.
- **Three chains that carry the credential away are wider than on 0.7.1:** J1 (K2, the system's proxy), J2 (K3, `[::1]`) and the new J3 (the name leads to another address). The cause is the same in all three: a new
  connection, and settings read again, at every request. The guide and the CHANGELOG tell of J1 and J2, not of J3.
- **K6, the crash that prints the credential, is closed for what the TUI puts there itself,** for every trigger that epic 0002 ran and for those T-0054 added. Two narrow ways are left: a server that sends the token back as a run id, before a trace request ends in a crash (J7), and a mistyped login in `--url` or in a proxy's address (J6).
- **K4 and K5 are unchanged; K7 is a little narrower** (the version field shows 24 characters of a value).
- **OQ-026:** for K8, K9 and K10 no condition holds by the readings the user confirmed, and for eight others none by the letter. **For K5 the condition holds by the letter:** "the way the client gets its credential changes", and since T-0052 the client reads
  the token at every request. Its risk is the same in `cantus tui`. The user decides how the sentence is read (decision 3).
- Nothing was found that is serious and not already described in public.

## Method and limits

- Inputs: the 65 numbered candidates of the eight security reports and four additions of their checkers (inventory below); the remarks of the `stage6.md`, `test-plan.md`, `challenger.md`,
  `reviews.md` and `contract-items.md` files, gathered by one agent that proposed 24 combinations (list below); the spec's trust boundary; epic 0002's chains.
- **Run** means run by the main session, on `main` and on 0.7.1 from PyPI with the same other packages, with a control; scripts, outputs, limits and the readings that were thrown away are in `reports/close-out/`.
  **Read** means in the code or a record. **Inferred** is said where it applies.
- Grades borrow epic 0002's scale: P1 is medium or higher with preconditions a careful student can meet, P2 the rest. Whether a chain needs a ticket depends on the boundary, not on the grade.
- **Two fresh-context reviewers** (`claude-opus-5-6`). One tried to refute the first version of this file with scripts of its own. It broke two claims, J7 ("not in any report") and J13 ("what 0.7.1 paid once"), found that J13's cost for each refresh was understated by half, that the
  proposed fix does not cover an `https://` proxy, two more ways to J2 on 0.7.1 and two more forms of J11; all were run again here with the committed scripts, and taken in. It reproduced J2 and the cause of J13 and found nothing that is serious and not public. The other checked the
  report and the retrospective against their sources; what it found on this file (J5's exit status, the readings of K9 and K10) is corrected too. The corrections were not reviewed again.
- Not run: Windows, Linux, a second machine or user account, a real proxy product, a real change of the system's proxy, a real change of a name, a terminal other than tmux, other versions of Textual or httpx.

## Trust boundaries

The spec has one paragraph (`spec.en.md:309-314`). It gives the first two rows. The third is epic 0002's T5, which this spec does not have; the last is asked by the task of this close-out.

| Boundary | Chains that cross it |
|---|---|
| T4a. A server, or anything between it and the TUI → the user's keyboard, memory, CPU, terminal | J13, J15; J14 does not reach far enough to matter |
| T4b. A caller of Tools → which run the watcher believes they read | J9, J11; J10 |
| T5. The credential → someone other than the server the user means | J1, J2, J3, J4, J6, J8 and K5 |
| T6. A watching TUI → the server's availability | none (J12) |

## Chains that move the credential

| Id | Chain | `main` | 0.7.1 | What users are told | Grade, recommendation |
|---|---|---|---|---|---|
| **J1** (K2) | T-0052 C-2 (proxy settings read at every request) + K2 (an `http://` server is asked through the proxy, on `127.0.0.1` too). A system proxy that is switched on while the TUI runs gets the token at the next refresh. The TUI's own line for a bad proxy setting asks to "check" it, and a repaired proxy leads to the same place | **run:** proxy in the environment: gets the token; system proxy switched on later: **gets the token**; with `NO_PROXY=127.0.0.1`: nothing | **run:** the same in the environment; switched on later: nothing | `CHANGELOG.md:74`, the guide `:30-33`, `docs/site/tui.md:142`; the page warns against repairing the proxy (`:40`), the line of the command does not | P2, **wider.** Under OQ-027; decision 1 |
| **J2** (K3) | T-0052 (a connection per request) + K3 (`localhost` tries `[::1]` first). A program that takes `[::1]` on the port gets the token | **run:** before the start and while it runs: gets the token; `--url` with `127.0.0.1`: nothing | **run:** before the start: the same. While it runs: nothing as long as it refreshes every 2 s, **but the token after a pause of 8 s, after a Tool that takes 7 s, or with `--poll-interval 7`**: the connection is new then too | `CHANGELOG.md:75`, the guide `:34-36`, `tui.md:143` | P2, **wider**, in that it needs no pause and no slow Tool. Under OQ-027; decision 1 |
| **J3** (new) | T-0052 C-6 (a name lookup per request) + an `http://` URL with a name. When the name leads elsewhere while the TUI runs, the new address gets the token. With `https` the certificate protects (read) | **run** (lookup replaced): gets the token | **run:** nothing every 2 s, the token with `--poll-interval 7`; after a pause or a slow Tool as in J2 (inferred) | that a lookup that fails shows "unreachable" (`CHANGELOG.md`, "變更"); not this | P2, **wider**, no entry holds it. Whoever can change what the name leads to can often read plain `http` anyway (inferred). Decision 1 |
| **J4** (K4) | the server stops, another program takes the port and gets the token, which works again when the server is back | **run:** as described; with auth `none` nothing secret is sent | **run:** same | `CHANGELOG.md:75`, `tui.md:143` | P2, unchanged. Under OQ-027 |
| **K5** | the TUI reads the variable of the own server and sends it to whatever `--url` names | **run:** same | **run:** same | `tui.md:144` | P2, unchanged for the command. In Python, clients of one process now follow a changed variable, which the guide says (N5, `:483-487`). Decision 3 |
| **J6** | T-0054 S3 (a login without `@host`: `http://stu:12345` is a host and a port, so nothing is masked) + S2 (a SOCKS proxy that breaks off ends the TUI) or any other crash: the password is in the report. In the other form of S3, a raw `/`, `?` or `#` in the password, the request with the token goes to a host with the user's name (read) | **run:** `12345` in the report | **run:** same, and the proxy's password too | no | P2, low: a typing error in a form of login that `cantus serve` does not use. Decision 2 |
| **J8** (K7) | a server repeats the credential in a field, and the TUI draws it | **run:** on all five tabs and in the reason of a `401`; the version field only in part, 24 of 43 characters | **run:** all of it everywhere | `CHANGELOG.md:76`, `tui.md:77`, `:141` | P2, slightly narrower. Under OQ-027 |

J1 to J4 share one fix with the directions the user chose on 2026-12-25 for K2 and K3 (OQ-027): an address of this computer is asked directly, and `localhost` tries `127.0.0.1` first. That would end J1 for a local server and J2 while
the server is up. J3, J4 and J8 need a decision of their own.

## Chains inside the TUI, and between it and the server

**J13 (P2; T4a).**

1. T-0053 D2-2: a TLS server with a trusted certificate can ask for a Diffie-Hellman group of 10,000 bits. The client's half costs about 0.75 s of the event loop. Accepted as "for each connection, as in 0.7.1" (`reports/T-0053/test-plan.md:97`).
2. T-0052: every request has a connection of its own. A refresh makes two, and one more for the run under the cursor. The note under C-6 speaks of the cost of a handshake as time, not as time without a keyboard.
3. So a refresh costs about 2.2 s without the keyboard, more than the default interval of 2 s, in three pieces.

**Run.**

| | `main` | 0.7.1 |
|---|---|---|
| 40 key presses in a terminal, the server keeps connections open | 19 over 0.3 s, slowest 1.63 s | 1 over 0.3 s, at 1.58 s |
| the same, the server closes each | 19 over 0.3 s, slowest 1.55 s | 13 over 0.3 s, slowest 2.39 s |
| the event loop, the server keeps connections open | held 48 % of 14 s, 0.77 s at a time | nothing after the start |
| the same, the server closes each | held 48 % of 14 s | held 37 % of 30 s |
| control: the usual key exchange | none over 0.11 s; nothing held | the same |

The client's own share of one exchange is 0.744 s with both sides in one thread (`exchange-main.txt`), so neither the harness nor the server's work explains it. With `r` pressed every 2 s during the measurement, some presses fell into a running refresh and did nothing: 4 refreshes, not 7. In the first row the TUI had not yet drawn
its first answer after 2 s.

**Bounds.** With a certificate that is not trusted the client stops before the exchange (0.000 s), so this is a hostile owner of an `https` address and not somebody on the way. `q` and every key work, late. No memory, no secret. The spec promises 1 s only for the servers it names (AC-17, AC-18), so no criterion
is broken; the purpose of the epic is touched. The CHANGELOG's sentence that known answers which stop the keys are fixed (`:70`) speaks of answers, and this is the step before one.

**Recommendation:** a ticket. The likely fix is a client that does not offer finite-field DHE: it offers four such suites today, and without them the exchange ends at once with `NO_SHARED_CIPHER` (run). Two things for that ticket: a server that has nothing else would no longer be reached; and the TLS **to an `https://` proxy** is set up by
httpcore with a context of its own, so there the hold stays, 0.74 s (run). Decision 4.

| Id | Chain | `main` | 0.7.1 | Grade, recommendation |
|---|---|---|---|---|
| **J5** (K6) | a bad setting, a broken redirect or a broken SOCKS proxy → crash → token and passwords on the terminal, status 0 | **run, the same 8 ways:** no secret in any; 7 end with status 1, and the redirect no longer ends the TUI | **run:** the token or a password in all 8, status 0 | **closed** by T-0054 and T-0053, for what the TUI itself puts into the report; the rest is J6 and J7 |
| **J7** (T5) | J8 (the server sends the token back) + a crash (S2) → the token in the report. T-0054 DR-4 (`reports/T-0054/stage6.md:87`) says that a crash of a trace request prints the run id in full | **run:** in the report when the token is the **run id** and a trace request breaks off; in no other field, 5 of 5 | **run:** the same, and through other fields in 3 of 5 | P2, low, narrower. The server has the token already; the harm is a report that is shared. `tui.md:43` and the CHANGELOG tell people to read a report first. Decision 2 |
| **J9** (T4b) | a caller of a Tool uses an argument name of over 1 MB → T-0053's limit → the watcher cannot read the steps of that run | **run:** `response too large`; the roll-up stays at 2 kB and every other run readable; 5000 spaces or 60,000 names do not hide the steps | **run:** the steps are shown | P2, new with this epic, visible, only the caller's own run. The spec says so and accepts it (`spec.en.md:310-312`). Nothing more, or one line with decision 2 |
| **J10** (T4b) | `cantus serve` runs a Tool in its own event loop + the 5 s deadline → while a Tool runs for 14 s the Dashboard cannot be refreshed | **run:** `/introspection timed out`, keys work, up again afterwards | **run:** `server unreachable`, a wrong reason | not a chain of its own: an honest slow Tool does it. `main` is better. An input for epic 0003 (async core), which decides how `serve` runs a Tool. Nothing here |
| **J11** (K18; T4b) | the server's list holds 100 runs, and a call whose body cannot be read is noted as a run and never closed → a caller decides what the watcher sees of the past | **run, three forms:** 105 more calls push the watched run out, and the Inspector goes to the first row, with the right header and no notice; a call and 100 others take 0.1 s, so between two refreshes a run can come and go unseen; after a body that is no JSON, Health says `running 1` and the Tool is marked as in use, although it never ran | **run:** the same three | P2, low, unchanged: `cantus serve` does this. It needs a caller who may run Tools. K18 had left "a watching TUI" to this epic. Decision 2; the third form is an input for epic 0003 |
| **J12** (T6) | a connection per request + a short interval | **run:** as many connections as requests, 10 in 10 s at the default, 1907 at `0.01` | **run:** the same number of requests, no new connection | crosses nothing: who can do this can send requests anyway; the shortest interval is longer than before (T-0068). Nothing |
| **J14** (T4a) | 1 MiB of dear JSON in all three answers + every pane full (T-0053 `stage6.md:154`, T-0056 A-1, T-0055 C4) | **run in the pilot:** longest hold 0.09 s, 5 % of the time; what the terminal costs is not in it | **run:** 0.10 s, 5 % | the sum is no more than its parts for this shape. The slowest known shapes were measured by T-0053 (up to 1.1 s, one result) and T-0056 (0.92 s) alone and **not** together. Nothing |
| **J15** (T4a) | the mouse selection stays at its place (T-0055) while a refresh changes the text below it → `Ctrl+C` copies what the server put there last | **run in the pilot:** copies the new text | **run:** same | P2, low, not new, not named in any record. The copied text is what is marked on the screen, with control characters escaped (read). Decision 2 |

## OQ-026: does a condition hold on `main`?

`conditions-main.txt` differs from T-0059's output only in line numbers, one more page searched (the 0.7.2 guide), and lines that were read again here. `cantus/serve/` differs from the 0.7.1 tag only in `channels/_realtime.py` (T-0066), and
`docs/site/protocols/` not at all.

| Chain | Holds? | Why |
|---|---|---|
| K1's remainder, K17, K22, K23 | no | the serve page is that of 0.7.1 and names all four |
| **K5** | **by the letter, yes** | "the way the client gets its credential changes (OQ-027)": from the environment as before, but at every request and no longer once (T-0052, guide N5). What the command does is the same (run). "A page recommends watching several servers": no, the guide says how to keep two clients apart |
| K8 | no, by the reading the user confirmed | the flag, `/events` and persistence are unchanged; no new page shows both |
| K9, K10 | no, by the readings the user confirmed | no new page recommends a relay without authentication, no relay was measured to carry a mark, no page shows a student's route behind a tunnel without a check of its own; OQ-011 is open. `conditions.py` does not search for "reverse proxy", so the Discord page was read by hand: its sentence still says to keep bearer on |
| K11 | no | the opt-out is unchanged; the new hits on containers are about Discord and `h11` |
| K12 | no | no ticket limits or generates tokens; the repository has no issue |
| K15, K16 | no | `_guard.py` and the `GET` routes are unchanged; no page shows a student's `GET` route that changes state |

The table is read by a person before the release anyway (OQ-026, "Revisit when"). The other chains of epic 0002: K13, K14, K19, K21 do not touch the client; K20 is about the 0.7.1 guide. The `h11` stall of `cantus serve` (known issue, `serve.md:208`) is unchanged: T-0053's check protects
the client only, and a TUI that watches a stalled server says `timed out` (inferred from J10).

**OQ-027** is not due yet: no epic has entered stage 1 or 4 since 0.7.1. T-0068 joined this epic after its stage 4 without a stage of its own. The next to reach one is `0003-async-core`, at its stage 4.

## Decisions for the user

`review.md` wants a ticket for each chain that crosses a boundary before the epic is called done. J1 to J4, J6 to J9, J11, J13, J15 and K5 cross one. J1, J2, J4 and J8 rest on OQ-027's exception. For the rest something has to be said.

1. **J1, J2, J3: does OQ-027's exception cover the wider form, and J3?** Recommended: yes, written into OQ-027, and the work gets a small epic of its own right after 0.7.2, before epic 0003's stage 4. One reason: the directions for K2 and K3 are chosen (J3 has none yet), and the
   guide already admits the risk is wider. If nothing is decided, J3 has neither ticket nor exception and the epic cannot close.
2. **J6, J7, J9, J11, J15: accept, in OQ-026's form?** Recommended: yes. Proposed conditions: J6, when a page shows a login in `--url`, or a ticket changes how the URL is masked; J7, when what a crash report shows changes, or the page no longer says to read it first; J9, when the 1 MiB limit or what a trace says changes; J11, when the length of the server's list, what it notes for a body that cannot be read, or what the cursor does
   changes; J15, when a page advises copying from the dashboard, or cantus gets a copy function. If nothing is decided, the epic cannot close.
3. **K5's condition:** recommended reading: "the place the client gets its credential from changes, or it is meant to send it anywhere but to `--url`", so it does not hold (J1 to J3 are accidents of the network, held by OQ-027) and K5 stays accepted; K5 joins the work of decision 1. If nothing is decided, K5 counts as reopened.
4. **J13: a ticket, and does 0.7.2 wait for it?** Recommended: open it. Fixing it before 0.7.2 is the better order, because this release is the one that promises working keys; but 0.7.1 has the weakness too, so shipping first with one line in the known issues is defensible. If nothing is decided, the epic cannot close.

## Finding inventory

Candidates by report. "In the ticket" means fixed, dropped with a reason or refuted there, and read again here without finding a partner.

| Report | Items | Feed a chain | Others |
|---|---|---|---|
| T-0052 | C-1 to C-9, two of the checker | C-2 → J1; C-6 → J2, J3, J12, J13; C-1 → J5 | C-3 text fixed; C-4, C-5, C-8 floors and extras; C-7 accepted, gone; C-9 refuted; the checker's token on the client fixed (J5), its count of sockets corrected |
| T-0053 | S7-1 to S7-7, one of the checker | S7-7 → J1 (the token has gone out in clear by the time `302` shows; the page says so); S7-6 → J14 | S7-1, S7-2, S7-3 fixed; S7-4, S7-5 accepted; the checker's is T-0056's, fixed |
| T-0056 | S-01 to S-11 | S-03, S-09, S-10, S-11 (what the watcher can miss) were read with J9 and J11: a caller of `cantus serve` controls argument names only, so they stay with a hostile server, which can lie anyway | S-01, S-02, S-05 fixed; S-04 accepted; S-06, S-07, S-08 refuted, S-08 is part of J11 |
| T-0049 | C1 to C6 | C5 → J3's neighbour: lookups that never end fill threads, bounded; C6 → J4 | C1 done in T-0055; C2 → J5, done in T-0054; C3, C4 fixed |
| T-0055 | C1 to C9 | C1 → J15 (what is left of a selection); C4 → J14; C6 → J11 | C2 fixed; C3 measured later; C5, C7 accepted; C8, C9 text fixed |
| T-0054 | S1 to S6 | S2 → J6, J7; S3 → J6; S1 → J7 (what is left of it) | S1 fixed; S4, S5, S6 text or kept |
| T-0068 | C1 to C6 | C5 → J12; C1 (a login in the frames of `run_tui`, seen only by tools that print variables) was read with J6 | C2, C3, C6 kept; C4 fixed |
| T-0057 | F1, F2, F4 to F12, X1 | F1 → J1, J2; X1 → J8; F2 → J7 for a client of one's own | F4 to F7, F9, F10, F12 text fixed; F8, F11 refuted. F3 is not in the table: the report says in words that one more point was about wording |

9 + 7 + 11 + 6 + 9 + 6 + 6 + 11 = 65 candidates, and four additions (two in T-0052, one each in T-0053 and T-0057).

**The 24 combinations** proposed from the stage-6 files and the plans, in the order of that list: 1 → J2, J4. 2 → J1. 3 → J1. 4, 5 → J6. 6 → J7 (by the run id; DR-3 itself has no known trigger). 7 → K5. 8 (a login and tools that store variables or logs) → J6's
neighbour, needs a tool the student adds. 9 (an `httpcore` that names its events otherwise: the request goes out before it is refused) → the token goes to the server the user named; no boundary; read. 10 → **J13**. 11 → J14. 12 (a SOCKS proxy chooses when the TUI ends, with a long
run id in the report) → J7; the text is escaped. 13 → J15. 14 (silent resolver, then `q`: the prompt comes late) → disclosed, `tui.md:67`; read. 15 (a client of one's own stops the refreshes silently) → the student's own code; guide A2. 16 → J11. 17, 18,
19 (what is left out, an imitated last line, look-alike names) → need a hostile server, which can lie without them; `tui.md:111`. 20 ("no recorded steps" when the server was not reached) → disclosed, `tui.md:94`. 21 → J9. 22, 23, 24 (many connections, a held key, no pause after a time-out) → J12.

## 給使用者（zh-TW）

- **要兩張票合起來才看得出來的一條（J13）**：惡意的 `https` server 可以用很貴的金鑰交換讓 TUI 停住。T-0053 當時接受了，理由是「每條連線一次，和 0.7.1 一樣」；但 T-0052 讓每個請求都重新連線。
  結果是只要還在看這種 server，大約一半的時間按鍵沒有反應：40 次按鍵有 19 次超過 0.3 秒，最慢 1.6 秒。0.7.1 也有同樣的弱點，只是輕一些。`q` 還是有用，也沒有洩漏任何東西。前提是那台 server 有你的電腦信任的憑證。建議開票，能在 0.7.2 之前修最好。
- **token 的去向**：因為每個請求都重新連線、重新讀設定，「執行中才打開的系統 proxy」「執行中才佔用 `[::1]` 的程式」「執行中名稱改指向別處」這三種情況，現在的 `main` 都會把 token 送過去，0.7.1 只要一直正常刷新就不會（暫停過，或 Tool 跑太久時也會）。前兩種升級指南已寫明，第三種沒有。
- **當掉時印出 token 的問題修好了**：0.7.1 的 8 種觸發方式都試過，現在一個都不會印出來。剩下兩個很窄的情形：server 把 token 當成 run id 送回來之後又當掉（J7），以及 `--url` 的帳號密碼漏打主機（J6）。
- **要你決定的四件事**在上面「Decisions for the user」。第 1、2、4 項沒有決定之前，照 `review.md` 不能說 epic 已完成。
