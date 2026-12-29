"""What Google Chat prints or raises holds no address of a proxy (T-0076).

gRPC and `requests` read the proxy settings themselves. Nothing leaves the machine: every
connection is led to a closed port on loopback.
"""

from __future__ import annotations

import json
import logging
import os
import secrets
import subprocess
import sys
import traceback
from pathlib import Path

import pytest

pytest.importorskip("fastapi")
grpc = pytest.importorskip("grpc")
pytest.importorskip("google.cloud.pubsub_v1")

from cryptography.hazmat.primitives import serialization  # noqa: E402
from cryptography.hazmat.primitives.asymmetric import rsa  # noqa: E402
from google.auth.exceptions import RefreshError, TransportError  # noqa: E402
from google.cloud.pubsub_v1 import SubscriberClient  # noqa: E402
from google.pubsub_v1.services.subscriber.transports.grpc import (  # noqa: E402
    SubscriberGrpcTransport,
)

from cantus.serve.channels._googlechat_internals import _AccessTokenCache  # noqa: E402
from cantus.serve.channels.googlechat import GoogleChatPubSubChannel  # noqa: E402

_ROOT = Path(__file__).resolve().parents[3]
_WARNING = (
    "Google Chat: the proxy settings cannot be used, so the connection is made without a proxy; "
    "check grpc_proxy, https_proxy and http_proxy: the address begins with http://"
)


pytestmark = pytest.mark.usefixtures("no_proxy_from_outside")


@pytest.fixture(scope="module")
def account(tmp_path_factory):
    """A service account whose key is made for this run and whose token address is a closed port."""
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    text = key.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption(),
    ).decode()
    path = tmp_path_factory.mktemp("account") / "account.json"
    path.write_text(
        json.dumps(
            {
                "type": "service_account",
                "private_key_id": "made-up",
                "private_key": text,
                "client_email": "made-up@example.invalid",
                "token_uri": "https://127.0.0.1:9/token",
            }
        )
    )
    return str(path)


def _channel(account):
    return GoogleChatPubSubChannel(account, "projects/p/subscriptions/s", "space")


# --- the access token of send() ----------------------------------------------------------


@pytest.mark.anyio("asyncio")
@pytest.mark.parametrize(
    "address",
    [
        "https://{user}:{password}|\\x@127.0.0.1:9",  # in the text of a TransportError
        "http://{user}:{password}\u5929@127.0.0.1:9",  # in the repr of a UnicodeEncodeError
    ],
    ids=["refused-address", "no-latin-1"],
)
async def test_a_failed_token_request_shows_no_part_of_the_proxys_address(
    address, account, monkeypatch
):
    """httpx takes these addresses, so the server starts; `requests` puts them into its error."""
    user, password = f"us{secrets.token_hex(5)}", f"pw{secrets.token_hex(8)}"
    monkeypatch.setenv("HTTPS_PROXY", address.format(user=user, password=password))
    cache = _AccessTokenCache(account)

    with pytest.raises(TransportError) as caught:
        await cache.get_token()

    shown = "".join(traceback.format_exception(caught.value)) + repr(caught.value)
    shown += repr(vars(caught.value))
    assert user not in shown and password not in shown
    assert str(caught.value).startswith("no access token for Google Chat could be fetched (")
    assert (caught.value.__cause__, caught.value.__context__) == (None, None)
    assert cache._credentials is None  # the next call reads the file again, as before


@pytest.mark.anyio("asyncio")
async def test_googles_own_answer_about_the_account_is_passed_on(monkeypatch):
    class Refused:
        token = expiry = None

        def refresh(self, request):
            raise RefreshError("invalid_grant: account not found")

    cache = _AccessTokenCache("not read")
    cache._credentials = Refused()

    with pytest.raises(RefreshError, match="invalid_grant: account not found"):
        await cache.get_token()


# --- the subscriber ----------------------------------------------------------------------

_CONNECT = """
import asyncio, grpc, os, sys
from google.pubsub_v1.services.subscriber.transports.grpc import SubscriberGrpcTransport as T
create = T.create_channel
made = []
def lead_to_loopback(cls, host, **kwargs):
    made.append(create("127.0.0.1:9", **kwargs))
    return made[-1]
T.create_channel = classmethod(lead_to_loopback)
from cantus.serve.channels.googlechat import GoogleChatPubSubChannel
channel = GoogleChatPubSubChannel(sys.argv[1], "projects/p/subscriptions/s", "space")
before = dict(os.environ)
async def main():
    task = asyncio.create_task(channel.connect())
    for _ in range(600):
        if channel._pull_future is not None:
            break
        await asyncio.sleep(0.05)
    else:
        print("NOT SUBSCRIBED", type(channel.last_error).__name__, flush=True)
        os._exit(1)
    # gRPC looks for the proxy before it connects, and the closed port ends the first try.
    failed = asyncio.Event()
    loop = asyncio.get_running_loop()
    def seen(state):
        if state is grpc.ChannelConnectivity.TRANSIENT_FAILURE:
            loop.call_soon_threadsafe(failed.set)
    made[0].subscribe(seen, try_to_connect=True)
    try:
        await asyncio.wait_for(failed.wait(), 20)
    except asyncio.TimeoutError:
        print("DID NOT TRY TO CONNECT", flush=True)
        os._exit(1)
    print("ENVIRONMENT", "changed" if dict(os.environ) != before else "unchanged", flush=True)
    os._exit(0)
asyncio.run(main())
"""


@pytest.mark.parametrize(
    ("variable", "address"),
    [
        ("https_proxy", "110{user}:{password}@127.0.0.1:9"),  # a student number
        ("grpc_proxy", "{user}_x:{password}@127.0.0.1:9"),
        ("https_proxy", "http://{user}:2024#{password}^1@127.0.0.1:9"),  # `#` not written as %23
        ("http_proxy", "http://{user}:{password}@127.0.0.1:9/?"),
    ],
)
def test_grpc_prints_no_address_of_a_proxy(variable, address, account):
    user, password = f"us{secrets.token_hex(5)}", f"pw{secrets.token_hex(8)}"

    done = subprocess.run(
        [sys.executable, "-W", "ignore", "-c", _CONNECT, account],
        env={
            **os.environ,
            "PYTHONPATH": str(_ROOT),
            variable: address.format(user=user, password=password),
        },
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=60,
    )

    assert "ENVIRONMENT unchanged" in done.stdout
    assert user not in done.stdout and password not in done.stdout
    assert done.stdout.count(_WARNING) == 1


@pytest.fixture
def made(monkeypatch):
    """What each channel is made with; the channel itself leads to a closed port."""
    calls = []

    def create_channel(cls, host, **kwargs):
        calls.append((host, kwargs))
        return grpc.insecure_channel("127.0.0.1:9")

    monkeypatch.setattr(SubscriberGrpcTransport, "create_channel", classmethod(create_channel))
    return calls


def _switched_off(made):
    ((_, kwargs),) = made
    return ("grpc.enable_http_proxy", 0) in kwargs["options"]


@pytest.mark.parametrize(
    ("settings", "unusable"),
    [
        ({"grpc_proxy": "student:x@h:9"}, True),
        ({"grpc_proxy": " http://student:x@h:9"}, True),
        ({"grpc_proxy": "//student:x@h:9"}, True),
        ({"grpc_proxy": "https://student:x@h:9"}, True),
        ({"grpc_proxy": "http://"}, True),
        ({"grpc_proxy": "http://student:x@h:abc"}, True),
        ({"grpc_proxy": "http://student:x@h:65536"}, True),
        ({"grpc_proxy": "http://student:x/y@h:9"}, True),
        ({"grpc_proxy": "http://student:2024#x^1@h:9"}, True),
        ({"grpc_proxy": "http://student:2024?x^1@h:9"}, True),
        ({"grpc_proxy": "http://student:2024/x@h"}, True),
        ({"grpc_proxy": "http://student:2024/x/y@h:9"}, True),
        ({"grpc_proxy": "http://student:x@h:9/?"}, True),
        ({"grpc_proxy": "http://student:x@h:9/#a b"}, True),
        ({"grpc_proxy": "student:x@h", "no_proxy": "*"}, True),
        ({"grpc_proxy": "student:x@h", "https_proxy": "http://h:9"}, True),
        ({"grpc_proxy": "http://h:9", "https_proxy": "student:x@h"}, False),
        ({"https_proxy": "http://h:9", "http_proxy": "student:x@h"}, False),
        ({"grpc_proxy": "", "https_proxy": "student:x@h"}, False),
        ({}, False),
        ({"grpc_proxy": "http://student:x@h:9"}, False),
        ({"grpc_proxy": "HTTP://student:x@h"}, False),
        ({"grpc_proxy": "http://h:65535/"}, False),
        ({"grpc_proxy": "http://h:9/a b"}, False),
        # gRPC reads a port with white space around it, as a copied line can have.
        ({"grpc_proxy": "http://student:x@h:9 "}, False),
        ({"grpc_proxy": "http://student:x@h:9\r\n"}, False),
        ({"grpc_proxy": "http://student:x@h: 9\t/"}, False),
        ({"grpc_proxy": "http://student:x@h:+0009"}, False),
        ({"grpc_proxy": "http://student:x@h:9x"}, True),
        ({"grpc_proxy": "http://student:x@h:"}, False),
        # White space in the host, a login where the host should be: gRPC never gets through.
        ({"grpc_proxy": "http://student:x@h\n"}, True),
        ({"grpc_proxy": "http://student:x@h :9"}, True),
        ({"grpc_proxy": "http://student%3Ax"}, True),
        ({"grpc_proxy": "http://[student:x]"}, True),
        ({"grpc_proxy": "http://student:010203"}, True),
        ({"grpc_proxy": "http://student:a%40b%2F@h:9"}, False),
        ({"grpc_proxy": "http://student:x@[fe80::1%25en0]:9"}, False),
        ({"grpc_proxy": "http://h:9", "no_proxy": "pubsub.googleapis.com"}, False),
        ({"grpc_proxy": "student:x@h", "PUBSUB_EMULATOR_HOST": "127.0.0.1:9"}, None),
        ({"grpc_proxy": "http://student:x@[::1]:9"}, False),
        ({"grpc_proxy": 'http://student:a|\\[]"%zz% :<^{@h:9'}, False),
        ({"grpc_proxy": "http://student:a@b@h:9"}, False),
    ],
    ids=lambda value: str(value),
)
def test_only_a_proxy_that_grpc_cannot_use_is_switched_off(
    settings, unusable, account, made, monkeypatch, caplog
):
    for name, value in settings.items():
        monkeypatch.setenv(name, value)

    _channel(account)._build_subscriber().close()

    if unusable is None:  # the library makes the channel to the emulator itself
        assert made == []
    else:
        assert _switched_off(made) is unusable
    lines = [r.getMessage() for r in caplog.records if r.levelno >= logging.WARNING]
    assert lines == ([_WARNING] if unusable else [])


def test_the_channel_without_a_proxy_is_otherwise_the_librarys(account, made, monkeypatch):
    from google.oauth2.service_account import Credentials

    scopes = ["https://www.googleapis.com/auth/pubsub"]
    SubscriberClient(
        credentials=Credentials.from_service_account_file(account, scopes=scopes)
    ).close()
    monkeypatch.setenv("grpc_proxy", "student:x@h")
    subscriber = _channel(account)._build_subscriber()
    subscriber.close()

    (host, library), (own_host, own) = made
    assert isinstance(subscriber, SubscriberClient)
    assert own_host == host
    assert own["options"] == [*library["options"], ("grpc.enable_http_proxy", 0)]
    # Both sign their own token instead of asking Google's server for one.
    assert [c["credentials"]._always_use_jwt_access for c in (library, own)] == [True, True]
    assert own["credentials"].scopes == library["credentials"].scopes == scopes


def test_the_warning_comes_once_for_each_channel(account, made, monkeypatch, caplog):
    monkeypatch.setenv("grpc_proxy", "student:x@h")
    channel = _channel(account)

    for _ in range(3):
        channel._build_subscriber().close()

    assert [r.getMessage() for r in caplog.records] == [_WARNING]
