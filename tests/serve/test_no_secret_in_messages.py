"""What `cantus serve` and its channels print or raise holds no password of a proxy and no token (T-0076).

Every secret is made up for the run. Nothing leaves the machine: a proxy address that cannot be used
stops the server before it connects, and the other tests talk to a server on loopback.
"""

from __future__ import annotations

import base64
import contextlib
import http.server
import os
import secrets
import socket
import subprocess
import sys
import threading
from pathlib import Path

import pytest

pytest.importorskip("fastapi")
httpx = pytest.importorskip("httpx")

_ROOT = Path(__file__).resolve().parents[2]
_PROXY_LINE = (
    "the proxy settings cannot be used; check HTTP_PROXY, HTTPS_PROXY, ALL_PROXY and NO_PROXY, "
    "also in lower case, and the proxy settings of the system"
)
_CERTIFICATE_LINE = "the certificates cannot be loaded; check SSL_CERT_FILE and SSL_CERT_DIR"

_REGISTRY = """
import sys
if {no_socksio}:
    sys.modules["socksio"] = None
from cantus import Registry
registry = Registry()
"""


@pytest.fixture(autouse=True)
def _no_proxy_from_outside(monkeypatch):
    """The computer that runs the tests can have proxy settings of its own."""
    for name in list(os.environ):
        if name.lower().endswith("_proxy") or name in ("SSL_CERT_FILE", "SSL_CERT_DIR"):
            monkeypatch.delenv(name)


def _run(folder, code, env, *, no_socksio=False):
    """Runs a program in a process of its own; returns its status and its whole output."""
    (folder / "made_up.py").write_text(_REGISTRY.format(no_socksio=no_socksio))
    done = subprocess.run(
        [sys.executable, "-W", "ignore", "-c", code],
        cwd=folder,
        env={**os.environ, "PYTHONPATH": f"{_ROOT}{os.pathsep}{folder}", **env},
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        timeout=60,
    )
    return done.returncode, done.stdout


def _free_port():
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


_COMMAND = """
import sys
from cantus.cli import main
sys.exit(main(["serve", "--registry-import", "made_up:registry", "--port", sys.argv[1]]))
"""
_UVICORN = """
import sys, uvicorn
from cantus.serve import serve
from made_up import registry
uvicorn.run(serve(registry), port=int(sys.argv[1]))
"""

# variable, address; {user} and {password} are made up for each run
_UNUSABLE = {
    "no-host": ("HTTPS_PROXY", "http://{user}:{password}"),
    "lower-case": ("https_proxy", "http://{user}:{password}"),
    "slash-in-the-password": ("HTTP_PROXY", "http://{user}:x{password}/y@127.0.0.1:9"),
    "socks4": ("ALL_PROXY", "socks4://{user}:{password}@127.0.0.1:9"),
    "socks5-without-socksio": ("ALL_PROXY", "socks5://{user}:{password}@127.0.0.1:9"),
    "port-that-is-no-number": ("HTTPS_PROXY", "http://{user}:{password}@127.0.0.1:abc"),
    "no-proxy-with-a-network": ("NO_PROXY", "fe80::/10"),
}


def _made_up(address):
    user, password = f"us{secrets.token_hex(5)}", f"pw{secrets.token_hex(8)}"
    return address.format(user=user, password=password), (user, password)


def _shown(output, secrets_):
    return [text for text in secrets_ if text in output]


@pytest.mark.parametrize("case", _UNUSABLE)
def test_a_proxy_that_cannot_be_used_stops_the_command_with_one_line(case, tmp_path):
    variable, address = _UNUSABLE[case]
    value, made_up = _made_up(address)

    status, output = _run(
        tmp_path,
        _COMMAND.replace("sys.argv[1]", repr(str(_free_port()))),
        {variable: value},
        no_socksio="socksio" in case,
    )

    assert _shown(output, made_up) == []
    assert output == f"cantus serve: error: {_PROXY_LINE}\n"
    assert status == 1


def test_certificates_that_cannot_be_loaded_stop_the_command_with_one_line(tmp_path):
    """httpx reads the variable; a version that ignores a missing file starts as before."""
    missing = str(tmp_path / "nowhere.pem")
    probe = "import httpx, sys\ntry: httpx.create_ssl_context()\nexcept OSError: sys.exit(5)"
    if _run(tmp_path, probe, {"SSL_CERT_FILE": missing})[0] != 5:
        pytest.skip("this httpx ignores a missing certificate file")

    status, output = _run(
        tmp_path,
        _COMMAND.replace("sys.argv[1]", repr(str(_free_port()))),
        {"SSL_CERT_FILE": missing},
    )

    assert (status, output) == (1, f"cantus serve: error: {_CERTIFICATE_LINE}\n")


@pytest.mark.parametrize("case", ["no-host", "socks4"])
def test_an_application_run_by_uvicorn_names_the_setting_and_no_secret(case, tmp_path):
    variable, address = _UNUSABLE[case]
    value, made_up = _made_up(address)

    status, output = _run(
        tmp_path, _UVICORN.replace("sys.argv[1]", str(_free_port())), {variable: value}
    )

    assert status != 0
    assert _shown(output, made_up) == []
    assert f"RuntimeError: {_PROXY_LINE}" in output
    assert "httpx" not in output.replace(_PROXY_LINE, "")


def test_what_the_client_raises_is_chained_to_nothing(monkeypatch):
    from cantus.serve import _outbound

    value, made_up = _made_up("http://{user}:{password}")
    monkeypatch.setenv("HTTPS_PROXY", value)

    with pytest.raises(RuntimeError) as caught:
        _outbound.http_client()

    assert (caught.value.__cause__, caught.value.__context__) == (None, None)
    assert caught.value.args == (_PROXY_LINE,)


def test_an_unforeseen_error_is_named_by_its_type_only(monkeypatch):
    from cantus.serve import _outbound

    secret = secrets.token_hex(8)

    def fails(**kwargs):
        raise MemoryError(secret)

    monkeypatch.setattr(httpx, "AsyncClient", fails)

    with pytest.raises(RuntimeError) as caught:
        _outbound.http_client()

    assert str(caught.value) == "the HTTP client cannot be built (MemoryError)"
    assert caught.value.__context__ is None


def test_ctrl_c_while_the_client_is_built_passes(monkeypatch):
    from cantus.serve import _outbound

    def interrupted(**kwargs):
        raise KeyboardInterrupt

    monkeypatch.setattr(httpx, "AsyncClient", interrupted)

    with pytest.raises(KeyboardInterrupt):
        _outbound.http_client()


def test_the_server_and_the_tui_say_the_same_sentences():
    from cantus.serve import _outbound

    client = pytest.importorskip("cantus.tui.client")

    assert _outbound.PROXY_SETTINGS == client._NO_PROXY == _PROXY_LINE
    assert _outbound.CERTIFICATES == client._NO_CERTIFICATES == _CERTIFICATE_LINE


# --- a proxy that can be used ------------------------------------------------------------


@contextlib.contextmanager
def _proxy():
    """A proxy on loopback that refuses each connection. Yields its port and the logins it got."""
    logins = []

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_CONNECT(self):
            logins.append(self.headers.get("Proxy-Authorization"))
            self.send_error(502)

        def log_message(self, *args):
            return None

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, args=(0.01,))
    thread.start()
    try:
        yield server.server_port, logins
    finally:
        server.shutdown()
        thread.join()
        server.server_close()


def _login(user, password):
    return "Basic " + base64.b64encode(f"{user}:{password}".encode()).decode()


@pytest.mark.anyio("asyncio")
async def test_the_client_uses_a_right_proxy_with_its_login(monkeypatch):
    from cantus.serve import _outbound

    with _proxy() as (port, logins):
        value, made_up = _made_up(f"http://{{user}}:{{password}}@127.0.0.1:{port}")
        monkeypatch.setenv("HTTPS_PROXY", value)
        async with _outbound.http_client() as client:
            with pytest.raises(httpx.ProxyError):
                await client.post("https://platform.invalid/")

    assert logins == [_login(*made_up)]


@pytest.mark.anyio("asyncio")
async def test_the_discord_bot_uses_a_right_proxy_with_its_login(monkeypatch, caplog):
    websockets = pytest.importorskip("websockets")
    if int(websockets.__version__.split(".")[0]) < 15:
        pytest.skip("websockets before 15 uses no proxy by itself")
    from cantus.serve.channels._realtime import GatewayClient

    client = GatewayClient("wss://gateway.invalid/")

    async def stop(delay):
        await client.stop()

    monkeypatch.setattr(client, "_backoff_sleep", stop)
    with _proxy() as (port, logins):
        value, made_up = _made_up(f"http://{{user}}:{{password}}@127.0.0.1:{port}")
        monkeypatch.setenv("HTTPS_PROXY", value)
        await client.start(bot_token="made-up", intents=0, on_event=lambda event: None)

    assert logins == [_login(*made_up)]
    assert [r.getMessage() for r in caplog.records] == [
        "Discord Gateway unexpected error: InvalidProxyStatus (HTTP 502)"
    ]
