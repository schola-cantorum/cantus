"""Shared constant for tests that call a `serve()` app through an in-process client.

The in-process clients put the base URL's host and port into the ASGI
`scope["server"]` field. A loopback base URL makes those requests local, which
is what a request from the same machine looks like to the server.
"""

LOOPBACK_BASE_URL = "http://127.0.0.1:8765"
