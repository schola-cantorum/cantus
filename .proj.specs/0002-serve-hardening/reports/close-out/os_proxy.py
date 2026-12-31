"""K2 without any proxy variable: httpx takes the operating system's proxy settings.

The macOS lookup is replaced by a function that names a fake proxy; the computer's settings are not touched.
"""

import asyncio
import os
import pathlib
import socket
import threading
import urllib.request

import cantus
from cantus.tui.client import IntrospectionClient

for name in list(os.environ):
    if "proxy" in name.lower():
        del os.environ[name]
os.environ["CANTUS_SERVE_BEARER_TOKEN"] = "tok-REAL-1"
ANSWER = (
    b"HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nContent-Length: 2\r\nConnection: close\r\n\r\n{}"
)
SEEN = []


def listen(name):
    listener = socket.create_server(("127.0.0.1", 0))

    def loop():
        while True:
            connection, _ = listener.accept()
            SEEN.append((name, b"tok-REAL-1" in connection.recv(65536)))
            connection.sendall(ANSWER)
            connection.close()

    threading.Thread(target=loop, daemon=True).start()
    return listener.getsockname()[1]


async def poll(url):
    client = IntrospectionClient(url, auth_mode="bearer")
    await client.snapshot()
    await client.aclose()


print("request guard present:", (pathlib.Path(cantus.__file__).parent / "serve/_guard.py").exists())
proxy, server = listen("proxy"), listen("server")
real = urllib.request.getproxies_macosx_sysconf


def fake():
    return {"http": f"http://127.0.0.1:{proxy}"}


for label, lookup, no_proxy in (
    ("no variable, no system proxy (control)", dict, None),
    ("no variable, a system proxy", fake, None),
    ("NO_PROXY=localhost, a system proxy", fake, "localhost"),
    ("NO_PROXY=127.0.0.1, a system proxy", fake, "127.0.0.1"),
):
    urllib.request.getproxies_macosx_sysconf = lookup
    os.environ.pop("NO_PROXY", None)
    if no_proxy:
        os.environ["NO_PROXY"] = no_proxy
    SEEN.clear()
    asyncio.run(poll(f"http://127.0.0.1:{server}"))
    print(f"{label}: (receiver, saw the credential) {SEEN}")
urllib.request.getproxies_macosx_sysconf = real
