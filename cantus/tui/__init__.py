"""cantus.tui — a standalone terminal dashboard client for ``cantus serve``.

The TUI is a *client*: it connects over HTTP to an already-running
``cantus serve`` instance and polls its read-only ``/introspection`` +
``/health`` endpoints, rendering a tabbed Textual dashboard (Dashboard /
Tools / Permissions / Dataflow / Inspector). It never shares a process with
the server and issues only GET requests.

``run_tui`` is the package entry point; the ``cantus tui`` CLI subcommand
does the same, and ends the process without Python's clean-up if TLS is still
worked on then (``cantus.cli._command``). Textual is imported lazily inside a
function body so that ``import cantus.tui`` does not require the
``cantus-agent[tui]`` optional dependencies to be installed — the CLI surfaces
an actionable install hint when they are missing.
"""

from __future__ import annotations

import sys

_SHORTEST_INTERVAL = 0.01
_INTERVAL_RULE = f"has to be a finite number of seconds, at least {_SHORTEST_INTERVAL}"


def _check_interval(seconds: object) -> None:
    """Raise ``ValueError`` for an interval that is not safe with Textual's timer.

    With a negative number or nan the timer never waits, so no key is ever handled; with 0 or infinity it
    never fires. A tiny number can do either. The timer does not wait for less than about a millisecond,
    and 0.01 s leaves a margin. Anything but an ``int`` or ``float`` is refused too, a ``bool`` as well.
    """
    # The upper bound refuses infinity and an int too large for a clock; nan fails both.
    if (
        isinstance(seconds, bool)
        or not isinstance(seconds, (int, float))
        or not _SHORTEST_INTERVAL <= seconds <= sys.float_info.max
    ):
        raise ValueError(f"poll_interval {_INTERVAL_RULE}")


def run_tui(
    url: str,
    *,
    auth_mode: str = "none",
    poll_interval: float = 2.0,
    allow_token_over_http: bool = False,
) -> None:
    """Launch the cantus terminal dashboard against a running serve URL.

    Parameters:
        url: Base URL of the running ``cantus serve`` instance, e.g.
            ``http://127.0.0.1:8765``.
        auth_mode: One of ``"none"``, ``"bearer"``, or ``"api-key"``. When not
            ``"none"`` the client reads the token from the matching
            ``CANTUS_SERVE_*`` environment variable, once, and sends it as a header.
        poll_interval: Seconds between automatic refresh ticks: a finite ``int`` or ``float``, no ``bool``, at least 0.01.
        allow_token_over_http: With True the token is also sent over ``http`` to another computer. Whoever is on the
            way there, a proxy included, can read it. Not needed for this computer or over ``https``.

    When it returns, or raises, TLS can still be worked on in a daemon thread for a moment. A program that ends just
    then can in rare cases crash.

    Raises:
        ValueError: ``poll_interval`` is anything else. Nothing has been drawn. When one of the mistakes below was made
            too, it is ``SystemExit`` instead.
        SystemExit: With status 1. ``auth_mode`` is none of the three, ``allow_token_over_http`` is no ``bool``, or the
            token, the URL, the proxy settings (for a server on another computer) or the certificates cannot be used,
            or the token may not be sent to that URL (see ``IntrospectionClient``),
            which one line on stderr says before anything is drawn; or the app crashed, and
            a report without variables has been printed, or one line when there could be none. Nothing is
            raised when the user leaves.
    """
    status = _run_to_the_end(
        url, auth_mode=auth_mode, poll_interval=poll_interval, allow_token_over_http=allow_token_over_http
    )
    if status:
        raise SystemExit(status)


def _run_to_the_end(
    url: str, *, auth_mode: str = "none", poll_interval: float = 2.0, allow_token_over_http: bool = False
) -> int:
    """Run the dashboard until it ends; its exit status, 0 when the user left.

    The CLI returns it from ``main()``, so that nobody has to catch a ``SystemExit`` (ADR-0002).
    """
    from cantus.tui.app import CantusTUI
    from cantus.tui.client import _REASONS, IntrospectionClient

    client: IntrospectionClient | None = None
    try:
        client = IntrospectionClient(url, auth_mode=auth_mode, allow_token_over_http=allow_token_over_http)
    except Exception as exc:
        reason = str(exc)
        if reason in _REASONS:
            flag = "--" if reason.startswith("url ") else ""  # so it names the option
            print(f"cantus tui: error: {flag}{reason}", file=sys.stderr)
            return 1
        # Nobody foresaw it. The app makes the client again; if that fails too, it ends with a report.
    app = CantusTUI(
        url=url,
        auth_mode=auth_mode,
        poll_interval=poll_interval,
        client=client,
        allow_token_over_http=allow_token_over_http,
    )
    app.run()
    return app.return_code or 0


__all__ = ["run_tui"]
