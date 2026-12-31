"""cantus.serve.channels.googlechat — Google Chat over Pub/Sub channel adapter (v0.4.7).

Implements :class:`cantus.serve.channel.RealtimeChannel` ONLY. Pub/Sub pull
is inherently long-lived and inbound-by-async-callback, so the FastAPI
``lifespan`` dispatches :meth:`GoogleChatPubSubChannel.connect` as a
background task; there is no HTTP webhook route to mount. Outbound replies
post to the Google Chat REST API via the app-scoped
:class:`httpx.AsyncClient` with an OAuth2 bearer token minted from a
service-account JSON file. See ``docs/cookbook-google-chat-channel.md``
for the student-facing walkthrough.

Cross-platform wheel matrix
---------------------------

Linux x86_64 (manylinux2014) / macOS arm64 (Apple Silicon) / macOS x86_64
(Intel) / Windows AMD64, all × CPython 3.10, 3.11, 3.12, 3.13. The new
B3 dependency ``google-cloud-pubsub>=2.20,<3`` and its transitive
``grpcio`` publish prebuilt wheels for that matrix; see ``pyproject.toml``
``[project.optional-dependencies] serve`` for the exact version pins.

Security discipline
-------------------

The constructor refuses to land any of ``credentials_path`` /
``subscription`` / ``space`` from a blank or whitespace-only string source
(sourced from the constructor argument, Settings, or — for
``credentials_path`` only — the ``GOOGLE_APPLICATION_CREDENTIALS``
environment variable used by Google's Application Default Credentials
chain). The error message is a fixed constant with no echoed value —
including the file path, which can itself reveal deployment topology.
"""

from __future__ import annotations

import asyncio
import json
import logging
import os
import re
from collections import deque
from typing import TYPE_CHECKING, Any

from cantus.config import Settings
from cantus.serve.channels._errors import ChannelSendError
from cantus.serve.channels._googlechat_internals import _AccessTokenCache

if TYPE_CHECKING:
    from google.cloud.pubsub_v1 import SubscriberClient
    from google.cloud.pubsub_v1.subscriber.futures import StreamingPullFuture
    from google.cloud.pubsub_v1.subscriber.message import Message


logger = logging.getLogger("cantus.serve.channels")


# Fixed constants used so str(exception) cannot leak any input value.
_MISSING_CONFIG_MESSAGE = (
    "GoogleChatPubSubChannel requires credentials_path, subscription, and space"
)
_MISSING_SPACE_MESSAGE = (
    "must carry 'space' or set Settings.channel_google_chat_space"
)
_BODY_EXCERPT_LIMIT = 200
_GOOGLE_CHAT_API_BASE = "https://chat.googleapis.com/v1"

# Backoff schedule matches v0.4.6 Discord IDENTIFY ceiling exactly so the
# operational behavior stays uniform across realtime channels.
_MAX_BACKOFF_SECONDS = 60
_MAX_CONSECUTIVE_FAILURES = 10

# Where gRPC looks for a proxy; the first one that is set counts.
_GRPC_PROXY_VARIABLES = ("grpc_proxy", "https_proxy", "http_proxy")
_GRPC_PROXY_CANNOT_BE_USED = (
    "Google Chat: the proxy settings cannot be used, so the connection is made without a proxy; "
    "check grpc_proxy, https_proxy and http_proxy: the address begins with http://"
)
# `http://`, a login that ends at the last `@`, a host, and a port if there is one, which gRPC
# reads with white space around it. A path is ignored by gRPC. Not taken as an address:
# - white space or a `%` in the host, or brackets around no IP address: it is mostly a login without
#   a host, and gRPC finds none. A valid escape such as `127%2E0.0.1` did work (grpcio 1.86.1);
# - a port of more than five digits: it is rather a password. Zeros in front did work there too;
# - an `@` in the path, which means that the login before it has a raw `/`;
# - a query or a fragment: gRPC refuses some, and they are mostly a `?` or `#` in a password.
_GRPC_PROXY_ADDRESS = re.compile(
    r"http://(?:[^/?#]*@)?(?:\[[0-9a-f:.]+(?:%[^\]@:]*)?\]|[^\[\]:@/?#%\s]+)"
    r"(?::(?:[ \t\r\n\v\f]*\+?(?P<port>[0-9]{1,5})[ \t\r\n\v\f]*)?)?(?:/[^?#@]*)?",
    re.IGNORECASE,
)


def _grpc_cannot_use_the_proxy() -> bool:
    """Whether a proxy is set that gRPC cannot use.

    When it cannot read the address, gRPC connects without the proxy and can write the address,
    with the password, to stderr. When only the host or the port is wrong, each try mostly
    fails with an error that can name the login. A few of these addresses did work: see above.
    """
    address = next(
        (os.environ[name] for name in _GRPC_PROXY_VARIABLES if name in os.environ), ""
    )
    if not address:  # nothing set, or switched off with an empty value
        return False
    match = _GRPC_PROXY_ADDRESS.fullmatch(address)
    return match is None or int(match["port"] or 0) > 65535


def _coerce_str(value: str | None) -> str | None:
    """Normalise ``str``/``None`` so blank or whitespace-only is ``None``.

    Mirrors the discipline used by the v0.4.5 webhook channels and v0.4.6
    Discord channel: the contract is "blank means missing", so callers
    can supply ``""`` from a missing Settings field without tripping a
    successful construction.
    """
    if value is None:
        return None
    if not isinstance(value, str):
        return None
    if not value.strip():
        return None
    return value


def _transport_without_a_proxy(credentials: Any) -> Any:
    """The library's transport for a subscriber, with gRPC's look for a proxy switched off."""
    from google.pubsub_v1.services.subscriber.transports.grpc import SubscriberGrpcTransport

    class WithoutProxy(SubscriberGrpcTransport):
        @classmethod
        def create_channel(cls, *args: Any, options: Any = (), **kwargs: Any) -> Any:
            options = [*options, ("grpc.enable_http_proxy", 0)]
            return super().create_channel(*args, options=options, **kwargs)

    # As the library makes its own: the account signs its tokens itself.
    return WithoutProxy(credentials=credentials, always_use_jwt_access=True)


class GoogleChatPubSubChannel:
    """Google Chat channel adapter — conforms to ``RealtimeChannel`` ONLY.

    The constructor takes three positional arguments OR a
    :class:`cantus.config.Settings` object (constructor args win). For
    ``credentials_path`` only, a third fallback consults the
    ``GOOGLE_APPLICATION_CREDENTIALS`` environment variable so a deployment
    that already uses Google's Application Default Credentials chain need
    not duplicate the path into the cantus-specific Settings field. A
    missing value (after the full chain) raises :class:`ValueError` with
    the fixed message :data:`_MISSING_CONFIG_MESSAGE` that NEVER echoes
    any supplied value.

    The class deliberately does NOT define ``mount`` — Pub/Sub pull is the
    sole inbound transport, no HTTP route is required, and
    ``isinstance(channel, WebhookChannel)`` MUST evaluate to ``False`` so
    :func:`cantus.serve.serve` does not attempt to call ``mount`` on it.
    """

    def __init__(
        self,
        credentials_path: str | None = None,
        subscription: str | None = None,
        space: str | None = None,
        *,
        queue_maxlen: int | None = None,
        settings: Settings | None = None,
    ) -> None:
        effective_settings = settings if settings is not None else Settings()

        resolved_credentials_path = (
            _coerce_str(credentials_path)
            or _coerce_str(effective_settings.channel_google_chat_credentials_path)
            or _coerce_str(os.environ.get("GOOGLE_APPLICATION_CREDENTIALS"))
        )
        resolved_subscription = _coerce_str(subscription) or _coerce_str(
            effective_settings.channel_google_chat_subscription
        )
        resolved_space = _coerce_str(space) or _coerce_str(
            effective_settings.channel_google_chat_space
        )

        if (
            resolved_credentials_path is None
            or resolved_subscription is None
            or resolved_space is None
        ):
            raise ValueError(_MISSING_CONFIG_MESSAGE)

        self._credentials_path: str = resolved_credentials_path
        self._subscription: str = resolved_subscription
        self._default_space: str = resolved_space
        self._queue: deque[dict[str, Any]] = deque(maxlen=queue_maxlen)
        self._queue_maxlen: int | None = queue_maxlen
        self._token_cache = _AccessTokenCache(self._credentials_path)
        self._subscriber: SubscriberClient | None = None
        self._pull_future: StreamingPullFuture | None = None
        self._app: Any = None  # FastAPI is bound lazily on first send()
        self._disconnected = False
        self._warned_about_the_proxy = False
        # Gate B M4: tracks whether at least one successful message ack has
        # occurred since the most recent streaming-pull failure. The flag is
        # set in the Pub/Sub callback thread (after message.ack()) and read +
        # cleared in connect()'s except branch on the event loop. A single
        # bool write under the GIL needs no synchronisation primitive — in
        # the worst case a set-after-read race delays the reset by one
        # failure cycle, never reverses it.
        self._success_since_last_failure: bool = False
        self.last_error: BaseException | None = None

    # ----- Channel surface ------------------------------------------------

    def receive(self) -> dict[str, Any]:
        """Return the next inbound Pub/Sub event as a ``dict``.

        Pops the oldest entry from the channel's internal ``deque``. An
        empty queue raises :class:`IndexError` with the literal substring
        ``GoogleChatPubSubChannel queue is empty`` (mirrors
        :class:`cantus.serve.channel.LocalMockReceiver`'s diagnostic
        contract).
        """
        if not self._queue:
            raise IndexError("GoogleChatPubSubChannel queue is empty")
        return self._queue.popleft()

    async def send(self, message: dict[str, Any]) -> None:
        """Dispatch one outbound message to a Google Chat space.

        Routing:

        * ``message["space"]`` if present and non-empty, else the default
          space resolved from Settings at construction time.
        * If both are absent → :class:`ValueError` with the fixed message.

        The OAuth2 bearer token is minted on demand via
        :class:`_AccessTokenCache` and attached as the ``Authorization``
        header. HTTP 4xx/5xx surfaces as
        :class:`cantus.serve.channels.ChannelSendError` with
        ``provider="google_chat"``; the token never enters the exception.
        """
        space = message.get("space") or self._default_space
        if not space:
            raise ValueError(_MISSING_SPACE_MESSAGE)
        if self._app is None:
            raise RuntimeError(
                "GoogleChatPubSubChannel.send requires an app-scoped http_client; "
                "call serve(registry, channels=[...]) so the lifespan can bind one."
            )

        token = await self._token_cache.get_token()
        url = f"{_GOOGLE_CHAT_API_BASE}/spaces/{space}/messages"
        body = message.get("data", {})
        client = self._app.state.http_client
        response = await client.post(
            url,
            json=body,
            headers={"Authorization": f"Bearer {token}"},
        )
        if 400 <= response.status_code < 600:
            body_excerpt = response.text[:_BODY_EXCERPT_LIMIT]
            raise ChannelSendError(
                status_code=response.status_code,
                body_excerpt=body_excerpt,
                provider="google_chat",
            )

    # ----- RealtimeChannel surface ----------------------------------------

    async def connect(self) -> None:
        """Open the long-lived Pub/Sub streaming pull subscription.

        Each delivered ``PubsubMessage`` is parsed as UTF-8 JSON,
        appended to the channel's internal ``deque``, then acked. Malformed
        JSON is nacked and the callback returns without raising so the
        ``SubscriberClient`` can keep running. When the underlying
        streaming-pull future raises an ordinary ``Exception``,
        ``connect()`` waits ``min(60, 2**n)`` seconds and reopens; after 10
        consecutive failures with no intervening successful delivery the
        method sets ``self.last_error`` and returns cleanly — so the
        FastAPI lifespan task does not crash.

        Base-tier signals are NOT absorbed by that retry loop. ``disconnect()``
        stops the pull by cancelling the client library's streaming-pull
        future, which resolves with a result rather than raising, so the stop
        is seen by checking the disconnected flag once the wait returns. A
        cancellation of the task running ``connect()``, and any
        ``KeyboardInterrupt`` / ``SystemExit``, propagates out rather than
        being counted as a delivery failure.
        """
        attempts = 0
        while not self._disconnected:
            try:
                self._subscriber = self._build_subscriber()
                self._pull_future = self._subscriber.subscribe(
                    self._subscription,
                    callback=self._on_message,
                )
                # _pull_future.result() blocks until the pull stops or
                # errors. Awaiting it through to_thread keeps the event loop
                # free, so disconnect() can cancel the future while this
                # coroutine is waiting.
                await asyncio.to_thread(self._pull_future.result)
                # The stop is observed here, not in an exception handler: the
                # client library's future resolves with a result when it is
                # cancelled, so the wait returns normally and the disconnected
                # flag is what distinguishes a shutdown from a stream that
                # ended on its own. Reset the count for any restart a caller
                # might trigger.
                attempts = 0
                if self._disconnected:
                    return
            except Exception as exc:
                self.last_error = exc
                # Gate B M4 — reset the consecutive-failure counter if any
                # successful delivery acked since the last failure. Consumes
                # the flag so a subsequent failure without an intervening
                # success resumes the geometric backoff from 1s.
                if self._success_since_last_failure:
                    attempts = 0
                    self._success_since_last_failure = False
                attempts += 1
                if attempts >= _MAX_CONSECUTIVE_FAILURES:
                    return
                # Backoff schedule: after failure N (1-indexed), sleep
                # min(60, 2^(N-1)) seconds. First failure → 1s; second → 2s;
                # third → 4s; …; after the 10th failure we exit without
                # another sleep so the ceiling is exactly 10 attempts.
                delay = min(_MAX_BACKOFF_SECONDS, 2 ** (attempts - 1))
                # A cancellation during the backoff wait propagates out of
                # connect(). It is a shutdown signal, not a delivery failure,
                # so it neither lands in last_error nor advances the schedule.
                await asyncio.sleep(delay)
            finally:
                # Close the per-attempt subscriber so the next iteration
                # creates a fresh one. The real SubscriberClient supports
                # close() idempotently.
                self._close_subscriber()

    async def disconnect(self) -> None:
        """Cancel the streaming pull and close the SubscriberClient.

        Idempotent: calling before ``connect()`` returns silently, and
        repeated calls are a no-op so the FastAPI lifespan can shut down
        defensively.

        Cleanup is best-effort for ordinary errors only: an ``Exception``
        from ``cancel()`` or ``close()`` is swallowed, but a base-tier
        signal (``CancelledError`` / ``KeyboardInterrupt`` / ``SystemExit``)
        raised by either propagates out of ``disconnect()``.
        """
        if self._disconnected:
            return
        self._disconnected = True
        if self._pull_future is not None:
            try:
                self._pull_future.cancel()
            except Exception:  # noqa: BLE001 — defensive
                # Ordinary cancel failures are tolerated; base-tier signals
                # propagate by design.
                pass
        self._close_subscriber()

    # ----- Internal helpers -----------------------------------------------

    def _close_subscriber(self) -> None:
        """Close the current subscriber, then drop the reference.

        Best-effort for ordinary errors only: an ``Exception`` from
        ``close()`` is swallowed and the reference is still cleared, while a
        base-tier signal (``CancelledError`` / ``KeyboardInterrupt`` /
        ``SystemExit``) propagates out before the clear runs — the same
        tolerance the two call sites had when they each carried their own
        copy of this block.
        """
        if self._subscriber is None:
            return
        try:
            self._subscriber.close()
        except Exception:  # noqa: BLE001 — defensive
            pass
        self._subscriber = None

    def _build_subscriber(self) -> SubscriberClient:
        """Construct a real SubscriberClient bound to the SA credentials.

        Lazy import so ``import cantus.serve`` does not require
        google-cloud-pubsub unless a channel instance is actually
        constructed. Tests monkey-patch this method to inject the
        :class:`_FakeSubscriber` stand-in.

        When a proxy is set that gRPC cannot use, the connection is told not to look for one, so
        that gRPC does not print the address, and one warning says so. A connection to Google's
        emulator is left to the library.
        """
        from google.cloud.pubsub_v1 import SubscriberClient as _SC
        from google.oauth2.service_account import Credentials as _Creds

        # google-auth lacks py.typed; strict mypy flags the call as
        # untyped despite the ignore_missing_imports override.
        # Gate B L1 — pass scopes explicitly so a misconfigured SA file
        # fails fast at connect() time. Mirrors send()'s with_scopes() on
        # the chat.bot scope; google-cloud-pubsub would otherwise add the
        # pubsub scope implicitly without surfacing missing IAM grants.
        creds = _Creds.from_service_account_file(  # type: ignore[no-untyped-call]
            self._credentials_path,
            scopes=["https://www.googleapis.com/auth/pubsub"],
        )
        if not _grpc_cannot_use_the_proxy() or os.environ.get("PUBSUB_EMULATOR_HOST"):
            return _SC(credentials=creds)
        if not self._warned_about_the_proxy:
            self._warned_about_the_proxy = True
            logger.warning(_GRPC_PROXY_CANNOT_BE_USED)
        return _SC(transport=_transport_without_a_proxy(creds))

    def _on_message(self, message: Message) -> None:
        """Callback invoked by SubscriberClient for each delivered message.

        Parses the message ``data`` as UTF-8 JSON; on success enqueues
        the resulting dict then acks; on parse failure nacks and returns
        without raising. The ack ordering — append BEFORE ack — guarantees
        that a queue-append failure leaves the message unacked so Pub/Sub
        re-delivers it.
        """
        try:
            payload = json.loads(message.data.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            message.nack()
            return
        if not isinstance(payload, dict):
            message.nack()
            return
        try:
            self._queue.append(payload)
        except Exception:  # noqa: BLE001 — defensive: nack on enqueue failure
            # Only ordinary enqueue failures become a nack. Base-tier
            # signals propagate so a shutdown is not mistaken for a
            # delivery failure.
            message.nack()
            return
        message.ack()
        # Gate B M4 — record a successful delivery so the next streaming-pull
        # failure resets the consecutive-failure counter.
        self._success_since_last_failure = True


__all__ = ["GoogleChatPubSubChannel"]
