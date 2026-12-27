"""J13: what the key exchange costs the client alone, and what a client that does not offer finite-field DHE would change.

usage: <env>/bin/python -I exchange.py <label>

Part 1 has both sides in one thread over memory, so neither sockets nor the other side's work are in the time. Part 2 sends one
request of the real client through an `https://` proxy, whose TLS httpcore sets up with a context of its own.
"""

import asyncio
import os
import pathlib
import ssl
import subprocess
import sys
import tempfile
import time

import httpx

FOLDER = pathlib.Path(__file__).parent
sys.path.insert(0, str(FOLDER))
import lag  # noqa: E402
from cantus.tui.client import IntrospectionClient  # noqa: E402


def without_dhe(context):
    context.set_ciphers(":".join(one["name"] for one in context.get_ciphers() if one.get("kea") != "kx-dhe"))


def alone(work, dear, trusted=True, strip=False):
    server = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    server.load_cert_chain(work / "cert.pem", work / "key.pem")
    server.maximum_version = ssl.TLSVersion.TLSv1_2
    if dear:
        server.set_ciphers("DHE-RSA-AES128-GCM-SHA256")
        server.load_dh_params(work / "dh.pem")
    os.environ.pop("SSL_CERT_FILE", None)
    if trusted:
        os.environ["SSL_CERT_FILE"] = str(work / "cert.pem")
    context = httpx.create_ssl_context()
    if strip:
        without_dhe(context)
    one, two = ssl.MemoryBIO(), ssl.MemoryBIO()
    sides = (context.wrap_bio(one, two, server_hostname="127.0.0.1"), server.wrap_bio(two, one, server_side=True))
    spent, end = [0.0, 0.0], "done"
    for step in range(16):
        begun = time.thread_time()
        try:
            sides[step % 2].do_handshake()
        except ssl.SSLWantReadError:
            pass
        except ssl.SSLError as exc:
            end = exc.reason
        spent[step % 2] += time.thread_time() - begun
        if end != "done":
            break
    return f"client {spent[0]:.3f} s, server {spent[1]:.3f} s, {end}"


async def through_proxy(port, target, strip):
    os.environ["HTTP_PROXY"] = os.environ["HTTPS_PROXY"] = f"https://127.0.0.1:{port}"
    client = IntrospectionClient(target)
    if strip:
        without_dhe(client._ssl)
    longest, done = 0.0, False

    async def watch():
        nonlocal longest
        last = time.perf_counter()
        while not done:
            await asyncio.sleep(0.001)
            longest, last = max(longest, time.perf_counter() - last), time.perf_counter()

    watching = asyncio.create_task(watch())
    await asyncio.sleep(0.05)
    await client.snapshot()
    done = True
    await watching
    return f"longest hold {longest:.2f} s"


def main():
    for name in list(os.environ):
        if "proxy" in name.lower() or name.startswith("CANTUS"):
            del os.environ[name]
    work = pathlib.Path(tempfile.mkdtemp())
    lag.certificate(work)
    print("######", sys.argv[1], "|", ssl.OPENSSL_VERSION)
    offered = [one["name"] for one in httpx.create_ssl_context().get_ciphers() if one.get("kea") == "kx-dhe"]
    print("finite-field DHE that the client offers:", ", ".join(offered))
    print("usual key exchange (control):", alone(work, False))
    print("10,000 bits:", alone(work, True))
    print("10,000 bits, a certificate that is not trusted:", alone(work, True, trusted=False))
    print("10,000 bits, a client without DHE:", alone(work, True, strip=True))
    print("usual key exchange, a client without DHE:", alone(work, False, strip=True))
    os.environ["SSL_CERT_FILE"] = str(work / "cert.pem")
    for kind in ("tls", "tls-long"):
        process = subprocess.Popen([sys.executable, "-I", FOLDER / "lag.py", "--server", kind, work], stdout=subprocess.PIPE, text=True)
        try:
            port = int(process.stdout.readline())
            for target in ("http://127.0.0.1:9", "https://127.0.0.1:9"):
                result = asyncio.run(through_proxy(port, target, strip=True))
                print(f"an https:// proxy with {'10,000 bits' if kind == 'tls-long' else 'the usual exchange (control)'}, target {target[:-12]}, the client's own context without DHE: {result}")
        finally:
            process.terminate()
            process.wait(10)


main()
