"""The chains of review/chain-analysis.md, run with the installed `cantus tui` and `cantus serve`.

usage: <env>/bin/python -I chains.py <label> <group> [group ...]

Every program runs in a tmux server of its own on loopback, with an environment made here, and is stopped by its pid
or its tmux socket. All credentials are throwaway constants. No setting of the computer is read or changed: where a
group is about the proxy settings of the system, or about what a name leads to, the lookup is replaced inside the
program that is started, and a file says what it answers.
"""

import contextlib
import importlib.util
import json
import os
import pathlib
import re
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import time

import cantus

LABEL, GROUPS = sys.argv[1], sys.argv[2:]
TOKEN = "tokREALabcde"
LONG = "tok-" + "Zq8" * 13  # 43 characters, as secrets.token_urlsafe(32) makes
WORK = pathlib.Path(tempfile.mkdtemp())
AUTH = {"CANTUS_SERVE_BEARER_TOKEN": TOKEN, "CANTUS_SERVE_API_KEY": TOKEN}

(WORK / "reg_mod.py").write_text(
    "import time\n"
    "from cantus import Registry, register_tool\n"
    "registry = Registry()\n"
    "def add(a: int, b: int) -> int:\n    'Add two numbers.'\n    return a + b\n"
    "def slow(seconds: float) -> str:\n    'Take a while.'\n    time.sleep(seconds)\n    return 'done'\n"
    "register_tool(add, registry=registry)\nregister_tool(slow, registry=registry)\n"
)
# argv: a file with the system's proxy (may be missing), a file with the address of the name `server.test`, the command
(WORK / "child.py").write_text(
    "import pathlib, socket, sys, urllib.request\n"
    f"sys.path.insert(0, {str(WORK)!r})\n"
    "proxy, name = map(pathlib.Path, sys.argv[1:3])\n"
    "found = lambda: {'http': proxy.read_text()} if proxy.exists() else {}\n"
    "urllib.request.getproxies_macosx_sysconf = found\n"
    "real = socket.getaddrinfo\n"
    "def lookup(host, *rest, **more):\n"
    "    text = host.decode() if isinstance(host, bytes) else host\n"
    "    return real(name.read_text() if text in ('server.test', 'stu') else host, *rest, **more)\n"
    "socket.getaddrinfo = lookup\n"
    "from cantus.cli import main\n"
    "sys.exit(main(sys.argv[3:]))\n"
)


def say(*parts):
    print("  " + " | ".join(str(part) for part in parts), flush=True)


def free():
    with socket.create_server(("127.0.0.1", 0)) as one:
        return one.getsockname()[1]


def flat(text):
    """Without line breaks, spaces and frames, so that a value broken over two lines is still found."""
    return re.sub(r"[\s│╭╮╰╯─]", "", text)


class Terminal:
    """`cantus tui` in a tmux of its own. After the program ends, the shell prints its exit status."""

    count = 0

    def __init__(self, *arguments, env=None, width=200, height=50):
        Terminal.count += 1
        self.name = f"closeout-{os.getpid()}-{Terminal.count}"
        self.proxy, self.address = WORK / f"{self.name}.proxy", WORK / f"{self.name}.address"
        self.address.write_text("127.0.0.1")
        script = WORK / f"{self.name}.sh"
        command = " ".join(
            f"'{part}'" for part in (sys.executable, "-I", WORK / "child.py", self.proxy, self.address, "tui", *arguments)
        )
        given = {"PATH": "/usr/bin:/bin", "HOME": str(WORK), "TERM": "xterm-256color", "LANG": "en_US.UTF-8", **(env or {})}
        script.write_text(
            "\n".join(f"export {key}='{value}'" for key, value in given.items()) + f"\n{command}\necho EXIT=$?\nexec sleep 600\n"
        )
        self.tmux("-f", "/dev/null", "start-server", ";", "set", "-g", "history-limit", "50000", ";", "new-session", "-d",
                  "-x", str(width), "-y", str(height), f"env -i /bin/sh '{script}'")

    def tmux(self, *arguments):
        done = subprocess.run(["tmux", "-L", self.name, *arguments], capture_output=True, text=True)
        return done.stdout

    def screen(self):
        return self.tmux("capture-pane", "-p")

    def everything(self):
        return self.tmux("capture-pane", "-p", "-S", "-")

    def press(self, *keys):
        self.tmux("send-keys", *keys)

    def until(self, words, seconds=8.0):
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            if words in self.screen():
                return True
            time.sleep(0.05)
        return False

    def leave(self):
        """Press q, and say how the program ended."""
        if "EXIT=" not in self.everything():
            self.press("q")
            self.until("EXIT=", 8)
        found = re.search(r"EXIT=(\d+)", self.everything())
        self.close()
        return f"exit {found[1]}" if found else "did not end"

    def close(self):
        self.tmux("kill-server")


class Listener:
    """Answers one request per connection and keeps what it was sent."""

    def __init__(self, answer, port=0, host="127.0.0.1"):
        family = socket.AF_INET6 if ":" in host else socket.AF_INET
        self.heads, self.answer, self.connections = [], answer, 0
        self.socket = socket.create_server((host, port), family=family)
        self.port = self.socket.getsockname()[1]
        threading.Thread(target=self.serve, daemon=True).start()

    def serve(self):
        while True:
            try:
                connection, _ = self.socket.accept()
            except OSError:
                return
            self.connections += 1
            threading.Thread(target=self.one, args=(connection,), daemon=True).start()

    def one(self, connection):
        with contextlib.suppress(OSError), connection:
            connection.settimeout(5)
            head = connection.recv(65536).decode("latin-1")
            if head:
                self.heads.append(head)
                connection.sendall(self.answer(head))

    def got(self, secret=TOKEN):
        return "TOKEN" if any(secret in head for head in self.heads) else "request without token" if self.heads else "nothing"

    def close(self):
        # shutdown ends the accept of the thread; close alone leaves the port taken until the next connection
        with contextlib.suppress(OSError):
            self.socket.shutdown(socket.SHUT_RDWR)
        self.socket.close()


def answer(value, status="200 OK", extra=""):
    body = json.dumps(value).encode()
    head = f"HTTP/1.1 {status}\r\nContent-Type: application/json\r\n{extra}Content-Length: {len(body)}\r\nConnection: close\r\n\r\n"
    return head.encode() + body


def fixed(value, status="200 OK", extra=""):
    return lambda head: answer(value, status, extra)


@contextlib.contextmanager
def serve(port, token=TOKEN):
    environment = {"PATH": "/usr/bin:/bin", "HOME": str(WORK), "NO_COLOR": "1", "CANTUS_SERVE_AUTH_MODE": "bearer",
                   "CANTUS_SERVE_BEARER_TOKEN": token}
    process = subprocess.Popen(
        [sys.executable, "-I", WORK / "child.py", WORK / "none", WORK / "none", "serve", "--registry-import",
         "reg_mod:registry", "--port", str(port)],
        env=environment, cwd=WORK, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(150):
            with contextlib.suppress(OSError), socket.create_connection(("127.0.0.1", port), 0.2):
                break
            time.sleep(0.1)
        else:
            raise SystemExit("cantus serve did not start")
        yield process
    finally:
        if process.poll() is None:
            process.send_signal(signal.SIGTERM)
        process.wait(15)


def ask(port, path, body=None, token=TOKEN, seconds=30):
    """The status and the JSON of one request to the real server."""
    data = b"" if body is None else json.dumps(body).encode()
    head = (f"{'GET' if body is None else 'POST'} {path} HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\nAuthorization: Bearer {token}\r\n"
            f"Content-Type: application/json\r\nContent-Length: {len(data)}\r\nConnection: close\r\n\r\n")
    with socket.create_connection(("127.0.0.1", port), seconds) as connection:
        connection.sendall(head.encode() + data)
        received = b""
        while piece := connection.recv(65536):
            received += piece
    top, _, rest = received.partition(b"\r\n\r\n")
    with contextlib.suppress(ValueError):
        return int(top.split()[1]), json.loads(rest)
    return int(top.split()[1]), None


# --- who receives the credential ------------------------------------------------------------------------------------


def proxy():
    print("== J1 / K2: a proxy named by the environment, the server on 127.0.0.1")
    for no_proxy in (None, "localhost", "127.0.0.1"):
        between, server = Listener(fixed({}, "502 Bad Gateway")), Listener(fixed({"status": "ok"}))
        env = {**AUTH, "HTTP_PROXY": f"http://127.0.0.1:{between.port}"}
        if no_proxy:
            env["NO_PROXY"] = no_proxy
        terminal = Terminal("--url", f"http://127.0.0.1:{server.port}", "--auth-mode", "bearer", env=env)
        time.sleep(5)
        say(f"NO_PROXY={no_proxy}", f"proxy got {between.got()}", f"server got {server.got()}", terminal.leave())
        between.close()
        server.close()


def system_proxy():
    print("== J1 / K2: the system's proxy (lookup replaced), off at the start; a real cantus serve on 127.0.0.1")
    for switched, no_proxy in ((False, None), (True, None), (True, "127.0.0.1")):
        port, between = free(), Listener(fixed({}, "502 Bad Gateway"))
        with serve(port):
            env = {**AUTH, "NO_PROXY": no_proxy} if no_proxy else AUTH
            terminal = Terminal("--url", f"http://127.0.0.1:{port}", "--auth-mode", "bearer", env=env)
            up = terminal.until("up ·", 15)
            if switched:
                terminal.proxy.write_text(f"http://127.0.0.1:{between.port}")
            time.sleep(7)
            say(f"switched on while it runs: {switched}", f"NO_PROXY={no_proxy}", f"was up before: {up}",
                f"proxy got {between.got()}", terminal.leave())
        between.close()


def late_listener():
    print("== J2 / K3: --url http://localhost, a program that takes [::1] on the same port; a real cantus serve on 127.0.0.1")
    for when, host, interval in (("before the start", "localhost", 2), ("while it runs", "localhost", 2),
                                 ("while it runs", "localhost", 7), ("while it runs", "127.0.0.1", 2),
                                 ("while it runs, then a pause of 8 s", "localhost", 2), ("while it runs, then a Tool that takes 7 s", "localhost", 2)):
        port, other = free(), None
        with serve(port):
            if when == "before the start":
                other = Listener(fixed({"status": "ok"}), port, "::1")
            terminal = Terminal("--url", f"http://{host}:{port}", "--auth-mode", "bearer", "--poll-interval", str(interval), env=AUTH)
            up = terminal.until("up ·", 15)
            other = other or Listener(fixed({"status": "ok"}), port, "::1")
            if "pause" in when:
                terminal.press("p")
                time.sleep(8)
                terminal.press("p")
            if "Tool" in when:
                ask(port, "/tools/slow", {"seconds": 7})
            time.sleep(2.5 * interval + 2)
            say(f"{when}", f"--url host {host}", f"every {interval} s", f"was up: {up}", f"[::1] got {other.got()}", terminal.leave())
        other.close()


def name():
    print("== J3: the name in --url leads to another address while it runs (lookup replaced); a real cantus serve on 127.0.0.1")
    for moved, interval in ((False, 2), (True, 2), (True, 7)):
        port = free()
        other = Listener(fixed({"status": "ok"}), port, "::1")
        with serve(port):
            # the real server refuses the name, but the TUI has sent its token by then and the connection stays open
            terminal = Terminal("--url", f"http://server.test:{port}", "--auth-mode", "bearer", "--poll-interval", str(interval), env=AUTH)
            up = terminal.until("answered HTTP", 15) or "up ·" in terminal.screen()
            if moved:
                terminal.address.write_text("::1")
            time.sleep(2.5 * interval + 2)
            say(f"name moved: {moved}", f"every {interval} s", f"had an answer before: {up}", f"the other address got {other.got()}", terminal.leave())
        other.close()


def takeover():
    print("== J4 / K4: the server stops, another program takes its port; then the server comes back with the same token")
    for auth in ("bearer", "none"):
        port = free()
        with serve(port):
            terminal = Terminal("--url", f"http://127.0.0.1:{port}", "--auth-mode", auth, env=AUTH)
            up = terminal.until("up ·" if auth == "bearer" else "HTTP 401", 15)
        other = Listener(fixed({"status": "ok"}), port)
        time.sleep(5)
        got, taken = other.got(), next((m[1] for head in other.heads if (m := re.search(r"Bearer (\S+)", head))), "")
        ended = terminal.leave()
        other.close()
        with serve(port):
            again = ask(port, "/tools/add", {"a": 1, "b": 2}, token=taken)[0] if taken else "-"
        say(f"auth {auth}", f"had an answer before: {up}", f"the next program got {got}", f"what it took, used on the server again: {again}", ended)


def other_server():
    print("== K5: the token of the own server, --url names another one")
    port, other = free(), Listener(fixed({"detail": "Authentication required"}, "401 Unauthorized"))
    terminal = Terminal("--url", f"http://127.0.0.1:{other.port}", "--auth-mode", "bearer", env=AUTH)
    time.sleep(4)
    taken = next((m[1] for head in other.heads if (m := re.search(r"Bearer (\S+)", head))), "")
    with serve(port):
        say(f"the other server got {other.got()}", f"used on the own server: {ask(port, '/tools/add', {'a': 1, 'b': 2}, token=taken)[0]}", terminal.leave())
    other.close()


# --- what is printed ------------------------------------------------------------------------------------------------


class Socks:
    """A SOCKS5 proxy with a login. It relays `good` connections and then breaks off after the first bytes."""

    def __init__(self, good):
        self.good, self.seen = good, 0
        self.socket = socket.create_server(("127.0.0.1", 0))
        self.port = self.socket.getsockname()[1]
        threading.Thread(target=self.serve, daemon=True).start()

    def serve(self):
        while True:
            try:
                connection, _ = self.socket.accept()
            except OSError:
                return
            self.seen += 1
            threading.Thread(target=self.one, args=(connection, self.seen <= self.good), daemon=True).start()

    def one(self, near, relay):
        with contextlib.suppress(OSError), near:
            near.settimeout(5)
            offered = near.recv(300)
            if not relay:
                return
            if 2 in offered[2:]:
                near.sendall(b"\x05\x02")
                near.recv(600)
                near.sendall(b"\x01\x00")
            else:
                near.sendall(b"\x05\x00")
            asked = near.recv(600)
            port = int.from_bytes(asked[-2:], "big")
            with socket.create_connection(("127.0.0.1", port), 5) as far:
                near.sendall(b"\x05\x00\x00\x01\x00\x00\x00\x00\x00\x00")
                far.sendall(near.recv(65536))
                while piece := far.recv(65536):
                    near.sendall(piece)

    def close(self):
        with contextlib.suppress(OSError):
            self.socket.shutdown(socket.SHUT_RDWR)
        self.socket.close()


def crash():
    print("== J5 / K6: what is left on the terminal when it cannot start or crashes")
    login = "http://stu:PWurl9x@127.0.0.1"
    moved = Listener(fixed({}, "302 Found", "Location: //xn--a/\r\n"))
    quiet = Listener(fixed({"status": "ok"}))
    broken = Socks(0)
    socks = f"socks5://prox:PWprox7@127.0.0.1:{broken.port}"
    cases = [
        ("--url with a port that is no number", "http://localhost:abc", "bearer", {}),
        ("--url with a login and a bad port", f"{login}:abc", "bearer", {}),
        ("proxy with a login and a bad port", "http://127.0.0.1:9", "bearer", {"HTTP_PROXY": "http://prox:PWprox7@127.0.0.1:abc"}),
        ("proxy with a login and port 99999", "http://127.0.0.1:9", "bearer", {"HTTP_PROXY": "http://prox:PWprox7@127.0.0.1:99999"}),
        ("SSL_CERT_FILE that does not exist", "http://127.0.0.1:9", "bearer", {"SSL_CERT_FILE": "/nowhere"}),
        ("a redirect to //xn--a/, api-key", f"http://127.0.0.1:{moved.port}", "api-key", {}),
        ("a SOCKS proxy that breaks off, bearer", f"{login}:{quiet.port}", "bearer", {"ALL_PROXY": socks}),
        ("a SOCKS proxy that breaks off, api-key", f"{login}:{quiet.port}", "api-key", {"ALL_PROXY": socks}),
        ("J6: @host forgotten, password of digits, the same proxy", "http://stu:12345", "bearer", {"ALL_PROXY": socks}),
        ("J6: a secret in the query of --url, the same proxy", f"http://127.0.0.1:{quiet.port}/?key=QUERYs3", "bearer", {"ALL_PROXY": socks}),
    ]
    for what, url, auth, env in cases:
        terminal = Terminal("--url", url, "--auth-mode", auth, env={**AUTH, **env})
        terminal.until("EXIT=", 6)
        by_itself = "EXIT=" in terminal.everything()
        text = "" if not by_itself else flat(terminal.everything())
        if not by_itself:
            terminal.press("q")
            terminal.until("EXIT=")
            text = flat(terminal.everything())
        found = [mark for mark in (TOKEN, "PWurl9x", "PWprox7", "12345", "QUERYs3") if mark in text]
        ended = terminal.leave()
        say(what, ended + (" by itself" if by_itself else " after q"), f"traceback: {'Traceback' in text}", f"secrets on the terminal: {found}")
    for one in (moved, quiet, broken):
        one.close()


def echo_and_crash():
    print("== J7: a server that repeats the credential, then a crash; only what is printed after the crash counts")

    def fields(head):
        value = re.search(r"(?i)authorization: ([^\r]+)", head)
        return everywhere(value[1] if value else "-", head)

    def run_id(head):
        value = re.search(r"(?i)authorization: Bearer ([^\r]+)", head)
        return everywhere("x", head, value[1] if value else "-")

    for where, repeat, breaks in (("every field but the run id", fields, (4, 5, 6, 7, 8)), ("the run id", run_id, (2, 3, 4, 5, 8))):
        for good in breaks:
            server, between = Listener(repeat), Socks(good)
            terminal = Terminal("--url", f"http://127.0.0.1:{server.port}", "--auth-mode", "bearer",
                                env={**AUTH, "ALL_PROXY": f"socks5://127.0.0.1:{between.port}"})
            terminal.until("EXIT=", 14)
            after = flat(terminal.everything())
            say(f"in {where}", f"broken after {good} answers", f"traceback: {'Traceback' in after}", f"token in the report: {TOKEN in after}", terminal.leave())
            between.close()
            server.close()


def everywhere(value, head, run="r1"):
    if "/workflows/" in head:
        return answer({"run_id": "r1", "steps": [{"index": 0, "kind": "action", "type": "T", "summary": "trace " + value}]})
    if " /health" in head:
        return answer({"status": "ok", "cantus_version": value})
    return answer({
        "sessions": [{"id": run, "source": "source " + value, "status": "completed", "event_count": 1, "started_at": ""}],
        "tools": [{"name": "t", "description": "tool " + value, "args_schema": {}}],
        "permissions": {"auth_mode": "bearer", "gated_routes": ["path " + value]},
        "queues": [{"channel": "queue " + value, "kind": "k", "depth": 0, "maxsize": 1}],
        "dataflow": {"nodes": [{"id": "n", "kind": "tool", "label": "node " + value}], "edges": []}})


def echo():
    print("== J8 / K7: a server that sends the credential back; a token of 43 characters, a terminal of 200 columns")
    marks = {"1": ["version", "source", "queue"], "2": ["tool"], "3": ["path"], "4": ["node"], "5": ["trace"]}

    def repeat(head):
        value = re.search(r"(?i)authorization: Bearer ([^\r]+)", head)
        return everywhere(value[1] if value else "-", head)

    server = Listener(repeat)
    terminal = Terminal("--url", f"http://127.0.0.1:{server.port}", "--auth-mode", "bearer", env={"CANTUS_SERVE_BEARER_TOKEN": LONG})
    terminal.until("tok-", 10)
    for key in marks:
        terminal.press(key)
        time.sleep(1.5)
        lines = [line for line in terminal.screen().splitlines() if LONG[:10] in line]
        whole = sum(LONG in line for line in lines)
        say(f"tab {key} ({', '.join(marks[key])})", f"lines with a part of the token: {len(lines)}", f"with all of it: {whole}")
    say(terminal.leave())
    server.close()
    for status, what in (("401 Unauthorized", "detail of a 401"),):
        refusing = Listener(lambda head: answer({"detail": "bad credential: " + re.search(r"Bearer ([^\r]+)", head)[1]}, status))
        terminal = Terminal("--url", f"http://127.0.0.1:{refusing.port}", "--auth-mode", "bearer", env={"CANTUS_SERVE_BEARER_TOKEN": LONG})
        time.sleep(4)
        say(what, f"all of it drawn: {LONG in flat(terminal.screen())}", terminal.leave())
        refusing.close()


# --- a caller of Tools, and the person who watches ------------------------------------------------------------------


def caller():
    print("== J9: a caller with the credential makes its own run hard to read; a real cantus serve per case, where that run is the first")
    for what, body, words in (
        ("control: add(1, 2)", {"a": 1, "b": 2}, ["arg_keys=['a', 'b']"]),
        ("an argument name of 1.1 MB", {"n" * 1_100_000: 1}, ["response too large", "nnnnnnnnnn"]),
        ("an argument name with 5000 spaces", {"left" + " " * 5000 + "right": 1}, ["left"]),
        ("60,000 argument names", {f"k{number:05}": 1 for number in range(60_000)}, ["'k00000'", "response too large"]),
    ):
        port = free()
        with serve(port):
            status = ask(port, "/tools/add", body)[0]
            ask(port, "/tools/add", {"a": 1, "b": 2})
            rollup = len(json.dumps(ask(port, "/introspection")[1]))
            terminal = Terminal("--url", f"http://127.0.0.1:{port}", "--auth-mode", "bearer", env=AUTH)
            up = terminal.until("up ·", 15)
            terminal.press("5")
            shown = [word for word in words if terminal.until(word, 5)]
            say(what, f"answered {status}", f"size of /introspection {rollup}", f"up: {up}", f"Inspector shows {shown}", terminal.leave())

    print("== J10 and J11: a slow Tool, and a run that is pushed out of the server's list")
    port = free()
    with serve(port):
        ask(port, "/tools/add", {"a": 1, "b": 2})
        terminal = Terminal("--url", f"http://127.0.0.1:{port}", "--auth-mode", "bearer", env=AUTH)
        terminal.until("up ·", 15)

        # J10: the server runs a Tool inside its own event loop
        worker = threading.Thread(target=ask, args=(port, "/tools/slow", {"seconds": 14}))
        worker.start()
        seen, end, slowest = set(), time.monotonic() + 13, 0.0
        while time.monotonic() < end:
            text = terminal.screen()
            seen |= {word for word in ("/introspection timed out", "/introspection unreachable", "server unreachable") if word in text}
            begun = time.monotonic()
            terminal.press("2")
            terminal.until("Take a while.", 13)
            slowest = max(slowest, time.monotonic() - begun)
            terminal.press("1")
            time.sleep(0.4)
        worker.join()
        say("J10: a Tool that takes 14 s", f"Dashboard said {sorted(seen)}", f"slowest press of 2: {slowest:.1f} s", f"up again: {terminal.until('up ·', 12)}")

        # J11: 100 later calls push the watched run out of the server's list
        terminal.press("5")
        time.sleep(1)
        before = re.search(r"run (\w{8})", terminal.screen())
        for _ in range(105):
            ask(port, "/tools/add", {"a": 1, "b": 2})
        time.sleep(5)
        after = re.search(r"run (\w{8})", terminal.screen())
        first = ask(port, "/introspection")[1]["sessions"][0]["id"][:8]
        same = bool(before and after and before[1] == after[1])
        say("J11: 105 more calls", f"the Inspector still names the watched run: {same}",
            f"it names the first run of the list, as the list says: {bool(after) and after[1] == first}", terminal.leave())


def hidden():
    print("== J11: what a caller with the credential can make the list of runs say; a real cantus serve")
    port = free()
    with serve(port):
        begun = time.monotonic()
        ask(port, "/tools/slow", {"seconds": 0})
        for _ in range(100):
            ask(port, "/tools/add", {"a": 1, "b": 2})
        spent = time.monotonic() - begun
        listed = [run["source"] for run in ask(port, "/introspection")[1]["sessions"]]
        say("a call of `slow` and 100 of `add`", f"{spent:.2f} s", f"runs listed {len(listed)}", f"`slow` among them: {'tool:slow' in listed}")
    port = free()
    with serve(port):
        for what, body in (("control: a good call", b'{"seconds": 0}'), ("a body that is no JSON", b"{")):
            head = (f"POST /tools/slow HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\nAuthorization: Bearer {TOKEN}\r\n"
                    f"Content-Type: application/json\r\nContent-Length: {len(body)}\r\nConnection: close\r\n\r\n")
            with socket.create_connection(("127.0.0.1", port), 5) as connection:
                connection.sendall(head.encode() + body)
                status = connection.recv(100).split()[1].decode()
            time.sleep(3)
            terminal = Terminal("--url", f"http://127.0.0.1:{port}", "--auth-mode", "bearer", env=AUTH)
            terminal.until("up ·", 15)
            shown = "running 1" in terminal.screen()
            terminal.press("2")
            terminal.until("Take a while.", 5)
            row = next((line for line in terminal.screen().splitlines() if "Take a while." in line), "")
            say(what, f"answered {status}", f"3 s later Health says `running 1`: {shown}", f"Tools marks `slow` as in use: {'active' in row or '●' in row}", terminal.leave())


def load():
    print("== J12: how many connections one dashboard makes in 10 s; a listener that keeps connections open")
    for interval in (2, 0.05, 0.01):
        counts = {"connections": 0, "requests": 0}
        listener = socket.create_server(("127.0.0.1", 0), backlog=128)

        def one(connection, counts=counts):
            with contextlib.suppress(OSError), connection:
                while head := connection.recv(65536):
                    counts["requests"] += head.count(b"GET ")
                    body = b'{"status": "ok"}'
                    connection.sendall(b"HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nContent-Length: %d\r\n\r\n" % len(body) + body)

        def accept(listener=listener, counts=counts):
            while True:
                try:
                    connection, _ = listener.accept()
                except OSError:
                    return
                counts["connections"] += 1
                threading.Thread(target=one, args=(connection,), daemon=True).start()

        threading.Thread(target=accept, daemon=True).start()
        terminal = Terminal("--url", f"http://127.0.0.1:{listener.getsockname()[1]}", "--poll-interval", str(interval))
        terminal.until("up ·", 10)
        begun = dict(counts)
        time.sleep(10)
        say(f"every {interval} s", f"requests {counts['requests'] - begun['requests']}", f"new connections {counts['connections'] - begun['connections']}", terminal.leave())
        with contextlib.suppress(OSError):
            listener.shutdown(socket.SHUT_RDWR)
        listener.close()


def handshake():
    print("== J13 in a terminal: a digit key pressed 40 times, 0.35 s after the last one was handled; server of lag.py; every 2 s")
    lag = pathlib.Path(__file__).with_name("lag.py")
    words = {"3": "auth_mode:", "1": "Health"}
    for kind in ("tls", "tls-long", "tls-long-close"):
        process = subprocess.Popen([sys.executable, "-I", lag, "--server", kind, WORK], stdout=subprocess.PIPE, text=True)
        try:
            port = int(process.stdout.readline())
            terminal = Terminal("--url", f"https://127.0.0.1:{port}", env={"SSL_CERT_FILE": str(WORK / "cert.pem")})
            up, taken = terminal.until("up ·", 20), []
            for number in range(40):
                key, begun = "31"[number % 2], time.monotonic()
                terminal.press(key)
                handled = terminal.until(words[key], 20)
                taken.append(time.monotonic() - begun if handled else 99)
                time.sleep(0.35)
            taken.sort()
            say({"tls": "control: usual key exchange", "tls-long": "10,000 bits, the server keeps connections",
                 "tls-long-close": "10,000 bits, the server closes each"}[kind], f"up: {up}", f"slowest press {taken[-1]:.2f} s",
                f"median {taken[20]:.2f} s", f"over 0.3 s: {sum(one > 0.3 for one in taken)} of 40", terminal.leave())
        finally:
            process.terminate()
            process.wait(10)


def login():
    print("== J6: a mistyped login, no crash; the name `stu` leads to the listener (lookup replaced), as a name on a school network could")
    for what in ("--url http://stu:<digits>", "--url http://stu:<digits>/ab@127.0.0.1", "HTTP_PROXY=http://stu:<digits>/ab@proxy", "control: http://stu:pw@127.0.0.1"):
        other, own = Listener(fixed({"status": "ok"})), Listener(fixed({"status": "ok"}))
        url, env = f"http://127.0.0.1:{own.port}", dict(AUTH)
        if what.startswith("HTTP_PROXY"):
            env["HTTP_PROXY"] = f"http://stu:{other.port}/ab@proxy"
        else:
            url = {"-": f"http://stu:{other.port}" + ("/ab@127.0.0.1" if "@" in what else ""), "c": f"http://stu:pw@127.0.0.1:{own.port}"}[what[0]]
        terminal = Terminal("--url", url, "--auth-mode", "bearer", env=env)
        time.sleep(4)
        say(what, f"the machine called `stu` got {other.got()}", f"the server got {own.got()}", terminal.leave())
        other.close()
        own.close()


def steps():
    print("== J9: argument names of 500 characters and less; a real cantus serve, the run of the caller is the first")
    forged = "[1] observation :: ToolObservation :: ToolObservation tool='add' result_type=int"
    for what, body, word in (("a name of 500 characters before `zz_flag`", {"!" * 500: 1, "zz_flag": 1}, "zz_flag"),
                             ("control: a short name before `zz_flag`", {"!": 1, "zz_flag": 1}, "zz_flag"),
                             ("a name with a step in it", {"a" + " " * 90 + forged: 1}, None)):
        port = free()
        with serve(port):
            status = ask(port, "/tools/add", body)[0]
            terminal = Terminal("--url", f"http://127.0.0.1:{port}", "--auth-mode", "bearer", env=AUTH, width=140)
            terminal.until("up ·", 15)
            terminal.press("5")
            terminal.until("[1] observation", 5)
            time.sleep(0.5)
            lines = [line.strip("│ ") for line in terminal.screen().splitlines()]
            if word:
                say(what, f"answered {status}", f"`{word}` on the screen: {any(word in line for line in lines)}",
                    f"title says `long text cut`: {'long text cut' in terminal.screen()}", terminal.leave())
            else:
                shown = [line[:60] for line in lines if line.startswith("[1]")]
                say(what, f"answered {status}", f"lines that begin with [1]: {shown}", terminal.leave())


def trace_load():
    print("== J16: one run with a very large argument name, and dashboards that ask for its steps at every refresh; a real cantus serve, every 2 s")
    for megabytes, dashboards, first in ((50, 0, True), (50, 1, True), (50, 3, True), (50, 3, False), (10, 3, True), (0, 3, True)):
        port, terminals = free(), []
        with serve(port):
            if not first:
                ask(port, "/tools/add", {"a": 1, "b": 2})
            status = ask(port, "/tools/add", {"\x7f" * (megabytes * 1_000_000) or "a": 1})[0]
            for _ in range(dashboards):
                terminals.append(Terminal("--url", f"http://127.0.0.1:{port}", "--auth-mode", "bearer", env=AUTH))
            time.sleep(3)
            taken, begun = [], time.monotonic()
            while time.monotonic() - begun < 10:
                one = time.monotonic()
                ask(port, "/health")
                taken.append(time.monotonic() - one)
                time.sleep(0.02)
            up = sum("up ·" in terminal.screen() for terminal in terminals)
            waited = sum(one for one in taken if one > 0.05) / (time.monotonic() - begun)
            say(f"name of {megabytes} MB (0: `a`)", f"dashboards {dashboards}", f"that run is {'the first row' if first else 'the second row'}", f"answered {status}",
                f"another client's /health: slowest {max(taken):.2f} s, {waited:.0%} of 10 s spent waiting", f"dashboards that say up: {up}")
            for terminal in terminals:
                terminal.close()


has_framing = (pathlib.Path(cantus.__file__).parent / "tui" / "_framing.py").exists()
print(f"###### {LABEL}: cantus {cantus.__version__}, installed: {'site-packages' in cantus.__file__}, the size and framing checks of this epic: {has_framing}")
if {"crash", "echo_and_crash"} & set(GROUPS) and importlib.util.find_spec("socksio") is None:
    raise SystemExit("crash and echo_and_crash need the package socksio in this environment: without it the TUI does not start, and nothing would be shown")
for group in GROUPS:
    globals()[group]()
