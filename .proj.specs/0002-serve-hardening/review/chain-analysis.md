# Epic 0002 — vulnerability chain analysis

Close-out step 1 for epic 0002 (serve hardening), run on 2026-12-23 against `main` at `76aec0f` (tickets T-0036 to
T-0042). The rule is in `docs/agents/review.md`, "Epic close-out: chain analysis". **Status: the decisions under
"Decisions for the user" are open.**

## Result

- **Nothing found makes 0.7.1 worse for a user than 0.7.0**, with one small exception (K7: one more place where a
  hostile server can make the TUI draw the credential it was sent).
- **One new hole in the protection this epic built, K1 (P1).** The guard skips every path that starts with
  `/channels/`. A student's own route whose first segment is a parameter answers there too, so a web page can run it, and
  over a WebSocket read it, with authentication on. Reproduced in Chromium. No ticket covers it, and shipped text says
  such routes are checked. **The user should decide on it before 0.7.1 is released**; the recommendation is to fix it first.
- **Five more chains cross a boundary and concern the credential of `cantus tui`** (K2, K3, K4, K6, K7). All but part of
  K7 are in 0.7.0. T-0054 covers part of K6; the rest has no ticket.
- **The other candidates that hold are residual risks** the epic accepted or documented (K5, K8 to K17), or are outside its
  scope (K18, K19, parts of K21). They are listed so that the user can confirm the acceptance (OQ-024).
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
  or **inferred**. The in-process rows have no 0.7.0 control: "in 0.7.0" for them is inferred from the absence of any guard there.
- The first pass over the evidence found one vacuous experiment (K13), a check on the wrong key (K18) and a hand-written
  summary (K1). All three were redone; the committed output is from the corrected scripts.
- Grades borrow the P1/P2 scale: P1 is medium or higher with preconditions a careful student can meet, P2 the rest. A
  ticket depends on crossing a boundary, not on the grade.
- Not run: real DNS rebinding, a public attacker origin, browsers other than Chromium, a second machine or user,
  containers, nginx, Windows, Linux, the MCP adapters.

## Trust boundaries

From `spec.en.md`, "Further Notes":

| Boundary | Chains that cross it |
|---|---|
| T1. A browser page of any origin → a local server | K1, K6 (last link), K11, K12, K15, K16, K17 |
| T2. Another machine → a non-loopback bind | K1, K8, K10, K11, K12 |
| T3. Tunnel, reverse proxy, container or notebook proxy → a loopback server | K1, K8, K9, K10 |
| T4. A server or its clients → the TUI | K7, K18 |

This analysis adds one that the spec does not list: **T5. The credential leaves the machine or the user who owns it**
(K2 to K7). The epic treated the credential as the server's gate; nobody owned the question of who receives it.

## K1 — a student's route behind a parameter skips every check (P1, new)

1. `is_guarded` exempts a path by the prefix `/channels/` alone (`cantus/serve/_guard.py`, `is_guarded`; accepted as
   low in T-0037 C-5 because "core has no such route").
2. T-0040 found that `docs_url="/{p}/docs"` answers at `/channels/docs` and refused such documentation URLs
   (P-2, S-3). The same reading was not applied to routes a student adds.
3. `@app.post("/{agent}/run")`, `@app.websocket("/{room}/ws")`, a catch-all, or a mount at `/` therefore match
   `/channels/...`, where there is no remote gate, no `Host` check, no `Origin` check and no refusal record.
4. A route of the student's own has no auth dependency unless they add it (T-0037 C-10), and `require_auth` cannot serve a
   WebSocket route.

**Run.** In Chromium, a page on another local origin, auth `bearer`: `POST /bot/run` and WebSocket `/bot/ws` refused;
`POST /channels/run` ran the route; WebSocket `/channels/ws` connected and the page read the reply
(`browser-k1.txt`). On uvicorn with `curl`, auth `none` and `bearer`: the same split, and a root `StaticFiles` mount serves
`/channels/..%2Findex.html` while `/index.html` is refused (`channels-main.txt`). Control: v0.7.0 answers all of them on both paths.

**Bounds.** cantus's own Tool routes have a fixed first segment and are not reachable this way. An HTTP route with
`require_auth` answers 401 under `bearer`; under auth `none` the dependency does nothing. No documentation page shows such a
route; it is a natural way to write one.

**Shipped text that is false for such a route:** `docs/site/protocols/serve.md:206` ("With `auth_mode=none`, a remote
request gets `403`"), `:213` ("must also name an allowed host"), and
`docs/migrations/MIGRATION_v0.7.0_to_v0.7.1.md:614-615` ("They also cover the routes you add after `serve()` returns").
`serve.md:212` only says not to put routes under `/channels/`.

**Fix ideas, not tested.** Code: treat a `/channels/` path as exempt only if the route it matches is itself declared under
`/channels/`; keep the exemption when nothing matches, because `tests/serve/test_remote_access.py` pins that. Routes added
through `include_router`, and a custom channel served from a root mount, need their own rows. Text: one sentence in
`serve.md` and the guide (M1), with the mirror: start your own paths with a fixed word.

## Chains that move the credential (T5)

| Id | Chain | Evidence | 0.7.0 | What users are told | Ticket |
|---|---|---|---|---|---|
| **K2** P2 | `cantus tui` honours the proxy environment even for `http://127.0.0.1`: every poll hands the credential to the proxy, in clear. `NO_PROXY=localhost` and `127.0.0.0/8` do not help; `127.0.0.1` does. Using it also needs a way to reach the server (tunnel, LAN) | run | same (run) | nothing; `CHANGELOG.md:67` tells people to "correct" a proxy setting, which leads here | none |
| **K3** P2 | the server listens on `127.0.0.1` only; `serve.md:161` and `:178` send the credential to `http://localhost:8765`. On a shared computer another user can hold `[::1]:8765`, take the credential, relay the request and use it | run, as one user; resolver order inferred beyond macOS | same (run) | nothing. `serve.md:209` tells shared computers to turn auth on | none |
| **K4** P2 | `cantus tui` keeps polling after the server stops; whoever takes the port gets the credential, which works again if the server restarts with it | run, as one user | same (run) | the quickstart suggests a new token per session | none |
| **K6** P1 | the crash screen shows credential and server address together and exits 0 (corrects T-0041 C8). Whoever sees it can run Tools if they reach the server; if it is loopback-only, a rebinding page that knows the token reads it with `GET` (T-0038 SEC-1 with a known token), but its `POST` gets 403. A password in a proxy URL is shown too, with auth `none` as well | crash, `GET`, `POST` run; copying from a screen and rebinding inferred | crash same (run); its `POST` was 200, so 0.7.1 is better | token: `CHANGELOG.md:65-72`, `tui.md:89`. Proxy password: no, `CHANGELOG.md:65` ties the leak to `--auth-mode` | T-0054, after 0.7.1; it names neither the proxy password, nor `SSL_CERT_FILE`, nor the `api-key` redirect |
| **K7** P2 | a server can answer with the credential it received, and the TUI draws it, `bearer` too: the version field in both releases, the refusal's `detail` only since T-0041 | run | version same, `detail` not (run) | `tui.md:89` says "no tab ever prints their plaintext value", which is false; `CHANGELOG.md:72` recommends `bearer` for a server not fully trusted | none |
| **K5** P2 | server and TUI read the same variable, so `cantus tui` pointed at someone else's server gives its owner the credential of your own | run | same (run) | `CHANGELOG.md:72` | none; a property of the design |

A redirect does **not** carry the credential to another host: the TUI does not follow redirects. If that ever changes,
httpx drops `Authorization` across origins but not `X-API-Key` (read); epic 0005 should keep redirects off.

## Residual risks that hold

| Id | What holds | Evidence | Disclosed | Judgement |
|---|---|---|---|---|
| K9 P1 | auth `none` behind a relay that adds no header: a remote client sends `Host: localhost` and runs Tools. The refusal record for a public name suggests `allowed_hosts` without mentioning auth (`_local_advice`) | run in process; a real relay inferred | `serve.md:139`, `:208`, `:226` | accepted (T-0038 SEC-4, SEC-5); half a sentence in the record would help |
| K11 P1 | opt-out and a non-loopback address (LAN bind, a container published on loopback): a rebinding page runs every Tool | run in process | startup warning, `serve.md:211`, `:225`, `:245`, the guide | accepted by the user |
| K10 P2 | turning auth on lets remote requests through to a student's route without `require_auth`: at once on a LAN bind; through a relay once its name is in `allowed_hosts`, or if the relay delivers `Host: localhost`. On a LAN bind a cross-site page can `POST` to it as well | run in process | `serve.md:213`, the guide | accepted (T-0037 C-10, T-0042 C5) |
| K12 P2 | a guessable token on a `0.0.0.0` server: a rebinding page that guesses it can also run Tools (on loopback it gets 403). `<token>` is accepted as a token | run in process with the right token; guessing not run | long random token advised, `serve.md:202`, `:226` | accepted (T-0038 SEC-1) |
| K8 P2 | `dashboard_requires_auth=False`, documented for `/health`, opens `/events`, which returns stored values as they are if the student attached persistence | run in process | paths listed (`serve.md:196`, the guide); not that values are raw | documented flag |
| K13 P2 | hooks and argument validation do not run over HTTP: no boundary of its own, it worsens the others | run: 0 hook calls | `tool.md:7`, `CHANGELOG.md:109`; **not on the serve page** | OQ-019 |
| K15 P2 | an operator who adds a stranger's name from a refusal record: `allowed_hosts` alone lets a rebinding page read, both lists let it run Tools | run in process | `serve.md:222`, `:246` | accepted (SEC-5, T-0039 C-5) |
| K16 P2 | a cross-site `GET` sends no `Origin`, so it runs a student's `GET` route | server side run; image tag inferred | `serve.md:240`, `:267` | accepted (T-0039 C-4) |
| K17 P2 | `/docs` can be framed; with auth `none` a tricked click could run a Tool | missing header run; click inferred | no; `serve.md:455` says a page "cannot run a tool" | out of scope in the spec (R-F6) |
| K14 | two operator mistakes: turning auth on after an opt-out app was built, and leaving `dependency_overrides[require_auth]` in. `/introspection/permissions` then says `bearer` | run in process | only the other direction (`serve.md:211`) | not a chain |

## Outside the epic, or not a chain

| Id | Verdict |
|---|---|
| K18 | a caller with the credential evicts the 100-run history and leaves a run `running` until it is evicted (run). No boundary; stalling a watching TUI was not run and belongs to T-0049, T-0053, T-0056 |
| K19 | webhooks: a signed LINE request can be replayed (run); Discord's timestamp is not checked for age, LINE and Discord read the whole body before the signature check (read). Belongs to the channel work; no open question holds it |
| K20 | the 0.7.1 guide offers staying on 0.7.0, whose import errors for some extras name `cantus[...]`, another project (read). One sentence in the guide would do |
| K21 | a caching relay with `X-API-Key`; scripts on an own origin (documented); the MCP HTTP transport outside the guard, unreachable today because the adapter is broken on MCP SDK 1.x: **the epic that repairs it must carry auth, `Host` and `Origin`**; the Google Chat cookbook starts without auth on loopback; plain HTTP on a LAN (documented) |

Tried and refuted by the reviewers, or by a run where one is named: on a default server a cross-site `POST` cannot run a Tool; forwarding
headers never make a request local; `/channels/../tools/x` does not reach a Tool route; settings changed after build do not
loosen the lists or the gate; an emptied token accepts nothing; `docs_url="/channels"` gives only a 307 without data (run); refusal
records hold no credential; run ids cannot leave their path segment. A documentation URL without a leading slash ends
`cantus serve` in a traceback, which fails closed and is an error-handling defect, not a chain.

## Decisions for the user

`review.md` asks for a ticket for each chain that crosses a boundary before the epic is called done. No ticket was opened
here; ids come from the coordinating session.

1. **K1, before 0.7.1.** (a) fix code and text; (b) fix the text, ticket for the code; (c) release with a ticket.
   Recommended: (a). This release promises that a web page cannot reach the server, and an agent endpoint is where a
   student writes a parameter. It changes behaviour, so it is not a lightweight ticket.
2. **K2, K3, K4, K7.** Recommended: one ticket in epic 0005 for the client (no proxy for loopback, hide the known
   credential in server text, say when a server that was up has changed) and the text fixes below now.
3. **K6.** Recommended: keep the decision to ship T-0054 after 0.7.1, and widen the ticket to a proxy URL's password,
   `SSL_CERT_FILE` and the `api-key` redirect.
4. **K5, K8 to K12, K15 to K17.** Recommended: record them as accepted, with the condition that brings them back. That is a
   second case for OQ-024.
5. **Text before 0.7.1**, one documentation ticket, recommended: the K1 sentences; `tui.md:89`; `127.0.0.1` in the two `curl`
   examples; `CHANGELOG.md:65` (proxy password) and `:67` (`NO_PROXY=127.0.0.1,localhost` for a local server); a sentence on the serve page
   that hooks and validation do not run over HTTP; `serve.md:455`; `>=0.7.1` in the four channel pages, one of which
   (`channels/line.md:87`) describes protection 0.7.0 does not have; the guide's note for those who stay on 0.7.0 (K20).

## Finding inventory

| Report | Items | Feed a candidate | Others |
|---|---|---|---|
| T-0036 | C1–C6 | C6 → K20 | C1 is T-0048; C2–C5 dropped or fixed |
| T-0037 | C-1–C-14, DC-1–DC-6 | C-1, C-9 → K9; C-5 → K1; C-10 → K1, K10; DC-1 → K14 | the rest fixed, dropped or carried into T-0038 |
| T-0038 | SEC-1–SEC-13, FP-1–FP-4 | SEC-1 → K6, K12; SEC-2, FP-1 → K11, K12; SEC-4 → K9; SEC-5, SEC-6, FP-3 → K15 | SEC-13 is reconnaissance only |
| T-0039 | C-1–C-11, FP-1, FP-2 | C-3 → K11; C-4 → K16; C-5, C-6 → K15; C-1, C-2, FP-1, FP-2 → K21 | |
| T-0040 | S-1–S-11 | S-3 (with stage 6 P-2) → K1; S-6 → K8 | S-2 is reconnaissance only; S-11 fixed in T-0042 |
| T-0041 | C1–C11, N1–N3 | C8 → K6 (**grade corrected**); C6, C7 → K18 | C11, N2 are epic 0005; C1–C5, N3 stay as recorded |
| T-0042 | C1–C17, N1–N5; K-1 of its delta review | C1, N1, K-1 → K6; C2 → K11; C5, C6 → K10; C4 → K12 | the rest fixed in the ticket |

Listed candidates 83, added by the filters 14, T-0037's delta review 6: 103 items.

## 給使用者（zh-TW）

- **結論**：沒有任何一項讓 0.7.1 比 0.7.0 更危險，但找到一個新防線的缺口（K1），需要你在發版前決定。
- **K1 是什麼**：所有以 `/channels/` 開頭的路徑都不檢查。學生若自己寫了 `/{agent}/run` 或 `/{room}/ws` 這種「第一段是參數」的路由，
  網頁就能從 `/channels/run` 進去執行它；WebSocket 版本連回應都讀得到，開了 bearer 也一樣。已在 Chromium 實測。cantus 自己的 Tool
  路由不受影響。0.7.0 本來就沒有任何檢查，所以不是變糟，而是「這一版說會擋、實際沒擋」。
- **其餘跨邊界的**：多半是 `cantus tui` 的憑證跑到不該去的地方（proxy、同一台電腦的別人、當機畫面、別人的 server）。0.7.0 幾乎都一樣。
- **建議**：先修 K1 再發版；順手改幾句不正確的文件；T-0054 維持發版後再做，但擴大範圍。
