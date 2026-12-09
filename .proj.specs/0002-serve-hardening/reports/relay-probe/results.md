# T-0037 relay probe results

Public client addresses are replaced with `<public-ip>` and the tunnel's warp tag with `<redacted>`.

## cloudflared quick tunnel (2026-12-09, cloudflared 2026.6.0, this machine)

Run with `cf.sh` logic: free-port check, stray listing, echo server on `127.0.0.1:8765` (uvicorn defaults), a direct control request, then `cloudflared tunnel --no-autoupdate --url http://127.0.0.1:8765`; one `POST /tools/add` and one `GET /health` through the tunnel; both processes stopped by pid; no strays after.

Service notes: the quick-tunnel API failed intermittently (`failed to parse quick Tunnel ID: invalid UUID length: 0`; `context deadline exceeded`) and succeeded on retry. This shell cannot reach UDP DNS at `1.1.1.1`, so the new hostname was resolved over DNS-over-HTTPS and passed to `curl --resolve`; an earlier `000` was this resolution failure, not the tunnel.

| Request | `scope["server"]` | `scope["client"]` (after uvicorn's proxy-headers middleware) | Headers present (names) |
|---|---|---|---|
| POST /tools/add (direct control) | `['127.0.0.1', 8765]` | `['127.0.0.1', 59893]` | `host`, `user-agent`, `accept`, `content-type`, `content-length` |
| POST /tools/add (through tunnel) | `['127.0.0.1', 8765]` | `['<public-ip>', 0]` | `host`, `user-agent`, `content-length`, `accept`, `accept-encoding`, `cdn-loop`, `cf-connecting-ip`, `cf-ew-via`, `cf-ipcountry`, `cf-ray`, `cf-visitor`, `cf-warp-tag-id`, `cf-worker`, `connection`, `content-type`, `x-forwarded-for`, `x-forwarded-proto` |
| GET /health (through tunnel) | `['127.0.0.1', 8765]` | `['<public-ip>', 0]` | `host`, `user-agent`, `accept`, `accept-encoding`, `cdn-loop`, `cf-connecting-ip`, `cf-ew-via`, `cf-ipcountry`, `cf-ray`, `cf-visitor`, `cf-warp-tag-id`, `cf-worker`, `connection`, `x-forwarded-for`, `x-forwarded-proto` |

Raw records: `cloudflared.jsonl`.

## nginx, default `proxy_pass` (2026-12-09, nginx 1.31.10 in `nginx:alpine`, OrbStack host networking)

`nginx.conf` in this folder: `listen 18080;` and `location / { proxy_pass http://127.0.0.1:8765; }`, nothing else. The echo server ran on `127.0.0.1:8765` with uvicorn 0.55.0 defaults (h11). Requests went to `127.0.0.1:18080`; nginx's access log lists all three, so each reached the echo server through nginx. The last request carried a client-sent `X-Forwarded-For: 10.9.9.9`.

| Request | `scope["server"]` | `scope["client"]` (after uvicorn's proxy-headers middleware) | Headers delivered |
|---|---|---|---|
| GET /ready | `['127.0.0.1', 8765]` | `['127.0.0.1', 60159]` | `host: 127.0.0.1:8765`, `user-agent: curl/8.7.1`, `accept: */*` |
| POST /tools/add | `['127.0.0.1', 8765]` | `['127.0.0.1', 60161]` | `host: 127.0.0.1:8765`, `content-length: 13`, `user-agent: curl/8.7.1`, `accept: */*`, `content-type: application/json` |
| GET /health | `['127.0.0.1', 8765]` | `['10.9.9.9', 0]` | `host: 127.0.0.1:8765`, `user-agent: curl/8.7.1`, `accept: */*`, `x-forwarded-for: 10.9.9.9` |

Observed: nginx's default `proxy_pass` adds no forwarding header and sends `Host` as the upstream address (`127.0.0.1:8765`), so under the spec's definitions the request is local by address and by `Host`. A forwarding header the client itself sends passes through unchanged. No `Connection` header appears in the scope delivered by uvicorn's h11 implementation, although nginx's documented default is `Connection: close`; nothing in the classification depends on it.

Raw records: `nginx.jsonl`.

## Colab port proxy (2026-12-09, run by the user)

`colab_probe.ipynb` (the same code as `colab_cell.py`) on a Colab T4 runtime: the echo server on
`127.0.0.1:8765` with uvicorn's defaults, reached through `google.colab.kernel.proxyPort(8765)` from
the user's Chrome: one navigation `GET /` (with the browser's `GET /favicon.ico`) and one `POST
/tools/add` sent with `fetch` from the proxied page. The user printed the records through a redacting
cell (header values blanked except the ones classification needs; cookies, tokens and IP addresses
replaced), so only that redacted output was copied here. The full records stayed in the runtime,
which carried the Colab proxy token in its `cookie` header; the user was advised to delete the
runtime.

| Request | `scope["server"]` | `scope["client"]` | Classification-relevant headers | Other header names present |
|---|---|---|---|---|
| GET / | `['127.0.0.1', 8765]` | loopback | `via: 1.1 google`; `host: <colab-runtime-host>.internal:8007`; `sec-fetch-site: cross-site` | `x-cloud-trace-context`, `upgrade-insecure-requests`, `sec-fetch-user`, `sec-fetch-mode`, `sec-fetch-dest`, `sec-ch-ua*`, `priority`, `dnt`, `cookie`, `accept*`, `user-agent`, `connection` |
| GET /favicon.ico | `['127.0.0.1', 8765]` | loopback | `via: 1.1 google`; same `host`; `sec-fetch-site: same-origin` | as above plus `referer` |
| POST /tools/add | `['127.0.0.1', 8765]` | loopback | `via: 1.1 google`; same `host`; `origin: https://8765-<colab-runtime-host>.prod.r.colab.dev`; `content-type: application/json` | as above plus `pragma`, `cache-control`, `content-length` |

Observed: the Colab port proxy sends none of the spec's four forwarding headers (`Forwarded`,
`X-Forwarded-For`, `X-Real-IP`, `CF-Connecting-IP`). Its only proxy marker is `Via: 1.1 google`.
The connection address is loopback and `Host` is an internal runtime name, so under the spec's list
the request is local, and with T-0038's `Host` check it would be refused with 400 `Host not allowed`.
The same `Via` header appears on navigations and on `fetch`.

## Codespaces port forward: not run

On 2026-12-09 the user chose to skip it. The steps in `README.md` stay ready. Under the 2026-12-05
adjudication, a documentation claim that a Codespaces port forward counts as remote is verified at
stage 8 or removed; until then no page may state it as measured.
