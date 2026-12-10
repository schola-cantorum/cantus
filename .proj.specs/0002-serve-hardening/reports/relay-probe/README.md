# T-0037 relay probe

What relays deliver to a uvicorn server on loopback (three measured, one prepared but not run: see
`results.md`), recorded before the forwarding-header list
is fixed (T-0037, findings C2-1-a, C2-2, R2-F1, V2-F8). The server is `echo_scope.py`: a plain ASGI
app run with uvicorn's defaults (as `cantus serve` runs it), which answers and logs each request's
`scope["server"]`, `scope["client"]`, `root_path`, method, path and raw headers. It imports nothing
from cantus and runs no Tool.

| Relay | Run by | How |
|---|---|---|
| cloudflared quick tunnel | main session, this machine | `cloudflared tunnel --url http://127.0.0.1:<port>` in front of `echo_scope.py`; one `POST /tools/add` and one `GET /health` through the tunnel |
| nginx, default `proxy_pass` | main session, `nginx:alpine` in OrbStack with host networking | `proxy_pass http://127.0.0.1:<port>;` and nothing else in the `location` |
| Colab port proxy | the user, in their Colab | `colab_probe.ipynb` (the code of `colab_cell.py` plus a redacting cell); open the printed proxy URL and copy only the redacting cell's output |
| Codespaces port forward | the user, in their codespace | steps below |

## Codespaces steps (the user)

1. Open any repository in a new codespace (a blank template is enough).
2. In the codespace terminal, create `echo_scope.py` with this folder's file contents, then run
   `pip install uvicorn` and `python echo_scope.py --host 127.0.0.1 --port 8765 --label codespaces`.
3. In the Ports panel, open the forwarded address of port 8765 in the browser (keep it private).
4. Stop the server, run `cat relay-probe.jsonl`, and paste the output back.
5. Delete the codespace.

## Results

Recorded in `results.md` in this folder, one section per relay, with the raw JSON lines.
