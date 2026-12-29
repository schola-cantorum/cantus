"""T-0080: how long one call of a TLS client into OpenSSL takes, for usual servers and for costly ones. No network.

usage, from the repository root: python calls.py
"""

import pathlib
import platform
import ssl
import statistics
import sys
import tempfile
import time

sys.path.insert(0, str(pathlib.Path.cwd()))
from tests.tui import loopback  # noqa: E402

KINDS = [("EC certificate, TLS 1.3", None, 200), ("RSA 2048 certificate, TLS 1.3", "rsa", 200), ("DHE 2048", 2048, 100), ("DHE 3072", 3072, 50),
         ("DHE 4096", 4096, 50), ("DHE 8192", 8192, 15), ("DHE 10000", 10_000, 10)]  # fmt: skip


def one(client_context, server_context):
    """The longest single call of the client: handshake, one request, one answer."""
    to_client, to_server, longest = ssl.MemoryBIO(), ssl.MemoryBIO(), 0.0
    client = client_context.wrap_bio(to_client, to_server, server_hostname="localhost")
    server = server_context.wrap_bio(to_server, to_client, server_side=True)

    def timed(call, *args):
        nonlocal longest
        begun = time.perf_counter()
        try:
            return call(*args)
        except ssl.SSLWantReadError:
            return ssl
        finally:
            longest = max(longest, time.perf_counter() - begun)

    waiting = True
    while waiting:
        waiting = timed(client.do_handshake) is ssl
        try:
            server.do_handshake()
        except ssl.SSLWantReadError:
            waiting = True
    timed(client.write, b"x" * 500)
    server.read(65536)
    server.write(b"x" * 16384)
    timed(client.read, 65536)
    return longest


print(platform.platform(), platform.machine(), "Python", sys.version.split()[0], ssl.OPENSSL_VERSION)
for name, what, times in KINDS:
    folder = pathlib.Path(tempfile.mkdtemp())
    public, server_context = loopback.only_dhe(folder, bits=what) if isinstance(what, int) else loopback.certificate(folder, rsa_key=bool(what))
    client_context = ssl.create_default_context(cafile=str(public))
    spent = sorted(one(client_context, server_context) * 1000 for _ in range(times))
    print(f"{name:30} longest call: median {statistics.median(spent):7.1f} ms, worst of {times} {spent[-1]:7.1f} ms", flush=True)
