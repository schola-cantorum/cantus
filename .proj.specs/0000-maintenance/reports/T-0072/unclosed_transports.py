"""pytest plugin: names every asyncio transport that is collected without having been closed.

For each: the test that ran, the server it belonged to, how its accept task stood, and whether
`Server._wakeup` had already run (the second call is the TypeError of the warning).

Usage: UNCLOSED_LOG=<file> PYTHONPATH=<this folder> python -m pytest -p unclosed_transports tests/tui/test_no_secret.py
"""
import asyncio.selector_events as events
import os
import traceback

LOG = open(os.environ["UNCLOSED_LOG"], "a")
_del = events._SelectorTransport.__del__


def noted(self):
    if self._sock is not None:
        server = self._server
        reader = getattr(self._protocol, "_stream_reader_ref", None)
        print(
            os.environ.get("PYTEST_CURRENT_TEST"),
            "| close asked for:", self._closing, "| loop closed:", self._loop.is_closed(), "| server side:", server is not None,
            "| server closed:", server is not None and server._sockets is None,
            "| waiters gone:", server is not None and server._waiters is None,
            "| protocol:", type(self._protocol).__name__,
            "| task:", getattr(self._protocol, "_task", None),
            "| reader alive:", reader is not None and reader() is not None,
            file=LOG, flush=True,
        )
        if server is not None and server._sockets is None and server._waiters is None:
            print("  SECOND WAKEUP, from:", "".join(traceback.format_stack(limit=6)), file=LOG, flush=True)
    _del(self)


events._SelectorTransport.__del__ = noted
