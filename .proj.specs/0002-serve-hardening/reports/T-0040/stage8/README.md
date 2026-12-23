# T-0040 stage 8 evidence

Ticket build for the process rows: the wheel built from commit `1bcca8e`, the last commit that
changes `cantus/` (`git archive`, `uv build --wheel`; sha256
`d0640ff628558938b019d538f287f9c92a68f322b95575e26f3482f13035a144`), installed with its `serve`
extra into a fresh virtual environment outside the checkout (Python 3.13.11, uvicorn 0.56.0,
fastapi 0.167.0, macOS 27.2.1). Every server started from a new directory outside the checkout,
with a cleared environment and `PYTHONPATH` set to that directory; `<s8>` in the outputs stands for
the parent of those directories. Port 8792 was checked free before each start and after each stop;
each process was stopped by its process id; no `cantus serve` process was running before or after.
All runs on 2026-12-11. The registry is the C2 probe's `probe_tools.py` (one Tool, `add`).

| File | What it is |
|---|---|
| `s8_docs.sh`, `local.txt` | Surface: the real process over loopback TCP, `curl`. `cantus serve --auth-mode bearer`: `GET` and `HEAD` on `/openapi.json`, `/docs`, `/redoc`, `/docs/oauth2-redirect` without a token and with a wrong token answer 401 (16 answers); with the token 200 (8 answers); the schema lists `/tools/add`; `gated_routes` lists the four routes; `POST /docs` answers 405. `CANTUS_SERVE_DOCS_URL=/channels/docs` with auth `none` and with `bearer`, and `/{p}/docs` with auth `none`: the `cantus serve: error:` line, exit 1, the port not bound. `cantus serve` with auth off: 200 on the four routes for `GET` and `HEAD` |
| `browser.txt` | Surface: the Claude desktop app's built-in browser pane (Chromium) against the real process. Auth off: `/docs` renders the Swagger UI and lists the Tool; `/redoc` renders. `--auth-mode bearer`: `/docs`, `/redoc` and `/openapi.json` are served with status 401 and show the JSON body |

The browser rows ran on the wheel of `4d37c8d`. The one later commit, `1bcca8e`, changes a
docstring, the wording of one error message and page text; the browser rows were not run again
for it. The process rows ran three times (on `8f9a178`, `4d37c8d` and `1bcca8e`) with the same
answers; `local.txt` is the last run.

The token is random for each run and is not printed; the script replaces it in the server's
output.

Not verified: browsers other than Chromium; a real relay or tunnel in front of the server (the
relayed cases are in-process tests); `api-key` mode on the real process (in-process tests only);
Windows and Linux; fastapi versions other than 0.167.0 on the real process.
