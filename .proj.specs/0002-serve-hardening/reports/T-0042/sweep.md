# T-0042: the final sweep of TR-66's pages (D48)

Pages as of `6859708`, the last commit that changes them; the line numbers are that commit's. Part 1 quotes, for
each page of TR-66 in both locales, every sentence, table row or command on each of TR-66's five subjects. Part 2
lists what each behaviour ticket removed and the line that carries its replacement. Both were extracted from the
files by a script (search terms per subject, then exact quotes), so a sentence that treats a subject without any of
the terms would be missing; whether each quoted sentence is true is judged by reading (row 19, stage 6).

| Subject | Search terms | TR-66's false statement |
|---|---|---|
| Documentation routes under auth | the three paths or "documentation routes" / 「文件路由」, with a word about credentials | "stay public" |
| Whether the server checks `Host` | "`Host`" or "Host not allowed", with a verb of requirement or answer | the server "does not check" `Host` |
| The install hint and install commands | `pip install` | the hint with `cantus[...]` |
| `curl` with a body to a Tool route | `curl` commands with `-d`, sentences on `curl -d` | no `Content-Type: application/json` |
| `cantus tui` through a tunnel | `cantus tui --url`, and sentences on `--auth-mode` and a tunnel | the command without `--auth-mode` |

Outcome: none of the five false statements is on a page. Two notes that are not TR-66 statements:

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
- 272: With `auth_mode=none` the documentation routes answer without a credential, as every other route does then.
- 274: A browser does not send the credential, so with auth on it cannot open `/docs` or `/redoc`: it shows the `401` body.
- 282: The redirect page stays at `/docs/oauth2-redirect` whatever `docs_url` is; it exists while `docs_url` and `openapi_url` are both set.
- 285: **A FastAPI version cantus does not know.** With auth on, `serve()` raises `RuntimeError` if the documentation routes it finds on the new application are not the ones the settings call for.

**Whether the server checks `Host`.**

- 8: [authentication](#authentication), and the checks every request meets before it reaches a route: [local or remote](#local-and-remote-requests), [`Host`](#host-check), [`Origin`](#origin-check) and [JSON only](#json-only);
- 85: │ `allowed_hosts` │ `list[str]` │ `[]` │ Extra names a request may give in `Host`: host names or IP literals, without a port and without `*`. See [the `Host` check](#host-check) │
- 138: │ `none` (default) │ (none) │ — │ Backward compatibility. Not advised even on loopback: nothing but the [`Host`](#host-check) and [`Origin`](#origin-check) checks and the [JSON-only rule](#json-only) stands between a web page open in your browser and your tools, and they cover browser pages only, not other programs on the machine │
- 139: │ `bearer` │ `Authorization: Bearer <token>` │ `CANTUS_SERVE_BEARER_TOKEN` │ Standard RFC 6750 Bearer. Advised even on loopback. Behind any relay (tunnel, reverse proxy, container or Colab port proxy), always use this mode or `api-key`. A relay that marks what it forwards (Cloudflare Tunnel does) gets `403` without auth, but one that does not (nginx's default `proxy_pass`) looks like a local request, and is served if it rewrites `Host` to loopback │
- 206: A per-route flag still applies: with `dashboard_requires_auth=false`, `/tools`, `/health` and `/events` need no credential; a request that reaches them through a relay must then name an allowed host (see [the `Host` check](#host-check)).
- 208: Whether requests through other relays are refused, Colab and Codespaces port proxies among them, has not been verified against a cantus server: do not count on the refusal there. nginx's default `proxy_pass` adds none of these headers, and neither do `ssh -R`, `socat` or `kubectl port-forward`, so their requests look local and meet the [`Host` check](#host-check) instead: turn auth on rather than relying on either.
- 208: When the reported address is neither a loopback address nor the IP address of a remote connection (for example a socket path, a name, `0.0.0.0` or a malformed value), the request is remote but still meets the `Host` check, under the same rule as a request through a relay: on an app built with auth on it is exempt only if it carries a credential or its route demands one.
- 211: The server then starts on any host and lets remote requests through without auth; a request through a relay that marks itself must still name an allowed host (see [the `Host` check](#host-check)) and, if it carries an `Origin`, come from an allowed origin (see [the `Origin` check](#origin-check)).
- 213: Written that way on an HTTP route, a missing credential gets `401` through a relay too (`require_auth` cannot serve a WebSocket route); attached any other way (as a parameter, or, on current FastAPI versions, on `include_router`), the route still checks the credential, but a request through a relay without one may get `400 Host not allowed` first.
- 216: A refused WebSocket handshake gets the same answer as an HTTP request (`403`, or `400` from the `Host` check); an ASGI server without the WebSocket denial-response extension closes it with code 1008 instead.
- 216: The checks run in a fixed order and only the first that fails answers and writes a record: the remote gate (`403`), the [`Host` check](#host-check) (`400`), the [`Origin` check](#origin-check) (`403`), the [JSON-only rule](#json-only) (`415`), and after them the route's own authentication (`401`).
- 218: ### The `Host` check {#host-check}
- 220: Anything else, a missing `Host` header or more than one, gets `400 {"detail":"Host not allowed"}` and no tool runs.
- 224: **Requests through a relay.** A request that is remote only because of a relay's header (it arrived on loopback) skips the `Host` check when it carries a valid credential, or when its route lists `require_auth` in its own `dependencies`; in the second case a missing credential gets the route's `401`.
- 224: Otherwise it meets the check, and a foreign `Host` gets `400`.
- 225: A relay that rewrites `Host` to loopback (nginx's default `proxy_pass`) passes the check, and one that keeps the public name without marking its requests gets `400`: for both, turn auth on first, and add the public name to `allowed_hosts` only after that, if the second case needs it.
- 226: A client that chooses its own `Host` (anyone who reaches the server through a reverse proxy or TCP tunnel that passes `Host` along) can send `Host: localhost` and pass, so a relay still needs auth on.
- 229: What a request gets when the app was built with auth on, a relay on this machine marked it (it arrived on loopback), and its `Host` is not an allowed name.
- 229: The table is about the `Host` check alone: before the route answers, a request that carries an `Origin` must also pass [the `Origin` check](#origin-check) (`403`), and a tool call must be JSON (`415`):
- 234: │ has `require_auth` attached another way, needs no credential, is a WebSocket route, or does not exist │ `400 Host not allowed` │ passed on to the app │
- 245: A request that arrived on another IP address of the machine skips the check and relies on auth: a server bound to `0.0.0.0`, one published from a container or a VM (it sees the container's address, as the [`Host` check](#host-check) explains), one behind a relay on another machine.
- 283: Requests to paths under `/channels/` skip the remote gate and the `Host` and `Origin` checks ([local and remote requests](#local-and-remote-requests)), and a path with a parameter, such as `/{p}/docs`, can also answer under `/channels/`.
- 284: **Through a relay.** With auth on, a request through a relay without a credential gets the route's `401`; with a valid one it is served whatever its `Host` ([the `Host` check](#host-check)).
- 340: The other four are the refusals described under [Authentication](#authentication): the [`Host` check](#host-check), the [`Origin` check](#origin-check), the [JSON-only rule](#json-only) and the [remote gate](#local-and-remote-requests).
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
- 264: **`curl`.** `curl -d '{...}'` alone sends a form type.

**`cantus tui` through a tunnel.** The page does not treat it.

### `docs/site/tui.md`

**Documentation routes under auth.** The page does not treat it.

**Whether the server checks `Host`.** The page does not treat it.

**The install hint and install commands.**

- 9: Run: pip install "cantus-agent[tui]" (in a uv environment: uv pip install "cantus-agent[tui]")`.
- 12: pip install "cantus-agent[tui]"

**`curl` with a body to a Tool route.** The page does not treat it.

**`cantus tui` through a tunnel.**

- 13: cantus tui --url http://127.0.0.1:8765
- 19: cantus tui --url http://127.0.0.1:8765 --auth-mode bearer
- 26: │ `--url` │ `http://127.0.0.1:8765` │ Base URL of the target `cantus serve` (either a local address or one exposed through a tunnel; whenever a tunnel or proxy is in front, run the server with `--auth-mode bearer` or `api-key`; without auth (and without the opt-out), a server behind Cloudflare Tunnel answers the TUI with `403`) │
- 86: cantus tui --url https://<slug>.trycloudflare.com --auth-mode bearer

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

- 124: **Security note.** The quick tunnel itself is unauthenticated: anyone who learns the URL can reach your FastAPI app, so keep the server on `--auth-mode bearer` as started above, and rotate the token between sessions.
- 124: Over the tunnel, `--auth-mode bearer` protects them alongside the `/tools` routes; with `auth_mode=none`, the server answers every request through the tunnel with `403` except those under `/channels/*` ([local and remote requests](./protocols/serve.md#local-and-remote-requests)).
- 145: cantus tui --url http://127.0.0.1:8765 --auth-mode bearer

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

- 118: **Security note.** The quick tunnel itself is unauthenticated: anyone who learns the URL can reach your FastAPI app, so keep the server on `--auth-mode bearer` as started above, and rotate the token between sessions.
- 118: Over the tunnel, `--auth-mode bearer` protects them alongside the `/tools` routes; with `auth_mode=none`, the server answers every request through the tunnel with `403` except those under `/channels/*` (see "Local and remote requests" in [`cantus.serve` core](./site/protocols/serve.md)).
- 139: cantus tui --url http://127.0.0.1:8765 --auth-mode bearer

### `docs/site/zh-tw/protocols/serve.md`

**Documentation routes under auth.**

- 62: `auth_mode` 是 `bearer` 或 `api-key` 時，這三個路由需要憑證，而瀏覽器不會送憑證：見[文件路由](#documentation-routes)。
- 233: │ 在自己的 `dependencies` 裡列了 `require_auth`（每個 tool 路由、文件路由，以及旗標開著時的 dashboard 與 introspection 路由） │ 路由回的 `401` │ 正常處理 │
- 252: │ `http://127.0.0.1:8765/docs` 或 `http://localhost:8765/docs` 的 Swagger UI │ `auth_mode=none` 時可以用 │ 開了 auth 時，這個頁面本身就需要憑證，而瀏覽器不會送憑證：見[文件路由](#documentation-routes) │
- 270: ### 文件路由需要憑證 {#documentation-routes}
- 272: `auth_mode` 是 `bearer` 或 `api-key` 時，FastAPI 的文件路由 `/docs`、`/openapi.json` 和 `/redoc`，加上 Swagger UI 的 OAuth2 redirect 頁面 `/docs/oauth2-redirect`，都需要跟 tool 路由一樣的憑證。
- 272: `auth_mode=none` 時，文件路由跟其他路由一樣，不帶憑證就會回應。
- 274: 瀏覽器不會帶憑證，所以開了 auth 之後，用瀏覽器打不開 `/docs` 和 `/redoc`，只會看到 `401` 的內容。
- 282: redirect 頁面不管 `docs_url` 設成什麼，都留在 `/docs/oauth2-redirect`；`docs_url` 和 `openapi_url` 都有設的時候它才存在。
- 283: `auth_mode=none` 時，其他路由會拒絕的遠端請求，以及使用 DNS rebinding 的網頁，就能讀到放在那裡的文件路由。
- 285: **cantus 不認得的 FastAPI 版本。** 開了 auth 時，如果 `serve()` 在新建的 app 上找到的文件路由跟設定要求的不一樣，就會丟出 `RuntimeError`。

**Whether the server checks `Host`.**

- 8: [Authentication](#authentication)，以及每個請求在抵達路由之前要通過的檢查：[本機或遠端](#local-and-remote-requests)、[`Host`](#host-check)、[`Origin`](#origin-check)、[只收 JSON](#json-only)；
- 85: │ `allowed_hosts` │ `list[str]` │ `[]` │ 請求的 `Host` 還可以使用的名稱：主機名稱或 IP 位址，不帶 port，也不能用 `*`。見 [`Host` 檢查](#host-check) │
- 138: │ `none`（預設） │ （無） │ — │ 向後相容。就算只在 loopback 也不建議：你瀏覽器裡開著的網頁和你的 tool 之間，只隔著 [`Host`](#host-check) 與 [`Origin`](#origin-check) 檢查和[只收 JSON 的規則](#json-only)，而這些只管瀏覽器裡的網頁，管不到這台機器上的其他程式 │
- 139: │ `bearer` │ `Authorization: Bearer <token>` │ `CANTUS_SERVE_BEARER_TOKEN` │ 標準的 RFC 6750 Bearer。就算只在 loopback 也建議開啟。前面只要有任何中繼（tunnel、reverse proxy、container 或 Colab port proxy），都務必使用這個模式或 `api-key`。會標記轉送請求的中繼（Cloudflare Tunnel 會）沒開 auth 時會拿到 `403`，但不做標記的中繼（nginx 預設的 `proxy_pass`）看起來就跟本機請求一樣，而且只要它把 `Host` 改寫成 loopback 就會被處理 │
- 206: 個別路由的旗標照樣有效：`dashboard_requires_auth=false` 時，`/tools`、`/health`、`/events` 不需要憑證；經過中繼打到這些路由的請求，`Host` 則必須是允許的名稱（見 [`Host` 檢查](#host-check)）。
- 208: nginx 預設的 `proxy_pass` 一個都不加，`ssh -R`、`socat`、`kubectl port-forward` 也一樣，它們轉來的請求看起來就是本機請求，改由 [`Host` 檢查](#host-check)把關：請開 auth，不要指望這兩道檢查替你擋。
- 208: 回報的位址既不是 loopback、也不是遠端連線的 IP（例如 socket 路徑、名稱、`0.0.0.0` 或格式異常的值）時，請求算遠端，但照樣檢查 `Host`，規則和經過中繼的請求相同：只有在 app 建立時有開 auth，而且請求帶了憑證或它要去的路由要求憑證時才豁免。
- 211: 這時伺服器可以綁任何 host，遠端請求也不需要 auth 就能通過；經過會標記請求的中繼進來的請求，`Host` 仍然必須是允許的名稱（見 [`Host` 檢查](#host-check)），帶了 `Origin` 的話還必須是允許的 origin（見 [`Origin` 檢查](#origin-check)）。
- 213: **你自己加的路由。** 有開 auth 時，遠端請求由各路由自己的 auth dependency 擋下；經過中繼、打到沒有這個 dependency 的路由的請求，`Host` 還必須是允許的名稱。
- 213: 在 HTTP 路由上這樣寫的話，經過中繼而沒帶憑證的請求也會拿到 `401`（`require_auth` 不能用在 WebSocket 路由上）；用其他方式掛（寫成參數，或在目前的 FastAPI 版本上掛在 `include_router`）的路由一樣會檢查憑證，但經過中繼又沒帶憑證的請求可能會先拿到 `400 Host not allowed`。
- 216: 被拒絕的 WebSocket 握手拿到的回應跟 HTTP 請求一樣（`403`，或 `Host` 檢查的 `400`）；ASGI server 如果不支援 WebSocket denial response 擴充，則改用 1008 關閉連線。
- 216: 各項檢查的順序固定，只有第一個沒過的檢查會回應並寫紀錄：遠端閘門（`403`）、[`Host` 檢查](#host-check)（`400`）、[`Origin` 檢查](#origin-check)（`403`）、[只收 JSON 的規則](#json-only)（`415`），之後才是路由自己的認證（`401`）。
- 218: ### `Host` 檢查 {#host-check}
- 220: **本機**請求的 `Host` 必須是 `localhost`、loopback IP 位址（`127.0.0.1`、`[::1]`）或 `allowed_hosts` 裡的名稱；不比 port，也不分大小寫。
- 220: 其他名稱、沒有 `Host` 標頭，或 `Host` 標頭超過一個，都會拿到 `400 {"detail":"Host not allowed"}`，任何 tool 都不會執行。
- 220: 擋下 DNS rebinding 的就是這項檢查：把自己的網域名稱指向 `127.0.0.1` 的網頁，送出的 `Host` 會是那個網域名稱。
- 224: **經過中繼的請求。** 只因為中繼加的標頭才算遠端的請求（它是從 loopback 進來的），帶了有效憑證時不檢查 `Host`；它要去的路由在自己的 `dependencies` 裡列了 `require_auth` 時也不檢查，這時沒帶憑證會拿到該路由的 `401`。
- 224: 其他情況照樣檢查，`Host` 是外部名稱就回 `400`。
- 225: **它擋不到的情況。** 從這台機器的其他 IP 位址（不是 loopback）進來的請求不檢查 `Host`，所以綁 `0.0.0.0` 的伺服器上，不需要憑證的路由仍然可能被指向這台機器 LAN 位址的 rebinding 網頁讀到：在這種伺服器上請開 auth，個別路由的旗標也維持預設值。
- 225: 把 `Host` 改寫成 loopback 的中繼（nginx 預設的 `proxy_pass`）會通過檢查，保留公開名稱又不標記請求的中繼會拿到 `400`：兩種都請先開 auth，第二種有需要時，開了 auth 之後才把公開名稱加進 `allowed_hosts`。
- 225: 從 container 或 VM 發佈出來的伺服器（例如 `docker run -p 127.0.0.1:8765:8765`）看到的是 container 的位址，不是 loopback，所以它的請求同樣不檢查 `Host`。
- 226: 能自己決定 `Host` 的 client（經過會原樣轉送 `Host` 的 reverse proxy 或 TCP tunnel 連進來的任何人）可以送 `Host: localhost` 通過檢查，所以中繼後面仍然要開 auth。
- 229: app 建立時有開 auth、這台機器上的中繼標記了請求（請求從 loopback 進來）、而 `Host` 不是允許的名稱時，請求會拿到什麼。
- 229: 這張表只講 `Host` 檢查：在路由回應之前，帶了 `Origin` 的請求還要通過 [`Origin` 檢查](#origin-check)（`403`），tool 呼叫還必須是 JSON（`415`）：
- 245: 從這台機器其他 IP 位址進來的請求不做這項檢查，靠的是 auth：綁 `0.0.0.0` 的伺服器、從 container 或 VM 發佈出來的伺服器（它看到的是 container 的位址，見 [`Host` 檢查](#host-check)的說明）、放在另一台機器的中繼後面的伺服器都是。
- 283: 送到 `/channels/` 底下路徑的請求不經過遠端閘門，也不檢查 `Host` 和 `Origin`（見[本機與遠端請求](#local-and-remote-requests)），而帶參數的路徑（例如 `/{p}/docs`）在 `/channels/` 底下也可能回應。
- 284: **經過中繼。** 開了 auth 時，經過中繼而沒帶憑證的請求會拿到路由回的 `401`；帶了有效憑證就正常處理，不管 `Host` 是什麼（見 [`Host` 檢查](#host-check)）。
- 340: 第一個是一般的本機呼叫，後面四個是 [Authentication](#authentication) 一節說明的拒絕：[`Host` 檢查](#host-check)、[`Origin` 檢查](#origin-check)、[只收 JSON 的規則](#json-only)與[遠端請求的關卡](#local-and-remote-requests)。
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

- 9: Run: pip install "cantus-agent[tui]" (in a uv environment: uv pip install "cantus-agent[tui]")`。
- 12: pip install "cantus-agent[tui]"

**`curl` with a body to a Tool route.** The page does not treat it.

**`cantus tui` through a tunnel.**

- 13: cantus tui --url http://127.0.0.1:8765
- 19: cantus tui --url http://127.0.0.1:8765 --auth-mode bearer
- 26: │ `--url` │ `http://127.0.0.1:8765` │ 目標 `cantus serve` 的 base URL（本機位址、或經由 tunnel 對外曝光的位址都行；前面只要有 tunnel 或 proxy，就請用 `--auth-mode bearer` 或 `api-key` 啟動 server；沒開 auth（也沒設 opt-out）時，Cloudflare Tunnel 後面的 server 會對 TUI 回 `403`） │
- 86: cantus tui --url https://<slug>.trycloudflare.com --auth-mode bearer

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
- 124: 經過 tunnel 時，`--auth-mode bearer` 會跟 `/tools` 路由一起把它們保護起來；若是 `auth_mode=none`，伺服器對所有經過 tunnel 的請求都回 `403`，只有 `/channels/*` 例外（見[本機與遠端請求](./protocols/serve.md#local-and-remote-requests)）。
- 145: cantus tui --url http://127.0.0.1:8765 --auth-mode bearer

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
Each was checked to be absent from its page now. "(nothing)" marks text a ticket added.

### T-0036

| Page | Said before | Line now | Says now |
|---|---|---|---|
| `docs/site/protocols/serve.md` | `ImportError("... pip install cantus[serve]")` | 17 | raises an `ImportError` telling you to run `pip install "cantus-agent[serve]"` |
| `docs/site/zh-tw/protocols/serve.md` | `ImportError("... pip install cantus[serve]")` | 17 | 會丟出 `ImportError`，提示你跑 `pip install "cantus-agent[serve]"` |
| `docs/site/tui.md` | prints a hint to run `pip install cantus-agent[tui]` | 9 | `cantus tui: error: the tui extra is not installed. Run: pip install |
| `docs/site/zh-tw/tui.md` | 會直接提示你跑 `pip install cantus-agent[tui]` | 9 | `cantus tui: error: the tui extra is not installed. Run: pip install |
| `docs/quickstart-desktop.md` | pip install cantus[mlx] | 173 | uv pip install "cantus-agent[mlx]" |
| `docs/quickstart-desktop.md` | pip install cantus[openai] | 193 | uv pip install "cantus-agent[openai]" |

### T-0037

| Page | Said before | Line now | Says now |
|---|---|---|---|
| `docs/site/protocols/serve.md` | `cantus serve` does not check this for you | 139 | A relay that marks what it forwards (Cloudflare Tunnel does) gets `403` without auth |
| `docs/site/protocols/serve.md` | A future tunnel helper is expected to act as a second line of defense | 202 | `cantus serve` acts as a second line of defense: it refuses to start on a non-loopback host |
| `docs/site/zh-tw/protocols/serve.md` | `cantus serve` 不會替你檢查這件事 | 139 | 會標記轉送請求的中繼（Cloudflare Tunnel 會）沒開 auth 時會拿到 `403` |
| `docs/site/zh-tw/protocols/serve.md` | 未來的 tunnel helper 預期會擔任第二道防線 | 202 | `cantus serve` 本身就是第二道防線：`auth_mode=NONE` 時它拒絕在非 loopback 的 host 上啟動 |
| `docs/site/channels/line.md` | without it, anyone who learns the URL can call every tool through `POST /tools/<name>` | 87 | With `auth_mode=none` and no opt-out, the server does answer requests that arrive through Cloudflare Tunnel with `403` |
| `docs/site/channels/telegram.md` | without it, anyone who learns the URL can call every tool through `POST /tools/<name>` | 79 | With `auth_mode=none` and no opt-out, the server does answer requests that arrive through Cloudflare Tunnel with `403` |
| `docs/site/channels/discord.md` | without it, anyone who learns the URL can call every tool through `POST /tools/<name>` | 90 | With `auth_mode=none` and no opt-out, the server does answer requests that arrive through Cloudflare Tunnel with `403` |
| `docs/site/zh-tw/channels/line.md` | 少了它，任何拿到 URL 的人都能透過 `POST /tools/<name>` 呼叫每一個 tool | 87 | `auth_mode=none`、又沒設 opt-out 時，伺服器確實會對經過 Cloudflare Tunnel 的請求回 `403` |
| `docs/site/zh-tw/channels/telegram.md` | 少了它，任何拿到 URL 的人都能透過 `POST /tools/<name>` 呼叫每一個 tool | 79 | `auth_mode=none`、又沒設 opt-out 時，伺服器確實會對經過 Cloudflare Tunnel 的請求回 `403` |
| `docs/site/zh-tw/channels/discord.md` | 少了它，任何拿到 URL 的人都能透過 `POST /tools/<name>` 呼叫每一個 tool | 90 | `auth_mode=none`、又沒設 opt-out 時，伺服器確實會對經過 Cloudflare Tunnel 的請求回 `403` |
| `docs/site/quickstart-desktop.md` | are just as reachable over the tunnel | 124 | with `auth_mode=none`, the server answers every request through the tunnel with `403` |
| `docs/quickstart-desktop.md` | are equally reachable over the tunnel | 118 | with `auth_mode=none`, the server answers every request through the tunnel with `403` |
| `docs/site/zh-tw/quickstart-desktop.md` | 從 tunnel 一樣打得到 | 124 | 若是 `auth_mode=none`，伺服器對所有經過 tunnel 的請求都回 `403` |
| `docs/site/tui.md` | (either a local address or one exposed through a tunnel) │ | 26 | whenever a tunnel or proxy is in front, run the server with `--auth-mode bearer` or `api-key` |
| `docs/site/zh-tw/tui.md` | （本機位址、或經由 tunnel 對外曝光的位址都行） │ | 26 | 前面只要有 tunnel 或 proxy，就請用 `--auth-mode bearer` 或 `api-key` 啟動 server |

### T-0038

| Page | Said before | Line now | Says now |
|---|---|---|---|
| `docs/site/protocols/serve.md` | answer remote requests without a credential | 206 | a request that reaches them through a relay must then name an allowed host |
| `docs/site/protocols/serve.md` | a remote request is stopped only by each route's own auth dependency | 213 | a request through a relay that reaches a route without one must also name an allowed host |
| `docs/site/zh-tw/protocols/serve.md` | 不帶憑證也會回應遠端請求 | 206 | 經過中繼打到這些路由的請求，`Host` 則必須是允許的名稱 |
| `docs/site/zh-tw/protocols/serve.md` | 擋住遠端請求的只有各路由自己的 auth dependency | 213 | 經過中繼、打到沒有這個 dependency 的路由的請求，`Host` 還必須是允許的名稱 |
| `docs/site/quickstart-desktop.md` | answer over the tunnel without a token | 124 | a request without the token gets `401`, locally or through the tunnel |
| `docs/quickstart-desktop.md` | answer over the tunnel without a token | 118 | a request without the token gets `401`, locally or through the tunnel |
| `docs/site/zh-tw/quickstart-desktop.md` | 不帶 token 也能從 tunnel 打得到 | 124 | 沒帶 token 的請求會拿到 `401`，從本機或經過 tunnel 都一樣 |
| `docs/site/channels/line.md` | `/docs`, `/openapi.json` and `/redoc` stay public and list every tool | 87 | need the token too: a request without it gets `401` |
| `docs/site/channels/telegram.md` | `/docs`, `/openapi.json` and `/redoc` stay public and list every tool | 79 | need the token too: a request without it gets `401` |
| `docs/site/channels/discord.md` | `/docs`, `/openapi.json` and `/redoc` stay public and list every tool | 90 | need the token too: a request without it gets `401` |
| `docs/site/zh-tw/channels/line.md` | `/docs`、`/openapi.json` 和 `/redoc` 仍然公開，而且會列出每一個 tool | 87 | 讀它們也要帶 token：沒帶的請求會拿到 `401` |
| `docs/site/zh-tw/channels/telegram.md` | `/docs`、`/openapi.json` 和 `/redoc` 仍然公開，而且會列出每一個 tool | 79 | 讀它們也要帶 token：沒帶的請求會拿到 `401` |
| `docs/site/zh-tw/channels/discord.md` | `/docs`、`/openapi.json` 和 `/redoc` 仍然公開，而且會列出每一個 tool | 90 | 讀它們也要帶 token：沒帶的請求會拿到 `401` |

### T-0039

| Page | Said before | Line now | Says now |
|---|---|---|---|
| `docs/site/quickstart-desktop.md` | keeps other machines out, but not web pages: a page open in your own browser can send requests to a server on loopback | 110 | the server refuses a tool call that a page on another site or another port sends (`403 Origin not allowed`) |
| `docs/quickstart-desktop.md` | keeps other machines out, but not web pages: a page open in your own browser can send requests to a server on loopback | 104 | the server refuses a tool call that a page on another site or another port sends (`403 Origin not allowed`) |
| `docs/site/zh-tw/quickstart-desktop.md` | 擋得住其他電腦，擋不住網頁 | 110 | 其他網站或別的 port 上的網頁送來的 tool 呼叫，伺服器會拒絕（`403 Origin not allowed`） |
| `docs/site/protocols/serve.md` | it does not stop a page from sending | 455 | it cannot run a tool (the [`Origin` check](#origin-check) and the [JSON-only rule](#json-only)) |
| `docs/site/protocols/serve.md` | a page can still send a cross-site request to a loopback server | 202 | The [`Origin` check](#origin-check) and the [JSON-only rule](#json-only) refuse the ones that would run a tool |
| `docs/site/zh-tw/protocols/serve.md` | 它擋不住網頁送出請求 | 455 | 也執行不了 tool（[`Origin` 檢查](#origin-check)與[只收 JSON 的規則](#json-only)） |
| `docs/site/zh-tw/protocols/serve.md` | 網頁仍然可以對 loopback 上的伺服器送出跨站請求 | 202 | 會拒絕其中會執行 tool 的請求 |

### T-0040

| Page | Said before | Line now | Says now |
|---|---|---|---|
| `docs/site/protocols/serve.md` | Documentation routes stay public | 270 | ### Documentation routes need the credential {#documentation-routes} |
| `docs/site/protocols/serve.md` | are not behind the auth dependency | 272 | need the same credential as the tool routes |
| `docs/site/protocols/serve.md` | the documentation routes, every route under the opt-out | 224 | a route that needs no credential (one opened by `dashboard_requires_auth=false` |
| `docs/site/zh-tw/protocols/serve.md` | 文件路由仍然公開 | 270 | ### 文件路由需要憑證 {#documentation-routes} |
| `docs/site/zh-tw/protocols/serve.md` | 沒有套用 auth dependency | 272 | 都需要跟 tool 路由一樣的憑證 |
| `docs/site/zh-tw/protocols/serve.md` | 文件路由、設了 opt-out | 224 | 不需要憑證的路由（用 `dashboard_requires_auth=false` |
| `docs/quickstart-desktop.md` | "Documentation routes stay public" section | 104 | The "Documentation routes need the credential" section |
| `docs/site/zh-tw/quickstart-desktop.md` | 這三個路由仍然公開 | 110 | 開了 bearer auth 之後，讀它們也要帶 token |
| `docs/site/zh-tw/quickstart-desktop.md` | 仍然不受 bearer auth 管：本機請求不帶 token 就讀得到 | 124 | bearer auth 也管 `/docs`、`/openapi.json` 和 `/redoc` |
| `docs/site/quickstart-desktop.md` | they stay public and list every tool's name | 110 | need the token too, so a browser cannot open them |
| `docs/site/quickstart-desktop.md` | are not behind bearer auth: a local request reads them without a token | 124 | Bearer auth covers `/docs`, `/openapi.json` and `/redoc` as well |
| `docs/quickstart-desktop.md` | they stay public and list every tool's name | 104 | need the token too, so a browser cannot open them |
| `docs/quickstart-desktop.md` | are not behind bearer auth: a local request reads them without a token | 118 | Bearer auth covers `/docs`, `/openapi.json` and `/redoc` as well |
| `docs/site/channels/line.md` | are not behind bearer auth and list every tool | 87 | need the token too: a request without it gets `401` |
| `docs/site/channels/telegram.md` | are not behind bearer auth and list every tool | 79 | need the token too: a request without it gets `401` |
| `docs/site/channels/discord.md` | are not behind bearer auth and list every tool | 90 | need the token too: a request without it gets `401` |
| `docs/site/zh-tw/channels/line.md` | 也不受 bearer auth 管，而且會列出每一個 tool | 87 | 讀它們也要帶 token：沒帶的請求會拿到 `401` |
| `docs/site/zh-tw/channels/telegram.md` | 也不受 bearer auth 管，而且會列出每一個 tool | 79 | 讀它們也要帶 token：沒帶的請求會拿到 `401` |
| `docs/site/zh-tw/channels/discord.md` | 也不受 bearer auth 管，而且會列出每一個 tool | 90 | 讀它們也要帶 token：沒帶的請求會拿到 `401` |

### T-0041

| Page | Said before | Line now | Says now |
|---|---|---|---|
| `docs/site/tui.md` | Health (whether the server is reachable, plus `cantus_version`) | 36 | Health (whether the server answers, its `cantus_version`, and [what went wrong] |
| `docs/site/tui.md` | (nothing) | 54 | ## When the server refuses, or sends odd data |
| `docs/site/tui.md` | (nothing) | 67 | The TUI shows everything a server sends as plain text: |
| `docs/site/zh-tw/tui.md` | (nothing) | 54 | ## server 拒絕請求，或送來奇怪的資料時 |
| `docs/site/zh-tw/tui.md` | (nothing) | 67 | server 送來的所有內容，TUI 一律當成純文字顯示： |
