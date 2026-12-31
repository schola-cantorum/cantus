"""T-0035 evidence: a stand-in for epic 0002's remote-request guard.

Not part of the test suite. From the repository root, load it with::

    PATH="$PWD/.venv/bin:$PATH" PYTHONPATH=.proj.specs/0000-maintenance/reports/T-0035 \
        .venv/bin/python -m pytest -p stub_guard_plugin

It wraps ``serve()`` so every app it builds answers 403 to a guarded request
(HTTP or WebSocket, path not under ``/channels/``) whose connection address,
``scope["server"]``, is present and not a loopback address. Forwarding headers
are ignored: T-0035 only moves the in-process clients' connection address.
"""

from __future__ import annotations

import ipaddress
from typing import Any

STUB_DETAIL = "T-0035 stub guard: non-loopback connection address"


def _is_loopback(host: str) -> bool:
    if host.lower() == "localhost":
        return True
    try:
        address = ipaddress.ip_address(host.strip("[]"))
    except ValueError:
        return False
    mapped = getattr(address, "ipv4_mapped", None)
    return bool(address.is_loopback or (mapped is not None and mapped.is_loopback))


class _StubGuard:
    def __init__(self, app: Any) -> None:
        self.app = app

    async def __call__(self, scope: Any, receive: Any, send: Any) -> None:
        server = scope.get("server")
        if (
            scope["type"] in ("http", "websocket")
            and not scope.get("path", "").startswith("/channels/")
            and server
            and not _is_loopback(str(server[0]))
        ):
            if scope["type"] == "websocket":
                await send({"type": "websocket.close", "code": 1008})
                return
            body = ('{"detail":"%s"}' % STUB_DETAIL).encode()
            await send(
                {
                    "type": "http.response.start",
                    "status": 403,
                    "headers": [(b"content-type", b"application/json")],
                }
            )
            await send({"type": "http.response.body", "body": body})
            return
        await self.app(scope, receive, send)


def pytest_configure(config: Any) -> None:
    import cantus.serve
    import cantus.serve.app

    original = cantus.serve.app.serve

    def guarded_serve(*args: Any, **kwargs: Any) -> Any:
        app = original(*args, **kwargs)
        app.add_middleware(_StubGuard)
        return app

    cantus.serve.app.serve = guarded_serve
    cantus.serve.serve = guarded_serve
