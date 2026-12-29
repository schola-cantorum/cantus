# T-0081 stage 6

Two fresh `harness-reviewer` contexts on 2026-12-29, `2580608..356ffd8`: Spec (8 medium, 17 low) and Standards (1 high, 7 medium, 17 low). Neither ran
anything. The provisional coverage table was not written before the review, against `workflow.md`, stage 5; the reviewers had the first
mutation run. "Fixed" is in `1900253` unless another commit is named.

## Found while checking a finding

The page said that slash commands do not work. That holds over HTTP only: see "Departure found at stage 6" in `test-plan.md`. Neither
reviewer had named it; it came up when L3 was looked up. Fixed in `781e034`.

## Spec

| Id | Finding | Disposition |
|---|---|---|
| M1 | "any other name is an error in your code" is wrong for network errors | fixed on the three pages |
| M2 | LINE and Telegram do not name a wrong access token; empty or long replies | fixed. The HTTP status is not printed: that would change the committee's change 3 |
| M3 | nobody tells the reader to enter the folder of `bot.py` | fixed |
| M4 | Google Chat: not interim, not "your own code" | fixed: a point in the box |
| M5 | zh-tw LINE still calls the secrets "ordinary strings" | fixed |
| M6 | "tried on Linux" without evidence | run after the packet was made; see stage 8 in the ticket |
| M7 | some statements have no test | fixed for `queue_depth()`; the `spaces/spaces` sentence is gone (L1). "`send()` has no form for the later reply" stays without a test |
| M8 | other pages contradict | fixed: desktop quickstart (three copies), overview (two, and `docs/api`), serve (two), title of the Discord stub. Left: the home page's feature line names the four platforms as things to connect, which is true |
| L1 | the second Google Chat error can be avoided | fixed: sentence removed, OQ-011 has it |
| L2 | the Discord bot also answers direct messages | fixed |
| L3 | "about 30 seconds" for a reply token | fixed: "a short time"; LINE's page could not be read here |
| L4 | T-0065 also holds for Discord | the page opens no tunnel; "stop the bot when you are not using it" added |
| L5, L6 | which terminal; `import bot` needs the variables | fixed |
| L7 | the agent page also has an `answer` | fixed: a note |
| L8 | "macOS or Linux" as a requirement | fixed: Windows was not tried |
| L9 | Ctrl-C during a slow answer is untested | fixed in the text; run on Python 3.13 and 3.10, once and twice pressed: status 0, no traceback |
| L10 | tokens on screen and in the process list | fixed for Telegram's `curl`; pasting a secret into a shell is as before |
| L11 | LINE's list of events is read outside the `try` | dropped at first, fixed after `374a99b` (V3). Siblings: Telegram and Discord have no list |
| L12 | row 2's mutants survived | the run was vacuous: a background job ignores SIGINT. Harness fixed, all three caught since |
| L13, L14, L15 | row 1 without a sticker; row 7 narrow; row 5 without Discord | fixed; the port in use runs for Discord too since the first fix review |
| L16 | OQ-011 cites old lines | a dated line there; ADR-0016's citation is left, it says what was true then |
| L17 | zh-tw wording | fixed |

## Standards

| Id | Finding | Disposition |
|---|---|---|
| F1 (high) | with websockets 14 and `CANTUS_DOCS_BOT_PYTHON`, a test could call Discord | fixed: the starter depends on the version of websockets; `SSL_CERT_DIR` is empty |
| F2 | with websockets 15 the starter fails | fixed by the same rule |
| F3, F4 | the fake platform hides refused hosts and its own errors | fixed: `platform()` fails on them |
| F5, F6 | as M6, M5 | as there |
| F7 | `preexec_fn` in a process with threads | fixed: removed |
| F8 | status and provisional coverage | status set; the table came late, see above |
| F9, F10 | two races | fixed |
| F11, F12 | the docstrings promise too much | fixed |
| F13 | the name of row 10's test | fixed |
| F14 | Discord's page has untested claims | fixed |
| F15, F16, F18 | last status only; no kill at a timeout; import | fixed; the proxy's tasks still end with the loop |
| F17 | a gap between choosing a port and using it | dropped: the token check of `/health` would fail for a stranger's server; as in other tests here |
| F19, F20, F21 | duplication, shorter forms, branches per platform | partly fixed (F20); the rest dropped: `loopback.py` would have to open private helpers for about 15 lines |
| F22 | names | fixed |
| F23 | row 7 narrow; English pages' malformed blocks | fixed |
| F24 | ADR-0003 does not know this harness | the module says how it differs; an amendment of the ADR is proposed to the user, not made |
| F25 | who started the committee | added to the plan |

## First review of the fixes

One fresh `harness-reviewer`, `356ffd8..781e034`: 2 medium-high, 4 medium, 12 low. Fixed in the commit after `781e034` unless stated.

| Id | Finding | Disposition |
|---|---|---|
| F1, F6 | two new tests ran Discord's bot without the fake platform; a mutant or a regression could have called Discord | fixed: every bot starts through `platform()`. No such mutant had been run: the list held LINE and Telegram for that row |
| F2 | Telegram: the made-up secret cannot be printed once the bot runs | fixed: step 2 prints it |
| F3 | the agent page's `answer` is a function, not a tool | fixed |
| F4 | `Connect` or `Timeout` can also come from a model that `answer()` calls | fixed |
| F5 | no record of the run on Linux | in the ticket, stage 8 |
| F7, F8, F9 | hidden causes; what is sent after the check; a killed process | fixed; the output of a process that hangs is still not shown |
| F10 | SIGINT's handler of the test process is not restored | dropped: only where it was ignored, and only for that run |
| F11 | overview and serve name Discord's interactions without the limit | fixed |
| F12 | "only one of them works" and "cannot be answered" say too much | fixed: "at most one", "`send()` cannot answer" |
| F13 | the new guard does not name the page | fixed; the sentence on the later reply has no test |
| F14 | row 7 misses `python3` or `uvicorn` | fixed |
| F15 | `ChannelSendError` also means 429 or 5xx | fixed: "answered with an error" |
| F16, F17, F18 | wording | fixed |

## Second review of the fixes

One fresh `harness-reviewer`, `781e034..73ee1df`: no high, no medium, 7 low. Fixed in the commit after `73ee1df` unless stated.

| Id | Finding | Disposition |
|---|---|---|
| N1 | the guard of the gateway way names the page in one assertion only | fixed: every failure names it |
| N2 | row 7's new pattern looks at the start of a line only | fixed |
| N3 | `import bot` for Discord has no starter: with websockets 14 a page that starts its bot on import would open a connection to Discord | accepted: the empty certificate folder ends it in the TLS handshake, before a token is sent, and the test fails (read, not run). No such mutant is run |
| N4 | `bot()` takes any environment | fixed: it refuses one without the proxy |
| N5 | `Timeout` can also mean "too slow" | fixed |
| N6 | Telegram: where to get the bot token again | fixed |
| N7 | waiting for a killed process has no limit | fixed |

## Third and fourth review of the fixes

Third, `73ee1df..20dd63d`: no high, no medium, 3 low, all dropped, none concerns a page.

| Id | Finding | Disposition |
|---|---|---|
| 1 | `bot()` waits without a limit for a bot it has killed | the page's script starts no process that could keep the pipe open |
| 2 | the guard's new wrapper blames section 6 for other failures too | the original error follows in the same line |
| 3 | row 7 misses `(python worker.py &)` | no page writes it so, and the old pattern missed it too |

Fourth, `20dd63d..fc7914b`: 1 medium, 2 low. The change dropped "no traceback" for Discord on every version, and a page that starts the server as
a task then passed; the mutation run found the same (28 of 29 caught). Fixed in `6a1dfcc`: dropped only where websockets uses the proxy. The change came from stage 8: with the port in use, Discord's bot is cut
off while it calls the gateway, and websockets printed a traceback of its own in some runs with a proxy (websockets 17.4, first seen on Linux). The plan asks for "no
traceback" there for LINE and Telegram only, and that stands. Known limit: with
websockets 15 or later the Discord case does not see such a page. CI and the checkout have 14.2.

Fifth, `fc7914b..6a1dfcc`: 2 low. The comment named websockets 16 without evidence: corrected, a comment only, so not reviewed again. The other asks for a further
assertion on versions that CI does not use: dropped, the limit is named above.

## Verification by the coordinating session (2026-12-29, on `374a99b`)

It ran the three scripts with the published 0.7.2 against a fake platform of its own and found them good, and named six points. All are fixed in the commit after `374a99b`.

| Id | Finding | Disposition |
|---|---|---|
| V1 (high, older than this ticket) | LINE's step 1 cannot be done: the Developers Console has not created Messaging API channels since 2024-09-04 | rewritten from LINE's documentation, with the date read and "not clicked through"; a test keeps the old step away |
| V2 (medium, older) | "A channel secret can't be reissued" is false | fixed |
| V3 | the loop over LINE's events stood outside the `try`. L11 had dropped this, against the committee's change 2 | fixed: a list that cannot be read is reported and the bot goes on; one test |
| V4 | Auto-reply and Greeting are switched off in the Official Account Manager | fixed |
| V5 | the desktop quickstart offers its tunnel to webhooks that its server does not have | fixed in the three copies; one test |
| V6 | tests: the variable names; no promise of a reply on Google Chat's page; the docstring of `fake_platform.py` | done |

**The console steps compared with public documentation on 2026-12-29, without an account.** The pages were fetched and searched for the steps, not read from end to end:

| Page | Read | Result |
|---|---|---|
| LINE | "Get started with the Messaging API", "Build a bot", "Verify webhook signature", "Verify webhook URL", "Channel access token" (developers.line.biz) | V1, V2, V4; reissuing the access token can leave the old one valid for up to 24 hours: named on the page. Update, Verify with empty events, Use webhook, QR code: as on the page; **Edit** under Webhook URL added |
| Telegram | "Bot Features", "Bot API" (`setWebhook`, `getWebhookInfo`, `sendMessage`), the webhook guide (core.telegram.org) | `/newbot`, the ending `bot`, `secret_token` (1 to 256 characters, the header), HTTPS: as on the page. Changed: after `/setprivacy` the bot has to be added to the group again; the quoted "SSL error" is not in the documentation, now described without a quote |
| Discord | "Getting Started", "Gateway" (intents), "OAuth2", "Receiving and Responding" (docs.discord.com) | Reset Token, Public Key, Application ID, privileged intents: as on the page. Changed: the bot is added from the **Installation** page, where the documentation now does it; the advice to recreate the application for a new public key is gone, it is no secret |
| Google Chat | nothing | not compared; its box says that its steps were not run |

ADR-0003 has a dated note on how these pages are tested (F24), as the coordinating session agreed.

## Review of the fixes after the verification

One fresh `harness-reviewer`, `374a99b..1ec2e16`: no high, 4 medium, 15 low. Fixed in the commit after `1ec2e16` unless stated.

| Id | Finding | Disposition |
|---|---|---|
| M1, L15 | no stage 8 and no coverage for the changed script | run again on the last version, see the ticket; the table is renewed |
| M2 | the table names pages that the reviewer was not given (Discord: Gateway, OAuth2, Receiving and Responding; Telegram: webhook guide, `sendMessage`) | they were fetched and searched; the table says so now |
| M3 | "the same login" can be read as the way of logging in | fixed: the same account |
| M4 | no way in for the Business ID; no word on a first provider | fixed. LINE's page does not say how a new provider is made; the paragraph before the step says that it was not clicked through |
| L1, L2, L4 | Admin role; **Edit**; "before your bot" | fixed |
| L3, L7, L8 | which steps come from documentation; two more quotes that it does not have | fixed on the three pages |
| L5, L6 | Telegram: remove and add; Discord: Installation Contexts, the end of the prompt | fixed |
| L9 | the outer `try` has no comment | fixed |
| L10 | `answer()` that raises `StopIteration` may stop the worker on Python 3.10 and 3.11 | dropped: not run, rare in such a function, the same on the three pages; Python 3.12 and later turn it into another error |
| L11, L12, L13 | tests too narrow: LINE's step, links, names of another channel | fixed |
| L14 | the search for a promised reply is narrow | dropped: the sentence "There is no reply" is required, so such a page would contradict itself |

## Last review of the fixes

One fresh `harness-reviewer`, `1ec2e16..50239c7`: no high, no medium, 4 low. Two were wording and are fixed in the commit after `50239c7`: Telegram's page names the field
`last_error_message`, Discord's says that a button may have another name. They change no statement about behaviour, so they were not reviewed again. The other two were these records.
With it the fixes of this ticket had seven reviews.
