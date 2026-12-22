# Tunnel probe (M6, M9, M10)

Run on 2026-12-22 with `probe.py`: `cantus serve` at `3ee8efd` (auth `bearer`, 100 recorded runs)
behind a temporary cloudflared 2026.6.0 quick tunnel, macOS, httpx 0.29.0, eight requests per row.
Sizes are the bytes received for `/introspection`; time runs from sending to the last byte.

| Tools | Path | Asked for | Content-Encoding | Bytes | Median | Max |
|---|---|---|---|---|---|---|
| 5 | direct | identity | none | 20,190 | 0.01 s | 0.01 s |
| 5 | direct | gzip | none | 20,190 | 0.01 s | 0.01 s |
| 5 | tunnel | identity | none | 20,190 | 0.07 s | 0.09 s |
| 5 | tunnel | gzip | **gzip** | 3,309 | 0.08 s | 0.10 s |
| 200 | direct | identity | none | 191,280 | 0.03 s | 0.06 s |
| 200 | direct | gzip | none | 191,280 | 0.03 s | 0.04 s |
| 200 | tunnel | identity | none | 191,280 | 0.25 s | 0.53 s |
| 200 | tunnel | gzip | **gzip** | 8,925 | 0.17 s | 0.36 s |

- **M6:** the tunnel honours `identity`. The gzip rows are the control: the same tunnel does compress
  when it is asked to, so an unchanged client (httpx asks for gzip) gets compressed answers today.
- **M9:** about 15 kB for 100 runs plus 0.9 kB per Tool (three arguments, one-line description, sent
  twice as `tools` and `skills`). 1 MiB is reached at about 1,100 such Tools.
- **M10:** the slowest answer took 0.53 s, a tenth of the 5 s limit. D2 stands.

Not covered: ngrok and other proxies, a slow or congested network (this was one fast connection), and
Tools with much larger argument schemas.
