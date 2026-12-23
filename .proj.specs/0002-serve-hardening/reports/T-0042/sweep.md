# T-0042: the final sweep of TR-66's pages (D48)

Pages as of `9a3f57e`, the last commit that changes them; the line numbers are that commit's. Part 1 quotes, for
each page of TR-66 in both locales, the sentences, table rows and commands on each of TR-66's five subjects. Part 2
lists what each behaviour ticket removed and the line that carries its replacement. Both were extracted from the
files by a script: the sections on the `Host` check and on the documentation routes are quoted whole, everything
else by the search terms below, so a sentence that treats a subject elsewhere without any of the terms is missing.
Whether each quoted sentence is true is judged by reading (row 19, stage 6).

One false sentence was found that way and by no pattern. The coordinating session checked the serve page sentence by
sentence against the code and found line 132 (both languages): code written before the auth gate "keeps working
unchanged on loopback". It is an old sentence that this epic made false: the JSON rule, the `Host` and `Origin`
checks and `TestClient`'s default base URL all changed what such code meets. Rewritten in `cf3d3eb`. The stage-6
reviewers found one more, "`auth_mode=none` … every request through the tunnel with `403`" on the three quickstart
pages, false with the opt-out; corrected in the same commit.

| Subject | Search terms | TR-66's false statement |
|---|---|---|
| Documentation routes under auth | the whole section; elsewhere the three paths or "documentation routes" / 「文件路由」 with a word about credentials | "stay public" |
| Whether the server checks `Host` | the whole section; elsewhere "`Host`" or "Host not allowed" | the server "does not check" `Host` |
| The install hint and install commands | `pip install` | the hint with `cantus[...]` |
| `curl` with a body to a Tool route | `curl` commands with `-d`, sentences on `curl -d` | no `Content-Type: application/json` |
| `cantus tui` through a tunnel | `cantus tui --url`, and sentences on a tunnel, exposure or `--auth-mode` | the command without `--auth-mode` |

Outcome: none of the five false statements is on a page now. Two notes that are not TR-66 statements:

- `docs/site/quickstart-desktop.md`, its mirror and `docs/quickstart-desktop.md` still show `pip install
  cantus-agent[serve]` and `[tui]` (and `[mlx]`, `[openai]` on the site page) without quotes, which zsh rejects. The
  package name is right. T-0036's plan leaves this to a `0000-maintenance` ticket of its own.
- The `curl` commands of the channel pages go to `/channels/…` or to the platform's own API, not to a Tool route.
  They send the JSON type as well.

## Part 1: what the pages say

### `docs/site/protocols/serve.md`

**Documentation routes under auth.**

- 62: With `auth_mode` `bearer` or `api-key` these three routes need the credential, which a browser does not send: see [documentation routes](#documentation-routes).
- 233: │ lists `require_auth` in its own `dependencies` (every tool route, the documentation routes, and the dashboard and introspection routes while their flags are on) │ `401` from the route │ served │
- 252: │ The Swagger UI at `http://127.0.0.1:8765/docs` or `http://localhost:8765/docs` │ works with `auth_mode=none` │ with auth on the page itself needs the credential, which a browser does not send: [documentation routes](#documentation-routes) │
- 270: ### Documentation routes need the credential {#documentation-routes}
- 272: With `auth_mode` `bearer` or `api-key`, FastAPI's documentation routes `/docs`, `/openapi.json` and `/redoc`, and the Swagger UI's OAuth2 redirect page `/docs/oauth2-redirect`, need the same credential as the tool routes.
- 272: Without it, or with a wrong one, each answers `401`, to `GET` and `HEAD` alike (a `GET` gets the body `{"detail":"Authentication required"}`), whatever `dashboard_requires_auth` and `introspection_requires_auth` are.
- 272: `/introspection/permissions` lists, in `gated_routes`, the ones that exist.
- 272: With `dashboard_requires_auth=false` or `introspection_requires_auth=false`, `/tools` or `/introspection/tools` still gives the same tool data without a credential.
- 272: With `auth_mode=none` the documentation routes answer without a credential, as every other route does then.
- 274: A browser does not send the credential, so with auth on it cannot open `/docs` or `/redoc`: it shows the `401` body.
- 274: Read the schema, which lists every tool's name, description and argument schema, with `curl`:
- 280: With `api-key`, send `-H "X-API-Key: $CANTUS_SERVE_API_KEY"` instead.
- 282: **Other paths.
- 282: `docs_url`, `openapi_url` and `redoc_url` move the three routes, and the moved routes need the credential the same way.
- 282: The redirect page stays at `/docs/oauth2-redirect` whatever `docs_url` is; it exists while `docs_url` and `openapi_url` are both set.
- 283: **A fixed path outside `/channels/`.
- 283: A `docs_url`, `openapi_url` or `redoc_url` that starts with `/channels/`, or that contains a `{` (the mark of a path parameter), is refused when the server is built: `serve()` raises `ValueError`, and `cantus serve` prints the error and exits with status 1.
- 283: Requests to paths under `/channels/` skip the remote gate and the `Host` and `Origin` checks ([local and remote requests](#local-and-remote-requests)), and a path with a parameter, such as `/{p}/docs`, can also answer under `/channels/`.
- 283: With `auth_mode=none`, a documentation route there could be read by remote requests that the other routes refuse, and by a web page using DNS rebinding.
- 284: **Through a relay.
- 284: With auth on, a request through a relay without a credential gets the route's `401`; with a valid one it is served whatever its `Host` ([the `Host` check](#host-check)).
- 284: A request that carries an `Origin` must still pass [the `Origin` check](#origin-check).
- 285: **A FastAPI version cantus does not know.
- 285: With auth on, `serve()` raises `RuntimeError` if the documentation routes it finds on the new application are not the ones the settings call for.
- 285: A FastAPI upgrade that registers these routes under other paths then stops the server at startup, where it would otherwise leave a route without the credential check.
- 285: `cantus serve` prints the message as one `cantus serve: error: …` line and exits with status 1.
- 287: Switch the routes off for everyone with `Settings(docs_url=None, openapi_url=None, redoc_url=None)`, or, in bash, by setting the three variables to empty values before `cantus serve`:
- 295: A request that passes the checks above then gets `404` from each route; with `openapi_url` off, `/docs` and `/redoc` are off too.
- 295: Only the bash form is shown: in PowerShell and cmd, an empty assignment can delete the variable instead of setting it empty, and that case has not been verified.

**Whether the server checks `Host`.**

- 8: [authentication](#authentication), and the checks that run before a request reaches a route: [local or remote](#local-and-remote-requests), [`Host`](#host-check), [`Origin`](#origin-check) and, for tool calls, [JSON only](#json-only).
- 85: │ `allowed_hosts` │ `list[str]` │ `[]` │ Extra names a request may give in `Host`: host names or IP literals, without a port and without `*`. See [the `Host` check](#host-check) │
- 132: What it accepts on loopback is narrower now, with or without auth: a tool call must be [JSON](#json-only), and an unknown [`Host`](#host-check) or a web page on another [`Origin`](#origin-check) is refused.
- 138: │ `none` (default) │ (none) │ — │ The default, kept so that older code still starts. Not advised even on loopback: nothing but the [`Host`](#host-check) and [`Origin`](#origin-check) checks and the [JSON-only rule](#json-only) stands between a web page open in your browser and your tools, and they cover browser pages only, not other programs on the machine │
- 139: │ `bearer` │ `Authorization: Bearer <token>` │ `CANTUS_SERVE_BEARER_TOKEN` │ Standard RFC 6750 Bearer. Advised even on loopback. Behind any relay (tunnel, reverse proxy, container or Colab port proxy), always use this mode or `api-key`. A relay that marks what it forwards (Cloudflare Tunnel does) gets `403` without auth, but one that does not (nginx's default `proxy_pass`) looks like a local request, and is served if it rewrites `Host` to loopback │
- 196: With it off, `/tools`, `/health`, and `/events` return 200 to anonymous requests, provided the request names an allowed host wherever the [`Host` check](#host-check) applies, while `POST /tools/<name>` still requires a token.
- 206: A per-route flag still applies: with `dashboard_requires_auth=false`, `/tools`, `/health` and `/events` need no credential; a request that reaches them through a relay must then name an allowed host (see [the `Host` check](#host-check)).
- 208: Whether requests through other relays are refused, Colab and Codespaces port proxies among them, has not been verified against a cantus server: do not count on the refusal there. nginx's default `proxy_pass` adds none of these headers, and neither do `ssh -R`, `socat` or `kubectl port-forward`, so their requests look local and meet the [`Host` check](#host-check) instead: turn auth on rather than relying on either.
- 208: When the reported address is neither a loopback address nor the IP address of a remote connection (for example a socket path, a name, `0.0.0.0` or a malformed value), the request is remote but still meets the `Host` check, under the same rule as a request through a relay: on an app built with auth on it is exempt only if it carries a credential or its route demands one.
- 211: The server then starts on any host and lets remote requests through without auth; a request through a relay that marks itself must still name an allowed host (see [the `Host` check](#host-check)) and, if it carries an `Origin`, come from an allowed origin (see [the `Origin` check](#origin-check)).
- 213: Written that way on an HTTP route, a missing credential gets `401` through a relay too (`require_auth` cannot serve a WebSocket route); attached any other way (as a parameter, or, on current FastAPI versions, on `include_router`), the route still checks the credential, but a request through a relay without one may get `400 Host not allowed` first.
- 216: A refused WebSocket handshake gets the same answer as an HTTP request (`403`, or `400` from the `Host` check); an ASGI server without the WebSocket denial-response extension closes it with code 1008 instead.
- 216: The checks run in a fixed order and only the first that fails answers and writes a record: the remote gate (`403`), the [`Host` check](#host-check) (`400`), the [`Origin` check](#origin-check) (`403`), the [JSON-only rule](#json-only) (`415`), and after them the route's own authentication (`401`).
- 218: ### The `Host` check {#host-check}
- 220: A **local** request must name the server by `localhost`, a loopback IP address (`127.0.0.1`, `[::1]`) or an entry of `allowed_hosts`; the port is ignored and case does not matter.
- 220: Anything else, a missing `Host` header or more than one, gets `400 {"detail":"Host not allowed"}` and no tool runs.
- 220: This is what stops DNS rebinding: a page that points its own domain name at `127.0.0.1` sends that domain name as `Host`.
- 220: The check covers every path except those under `/channels/`, unregistered paths and WebSocket handshakes included, and it does not depend on `auth_mode`.
- 222: **`allowed_hosts`.
- 222: A list of extra names for this machine, for example `Settings(allowed_hosts=["dev.local"])` or `CANTUS_SERVE_ALLOWED_HOSTS='["dev.local"]'` (a JSON list).
- 222: An entry is a host name or an IP literal without a port; an IPv6 literal may be written with or without brackets, and a name is ASCII, so an internationalised name is written in its `xn--` form.
- 222: `*`, a trailing dot, a port and a zone identifier are rejected when `Settings` is built, and `serve()` raises `ValueError` for a value assigned afterwards that is not a list of valid entries.
- 222: Set it before `serve()`: an entry added to `app.state.settings` afterwards is ignored.
- 222: Add only names you set up yourself, because the `host` in a refusal record can be an attacker page's domain.
- 222: Prefer a name you map in your own hosts file: anyone on the same network can answer a lookup for a `.local` name such as the `dev.local` above.
- 222: It is not a browser origin (a page served under one of these names also needs its origin in [`allowed_origins`](#origin-check)), and it is not a way to open a tunnel: with `auth_mode=none`, adding a relay's public name lets in every request that names it whenever the relay does not mark its requests, or the opt-out is set.
- 223: **`0.0.0.0`.
- 223: `http://0.0.0.0:8765`, the address uvicorn prints for `--host 0.0.0.0`, is refused like any other name.
- 223: On the machine that runs the server, open `http://127.0.0.1:8765`; `cantus serve` prints the address to open on stderr when it binds `0.0.0.0` or `::` (`http://[::1]:8765` for `::`), unless you put the bind address in `allowed_hosts`.
- 224: **Requests through a relay.
- 224: A request that is remote only because of a relay's header (it arrived on loopback) skips the `Host` check when it carries a valid credential, or when its route lists `require_auth` in its own `dependencies`; in the second case a missing credential gets the route's `401`.
- 224: Otherwise it meets the check, and a foreign `Host` gets `400`.
- 224: So through Cloudflare Tunnel, a route that needs no credential (one opened by `dashboard_requires_auth=false` or `introspection_requires_auth=false`, every route under the opt-out, a path that matches nothing or a method that matches none, such as a browser's `OPTIONS` preflight, a WebSocket route) answers `400` unless the request carries a credential or the tunnel's host name is in `allowed_hosts` (under the opt-out there is no credential to send, so only `allowed_hosts` applies).
- 224: On Colab the port proxy's `Host` is an internal name that changes with each runtime (measured in 2026-12), so send a credential there.
- 224: The reason for the rule: a page using DNS rebinding can add `X-Forwarded-For` to its own requests, so that header alone must not switch the check off.
- 225: **What it does not cover.
- 225: A request that arrived on another IP address of the machine (not loopback) skips the check, so on a server bound to `0.0.0.0` a route that needs no credential can still be read by a rebinding page that points at the machine's LAN address: keep auth on and the per-route flags at their defaults there.
- 225: A relay that rewrites `Host` to loopback (nginx's default `proxy_pass`) passes the check, and one that keeps the public name without marking its requests gets `400`: for both, turn auth on first, and add the public name to `allowed_hosts` only after that, if the second case needs it.
- 225: A server published from a container or a VM (for example `docker run -p 127.0.0.1:8765:8765`) sees the container's address, not loopback.
- 225: Its requests are remote: without auth and without the opt-out they get `403`, and they skip the check as well.
- 225: The check stops a page from reading answers through DNS rebinding; requests a page sends from its own site are the business of the [`Origin` check](#origin-check).
- 226: **It is not access control.
- 226: The check is about what a browser page can do.
- 226: A client that chooses its own `Host` (anyone who reaches the server through a reverse proxy or TCP tunnel that passes `Host` along) can send `Host: localhost` and pass, so a relay still needs auth on.
- 226: And with auth on, a page can still try tokens through a request it marks as relayed, getting `401` for each wrong one: use a long random token, as the quickstart generates.
- 227: **The log.
- 227: `refused host: POST "/tools/add" host="attacker.example:8765" forwarding="none" advice="open http://localhost:8765 or http://127.0.0.1:8765; a name of your own for this machine can go in allowed_hosts"`.
- 227: A missing header is written `<missing>`, a repeated one `<duplicate:2>` followed by its first value, and a value that itself begins with `<` is written with `\x3c`.
- 227: A request that carries a relay's header gets `advice="this request came through a relay: send a credential, turning authentication on first if it is off; add the relay's host name to allowed_hosts only with authentication on"`.
- 229: What a request gets when the app was built with auth on, a relay on this machine marked it (it arrived on loopback), and its `Host` is not an allowed name.
- 229: With `auth_mode=none` it gets `403`, or `400` under the opt-out; a request the relay did not mark is local and gets `400` whatever it carries; one that arrived on another IP address of the machine is not checked at all.
- 229: The table is about the `Host` check alone: before the route answers, a request that carries an `Origin` must also pass [the `Origin` check](#origin-check) (`403`), and a tool call must be JSON (`415`):
- 231: │ The route │ No credential │ Valid credential │
- 233: │ lists `require_auth` in its own `dependencies` (every tool route, the documentation routes, and the dashboard and introspection routes while their flags are on) │ `401` from the route │ served │
- 234: │ has `require_auth` attached another way, needs no credential, is a WebSocket route, or does not exist │ `400 Host not allowed` │ passed on to the app │
- 236: The first row does not apply while `require_auth` is replaced through `app.dependency_overrides`.
- 242: They come from the connection, never from the request's `Host`, so a name you put in `allowed_hosts` is not an own origin.
- 244: If you do add it, never allow every origin: for a request that skips this check (below), the missing CORS headers are what kept other pages out.
- 245: A request that arrived on another IP address of the machine skips the check and relies on auth: a server bound to `0.0.0.0`, one published from a container or a VM (it sees the container's address, as the [`Host` check](#host-check) explains), one behind a relay on another machine.
- 283: Requests to paths under `/channels/` skip the remote gate and the `Host` and `Origin` checks ([local and remote requests](#local-and-remote-requests)), and a path with a parameter, such as `/{p}/docs`, can also answer under `/channels/`.
- 284: With auth on, a request through a relay without a credential gets the route's `401`; with a valid one it is served whatever its `Host` ([the `Host` check](#host-check)).
- 340: The other four are the refusals described under [Authentication](#authentication): the [`Host` check](#host-check), the [`Origin` check](#origin-check), the [JSON-only rule](#json-only) and the [remote gate](#local-and-remote-requests).
- 342: The server takes the address a request arrived on from the base URL, so with `TestClient`'s default, `http://testserver`, every request counts as remote: with `auth_mode` `none` it gets `403`, or `400` for its `Host` if you set the opt-out.
- 455: ⚠️ **The `auth_mode=none` config cliff**: when `auth_mode` is `none` (the default), there is no authentication to apply, so `introspection_requires_auth` (and `dashboard_requires_auth`) **are ignored** and `/introspection` is readable by every local request (and by remote ones too if you set the opt-out, where a request through a relay must still pass the [`Host` check](#host-check); otherwise remote requests get `403`).
- 455: It cannot read `/introspection` (a browser does not let a page read another site's answers, and the [`Host` check](#host-check) closes the way around that through DNS rebinding) and it cannot run a tool (the [`Origin` check](#origin-check) and the [JSON-only rule](#json-only)), but any other program on the machine can do both.

**The install hint and install commands.**

- 17: FastAPI, uvicorn, and pydantic-settings sit behind a lazy import gate, so if they are not installed, `import cantus.serve` raises an `ImportError` telling you to run `pip install "cantus-agent[serve]"` (in a uv environment, `uv pip install "cantus-agent[serve]"`):
- 20: pip install "cantus-agent[serve]"
- 302: Downstream can write `pip install "cantus-agent[security]"` to express install intent.

**`curl` with a body to a Tool route.**

- 155: curl http://localhost:8765/tools/my_tool -H "Content-Type: application/json" -d '{"value":"hi"}'
- 161: curl http://localhost:8765/tools/my_tool -H "Authorization: Bearer $CANTUS_SERVE_BEARER_TOKEN" -H "Content-Type: application/json" -d '{"value":"hi"}'
- 178: curl http://localhost:8765/tools/my_tool -H "X-API-Key: $CANTUS_SERVE_API_KEY" -H "Content-Type: application/json" -d '{"value":"hi"}'
- 184: A tool call must say its body is JSON; `curl -d` alone sends a form type and gets `415` (see [Tool calls take JSON only](#json-only)).
- 264: `curl -d '{...}'` alone sends a form type.

**`cantus tui` through a tunnel.** The page does not treat it.

### `docs/site/tui.md`

**Documentation routes under auth.** The page does not treat it.

**Whether the server checks `Host`.**

- 61: │ `/introspection answered HTTP 401: Authentication required` │ The server answered with an error, followed by the server's own reason. For `401`, check `--auth-mode` and the token. For `400` and `403`, the reason names the check that refused the request │

**The install hint and install commands.**

- 9: The Textual dependency sits behind a lazy import gate, so if the extra is missing, `cantus tui` prints this line and exits with status 1: `cantus tui: error: the tui extra is not installed. Run: pip install "cantus-agent[tui]" (in a uv environment: uv pip install "cantus-agent[tui]")`.
- 12: pip install "cantus-agent[tui]"

**`curl` with a body to a Tool route.** The page does not treat it.

**`cantus tui` through a tunnel.**

- 13: cantus tui --url http://127.0.0.1:8765
- 16: A server started with `--auth-mode bearer`, as the [desktop quickstart](./quickstart-desktop.md#serve-via-cli) does, answers `401` on `/introspection` until the TUI sends the same token.
- 19: cantus tui --url http://127.0.0.1:8765 --auth-mode bearer
- 26: │ `--url` │ `http://127.0.0.1:8765` │ Base URL of the target `cantus serve` (either a local address or one exposed through a tunnel; whenever a tunnel or proxy is in front, run the server with `--auth-mode bearer` or `api-key`; without auth (and without the opt-out), a server behind Cloudflare Tunnel answers the TUI with `403`) │
- 27: │ `--auth-mode` │ `none` │ Authentication mode; one of `none` / `bearer` / `api-key`. Must match the server's `auth_mode` │
- 52: So even when you connect to a publicly exposed server, the Inspector will not surface secrets or PII.
- 61: │ `/introspection answered HTTP 401: Authentication required` │ The server answered with an error, followed by the server's own reason. For `401`, check `--auth-mode` and the token. For `400` and `403`, the reason names the check that refused the request │
- 74: `--auth-mode` must match the server's `auth_mode`.
- 76: │ `--auth-mode` │ Header │ Token environment variable │
- 86: cantus tui --url https://<slug>.trycloudflare.com --auth-mode bearer
- 93: Always do so once it is exposed publicly.

### `docs/site/quickstart-desktop.md`

**Documentation routes under auth.**

- 110: With bearer auth on, `/docs`, `/openapi.json` and `/redoc`, which list every tool's name, description and arguments, need the token too, so a browser cannot open them.
- 124: Bearer auth covers `/docs`, `/openapi.json` and `/redoc` as well: a request without the token gets `401`, locally or through the tunnel.

**Whether the server checks `Host`.** The page does not treat it.

**The install hint and install commands.**

- 18: uv pip install cantus-agent
- 56: The same factory accepts `"anthropic/claude-..."`, `"google/gemini-..."`, and `"groq/..."` once you install the matching extras (`uv pip install "cantus-agent[anthropic,google,groq]"`).
- 77: pip install cantus-agent[serve]
- 144: pip install cantus-agent[tui]
- 180: pip install cantus-agent[mlx]
- 201: pip install cantus-agent[openai]

**`curl` with a body to a Tool route.** The page does not treat it.

**`cantus tui` through a tunnel.**

- 124: The quick tunnel itself is unauthenticated: anyone who learns the URL can reach your FastAPI app, so keep the server on `--auth-mode bearer` as started above, and rotate the token between sessions.
- 124: Over the tunnel, `--auth-mode bearer` protects them alongside the `/tools` routes; with `auth_mode=none` and no opt-out, the server answers every request through the tunnel with `403` except those under `/channels/*` ([local and remote requests](./protocols/serve.md#local-and-remote-requests)).
- 128: Install the `tui` extra and point it at the same server (local or tunnelled).
- 128: The server and the tunnel already hold two shells, so open a third one in the same folder, with the same Python environment active, and set the same token there; without it, `/introspection` and `/health` answer `401`:
- 145: cantus tui --url http://127.0.0.1:8765 --auth-mode bearer
- 148: Match `--auth-mode` to the server.
- 148: With `--auth-mode bearer` it reads `CANTUS_SERVE_BEARER_TOKEN` from the environment; with `--auth-mode api-key` it reads `CANTUS_SERVE_API_KEY`.
- 148: The workflow step trace shows only de-sensitized summaries (tool names, argument key names, and result/exception type names, never their values), so it is safe to inspect even on a tunnelled server.

### `docs/site/channels/line.md`

**Documentation routes under auth.**

- 87: With bearer auth on, `/docs`, `/openapi.json` and `/redoc`, which list every tool, need the token too: a request without it gets `401`, locally or through the tunnel; [`cantus.serve` core](../protocols/serve.md#documentation-routes) shows how to read them with `curl` and how to switch them off.

**Whether the server checks `Host`.** The page does not treat it.

**The install hint and install commands.** The page does not treat it.

**`curl` with a body to a Tool route.**

- 149: curl -i -X POST http://127.0.0.1:8765/channels/line -H "X-Line-Signature: $SIG" -H "Content-Type: application/json" -d "$BODY"

**`cantus tui` through a tunnel.** The page does not treat it.

### `docs/site/channels/telegram.md`

**Documentation routes under auth.**

- 79: With bearer auth on, `/docs`, `/openapi.json` and `/redoc`, which list every tool, need the token too: a request without it gets `401`, locally or through the tunnel; [`cantus.serve` core](../protocols/serve.md#documentation-routes) shows how to read them with `curl` and how to switch them off.

**Whether the server checks `Host`.** The page does not treat it.

**The install hint and install commands.** The page does not treat it.

**`curl` with a body to a Tool route.**

- 90: curl -i -X POST "https://api.telegram.org/bot${BOT_TOKEN}/setWebhook" -H "Content-Type: application/json" -d "{\"url\":\"${WEBHOOK_URL}\",\"secret_token\":\"${SECRET_TOKEN}\"}"
- 139: curl -i -X POST http://127.0.0.1:8765/channels/telegram -H "X-Telegram-Bot-Api-Secret-Token: $CANTUS_SERVE_CHANNEL_TELEGRAM_SECRET_TOKEN" -H "Content-Type: application/json" -d '{"update_id":1,"message":{"chat":{"id":123},"text":"hi"}}'

**`cantus tui` through a tunnel.** The page does not treat it.

### `docs/site/channels/discord.md`

**Documentation routes under auth.**

- 90: With bearer auth on, `/docs`, `/openapi.json` and `/redoc`, which list every tool, need the token too: a request without it gets `401`, locally or through the tunnel; [`cantus.serve` core](../protocols/serve.md#documentation-routes) shows how to read them with `curl` and how to switch them off.

**Whether the server checks `Host`.** The page does not treat it.

**The install hint and install commands.** The page does not treat it.

**`curl` with a body to a Tool route.**

- 109: curl -X POST "https://discord.com/api/v10/applications/$APP_ID/commands" -H "Authorization: Bot $BOT" -H "Content-Type: application/json" -d '{"name":"ping","description":"Reply with pong","type":1}'

**`cantus tui` through a tunnel.** The page does not treat it.

### `docs/quickstart-desktop.md`

**Documentation routes under auth.**

- 104: With bearer auth on, `/docs`, `/openapi.json` and `/redoc`, which list every tool's name, description and arguments, need the token too, so a browser cannot open them.
- 104: The "Documentation routes need the credential" section of [`cantus.serve` core](./site/protocols/serve.md) shows how to read the schema with `curl` and how to switch the routes off.
- 118: Bearer auth covers `/docs`, `/openapi.json` and `/redoc` as well: a request without the token gets `401`, locally or through the tunnel.

**Whether the server checks `Host`.** The page does not treat it.

**The install hint and install commands.**

- 18: uv pip install cantus-agent
- 54: The same factory accepts `"anthropic/claude-..."`, `"google/gemini-..."`, and `"groq/..."` once you install the matching extras (`uv pip install "cantus-agent[anthropic,google,groq]"`).
- 71: pip install cantus-agent[serve]
- 138: pip install cantus-agent[tui]
- 173: uv pip install "cantus-agent[mlx]"
- 193: uv pip install "cantus-agent[openai]"

**`curl` with a body to a Tool route.** The page does not treat it.

**`cantus tui` through a tunnel.**

- 118: The quick tunnel itself is unauthenticated: anyone who learns the URL can reach your FastAPI app, so keep the server on `--auth-mode bearer` as started above, and rotate the token between sessions.
- 118: Over the tunnel, `--auth-mode bearer` protects them alongside the `/tools` routes; with `auth_mode=none` and no opt-out, the server answers every request through the tunnel with `403` except those under `/channels/*` (see "Local and remote requests" in [`cantus.serve` core](./site/protocols/serve.md)).
- 122: Install the `tui` extra and point it at the same server (local or tunnelled).
- 122: The server and the tunnel already hold two shells, so open a third one in the same folder, with the same Python environment active, and set the same token there; without it, `/introspection` and `/health` answer `401`:
- 139: cantus tui --url http://127.0.0.1:8765 --auth-mode bearer
- 142: Match `--auth-mode` to the server: with `--auth-mode bearer` it reads `CANTUS_SERVE_BEARER_TOKEN` from the environment, and with `--auth-mode api-key` it reads `CANTUS_SERVE_API_KEY` — treat both as secrets and never log or share them.
- 142: The workflow step trace shows only de-sensitized summaries (tool names, argument key names, and result/exception type names, never their values), so it is safe to inspect even on a tunnelled server.

### `docs/site/zh-tw/protocols/serve.md`

**Documentation routes under auth.**

- 62: `auth_mode` 是 `bearer` 或 `api-key` 時，這三個路由需要憑證，而瀏覽器不會送憑證：見[文件路由](#documentation-routes)。
- 233: │ 在自己的 `dependencies` 裡列了 `require_auth`（每個 tool 路由、文件路由，以及旗標開著時的 dashboard 與 introspection 路由） │ 路由回的 `401` │ 正常處理 │
- 252: │ `http://127.0.0.1:8765/docs` 或 `http://localhost:8765/docs` 的 Swagger UI │ `auth_mode=none` 時可以用 │ 開了 auth 時，這個頁面本身就需要憑證，而瀏覽器不會送憑證：見[文件路由](#documentation-routes) │
- 270: ### 文件路由需要憑證 {#documentation-routes}
- 272: `auth_mode` 是 `bearer` 或 `api-key` 時，FastAPI 的文件路由 `/docs`、`/openapi.json` 和 `/redoc`，加上 Swagger UI 的 OAuth2 redirect 頁面 `/docs/oauth2-redirect`，都需要跟 tool 路由一樣的憑證。
- 272: 請求沒帶或帶錯時，每個路由都回 `401`，`GET` 和 `HEAD` 都一樣（`GET` 會拿到 `{"detail":"Authentication required"}` 這段內容），跟 `dashboard_requires_auth`、`introspection_requires_auth` 怎麼設無關。
- 272: `/introspection/permissions` 的 `gated_routes` 會列出其中存在的路由。
- 272: 設了 `dashboard_requires_auth=false` 或 `introspection_requires_auth=false` 時，`/tools` 或 `/introspection/tools` 不帶憑證仍然拿得到同樣的 tool 資料。
- 272: `auth_mode=none` 時，文件路由跟其他路由一樣，不帶憑證就會回應。
- 274: 瀏覽器不會帶憑證，所以開了 auth 之後，用瀏覽器打不開 `/docs` 和 `/redoc`，只會看到 `401` 的內容。
- 274: schema 會列出每個 tool 的名稱、說明與參數 schema，要讀它請用 `curl`：
- 280: 用 `api-key` 時，改送 `-H "X-API-Key: $CANTUS_SERVE_API_KEY"`。
- 282: **換路徑。** `docs_url`、`openapi_url` 和 `redoc_url` 可以搬動這三個路由，搬過去的路由一樣需要憑證。
- 282: redirect 頁面不管 `docs_url` 設成什麼，都留在 `/docs/oauth2-redirect`；`docs_url` 和 `openapi_url` 都有設的時候它才存在。
- 283: **必須是 `/channels/` 以外的固定路徑。** `docs_url`、`openapi_url` 或 `redoc_url` 以 `/channels/` 開頭，或含有 `{`（路徑參數的記號）時，建立伺服器的當下就會被拒絕：`serve()` 丟出 `ValueError`，`cantus serve` 則印出錯誤，結束代碼是 1。
- 283: 送到 `/channels/` 底下路徑的請求不經過遠端閘門，也不檢查 `Host` 和 `Origin`（見[本機與遠端請求](#local-and-remote-requests)），而帶參數的路徑（例如 `/{p}/docs`）在 `/channels/` 底下也可能回應。
- 283: `auth_mode=none` 時，其他路由會拒絕的遠端請求，以及使用 DNS rebinding 的網頁，就能讀到放在那裡的文件路由。
- 284: **經過中繼。** 開了 auth 時，經過中繼而沒帶憑證的請求會拿到路由回的 `401`；帶了有效憑證就正常處理，不管 `Host` 是什麼（見 [`Host` 檢查](#host-check)）。
- 284: 帶了 `Origin` 的請求仍然要通過 [`Origin` 檢查](#origin-check)。
- 285: **cantus 不認得的 FastAPI 版本。** 開了 auth 時，如果 `serve()` 在新建的 app 上找到的文件路由跟設定要求的不一樣，就會丟出 `RuntimeError`。
- 285: FastAPI 升級後若把這些路由註冊在別的路徑，伺服器會在啟動時就停下來，不會留下一條沒檢查憑證的路由。
- 285: `cantus serve` 會把訊息印成一行 `cantus serve: error: …`，並以結束代碼 1 結束。
- 287: 要對所有人關掉這些路由，可以用 `Settings(docs_url=None, openapi_url=None, redoc_url=None)`；在 bash 裡，也可以在執行 `cantus serve` 之前把這三個變數設成空值：
- 295: 設好之後，通過上面那些檢查的請求會從這三個路由拿到 `404`；`openapi_url` 關掉時，`/docs` 和 `/redoc` 也跟著關掉。
- 295: 這裡只列 bash 的寫法：在 PowerShell 和 cmd 裡，指派空值可能會直接刪掉變數，而不是設成空字串，這個情況還沒驗證過。

**Whether the server checks `Host`.**

- 8: [Authentication](#authentication)，以及請求抵達路由之前的檢查：[本機或遠端](#local-and-remote-requests)、[`Host`](#host-check)、[`Origin`](#origin-check)，tool 呼叫還有[只收 JSON](#json-only)。
- 8: `/channels/` 底下的路徑完全不做這些檢查；
- 85: │ `allowed_hosts` │ `list[str]` │ `[]` │ 請求的 `Host` 還可以使用的名稱：主機名稱或 IP 位址，不帶 port，也不能用 `*`。見 [`Host` 檢查](#host-check) │
- 132: 不過它在 loopback 上接受的請求變少了，有沒有開 auth 都一樣：tool 呼叫必須是 [JSON](#json-only)，不認得的 [`Host`](#host-check) 和其他 [`Origin`](#origin-check) 的網頁會被拒絕。
- 138: │ `none`（預設） │ （無） │ — │ 預設值，保留它是為了讓舊程式仍能啟動。就算只在 loopback 也不建議：你瀏覽器裡開著的網頁和你的 tool 之間，只隔著 [`Host`](#host-check) 與 [`Origin`](#origin-check) 檢查和[只收 JSON 的規則](#json-only)，而這些只管瀏覽器裡的網頁，管不到這台機器上的其他程式 │
- 139: │ `bearer` │ `Authorization: Bearer <token>` │ `CANTUS_SERVE_BEARER_TOKEN` │ 標準的 RFC 6750 Bearer。就算只在 loopback 也建議開啟。前面只要有任何中繼（tunnel、reverse proxy、container 或 Colab port proxy），都務必使用這個模式或 `api-key`。會標記轉送請求的中繼（Cloudflare Tunnel 會）沒開 auth 時會拿到 `403`，但不做標記的中繼（nginx 預設的 `proxy_pass`）看起來就跟本機請求一樣，而且只要它把 `Host` 改寫成 loopback 就會被處理 │
- 196: 關掉之後，`/tools`、`/health`、`/events` 對匿名請求會回 200，條件是請求的 `Host` 是允許的名稱（什麼時候會檢查，見 [`Host` 檢查](#host-check)）；但 `POST /tools/<name>` 仍然需要 token。
- 206: 個別路由的旗標照樣有效：`dashboard_requires_auth=false` 時，`/tools`、`/health`、`/events` 不需要憑證；經過中繼打到這些路由的請求，`Host` 則必須是允許的名稱（見 [`Host` 檢查](#host-check)）。
- 208: nginx 預設的 `proxy_pass` 一個都不加，`ssh -R`、`socat`、`kubectl port-forward` 也一樣，它們轉來的請求看起來就是本機請求，改由 [`Host` 檢查](#host-check)把關：請開 auth，不要指望這兩道檢查替你擋。
- 208: 回報的位址既不是 loopback、也不是遠端連線的 IP（例如 socket 路徑、名稱、`0.0.0.0` 或格式異常的值）時，請求算遠端，但照樣檢查 `Host`，規則和經過中繼的請求相同：只有在 app 建立時有開 auth，而且請求帶了憑證或它要去的路由要求憑證時才豁免。
- 211: 這時伺服器可以綁任何 host，遠端請求也不需要 auth 就能通過；經過會標記請求的中繼進來的請求，`Host` 仍然必須是允許的名稱（見 [`Host` 檢查](#host-check)），帶了 `Origin` 的話還必須是允許的 origin（見 [`Origin` 檢查](#origin-check)）。
- 212: **`/channels/` 底下的路徑**不做這些檢查，WebSocket 也一樣：每個 channel 自己驗證平台的簽章或 secret。
- 213: **你自己加的路由。** 有開 auth 時，遠端請求由各路由自己的 auth dependency 擋下；經過中繼、打到沒有這個 dependency 的路由的請求，`Host` 還必須是允許的名稱。
- 213: 在 HTTP 路由上這樣寫的話，經過中繼而沒帶憑證的請求也會拿到 `401`（`require_auth` 不能用在 WebSocket 路由上）；用其他方式掛（寫成參數，或在目前的 FastAPI 版本上掛在 `include_router`）的路由一樣會檢查憑證，但經過中繼又沒帶憑證的請求可能會先拿到 `400 Host not allowed`。
- 216: 被拒絕的 WebSocket 握手拿到的回應跟 HTTP 請求一樣（`403`，或 `Host` 檢查的 `400`）；ASGI server 如果不支援 WebSocket denial response 擴充，則改用 1008 關閉連線。
- 216: 各項檢查的順序固定，只有第一個沒過的檢查會回應並寫紀錄：遠端閘門（`403`）、[`Host` 檢查](#host-check)（`400`）、[`Origin` 檢查](#origin-check)（`403`）、[只收 JSON 的規則](#json-only)（`415`），之後才是路由自己的認證（`401`）。
- 218: ### `Host` 檢查 {#host-check}
- 220: **本機**請求的 `Host` 必須是 `localhost`、loopback IP 位址（`127.0.0.1`、`[::1]`）或 `allowed_hosts` 裡的名稱；不比 port，也不分大小寫。
- 220: 其他名稱、沒有 `Host` 標頭，或 `Host` 標頭超過一個，都會拿到 `400 {"detail":"Host not allowed"}`，任何 tool 都不會執行。
- 220: 擋下 DNS rebinding 的就是這項檢查：把自己的網域名稱指向 `127.0.0.1` 的網頁，送出的 `Host` 會是那個網域名稱。
- 220: 除了 `/channels/` 底下的路徑，每個路徑都會檢查，包含沒有註冊的路徑和 WebSocket 握手；這項檢查跟 `auth_mode` 無關。
- 222: **`allowed_hosts`。** 這台機器額外可以用的名稱清單，例如 `Settings(allowed_hosts=["dev.local"])` 或 `CANTUS_SERVE_ALLOWED_HOSTS='["dev.local"]'`（JSON list）。
- 222: 每一項是不帶 port 的主機名稱或 IP；IPv6 可以加方括號也可以不加，名稱只能用 ASCII，所以國際化網域名稱要寫成 `xn--` 的形式。
- 222: `*`、結尾的點、port 和 zone identifier 在建立 `Settings` 時就會被拒絕；建立之後才指定的值如果不是合法項目組成的 list，`serve()` 會丟 `ValueError`。
- 222: 請在呼叫 `serve()` 之前設定：之後才加進 `app.state.settings` 的項目不會生效。
- 222: 只加你自己設定的名稱，因為拒絕紀錄裡的 `host` 可能是攻擊網頁的網域。
- 222: 最好用你寫在自己 hosts 檔裡的名稱：同一個網路上的任何人都能回應 `.local` 名稱（例如上面的 `dev.local`）的查詢。
- 222: 它不是瀏覽器的 origin（用這些名稱開的頁面，origin 還要另外放進 [`allowed_origins`](#origin-check)），也不是用來開放 tunnel 的方法：`auth_mode=none` 時把中繼的公開名稱加進去，只要中繼不標記請求，或設了 opt-out，所有用這個名稱的請求都進得來。
- 223: **`0.0.0.0`。** `http://0.0.0.0:8765`（用 `--host 0.0.0.0` 時 uvicorn 印出的位址）跟其他名稱一樣會被拒絕。
- 223: 在執行伺服器的那台機器上，請開 `http://127.0.0.1:8765`；`cantus serve` 綁 `0.0.0.0` 或 `::` 時會在 stderr 印出該開的位址（綁 `::` 時是 `http://[::1]:8765`），除非你把綁定的位址放進了 `allowed_hosts`。
- 224: **經過中繼的請求。** 只因為中繼加的標頭才算遠端的請求（它是從 loopback 進來的），帶了有效憑證時不檢查 `Host`；它要去的路由在自己的 `dependencies` 裡列了 `require_auth` 時也不檢查，這時沒帶憑證會拿到該路由的 `401`。
- 224: 其他情況照樣檢查，`Host` 是外部名稱就回 `400`。
- 224: 所以經過 Cloudflare Tunnel 時，不需要憑證的路由（用 `dashboard_requires_auth=false` 或 `introspection_requires_auth=false` 開放的路由、設了 opt-out 時的所有路由、對不到任何路由的路徑、對不到的方法（例如瀏覽器的 `OPTIONS` preflight）、WebSocket 路由）會回 `400`，除非請求帶了憑證，或 tunnel 的主機名稱在 `allowed_hosts` 裡（設了 opt-out 時沒有憑證可帶，只剩 `allowed_hosts` 這條路）。
- 224: 在 Colab 上，port proxy 送來的 `Host` 是每個 runtime 都不同的內部名稱（2026-12 實測過），所以在那裡請帶憑證。
- 224: 這條規則的原因：使用 DNS rebinding 的網頁可以在自己的請求加上 `X-Forwarded-For`，所以不能單靠這個標頭就關掉檢查。
- 225: **它擋不到的情況。** 從這台機器的其他 IP 位址（不是 loopback）進來的請求不檢查 `Host`，所以綁 `0.0.0.0` 的伺服器上，不需要憑證的路由仍然可能被指向這台機器 LAN 位址的 rebinding 網頁讀到：在這種伺服器上請開 auth，個別路由的旗標也維持預設值。
- 225: 把 `Host` 改寫成 loopback 的中繼（nginx 預設的 `proxy_pass`）會通過檢查，保留公開名稱又不標記請求的中繼會拿到 `400`：兩種都請先開 auth，第二種有需要時，開了 auth 之後才把公開名稱加進 `allowed_hosts`。
- 225: 從 container 或 VM 發佈出來的伺服器（例如 `docker run -p 127.0.0.1:8765:8765`）看到的是 container 的位址，不是 loopback。
- 225: 它的請求算遠端：沒開 auth、又沒設 opt-out 時會拿到 `403`，同樣也不檢查 `Host`。
- 225: 這項檢查擋的是網頁經由 DNS rebinding 讀到回應；網頁從它自己的網站送出的請求，由 [`Origin` 檢查](#origin-check)處理。
- 226: **它不是存取控制。** 這項檢查管的是瀏覽器網頁能做什麼。
- 226: 能自己決定 `Host` 的 client（經過會原樣轉送 `Host` 的 reverse proxy 或 TCP tunnel 連進來的任何人）可以送 `Host: localhost` 通過檢查，所以中繼後面仍然要開 auth。
- 226: 另外，開了 auth 時，網頁還是可以把請求標成經過中繼來試 token，每猜錯一次拿到一個 `401`：請用夠長的隨機 token，quickstart 產生的就是。
- 227: **Log。** `refused host: POST "/tools/add" host="attacker.example:8765" forwarding="none" advice="open http://localhost:8765 or http://127.0.0.1:8765; a name of your own for this machine can go in allowed_hosts"`。
- 227: 沒有標頭時寫成 `<missing>`，重複時寫成 `<duplicate:2>` 加上第一個值；值本身以 `<` 開頭時，開頭會寫成 `\x3c`。
- 227: 帶有中繼標頭的請求則是 `advice="this request came through a relay: send a credential, turning authentication on first if it is off; add the relay's host name to allowed_hosts only with authentication on"`。
- 229: app 建立時有開 auth、這台機器上的中繼標記了請求（請求從 loopback 進來）、而 `Host` 不是允許的名稱時，請求會拿到什麼。
- 229: `auth_mode=none` 時是 `403`，設了 opt-out 則是 `400`；中繼沒有標記的請求算本機請求，不管帶什麼都是 `400`；從這台機器其他 IP 位址進來的請求則完全不檢查。
- 229: 這張表只講 `Host` 檢查：在路由回應之前，帶了 `Origin` 的請求還要通過 [`Origin` 檢查](#origin-check)（`403`），tool 呼叫還必須是 JSON（`415`）：
- 231: │ 路由 │ 沒帶憑證 │ 帶有效憑證 │
- 233: │ 在自己的 `dependencies` 裡列了 `require_auth`（每個 tool 路由、文件路由，以及旗標開著時的 dashboard 與 introspection 路由） │ 路由回的 `401` │ 正常處理 │
- 234: │ 用其他方式掛 `require_auth`、不需要憑證、是 WebSocket 路由，或根本不存在 │ `400 Host not allowed` │ 交給 app 處理 │
- 236: `require_auth` 被 `app.dependency_overrides` 換掉時，第一列不適用。
- 242: 它們來自連線，不是來自請求的 `Host`，所以你放進 `allowed_hosts` 的名稱不算自己的 origin。
- 245: 從這台機器其他 IP 位址進來的請求不做這項檢查，靠的是 auth：綁 `0.0.0.0` 的伺服器、從 container 或 VM 發佈出來的伺服器（它看到的是 container 的位址，見 [`Host` 檢查](#host-check)的說明）、放在另一台機器的中繼後面的伺服器都是。
- 283: 送到 `/channels/` 底下路徑的請求不經過遠端閘門，也不檢查 `Host` 和 `Origin`（見[本機與遠端請求](#local-and-remote-requests)），而帶參數的路徑（例如 `/{p}/docs`）在 `/channels/` 底下也可能回應。
- 284: **經過中繼。** 開了 auth 時，經過中繼而沒帶憑證的請求會拿到路由回的 `401`；帶了有效憑證就正常處理，不管 `Host` 是什麼（見 [`Host` 檢查](#host-check)）。
- 340: 第一個是一般的本機呼叫，後面四個是 [Authentication](#authentication) 一節說明的拒絕：[`Host` 檢查](#host-check)、[`Origin` 檢查](#origin-check)、[只收 JSON 的規則](#json-only)與[遠端閘門](#local-and-remote-requests)。
- 342: 伺服器會把 base URL 當成請求抵達的位址，所以用 `TestClient` 的預設值 `http://testserver` 時，每個請求都算遠端：`auth_mode` 是 `none` 就會拿到 `403`；設了 opt-out 則是因為 `Host` 而拿到 `400`。
- 455: ⚠️ **`auth_mode=none` 的 config cliff**：當 `auth_mode` 是 `none`（預設）時，根本沒有認證可套，所以 `introspection_requires_auth`（以及 `dashboard_requires_auth`）**會被忽略**，`/introspection` 對每一個本機請求都是可讀的（設了 opt-out 的話，遠端請求也讀得到，但經過中繼的請求仍要通過 [`Host` 檢查](#host-check)；否則遠端請求會拿到 `403`）。
- 455: 它讀不到 `/introspection`（瀏覽器不會把其他網站的回應交給網頁，而 [`Host` 檢查](#host-check)堵住了用 DNS rebinding 繞過這一點的路），也執行不了 tool（[`Origin` 檢查](#origin-check)與[只收 JSON 的規則](#json-only)），但這台機器上的其他程式兩件事都做得到。

**The install hint and install commands.**

- 17: FastAPI、uvicorn、pydantic-settings 都躲在 lazy import gate 後面，所以如果沒裝，`import cantus.serve` 會丟出 `ImportError`，提示你跑 `pip install "cantus-agent[serve]"`（uv 建立的環境則是 `uv pip install "cantus-agent[serve]"`）：
- 20: pip install "cantus-agent[serve]"
- 302: 下游可以寫 `pip install "cantus-agent[security]"` 來表達安裝意圖。

**`curl` with a body to a Tool route.**

- 155: curl http://localhost:8765/tools/my_tool -H "Content-Type: application/json" -d '{"value":"hi"}'
- 161: curl http://localhost:8765/tools/my_tool -H "Authorization: Bearer $CANTUS_SERVE_BEARER_TOKEN" -H "Content-Type: application/json" -d '{"value":"hi"}'
- 178: curl http://localhost:8765/tools/my_tool -H "X-API-Key: $CANTUS_SERVE_API_KEY" -H "Content-Type: application/json" -d '{"value":"hi"}'
- 184: 呼叫 tool 時必須標明 body 是 JSON；只寫 `curl -d` 會送出 form 型別，拿到 `415`（見 [Tool 呼叫只收 JSON](#json-only)）。
- 264: **`curl`。** 只寫 `curl -d '{...}'` 會送出 form 型別。

**`cantus tui` through a tunnel.** The page does not treat it.

### `docs/site/zh-tw/tui.md`

**Documentation routes under auth.** The page does not treat it.

**Whether the server checks `Host`.** The page does not treat it.

**The install hint and install commands.**

- 9: Textual 這個相依藏在一道 lazy import gate 後面，所以如果你少裝了這個 extra，`cantus tui` 會印出這一行，然後以結束代碼 1 退出：`cantus tui: error: the tui extra is not installed. Run: pip install "cantus-agent[tui]" (in a uv environment: uv pip install "cantus-agent[tui]")`。
- 12: pip install "cantus-agent[tui]"

**`curl` with a body to a Tool route.** The page does not treat it.

**`cantus tui` through a tunnel.**

- 13: cantus tui --url http://127.0.0.1:8765
- 16: 如果 server 像[桌面版 quickstart](./quickstart-desktop.md#serve-via-cli) 那樣用 `--auth-mode bearer` 啟動，TUI 要帶上同一組 token，`/introspection` 才不會回 `401`。
- 19: cantus tui --url http://127.0.0.1:8765 --auth-mode bearer
- 26: │ `--url` │ `http://127.0.0.1:8765` │ 目標 `cantus serve` 的 base URL（本機位址、或經由 tunnel 對外曝光的位址都行；前面只要有 tunnel 或 proxy，就請用 `--auth-mode bearer` 或 `api-key` 啟動 server；沒開 auth（也沒設 opt-out）時，Cloudflare Tunnel 後面的 server 會對 TUI 回 `403`） │
- 27: │ `--auth-mode` │ `none` │ 認證模式，三選一：`none` / `bearer` / `api-key`，必須跟 server 的 `auth_mode` 一致 │
- 52: 也因為這樣，就算你連的是一台對外曝光的 server，Inspector 也不會把 secret 或 PII 漏出來。
- 61: │ `/introspection answered HTTP 401: Authentication required` │ server 回了錯誤，後面接的是它自己給的原因。看到 `401`，請檢查 `--auth-mode` 和 token；看到 `400` 或 `403`，原因會寫出是哪一項檢查擋下請求 │
- 74: `--auth-mode` 必須跟 server 端的 `auth_mode` 對得起來。
- 76: │ `--auth-mode` │ Header │ Token 環境變數 │
- 86: cantus tui --url https://<slug>.trycloudflare.com --auth-mode bearer
- 93: 要對外曝光時更是一定要改。

### `docs/site/zh-tw/quickstart-desktop.md`

**Documentation routes under auth.**

- 110: `/docs`、`/openapi.json` 和 `/redoc` 會列出每個 tool 的名稱、說明與參數，開了 bearer auth 之後，讀它們也要帶 token，所以用瀏覽器打不開。
- 124: bearer auth 也管 `/docs`、`/openapi.json` 和 `/redoc`：沒帶 token 的請求會拿到 `401`，從本機或經過 tunnel 都一樣。

**Whether the server checks `Host`.** The page does not treat it.

**The install hint and install commands.**

- 18: uv pip install cantus-agent
- 56: 同一個 factory 也吃 `"anthropic/claude-..."`、`"google/gemini-..."`、`"groq/..."`，前提是你裝好對應的 extras（`uv pip install "cantus-agent[anthropic,google,groq]"`）。
- 77: pip install cantus-agent[serve]
- 144: pip install cantus-agent[tui]
- 180: pip install cantus-agent[mlx]
- 201: pip install cantus-agent[openai]

**`curl` with a body to a Tool route.** The page does not treat it.

**`cantus tui` through a tunnel.**

- 124: **安全提醒：** quick tunnel 本身沒有任何驗證，任何人只要拿到 URL，就能連到你的 FastAPI app，所以伺服器要照上面那樣維持 `--auth-mode bearer`，而且每次 session 之間都把 token 換掉。
- 124: 經過 tunnel 時，`--auth-mode bearer` 會跟 `/tools` 路由一起把它們保護起來；若是 `auth_mode=none`、又沒設 opt-out，伺服器對所有經過 tunnel 的請求都回 `403`，只有 `/channels/*` 例外（見[本機與遠端請求](./protocols/serve.md#local-and-remote-requests)）。
- 128: 裝好 `tui` 這個 extra，再把它指向同一台伺服器（本機或走 tunnel 的都行）。
- 128: 伺服器和 tunnel 已經各佔一個 shell，所以請在同一個資料夾再開第三個 shell，啟用同一個 Python 環境，並設定同一組 token；少了它，`/introspection` 和 `/health` 都會回 `401`：
- 145: cantus tui --url http://127.0.0.1:8765 --auth-mode bearer
- 148: `--auth-mode` 要跟伺服器對上：用 `--auth-mode bearer` 時，它會從環境變數讀 `CANTUS_SERVE_BEARER_TOKEN`；用 `--auth-mode api-key` 時則讀 `CANTUS_SERVE_API_KEY`——兩者都當成機密看待，絕對別記進 log，也別分享出去。
- 148: workflow 的 step trace 只會顯示去敏化後的摘要（tool 名稱、參數的 key 名稱，以及結果／例外的型別名稱，永遠不會是它們的值），所以就算對方是走 tunnel 的伺服器，觀測起來也很安全。

### `docs/site/zh-tw/channels/line.md`

**Documentation routes under auth.**

- 87: `/docs`、`/openapi.json` 和 `/redoc` 會列出每一個 tool，開了 bearer auth 之後，讀它們也要帶 token：沒帶的請求會拿到 `401`，從本機或經過 tunnel 都一樣；用 `curl` 讀它們和關掉它們的方法，見 [`cantus.serve` 核心](../protocols/serve.md#documentation-routes)。

**Whether the server checks `Host`.** The page does not treat it.

**The install hint and install commands.** The page does not treat it.

**`curl` with a body to a Tool route.**

- 149: curl -i -X POST http://127.0.0.1:8765/channels/line -H "X-Line-Signature: $SIG" -H "Content-Type: application/json" -d "$BODY"

**`cantus tui` through a tunnel.** The page does not treat it.

### `docs/site/zh-tw/channels/telegram.md`

**Documentation routes under auth.**

- 79: `/docs`、`/openapi.json` 和 `/redoc` 會列出每一個 tool，開了 bearer auth 之後，讀它們也要帶 token：沒帶的請求會拿到 `401`，從本機或經過 tunnel 都一樣；用 `curl` 讀它們和關掉它們的方法，見 [`cantus.serve` 核心](../protocols/serve.md#documentation-routes)。

**Whether the server checks `Host`.** The page does not treat it.

**The install hint and install commands.** The page does not treat it.

**`curl` with a body to a Tool route.**

- 90: curl -i -X POST "https://api.telegram.org/bot${BOT_TOKEN}/setWebhook" -H "Content-Type: application/json" -d "{\"url\":\"${WEBHOOK_URL}\",\"secret_token\":\"${SECRET_TOKEN}\"}"
- 139: curl -i -X POST http://127.0.0.1:8765/channels/telegram -H "X-Telegram-Bot-Api-Secret-Token: $CANTUS_SERVE_CHANNEL_TELEGRAM_SECRET_TOKEN" -H "Content-Type: application/json" -d '{"update_id":1,"message":{"chat":{"id":123},"text":"hi"}}'

**`cantus tui` through a tunnel.** The page does not treat it.

### `docs/site/zh-tw/channels/discord.md`

**Documentation routes under auth.**

- 90: `/docs`、`/openapi.json` 和 `/redoc` 會列出每一個 tool，開了 bearer auth 之後，讀它們也要帶 token：沒帶的請求會拿到 `401`，從本機或經過 tunnel 都一樣；用 `curl` 讀它們和關掉它們的方法，見 [`cantus.serve` 核心](../protocols/serve.md#documentation-routes)。

**Whether the server checks `Host`.** The page does not treat it.

**The install hint and install commands.** The page does not treat it.

**`curl` with a body to a Tool route.**

- 109: curl -X POST "https://discord.com/api/v10/applications/$APP_ID/commands" -H "Authorization: Bot $BOT" -H "Content-Type: application/json" -d '{"name":"ping","description":"Reply with pong","type":1}'

**`cantus tui` through a tunnel.** The page does not treat it.

## Part 2: each behaviour ticket's fixes

The old quotes are the ones the tickets' tests hold; for T-0036 and T-0041 they come from the tickets' diffs.
Each was checked to be absent from its page now. "(nothing)" marks text a ticket added, and a remark in parentheses
stands for a change that is no single quote.

### T-0036

| Page | Said before | Line now | Says now |
|---|---|---|---|
| `docs/site/protocols/serve.md` | `ImportError("... pip install cantus[serve]")` | 17 | FastAPI, uvicorn, and pydantic-settings sit behind a lazy import gate, so if they are not installed, `import cantus.serve` raises an `ImportError` telling you to run `pip install "cantus-agent[serve]"` (in a uv environment, `uv pip install "cantus-agent[serve]"`): |
| `docs/site/zh-tw/protocols/serve.md` | `ImportError("... pip install cantus[serve]")` | 17 | FastAPI、uvicorn、pydantic-settings 都躲在 lazy import gate 後面，所以如果沒裝，`import cantus.serve` 會丟出 `ImportError`，提示你跑 `pip install "cantus-agent[serve]"`（uv 建立的環境則是 `uv pip install "cantus-agent[serve]"`）： |
| `docs/site/tui.md` | prints a hint to run `pip install cantus-agent[tui]` | 9 | The Textual dependency sits behind a lazy import gate, so if the extra is missing, `cantus tui` prints this line and exits with status 1: `cantus tui: error: the tui extra is not installed. Run: pip install "cantus-agent[tui]" (in a uv environment: uv pip install "cantus-agent[tui]")`. |
| `docs/site/zh-tw/tui.md` | 會直接提示你跑 `pip install cantus-agent[tui]` | 9 | Textual 這個相依藏在一道 lazy import gate 後面，所以如果你少裝了這個 extra，`cantus tui` 會印出這一行，然後以結束代碼 1 退出：`cantus tui: error: the tui extra is not installed. Run: pip install "cantus-agent[tui]" (in a uv environment: uv pip install "cantus-agent[tui]")`。 |
| `docs/quickstart-desktop.md` | pip install cantus[mlx] | 173 | uv pip install "cantus-agent[mlx]" |
| `docs/quickstart-desktop.md` | pip install cantus[openai] | 193 | uv pip install "cantus-agent[openai]" |

### T-0037

| Page | Said before | Line now | Says now |
|---|---|---|---|
| `docs/site/protocols/serve.md` | (its S-3: two sentences said code without auth keeps working, and that `/introspection` is readable by every request) | 455 | ⚠️ **The `auth_mode=none` config cliff**: when `auth_mode` is `none` (the default), there is no authentication to apply, so `introspection_requires_auth` (and `dashboard_requires_auth`) **are ignored** and `/introspection` is readable by every local request (and by remote ones too if you set the opt-out, where a request through a relay must still pass the [`Host` check](#host-check); otherwise remote requests get `403`). |
| `docs/site/zh-tw/protocols/serve.md` | (its S-3: two sentences said code without auth keeps working, and that `/introspection` is readable by every request) | 455 | ⚠️ **`auth_mode=none` 的 config cliff**：當 `auth_mode` 是 `none`（預設）時，根本沒有認證可套，所以 `introspection_requires_auth`（以及 `dashboard_requires_auth`）**會被忽略**，`/introspection` 對每一個本機請求都是可讀的（設了 opt-out 的話，遠端請求也讀得到，但經過中繼的請求仍要通過 [`Host` 檢查](#host-check)；否則遠端請求會拿到 `403`）。 |
| `docs/site/protocols/serve.md` | (its S-3: two sentences said code without auth keeps working, and that `/introspection` is readable by every request) | 132 | What it accepts on loopback is narrower now, with or without auth: a tool call must be [JSON](#json-only), and an unknown [`Host`](#host-check) or a web page on another [`Origin`](#origin-check) is refused. |
| `docs/site/zh-tw/protocols/serve.md` | (its S-3: two sentences said code without auth keeps working, and that `/introspection` is readable by every request) | 132 | 不過它在 loopback 上接受的請求變少了，有沒有開 auth 都一樣：tool 呼叫必須是 [JSON](#json-only)，不認得的 [`Host`](#host-check) 和其他 [`Origin`](#origin-check) 的網頁會被拒絕。 |
| `docs/site/protocols/serve.md` | `cantus serve` does not check this for you | 139 | │ `bearer` │ `Authorization: Bearer <token>` │ `CANTUS_SERVE_BEARER_TOKEN` │ Standard RFC 6750 Bearer. Advised even on loopback. Behind any relay (tunnel, reverse proxy, container or Colab port proxy), always use this mode or `api-key`. A relay that marks what it forwards (Cloudflare Tunnel does) gets `403` without auth, but one that does not (nginx's default `proxy_pass`) looks like a local request, and is served if it rewrites `Host` to loopback │ |
| `docs/site/protocols/serve.md` | A future tunnel helper is expected to act as a second line of defense | 202 | `cantus serve` acts as a second line of defense: it refuses to start on a non-loopback host while `auth_mode=NONE`, and it answers `403` to requests from other machines or through a relay that marks them; see [Local and remote requests](#local-and-remote-requests). |
| `docs/site/zh-tw/protocols/serve.md` | `cantus serve` 不會替你檢查這件事 | 139 | │ `bearer` │ `Authorization: Bearer <token>` │ `CANTUS_SERVE_BEARER_TOKEN` │ 標準的 RFC 6750 Bearer。就算只在 loopback 也建議開啟。前面只要有任何中繼（tunnel、reverse proxy、container 或 Colab port proxy），都務必使用這個模式或 `api-key`。會標記轉送請求的中繼（Cloudflare Tunnel 會）沒開 auth 時會拿到 `403`，但不做標記的中繼（nginx 預設的 `proxy_pass`）看起來就跟本機請求一樣，而且只要它把 `Host` 改寫成 loopback 就會被處理 │ |
| `docs/site/zh-tw/protocols/serve.md` | 未來的 tunnel helper 預期會擔任第二道防線 | 202 | `cantus serve` 本身就是第二道防線：`auth_mode=NONE` 時它拒絕在非 loopback 的 host 上啟動，並且對來自其他電腦、或經過會做標記的中繼的請求回 `403`；詳見[本機與遠端請求](#local-and-remote-requests)。 |
| `docs/site/channels/line.md` | without it, anyone who learns the URL can call every tool through `POST /tools/<name>` | 87 | With `auth_mode=none` and no opt-out, the server does answer requests that arrive through Cloudflare Tunnel with `403` ([local and remote requests](../protocols/serve.md#local-and-remote-requests)), but that is a safety net, not a reason to leave auth off. |
| `docs/site/channels/telegram.md` | without it, anyone who learns the URL can call every tool through `POST /tools/<name>` | 79 | With `auth_mode=none` and no opt-out, the server does answer requests that arrive through Cloudflare Tunnel with `403` ([local and remote requests](../protocols/serve.md#local-and-remote-requests)), but that is a safety net, not a reason to leave auth off. |
| `docs/site/channels/discord.md` | without it, anyone who learns the URL can call every tool through `POST /tools/<name>` | 90 | With `auth_mode=none` and no opt-out, the server does answer requests that arrive through Cloudflare Tunnel with `403` ([local and remote requests](../protocols/serve.md#local-and-remote-requests)), but that is a safety net, not a reason to leave auth off. |
| `docs/site/zh-tw/channels/line.md` | 少了它，任何拿到 URL 的人都能透過 `POST /tools/<name>` 呼叫每一個 tool | 87 | `auth_mode=none`、又沒設 opt-out 時，伺服器確實會對經過 Cloudflare Tunnel 的請求回 `403`（見[本機與遠端請求](../protocols/serve.md#local-and-remote-requests)），但那只是多一層保險，不是可以不開 auth 的理由。 |
| `docs/site/zh-tw/channels/telegram.md` | 少了它，任何拿到 URL 的人都能透過 `POST /tools/<name>` 呼叫每一個 tool | 79 | `auth_mode=none`、又沒設 opt-out 時，伺服器確實會對經過 Cloudflare Tunnel 的請求回 `403`（見[本機與遠端請求](../protocols/serve.md#local-and-remote-requests)），但那只是多一層保險，不是可以不開 auth 的理由。 |
| `docs/site/zh-tw/channels/discord.md` | 少了它，任何拿到 URL 的人都能透過 `POST /tools/<name>` 呼叫每一個 tool | 90 | `auth_mode=none`、又沒設 opt-out 時，伺服器確實會對經過 Cloudflare Tunnel 的請求回 `403`（見[本機與遠端請求](../protocols/serve.md#local-and-remote-requests)），但那只是多一層保險，不是可以不開 auth 的理由。 |
| `docs/site/quickstart-desktop.md` | are just as reachable over the tunnel | 124 | Over the tunnel, `--auth-mode bearer` protects them alongside the `/tools` routes; with `auth_mode=none` and no opt-out, the server answers every request through the tunnel with `403` except those under `/channels/*` ([local and remote requests](./protocols/serve.md#local-and-remote-requests)). |
| `docs/quickstart-desktop.md` | are equally reachable over the tunnel | 118 | Over the tunnel, `--auth-mode bearer` protects them alongside the `/tools` routes; with `auth_mode=none` and no opt-out, the server answers every request through the tunnel with `403` except those under `/channels/*` (see "Local and remote requests" in [`cantus.serve` core](./site/protocols/serve.md)). |
| `docs/site/zh-tw/quickstart-desktop.md` | 從 tunnel 一樣打得到 | 124 | 經過 tunnel 時，`--auth-mode bearer` 會跟 `/tools` 路由一起把它們保護起來；若是 `auth_mode=none`、又沒設 opt-out，伺服器對所有經過 tunnel 的請求都回 `403`，只有 `/channels/*` 例外（見[本機與遠端請求](./protocols/serve.md#local-and-remote-requests)）。 |
| `docs/site/tui.md` | (either a local address or one exposed through a tunnel) │ | 26 | │ `--url` │ `http://127.0.0.1:8765` │ Base URL of the target `cantus serve` (either a local address or one exposed through a tunnel; whenever a tunnel or proxy is in front, run the server with `--auth-mode bearer` or `api-key`; without auth (and without the opt-out), a server behind Cloudflare Tunnel answers the TUI with `403`) │ |
| `docs/site/zh-tw/tui.md` | （本機位址、或經由 tunnel 對外曝光的位址都行） │ | 26 | │ `--url` │ `http://127.0.0.1:8765` │ 目標 `cantus serve` 的 base URL（本機位址、或經由 tunnel 對外曝光的位址都行；前面只要有 tunnel 或 proxy，就請用 `--auth-mode bearer` 或 `api-key` 啟動 server；沒開 auth（也沒設 opt-out）時，Cloudflare Tunnel 後面的 server 會對 TUI 回 `403`） │ |

### T-0038

| Page | Said before | Line now | Says now |
|---|---|---|---|
| `docs/site/protocols/serve.md` | answer remote requests without a credential | 206 | A per-route flag still applies: with `dashboard_requires_auth=false`, `/tools`, `/health` and `/events` need no credential; a request that reaches them through a relay must then name an allowed host (see [the `Host` check](#host-check)). |
| `docs/site/protocols/serve.md` | a remote request is stopped only by each route's own auth dependency | 213 | With auth on, a remote request to a route is stopped by that route's own auth dependency; a request through a relay that reaches a route without one must also name an allowed host. |
| `docs/site/zh-tw/protocols/serve.md` | 不帶憑證也會回應遠端請求 | 206 | 個別路由的旗標照樣有效：`dashboard_requires_auth=false` 時，`/tools`、`/health`、`/events` 不需要憑證；經過中繼打到這些路由的請求，`Host` 則必須是允許的名稱（見 [`Host` 檢查](#host-check)）。 |
| `docs/site/zh-tw/protocols/serve.md` | 擋住遠端請求的只有各路由自己的 auth dependency | 213 | **你自己加的路由。** 有開 auth 時，遠端請求由各路由自己的 auth dependency 擋下；經過中繼、打到沒有這個 dependency 的路由的請求，`Host` 還必須是允許的名稱。 |
| `docs/site/quickstart-desktop.md` | answer over the tunnel without a token | 124 | Bearer auth covers `/docs`, `/openapi.json` and `/redoc` as well: a request without the token gets `401`, locally or through the tunnel. |
| `docs/quickstart-desktop.md` | answer over the tunnel without a token | 118 | Bearer auth covers `/docs`, `/openapi.json` and `/redoc` as well: a request without the token gets `401`, locally or through the tunnel. |
| `docs/site/zh-tw/quickstart-desktop.md` | 不帶 token 也能從 tunnel 打得到 | 124 | bearer auth 也管 `/docs`、`/openapi.json` 和 `/redoc`：沒帶 token 的請求會拿到 `401`，從本機或經過 tunnel 都一樣。 |
| `docs/site/channels/line.md` | `/docs`, `/openapi.json` and `/redoc` stay public and list every tool | 87 | With bearer auth on, `/docs`, `/openapi.json` and `/redoc`, which list every tool, need the token too: a request without it gets `401`, locally or through the tunnel; [`cantus.serve` core](../protocols/serve.md#documentation-routes) shows how to read them with `curl` and how to switch them off. |
| `docs/site/channels/telegram.md` | `/docs`, `/openapi.json` and `/redoc` stay public and list every tool | 79 | With bearer auth on, `/docs`, `/openapi.json` and `/redoc`, which list every tool, need the token too: a request without it gets `401`, locally or through the tunnel; [`cantus.serve` core](../protocols/serve.md#documentation-routes) shows how to read them with `curl` and how to switch them off. |
| `docs/site/channels/discord.md` | `/docs`, `/openapi.json` and `/redoc` stay public and list every tool | 90 | With bearer auth on, `/docs`, `/openapi.json` and `/redoc`, which list every tool, need the token too: a request without it gets `401`, locally or through the tunnel; [`cantus.serve` core](../protocols/serve.md#documentation-routes) shows how to read them with `curl` and how to switch them off. |
| `docs/site/zh-tw/channels/line.md` | `/docs`、`/openapi.json` 和 `/redoc` 仍然公開，而且會列出每一個 tool | 87 | `/docs`、`/openapi.json` 和 `/redoc` 會列出每一個 tool，開了 bearer auth 之後，讀它們也要帶 token：沒帶的請求會拿到 `401`，從本機或經過 tunnel 都一樣；用 `curl` 讀它們和關掉它們的方法，見 [`cantus.serve` 核心](../protocols/serve.md#documentation-routes)。 |
| `docs/site/zh-tw/channels/telegram.md` | `/docs`、`/openapi.json` 和 `/redoc` 仍然公開，而且會列出每一個 tool | 79 | `/docs`、`/openapi.json` 和 `/redoc` 會列出每一個 tool，開了 bearer auth 之後，讀它們也要帶 token：沒帶的請求會拿到 `401`，從本機或經過 tunnel 都一樣；用 `curl` 讀它們和關掉它們的方法，見 [`cantus.serve` 核心](../protocols/serve.md#documentation-routes)。 |
| `docs/site/zh-tw/channels/discord.md` | `/docs`、`/openapi.json` 和 `/redoc` 仍然公開，而且會列出每一個 tool | 90 | `/docs`、`/openapi.json` 和 `/redoc` 會列出每一個 tool，開了 bearer auth 之後，讀它們也要帶 token：沒帶的請求會拿到 `401`，從本機或經過 tunnel 都一樣；用 `curl` 讀它們和關掉它們的方法，見 [`cantus.serve` 核心](../protocols/serve.md#documentation-routes)。 |

### T-0039

| Page | Said before | Line now | Says now |
|---|---|---|---|
| `docs/site/protocols/serve.md` | (the `curl` examples sent no `Content-Type: application/json`) | 156, 163, 180 | curl http://localhost:8765/tools/my_tool -H "Content-Type: application/json" -d '{"value":"hi"}' |
| `docs/site/zh-tw/protocols/serve.md` | (the `curl` examples sent no `Content-Type: application/json`) | 156, 163, 180 | curl http://localhost:8765/tools/my_tool -H "Content-Type: application/json" -d '{"value":"hi"}' |
| `docs/site/tui.md` | (nothing) | 93 | Run the server with `bearer` or `api-key` even on loopback: a web page on another site cannot read `/introspection` or run a tool, but any other program on the machine can do both without a credential. |
| `docs/site/zh-tw/tui.md` | (nothing) | 93 | 就算只在 loopback，也請讓 server 用 `bearer` 或 `api-key` 啟動：其他網站的網頁讀不到 `/introspection`、也執行不了 tool，但這台機器上的其他程式不用憑證兩件事都做得到。 |
| `docs/site/quickstart-desktop.md` | keeps other machines out, but not web pages: a page open in your own browser can send requests to a server on loopback | 110 | A web page open in your own browser can still send requests to a server on loopback; the server refuses a tool call that a page on another site or another port sends (`403 Origin not allowed`), and any tool call that is not `application/json` (`415`), and bearer auth stands behind those checks as well as in front of every other program on the machine. |
| `docs/quickstart-desktop.md` | keeps other machines out, but not web pages: a page open in your own browser can send requests to a server on loopback | 104 | A web page open in your own browser can still send requests to a server on loopback; the server refuses a tool call that a page on another site or another port sends (`403 Origin not allowed`), and any tool call that is not `application/json` (`415`), and bearer auth stands behind those checks as well as in front of every other program on the machine. |
| `docs/site/zh-tw/quickstart-desktop.md` | 擋得住其他電腦，擋不住網頁 | 110 | 你自己瀏覽器裡開著的網頁仍然能對 loopback 上的伺服器送出請求；其他網站或別的 port 上的網頁送來的 tool 呼叫，伺服器會拒絕（`403 Origin not allowed`）；不是 `application/json` 的 tool 呼叫一律拒絕（`415`），bearer auth 則是這些檢查後面的另一道防線，也擋在這台機器上其他程式的前面。 |
| `docs/site/protocols/serve.md` | it does not stop a page from sending | 455 | It cannot read `/introspection` (a browser does not let a page read another site's answers, and the [`Host` check](#host-check) closes the way around that through DNS rebinding) and it cannot run a tool (the [`Origin` check](#origin-check) and the [JSON-only rule](#json-only)), but any other program on the machine can do both. |
| `docs/site/protocols/serve.md` | a page can still send a cross-site request to a loopback server | 202 | The [`Origin` check](#origin-check) and the [JSON-only rule](#json-only) refuse the ones that would run a tool, but they are a second line: turn on bearer auth even when the server binds loopback only. |
| `docs/site/zh-tw/protocols/serve.md` | 它擋不住網頁送出請求 | 455 | 它讀不到 `/introspection`（瀏覽器不會把其他網站的回應交給網頁，而 [`Host` 檢查](#host-check)堵住了用 DNS rebinding 繞過這一點的路），也執行不了 tool（[`Origin` 檢查](#origin-check)與[只收 JSON 的規則](#json-only)），但這台機器上的其他程式兩件事都做得到。 |
| `docs/site/zh-tw/protocols/serve.md` | 網頁仍然可以對 loopback 上的伺服器送出跨站請求 | 202 | [`Origin` 檢查](#origin-check)和[只收 JSON 的規則](#json-only)會拒絕其中會執行 tool 的請求，但它們只是第二道防線：就算 server 只綁 loopback，也請把 bearer auth 打開。 |

### T-0040

| Page | Said before | Line now | Says now |
|---|---|---|---|
| `docs/site/protocols/serve.md` | (nothing) | 277 | curl -H "Authorization: Bearer $CANTUS_SERVE_BEARER_TOKEN" http://127.0.0.1:8765/openapi.json |
| `docs/site/zh-tw/protocols/serve.md` | (nothing) | 277 | curl -H "Authorization: Bearer $CANTUS_SERVE_BEARER_TOKEN" http://127.0.0.1:8765/openapi.json |
| `docs/site/protocols/serve.md` | Documentation routes stay public | 270 | ### Documentation routes need the credential {#documentation-routes} |
| `docs/site/protocols/serve.md` | are not behind the auth dependency | 272 | With `auth_mode` `bearer` or `api-key`, FastAPI's documentation routes `/docs`, `/openapi.json` and `/redoc`, and the Swagger UI's OAuth2 redirect page `/docs/oauth2-redirect`, need the same credential as the tool routes. |
| `docs/site/protocols/serve.md` | the documentation routes, every route under the opt-out | 224 | So through Cloudflare Tunnel, a route that needs no credential (one opened by `dashboard_requires_auth=false` or `introspection_requires_auth=false`, every route under the opt-out, a path that matches nothing or a method that matches none, such as a browser's `OPTIONS` preflight, a WebSocket route) answers `400` unless the request carries a credential or the tunnel's host name is in `allowed_hosts` (under the opt-out there is no credential to send, so only `allowed_hosts` applies). |
| `docs/site/zh-tw/protocols/serve.md` | 文件路由仍然公開 | 270 | ### 文件路由需要憑證 {#documentation-routes} |
| `docs/site/zh-tw/protocols/serve.md` | 沒有套用 auth dependency | 272 | `auth_mode` 是 `bearer` 或 `api-key` 時，FastAPI 的文件路由 `/docs`、`/openapi.json` 和 `/redoc`，加上 Swagger UI 的 OAuth2 redirect 頁面 `/docs/oauth2-redirect`，都需要跟 tool 路由一樣的憑證。 |
| `docs/site/zh-tw/protocols/serve.md` | 文件路由、設了 opt-out | 224 | 所以經過 Cloudflare Tunnel 時，不需要憑證的路由（用 `dashboard_requires_auth=false` 或 `introspection_requires_auth=false` 開放的路由、設了 opt-out 時的所有路由、對不到任何路由的路徑、對不到的方法（例如瀏覽器的 `OPTIONS` preflight）、WebSocket 路由）會回 `400`，除非請求帶了憑證，或 tunnel 的主機名稱在 `allowed_hosts` 裡（設了 opt-out 時沒有憑證可帶，只剩 `allowed_hosts` 這條路）。 |
| `docs/quickstart-desktop.md` | "Documentation routes stay public" section | 104 | The "Documentation routes need the credential" section of [`cantus.serve` core](./site/protocols/serve.md) shows how to read the schema with `curl` and how to switch the routes off. |
| `docs/site/zh-tw/quickstart-desktop.md` | 這三個路由仍然公開 | 110 | `/docs`、`/openapi.json` 和 `/redoc` 會列出每個 tool 的名稱、說明與參數，開了 bearer auth 之後，讀它們也要帶 token，所以用瀏覽器打不開。 |
| `docs/site/zh-tw/quickstart-desktop.md` | 仍然不受 bearer auth 管：本機請求不帶 token 就讀得到 | 124 | bearer auth 也管 `/docs`、`/openapi.json` 和 `/redoc`：沒帶 token 的請求會拿到 `401`，從本機或經過 tunnel 都一樣。 |
| `docs/site/quickstart-desktop.md` | they stay public and list every tool's name | 110 | With bearer auth on, `/docs`, `/openapi.json` and `/redoc`, which list every tool's name, description and arguments, need the token too, so a browser cannot open them. |
| `docs/site/quickstart-desktop.md` | are not behind bearer auth: a local request reads them without a token | 124 | Bearer auth covers `/docs`, `/openapi.json` and `/redoc` as well: a request without the token gets `401`, locally or through the tunnel. |
| `docs/quickstart-desktop.md` | they stay public and list every tool's name | 104 | With bearer auth on, `/docs`, `/openapi.json` and `/redoc`, which list every tool's name, description and arguments, need the token too, so a browser cannot open them. |
| `docs/quickstart-desktop.md` | are not behind bearer auth: a local request reads them without a token | 118 | Bearer auth covers `/docs`, `/openapi.json` and `/redoc` as well: a request without the token gets `401`, locally or through the tunnel. |
| `docs/site/channels/line.md` | are not behind bearer auth and list every tool | 87 | With bearer auth on, `/docs`, `/openapi.json` and `/redoc`, which list every tool, need the token too: a request without it gets `401`, locally or through the tunnel; [`cantus.serve` core](../protocols/serve.md#documentation-routes) shows how to read them with `curl` and how to switch them off. |
| `docs/site/channels/telegram.md` | are not behind bearer auth and list every tool | 79 | With bearer auth on, `/docs`, `/openapi.json` and `/redoc`, which list every tool, need the token too: a request without it gets `401`, locally or through the tunnel; [`cantus.serve` core](../protocols/serve.md#documentation-routes) shows how to read them with `curl` and how to switch them off. |
| `docs/site/channels/discord.md` | are not behind bearer auth and list every tool | 90 | With bearer auth on, `/docs`, `/openapi.json` and `/redoc`, which list every tool, need the token too: a request without it gets `401`, locally or through the tunnel; [`cantus.serve` core](../protocols/serve.md#documentation-routes) shows how to read them with `curl` and how to switch them off. |
| `docs/site/zh-tw/channels/line.md` | 也不受 bearer auth 管，而且會列出每一個 tool | 87 | `/docs`、`/openapi.json` 和 `/redoc` 會列出每一個 tool，開了 bearer auth 之後，讀它們也要帶 token：沒帶的請求會拿到 `401`，從本機或經過 tunnel 都一樣；用 `curl` 讀它們和關掉它們的方法，見 [`cantus.serve` 核心](../protocols/serve.md#documentation-routes)。 |
| `docs/site/zh-tw/channels/telegram.md` | 也不受 bearer auth 管，而且會列出每一個 tool | 79 | `/docs`、`/openapi.json` 和 `/redoc` 會列出每一個 tool，開了 bearer auth 之後，讀它們也要帶 token：沒帶的請求會拿到 `401`，從本機或經過 tunnel 都一樣；用 `curl` 讀它們和關掉它們的方法，見 [`cantus.serve` 核心](../protocols/serve.md#documentation-routes)。 |
| `docs/site/zh-tw/channels/discord.md` | 也不受 bearer auth 管，而且會列出每一個 tool | 90 | `/docs`、`/openapi.json` 和 `/redoc` 會列出每一個 tool，開了 bearer auth 之後，讀它們也要帶 token：沒帶的請求會拿到 `401`，從本機或經過 tunnel 都一樣；用 `curl` 讀它們和關掉它們的方法，見 [`cantus.serve` 核心](../protocols/serve.md#documentation-routes)。 |

### T-0041

| Page | Said before | Line now | Says now |
|---|---|---|---|
| `docs/site/tui.md` | Health (whether the server is reachable, plus `cantus_version`) | 36 | │ `1` │ **Dashboard** │ The main overview. On the left, a Sessions list (the most recently dispatched runs). On the right, Queue (the queue depth per channel) and Health (whether the server answers, its `cantus_version`, and [what went wrong](#when-the-server-refuses-or-sends-odd-data) if it does not) stacked top to bottom │ |
| `docs/site/tui.md` | (nothing) | 54 | ## When the server refuses, or sends odd data |
| `docs/site/tui.md` | (nothing) | 67 | The TUI shows everything a server sends as plain text: |
| `docs/site/zh-tw/tui.md` | Health（server 是否連得上，外加 `cantus_version`） | 36 | │ `1` │ **Dashboard** │ 主總覽。左側是 Sessions 清單（最近被 dispatch 的那幾個 run），右側由上到下堆疊著 Queue（各 channel 的 queue 深度）與 Health（server 有沒有回應、它的 `cantus_version`，以及出錯時[是哪裡出了問題](#when-the-server-refuses-or-sends-odd-data)） │ |
| `docs/site/zh-tw/tui.md` | (nothing) | 54 | ## server 拒絕請求，或送來奇怪的資料時 {#when-the-server-refuses-or-sends-odd-data} |
| `docs/site/zh-tw/tui.md` | (nothing) | 67 | server 送來的所有內容，TUI 一律當成純文字顯示： |
