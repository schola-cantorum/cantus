"""What a crash inside the client prints, and the status that `cantus tui` ends with (T-0054, T-0085).

Every case runs in a process of its own, with a width of 200 columns. The numbers are the rows of
``reports/T-0054/test-plan.md``, and of ``reports/T-0085/test-plan.md`` where a test says so. Its other rows are
in ``test_crash_report.py``.
"""

from __future__ import annotations

import os
import subprocess
import sys
from collections.abc import Iterator
from concurrent.futures import Future, ThreadPoolExecutor
from dataclasses import asdict, dataclass, field
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from secrets import token_hex
from threading import Thread

import pytest

pytest.importorskip("textual")

from tests.tui.leaks import ALL_MODES, MODES, VARIABLES, Secrets

ROOT = Path(__file__).resolve().parents[2]


class Answers(BaseHTTPRequestHandler):
    """A server with one run, and a proxy that answers by itself."""

    def do_GET(self) -> None:
        body = b'{"sessions": [{"id": "r0"}]}'
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args: object) -> None:
        pass


@pytest.fixture(scope="module")
def port() -> Iterator[int]:
    with ThreadingHTTPServer(("127.0.0.1", 0), Answers) as server:
        Thread(target=server.serve_forever, daemon=True).start()
        yield server.server_address[1]
        server.shutdown()


@pytest.fixture(scope="module")
def tls_port(tmp_path_factory: pytest.TempPathFactory) -> Iterator[tuple[int, str]]:
    """The same server behind TLS, and the certificate to trust."""
    from tests.tui import loopback  # needs the package cryptography

    public, context = loopback.certificate(tmp_path_factory.mktemp("tls"))
    with ThreadingHTTPServer(("127.0.0.1", 0), Answers) as server:
        server.socket = context.wrap_socket(server.socket, server_side=True)
        Thread(target=server.serve_forever, daemon=True).start()
        yield server.server_address[1], str(public)
        server.shutdown()


@dataclass
class Ended:
    status: int
    out: str
    err: str
    secrets: Secrets = field(repr=False)

    @property
    def found(self) -> set[str]:
        return self.secrets.found(self.out + self.err)


@pytest.fixture(scope="module")
def pool() -> Iterator[ThreadPoolExecutor]:
    with ThreadPoolExecutor(min(os.cpu_count() or 4, 8)) as threads:
        yield threads


# In front of every program: it goes on as soon as the app has crashed, or after 30 seconds.
CRASHED = """
import asyncio
async def crashed(app):
    for _ in range(600):
        if app.return_code:
            return
        await asyncio.sleep(0.05)
"""


def run(program: str, *arguments: str, secrets: Secrets, **environment: str) -> Ended:
    """Run a program; it finds the secrets in the environment, and none in its own source."""
    clean = {k: v for k, v in os.environ.items() if not k.lower().endswith("_proxy") and not k.startswith(("CANTUS_", "TEXTUAL", "FORCE_COLOR", "TTY_"))}
    told = {f"PROBE_{k.upper()}": "/".join(v) if k == "halves" else v for k, v in asdict(secrets).items()}
    tokens = dict.fromkeys(VARIABLES.values(), secrets.token)
    done = subprocess.run(
        [sys.executable, "-c", CRASHED + program, *arguments],
        cwd=ROOT, capture_output=True, text=True, timeout=60,
        env={**clean, **told, **tokens, "COLUMNS": "200", **environment},
    )  # fmt: skip
    return Ended(done.returncode, done.stdout, done.stderr, secrets)


CRASH = """
import os, ssl, sys
import pytest
from rich.console import Console
from textual.app import App
from cantus.tui._text import NO_MASK
from cantus.tui.app import CantusTUI, _over
from cantus.tui.client import IntrospectionClient
from tests.tui.leaks import Secrets
from tests.tui.test_no_secret import BUILDING, break_point, carrying, plain, raises, switched_off
url, mode, point = sys.argv[1:]
secrets = Secrets(os.environ["PROBE_TOKEN"], os.environ["PROBE_USER"], tuple(os.environ["PROBE_HALVES"].split("/")))
error = (carrying if "PROBE_CARRYING" in os.environ else plain)(secrets)
patch = pytest.MonkeyPatch()
if "PROBE_CONTROL" in os.environ:
    switched_off(patch)
if "PROBE_UNMASKED" in os.environ:
    patch.setattr(CantusTUI, "_mask", lambda self: NO_MASK)
if point in BUILDING:
    BUILDING[point](patch, error)
async def idle(app):  # so that it is always the same request that fails
    while not app.return_code and not (app._refreshing and _over(app._refreshing) and _over(app._tracing)):
        await asyncio.sleep(0.02)
async def crash(pilot):
    if point not in BUILDING and point != "-":
        await idle(pilot.app)
    if point in ("do_handshake", "write", "read"):
        patch.setattr(ssl.SSLObject, point, raises(error))
    elif point not in BUILDING and point != "-":
        break_point(patch, point, error)
    if point not in BUILDING and point != "-":
        await pilot.press("r")
    await crashed(pilot.app)
    pilot.app.exit()
if "PROBE_GIVEN" in os.environ:
    app = CantusTUI(client=IntrospectionClient(url, auth_mode=mode, allow_token_over_http=True), poll_interval=60)
else:
    app = CantusTUI(url=url, auth_mode=mode, poll_interval=60, allow_token_over_http=True)
if "PROBE_TEXTUAL" in os.environ:  # as if the app had no report of its own
    CantusTUI._fatal_error = App._fatal_error
    app.error_console = Console(stderr=True, markup=False, highlight=False)
app.run(headless=True, auto_pilot=crash)
print(app.return_code)
"""

# The places are those of rows 1 and 2; "-" is a crash that nobody has to make.
CRASHES = [(point, mode) for point in ("connecting", "sending", "the body", "the JSON", "-") for mode in ALL_MODES]
CRASHES += [(point, "api-key") for point in ("token", "certificates", "http", "proxy", "CONNECT", "the head", "closing")]
CRASHES += [(point, "api-key") for point in ("the HTTP client", "do_handshake", "write", "read")]
POINTS = list(dict(CRASHES))
BUILT = ("token", "certificates", "http", "proxy")  # places in the constructor
CANARY = "c4n" + token_hex(6)  # in the path of the URL, which the client's ``repr`` shows


class Crashes:
    """Runs a crash when a test asks for it, or the usual ones at once before; a test takes its own."""

    def __init__(self, pool: ThreadPoolExecutor, port: int, tls: tuple[int, str], whole: bool) -> None:
        self.pool, self.port, self.tls = pool, port, tls
        # The two of a pair have nothing in common: not the token, nor the login of the URL or of the proxy.
        self.two = Secrets(token="~"), Secrets(token=token_hex(12) + "+/='\"\\.~")
        self.usual = {case: pool.submit(self.crash, *case) for case in CRASHES if whole}
        self.pairs = {point: self.start_pair(point) for point in POINTS if whole}
        self.gave = {p: pool.submit(self.crash, p, "api-key", PROBE_GIVEN="1") for p in POINTS if whole and p not in BUILT}

    def start_pair(self, point: str, **more: str) -> list[Future[Ended]]:
        """The exception of the library carries the token and the logins."""
        more["PROBE_CARRYING"] = "1"
        return [self.pool.submit(self.crash, point, "api-key", secrets, **more) for secrets in self.two]

    def pair(self, point: str, **more: str) -> list[Ended]:
        started = self.pairs.get(point) if not more else None
        return [ended.result() for ended in started or self.start_pair(point, **more)]

    def given(self, point: str) -> Ended:
        return self.gave[point].result() if self.gave else self.crash(point, "api-key", PROBE_GIVEN="1")

    def one(self, point: str, mode: str) -> Ended:
        return self.usual[point, mode].result() if self.usual else self.crash(point, mode)

    def crash(self, point: str, mode: str, secrets: Secrets | None = None, **more: str) -> Ended:
        secrets = secrets or Secrets()
        proxy = f"http://{secrets.login}@127.0.0.1:{99999 if point == '-' else self.port}"
        login = f"{secrets.login}@" if mode != "bearer" else ""  # beside a bearer token it is refused (T-0087)
        url = f"http://{login}server.invalid/{CANARY}"
        settings = {"HTTP_PROXY": proxy, "HTTPS_PROXY": proxy}
        if point == "the JSON":
            url, settings = f"http://{login}127.0.0.1:{self.port}/{CANARY}", {}
        elif point == "CONNECT":
            url = f"https://{login}server.invalid/{CANARY}"
        elif point in ("do_handshake", "write", "read"):
            url, settings = f"https://{login}localhost:{self.tls[0]}/{CANARY}", {"SSL_CERT_FILE": self.tls[1]}
        return run(CRASH, url, mode, point, secrets=secrets, **settings, **more)


@pytest.fixture(scope="module")
def crashes(request: pytest.FixtureRequest, pool: ThreadPoolExecutor, port: int, tls_port: tuple[int, str]) -> Crashes:
    whole = sum(item.fspath == request.fspath for item in request.session.items) > 20
    return Crashes(pool, port, tls_port, whole)


def meant(point: str, carrying: bool = False) -> str:
    """The error of this case. Without it a report could be about something else, such as a refusal."""
    return "OverflowError at " if point == "-" else "LookupError at " if carrying else "MemoryError at "


def assert_a_report(ended: Ended, point: str) -> None:
    assert ended.found == set()
    assert ended.out.split() == ["1"], ended.err[-2000:]
    assert "Traceback" in ended.err and "cantus/tui/client.py" in ended.err
    assert meant(point) in ended.err.replace("\n", " ")
    for part in (CANARY, "server.invalid", "127.0.0.1", "localhost"):
        assert part not in ended.err, "a variable, or the URL"


@pytest.mark.parametrize(("point", "mode"), CRASHES)
def test_a_crash_prints_its_traceback_without_a_variable(point: str, mode: str, crashes: Crashes) -> None:
    """T-0085, row 9. ``app.run()`` has eager tasks where Python has them, as in a terminal."""
    assert_a_report(crashes.one(point, mode), point)


@pytest.mark.parametrize("point", [point for point in POINTS if point not in BUILT])
def test_so_does_one_with_a_client_that_was_given(point: str, crashes: Crashes) -> None:
    """T-0085, row 9: as `cantus tui` does it. What fails while a client is made cannot be given."""
    assert_a_report(crashes.given(point), point)


def test_textuals_own_report_would_show_the_url(crashes: Crashes) -> None:
    """The control of T-0085, row 9: the variable `self` of the client."""
    ended = crashes.crash("sending", "api-key", PROBE_TEXTUAL="1")
    assert CANARY in ended.err and "MemoryError at " in ended.err.replace("\n", " ")


@pytest.mark.parametrize("point", POINTS)
def test_the_report_does_not_depend_on_any_secret(point: str, crashes: Crashes) -> None:
    """T-0085, row 10: byte for byte the same with another token, of 1 and of 32 characters, and other logins,
    although the exception of the library carries them."""
    one, other = crashes.pair(point)
    assert one.err == other.err
    assert "Traceback" in one.err and meant(point, carrying=True) in one.err.replace("\n", " ")


def test_without_the_replacement_it_does(crashes: Crashes) -> None:
    """The control of T-0085, row 10: the same exception, let out by the client. The report still masks the token then
    (T-0088), but no login and not a token of one character."""
    one, other = crashes.pair("sending", PROBE_CONTROL="1", PROBE_UNMASKED="1")
    assert one.err != other.err and other.found >= {"token", "user", "password"}
    assert other.out.split() == ["1"]
    one, other = crashes.pair("sending", PROBE_CONTROL="1")
    assert one.err != other.err and other.found == {"user", "password"} and "***" in other.err


BAD_TOKEN = """
import os, sys
from cantus.tui.app import CantusTUI
url, mode, variable = sys.argv[1:]
first, second = os.environ["PROBE_HALVES"].split("/")
bad = os.environ["PROBE_FORM"].encode().decode("unicode_escape").format(first, second)
os.environ[variable] = bad
async def wait(pilot):
    await crashed(pilot.app)
    pilot.app.exit()
app = CantusTUI(url=url, auth_mode=mode)
app.run(headless=True, auto_pilot=wait)
print(app.return_code)
"""
FORMS = {"not ASCII": r"{0}\u5929{1}", "a line break at the end": r"{0}{1}\n", "a space at the end": "{0}{1} "}
BAD_TOKENS = [(form, mode) for form in FORMS for mode in MODES]


@pytest.fixture(scope="module")
def bad_tokens(pool: ThreadPoolExecutor, port: int) -> dict[tuple[str, str], Future[Ended]]:
    def crash(form: str, mode: str) -> Ended:
        url = f"http://127.0.0.1:{port}"
        return run(BAD_TOKEN, url, mode, VARIABLES[mode], secrets=Secrets(), PROBE_FORM=FORMS[form])

    return {case: pool.submit(crash, *case) for case in BAD_TOKENS}


@pytest.mark.parametrize(("form", "mode"), BAD_TOKENS)
def test_the_app_ends_with_the_reason_when_the_token_cannot_be_sent(
    form: str, mode: str, bad_tokens: dict[tuple[str, str], Future[Ended]]
) -> None:
    """Row 5, for `CantusTUI` itself: the command says it in one line, before the app begins."""
    ended = bad_tokens[form, mode].result()
    assert ended.found == set()
    assert ended.out.split() == ["1"], ended.err[-2000:]
    assert "Traceback" in ended.err and "cantus/tui/client.py" in ended.err
    said = f"ValueError: {VARIABLES[mode]} holds a character that cannot be sent in an HTTP header"
    assert said in " ".join(ended.err.split())


COMMAND = """
import sys
import httpx
import pytest
from cantus.cli import main
from cantus.tui import run_tui
from cantus.tui.app import CantusTUI
how, what, url, mode = sys.argv[1:]
patch, real_run = pytest.MonkeyPatch(), CantusTUI.run
send, load = httpx.AsyncHTTPTransport.handle_async_request, httpx.create_ssl_context
loaded = []
async def fails(self, request):
    if {"refresh": "/", "health": "/health", "trace": "/workflows/"}[what] in request.url.path:
        raise MemoryError
    return await send(self, request)
def certificates():
    loaded.append(1)
    if what == "always" or len(loaded) == 1:
        raise MemoryError
    return load()
async def use(pilot):
    await pilot.pause(0.5)
    if what in ("refresh", "health", "trace"):
        patch.setattr(httpx.AsyncHTTPTransport, "handle_async_request", fails)
        await pilot.press("r")
    if what not in ("q", "once", "past a proxy"):
        await crashed(pilot.app)  # as above
    await pilot.press("q")
def crash(self):
    raise MemoryError
def run(self):
    print("the app began")
    real_run(self, headless=True, auto_pilot=use)
CantusTUI.run = run
if what in ("always", "once"):
    httpx.create_ssl_context = certificates
if what == "own code":
    CantusTUI._set_status = crash
allowed = {"proxy port": True, "bool": "False"}.get(what, False)
if how == "run_tui":
    returned = run_tui(url, auth_mode=mode, allow_token_over_http=allowed)
else:
    returned = main(["tui", "--url", url, "--auth-mode", mode, *["--allow-token-over-http"][:allowed]])
print("returned", returned)
sys.exit(returned)
"""

# what fails: (url, settings), with {login} and {port}.
REASONS = {
    "token": ("http://127.0.0.1:{port}", {"CANTUS_SERVE_API_KEY": "tok\u5929"}, "CANTUS_SERVE_API_KEY holds a character that cannot be sent in an HTTP header"),
    "bearer token": ("http://127.0.0.1:{port}", {"CANTUS_SERVE_BEARER_TOKEN": "tok\n"}, "CANTUS_SERVE_BEARER_TOKEN holds a character that cannot be sent in an HTTP header"),
    "url": ("http://{login}@localhost:abc", {}, "--url is not an address that can be used; check the host and the port"),
    "proxy": ("https://server.invalid", {"HTTP_PROXY": "http://{login}@127.0.0.1:abc"}, "the proxy settings cannot be used; check HTTP_PROXY, HTTPS_PROXY, ALL_PROXY and NO_PROXY, also in lower case, and the proxy settings of the system"),
    "certificates": ("http://127.0.0.1:{port}", {"SSL_CERT_FILE": __file__}, "the certificates cannot be loaded; check SSL_CERT_FILE and SSL_CERT_DIR"),
    "plain": ("http://server.invalid:{port}", {}, "a token is not sent over http:// to another computer, because others on the way can read it; for a server on this computer use http://127.0.0.1 and its port, else https://, or accept that with --allow-token-over-http (in Python: allow_token_over_http=True)"),
    "scheme": ("ws://127.0.0.1:{port}", {}, "--url has to begin with http:// or https:// when a token is used"),
    "login": ("http://{login}@127.0.0.1:{port}", {}, "--url holds a user name or password, which is sent in the same header as the bearer token and would replace it; take it out of the address, or use api-key at the server and here"),
}  # fmt: skip
# Only Python can make these mistakes: the command takes no other mode, and its option has no value.
IN_PYTHON = {
    "mode": 'auth_mode has to be "none", "bearer" or "api-key"',
    "bool": "allow_token_over_http has to be True or False",
}
BEARER = ("bearer token", "login")
CRASHING = ["refresh", "health", "trace", "own code", "always", "proxy port"]
COMMANDS = [(what, how) for what in [*REASONS, *CRASHING, "once", "q", "past a proxy"] for how in ("run_tui", "main")]
COMMANDS += [(what, "run_tui") for what in IN_PYTHON]


@pytest.fixture(scope="module")
def commands(pool: ThreadPoolExecutor, port: int) -> dict[tuple[str, str], Future[Ended]]:
    def command(what: str, how: str) -> Ended:
        secrets = Secrets()
        url, settings, _ = REASONS.get(what, ("http://{login}@127.0.0.1:{port}", {}, ""))
        if what == "proxy port":
            url, settings = "http://server.invalid", {"HTTP_PROXY": "http://{login}@127.0.0.1:99999"}
        if what == "past a proxy":  # that cannot be used; the server is on this computer (T-0086, row 3)
            settings = REASONS["proxy"][1]
        fill = {"login": secrets.login, "port": port}
        filled = {name: value.format(**fill) for name, value in settings.items()}
        mode = "bearer" if what in BEARER else "Bearer" if what == "mode" else "api-key"
        return run(COMMAND, how, what, url.format(**fill), mode, secrets=secrets, **filled)

    return {case: pool.submit(command, *case) for case in COMMANDS}


Commands = dict[tuple[str, str], "Future[Ended]"]


@pytest.mark.parametrize(
    ("what", "how"), [case for case in COMMANDS if case[0] in REASONS or case[0] in IN_PYTHON]
)
def test_a_setting_that_cannot_be_used_is_one_line(what: str, how: str, commands: Commands) -> None:
    """Rows 12 and 15, and T-0087, row 12: before anything is drawn. ``main()`` returns its status, ``run_tui`` ends
    the program."""
    ended = commands[what, how].result()
    assert ended.err == f"cantus tui: error: {IN_PYTHON.get(what) or REASONS[what][2]}\n"
    assert ended.out == ("returned 1\n" if how == "main" else "")
    assert ended.status == 1


REFUSED = """
import sys
from cantus.tui.app import CantusTUI
url, mode, allowed = sys.argv[1:]
async def wait(pilot):
    await crashed(pilot.app)
    pilot.app.exit()
app = CantusTUI(url=url, auth_mode=mode, allow_token_over_http=allowed or False)
app.run(headless=True, auto_pilot=wait)
print(app.return_code)
"""


@pytest.mark.parametrize("what", ["plain", "scheme", "login", *IN_PYTHON])
def test_an_app_that_makes_its_own_client_ends_with_a_report(what: str, port: int) -> None:
    """T-0087, row 12: ``CantusTUI`` itself, and nothing of the URL in it but the address of the advice."""
    secrets, reason = Secrets(), IN_PYTHON.get(what) or REASONS[what][2].removeprefix("--")
    url = REASONS.get(what, REASONS["token"])[0].format(login=secrets.login, port=port)
    mode = "bearer" if what in BEARER else "Bearer" if what == "mode" else "api-key"
    ended = run(REFUSED, url, mode, "False" if what == "bool" else "", secrets=secrets)
    assert ended.found == set()
    assert ended.out.split() == ["1"], ended.err[-2000:]
    assert "Traceback" in ended.err and f"ValueError: {reason}" in " ".join(ended.err.split())
    assert "server.invalid" not in ended.err and str(port) not in ended.err


@pytest.mark.parametrize("how", ["run_tui", "main"])
@pytest.mark.parametrize("what", CRASHING)
def test_a_crash_ends_with_a_failing_status(what: str, how: str, commands: Commands) -> None:
    """Rows 13, 13b and 15. "always": the certificates cannot be loaded, for a reason nobody foresaw."""
    ended = commands[what, how].result()
    assert ended.found == set()
    assert ended.status == 1
    assert ended.out == "the app began\n" + ("returned 1\n" if how == "main" else ""), ended.err[-2000:]
    assert "Traceback" in ended.err and ("OverflowError" if what == "proxy port" else "MemoryError") in ended.err
    assert "cantus/tui/client.py" in ended.err or what == "own code"


@pytest.mark.parametrize("how", ["run_tui", "main"])
@pytest.mark.parametrize("what", ["q", "once", "past a proxy"])
def test_leaving_ends_with_status_0(what: str, how: str, commands: Commands) -> None:
    """Rows 14 and 13b. "once": what fails when the client is made does not fail again."""
    ended = commands[what, how].result()
    assert (ended.status, ended.err) == (0, "")
    assert ended.out == f"the app began\nreturned {None if how == 'run_tui' else 0}\n"


NO_HOST = """
import socket, sys
import httpx
from cantus.cli import main
from cantus.tui.app import CantusTUI
from cantus.tui.widgets import HealthPane
url, *flag = sys.argv[1:]
asked, real_run = [], CantusTUI.run
def noted(owner, name):
    real = getattr(owner, name)
    def asks(*args, **more):
        asked.append(name)
        return real(*args, **more)
    setattr(owner, name, asks)
async def look(pilot):
    drawn = ""
    for _ in range(600):
        drawn = pilot.app.query_one(HealthPane).visual.plain
        if "down" in drawn:
            break
        await pilot.pause(0.05)
    print(drawn)
    await pilot.press("q")
def run(self):
    real_run(self, headless=True, auto_pilot=look)
CantusTUI.run = run
noted(socket, "getaddrinfo")
noted(httpx._utils, "getproxies")
noted(socket.socket, "connect")
noted(socket.socket, "connect_ex")
status = main(["tui", "--url", url, "--auth-mode", "bearer", *flag])
print("asked", asked)
sys.exit(status)
"""


@pytest.mark.parametrize("flag", [[], ["--allow-token-over-http"]], ids=["", "allowed"])
def test_an_address_with_one_slash_shows_a_server_that_is_down(flag: list[str], port: int) -> None:
    """T-0087, row 7: the page explains it, because the address has no host then. Nobody is asked anything."""
    settings = dict.fromkeys(("HTTP_PROXY", "ALL_PROXY"), f"http://127.0.0.1:{port}")
    ended = run(NO_HOST, "http:/127.0.0.1:8765", *flag, secrets=Secrets(), **settings)
    assert (ended.status, ended.err) == (0, ""), ended.err[-2000:]
    assert "— down (server unreachable)" in ended.out.splitlines()[0]
    assert ended.out.splitlines()[-1] == "asked []"


ELSEWHERE = """
import sys
from cantus.tui.app import CantusTUI
url, where = sys.argv[1:]
class Breaks(CantusTUI):
    armed = False  # Textual calls the ``on_mount`` of every class, so "the first refresh" is no good mark
    async def on_mount(self):
        await super().on_mount()
        if where == "on_mount":
            raise MemoryError
    def _start_refresh(self):
        if self.armed:
            raise MemoryError
        super()._start_refresh()
    def _unwanted(self):
        if where == "between two answers":
            raise MemoryError
        return super()._unwanted()
async def use(pilot):
    await pilot.pause(0.5)
    pilot.app.armed = where == "a key"
    await pilot.press("r")
    await crashed(pilot.app)
    pilot.app.exit()
app = Breaks(url=url, poll_interval=60)
app.run(headless=True, auto_pilot=use)
print(app.return_code)
"""


@pytest.mark.parametrize("where", ["on_mount", "a key", "between two answers"])
def test_a_crash_of_the_app_does_not_show_the_login_of_the_url(where: str) -> None:
    """Row 6c. Without `http://` the user name stands where httpx looks for the scheme."""
    secrets = Secrets()
    ended = run(ELSEWHERE, f"{secrets.login}@127.0.0.1:9", where, secrets=secrets)
    assert ended.found == set()
    assert ended.out.split() == ["1"] and "MemoryError" in ended.err
    frame = {"on_mount": "on_mount", "a key": "action_refresh", "between two answers": "_unwanted"}
    assert frame[where] in ended.err


ODD_ANSWER = """
from cantus.tui.app import CantusTUI
from cantus.tui.client import FetchResult
class Client:
    async def snapshot(self):
        data = []
        for _ in range(3000):
            data = [data]
        return FetchResult(ok=True, data={"sessions": data}, status=200)
    async def health(self):
        raise MemoryError
    async def aclose(self):
        pass
app = CantusTUI(client=Client())
app.run(headless=True)
print(app.return_code)
"""


def test_an_answer_that_cannot_be_printed_does_not_keep_a_crash_from_ending_the_app() -> None:
    """Stage 7, S1. From Python 3.12 on a server can nest its JSON like this, and Rich cannot draw it.

    The report has no variables, so nothing in it draws the answer.
    """
    try:
        ended = run(ODD_ANSWER, secrets=Secrets())
    except subprocess.TimeoutExpired:
        pytest.fail("the app did not end", pytrace=False)
    assert ended.out.split() == ["1"]
    assert "Traceback" in ended.err and "MemoryError" in ended.err
