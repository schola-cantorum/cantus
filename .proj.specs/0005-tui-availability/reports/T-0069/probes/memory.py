"""T-0069: what a request leaves in memory. usage: <env>/bin/python -I memory.py <label> <folder with cantus/>

Resident memory of the process after 500 and after 2500 requests (given up: 200 and 800), so that what the start takes does not count.
"given up": every request is cancelled after 6 ms, and each handshake is worked on for 10 ms; so it is given up, or it was still waiting
for the one before.
"""

import asyncio
import gc
import os
import pathlib
import ssl
import subprocess
import sys
import tempfile
import time

HERE = pathlib.Path(__file__).parent
sys.path[:0] = [sys.argv[2], str(HERE)]
import servers  # noqa: E402

from cantus.tui import client  # noqa: E402


def resident():
    return int(subprocess.run(["ps", "-o", "rss=", "-p", str(os.getpid())], capture_output=True, text=True).stdout)


async def many(url, kind):
    first, last = (200, 800) if kind == "given up" else (500, 2500)
    asked, most, begun = client.IntrospectionClient(url), 0, 0.0
    for number in range(1, last + 1):
        if kind == "given up":
            task = asyncio.create_task(asked.snapshot())
            await asyncio.sleep(0.006)
            task.cancel()
            await asyncio.wait({task})
        else:
            assert (await asked.snapshot()).ok == (kind == "usual")
        if number % 100 == 0:
            most = max(most, sum(isinstance(one, ssl.SSLObject) for one in gc.get_objects()))
        if number == first:
            before, begun = resident(), time.perf_counter()
    grown, rate = resident() - before, (last - first) / (time.perf_counter() - begun)
    print(f"{sys.argv[1]:10} | {kind:16} | {grown / (last - first):6.2f} kB a request ({grown} kB in {last - first}, {rate:.0f} a second) | TLS objects at most {most}", flush=True)


def main():
    work = pathlib.Path(tempfile.mkdtemp())
    servers.make(work)
    process = subprocess.Popen([sys.executable, "-I", HERE / "servers.py", work, "usual"], stdout=subprocess.PIPE, text=True)
    url = f"https://127.0.0.1:{int(process.stdout.readline())}"
    real = ssl.SSLObject.do_handshake

    def slow(self):
        time.sleep(0.01)
        real(self)

    try:
        os.environ["SSL_CERT_FILE"] = str(work / "trusted.pem")
        asyncio.run(many(url, "usual"))
        if "main" not in sys.argv[1]:
            ssl.SSLObject.do_handshake = slow
            asyncio.run(many(url, "given up"))
            ssl.SSLObject.do_handshake = real
        del os.environ["SSL_CERT_FILE"]
        asyncio.run(many(url, "refused handshake"))
    finally:
        process.terminate()
        process.wait(10)


main()
