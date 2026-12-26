"""What `cantus.tui` does for each item of the contract table; run it on 0.7.1 and on a build of the epic.

    <env>/bin/python contract_probe.py        (from an empty folder; loopback only, no real token)

Prints one line for each item. It judges nothing: the table in test-plan.md compares the two outputs.
"""

from __future__ import annotations

import asyncio
import gzip
import hashlib
import json
import os
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from importlib.metadata import version
from pathlib import Path

from textual.app import App
from textual.widgets import DataTable

from cantus.tui import run_tui
from cantus.tui import client as c
from cantus.tui import widgets as w
from cantus.tui.app import CantusTUI
from cantus.tui.client import FetchResult, IntrospectionClient

for name in list(os.environ):
    if name.lower().endswith("_proxy") or name.startswith(("SSL_CERT", "CANTUS_")):
        del os.environ[name]


def say(item: str, *what: object) -> None:
    print(f"{item}: " + " ".join(str(part) for part in what))


class Server(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    mode = "ok"
    ports: list[int] = []
    seen: list[dict[str, str]] = []

    def log_message(self, *args: object) -> None:
        pass

    def do_GET(self) -> None:
        self.ports.append(self.client_address[1])
        self.seen.append(dict(self.headers))
        body, status, headers = json.dumps({"ok": 1}).encode(), 200, {}
        if self.mode == "slow":
            time.sleep(1.5)
        if self.mode == "gzip":
            body, headers = gzip.compress(body), {"Content-Encoding": "gzip"}
        if self.mode in ("large", "large404", "limit"):
            size = 1024 * 1024 + (self.mode != "limit")
            body, status = b'"' + b"x" * (size - 2) + b'"', 404 if self.mode == "large404" else 200
        if self.mode in ("moved", "odd"):
            status, headers = 302, {"Location": "http://elsewhere/" if self.mode == "moved" else "mailto:x"}
        if self.mode == "cookie":
            headers = {"Set-Cookie": "a=b"}
        try:
            self.send_response(status)
            for key, value in {**headers, "Content-Length": str(len(body))}.items():
                self.send_header(key, value)
            self.end_headers()
            if self.mode == "drip":
                for at in range(4):
                    self.wfile.write(body[at : at + 1])
                    self.wfile.flush()
                    time.sleep(0.3)
                self.wfile.write(body[4:])
            else:
                self.wfile.write(body)
        except OSError:
            pass


def short(result: object) -> str:
    text = repr(result)
    return text if len(text) < 150 else text[:80] + f"... ({len(text)})"


async def ask(url: str, mode: str, kind: str = "snapshot", timeout: float = 0.8) -> str:
    Server.mode = mode
    client = IntrospectionClient(url, timeout=timeout)
    try:
        call = client.workflow("r") if kind == "workflow" else getattr(client, kind)()
        return short(await call)
    except Exception as exc:
        return f"raises {type(exc).__name__}: {exc}"[:150]
    finally:
        await client.aclose()


async def client_items(url: str) -> None:
    for mode in ("ok", "slow", "drip", "gzip", "limit", "large", "moved", "odd"):
        say(f"answer {mode}", await ask(url, mode))
    for mode in ("large404", "odd", "slow"):
        say(f"trace {mode}", await ask(url, mode, "workflow"))
    say("refused port", await ask("http://127.0.0.1:9", "ok"))
    say("wrong scheme", await ask("me:pw@127.0.0.1:9", "ok"))
    Server.mode = "cookie"
    Server.ports.clear(), Server.seen.clear()
    client = IntrospectionClient(url)
    for _ in range(3):
        await client.health()
    say("connections for 3 requests", len(set(Server.ports)))
    say("cookie sent back", any("Cookie" in seen for seen in Server.seen))
    say("Accept-Encoding", {seen.get("Accept-Encoding") for seen in Server.seen})
    await client.aclose()
    try:
        say("after aclose", await client.health())
    except Exception as exc:
        say("after aclose", type(exc).__name__)
    os.environ["CANTUS_SERVE_BEARER_TOKEN"] = "first"
    client = IntrospectionClient(url, auth_mode="bearer")
    os.environ["CANTUS_SERVE_BEARER_TOKEN"] = "second"
    await client.health()
    say("token is read", "at each request" if "second" in Server.seen[-1]["Authorization"] else "once")


def constructor_items() -> None:
    def make(label: str, url: str = "http://127.0.0.1:9", **options: object) -> None:
        try:
            say(label, "built", IntrospectionClient(url, **options))  # type: ignore[arg-type]
        except Exception as exc:
            links = [part for part in ("__cause__", "__context__") if getattr(exc, part)]
            say(label, type(exc).__name__, ascii(str(exc))[:130], *links)

    for value in (None, float("inf"), 0, True):
        make(f"timeout={value}", timeout=value)
    for token in ("\u5929", "good ", " good", "a\tb", "good\n"):
        for mode, variable in (("bearer", "CANTUS_SERVE_BEARER_TOKEN"), ("api-key", "CANTUS_SERVE_API_KEY")):
            os.environ[variable] = token
            make(f"token {ascii(token)} {mode}", auth_mode=mode)
            del os.environ[variable]
    for url in ("http://localhost:abc", "http://127.0.0.1:99999", "http://xn--a/", "http://me:pw@127.0.0.1:9"):
        make(f"url {url}", url)
    for name, value in (
        ("HTTP_PROXY", "socks4://127.0.0.1:9"), ("HTTP_PROXY", "socks5://127.0.0.1:9"),
        ("HTTP_PROXY", "http://127.0.0.1:abc"), ("NO_PROXY", "fe80::/10"),
        ("SSL_CERT_FILE", "/nowhere"), ("SSL_CERT_DIR", "/nowhere"),
    ):
        os.environ[name] = value
        make(f"{name}={value}")
        del os.environ[name]


class Canned:
    """Answers at once, or after `wait` seconds; notes what became of each call."""

    def __init__(self, runs: list[str], wait: float = 0.0, wait_trace: float = 0.0) -> None:
        self.runs, self.wait, self.wait_trace = runs, wait, wait_trace
        self.log: list[str] = []

    async def snapshot(self) -> FetchResult:
        self.log.append("snapshot")
        await asyncio.sleep(self.wait)
        return FetchResult(ok=True, status=200, data={"sessions": [{"id": run} for run in self.runs]})

    async def health(self) -> FetchResult:
        return FetchResult(ok=True, data={}, status=200)

    async def workflow(self, run_id: str) -> FetchResult:
        self.log.append(f"trace {run_id}")
        try:
            await asyncio.sleep(self.wait_trace)
        except asyncio.CancelledError:
            self.log.append(f"cancelled {run_id}")
            raise
        return FetchResult(ok=True, data={"steps": [{"index": 0, "summary": f"steps of {run_id}"}]}, status=200)

    async def aclose(self) -> None:
        self.log.append("aclose")


class Watched(CantusTUI):
    """Notes the highlight events and the workers that a subclass sees."""

    events: list[int]
    workers_seen: set[str]

    async def on_data_table_row_highlighted(self, event: DataTable.RowHighlighted) -> None:
        self.events.append(event.cursor_row)  # Textual calls the handler of the base class as well

    def on_worker_state_changed(self, event: object) -> None:
        self.workers_seen.add(event.worker.group)  # type: ignore[attr-defined]


def watched(client: Canned) -> Watched:
    app = Watched(client=client, poll_interval=60)
    app.events, app.workers_seen = [], set()
    return app


async def settle(app: CantusTUI, pilot: object) -> None:
    for _ in range(4):
        await pilot.pause()  # type: ignore[attr-defined]
        await app.workers.wait_for_complete()


async def app_items() -> None:
    client = Canned(["a", "b", "c"])
    app = watched(client)
    async with app.run_test(size=(140, 40)) as pilot:
        await settle(app, pilot)
        table = app.query_one(w.SessionsPane)
        table.move_cursor(row=2)
        await settle(app, pilot)
        app.events.clear(), client.log.clear()
        await app.action_refresh()
        await settle(app, pilot)
        say("one refresh, cursor on row 2: events", app.events, "requests", client.log)
        app.events.clear(), client.log.clear()
        table.move_cursor(column=1)
        await settle(app, pilot)
        say("another column: events", len(app.events), "requests", client.log)
        say("workers a subclass sees", sorted(app.workers_seen))
    client = Canned(["same", "same", "same"])
    app = watched(client)
    async with app.run_test(size=(140, 40)) as pilot:
        await settle(app, pilot)
        table = app.query_one(w.SessionsPane)
        table.move_cursor(row=2)
        await settle(app, pilot)
        await app.action_refresh()
        await settle(app, pilot)
        say("repeated ids, cursor from row 2 to", table.cursor_row)
    client = Canned(["a", "b", "c", "d"], wait_trace=0.6)
    app = watched(client)
    async with app.run_test(size=(140, 40)) as pilot:
        await pilot.pause(0.1)
        table = app.query_one(w.SessionsPane)
        start = time.monotonic()
        for row in (1, 2, 3):
            table.move_cursor(row=row)
            await pilot.pause(0.05)
        say("three moves handled in less than 0.6 s", time.monotonic() - start < 0.6)
        say("Inspector now", ascii(app.query_one(w.InspectorPane).body))
        await pilot.pause(0.8)
        say("calls", client.log)


async def pane_items() -> None:
    class Panes(App[None]):
        def compose(self):  # type: ignore[no-untyped-def]
            yield w.SessionsPane()
            yield w.ToolsPane()
            yield w.PermissionsPane()
            yield w.DataflowPane()
            yield w.InspectorPane()
            yield w.HealthPane()

    app = Panes()
    async with app.run_test(size=(140, 60)) as pilot:
        for kind in (w.SessionsPane, w.ToolsPane, w.PermissionsPane, w.DataflowPane, w.InspectorPane, w.HealthPane):
            pane = app.query_one(kind)
            say(f"{kind.__name__} alone: border", ascii(pane.styles.border_top[0]), "title", ascii(str(pane.border_title)))
        tools = app.query_one(w.ToolsPane)
        tools.border_title = "Mine"
        tools.update_tools([{"name": "x" * 600}], set())
        say("title after an update", ascii(str(tools.border_title)), "cell", len(tools.get_row_at(0)[0].plain))
        tools.update_tools([{"name": "x"}] * 1500, set())
        say("1500 tools: rows", tools.row_count, "title", ascii(str(tools.border_title)))
        sessions = app.query_one(w.SessionsPane)
        sessions.update_sessions([{"id": str(n)} for n in range(1500)])
        sessions.move_cursor(row=1400)
        say("cursor to row 1400 of 1500 sessions", sessions.cursor_row, sessions.current_run_id())
        permissions = app.query_one(w.PermissionsPane)
        permissions.update_permissions({"gated_routes": ["/" + "r" * 99] * 1000})
        say("Permissions of 1000 long routes: characters", len(permissions.body))
        health = app.query_one(w.HealthPane)
        health.update_health(reachable=True, snapshot={"permissions": {"auth_mode": "m" * 50}}, health={"cantus_version": "v" * 50})
        say("Health with long values", ascii(health.body))
        app.query_one(w.InspectorPane).focus()
        await pilot.pause()


async def broken_client() -> None:
    class Broken(Canned):
        async def snapshot(self) -> FetchResult:
            raise KeyError("no answer")

    app = CantusTUI(client=Broken([]))
    try:
        async with app.run_test() as pilot:
            await pilot.pause()
    except Exception as exc:
        say("a client that raises", type(exc).__name__, "error", repr(getattr(exc, "error", None)), "return code", app.return_code)


def build() -> None:
    """Which code this is: `cantus.__version__` is 0.7.1 on both."""
    code = hashlib.sha256()
    for path in sorted(Path(c.__file__).parent.glob("*.py")):
        code.update(path.read_bytes())
    libraries = [f"{name} {version(name)}" for name in ("cantus-agent", "textual", "httpx", "httpcore", "anyio")]
    say("build", "Python", sys.version.split()[0], *libraries, "sha256 of cantus/tui/*.py", code.hexdigest()[:16])


def main() -> None:
    build()
    say("exports", [name for name in ("TIMED_OUT", "TOO_LARGE", "COMPRESSED") if hasattr(c, name)], getattr(w, "LOADING_TEXT", None) and "LOADING_TEXT")
    server = ThreadingHTTPServer(("127.0.0.1", 0), Server)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    constructor_items()
    asyncio.run(client_items(f"http://127.0.0.1:{server.server_port}"))
    asyncio.run(app_items())
    asyncio.run(pane_items())
    steps = [{"index": n, "kind": "k", "type": "t", "summary": "s"} for n in range(1500)]
    say("format_replay of 1500 steps: lines", len(w.format_replay(steps).splitlines()))
    say("format_step of a long summary: characters", len(w.format_step({"summary": "x" * 900})))
    say("format_inspector_header of a long source: characters", len(w.format_inspector_header("r", {"source": "x" * 900})))
    graph = {"nodes": [{"id": n, "label": "L" * 200, "kind": "k"} for n in range(1500)], "edges": [{"source": 0, "target": 1, "label": "e" * 200}]}
    lines = w.format_dataflow(graph).splitlines()
    say("format_dataflow of 1500 nodes: lines", len(lines), "edge line", len(lines[1]))
    asyncio.run(broken_client())
    sys.stdout.flush()
    try:
        say("run_tui with a bad port returns", run_tui("http://127.0.0.1:abc"))
    except SystemExit as stop:
        say("run_tui with a bad port", "SystemExit", stop.code)


if __name__ == "__main__":
    main()
