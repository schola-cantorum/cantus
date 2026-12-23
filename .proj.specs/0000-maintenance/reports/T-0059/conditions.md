# T-0059: the reopening conditions of OQ-026 on `cd95d55` (2026-12-23)

`conditions.py`, run from the repository root, asks the code and lists the places in the pages that a person then reads; `conditions.txt` is its output, with two more commands at the end.
<<<<<<< HEAD
The judgements below are this session's, from that output and from reading each place it lists. **None of the conditions holds, K8's by the reading the user confirmed the same day.**

| Chain | Judged | Why |
|---|---|---|
| K1's remainder (S3) | no | Read, not in `conditions.txt`. `serve.md:221`: "if a middleware of yours changes them afterwards, the request can end up at another route, where the checks would have refused it", and, for `/channels/`, "a route or router class that overrides `matches()` can also lead to an unchecked route" |
=======
The judgements below are this session's, from that output and from reading each place it lists. **None of the conditions holds, K8's by a reading that the user is asked to confirm.**

| Chain | Judged | Why |
|---|---|---|
>>>>>>> origin/main
| K5 | no | `cantus/` is unchanged since `d89843b`, so the client reads its credential as before. `docs/site/tui.md:94` is the only place that speaks of someone else's server: it says how to avoid the leak and does not recommend watching several |
| K8 | no, by the reading in OQ-026 | (1) With the flag off only `/tools`, `/skills`, `/health` and `/events` answer without a credential. (2) `serve()` sets no event store, and a Tool call over HTTP (200) writes nothing to one that is attached. (3) `cantus/` is unchanged. **By the letter the last part is met:** `serve.md` tells how to turn the flag off (`:196-202`) and how to attach a store (`:401-407`), in two sections, and warns at `:409`; the 0.7.1 guide warns of the pair at `:343-346` |
| K9 | no | Beside Cloudflare Tunnel, relays are named to say that they are not verified or look local (`serve.md:141`, `:214`, `:232`; the 0.7.1 guide `:187`; `CHANGELOG.md:16`), as not used (`google-chat.md:13`), to explain why not `ngrok` (both desktop quickstarts), or in entries of old releases. None was measured anew |
| K10 | no | OQ-011 is open. By the letter one example comes near: the 0.7.1 guide's own channel (`:920`, `:967`) is a student's route without `require_auth` that receives relayed requests. It verifies a secret itself, so it is not the risk of K10. The other routes are a WebSocket in a test client (`:743`, `:785`), advice on declaring a channel (`serve.md:219`) and an entry of an old release (`CHANGELOG.md:386`) |
| K11 | no | The opt-out is the same field. Containers are named to say what the checks see there (`serve.md:141`, `:232`, `:252`; the 0.7.1 guide `:186`; `CHANGELOG.md:16`), for an Ollama server (the 0.4.4 guide `:51`, `CHANGELOG.md:304`) or as a word for a Python object (`memory.md:149`); nowhere to tell people to run cantus in one |
| K12 | no | (1) A token is refused only when blank, and 200 wrong tokens in a row all get 401; no ticket on `main` is about limiting or generating. (2) The repository has no issue, and neither the user nor the coordinating session has reported such a server to this session. The fixed tokens in the pages are placeholders in angle brackets, which the quickstart (`:107`) and the 0.7.1 guide (`:38-40`) tell the reader to replace, or commands that generate one |
| K15 | no | The advice texts and the two lists are those of `d89843b` |
| K16 | no | None of cantus's `GET` routes changes state (read), and no page shows a student's `GET` route; the one match is an entry of an old release (`CHANGELOG.md:386`) |
| K17 | no | `serve.md:466`: "a page can put `/docs` in an iframe and may trick you into clicking there" |
| K22 | no | `serve.md:249`: "if it writes what it receives into the page without escaping it, a page on another site can open it with a script in that input" |
| K23 | no | `serve.md:222`: "Do not pass the router of the application `serve()` returns to `include_router` of another one: the checks do not come along" |

<<<<<<< HEAD
The zh-tw mirror holds the serve-page sentences of the first and the last three on the same lines. It was not searched for the others; `tests/docs` keeps its structure equal to the English page's.

`s3.py` and `s3.txt`: what is left of K1 (T-0060's S3), run in three forms, with controls: middleware that sends the path to a Tool, the same to another route, and a route class that overrides `matches()`.
=======
The zh-tw mirror holds the last three on the same lines. It was not searched for the others; `tests/docs` keeps its structure equal to the English page's.

`s3.py` and `s3.txt`: what is left of K1 (T-0060's S3), run with a small middleware that rewrites the path.
>>>>>>> origin/main
