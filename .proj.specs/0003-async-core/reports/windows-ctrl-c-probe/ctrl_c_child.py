"""Child for the Windows Ctrl-C probe: blocks the way ADR-0016's run() wrapper will.

A background thread runs an event loop; the main thread waits on a
run_coroutine_threadsafe future with a short poll timeout. It prints READY once
waiting and INTERRUPTED if a KeyboardInterrupt reaches the main thread.
"""
import asyncio
import ctypes
import os
import sys
import threading
import time

if os.environ.get("PROBE_REENABLE_CTRL_C") == "1":
    # A process created with CREATE_NEW_PROCESS_GROUP starts with Ctrl-C disabled.
    ctypes.windll.kernel32.SetConsoleCtrlHandler(None, False)

loop = asyncio.new_event_loop()
threading.Thread(target=loop.run_forever, daemon=True).start()
future = asyncio.run_coroutine_threadsafe(asyncio.sleep(60), loop)
print(f"READY console={ctypes.windll.kernel32.GetConsoleWindow()}", flush=True)
start = time.monotonic()
try:
    while True:
        try:
            future.result(timeout=0.1)
            break
        except TimeoutError:
            continue
        except Exception as exc:  # concurrent.futures.TimeoutError on 3.10
            if type(exc).__name__ == "TimeoutError":
                continue
            raise
    print("FINISHED", flush=True)
except KeyboardInterrupt:
    future.cancel()
    print(f"INTERRUPTED after {time.monotonic() - start:.2f}s", flush=True)
    sys.exit(0)
