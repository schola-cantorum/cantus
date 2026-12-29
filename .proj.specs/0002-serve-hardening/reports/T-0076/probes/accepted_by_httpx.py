# proxy addresses that httpx takes and requests/urllib3 or websockets refuse with the password in the text
import httpx
import random
import os
import requests
from websockets.proxy import parse_proxy
from requests.adapters import HTTPAdapter

rng = random.Random(1)
seen = {}
al = "[]#?/:@%\\ é^{}|\"'<>~&"
ctx = httpx.create_ssl_context()
for i in range(6000):
    a = "".join(rng.choice(al) for _ in range(rng.choice([0, 1, 2])))
    pw = "SEC" + a + "RET"
    form = rng.choice(
        [
            "http://u:%s@127.0.0.1:9",
            "u:%s@127.0.0.1:9",
            "http://u:%s",
            "http://u:12%s@h:9",
            "socks5://u:%s@127.0.0.1:9",
            "https://u:%s@127.0.0.1:9",
        ]
    )
    p = form % pw
    os.environ["HTTPS_PROXY"] = p
    try:
        httpx.AsyncClient(verify=ctx)
    except Exception:
        continue
    for name, f in (
        (
            "requests",
            lambda: HTTPAdapter().get_connection_with_tls_context(
                requests.Request("GET", "https://127.0.0.1/x").prepare(),
                True,
                proxies={"https": p},
            ),
        ),
        ("websockets", lambda: parse_proxy(p)),
    ):
        try:
            f()
        except Exception as e:
            t = str(e)
            leak = "SEC" in t or "RET" in t
            seen.setdefault((name, type(e).__name__, leak), []).append((p, t[:110]))
for k, v in seen.items():
    print(k, len(v), v[0])
