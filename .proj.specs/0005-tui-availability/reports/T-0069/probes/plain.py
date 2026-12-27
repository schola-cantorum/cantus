"""T-0069: processor time of the TUI with a plain http server on this computer; it must not get dearer.

usage: <env>/bin/python -I plain.py <label> <folder with cantus/>       (25 s; the server is stage8-probe/server.py in another process)

"idle": 12 s at the default interval of 2 s. "used": 60 presses of `r` and the digit keys, one after the other, without automatic refresh.
"""

import asyncio
import os
import pathlib
import socket
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, sys.argv[2])
from cantus.tui import client  # noqa: E402
from cantus.tui.app import CantusTUI  # noqa: E402

STUB = pathlib.Path(__file__).resolve().parents[2] / "stage8-probe" / "server.py"


async def idle(url):
    async with CantusTUI(url=url).run_test(size=(140, 40)):
        await asyncio.sleep(1)
        begun = time.process_time()
        await asyncio.sleep(12)
        return time.process_time() - begun


async def used(url):
    app = CantusTUI(url=url, poll_interval=3600)
    async with app.run_test(size=(140, 40)) as pilot:
        await app.workers.wait_for_complete()
        begun = time.process_time()
        for key in "r21r31r41" * 6 + "r21r31":
            await pilot.press(key)
            await app.workers.wait_for_complete()
        return time.process_time() - begun


def main():
    assert pathlib.Path(client.__file__).resolve().is_relative_to(pathlib.Path(sys.argv[2]).resolve()), client.__file__
    for name in list(os.environ):
        if "proxy" in name.lower() or name.startswith("CANTUS"):
            del os.environ[name]
    mode = pathlib.Path(tempfile.mkdtemp(), "mode")
    mode.write_text("fast")
    with socket.socket() as free:
        free.bind(("127.0.0.1", 0))
        port = free.getsockname()[1]
    process = subprocess.Popen([sys.executable, STUB, str(port), mode])
    try:
        while True:
            with socket.socket() as probe:
                if probe.connect_ex(("127.0.0.1", port)) == 0:
                    break
            time.sleep(0.05)
        url = f"http://127.0.0.1:{port}"
        print(f"{sys.argv[1]:10} | Python {sys.version.split()[0]} | idle {asyncio.run(idle(url)) / 12:.2%} of a core | used {asyncio.run(used(url)):.2f} s for 60 presses", flush=True)
    finally:
        process.terminate()
        process.wait(10)


main()
