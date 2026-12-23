# Epic 0002 — vulnerability chain analysis

Close-out step 1 for epic 0002 (serve hardening), run on 2026-12-23 against `main` at `76aec0f` (tickets T-0036 to
T-0042). The rule is in `docs/agents/review.md`, "Epic close-out: chain analysis". **Status on 2026-12-23: decisions 1 to 4 are taken by the user, and
decision 5 in part by the user and in part by the coordinating session; each has its outcome under it (T-0059, T-0063). The user agreed on
2026-12-23 to close the epic, and it is closed ("What the epic needed").** Corrected on the same day after the coordinating session's independent check of
PR #106; what that check added is marked (check).

## Result

Except where a later date is given, this file describes `76aec0f`, before T-0060 and T-0061: the lines it cites and what it says the pages do not say are of then.

- **Nothing found makes 0.7.1 worse for a user than 0.7.0**, with two small exceptions: K7 (one more place where a hostile
  server can make the TUI draw the credential it was sent), and refusal records, which any page can trigger without limit
  (T-0037 C-12, T-0039 C-6; the user kept this on 2026-12-22, `reports/T-0042/test-plan.md:20-26`).
- **One new hole in the protection this epic built, K1 (P1).** The guard skips every path that starts with
  `/channels/`. A student's own route whose first segment is a parameter answers there too, so a web page can run it, and
  over a WebSocket read it, with authentication on. Reproduced in Chromium. The shipped pages
  say that `/channels/` is not checked, but not that such a route answers there. **Decided by the user on 2026-12-23: fix code and
  text before 0.7.1, in T-0060 (epic 0002).** It landed on 2026-12-23 (#109).
- **Five more chains cross a boundary and concern the credential of `cantus tui`** (K2, K3, K4, K6, K7). All but part of
  K7 are in 0.7.0. T-0054 covers part of K6 and is widened for the rest in `e877223` on `tickets/T-0056/bounded-lists-and-text`; K2, K3, K4 and K7 are an
  exception (OQ-027).
- **Two chains were missed and are added: K22 and K23 (check).** A student's own page that repeats its input gives any web page
  the Tools of a default server (run in Chrome); copying the app's routes into another application with `include_router` drops the guard, once that
  application starts. Both are in 0.7.0.
- **K5, K8 to K12 and K15 to K17 cross a boundary too.** They are residual risks whose single findings the tickets accepted, documented or put out of
  scope. Under `review.md` they, K22 and K23 need a ticket each; the user accepted them instead, as exceptions (OQ-026).
- K13, K14 and K18 to K21 cross none by themselves, or are outside the epic.
- Epic 0001's three crossing chains are closed for what they described: C2 (a web page running a Tool on the default
  server, AC-14, run in Chromium), C5 (documentation routes under auth, AC-09) and the unguarded bind of C1 (AC-01, AC-07).
  What is left of C1 is K9 and K11.

## Method and limits

- Inputs: the seven security reports (103 numbered items, inventory below), the stage-6 records, the spec's trust
  boundaries, epic 0001's chain analysis, the shipped pages, and four facts measured after the reports were written.
- Three `harness-reviewer` passes proposed chains, one per attacker's point of view (web page and relay; network client,
  operator and documentation; TUI and credential): 43 proposals, merged by the main session into 21 candidates, K1 to K21.
  Two further passes, which had proposed none of them, tried to break K1 to K10 and K11 to K21.
- Launched without a `model` argument. Every assistant record in the five transcripts says `claude-opus-5-6`, effort
  `high`, version 2.1.354.
- The reviewers have no shell. Everything called **run** was run by the main session; scripts and output are in
  `reports/close-out/`, with a control on the v0.7.0 source for the process and uvicorn runs. The rest is **read** (in code)
  or **inferred**. The rows of `in-process.txt` have no 0.7.0 control (the follow-up scripts do): "in 0.7.0" for them is inferred: 0.7.0 has no guard (K9 to K12, K15 to K17) and no opt-out (K11, K14);
  its hook behaviour is in its own changelog (K13, `CHANGELOG.md:109`); K8 was read, not compared.
- The first pass over the evidence found one vacuous experiment (K13), a check on the wrong key (K18) and a hand-written
  summary (K1). All three were redone; the committed output is from the corrected scripts.
- A sixth reviewer, in a fresh context, checked the three close-out documents against their evidence: 0 high, 11 medium, 15 low.
  All were applied, and two experiments were added (a route with a JSON body, the proxy password under `bearer`). It ran `claude-opus-5-6`, effort `high`, version 2.1.354. The two agents that gathered the acceptance evidence and the retrospective
  inputs ran the same model at effort `medium`.
- (check) The coordinating session then checked #106 in three independent passes, on its own scripts, and reproduced K1 to K4 and K6 to
  K17, except the guessing in K12 and the click in K17, which nobody has run. The points it added were run again here before they were written down: `reports/close-out/followup_in_process.py`, `own_page.py`,
  `os_proxy.py`, each with a run on the v0.7.0 source. A further
  reviewer (`claude-opus-5-6`, `high`, 2.1.354) read these corrections: 0 high, 8 medium, 12 low, all applied, and not reviewed again.
- Grades borrow the P1/P2 scale: P1 is medium or higher with preconditions a careful student can meet, P2 the rest. A
  ticket depends on crossing a boundary, not on the grade.
- Not run: real DNS rebinding, a public attacker origin, browsers other than Chromium, a second machine or user,
  containers, nginx, Windows, Linux, the MCP adapters.

## Trust boundaries

From `spec.en.md`, "Further Notes":

| Boundary | Chains that cross it |
|---|---|
| T1. A browser page of any origin → a local server | K1, K6 (last link), K10, K11, K12, K15, K16, K17, K22, K23 |
| T2. Another machine → a non-loopback bind | K1, K8, K10, K11, K12 |
| T3. Tunnel, reverse proxy, container or notebook proxy → a loopback server | K1, K8, K9, K10 |
| T4. A server or its clients → the TUI | K7. The stall in K18 would, and belongs to epic 0005 |

This analysis adds one that the spec does not list: **T5. The credential leaves the machine or the user who owns it**
(K2 to K7). T-0041's stage 7 named the token as an asset, but asked only what a server's values can do
with it; nobody asked to whom the client sends it.

## K1 — a student's route behind a parameter skips every check (P1, new; T-0060)

0. Stage 3 raised the question. V-F12 of round 1 (P2) asked about the "`/channels/` prefix vs matched route"; it was closed by a
   ruling, "path-based guard" (`review/round-1.md:76`, `:193`; TR-11, TR-14, TR-15). C-F11 asked about the prefix's edges, and R-F10 about a student's own unsigned route there, which became
   TR-67's sentence that such paths must verify requests themselves. Nobody ran what the
   ruling lets through.
1. `is_guarded` exempts a path by the prefix `/channels/` alone (`cantus/serve/_guard.py`, `is_guarded`; accepted as
   low in T-0037 C-5 because "core has no such route").
2. T-0040 found that `docs_url="/{p}/docs"` answers at `/channels/docs` and refused such documentation URLs
   (P-2). The same reading was not applied to routes a student adds.
3. `@app.post("/{agent}/run")`, `@app.websocket("/{room}/ws")`, a catch-all, or a mount at `/` therefore match
   `/channels/...`, where there is no remote gate, no `Host` check, no `Origin` check and no refusal record.
4. A route of the student's own has no auth dependency unless they add it (T-0037 C-10), and `require_auth` cannot serve a
   WebSocket route.

**Run.** In Chromium, a page on another local origin, auth `bearer`: `POST /bot/run` and WebSocket `/bot/ws` refused;
`POST /channels/run` ran the route; WebSocket `/channels/ws` connected and the page read the reply
(`browser-k1.txt`). On uvicorn with `curl`, auth `none` and `bearer`: the same split, and a root `StaticFiles` mount serves
`/channels/..%2Findex.html` while `/index.html` is refused (`channels-main.txt`). Control: v0.7.0 answers all of them on both paths.

**More of the same (check; run in process, auth `none` and `bearer`, `followup-main.txt`).** Under `/channels/` a page also reaches a route
`/{one}/`, a route added with `include_router`, a sub-application mounted at `/{tenant}/sub` with its own `openapi.json`, and, **when no route
matches**, the student's HTTP middleware and 404 handler. `/%63hannels/run` works like `/channels/run` (`channels-main.txt`). The check also ran a
route that declares `HEAD` (*local*). With a student's `CORSMiddleware(allow_origins=["*"])` the preflight on `/channels/question` is answered, the JSON
`POST` runs with auth `bearer`, and the page may read the reply; `/bot/question` and `/tools/add` stay refused. The pages already
say never to allow `*` (`serve.md:214`, `:244`, the guide `:629-631`).

**Bounds.** cantus's own Tool routes have a fixed first segment and are not reachable this way. An HTTP route with
`require_auth` answers 401 under `bearer`; under auth `none` the dependency does nothing. A route that takes a JSON
body through a pydantic model refuses the cross-site `text/plain` form (422) but runs for a rebound page, which can send
JSON (`in-process.txt`), and for any page where the CORS case above applies. No documentation page shows such a route; it is a natural way to write one.

**What the shipped text says.** It does disclose that nothing under `/channels/` is checked (`docs/site/protocols/serve.md:8`, `:212`,
`:220`, `:240`; the 0.7.1 guide, `:615`), and for documentation URLs that a parameter can match there (`serve.md:283`). It does not say
that a student's own route can, so these sentences mislead for one: `serve.md:206` ("With `auth_mode=none`, a remote
request gets `403`"), `:213` ("must also name an allowed host"), and
`docs/migrations/MIGRATION_v0.7.0_to_v0.7.1.md:614-615` ("They also cover the routes you add after `serve()` returns").

**Fix.** Decided in T-0060's test plan: the exemption covers a request that a route declared under `/channels/` serves (D51), and a path
that no route serves is **checked** (D52, approved by the user on 2026-12-23). The first version of this section advised to keep the exemption when
nothing matches. That was wrong: it would have left the middleware and the 404 handler open.

## Chains that move the credential (T5)

| Id | Chain | Evidence | 0.7.0 | What users are told | Ticket |
|---|---|---|---|---|---|
| **K2** P2 | `cantus tui` honours the proxy environment even for `http://127.0.0.1`, and with no `*_proxy` variable at all, `NO_PROXY` included, it takes the operating system's proxy (check; macOS and Windows by the source of Python; run with the macOS lookup replaced, through the TUI's client class, `os-proxy-main.txt`): every poll hands the credential to the proxy, in clear. When a variable names the proxy, `NO_PROXY=localhost` and `127.0.0.0/8` do not help; `127.0.0.1` does. (Any `NO_PROXY` keeps the system proxy out, because the system is then not asked.) Using it also needs a way to reach the server (tunnel, LAN) | run | same (run) | nothing; `CHANGELOG.md:67` tells people to unset or correct a bad proxy setting; correcting it leads here. T-0061 rewrites it | none for the code |
| **K3** P2 | the server listens on `127.0.0.1` only; `serve.md:161` and `:178` send the credential to `http://localhost:8765`. On a shared computer another user can hold `[::1]:8765`, take the credential, relay the request and use it | run, as one user; resolver order inferred beyond macOS | same (run) | nothing. `serve.md:209` tells shared computers to turn auth on | none |
| **K4** P2 | `cantus tui` keeps polling after the server stops; whoever takes the port gets the credential, which works again if the server restarts with it | run, as one user | same (run) | nothing (D-10); the quickstart suggests a new token per session | none |
| **K6** P1 | the crash screen shows credential and server address together and exits 0 (corrects T-0041 C8). Whoever sees it can run Tools if they reach the server; if it is loopback-only, a rebinding page that knows the token reads it with `GET` (T-0038 SEC-1 with a known token), but its `POST` gets 403. A password in a proxy URL with an invalid port is shown too, with auth `none` and `bearer`; with a `socks4://` proxy it was not | crash, `GET`, `POST` run; copying from a screen and rebinding inferred | crash same (run); its `POST` was 200, so 0.7.1 is better | token: `CHANGELOG.md:65-72`, `tui.md:89`. Proxy password: no, `CHANGELOG.md:65` ties the leak to `--auth-mode` | T-0054, after 0.7.1; it names neither the proxy password, nor `SSL_CERT_FILE`, nor the `api-key` redirect |
| **K7** P2 | a server can answer with the credential it received, and the TUI draws it, `bearer` too: the version field in both releases, the refusal's `detail` only since T-0041 | run | version same, `detail` not (run) | `tui.md:89` says "no tab ever prints their plaintext value", which is false; `CHANGELOG.md:72` recommends `bearer` for a server not fully trusted | none |
| **K5** P2 | server and TUI read the same variable, so `cantus tui` pointed at someone else's server gives its owner the credential of your own | run | same (run) | `CHANGELOG.md:72` | none; a property of the design, no ticket proposed |

A redirect does **not** carry the credential to another host: the TUI does not follow redirects. If that ever changes,
httpx drops `Authorization` across origins but not `X-API-Key` (read); epic 0005 should keep redirects off.

## Residual risks that hold

The last column says how the tickets disposed of the single findings. As chains the user accepted them on 2026-12-23: OQ-026.

| Id | What holds | Evidence | Disclosed | In the tickets |
|---|---|---|---|---|
| K9 P1 | auth `none` behind a relay that adds no header: a remote client sends `Host: localhost` and runs Tools. The refusal record for a public name suggests `allowed_hosts` without mentioning auth (`_local_advice`) | run in process; a real relay inferred | `serve.md:139`, `:208`, `:226` | accepted (T-0038 SEC-4, SEC-5). The wording of the record is the user's (D8); whether it should mention auth has no owner (retrospective, W-9) |
| K11 P1 | opt-out and a non-loopback address (LAN bind, a container published on loopback): a rebinding page runs every Tool | run in process | startup warning, `serve.md:211`, `:225`, `:245`, the guide | the opt-out is the user's decision (spec, AC-07) |
| K10 P2 | turning auth on lets remote requests through to a student's route without `require_auth`: at once on a LAN bind; through a relay once its name is in `allowed_hosts`, or if the relay delivers `Host: localhost`. On a LAN bind a cross-site page can `POST` to it as well | run in process | `serve.md:213`, the guide | accepted (T-0037 C-10, T-0042 C5) |
| K12 P2 | a guessable token on a `0.0.0.0` server: a rebinding page that guesses it can also run Tools (on loopback it gets 403). `<token>` is accepted as a token | run in process with the right token; guessing not run | long random token advised, `serve.md:202`, `:226` | guessing accepted (T-0038 SEC-1); running Tools on `0.0.0.0` was not named then, so decision 4 asks |
| K8 P2 | `dashboard_requires_auth=False`, documented for `/health`, opens `/events`, which returns stored values as they are if the student attached persistence | run in process | paths listed (`serve.md:196`, the guide); not that values are raw | documented flag |
| K13 P2 | hooks and argument validation do not run over HTTP: no boundary of its own, it worsens the others | run: 0 hook calls | `tool.md:7`, `CHANGELOG.md:109`; **not on the serve page** | OQ-019 |
| K15 P2 | an operator who adds a stranger's name from a refusal record, which any page can trigger: `allowed_hosts` alone lets a rebinding page read, both lists let it run Tools | run in process | `serve.md:222`, `:246` | accepted (SEC-5, T-0039 C-5) |
| K16 P2 | a cross-site `GET` sends no `Origin`, so it runs a student's `GET` route | server side run; image tag inferred | `serve.md:240`, `:267` | accepted (T-0039 C-4) |
| K17 P2 | `/docs` can be framed; with auth `none` a tricked click could run a Tool | missing header run; click inferred | no; `serve.md:455` says a page "cannot run a tool" | out of scope in the spec (R-F6) |
| K14 | two operator mistakes: turning auth on after an opt-out app was built, and leaving `dependency_overrides[require_auth]` in. After the first, `/introspection/permissions` says `bearer` | run in process | only the other direction (`serve.md:211`) | not a chain |

## Chains the check added

**K22 (P2, in 0.7.0 too) — a student's own page that repeats its input gives any web page the Tools.**

1. The student adds a `GET` route that returns HTML with the input in it, unescaped, for example `/chat?q=`.
2. Any page can navigate the browser there. A navigation carries no `Origin`, and its `Host` is the server's own (K16).
3. The script in `q` now runs on the server's own origin, so its JSON `POST /tools/add` passes `Host`, `Origin` and the JSON rule. The page's script can
   also read the answer.

Boundary crossed: T1. Run in Chrome 159 from a page on another local port (`own-page-main.txt`): auth `none`, the Tool ran and the page showed
`{"result":42}`; `bearer`, 401 and nothing ran. The control on v0.7.0 is the same. `serve.md:242` says that a script on an own origin is fully trusted, but a student's own page is not among the
three things it names. Preconditions: the default auth mode and a student's cross-site-scripting mistake. First filed here under K21 as "not a chain"; that was wrong.

**K23 (P2, in 0.7.0 too) — copying the app's routes into another application drops the guard.** `outer.include_router(app.router)` copies the routes, not the
guard. On a real uvicorn (`outer-app-main.txt`) a plain outer application **does not start**: the lifespan that comes with the routes reads
`app.state.channels`, which the outer application lacks. It starts when the outer application sets `app.state.channels`, which the introspection routes need anyway,
or when the lifespan is off. Then nothing is checked: with auth `none` a request with a foreign `Host` and `Origin` runs a Tool, and in process so does a plain
cross-site `text/plain` `POST`; with auth `bearer` a Tool call ends in a 500, with or without the token. `outer.mount(path, app)` starts and keeps the guard. The coordinating
session corrected this entry on 2026-12-23 from T-0061's measurements; the first version rested on calls without a lifespan (`followup-main.txt`) and missed the failed start. Boundary crossed: T1, and T2 on a LAN bind (inferred). `serve.md:215` states the principle ("The checks belong to
the application `serve()` returns") and that a mounted app keeps them; no page names `include_router(app.router)`.

## Outside the epic, or not a chain

| Id | Verdict |
|---|---|
| K18 | a caller with the credential evicts the 100-run history and leaves a run `running` until it is evicted (run). No boundary; stalling a watching TUI was not run and belongs to T-0049, T-0053, T-0056 |
| K19 | webhooks: a signed LINE request can be replayed (run); Discord's timestamp is not checked for age, LINE and Discord read the whole body before the signature check (read). Belongs to the channel work; no open question holds it, and no one owns it (retrospective, W-10) |
| K20 | the 0.7.1 guide offers staying on 0.7.0, whose import errors for some extras name `cantus[...]`, another project (read). One sentence in the guide would do |
| K21 | a caching relay with `X-API-Key`; scripts on an own origin that the serve page names (`serve.md:242`: the documentation pages with their CDN scripts, another program on the port), as distinct from K22; the MCP HTTP transport outside the guard, unreachable today because the adapter is broken on MCP SDK 1.x: **the epic that repairs it must carry auth, `Host` and `Origin`** (condition without an owner: retrospective, W-11); the Google Chat cookbook starts without auth on loopback; plain HTTP on a LAN (documented) |

Tried and refuted by the reviewers, or by a run where one is named: on a default server a cross-site `POST` cannot run a Tool; forwarding
headers never make a request local; `/channels/../tools/x` does not reach a Tool route; settings changed after build do not
loosen the lists or the gate; an emptied token accepts nothing; `docs_url="/channels"` gives only a 307 without data (T-0040 S-3; run); refusal
records hold no credential; run ids cannot leave their path segment. A documentation URL without a leading slash ends
`cantus serve` in a traceback, which fails closed and is an error-handling defect, not a chain.

## Decisions for the user

`review.md` asks for a ticket for each chain that crosses a boundary before the epic is called done. No ticket was opened
here; ids come from the coordinating session.

1. **K1, before 0.7.1: decided, fix code and text** (user, 2026-12-23). T-0060, epic 0002, full pipeline. The epic is not done
   until it lands. When it does, that ticket adds its result here. **Result (T-0060):** closed. The exemption holds only when the
   route that serves the request is declared under `/channels/`; a path no route serves is checked. Run on a real `cantus serve`
   and in Chromium against `main` and 0.7.0 (`reports/T-0060/stage8/README.md`). What is left needs a student's middleware that
   rewrites the request, or a matcher of the student's own (`review/security-T-0060.md`, S3); the user accepted it (OQ-026).
2. **K2, K3, K4, K7: where does the client-side work go?** It is new behaviour: no proxy for loopback, hiding the known credential in server text, saying
   when a server that was up has changed. The first version said "one ticket in epic 0005" and left out an obstacle: that epic's spec is
   frozen (`.proj.specs/0005-tui-availability/ticket-rules.md`, section 1) and its trust boundary (`.proj.specs/0005-tui-availability/spec.en.md:309-314`) names "the token in the environment" among what is protected
   and "a proxy or a tunnel" among the attackers, but only for what they can do to an answer. It does not cover where the client sends the credential. Epic 0001 kept C2 out of a frozen spec for the same reason
   (`.proj.specs/0001-tool-rename-phase-one/review/chain-analysis.md:213-217`). Options:
   - (a) a ticket in epic 0005 with a reading of the frozen spec that the user approves, as T-0060 has. Quick; it stretches that spec, and it
     would be the epic's eighth ticket.
   - (b) a new epic with its own spec, for who receives the credential. Clean, it can take K5, and it would be the first use of P-3; slower.
   - (c) an exception recorded here, with terms as in decision 4, resting on T-0061's text until the work has a home.

   **Outcome:** (c), decided by the user on 2026-12-23, with an end: the first epic that enters stage 1 or stage 4 after 0.7.1 opens the ticket or decides where
   the work goes. The user's words, and the text each answered, are in OQ-027. The code ships after 0.7.1.
3. **K6.** Recommended: keep the decision to ship T-0054 after 0.7.1, and widen the ticket to a proxy URL's password,
   `SSL_CERT_FILE` and the `api-key` redirect.
   **Outcome:** the coordinating session asked 「K6 剩下的部分（當掉畫面印出 proxy 網址裡的密碼）：擴大 T-0054 處理。」 and the user answered 「三項都照建議」 (2026-12-23, relayed to T-0059). The question
   named the proxy password only; T-0054's deliverable ("Whatever makes `cantus tui` fail, the token is not on the screen") already takes in the other two by its
   words, without naming them. K6 then rests on T-0054 as widened. The widened text is in commit `e877223` on the branch `tickets/T-0056/bounded-lists-and-text` (#102), pushed; it reaches `main` only with that
   pull request, after the v0.7.1 tag.
4. **Accept K5, K8 to K12, K15 and K16 as residual risks?** The table below proposes the terms, one line each; nothing is accepted until the user
   says so. For every line: it is read again at the next release's security review (ADR-0013, item 1; **wrong, see OQ-026: that review does not read them**). A second case for OQ-024.
   **K17 is not proposed for acceptance yet:** `serve.md:455` says the opposite, and D-7 is not on `main`. **K22 and K23 are not proposed either:** the serve page
   states the principle behind each (`:242`, `:215`) but not the case (D-12, D-13); the options are a sentence now and acceptance after, or a ticket.

   | Id | Comes back when | Can a reader of 0.7.1 learn it? CHANGELOG `[Unreleased]` / pages |
   |---|---|---|
   | K5 | the way the client gets its credential changes (decision 2), or a page recommends watching several servers | in part (`CHANGELOG.md:72`: no token that is used elsewhere) / no |
   | K8 | `/events`, persistence or what the dashboard flag opens changes, or a page shows persistence and the flag together | no / the paths yes (`serve.md:196`, the guide `:340-343`), that values are raw no |
   | K9 | cantus documents another relay as supported, or a relay of this kind is measured to carry a usable mark | yes / yes (`serve.md:139`, `:208`, `:226`) |
   | K10 | cantus offers a way to run a student's agent or worker in the server (OQ-011), or a page shows a student's route behind a tunnel | yes / yes (`serve.md:213`, the guide `:617-619`) |
   | K11 | the opt-out changes, or a page tells people to run cantus in a container | yes / yes (`serve.md:211`, `:225`, `:245`), and the startup warning |
   | K12 | rate limiting or token generation is worked on, or a placeholder token is seen in real use | no / yes (`serve.md:202`, `:226`) |
   | K15 | the wording of the refusal records or the allow lists change | no, it warns about `allowed_origins` only / yes (`serve.md:222`, `:246`) |
   | K16 | cantus adds a `GET` route that changes state, or a page shows a student's `GET` route that does | yes / yes (`serve.md:240`, `:267`) |

   The disclosure column is the check's finding for the CHANGELOG, and the pages cited in the tables above. Since then T-0061 put K5 and K8 on the pages, and K17, K22 and
   K23 on the serve page.
   **Outcome:** accepted by the user on 2026-12-23, K17, K22 and K23 with them. **OQ-026 holds the terms and replaces the table above**: K8 and K12 say there how to check them, and the
   last three reopen when the serve page stops naming them.
5. **Text before 0.7.1.** Decided for D-1 to D-7 and D-9 (user, 2026-12-23, 「開 T-0061」, as that ticket records). D-8 and D-10 to D-13 were open. Recommended: D-8 before
   0.7.1, because three channel pages promise a `403` that 0.7.0 does not give; D-10, D-12 and D-13 in the same ticket, one sentence each. The list is in the appendix.
   **Outcome:** T-0061 took D-10 to D-13 as well and landed (#108), and D-8 belongs in the release commit of 0.7.1. Both were added by the coordinating session, which says it reported
   them to the user; the user was not asked about these rows by themselves.

### What the epic needed

`review.md` wants a ticket open for each crossing chain and has no clause for an exception. The exceptions below are what OQ-024 records: the user's decisions, not something the rule allows:

| Chains | Covered by |
|---|---|
| K1 | T-0060, done (#109). **What is left of it (T-0060's S3)** has a security report's disposition, "accepted residual, low", and a sentence on the serve page ("Middleware you add"), and since the user's third and fourth answers (numbered in OQ-026) an exception, OQ-026. (T-0060's own "left open, by decision" was the session's) |
| K2, K3, K4, K7 | exception, OQ-027 |
| K5, K8 to K12, K15 to K17, K22, K23 | exception, OQ-026 |
| K6 | T-0054, open on `main`; its wider text for the proxy password is `e877223` on the pushed branch `tickets/T-0056/bounded-lists-and-text` (#102) |
| K13, K14, K18 to K21 | none needed: no boundary of their own, or outside the epic |

**S3** (`.proj.specs/0000-maintenance/reports/T-0063/s3.txt`), three forms, each with a route declared under `/channels/` and code of the student's own:

- (a) middleware that sends that path to a Tool: with auth `none` the Tool runs.
- (b) middleware that sends it to another route of the student's, or changes the method (run) or a header (read, `security-T-0060.md` S3) so that another route answers: that route runs, with auth `none` and `bearer`.
- (c) a route class (run), or a router class nested in the router (read, `cantus/serve/_guard.py`), whose `matches()` declines a request that a wider route of the same included router, such as `/{a}/{b}`, then serves: that
  route runs, with auth `none` and `bearer`. On FastAPI versions that copy an included router's routes this does not happen (read).

What is skipped is the guard's own checks: remote gate, `Host`, `Origin`, JSON only. The credential check that a route carries itself still runs. So with auth `bearer` a Tool, or a target that lists `require_auth`, answers 401
to a request without the token.

Who gets through that would be refused at the target's own path:

| Sender | auth `none` | auth `bearer`, target without `require_auth` | auth `bearer`, a Tool or a target with `require_auth` |
|---|---|---|---|
| a web page without the token (cross-site or DNS rebinding) | yes | yes | no |
| a DNS rebinding page that has the valid token | yes | yes | yes (at its own path 400, or 403 if the page adds `X-Forwarded-For`) |
| a caller through a tunnel, without the token | yes | yes, unless `allowed_hosts` names the tunnel (then the route answers directly as well: K10) | no |
| a caller from the LAN, without the token | yes, if the server can be reached there | no: the route answers it directly as well | no |

`cantus serve` does not start on a non-loopback address with auth `none` unless the opt-out is set, and with the opt-out the remote gate is open anyway (read). So the LAN cell under `none` needs a server that the student starts
on such an address while `Settings.host` still says loopback. Nothing stops `uvicorn.run(app, host="0.0.0.0")`, which a student who adds such middleware may well write.

A plain cross-site page cannot send the token as long as its preflight is refused: 405 without a CORS header in the one shape of (a) that was run for this. It can where the student's code answers the
preflight: their CORS middleware (K1's analysis), or a channel route that answers `OPTIONS` with CORS headers while the middleware rewrites `POST` only (run: the `POST` with the token then runs the Tool). And where the target of
(b) accepts `OPTIONS`, the preflight itself runs it, with auth `none` and `bearer` (run).

WebSocket: (b) was run, (c) was not. The page and the tunnel read the student's socket, with auth `none` and `bearer`; under `bearer` a LAN caller reads it directly as well. `require_auth` is no way out there:
`Depends(require_auth)` on a WebSocket route ends every handshake in a `TypeError` (run). `api-key` behaves as `bearer` where it was run: (a), and (b) with and without `require_auth`, for a cross-site page and a tunnel.

Every row was run in process with a test client, on the FastAPI version in the first line of `s3.txt`. None was run in a browser, over a socket, through a real tunnel or from a real LAN: the LAN is an address and the tunnel is
headers.

With the middleware of (a) alone, and no route under `/channels/`, all six requests of the probe are refused; only the JSON rule is lost, and only to a program that sends no `Origin`, which can send JSON anyway
(`reports/T-0059/s3.txt`). In 0.7.0 nothing was checked at all. It is of K23's kind, a student's own construction, and the serve page warns of it.

Against what the user was told when accepting (「開了 bearer 也擋不住」, and a web page as the sender), the effect of `require_auth` makes the risk **narrower**; the tunnel, the LAN, the page with the token and WebSocket routes make it **wider**
("After the closing", below).

T-0060's thirteen items were read for this record, not put through new passes. S5 leads to K10 (it adds a name to `allowed_hosts`), S2 is on the serve page, and S3 is the only one that feeds a
crossing chain and had no owner; OQ-026 has it now.

**Does the epic have to wait for T-0054's wider text on `main`?** `review.md` says that such a chain "opens a ticket before the epic is called done". It does not say that the ticket's text must be on
`main`, and epic 0001 was "not called done until T-0027's ticket file is committed on its
ticket branch" (its `chain-analysis.md:248-249`), not until it was on `main`. T-0054 is open on `main` and its wider text is committed and pushed. So by the letter the epic need
not wait. That was this session's reading; the user confirmed it with the closing word.

**Agreed by the user.** T-0059's session put these three points to the user on 2026-12-23 and asked 「這三點都同意，並在 PR #112 合入後關閉 epic 0002 嗎？」. The user answered 「三點都同意」, in that session:

1. **S3** is accepted, reopened when the serve page stops naming it. The user had been told form (a) only, and not the condition. The session said so, described (b) and (c) and the condition, and asked
   「K1 剩下的另外兩種情形，也比照接受嗎？」; the user answered 「也接受」 the same day, and 「比照接受」 to the coordinating session, which had put the condition in its question.
2. **K8's sentence** is read as "a page that recommends doing both".
3. **The epic can be closed**, with T-0054's wider text (`e877223`, on `tickets/T-0056/bounded-lists-and-text`) taken as sufficient, and AC-15's second LAN machine left unrun, as decided on 2026-12-10.

**Epic 0002 is closed.** #112, which the closing question named, was merged without the last two answers: its head `98ecc62` became `f260be5` on `main`, and that text says that the epic is not
closed. #113 carried them (head `5317c0a`, on `main` as `5363667`), merged on 2026-12-23 on the user's own word to T-0059's session, 「merge #113」. The user's closing word came before (b) and (c) were known. That it still
stands after them is an inference, from three things: the message on (b) and (c) said 「不接受的話，就要開票修，epic 0002 會等那張票開出來才能關。」 (quoted in T-0063); they were accepted, twice; and #113, whose text says that the epic is closed and
describes all three forms, was then merged on the user's word. The inference covers the three forms, not the wider group of senders below.

**After the closing.** The message that reported the merge told the user what #113 did not say: that callers from the LAN and through a tunnel can use S3 as well, and that `require_auth` on the target stops those without the
token when auth is on. It added 「如果這會改變你『也接受』的決定，請告訴我。」 and proposed a corrections-only pull request. The user answered 「做更正 PR」. That is an order for T-0063; it is not recorded as an
acceptance of the wider group of senders. **That group is undecided** (OQ-026). It was not unknown: the boundary table above lists K1 under other computers and tunnels. The questions left it out, and for these
three forms it was measured only afterwards. The page with the token and the WebSocket route are new to the user with T-0063's pull request.

**What happens to the epic if the user declines is open too.** On 2026-12-23 T-0059's session had told the user, of (b) and (c), 「不接受的話，就要開票修，epic 0002 會等那張票開出來才能關。」, and `review.md` wants the ticket before an epic is
called done. The session proposes for this group: if the user accepts, the epic stays closed on the same condition; if they decline, a ticket is opened at once and the epic stays closed with it. That is a proposal, put to the user with
the question, not a ruling.

Not in the way by any rule, but without an owner until the user says what happens to them: the 17 proposals, the OQ-025 table and the work items of `retrospective.md`. Epic 0001 closed with such
items deferred to a named stage 1 and indexed in one open question (OQ-016).

## Finding inventory

| Report | Items | Feed a candidate | Others |
|---|---|---|---|
| T-0036 | C1–C6 | C6 → K20 | C1 is T-0048 (done, #105); C2–C5 dropped or fixed |
| T-0037 | C-1–C-14, DC-1–DC-6 | C-1, C-9 → K9; C-5 → K1; C-10 → K1, K10; DC-1 → K14 | the rest fixed, dropped or carried into T-0038 |
| T-0038 | SEC-1–SEC-13, FP-1–FP-4 | SEC-1 → K6, K12; SEC-2, FP-1 → K11, K12; SEC-4 → K9; SEC-5, SEC-6, FP-3 → K15 | SEC-13 is reconnaissance only |
| T-0039 | C-1–C-11, FP-1, FP-2 | C-3 → K11; C-4 → K16; C-5, C-6 → K15; C-1, C-2, FP-1, FP-2 → K21 | |
| T-0040 | S-1–S-11 | stage 6 P-2 → K1; S-1 → K6, K12; S-6 → K8 | S-2 is reconnaissance only; S-3 refuted above; S-11 fixed in T-0042; S-4, S-6, S-8 text fixed; S-5, S-7, S-9, S-10 dropped |
| T-0041 | C1–C11, N1–N3 | C8 → K6 (**grade corrected**); C6, C7 → K18 | C11, N2 are epic 0005; C9, C10, N1 fixed in the ticket; C1–C5, N3 stay as recorded |
| T-0042 | C1–C17, N1–N5; K-1 of its delta review | C1, N1, K-1 → K6; C2 → K11; C5, C6 → K10; C4 → K12 | the rest fixed in the ticket, except C13 and C14, dropped |

Listed candidates 83, added by the filters 14, T-0037's delta review 6: 103 items.

## Appendix: text to correct before 0.7.1

**All but D-8 are done:** T-0061 landed them on 2026-12-23 (#108). D-8 is for the release commit of 0.7.1, as T-0061 records. The rows below are kept as written before that, with the
line numbers of then. T-0061 measured again, and its wording replaces this list's where they differ. Lines are those of `main` at `76aec0f`. Each page under
`docs/site/` has a mirror under `docs/site/zh-tw/`; the same line number holds the same text there for every row below.
K1's sentences (`serve.md:206`, `:212`, `:213`, the guide's `:614-615`) belong to T-0060, not to this list.

| # | File and line | Text now | Why it is wrong or not enough | Evidence |
|---|---|---|---|---|
| D-1 | `docs/site/tui.md:89` | "`cantus tui` masks tokens internally, so no tab ever prints their plaintext value" | Nothing masks a token in text the server sends. A server that puts the credential it received into a refusal's `detail` or into the version field gets it drawn in the Health pane | K7, `processes-main.txt`: "401 detail echo: token drawn= True", "200 version echo: token drawn= True" |
| D-2 | `docs/site/protocols/serve.md:161`, `:178` | `curl http://localhost:8765/tools/my_tool` with `Authorization` or `X-API-Key` | The server listens on `127.0.0.1` only; on macOS `localhost` was tried as `::1` first, so on a shared computer another user holding `[::1]:8765` receives the credential. Use `127.0.0.1` | K3, `processes-main.txt`: "curl localhost: 200 via ::1 squatter saw token= True" |
| D-3 | `CHANGELOG.md:65` | "用了 `--auth-mode` 時（`bearer` 與 `api-key` 都一樣），錯誤畫面還會印出 token" | True, but it reads as if the screen were safe without `--auth-mode`. A password in a proxy URL is printed with auth `none` too (a proxy URL with an invalid port; not with `socks4://`) | K6, `processes-main.txt`: "HTTP_PROXY=user:pw@host:badport, auth none ... PW123=yes" |
| D-4 | `CHANGELOG.md:67` | "在執行 `cantus tui` 前取消或改正這些設定" | A corrected HTTP proxy receives the credential, for `http://127.0.0.1` too. `localhost` alone and `127.0.0.0/8` in `NO_PROXY` do not work for `127.0.0.1`. **Do not use the advice this row first gave** (set `NO_PROXY` only). T-0061 measured that it does not stop the crash while a bad proxy variable is set, and that a lowercase `no_proxy` wins: unset the bad variables **and** set both names | K2, `processes-main.txt`, the four `NO_PROXY` lines; T-0061, `reports/T-0061/` |
| D-5 | `docs/site/protocols/serve.md:62` | "Every tool in the registry is automatically mounted at `POST /tools/{spec_for_llm.name}`" | The page never says that hooks and argument validation do not run over HTTP, so a check written as `pre_hook` seems to protect the route. `docs/site/protocols/tool.md:7` does say it | K13, `in-process.txt`: wrong types give 200 `{"result":"xy"}`, "hook calls over HTTP: 0" |
| D-6 | `docs/site/quickstart-desktop.md:224`, `docs/quickstart-desktop.md:213` | "wrap your agent behind a FastAPI HTTP endpoint" | `serve()` publishes the Tools of a registry; no agent runs, so nothing the agent does around a Tool applies | K13; `cantus/serve/app.py` calls `tool_instance.run(**body)` (read) |
| D-7 | `docs/site/protocols/serve.md:455` | "it cannot run a tool" (of a web page, auth `none`) | `/docs` sends no framing header, so a page can frame it and trick a click. Narrow the sentence, or say that turning auth on closes this | K17, `in-process.txt`: `/docs` answers with `content-length` and `content-type` only. The click itself was not run |
| D-8 | `docs/site/channels/line.md:8`, `telegram.md:8`, `discord.md:9`, `google-chat.md:11` | "`cantus-agent[serve]>=0.7.0`" | The pages describe 0.7.1: `line.md:87`, `telegram.md:79` and `discord.md:90` promise `403` through a tunnel without auth. 0.7.0 has no such check. Change to `>=0.7.1` in the release's documentation | `channels-v0.7.0.txt`: "has guard False", a relayed `GET` answers 200 without auth |
| D-9 | `docs/migrations/MIGRATION_v0.7.0_to_v0.7.1.md:10-15` | the advice for staying on 0.7.0, with the weaknesses it keeps | It leaves out that 0.7.0's import errors for some extras say `pip install cantus[...]`, another project on PyPI. One sentence: install `cantus-agent[...]` instead | K20, read in the v0.7.0 source |
| D-10 | `CHANGELOG.md` known issues and `docs/site/tui.md` | nothing | `cantus tui` keeps sending the credential after the server stops, to whoever takes the port. One sentence: close the TUI when the server stops, and use a new token if something else answered on that port | K4, `processes-main.txt`: "fake server on the freed port saw token= True" |
| D-11 | `docs/site/tui.md:93` | "a web page on another site cannot read `/introspection` or run a tool" | The same over-statement as D-7 | K17 |
| D-12 | `docs/site/protocols/serve.md:242` | "so three things share that trust" | A page of the student's own is a fourth: if it repeats input unescaped, any web page can run Tools through it. Escape input, and turn auth on | K22, `own-page-main.txt` |
| D-13 | `docs/site/protocols/serve.md:215` (an application of your own) | "The checks belong to the application `serve()` returns" | `outer.include_router(app.router)` drops every check once the outer application starts, that is when it sets `app.state.channels` or runs without a lifespan; use `outer.mount(path, app)` | K23, `outer-app-main.txt` |

Not in the list because they become true or false only at the release: the sample version in `docs/site/protocols/serve.md:59` and `:370`.

## 給使用者（zh-TW）

- **結論**：沒有任何一項讓 0.7.1 比 0.7.0 更危險，但找到一個新防線的缺口（K1）。你已決定發版前修，票是 T-0060。
- **K1 是什麼**：所有以 `/channels/` 開頭的路徑都不檢查。學生若自己寫了 `/{agent}/run` 或 `/{room}/ws` 這種「第一段是參數」的路由，
  網頁就能從 `/channels/run` 進去執行它（收尾當時的情形，T-0060 已修好）；WebSocket 版本連回應都讀得到，開了 bearer 也一樣。已在 Chromium 實測。cantus 自己的 Tool
  路由不受影響。0.7.0 本來就沒有任何檢查，所以不是變糟；文件當時有寫 `/channels/` 不檢查，但沒說這種路由也會落在那裡（T-0060 已補上）。
- **其餘跨邊界的**：多半是 `cantus tui` 的憑證跑到不該去的地方（proxy、同一台電腦的別人、當機畫面、別人的 server）。0.7.0 幾乎都一樣。
- **驗證後補上的兩條**：K22，學生自己的網頁若把輸入原樣輸出，任何網頁都能經由它執行 Tool（沒開 auth 時，Chrome 實測）；K23，用
  `include_router` 把 cantus 的路由搬進別的應用程式時，外層程式預設起不來；設了 `app.state.channels` 或關掉 lifespan 就會啟動，
  而且完全沒有檢查。0.7.0 都一樣；T-0061 已把這兩種情況寫進 serve 頁。
- **你已經決定的（2026-12-23）**：K1 修好了（T-0060）。K2、K3、K4、K7 先記為例外，最遲由 0.7.1 之後第一個進入 stage 1 或 stage 4 的 epic 處理（OQ-027）。
  K5、K8 到 K12、K15 到 K17、K22、K23 接受，條件在 OQ-026。K6 剩下的部分由擴大後的 T-0054 處理。
- **你同意關閉（2026-12-23）**：你確認 K8 的條件讀成「某頁建議兩件一起做」，並同意 T-0054 擴大後的文字先留在分支 `tickets/T-0056/bounded-lists-and-text`（`e877223`）、AC-15 的第二台機器維持不跑。
  Epic 0002 已關閉：你說可以關的時候還不知道 K1 剩下的後兩種寫法，後來你接受了它們，並直接要求合入寫明關閉的 #113。所以「關閉的決定在你知道三種寫法之後仍然成立」是推論，不是你的原話。
- **你接受的 K1 剩下的情形**，都要有 `/channels/` 底下的路由，再加上你自己寫的程式；serve 頁已提醒這些寫法：
  - 你的 middleware 把請求改寫到 Tool，或改寫到你的另一條路由；或自訂 `matches()` 的路由類別拒絕請求後，由較寬的路由接手。
  - 你接受之後才補充的說明（範圍變窄）：被跳過的是 server 自己的檢查（遠端、`Host`、`Origin`、只收 JSON）。路由自己的 `require_auth` 仍然有效：開了 bearer 時，Tool 與加了 `require_auth` 的路由會擋下沒有 token 的人。
- **還沒決定：提問時漏講的來源，沒有記成你已接受**（OQ-026）：
  - 不只網頁，從 tunnel 進來的人也做得到；開了 bearer 時，目標路由沒加 `require_auth` 就也一樣（若 `allowed_hosts` 已列出 tunnel 的名稱，本來就能直接呼叫，那是你已接受的 K10）。
  - 沒開 auth 時，從 LAN 進來的人也做得到，前提是你自己用 uvicorn 把 server 開在對外位址。`cantus serve` 不會這樣啟動，但自己用 uvicorn 時沒有東西會擋。
  - DNS rebinding 的網頁若拿到有效 token，連 Tool 和加了 `require_auth` 的路由都能執行。一般的外站網頁通常不行，因為瀏覽器的 preflight 會被拒絕；但你自己的程式若回應 preflight（CORS middleware，或 channel 路由自己處理 `OPTIONS`），就可以。
  - middleware 把 WebSocket 連線改寫到你的另一條 WebSocket 路由時，網頁和 tunnel 來的人開了 bearer 也讀得到；`require_auth` 不能用在 WebSocket。自訂 `matches()` 的寫法沒有對 WebSocket 量過。
  - 你的決定會影響什麼，也還沒定案。Session 的提議：接受的話，條件相同，epic 0002 維持關閉；不接受的話，立刻開票修，epic 0002 帶著那張票維持關閉。先前對你說的是「epic 0002 會等那張票開出來才能關」，所以這要由你決定。
- **關閉後還要記得的**：K1 剩下的情形，漏講的來源還等你決定；0.7.1 發版前手動看一次 OQ-026 的表；0.7.1 之後第一個進入 stage 1 或 stage 4 的 epic 要處理 OQ-027；17 項流程提案、OQ-025 與回顧裡的待辦還沒有決定。
