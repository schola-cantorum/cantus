"""What a crash of the TUI prints, and the status that `cantus tui` ends with (T-0054).

Every case runs in a process of its own, with a width of 200 columns. The numbers are the rows of
``reports/T-0054/test-plan.md``.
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
from threading import Thread

import pytest

from tests.tui.leaks import ALL_MODES, MODES, VARIABLES, Secrets

ROOT = Path(__file__).resolve().parents[2]


class Answers(BaseHTTPRequestHandler):
    """A server that has nothing to show, and a proxy that answers by itself."""

    def do_GET(self) -> None:
        self.send_response(200)
        self.send_header("Content-Length", "2")
        self.end_headers()
        self.wfile.write(b"{}")

    def log_message(self, *args: object) -> None:
        pass


@pytest.fixture(scope="module")
def port() -> Iterator[int]:
    with ThreadingHTTPServer(("127.0.0.1", 0), Answers) as server:
        Thread(target=server.serve_forever, daemon=True).start()
        yield server.server_address[1]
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
    with ThreadPoolExecutor(4) as threads:
        yield threads


def run(program: str, *arguments: str, secrets: Secrets, **environment: str) -> Ended:
    """Run a program; it finds the secrets in the environment, and none in its own source."""
    clean = {k: v for k, v in os.environ.items() if not k.lower().endswith("_proxy") and not k.startswith("CANTUS_")}
    told = {f"PROBE_{k.upper()}": "/".join(v) if k == "halves" else v for k, v in asdict(secrets).items()}
    tokens = dict.fromkeys(["CANTUS_SERVE_BEARER_TOKEN", "CANTUS_SERVE_API_KEY"], secrets.token)
    done = subprocess.run(
        [sys.executable, "-c", program, *arguments],
        cwd=ROOT, capture_output=True, text=True, timeout=60,
        env={**clean, **told, **tokens, "COLUMNS": "200", **environment},
    )  # fmt: skip
    return Ended(done.returncode, done.stdout, done.stderr, secrets)


CRASH = """
import os, sys
import pytest
from cantus.tui.app import CantusTUI
from tests.tui.leaks import Secrets
from tests.tui.test_no_secret import BUILDING, break_point, plain
url, mode, point = sys.argv[1:]
secrets = Secrets(os.environ["PROBE_TOKEN"], os.environ["PROBE_USER"], tuple(os.environ["PROBE_HALVES"].split("/")))
patch = pytest.MonkeyPatch()
if point in BUILDING:
    BUILDING[point](patch, plain(secrets))
async def crash(pilot):
    await pilot.pause(0.3)
    if point not in BUILDING and point != "-":
        break_point(patch, point, plain(secrets))
        await pilot.press("r")
    await pilot.pause(2)
    pilot.app.exit()
app = CantusTUI(url=url, auth_mode=mode)
app.run(headless=True, auto_pilot=crash)
print(app.return_code)
"""

# The places are those of rows 1 and 2; "-" is a crash that nobody has to make.
CRASHES = [(point, mode) for point in ("sending", "-") for mode in ALL_MODES]
CRASHES += [(point, "api-key") for point in ("token", "certificates", "http", "the head", "the JSON")]


@pytest.fixture(scope="module")
def crashes(pool: ThreadPoolExecutor, port: int) -> dict[tuple[str, str], Future[Ended]]:
    def crash(point: str, mode: str) -> Ended:
        secrets = Secrets()
        proxy = f"http://{secrets.login}@127.0.0.1:{99999 if point == '-' else port}"
        url = "http://server.invalid" if point != "the JSON" else f"http://{secrets.login}@127.0.0.1:{port}"
        settings = {} if point == "the JSON" else {"HTTP_PROXY": proxy}
        return run(CRASH, url, mode, point, secrets=secrets, **settings)

    return {case: pool.submit(crash, *case) for case in CRASHES}


@pytest.mark.parametrize(("point", "mode"), CRASHES)
def test_a_crash_prints_its_traceback_without_a_secret(
    point: str, mode: str, crashes: dict[tuple[str, str], Future[Ended]]
) -> None:
    """Row 5. ``app.run()`` has eager tasks where Python has them, as in a terminal."""
    ended = crashes[point, mode].result()
    assert ended.found == set()
    assert ended.out.split() == ["1"], ended.err[-2000:]
    assert "Traceback" in ended.err
    assert "cantus/tui/client.py" in ended.err and "self = IntrospectionClient(url=" in ended.err, "with its variables"
    assert ("OverflowError at " if point == "-" else "MemoryError at ") in ended.err.replace("\n", " ")


BAD_TOKEN = """
import os, sys
from cantus.tui.app import CantusTUI
url, mode, variable, when = sys.argv[1:]
good = os.environ[variable]
first, second = os.environ["PROBE_HALVES"].split("/")
bad = os.environ["PROBE_FORM"].encode().decode("unicode_escape").format(first, second)
os.environ[variable] = bad if when == "at the start" else good
async def refresh(pilot):
    await pilot.pause(0.3)
    os.environ[variable] = bad
    await pilot.press("r")
    await pilot.pause(1)
    pilot.app.exit()
app = CantusTUI(url=url, auth_mode=mode)
app.run(headless=True, auto_pilot=refresh)
print(app.return_code)
"""
FORMS = {"not ASCII": r"{0}\u5929{1}", "a line break at the end": r"{0}{1}\n", "a space at the end": "{0}{1} "}
BAD_TOKENS = [(form, when, mode) for form in FORMS for when in ("at the start", "later") for mode in MODES]


@pytest.fixture(scope="module")
def bad_tokens(pool: ThreadPoolExecutor, port: int) -> dict[tuple[str, str, str], Future[Ended]]:
    def crash(form: str, when: str, mode: str) -> Ended:
        url = f"http://127.0.0.1:{port}"
        return run(BAD_TOKEN, url, mode, VARIABLES[mode], when, secrets=Secrets(), PROBE_FORM=FORMS[form])

    return {case: pool.submit(crash, *case) for case in BAD_TOKENS}


@pytest.mark.parametrize(("form", "when", "mode"), BAD_TOKENS)
def test_the_app_ends_with_the_reason_when_the_token_cannot_be_sent(
    form: str, when: str, mode: str, bad_tokens: dict[tuple[str, str, str], Future[Ended]]
) -> None:
    """Row 5, for `CantusTUI` itself: the command says it in one line, before the app begins."""
    ended = bad_tokens[form, when, mode].result()
    assert ended.found == set()
    assert ended.out.split() == ["1"], ended.err[-2000:]
    assert "Traceback" in ended.err and "cantus/tui/client.py" in ended.err
    said = f"ValueError: {VARIABLES[mode]} holds a character that cannot be sent in an HTTP header"
    assert said in " ".join(ended.err.split())
