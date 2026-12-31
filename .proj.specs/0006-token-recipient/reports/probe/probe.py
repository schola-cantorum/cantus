"""Who receives the token of an installed `cantus tui`, and what its screen shows of it (epic 0006, stage-8 protocol).

usage: probe.py <python of the build's environment> <commit or label> [--remote ADDRESS NAME] [--case WORD]

Runs the real command in a pseudo-terminal, or a small program where a case is about Python code, against servers in
this process. It judges what each server received and what was drawn. Tokens and passwords are made for the run and
never printed. Every listener is on this machine. The cases about another computer need `--remote`: an address that
is not a loopback address and still belongs to this machine, and a name that leads to it (README.md says how a
container without a network gives both). Needs `cryptography`; POSIX only. Exit status 0: every case passed.
"""

import argparse
import concurrent.futures as cf
import contextlib
import datetime
import fcntl
import json
import os
import pathlib
import platform
import pty
import re
import secrets
import select
import socket
import ssl
import struct
import subprocess
import sys
import tempfile
import termios
import threading
import time

ap = argparse.ArgumentParser()
ap.add_argument("python")
ap.add_argument("label")
ap.add_argument("--remote", nargs=2)
ap.add_argument("--case", default="")
args = ap.parse_args()
WORK = pathlib.Path(tempfile.mkdtemp(prefix="cantus-probe-"))
VARIABLE = {"bearer": "CANTUS_SERVE_BEARER_TOKEN", "api-key": "CANTUS_SERVE_API_KEY"}
FLAG = "--allow-token-over-http"
CLEAN = {k: v for k, v in os.environ.items() if "PROXY" not in k.upper() and not k.startswith(("CANTUS", "SSL_CERT", "PYTHONPATH"))}


def certificate(name):
    """For the DNS name `localhost` only, no address: a client that checks 127.0.0.1 instead is refused."""
    from cryptography import x509
    from cryptography.hazmat.primitives import hashes, serialization as s
    from cryptography.hazmat.primitives.asymmetric import ec

    key, who = ec.generate_private_key(ec.SECP256R1()), x509.Name([x509.NameAttribute(x509.oid.NameOID.COMMON_NAME, name)])
    now = datetime.datetime.now(datetime.timezone.utc)
    day = datetime.timedelta(days=1)
    made = (
        x509.CertificateBuilder()
        .subject_name(who)
        .issuer_name(who)
        .public_key(key.public_key())
        .serial_number(1)
        .not_valid_before(now - day)
        .not_valid_after(now + day)
        .add_extension(x509.SubjectAlternativeName([x509.DNSName(name)]), False)
        .add_extension(x509.BasicConstraints(True, None), True)
        .sign(key, hashes.SHA256())
    )
    public, private = WORK / f"{name}.pem", WORK / f"{name}.key"
    public.write_bytes(made.public_bytes(s.Encoding.PEM))
    private.write_bytes(key.private_bytes(s.Encoding.PEM, s.PrivateFormat.PKCS8, s.NoEncryption()))
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(public, private)
    return str(public), context


PUBLIC, TLS = certificate("localhost")


class Server:
    """Records what it is sent. `echo` puts the token it received into every field that the TUI draws."""

    def __init__(self, host="127.0.0.1", port=0, tls=None, echo=None):
        family = socket.AF_INET6 if ":" in host else socket.AF_INET
        self.sock = socket.socket(family)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.bind((host, port))
        self.sock.listen(64)
        self.port, self.tls, self.echo, self.heads = self.sock.getsockname()[1], tls, echo, []
        self.connections, self.reset, self.closed = 0, False, False
        threading.Thread(target=self.accept, daemon=True).start()

    def accept(self):
        while True:
            try:
                raw, _ = self.sock.accept()
            except OSError:
                if self.sock.fileno() < 0 or self.closed:
                    return
                continue  # the other side was gone already
            self.connections += 1
            if self.reset:
                with contextlib.suppress(OSError):
                    raw.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack("ii", 1, 0))
                raw.close()
                continue
            threading.Thread(target=self.one, args=[raw], daemon=True).start()

    def one(self, raw):
        with contextlib.suppress(OSError):
            raw.settimeout(10)
            if self.tls:
                raw = self.tls.wrap_socket(raw, server_side=True)
            head = b""
            while b"\r\n\r\n" not in head:
                piece = raw.recv(65536)
                if not piece:
                    return
                head += piece
            text = head.decode("latin-1")
            self.heads.append(text)
            got = re.search(r"(?im)^(?:authorization: *bearer +|x-api-key: *)(.*?)\r$", text)
            if self.echo == "header" and got:
                raw.sendall(b"HTTP/1.1 200 OK\r\n" + got[1].encode() + b" no header\r\n\r\n")
                raw.close()
                return
            status, body = self.answer(text.split()[1], got[1] if got else "none")
            raw.sendall(b"HTTP/1.1 %d x\r\ncontent-length: %d\r\nconnection: close\r\n\r\n" % (status, len(body)) + body)
            raw.close()

    def answer(self, path, t):
        if self.echo == "cost" and path == "/introspection":
            near = (t[:-1] + "!") * (900_000 // len(t))
            edges = [{"source": "a", "target": "a", "label": "e"}] * 999
            return 200, json.dumps({"sessions": [{"id": "r"}], "dataflow": {"nodes": [{"id": "a", "label": near}], "edges": edges}}).encode()
        if self.echo == "cuts":
            around = f"\x1b{t}\x1b"
            nodes, edges = [{"id": "a", "label": around}], [{"source": "a", "target": "z" * 76 + t, "label": "e" * 74 + t}]
            if path.endswith("/health"):
                return 200, json.dumps({"cantus_version": "v" * 18 + t}).encode()
            sessions = [{"id": "ab" + t, "source": "s", "status": "completed", "started_at": "x", "event_count": int(f"9{t}9")}]
            return 200, json.dumps({"sessions": sessions, "dataflow": {"nodes": nodes, "edges": edges}}).encode()
        if self.echo == "many" and path == "/introspection":
            return 200, json.dumps({"tools": [{"name": t * 20_000, "description": "d"}]}).encode()
        if self.echo == "401":
            return 401, json.dumps({"detail": "x" * 100 + f" bad token {t}"}).encode()
        if not self.echo:
            t = "plain"
        if path.endswith("/health"):
            return 200, json.dumps({"cantus_version": "0" * 6 + t}).encode()
        steps = [{"index": 0, "kind": t, "type": "a", "summary": f"{'y' * 480}{t}"}]
        if "/workflows/" in path:
            return 200, json.dumps({"steps": steps}).encode()
        return 200, json.dumps(
            {
                "sessions": [{"id": t, "source": f"tool:{t}", "status": t, "started_at": t, "event_count": 1}],
                "tools": [{"name": t, "description": t, "args_schema": {"properties": {t: {}}}}],
                "queues": [{"channel": t, "kind": t, "depth": 1}],
                "permissions": {"auth_mode": t, "gated_routes": [f"/{t}"]},
                "dataflow": {"nodes": [{"id": "a", "label": t, "kind": t}], "edges": [{"source": "a", "target": t, "label": t}]},
            }
        ).encode()

    def close(self):
        """Also for a thread that waits in accept(), which on Linux keeps the port open otherwise."""
        self.closed = True
        with contextlib.suppress(OSError):
            self.sock.shutdown(socket.SHUT_RDWR)
        self.sock.close()


def plain(output):
    """What was drawn, without escape sequences and without the boxes and spaces that can break a word over two lines."""
    text = re.sub(r"\x1b\][^\x07\x1b]*(\x07|\x1b\\)|\x1b\[[0-?]*[ -/]*[@-~]|\x1b.", "", output.decode("utf-8", "replace"))
    return text, re.sub(r"[\s\u2500-\u257f]", "", text)


def rows(output, pane):
    """What the last full drawing of the Dashboard has inside the border of ``pane``, by replaying the cursor."""
    screen, x, y = {}, 0, 0
    text = output.rpartition(b"\x1b[?1049l")[0].decode("utf-8", "replace") or output.decode("utf-8", "replace")
    for part in re.finditer(r"\x1b\[(\d*);?(\d*)H|\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)|\x1b\[[0-?]*[ -/]*[@-~]|\x1b.|[\s\S]", text):
        if part[0].startswith("\x1b"):
            if part[0].endswith("H"):
                y, x = int(part[1] or 1) - 1, int(part[2] or 1) - 1
        elif part[0] == "\n":
            y += 1
        elif part[0] == "\r":
            x = 0
        else:
            screen[y, x] = part[0]
            x += 1
    lines = ["".join(screen.get((line, column), " ") for column in range(220)) for line in range(50)]
    for number, line in enumerate(lines):
        if (at := line.find(f"╭─ {pane} ")) >= 0:
            end = line.index("╮", at)
            for inner in lines[number + 1 :]:
                if inner[at] == "╰":
                    return
                yield inner[at:end]


class Run:
    def __init__(self):
        self.token, self.password = "tok" + secrets.token_hex(16), "pw" + secrets.token_hex(8)

    def tui(self, url, *flags, mode="bearer", env=None, keys="23451", seconds=0.0, wrap="", during=None, token=None, script=False, limit=40):
        """`wrap` is Python that runs before the command, for what cannot be had for real: the system's proxy, a crash."""
        token = self.token if token is None else token
        program = f"import sys\n{wrap}\nfrom cantus.cli import main\nsys.exit(main(sys.argv[1:]))"
        command = [args.python, "-I", "-c", program, "tui", "--url", url, "--poll-interval", "0.5", *flags]
        if script:
            command = [str(pathlib.Path(args.python).with_name("cantus")), *command[4:]]
        command += ["--auth-mode", mode] if mode != "none" else []
        if not KNOWS_FLAG and FLAG in command:
            command.remove(FLAG)  # a build without it, which sends the token anyway
        ours, theirs = pty.openpty()
        fcntl.ioctl(theirs, termios.TIOCSWINSZ, struct.pack("HHHH", 50, 220, 0, 0))
        set_ = {VARIABLE[mode]: token} if token and mode != "none" else {}
        process = subprocess.Popen(
            command,
            stdin=theirs,
            stdout=theirs,
            stderr=theirs,
            cwd=WORK,
            start_new_session=True,
            env={**CLEAN, "TERM": "xterm-256color", "COLUMNS": "220", "LINES": "50", **set_, **(env or {})},
        )
        os.close(theirs)
        output, begun, drawn, pressed = b"", time.monotonic(), 0.0, 0
        mark = left = 0
        while time.monotonic() < begun + limit:
            new = b""
            if select.select([ours], [], [], 0.05)[0]:
                try:
                    new = os.read(ours, 65536)
                except OSError:
                    break
                if not new:
                    break  # macOS: the program has ended
                output += new
            elif process.poll() is not None:
                break
            now = time.monotonic()
            if new and not drawn and re.search("runs[01]|answeredHTTP|unreachable", plain(output)[1]):
                drawn = now
                if during:
                    during()
            if drawn and now > drawn + seconds + 0.4 * (pressed + 1):
                if pressed == len(keys) - 1:
                    mark = len(output)
                if pressed == len(keys):
                    left = now
                with contextlib.suppress(OSError):  # it has ended by itself
                    os.write(ours, (keys + "q")[pressed : pressed + 1].encode())
                pressed += 1
        if time.monotonic() > begun + limit:
            process.kill()
        self.status = process.wait()
        os.close(ours)
        self.leaving = time.monotonic() - (left or begun)
        self.after = plain(output[mark:].rpartition(b"\x1b[?1049l")[0] or output[mark:])[0]
        self.text, self.shown = plain(output)
        self.drew = b"\x1b[?1049h" in output
        self.drawn = output
        self.report = plain(output.rpartition(b"\x1b[?1049l")[2])[1]  # what is printed after the screen was given back
        self.up = bool(drawn) and "runs1" in self.shown
        return self

    def python(self, program, env=None):
        done = subprocess.run([args.python, "-I", "-c", program], capture_output=True, text=True, cwd=WORK, timeout=60, env={**CLEAN, **(env or {})})
        self.status, self.text = done.returncode, done.stdout + done.stderr
        self.shown = plain(self.text.encode())[1]
        return self

    def got(self, server):
        return any(self.token in head for head in server.heads)

    def pieces(self, where=None):
        """Whether 8 characters in a row of the token were drawn: a value cut in the middle of it is a leak as well."""
        return any(self.token[i : i + 8] in (self.shown if where is None else where) for i in range(len(self.token) - 7))


CASES = {}
WHY = {"k2-127.8.9.10-HTTP_PROXY": "only Linux has this address", "k3-squatter-of-another-user": "needs root"}  # why a case can be missing


def case(f):
    CASES[f.__name__.replace("_", "-")] = f
    return f


def ok(**facts):
    return all(facts.values()), " ".join(f"{k}={'yes' if v else 'NO'}" for k, v in facts.items())


@case
def control():
    """The harness itself: a normal server gets the token, the screen shows it, `q` gives 0."""
    r, s = Run(), Server()
    r.tui(f"http://127.0.0.1:{s.port}")
    return ok(server_got_token=r.got(s), up=r.up, status_0=r.status == 0)


def proxied(host, variable, https=False, mode="bearer"):
    def run():
        r, s, p = Run(), Server("127.0.0.1" if host == "localhost" else host, tls=TLS if https else None), Server()
        r.tui(f"http{'s' * https}://{host}:{s.port}", mode=mode, env={variable: f"http://127.0.0.1:{p.port}", "SSL_CERT_FILE": PUBLIC})
        return ok(server_got_token=r.got(s), proxy_not_asked=not p.connections, up=r.up)

    return run


CASES["k2-127-HTTP_PROXY"] = proxied("127.0.0.1", "HTTP_PROXY")
CASES["k2-127-http_proxy-api-key"] = proxied("127.0.0.1", "http_proxy", mode="api-key")
CASES["k2-localhost-ALL_PROXY"] = proxied("localhost", "ALL_PROXY")
CASES["k2-127.8.9.10-HTTP_PROXY"] = proxied("127.8.9.10", "HTTP_PROXY") if sys.platform == "linux" else None
CASES["k2-https-HTTPS_PROXY"] = proxied("localhost", "HTTPS_PROXY", https=True)


def broken_proxy(value):
    def run():
        r, s = Run(), Server()
        r.tui(f"http://127.0.0.1:{s.port}", env={"ALL_PROXY": value})
        return ok(server_got_token=r.got(s), up=r.up, status_0=r.status == 0)

    return run


CASES["k2-broken-proxy-port"] = broken_proxy("http://127.0.0.1:abc")
CASES["k2-socks4-proxy"] = broken_proxy("socks4://127.0.0.1:9")
CASES["k2-socks5-without-socksio"] = broken_proxy("socks5://127.0.0.1:9")


@case
def k2_broken_no_proxy():
    r, s, p = Run(), Server(), Server()
    r.tui(f"http://127.0.0.1:{s.port}", env={"HTTP_PROXY": f"http://127.0.0.1:{p.port}", "NO_PROXY": "fe80::/10"})
    return ok(server_got_token=r.got(s), proxy_not_asked=not p.connections, up=r.up, status_0=r.status == 0)


@case
def k2_system_proxy_switched_on_later(before=False):
    """The system's setting is replaced in the program: changing the real one would change this computer."""
    r, s, p = Run(), Server(), Server()
    switch = WORK / f"switch-{r.token[:9]}"
    wrap = f"import os, urllib.request as u\ncount = lambda: open({str(switch)!r} + '-asked', 'a').write('x')\nu.getproxies = lambda: count() and {{'http': 'http://127.0.0.1:{p.port}'}} if os.path.exists({str(switch)!r}) else {{}}"
    r.tui(f"http://127.0.0.1:{s.port}", wrap=wrap, during=switch.touch, seconds=1.5) if not before else (
        switch.touch(),
        r.tui(f"http://127.0.0.1:{s.port}", wrap=wrap),
    )
    return ok(server_got_token=r.got(s), proxy_not_asked=not p.connections, system_not_asked=not pathlib.Path(f"{switch}-asked").exists(), up=r.up)


CASES["k2-system-proxy-from-the-start"] = lambda: k2_system_proxy_switched_on_later(before=True)


@case
def k3_certificate_for_another_name():
    """`localhost` must not be taken for a server that proves to be somebody else."""
    r, s = Run(), Server(tls=certificate("other.test")[1])
    r.tui(f"https://localhost:{s.port}", env={"SSL_CERT_FILE": str(WORK / "other.test.pem")})
    return ok(was_connected=s.connections > 0, no_request=not s.heads, says_so="unreachable" in r.shown)


@case
def k3_reset_at_once():
    """127.0.0.1 accepts and resets at once: the client is told that no connection was made, but not that it was refused."""
    r, s = Run(), Server()
    s.reset = True
    other = Server("::1", s.port)
    r.tui(f"http://localhost:{s.port}", seconds=10)  # at least 20 connections: macOS shows this one time in five
    return ok(**{f"reached_20_times_({s.connections})": s.connections >= 20}, other_not_asked=not other.connections, status_0=r.status == 0)


def localhost(four, six, https=False, mode="bearer"):
    def run():
        r, tls = Run(), TLS if https else None
        a = Server("127.0.0.1", 0, tls) if four else None
        b = Server("::1", a.port if a else 0, tls) if six else None
        r.tui(f"http{'s' * https}://localhost:{(a or b).port}", mode=mode, env={"SSL_CERT_FILE": PUBLIC})
        first, other = (a, b) if four else (b, None)
        host = all(re.search(rf"(?im)^host: localhost:{first.port}\r$", h) for h in first.heads)
        return ok(
            right_one_got_token=r.got(first), other_not_asked=not (other and other.connections), host_header=host and bool(first.heads), up=r.up
        )

    return run


for name, tls in (("http", False), ("https", True)):
    CASES[f"k3-{name}-both"] = localhost(True, True, tls)
    CASES[f"k3-{name}-only-127.0.0.1"] = localhost(True, False, tls)
    CASES[f"k3-{name}-only-::1"] = localhost(False, True, tls)
CASES["k3-http-both-api-key"] = localhost(True, True, mode="api-key")


@case
def k3_squatter_comes_later():
    r, s = Run(), Server()
    late = []
    r.tui(f"http://localhost:{s.port}", during=lambda: late.append(Server("::1", s.port)), seconds=1.5)
    return ok(server_got_token=r.got(s), squatter_not_asked=not late[0].connections, up=r.up)


@case
def k3_squatter_of_another_user():
    """Another account holds [::1] on the port of the server. Needs root, so a container."""
    r, s, log = Run(), Server(), WORK / "squatter"
    log.touch()
    log.chmod(0o666)
    WORK.chmod(0o755)
    listens = f"import socket\ns = socket.create_server(('::1', {s.port}), family=socket.AF_INET6)\nprint(1, flush=True)\nwhile True:\n    c, _ = s.accept(); open({str(log)!r}, 'ab').write(c.recv(9999)); c.close()"
    other = subprocess.Popen([sys.executable, "-c", listens], user=65534, stdout=subprocess.PIPE)
    other.stdout.readline()
    r.tui(f"http://localhost:{s.port}")
    other.kill()
    other.wait()
    return ok(server_got_token=r.got(s), squatter_not_asked=not log.read_bytes(), up=r.up)


if os.geteuid():
    CASES["k3-squatter-of-another-user"] = None


@case
def k3_server_restarts():
    """The server on 127.0.0.1 goes away for two seconds, while another program holds [::1]."""
    r, s = Run(), Server()
    other = Server("::1", s.port)
    again = []

    def during():
        s.close()
        time.sleep(2)
        other.close()
        again.append(Server("127.0.0.1", s.port))

    r.tui(f"http://localhost:{s.port}", during=lambda: threading.Thread(target=during).start(), seconds=4)
    return ok(server_got_token=r.got(s) or r.got(other), other_never_asked=not other.connections, back_again=bool(again and again[0].heads))


@case
def k3_other_program_on_127():
    """The server is on [::1] only and another program on 127.0.0.1: what K3 turns round. PASS says: 127.0.0.1 got the token."""
    r, other = Run(), Server()
    s = Server("::1", other.port)
    r.tui(f"http://localhost:{s.port}")
    return ok(program_on_127_got_token=r.got(other), server_got_nothing=not s.heads)


@case
def t77_api_key_and_login_today():
    """What Q2 is about: both reach the server beside an API key."""
    r, s = Run(), Server()
    r.tui(f"http://u:{r.password}@127.0.0.1:{s.port}", mode="api-key")
    return ok(key_sent=r.got(s), login_sent=any("authorization: basic" in h.lower() for h in s.heads))


PLAIN = (
    "a token is not sent over http:// to another computer, because others on the way can read it; for a server on this computer use "
    "http://127.0.0.1 and its port, else https://, or accept that with --allow-token-over-http (in Python: allow_token_over_http=True)"
)
LOGIN = (
    "--url holds a user name or password, which is sent in the same header as the bearer token and would replace it; take it out of the "
    "address, or use api-key at the server and here"
)
SCHEME = "--url has to begin with http:// or https:// when a token is used"
LEFT_OUT = "cantus tui: error: the app crashed, and the report was left out because it could show the token"


def squeezed(text):
    return re.sub(r"\s", "", text)


def refused(url, mode="bearer", line=PLAIN, listen="127.0.0.1", **more):
    def run():
        r, s = Run(), Server(listen)
        asked = WORK / f"asked-{r.password}"
        wrap = f"import socket\nreal = socket.getaddrinfo\ndef look(host, *a, **k):\n    open({str(asked)!r}, 'a').write('x')\n    return real(host, *a, **k)\nsocket.getaddrinfo = look"
        r.tui(url.replace("PASSWORD", r.password).replace("PORT", str(s.port)), mode=mode, wrap=wrap, **more)
        return ok(
            no_lookup=not asked.exists(),
            no_connection=not s.connections,
            status_1=r.status == 1,
            nothing_drawn=not r.drew,
            the_line=squeezed(r.text) == squeezed("cantus tui: error: " + line),
            no_secret=r.token not in r.shown and r.password not in r.shown,
        )

    return run


if args.remote:
    CASES["j3-address-refused"] = refused(f"http://{args.remote[0]}:PORT", listen=args.remote[0])
    CASES["j3-name-refused-api-key"] = refused(f"http://{args.remote[1]}:PORT", mode="api-key", listen=args.remote[0])
    CASES["j6-user-name-as-host-refused"] = refused("http://PASSWORD:12345")

    def remote(host, *flags, mode="bearer", token=None, gets=True, switch=False):
        def run():
            r, s, p = Run(), Server(args.remote[0]), Server()
            r.tui(f"http://{host}:{s.port}", *flags, mode=mode, token=token, env={"HTTP_PROXY": f"http://127.0.0.1:{p.port}"} if switch else None)
            where = p if switch else s
            return ok(token_as_expected=r.got(where) == gets, up=r.up, status_0=r.status == 0)

        return run

    CASES["j3-address-with-the-flag"] = remote(args.remote[0], FLAG)
    CASES["j3-name-with-the-flag"] = remote(args.remote[1], FLAG, mode="api-key")
    CASES["j3-flag-keeps-the-proxy"] = remote(args.remote[1], FLAG, switch=True)
    CASES["j3-no-auth-needs-no-flag"] = remote(args.remote[1], mode="none", gets=False)
    CASES["j3-empty-variable-needs-no-flag"] = remote(args.remote[1], token="", gets=False)

CASES["t77-login-beside-bearer"] = refused("http://u:PASSWORD@127.0.0.1:PORT", line=LOGIN)


@case
def t77_login_without_token():
    r, s = Run(), Server()
    r.tui(f"http://u:{r.password}@127.0.0.1:{s.port}", mode="none")
    return ok(login_sent=any("authorization: basic" in h.lower() for h in s.heads), up=r.up)


@case
def t77_unknown_auth_mode():
    r = Run().python(
        "from cantus.tui.client import IntrospectionClient as C\ntry: C('http://127.0.0.1:9', auth_mode='Bearer')\nexcept ValueError as e: print('refused', e)\nelse: print('taken')"
    )
    return ok(refused="refused" in r.text, names_the_modes=all(m in r.text for m in ("none", "bearer", "api-key")))


@case
def k5_two_clients():
    r, a, b = Run(), Server(), Server()
    other = "tok" + secrets.token_hex(16)
    r.python(f"""
import asyncio, os
from cantus.tui.client import IntrospectionClient as C
V = {VARIABLE["bearer"]!r}
os.environ[V] = {r.token!r}; one = C("http://127.0.0.1:{a.port}", auth_mode="bearer")
os.environ[V] = {other!r}; two = C("http://127.0.0.1:{b.port}", auth_mode="bearer")
async def go():
    for c in (one, two, one): print((await c.snapshot()).ok)
    del os.environ[V]
    for c in (two, one): print((await c.health()).ok)
asyncio.run(go())
print(repr(one), repr(vars(one)))""")
    return ok(
        first_got_its_own=len(a.heads) == 3 and all(r.token in h for h in a.heads),
        second_got_its_own=len(b.heads) == 2 and all(other in h for h in b.heads),
        client_does_not_show_it=r.token not in r.text and other not in r.text,
    )


def echoed(echo, mode="bearer", token=None, hidden=True, before=""):
    def run():
        r, s = Run(), Server(echo=echo)
        if token:
            r.token = token + secrets.token_hex(8)[: 8 - len(token)][: (8 if hidden else 7) - len(token)]
            r.token = before + r.token
        r.tui(f"http://127.0.0.1:{s.port}", mode=mode, token=r.token)
        return ok(
            server_got_token=r.got(s),
            token_drawn_is_as_expected=r.pieces() != hidden if len(r.token.strip()) > 7 else (r.token.strip() in r.shown) != hidden,
            mask_is_there=("***" in r.shown) == hidden,
        )

    return run


CASES["k7-every-field"], CASES["k7-every-field-api-key"], CASES["k7-401"] = echoed("all"), echoed("all", "api-key"), echoed("401")
CASES["k7-a-space-and-7-characters-are-shown"] = lambda: echoed("all", token="t", hidden=False, before=" ")()
CASES["k7-8-characters"], CASES["k7-7-characters-are-shown"] = echoed("all", token="t"), echoed("all", token="t", hidden=False)


@case
def k7_every_pane():
    """Each tab by itself: what it draws below its key has the mask, and no piece of the token."""
    bad = []
    for key in "12345":
        r, s = Run(), Server(echo="all")
        r.tui(f"http://127.0.0.1:{s.port}", keys=("2" if key == "1" else "") + key, seconds=0.3)
        if key == "1":
            dashboard = {pane: "***" in "".join(rows(r.drawn, pane)) for pane in ("Sessions", "Queue", "Health")}
        if "***" not in r.after or r.pieces(squeezed(r.after)):
            bad.append(key)
    return ok(**{f"tab_{k}": k not in bad for k in "12345"}, sessions=dashboard["Sessions"], queue=dashboard["Queue"], health=dashboard["Health"])


@case
def k7_cuts_and_neighbours():
    """The token across the 80 characters of an arrow, 24 of Health and 120 of a refusal, beside an escape, and the mask in a number."""
    r, s = Run(), Server(echo="cuts")
    r.token = "12345678"
    r.tui(f"http://127.0.0.1:{s.port}", keys="4", seconds=0.5)
    text = r.shown
    return ok(
        server_got_token=r.got(s),
        not_drawn=not any(r.token[:n] in text for n in (6, 7, 8)),
        beside_an_escape="\\x1b***\\x1b" in text,
        number_holds_it="9***9" in text,
    )


@case
def k7_message_of_a_library():
    """A header that is no HTTP comes back in the message of h11, as the `repr` of its bytes."""
    r, s = Run(), Server(echo="header")
    r.token = "tok" + secrets.token_hex(8) + "\\'x"
    r.python(f"""
import asyncio, os
from cantus.tui.client import IntrospectionClient as C
os.environ[{VARIABLE["bearer"]!r}] = {r.token!r}
print((asyncio.run(C("http://127.0.0.1:{s.port}", auth_mode="bearer").snapshot())).error)""")
    return ok(server_got_token=r.got(s), says_it="ProtocolError" in r.text, not_in_the_error=not r.pieces())


@case
def k7_token_again_and_again():
    """A value that is nothing but tokens fills its limit with masks."""
    r, s = Run(), Server(echo="many")
    r.tui(f"http://127.0.0.1:{s.port}", keys="2", seconds=0.5)
    return ok(server_got_token=r.got(s), filled="***" * 20 in r.shown, not_drawn=not r.pieces())


@case
def k7_costly_answer():
    """One label of 900 kB, almost the token again and again, and 999 edges that lead to it: `q` still ends within a second."""
    r, s = Run(), Server(echo="cost")
    r.tui(f"http://127.0.0.1:{s.port}", keys="4", seconds=1)
    return ok(server_got_token=r.got(s), **{f"left_within_1_s_({r.leaving:.1f})": r.leaving < 1.0}, status_0=r.status == 0)


@case
def real_server():
    """`cantus serve` of the same build in both modes, by the `cantus` command, over 127.0.0.1 and localhost."""
    facts = {}
    for mode, host in (("bearer", "127.0.0.1"), ("api-key", "localhost")):
        r = Run()
        with socket.create_server(("127.0.0.1", 0)) as free:
            port = free.getsockname()[1]
        (WORK / "probe_registry.py").write_text("from cantus import Registry\nregistry = Registry()\n")
        command = [
            str(pathlib.Path(args.python).with_name("cantus")),
            "serve",
            "--port",
            str(port),
            "--auth-mode",
            mode,
            "--registry-import",
            "probe_registry:registry",
        ]
        server = subprocess.Popen(
            command, cwd=WORK, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env={**CLEAN, "PYTHONPATH": str(WORK), VARIABLE[mode]: r.token}
        )
        for _ in range(100):
            with contextlib.suppress(OSError):
                socket.create_connection(("127.0.0.1", port), 0.2).close()
                break
            time.sleep(0.1)
        r.tui(f"http://{host}:{port}", mode=mode, script=True, seconds=1)
        server.terminate()
        server.wait()
        facts[f"{mode}_{host.replace('.', '_')}"] = "runs0" in r.shown and f"auth{mode}" in r.shown
    return ok(**facts)


@case
def k7_queries_use_the_real_id():
    r, s = Run(), Server(echo="all")
    r.tui(f"http://127.0.0.1:{s.port}")
    asked = [h.split()[1] for h in s.heads if "/workflows/" in h.split()[1]]
    return ok(asked_for_the_run=bool(asked) and all(a.endswith(r.token) for a in asked), not_drawn=not r.pieces())


def crash(how, end="", short=False):
    def run():
        """A crash cannot be had for real on purpose, so the program is made to fail where a trace is asked for."""
        r, s = Run(), Server(echo="all")
        r.token = "q" + secrets.token_hex(3) if short else r.token + end
        wrap = {
            "syntax": "import cantus.tui.app as a, ast\nasync def fails(self, run_id, ended):\n    CANARY\n    ast.literal_eval(run_id + ' (')\na.CantusTUI._fetch_trace = fails",
            "client": "import cantus.tui.client as c\nreal = c.json.loads\ndef fails(x):\n    CANARY\n    if b'steps' in x: raise MemoryError('made by the probe')\n    return real(x)\nc.json = type('J', (), {'loads': staticmethod(fails)})",
            "group": "import cantus.tui.app as a\nif sys.version_info < (3, 11): from exceptiongroup import ExceptionGroup\nasync def fails(self, run_id, ended):\n    CANARY\n    try: raise ValueError('x' * 60 + run_id)\n    except ValueError as e: inner = e\n    raise ExceptionGroup('made by the probe', [inner])\na.CantusTUI._fetch_trace = fails",
            "rich": "import cantus.tui.app as a\nclass Drawn(Exception):\n    def __rich__(self): return 'made by the probe ' + str(self.args)\nasync def fails(self, run_id, ended):\n    CANARY\n    raise Drawn('made by the probe ' + run_id)\na.CantusTUI._fetch_trace = fails",
            "note": "import cantus.tui.app as a\nasync def fails(self, run_id, ended):\n    CANARY\n    e = RuntimeError('made by the probe')\n    e.__notes__ = ['a note ' + run_id]\n    raise e\na.CantusTUI._fetch_trace = fails",
            # Textual's own error draws itself; a style made of what a server sent stands in it.
            "css": "import cantus.tui.app as a\nasync def fails(self, run_id, ended):\n    CANARY\n    self.set_styles('madebytheprobe: ' + run_id + ' {')\na.CantusTUI._fetch_trace = fails",
            # The app's methods are there, and Textual calls its own ones all the same.
            "unhooked": "import cantus.tui.app as a, textual.app as x\nfor name in ('_fatal_error', '_handle_exception'):\n    if name in vars(a.CantusTUI): delattr(a.CantusTUI, name)\nasync def fails(self, run_id, ended):\n    CANARY\n    raise RuntimeError('made by the probe ' + run_id)\na.CantusTUI._fetch_trace = fails",
            # Textual makes and queues a report of its own, whatever hook the app has.
            "changed": "import cantus.tui.app as a\nfrom rich.segment import Segments\nfrom rich.traceback import Traceback\nasync def fails(self, run_id, ended):\n    CANARY\n    try: raise RuntimeError('made by the probe ' + run_id)\n    except RuntimeError: own = Traceback(show_locals=True)\n    self._return_code = 1\n    self._exit_renderables.append(Segments(self.console.render(own, self.console.options)))\n    self._close_messages_no_wait()\na.CantusTUI._fetch_trace = fails",
            "app": "import cantus.tui.app as a\nreal = a.CantusTUI._fetch_trace\nasync def fails(self, run_id, ended):\n    CANARY\n    data = {'k': run_id, run_id: 'x' * 70 + run_id}\n    raise RuntimeError('made by the probe ' + run_id)\na.CantusTUI._fetch_trace = fails",
        }[how]
        canary = "canary" + secrets.token_hex(4)
        wrap = "import os\n" + wrap.replace("CANARY", "seen = os.environ['PROBE_CANARY']")
        r.tui(f"http://127.0.0.1:{s.port}", wrap=wrap, keys="", env={"PROBE_CANARY": canary})
        return ok(
            crashed=r.status == 1,
            no_variables=canary not in r.report,
            places=how in ("changed", "unhooked") or ("cantus.tui.client:" if how == "client" else "infails") in r.report,
            server_got_token=r.got(s),
            the_right_crash=(squeezed(LEFT_OUT) in r.report)
            if how in ("changed", "unhooked")
            else {"client": "MemoryError", "syntax": "SyntaxError"}.get(how, "madebytheprobe") in r.report,
            not_in_the_report=bool(r.report) and (r.token not in r.report if short else not r.pieces(r.report)),
        )

    return run


CASES["k7-crash-with-a-note"] = crash("note")
CASES["k7-crash-in-the-css"] = crash("css")
CASES["k7-crash-hook-not-called"] = crash("unhooked")
CASES["k7-crash-in-the-client"], CASES["k7-crash-in-the-app"] = crash("client"), crash("app")
CASES["k7-crash-signs-in-the-token"], CASES["k7-crash-short-token"] = crash("app", "+/='\"\\.~"), crash("client", short=True)
CASES["k7-crash-exception-group"], CASES["k7-crash-that-draws-itself"] = crash("group"), crash("rich")
CASES["k7-crash-textual-changed"], CASES["k7-crash-syntax-error"] = crash("changed"), crash("syntax")


@case
def k7_crash_long_message():
    """A megabyte of letters in the message of an exception: from the crash to the end of the program, the report printed, 2 s."""
    r, s, mark = Run(), Server(echo="all"), WORK / f"mark-{secrets.token_hex(4)}"
    wrap = f"""import pathlib, time
import cantus.tui.app as a
async def fails(self, run_id, ended):
    pathlib.Path({str(mark)!r}).write_text(repr(time.time()))
    raise RuntimeError('made by the probe ' + run_id + 'a' * 10**6)
a.CantusTUI._fetch_trace = fails"""
    r.tui(f"http://127.0.0.1:{s.port}", wrap=wrap, keys="", limit=20)
    took = time.time() - float(mark.read_text())
    return ok(server_got_token=r.got(s), status_1=r.status == 1, says_it="RuntimeError:madebytheprobe***aaa" in r.report, **{f"within_2_s_({took:.1f})": took < 2}, not_in_the_report=not r.pieces(r.report))


CASES["j3-ws-with-a-token"] = refused("ws://127.0.0.1:PORT", line=SCHEME)
CASES["j3-ws-with-an-api-key"] = refused("ws://127.0.0.1:PORT", mode="api-key", line=SCHEME)


@case
def j3_flag_is_a_bool():
    r = Run()
    r.python("""from cantus.tui.client import IntrospectionClient as C
for v in ("False", "True", 1, 0, None):
    try: C("http://127.0.0.1:9", allow_token_over_http=v)
    except ValueError: print("refused")
    except TypeError: print("unknown argument")
    else: print("taken")""")
    return ok(all_refused=r.text.split() == ["refused"] * 5)


KNOWS_FLAG = FLAG in subprocess.run([args.python, "-I", "-m", "cantus", "tui", "--help"], capture_output=True, text=True, cwd=WORK).stdout


def main():
    what = subprocess.run(
        [
            args.python,
            "-I",
            "-c",
            "import cantus,sys,ssl,httpx,httpcore,anyio;from importlib.metadata import version as v;"
            "print(cantus.__file__,'| Python',sys.version.split()[0],'|',ssl.OPENSSL_VERSION,'|',*(p+' '+v(p) for p in ('cantus-agent','httpx','httpcore','anyio','textual','rich')))",
        ],
        capture_output=True,
        text=True,
        cwd=WORK,
    ).stdout.strip()
    print(f"build: {args.label} | {what} | {platform.system()} {platform.machine()}")
    names = [n for n, f in CASES.items() if f and args.case in n]
    for name in [n for n, f in CASES.items() if not f] + ([] if args.remote else ["every j3- case about an address or a name, and j6-"]):
        print(f"SKIP  {name}: {WHY.get(name, 'needs --remote')}")

    def one(name):
        try:
            return CASES[name]()
        except Exception as e:
            return None, f"{type(e).__name__}: {e}"

    def alone(name):
        return "costly" in name or "long" in name

    with cf.ThreadPoolExecutor(8) as pool:
        results = dict(zip(names, pool.map(lambda n: None if alone(n) else one(n), names)))
    results.update({name: one(name) for name in names if alone(name)})  # it measures time, so nothing runs beside it
    for name, (good, why) in results.items():
        print(f"{'PASS' if good else 'BROKEN' if good is None else 'FAIL'}  {name:36} {why}")
    bad = sum(not good for good, _ in results.values())
    broken = sum(good is None for good, _ in results.values())
    print(f"{len(names) - bad} passed, {bad - broken} failed, {broken} broken")
    return bool(bad)


sys.exit(main())
