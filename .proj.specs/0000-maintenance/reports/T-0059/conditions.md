# T-0059: the reopening conditions of OQ-026 on `cd95d55` (2026-12-23)

`conditions.py`, run from the repository root, prints `conditions.txt`: what the code answers, and the places in the English pages, READMEs and notebooks that a person
then reads. The judgements below are this session's, from that output and from reading each place. **None of the conditions holds.**

| Chain | Judged | Why |
|---|---|---|
| K5 | no | The client reads its credential from the environment, as before. `docs/site/tui.md:94` is the only place that speaks of someone else's server; it warns, and does not recommend watching several |
| K8 | no | (1) With the flag off only `/tools`, `/skills`, `/health` and `/events` answer without a credential, and return what they did. (2) `serve()` sets no event store, and a Tool call over HTTP leaves `/events` empty. (3) `cantus/` is unchanged since `d89843b`. No page tells the reader to do both: the serve page and the 0.7.1 guide name both, each to warn |
| K9 | no | The relays the pages name beside Cloudflare Tunnel are named to say that they are not verified or look local (`serve.md:141`, `:214`, `:232`; the 0.7.1 guide `:187`), or not to be used (`google-chat.md:13`), or as history. None was measured anew |
| K10 | no | OQ-011 is open. The routes in the 0.7.1 guide are a WebSocket in a test client (`:743`, `:785`) and a channel of the reader's own that verifies each request (`:920`, `:967`); no page puts a student's unprotected route behind a tunnel |
| K11 | no | The opt-out is the same field. Containers are named to say what the checks see there (`serve.md:141`, `:232`, `:252`), never to tell people to use one |
| K12 | no | (1) Only a blank token is refused, and 200 wrong tokens in a row each get 401 without delay or limit; no ticket on `main` is about either. (2) The repository has no issue at all (`gh issue list --state all`), and the user has reported none in this session |
| K15 | no | The advice texts and the two lists are those of `d89843b` |
| K16 | no | None of cantus's `GET` routes changes state (read), and no page shows a student's `GET` route |
| K17 | no | `serve.md:466`: "a page can put `/docs` in an iframe and may trick you into clicking there" |
| K22 | no | `serve.md:249`: "if it writes what it receives into the page without escaping it, a page on another site can open it with a script in that input" |
| K23 | no | `serve.md:222`: "Do not pass the router of the application `serve()` returns to `include_router` of another one: the checks do not come along" |

The zh-tw mirror holds the last three as well (same line numbers). The mirror was not searched for the others; `tests/docs` keeps its structure equal to the English page's.
