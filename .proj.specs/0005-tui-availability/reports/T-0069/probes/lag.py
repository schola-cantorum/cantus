"""T-0069: how late the event loop of the TUI is, in which the keys are handled, with a TLS server or an https:// proxy.

usage: <env>/bin/python -I lag.py <label> <folder with cantus/> [case ...]

The real app and client in Textual's pilot at the default interval of 2 s, for 6 s a case; the server is servers.py in another process.
A task sleeps 1 ms again and again; "held" is the time in its pauses of more than 0.05 s, by the clock on the wall. No terminal.
"""

import asyncio
import os
import pathlib
import ssl
import subprocess
import sys
import tempfile
import time

HERE = pathlib.Path(__file__).parent
sys.path[:0] = [sys.argv[2], str(HERE)]
import httpcore  # noqa: E402
import httpx  # noqa: E402
import servers  # noqa: E402

from cantus.tui import client  # noqa: E402
from cantus.tui.app import CantusTUI  # noqa: E402

CASES = ("usual", "dhe", "dhe+close", "dhe+again", "usual+once", "proxy dhe", "chain")
SECONDS = 6


async def measure(url):
    gaps, done = [], False

    async def watch():
        last = time.perf_counter()
        while not done:
            await asyncio.sleep(0.001)
            now = time.perf_counter()
            gaps.append(now - last)
            last = now

    app = CantusTUI(url=url)
    async with app.run_test(size=(140, 40)):
        await asyncio.sleep(1)
        begun, watching = time.perf_counter(), asyncio.create_task(watch())
        await asyncio.sleep(SECONDS)
        done = True
        await watching
        spent = time.perf_counter() - begun
        health = " ".join(str(app.query_one("#health").body).split())
    return f"held {sum(gap for gap in gaps if gap > 0.05) / spent:4.0%}, longest {max(gaps):.3f} s | {health[:44]}"


def main():
    folder = pathlib.Path(sys.argv[2]).resolve()
    assert pathlib.Path(client.__file__).resolve().is_relative_to(folder), client.__file__
    for name in list(os.environ):
        if "proxy" in name.lower() or name.startswith("CANTUS"):
            del os.environ[name]
    work = pathlib.Path(tempfile.mkdtemp())
    servers.make(work)
    os.environ["SSL_CERT_FILE"] = str(work / "trusted.pem")
    print(f"###### {sys.argv[1]} | {sys.platform}, Python {sys.version.split()[0]} | {ssl.OPENSSL_VERSION} | httpx {httpx.__version__}, httpcore {httpcore.__version__}", flush=True)
    for case in sys.argv[3:] or CASES:
        proxied, kind = case.startswith("proxy "), case.removeprefix("proxy ")
        process = subprocess.Popen([sys.executable, "-I", HERE / "servers.py", work, kind], stdout=subprocess.PIPE, text=True)
        try:
            address = f"https://127.0.0.1:{int(process.stdout.readline())}"
            os.environ.pop("HTTP_PROXY", None)
            if proxied:
                os.environ["HTTP_PROXY"], address = address, "http://example.invalid"
            print(f"{case:11} | {asyncio.run(measure(address))}", flush=True)
        finally:
            process.terminate()
            process.wait(10)


main()
