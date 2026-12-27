"""T-0069: what the prototype costs, and how it behaves when a request is given up.

usage: <env>/bin/python -I behaviour.py <folder with cantus/> [--prototype]     (servers.py runs in another process)
"""

import asyncio
import collections
import os
import pathlib
import random
import ssl
import statistics
import subprocess
import sys
import tempfile
import threading
import time

HERE = pathlib.Path(__file__).parent
sys.path[:0] = [sys.argv[1], str(HERE)]
import servers  # noqa: E402

from cantus.tui import client  # noqa: E402

NAME = "cantus-tui-tls"


async def cost(url):
    asked, spent = client.IntrospectionClient(url), []
    for _ in range(200):
        begun = time.perf_counter()
        assert (await asked.snapshot()).ok
        spent.append(time.perf_counter() - begun)
    print(f"a request to a usual server, median of 200: {statistics.median(spent) * 1000:.1f} ms")


async def beside(url):
    """Refreshes, while another request of the same client is cancelled again and again, as when the cursor moves."""
    asked, results, running = client.IntrospectionClient(url), collections.Counter(), True

    async def cancels():
        while running:
            task = asyncio.create_task(asked.workflow("r0"))
            await asyncio.sleep(random.uniform(0, 0.006))
            task.cancel()
            await asyncio.wait({task})

    beside_it = asyncio.create_task(cancels())
    for _ in range(1000):
        result = await asked.snapshot()
        results[result.error or "ok"] += 1
    running = False
    await beside_it
    print("1000 requests beside others that are cancelled:", dict(results))


async def given_up(url):
    """The handshake does not end before it is let go; the deadline is the usual 5 s."""
    let_go, real = threading.Event(), ssl.SSLObject.do_handshake

    def held(self):
        let_go.wait(30)
        real(self)

    ssl.SSLObject.do_handshake = held
    asked, begun = client.IntrospectionClient(url), time.perf_counter()

    async def one(label):
        nonlocal begun
        begun = time.perf_counter()
        result = await asked.snapshot()
        alive = sum(thread.name == NAME for thread in threading.enumerate())
        print(f"{label}: {result.error or 'ok'}, after {time.perf_counter() - begun:.2f} s, threads {alive}")

    await one("a handshake that does not end")
    await one("the next request")
    await one("another")
    let_go.set()
    await asyncio.sleep(0.05)
    await one("after its end")
    ssl.SSLObject.do_handshake = real


async def cancelled():
    from cantus.tui import _tls

    threads, loop = _tls.Threads(), asyncio.get_running_loop()
    real = loop.call_soon_threadsafe
    for number in range(200):

        def late(call, *args):
            return real(lambda: (call(*args), task.cancel()))  # the work is done, and the waiter has not run yet

        loop.call_soon_threadsafe = late
        task = asyncio.create_task(threads.run(lambda: None))
        await asyncio.wait({task})
        loop.call_soon_threadsafe = real
        assert task.cancelled() and (await threads.run(lambda: number))() == number
    print("200 plain cancellations between the end of the work and its waiter: the next call works each time")


def main():
    for name in list(os.environ):
        if "proxy" in name.lower() or name.startswith("CANTUS"):
            del os.environ[name]
    random.seed(2)
    work = pathlib.Path(tempfile.mkdtemp())
    servers.make(work)
    os.environ["SSL_CERT_FILE"] = str(work / "trusted.pem")
    print("######", sys.argv[1].rstrip("/").rpartition("/")[2], "|", sys.platform, sys.version.split()[0], ssl.OPENSSL_VERSION, flush=True)
    process = subprocess.Popen([sys.executable, "-I", HERE / "servers.py", work, "usual"], stdout=subprocess.PIPE, text=True)
    url = f"https://127.0.0.1:{int(process.stdout.readline())}"
    try:
        asyncio.run(cost(url))
        asyncio.run(beside(url))
        if "--prototype" in sys.argv:
            asyncio.run(given_up(url))
            asyncio.run(cancelled())
    finally:
        process.terminate()
        process.wait(10)


main()
