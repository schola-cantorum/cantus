"""Stage 8 for T-0041 (D41): `cantus tui` in a real terminal (tmux), against hostile data.

usage: run.py <repo> <commit> <workdir>. Builds the ticket wheel from `git archive`, installs it
and cantus-agent 0.7.0 from PyPI in new environments, and runs five scenarios at the same time, each
on its own tmux server. Evidence per scenario: tmux's paste buffers (where `set-clipboard on`
puts an OSC 52 write), the raw bytes the program wrote (pipe-pane), and the captured panes.
"""

import concurrent.futures as cf
import hashlib
import json
import os
import pathlib
import platform
import shutil
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

REPO, COMMIT, W = (
    pathlib.Path(sys.argv[1]).resolve(),
    sys.argv[2],
    pathlib.Path(sys.argv[3]).resolve(),
)
HERE = pathlib.Path(__file__).resolve().parent
BEL, ST = "\x1b]52;c;aGk=\x07", "\x1b]52;c;aGk=\x1b\\"
E_BEL, E_ST = r"\x1b]52;c;aGk=\x07", "\\x1b]52;c;aGk=\\x1b\\"
TOKEN = "t" + hashlib.sha256(os.urandom(16)).hexdigest()
CLEAN = {k: os.environ[k] for k in ("PATH", "HOME", "LANG") if k in os.environ} | {
    "TERM": "xterm-256color",
    "LC_ALL": "en_US.UTF-8",
}


def sh(*a, **k):
    return subprocess.run(
        [str(x) for x in a], check=k.pop("check", True), capture_output=True, text=True, **k
    ).stdout.strip()


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def wait(what, ok, seconds=25):
    end = time.time() + seconds
    while time.time() < end:
        if ok():
            return
        time.sleep(0.2)
    raise SystemExit(f"timed out: {what}")


class Term:
    def __init__(self, name):
        self.sock, self.dir = f"t0041-{name}-{os.getpid()}", W / name
        self.dir.mkdir()
        self.t("new-session", "-d", "-s", "p", "-x", "400", "-y", "60", "-c", self.dir, "sh")
        self.t("set", "-s", "set-clipboard", "on")
        self.t("set", "-g", "remain-on-exit", "on")
        self.raw = self.dir / "raw.bin"
        self.raw.touch()
        self.t("pipe-pane", "-t", "p", "-O", f"cat > '{self.raw}'")

    def t(self, *a):
        return sh("tmux", "-L", self.sock, "-f", "/dev/null", *a, env=CLEAN, cwd=W)

    def keys(self, *a):
        self.t("send-keys", "-t", "p", *a)

    def pane(self):
        return self.t("capture-pane", "-p", "-t", "p")

    def buffers(self):
        return self.t("list-buffers", "-F", "#{buffer_sample}").splitlines()

    def dead(self):
        return self.t("display", "-p", "-t", "p", "#{pane_dead}") == "1"

    def close(self):
        self.t("kill-server")


def tui(term, venv, port, *more, env=None):
    exe = W / venv / "bin/cantus"
    e = " ".join(f"{k}='{v}'" for k, v in (env or {}).items())
    if e:  # not typed into the pane, so it is not in the evidence
        (term.dir / "env.sh").write_text("export " + e + "\n")
        term.keys(". ./env.sh; rm env.sh; clear", "Enter")
    term.keys(
        f"exec '{exe}' tui --url http://127.0.0.1:{port} --poll-interval 1 {' '.join(more)}",
        "Enter",
    )


def tabs(term):
    shots = {}
    for key, name in zip("12345", ("dashboard", "tools", "permissions", "dataflow", "inspector")):
        term.keys(key)
        time.sleep(0.8)
        shots[name] = term.pane()
        (term.dir / f"{name}.txt").write_text(
            "\n".join(line.rstrip() for line in shots[name].splitlines()) + "\n"
        )
    return shots


def stub(term, fixture):
    port, path, log = free_port(), term.dir / "fixture.json", term.dir / "requests.log"
    path.write_text(json.dumps(fixture))
    log.touch()
    p = subprocess.Popen(
        [sys.executable, "-I", str(HERE / "stub_server.py"), str(port), str(path), str(log)],
        cwd=term.dir,
    )
    wait("stub", lambda: socket.socket().connect_ex(("127.0.0.1", port)) == 0)
    return p, port, lambda: log.read_text().count("/introspection 2"), path


def ok(body):
    return {"status": 200, "body": body}


def control():
    term = Term("control")
    r = []
    for name, seq in (("BEL", r"\033]52;c;aGk=\007"), ("ST", r"\033]52;c;aGk=\033\\")):
        before = len(term.buffers())
        term.keys(f"printf '{seq}'", "Enter")
        time.sleep(0.8)
        r.append(
            (
                f"printf OSC 52 ended by {name} creates a paste buffer",
                len(term.buffers()) == before + 1,
            )
        )
    term.close()
    return r, ""


def baseline():
    term = Term("baseline")
    s = {
        "id": "r1",
        "source": "S" + BEL,
        "status": "completed",
        "started_at": "T" + ST,
        "event_count": 1,
    }
    p, port, polls, _ = stub(
        term,
        {
            "introspection": ok(
                {
                    "sessions": [s],
                    "tools": [],
                    "queues": [],
                    "permissions": {"auth_mode": "none"},
                    "dataflow": {"nodes": [], "edges": []},
                }
            ),
            "health": ok({"cantus_version": "V" + ST}),
            "workflow": ok({"steps": []}),
        },
    )
    tui(term, "old", port)
    wait("3 polls", lambda: polls() >= 3)
    b, raw = term.buffers(), term.raw.read_bytes()
    shot = term.pane()
    dead = term.dead()
    term.close()
    p.terminate()
    return [
        ("v0.7.0 writes OSC 52 to the terminal", b"\x1b]52" in raw),
        ("v0.7.0 changes the paste buffers", len(b) > 0 and set(b) == {"hi"}),
        ("v0.7.0 still running (the check is not a crash)", not dead),
    ], f"{len(b)} paste buffers {sorted(set(b))} after {polls()} polls\n" + shot


MARK = "][@click=app.quit]x[bold]b[/]"
FULL = {
    "introspection": ok(
        {
            "sessions": [
                {
                    "id": "\x1b]52;c;" + "z",
                    "source": "S1" + BEL,
                    "status": "S2" + ST,
                    "started_at": "S3" + MARK,
                    "event_count": 1,
                },
                {
                    "id": "dup",
                    "source": "S4\u202eab",
                    "status": "running",
                    "started_at": "S5\x9b2J",
                    "event_count": 2,
                },
                {
                    "id": "dup",
                    "source": "S6\r\n\t\x7f\u200b.",
                    "status": "",
                    "started_at": "",
                    "event_count": 3,
                },
            ],
            "tools": [
                {
                    "name": "T1" + BEL,
                    "description": "T2" + MARK,
                    "args_schema": {"properties": {"T3" + ST: {}}},
                }
            ],
            "queues": [{"channel": "Q1" + BEL, "kind": "Q2" + MARK, "depth": 4}],
            "permissions": {
                "auth_mode": "P1" + ST,
                "dashboard_requires_auth": True,
                "introspection_requires_auth": False,
                "gated_routes": ["P2" + BEL, "P3" + MARK],
            },
            "dataflow": {
                "nodes": [
                    {"id": "n1", "label": "F1" + BEL, "kind": "F2" + MARK},
                    {"id": "F3" + ST},
                ],
                "edges": [{"source": "n1", "target": "F4\x1b[2J", "label": "F5" + MARK}],
            },
        }
    ),
    "health": ok({"cantus_version": "V1" + BEL + MARK}),
    "workflow": ok(
        {
            "steps": [
                {
                    "index": 0,
                    "kind": "I1" + BEL,
                    "type": "I2" + MARK,
                    "summary": "I3\n[9] fake" + ST,
                }
            ]
        }
    ),
}
EXPECT = {
    "dashboard": [
        r"\x1b]52;c;z",
        "S1" + E_BEL,
        "S2" + E_ST,
        "S3" + MARK,
        r"S4\u202eab",
        r"S5\x9b2J",
        r"S6\x0d\x0a\x09\x7f\u200b.",
        "Q1" + E_BEL,
        "Q2" + MARK,
        "V1" + E_BEL + MARK,
        "auth P1" + E_ST,
    ],
    "tools": ["T1" + E_BEL, "T2" + MARK, "T3" + E_ST],
    "permissions": ["P1" + E_ST, "P2" + E_BEL + ", P3" + MARK],
    "dataflow": [f"F1{E_BEL} [F2{MARK}]", f"--F5{MARK}--> F4\\x1b[2J", "F3" + E_ST],
    "inspector": [
        r"run \x1b]52;c;z · S1" + E_BEL,
        f"[0] I1{E_BEL} :: I2{MARK} :: I3\\x0a[9] fake{E_ST}",
    ],
}
BROKEN = {
    "introspection": ok(
        {
            "sessions": [7, {"id": [1], "event_count": 3.0}],
            "tools": "x",
            "queues": [{"channel": "c", "kind": "k", "depth": "x"}, None],
            "permissions": "x",
            "dataflow": {"nodes": [{"id": [1]}], "edges": [{"source": [1]}]},
        }
    ),
    "health": ok([1]),
    "workflow": ok([1]),
}
REFUSED = {
    "introspection": {"status": 403, "body": {"detail": "R1" + BEL + MARK}},
    "health": {"status": 401, "body": {"detail": "R2" + ST}},
}


def safe(term):
    raw = term.raw.read_bytes().split(b"\x1b[?1049h", 1)[-1]
    return [
        (
            "no OSC 52 in the bytes written to the terminal",
            b"\x1b]52" not in raw and b"\x9d52" not in raw,
        ),
        ("paste buffers unchanged", term.buffers() == []),
        ("still running", not term.dead()),
    ]


def ticket_stub():
    term = Term("stub")
    p, port, polls, path = stub(term, FULL)
    tui(term, "new", port)
    wait("3 polls", lambda: polls() >= 3)
    shots = tabs(term)
    r = [
        (f"{tab}: shows {text!r}", text in shots[tab])
        for tab, texts in EXPECT.items()
        for text in texts
    ]
    n = polls()
    r += [(k + " (crafted strings)", v) for k, v in safe(term)]
    path.write_text(json.dumps(BROKEN))
    wait("polls", lambda: polls() >= n + 3)
    term.keys("1")
    time.sleep(0.8)
    shot = term.pane()
    (term.dir / "malformed.txt").write_text("\n".join(line.rstrip() for line in shot.splitlines()))
    r += [
        (
            "malformed data: Sessions shows a row of ?",
            any(
                line.split("│")[1].split() == ["?"] * 5
                for line in shot.splitlines()
                if line.count("│") > 1
            ),
        )
    ] + [(k + " (malformed)", v) for k, v in safe(term)]
    path.write_text(json.dumps(REFUSED))
    time.sleep(3)
    shot = term.pane()
    (term.dir / "refused.txt").write_text("\n".join(line.rstrip() for line in shot.splitlines()))
    r += [
        (
            "refused: Health names both endpoints",
            f"— /health answered HTTP 401: R2{E_ST}" in shot
            and f"/introspection answered HTTP 403: R1{E_BEL}{MARK}" in shot,
        )
    ]
    path.write_text(json.dumps(FULL))
    m = polls()
    wait("polls", lambda: polls() >= m + 2)
    time.sleep(0.8)
    r += [("recovers: the good data is back", "S1" + E_BEL in term.pane())] + [
        (k + " (at the end)", v) for k, v in safe(term)
    ]
    term.close()
    p.terminate()
    return r, f"{polls()} polls answered 200\n" + "\n".join(
        f"--- {t} ---\n" + "\n".join(line.rstrip() for line in s.splitlines() if line.strip())
        for t, s in shots.items()
    )


def ticket_real(auth):
    term = Term(f"real-{auth}")
    shutil.copy(HERE / "hostile_registry.py", term.dir)
    port = free_port()
    env = (
        CLEAN
        | {"PYTHONPATH": str(term.dir)}
        | ({"CANTUS_SERVE_BEARER_TOKEN": TOKEN} if auth == "bearer" else {})
    )
    log = open(term.dir / "serve.log", "w")
    p = subprocess.Popen(
        [
            W / "new/bin/cantus",
            "serve",
            "--registry-import",
            "hostile_registry:registry",
            "--port",
            str(port),
            "--auth-mode",
            auth,
        ],
        cwd=term.dir,
        env=env,
        stdout=log,
        stderr=log,
    )
    wait("serve", lambda: socket.socket().connect_ex(("127.0.0.1", port)) == 0)
    for name, key in (("N1" + BEL, "K1" + MARK + BEL), ("N2]x[/]\u202e", "K2" + ST)):
        q = urllib.request.Request(
            f"http://127.0.0.1:{port}/tools/" + urllib.parse.quote(name, safe=""),
            data=json.dumps({"a": 1, key: 2}).encode(),
            headers={"Content-Type": "application/json"}
            | ({"Authorization": f"Bearer {TOKEN}"} if auth == "bearer" else {}),
        )
        try:
            urllib.request.urlopen(q)
        except urllib.error.HTTPError as e:
            assert e.code == 500, e.code  # the Tool takes no such argument; the run is recorded
    tui(
        term,
        "new",
        port,
        "--auth-mode",
        auth,
        env={"CANTUS_SERVE_BEARER_TOKEN": TOKEN} if auth == "bearer" else None,
    )

    def count():
        return (term.dir / "serve.log").read_text().count("GET /introspection HTTP")

    wait("3 polls", lambda: count() >= 3)
    shots = tabs(term)
    want = {
        "dashboard": ["tool:N1" + E_BEL, r"tool:N2]x[/]\u202e", f"auth {auth}"],
        "tools": ["N1" + E_BEL, "D1][@click=app.quit]x[bold]" + E_ST, r"D2\x1b[2J\x0d\x9b\x0a."],
        "dataflow": ["N1" + E_BEL],
        "inspector": ["K"],
        "permissions": ["/tools/N1" + E_BEL] if auth == "bearer" else ["auth_mode: none"],
    }
    r = [
        (f"{tab}: shows {text!r}", text in shots[tab])
        for tab, texts in want.items()
        for text in texts
    ] + safe(term)
    polls = count()
    term.close()
    p.terminate()
    p.wait(10)
    log.close()
    out = f"{polls} polls\n" + "\n".join(
        f"--- {t} ---\n" + "\n".join(line.rstrip() for line in s.splitlines() if line.strip())
        for t, s in shots.items()
    )
    raw = b"".join(f.read_bytes() for f in term.dir.iterdir() if f.is_file())
    return r + [("the token is nowhere in the evidence", TOKEN.encode() not in raw)], out


def main():
    shutil.rmtree(W, ignore_errors=True)
    (W / "src").mkdir(parents=True)
    commit = sh("git", "-C", REPO, "rev-parse", COMMIT)
    subprocess.run(
        f"git -C '{REPO}' archive {commit} | tar -x -C '{W}/src'", shell=True, check=True
    )
    sh("uv", "build", "--wheel", "--out-dir", W / "dist", W / "src")
    wheel = next((W / "dist").glob("*.whl"))

    def env(name, spec):
        sh("uv", "venv", "-q", "--python", "3.13", W / name)
        sh("uv", "pip", "install", "-q", "-p", W / name, spec)
        return sh(
            W / name / "bin/python",
            "-c",
            "import cantus, textual, httpx, importlib.metadata as m, platform; print(m.version('cantus-agent'), cantus.__file__, 'textual', textual.__version__, 'httpx', httpx.__version__, 'Python', platform.python_version())",
            cwd=W,
            env=CLEAN,
        )

    with cf.ThreadPoolExecutor(6) as ex:
        ids = list(
            ex.map(
                lambda a: env(*a),
                [("new", f"{wheel}[serve,tui]"), ("old", "cantus-agent[serve,tui]==0.7.0")],
            )
        )
        print(
            f"commit {commit}\nwheel sha256 {hashlib.sha256(wheel.read_bytes()).hexdigest()}\nticket build: {ids[0]}\nbaseline: {ids[1]}\n{platform.platform()}, {sh('tmux', '-V')}\n"
        )
        jobs = {
            "control (does tmux record OSC 52?)": ex.submit(control),
            "baseline: cantus-agent 0.7.0, stub server": ex.submit(baseline),
            "ticket build, stub server": ex.submit(ticket_stub),
            "ticket build, real cantus serve, auth none": ex.submit(ticket_real, "none"),
            "ticket build, real cantus serve, auth bearer": ex.submit(ticket_real, "bearer"),
        }
        bad = 0
        tail = []
        for name, job in jobs.items():
            checks, evidence = job.result()
            print(f"## {name}")
            for what, good in checks:
                bad += not good
                print(f"{'PASS' if good else 'FAIL'}  {what}")
            print()
            tail.append(f"### {name}: screens\n{evidence}\n")
        print(f"{bad} failed\n")
        print("\n".join(tail))
    return bad


sys.exit(1 if main() else 0)
