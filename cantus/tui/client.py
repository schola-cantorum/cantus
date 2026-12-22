"""cantus.tui.client — the read-only HTTP data layer for the TUI.

``IntrospectionClient`` polls a running ``cantus serve`` over HTTP using
only GET requests against the ``/introspection`` roll-up, ``/health``, and
per-run ``/introspection/workflows/{run_id}`` endpoints. Every call returns a
:class:`FetchResult`; connection failures and timeouts become an explicit
error status rather than a raised exception, so the TUI can degrade
gracefully when the server is unreachable. An answer other than 200 is an
error too, with its status and the reason the server gave.

Auth credentials are read from the environment (never from disk or the CLI),
sent as a header, and never stored anywhere a ``repr`` would surface them.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any
from urllib.parse import quote

import httpx

from cantus.tui._text import escape

BEARER_TOKEN_ENV = "CANTUS_SERVE_BEARER_TOKEN"
API_KEY_ENV = "CANTUS_SERVE_API_KEY"

# The ``error`` of a workflow fetch that was not sent, because its id cannot be in a URL.
INVALID_RUN_ID = "invalid run id"

# A refusal's ``detail`` is cut to this many characters on screen, so that one refusal does not
# push the rest of the Health pane out of view.
_DETAIL_LIMIT = 120


@dataclass(frozen=True)
class FetchResult:
    """Outcome of one introspection fetch.

    - ``ok=True, data=<json>``: the request reached the server and returned 200.
    - ``ok=True, data=None``: workflow fetch reached the server but the run has
      no recorded trace (HTTP 404) — a normal "nothing to show" case.
    - ``ok=False, error=<msg>``: the server was unreachable or timed out, answered
      with another status (``error`` is ``HTTP <status>``, with the answer's ``detail``
      when it has one), or sent a body the client could not parse.

    ``status`` is the HTTP status of the answer, or None when there was none. Text from the
    server in ``error`` has its control and format characters escaped.
    """

    ok: bool
    data: Any | None = None
    error: str | None = None
    status: int | None = None


def _auth_headers(auth_mode: str) -> dict[str, str]:
    """Build the auth header from the environment for the given mode.

    Returns an empty mapping when the mode is ``"none"`` or the matching
    environment variable is unset, so a missing credential surfaces as a
    server-side 401 rather than a malformed ``Bearer None`` header.
    """
    if auth_mode == "bearer":
        token = os.environ.get(BEARER_TOKEN_ENV)
        if token:
            return {"Authorization": f"Bearer {token}"}
    elif auth_mode == "api-key":
        token = os.environ.get(API_KEY_ENV)
        if token:
            return {"X-API-Key": token}
    return {}


def _detail(resp: httpx.Response) -> str:
    """``": <detail>"`` from a refusal's JSON body, or nothing when it has no text detail."""
    try:
        body = resp.json()
    except (ValueError, RecursionError):
        return ""
    detail = body.get("detail") if isinstance(body, dict) else None
    return f": {escape(detail, _DETAIL_LIMIT)}" if isinstance(detail, str) else ""


class IntrospectionClient:
    """Async HTTP client for the cantus serve read-only introspection layer."""

    def __init__(
        self,
        url: str,
        *,
        auth_mode: str = "none",
        timeout: float = 5.0,
    ) -> None:
        self._base_url = url.rstrip("/")
        self._auth_mode = auth_mode
        self._client = httpx.AsyncClient(
            base_url=self._base_url,
            headers=_auth_headers(auth_mode),
            timeout=timeout,
        )

    async def _get(self, path: str) -> FetchResult:
        try:
            resp = await self._client.get(path)
        except httpx.HTTPError as exc:
            return FetchResult(ok=False, error=escape(f"{type(exc).__name__}: {exc}"))
        status = resp.status_code
        if status != 200:
            return FetchResult(ok=False, error=f"HTTP {status}{_detail(resp)}", status=status)
        try:
            return FetchResult(ok=True, data=resp.json(), status=status)
        except (ValueError, RecursionError):  # not JSON, or nested too deeply to read
            return FetchResult(ok=False, error="invalid JSON", status=status)

    async def snapshot(self) -> FetchResult:
        """GET ``/introspection`` — the roll-up of sessions/queues/permissions."""
        return await self._get("/introspection")

    async def health(self) -> FetchResult:
        """GET ``/health`` — liveness plus the reported cantus version."""
        return await self._get("/health")

    async def workflow(self, run_id: str) -> FetchResult:
        """GET ``/introspection/workflows/{run_id}``; 404 maps to ok/data=None.

        The id is percent-encoded into one path segment. For an id that cannot be one, nothing
        is sent and ``error`` is :data:`INVALID_RUN_ID`.
        """
        if not run_id:  # the path of the collection, not of a run
            return FetchResult(ok=False, error=INVALID_RUN_ID)
        try:
            # One path segment whatever the server called the run. quote() leaves dots alone,
            # and ".." would climb out of the segment.
            segment = quote(run_id, safe="").replace(".", "%2E")
            result = await self._get(f"/introspection/workflows/{segment}")
        except (UnicodeEncodeError, httpx.InvalidURL):  # a lone surrogate, or far too long
            return FetchResult(ok=False, error=INVALID_RUN_ID)
        if result.status == 404:
            return FetchResult(ok=True, data=None, status=404)
        return result

    async def aclose(self) -> None:
        await self._client.aclose()

    def __repr__(self) -> str:
        # Deliberately omits headers/token so credentials never leak via repr.
        return (
            f"IntrospectionClient(url={self._base_url!r}, "
            f"auth_mode={self._auth_mode!r})"
        )


__all__ = [
    "IntrospectionClient",
    "FetchResult",
    "BEARER_TOKEN_ENV",
    "API_KEY_ENV",
    "INVALID_RUN_ID",
]
