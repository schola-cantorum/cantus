# Epic 0006 — vulnerability chain analysis

Close-out step 1 (`docs/agents/review.md`, "Epic close-out: chain analysis"), 2026-12-30, on `main` at `2b0fbbe`, after T-0089, the last ticket.
**Status: answered on 2026-12-30. The user accepted the six as the end of this file describes them (「都照建議」); they are risks 18 to 23 of OQ-027, with the words and what reopens each. T-0100 wrote N1 to N4 into the pages, and with it the epic is closed.** The text below is as the user read it.

Method: a fresh `harness-reviewer` that had no part in the epic read the five security reports, the specs, the records, the pages and the code, and ran nothing. What can be tried on one computer was then run by the main session: `reports/close-out/chains.txt`. *Run* and *read* are marked. The numbers of risks are those of `reports/T-0089/risks.md`, where the user's words for each stand.

## Result

- **No P0, no P1.** No new way was found in which the token leaves without the flag for a computer that the user did not name.
- **What is left has one root:** cantus recognises an address, not a server (K4, risk 1). N1 to N4 are new occasions for it, and the words accepted for risk 1 and 4 do not cover them. N5 and N6 are told on the pages and were never accepted by name.
- K2, J1, J3 without the flag, and J7 for the built-in client have ended.

## The chains that need a decision

| # | What comes together | Who gets what | Grade | Seen |
|---|---|---|---|---|
| **N1** | Risk 1, risk 4, and an address that changes hands: the class server leaves, another computer gets `192.168.1.20` or its name, and a dashboard with the flag is still open, or the flag stands in an alias that is used in another network | a program there that waits on the same port gets the token at the next refresh. The pages speak of names that change, not of an address that somebody else has later | P2 | read. Run is only what it rests on: another program at the same address gets the token, and the client does not notice |
| **N2** | Risk 1 and the advice `ssh -L` (TUI page, guide C5, CHANGELOG) | (a) whoever holds the port at the far end, on a computer that several people use, gets the token; to the client the address is this computer, so nothing is refused. (b) when `ssh` ends, whoever takes the port here gets it | P2 | both run |
| **N3** | Risk 1 and the bot pages of T-0081: restart the bot after each change, watch it with `cantus tui` in another terminal | at each restart the port is free for a moment, and a program that takes it gets the token. The bot pages do not say to leave the TUI first; the TUI page and the quickstart do | P2 | the client's part run; how often the moment can be caught: not known |
| **N4** | Risk 2 on Windows: a refusal by a full queue can be brought about on purpose, and not only by a busy server | a program on `[::1]`, when the TUI starts with `localhost` | P2, low | read; Windows was not at hand |
| **N5** | "Use `https://`" and a proxy that opens it, whose certificate cantus was made to trust | that proxy reads the token. Told on the TUI page, in the guide and in the CHANGELOG; no numbered risk | P2 | run, with a control: an untrusted certificate gets nothing |
| **N6** | A crash report that is shared, and a token that stands in the student's own source beside the mistake | the readers of the report: lines of source are not masked, the message is. Told on the TUI page and in the guide; no numbered risk | P2, low | run |

**Smallest change for each:** N1, "or whoever has that address later", and to leave the TUI before the server goes. N2, not to a computer that others use as well, and that `ssh` can end by itself (that one leaves the TUI before closing a tunnel stands on the page already). N3, one sentence on the three bot pages. N4, "also on purpose". N5 and N6, a number in OQ-027. The first four are texts and belong on one lightweight ticket.

## The findings of the tickets, one by one

All 62 of `review/security-T-0085.md` to `security-T-0089.md`. "Accepted there" means by the ticket's report: they are harmless or need code of the student's own, and the user was not asked about them by name. The user's words for a risk with a number stand in `reports/T-0089/risks.md`.

| Ticket | Ended: repaired, here or by the ticket that is named | Stands, accepted by the user | Accepted there | No defect |
|---|---|---|---|---|
| T-0085 | C-01, C-03 to C-07, D-03, D-06; C-02 and C-08 by T-0088; C-09 told on the page (T-0089) | C-09, the log itself: risk 8. D-01, D-02: risk 15 | C-10, C-11, D-04, D-05, D-07, D-08 | - |
| T-0086 | C-03, C-04, C-06, C-09, N-02 to N-04; C-02 by T-0087 | C-01: risk 2, wider in N4. C-07: risk 2 and reading 1. N-05: risk 10 | C-05 | C-08 did not reproduce (`reports/T-0089/login_without_host.txt`) |
| T-0087 | C-02 with N-02, C-03, C-04, N-01, N-04; N-05 by T-0089; the pages for C-01 and C-05 | C-01, C-05 with N-03: risk 3. C-06: risk 16. C-07: risk 4, see N1 | C-08, C-09 | - |
| T-0088 | C-02, C-03 | C-01: risk 6 | C-04 to C-07, N-01 | - |
| T-0089 | C-01 to C-07 | C-04 is N5, C-03 is N6: both still to be accepted by name | - | C-08 |

## Earlier chains

| Id | Now | Covered by |
|---|---|---|
| K2, J1 | ended for this computer | another one over `http://`: risk 4 |
| K3, J2 | narrower | risks 2, 3, 10, 11 |
| K4, J4 | stands | risk 1; N1 to N3 are wider than its words |
| K5 | command: stands under OQ-026. Python: ended for clients | risk 12 for two apps |
| K7, J8 | narrower: a whole token of 8 characters or more is masked | risks 5, 6 |
| J3 | ended without the flag | with it, risk 4; "whoever the name leads to" stands in `requirement.md` only, see N1 |
| J6 | narrower | risks 9, 16 |
| J7 | ended for the built-in client | code of one's own: risks 5 to 7 |
| J9 | stands under OQ-028 | the 1 MiB and the 500 characters are unchanged |

## Combinations that were tried and give nothing new

| Combination | Why not |
|---|---|
| The mask as an oracle, and a caller of Tools who chooses words | works against a weak token only, and the caller must see the screen: risk 14 and K12. It takes a server with auth `none` that is watched with a token |
| `127.0.0.1` first, a program there, `--host 0.0.0.0` | risk 3 |
| A restart of the server and `[::1]` | the client does not go there once `127.0.0.1` has answered (`k3-*` of the harness); the port itself is N3 |
| A cancelled request (risk 10) and a restart | not reached in the app: only the request for steps is cancelled, after a whole refresh (read) |
| `api-key`, a login, the flag and an `INFO` log | adds up, makes nothing new: risks 4, 8, 9 |
| Long messages or notes and a hostile server | hundreds of exceptions need code of the student's own; the panes keep their own failures |
| Leaving with TLS work under way (T-0080) | only `atexit` functions are skipped |
| The log filter of T-0076 and a TUI in the same process | the filter is for Telegram and Discord addresses; the TUI's is risk 8 |
| A stolen token and K8, K10 to K12, K16 | its holder can run every Tool already |
| K22 or K23 and the token of the TUI | it never reaches a page in a browser |
| K9 or K15 and the script of the bot pages | the script fixes `bearer` |
| T-0093's release job and old tags | composes, outside this epic: `security-T-0093.md`, C1, C4, C8. **C4 (medium) has no ticket** |

## "Reopens when": is a condition met on `main`?

- **OQ-026:** K5's first half is met and was read again on 2026-12-30. K10's was accepted again on 2026-12-29. K8, K9, K11, K12, K15, K16, K17, K22, K23 and K1's remainder: not met. K9 is close: `ssh -L` is a relay that adds no header, and the sentences do not say to keep authentication on. K8 and K15 were read, not compared with their old commits.
- **OQ-027:** 9 and 16 are met by the letter and were put to the user (#156). 1 is met in substance by N2, if the far computer has several users. The others: not met.
- **OQ-028:** J6, J7 and J9 were met by this epic and read again. J11, J15: not met.
- Beside them: `docs/site/protocols/serve.md` shows `ssh -L 9000:localhost:8765` without the option and the address that the TUI page asks for, and the server's own advice at a refusal names `http://localhost` first.

## Not decided

- Windows: whether another account can take `127.0.0.1` with the same port beside a server there or on `0.0.0.0`.
- N1 with two computers and a real router; how often N3's moment can be caught.
- Whether anybody in a class reaches a server by `ssh` on a computer that others use. Only the user knows, and is asked below.

## 給使用者（zh-TW）

沒有找到嚴重的問題。剩下的都來自同一個原因：TUI 只認得網址，認不出後面是不是你的 server。拿到 token 的人，可以執行你的 server 上的每一個 tool。

幾個詞：**port** 是一台電腦上的門牌號碼，同一時間只能有一個程式佔用；**旗標** 是 `--allow-token-over-http`；**proxy** 是有些學校或公司用來轉送網路連線的電腦；**`[::1]`** 是自己電腦的另一個位址。

下面六種情況需要你決定。建議：1 到 4 開一張只改文字的小票，把提醒寫進頁面，然後接受；5、6 頁面上已經有寫，直接接受。

1. **server 的網址後來換了主人。** 老師加了旗標看教室的 server，server 關掉之後，別台電腦拿到同一個 IP，而且有程式在同一個 port 等著，還開著的 TUI 就會把 token 送過去。
2. **用 `ssh -L` 連遠端電腦。** 遠端電腦如果有別人在用，那個人可以先佔住 port 而收到 token。`ssh` 斷線之後，這台電腦上佔住 port 的程式也會收到。
3. **重新啟動 bot 的時候 TUI 還開著。** 重啟的那一瞬間 port 是空的，別的程式搶到就會收到 token。三個 bot 頁面沒有提醒要先離開 TUI。
4. **在 Windows 上，別人可以故意讓 server 忙到拒絕連線。** 這時用 `localhost` 啟動 TUI，token 可能送給 `[::1]` 上的程式。
5. **會解開 `https://` 的 proxy 看得到 token。** 有些學校或公司會要你信任這種 proxy 的憑證。
6. **把 token 直接寫在程式裡，又分享當掉時的錯誤報告。** 報告會印出那幾行程式碼。

另外請告訴我一件事：課堂上會有人用 `ssh` 連到多人共用的電腦嗎？如果會，第 2 項要當成更重要的問題處理。

你回答之後，epic 0006 就可以關閉；改文字的小票在 0.7.3 發佈前完成。
