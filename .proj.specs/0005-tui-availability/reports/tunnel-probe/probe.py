"""Tunnel probe for epic 0005 (M6, M9, M10).

usage: probe.py <cantus executable>. Starts `cantus serve` (auth bearer, loopback) with 5 and with
200 Tools, puts a temporary cloudflared quick tunnel in front of each, and records for `/introspection`
the Content-Encoding, the size and the total time, directly and through the tunnel. The token is
random and neither it nor the tunnel's host name is printed.
"""

import concurrent.futures as cf
import json
import os
import pathlib
import re
import secrets
import socket
import statistics
import subprocess
import sys
import tempfile
import time

import httpx

REGISTRY = '''
import os
from cantus import Registry, tool
registry = Registry()
def make(i):
    def lookup(city: str, day: int = 1, unit: str = "C") -> str:
        """Look up the weather forecast for a city on a given day and return a short sentence."""
        return city
    lookup.__name__ = f"lookup_{i}"
    return lookup
for i in range(int(os.environ["TOOLS"])):
    registry.register("tool", tool(make(i)))
'''


def ask(url, token, encoding, n):
    rows = []
    for _ in range(n):
        t = time.perf_counter()
        with httpx.stream(
            "GET",
            url + "/introspection",
            headers={"Authorization": f"Bearer {token}", "Accept-Encoding": encoding},
            timeout=20,
        ) as r:
            raw = b"".join(r.iter_raw())
        rows.append((time.perf_counter() - t, r.status_code, r.headers.get("content-encoding"), len(raw)))
    return rows


def one(tools):
    out, token = [], secrets.token_hex(16)
    with tempfile.TemporaryDirectory() as d:
        (pathlib.Path(d) / "probe_registry.py").write_text(REGISTRY)
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            port = s.getsockname()[1]
        env = os.environ | {"PYTHONPATH": d, "TOOLS": str(tools), "CANTUS_SERVE_BEARER_TOKEN": token}
        log = open(f"{d}/tunnel.log", "w+")
        slog = open(f"{d}/serve.log", "w+")
        serve = subprocess.Popen(
            [sys.argv[1], "serve", "--registry-import", "probe_registry:registry", "--port", str(port), "--auth-mode", "bearer"],
            cwd=d, env=env, stdout=slog, stderr=slog,
        )
        tunnel = subprocess.Popen(
            ["cloudflared", "tunnel", "--config", "/dev/null", "--url", f"http://127.0.0.1:{port}"],
            cwd=d, stdout=log, stderr=log,
        )
        try:
            local, end = f"http://127.0.0.1:{port}", time.time() + 40
            while time.time() < end and socket.socket().connect_ex(("127.0.0.1", port)):
                time.sleep(0.3)
            if serve.poll() is not None:
                return [f"{tools} tools: serve ended\n{open(slog.name).read()[-1500:]}"]
            for _ in range(100):  # full history of the honest server: 100 runs
                httpx.post(f"{local}/tools/lookup_0", json={"city": "Taipei"}, headers={"Authorization": f"Bearer {token}"})
            host = None
            while time.time() < end and not host:
                host = re.search(r"https://[a-z0-9-]+\.trycloudflare\.com", open(log.name).read())
                time.sleep(0.3)
            if not host:
                return [f"{tools} tools: no tunnel\n{open(log.name).read()[-800:]}"]
            time.sleep(6)  # the name has to reach DNS before the first lookup
            while time.time() < end:
                try:
                    if httpx.get(host[0] + "/introspection", timeout=5).status_code == 401:
                        break
                except httpx.HTTPError:
                    pass
                time.sleep(2)
            for name, url in (("direct", local), ("tunnel", host[0])):
                for enc in ("identity", "gzip"):
                    try:
                        r = ask(url, token, enc, 8)
                    except httpx.HTTPError as e:
                        out.append(f"{tools:4} tools  {name}  asked {enc:8} failed: {type(e).__name__}")
                        continue
                    t = [x[0] for x in r]
                    out.append(
                        f"{tools:4} tools  {name}  asked {enc:8} status {sorted({x[1] for x in r})} "
                        f"content-encoding {sorted({str(x[2]) for x in r})} {r[0][3]:7} bytes  "
                        f"time median {statistics.median(t):.2f}s max {max(t):.2f}s"
                    )
        finally:
            for p in (tunnel, serve):
                p.terminate()
                p.wait(15)
    return out


with cf.ThreadPoolExecutor(2) as ex:
    for lines in ex.map(one, (5, 200)):
        print("\n".join(lines), flush=True)
