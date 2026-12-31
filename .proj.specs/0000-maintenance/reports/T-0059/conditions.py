"""OQ-026: what the reopening conditions look like on this checkout. Run from the repository root.

Part 1 asks the code. Part 2 lists the places in the pages that a person then judges; it decides nothing.
"""

import inspect
import logging
import os
import pathlib
import re
import warnings

from starlette.testclient import TestClient

from cantus import JsonLinesPersistence, Registry, register_tool
from cantus.config import Settings
from cantus.serve import _guard, serve

for name in [n for n in os.environ if n.startswith("CANTUS_SERVE_")]:
    del os.environ[name]
warnings.simplefilter("ignore")
logging.disable(logging.CRITICAL)
TOKEN = "t" * 40
AUTH = {"Authorization": f"Bearer {TOKEN}"}


def build(**settings):
    registry = Registry()

    def add(a: int, b: int) -> int:
        """Add."""
        return a + b

    register_tool(add, registry=registry)
    return serve(registry, settings=Settings(auth_mode="bearer", bearer_token=TOKEN, **settings))


def shape(value):
    if isinstance(value, dict):
        return sorted(value)
    if isinstance(value, list) and value:
        return [shape(value[0])]
    return type(value).__name__


print("== code")
for settings in ({}, {"dashboard_requires_auth": False}):
    app = build(**settings)
    client = TestClient(app, base_url="http://127.0.0.1:8765")
    answers = {}
    for route in app.router.routes:
        if "GET" in (getattr(route, "methods", None) or ()):
            path = route.path.replace("{run_id}", "x")
            answer = client.get(path)
            if answer.status_code != 401:
                kind = answer.headers.get("content-type", "").split(";")[0]
                answers[path] = (
                    answer.status_code,
                    shape(answer.json()) if kind == "application/json" else kind,
                )
    print(f"K8 (1) GET without a credential, {settings or 'defaults'}: {answers or 'every route 401'}")


class Store:
    """An event store that notes what is written to it; its one event is this script's own."""

    def __init__(self):
        self.written = []

    def append(self, event):
        self.written.append(event)

    def load(self):
        return [{"type": "Example", "args": {"q": "value"}}]


app = build()
print("K8 (2) app.state.event_persistence set by serve():", hasattr(app.state, "event_persistence"))
app.state.event_persistence = store = Store()
client = TestClient(app, base_url="http://127.0.0.1:8765", headers=AUTH)
called = client.post("/tools/add", json={"a": 1, "b": 2})
print(
    "K8 (2) a Tool call over HTTP:",
    called.status_code,
    called.json(),
    "| written to an attached store:",
    store.written,
)
print("K8 (1) /events returns the stored event as it is:", client.get("/events").json())
print("K8 (3) JsonLinesPersistence methods:", [m for m in dir(JsonLinesPersistence) if not m.startswith("_")])
for token in ("x", "<token>", " "):
    try:
        serve(Registry(), settings=Settings(auth_mode="bearer", bearer_token=token))
        print(f"K12 (1) token {token!r}: accepted")
    except ValueError:
        print(f"K12 (1) token {token!r}: refused")
stranger = TestClient(app, base_url="http://127.0.0.1:8765")
wrong = {stranger.get("/tools", headers={"Authorization": f"Bearer {n}"}).status_code for n in range(200)}
print("K12 (1) 200 wrong tokens in a row:", wrong)
print("K11 opt-out fields:", [f for f in Settings.model_fields if "unauthenticated" in f])
print("K15 list fields:", [f for f in Settings.model_fields if f.startswith("allowed_")])
for name in ("PAGE_ADVICE", "NO_ORIGIN_ADVICE", "NOT_A_BROWSER_ADVICE", "MEDIA_TYPE_ADVICE", "RELAY_ADVICE"):
    print(f"K15 {name}:", getattr(_guard, name))
print(
    "K15 local advice:", re.findall(r'"([^"]*allowed_hosts[^"]*)"', inspect.getsource(_guard._local_advice))
)
print(
    "K16 GET routes:",
    sorted(r.path for r in app.router.routes if "GET" in (getattr(r, "methods", None) or ())),
)

print(
    "== pages: docs/**/*.md without zh-tw, api, adr, agents and llm_wiki; README*.md; CHANGELOG.md; notebooks"
)
pages = [p for p in pathlib.Path("docs").rglob("*.md") if not {"zh-tw", "api", "node_modules"} & set(p.parts)]
pages += [
    pathlib.Path("CHANGELOG.md"),
    *pathlib.Path(".").glob("README*.md"),
    *pathlib.Path("notebooks").glob("*"),
]
skipped = {"llm_wiki", "adr", "agents"}
pages = sorted({p for p in pages if p.is_file() and not skipped & set(p.parts)})
print("pages searched:", len(pages))
SEARCHES = {
    "K5 several servers": r"several servers|many servers|each student's server|someone else's server",
    "K8 flag off and an event store on one page": None,
    "K9 relays named": r"ngrok|tailscale|nginx|caddy|ssh -R|socat|traefik|port-forward",
    "K10 a student's route": r"@\w+\.(get|post|put|delete|websocket|api_route)\(|add_api_route",
    "K11 containers": r"\bdocker\b|\bpodman\b|\bcontainers?\b",
    "K12 fixed tokens for a server": r"CANTUS_SERVE_(BEARER_TOKEN|API_KEY)=\"?[^$\"\s]+|bearer_token=\"[^\"]+\"",
    "K16 a student's GET route": r"@\w+\.(get|api_route)\(",
    "control: must find pages": r"cantus serve",
}
for label, pattern in SEARCHES.items():
    print(label)
    for page in pages:
        text = page.read_text(errors="replace")
        if pattern is None:
            flag = re.search(r"dashboard_requires_auth`?\s*=\s*`?false", text, re.I)
            if flag and re.search(r"persistence", text, re.I):
                print("  ", page)
            continue
        lines = [n for n, line in enumerate(text.splitlines(), 1) if re.search(pattern, line, re.I)]
        if lines:
            print("  ", page, lines[:12], "..." if len(lines) > 12 else "")
