"""Shared constant for tests that call a `serve()` app through an in-process client.

The in-process clients put the base URL's host and port into the ASGI
`scope["server"]` field and, unless a test sets its own, send them as the `Host`
header (`127.0.0.1:8765`). A loopback base URL makes both local, which is what a
request from the same machine looks like to the server.
"""

LOOPBACK_BASE_URL = "http://127.0.0.1:8765"
