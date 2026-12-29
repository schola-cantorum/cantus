"""real `cantus serve` with bad settings; counts secrets in whole output."""

import os
import secrets
import subprocess
import sys
import base64
import signal
import socket
import threading
from concurrent.futures import ThreadPoolExecutor

py = sys.argv[1]
SB = '(version 1)(allow default)(deny network-outbound (remote ip "*:*"))(allow network-outbound (remote ip "localhost:*"))'


def free():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


def fakeproxy(reply):
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    s.listen(20)

    def loop():
        while True:
            c, _ = s.accept()
            c.recv(4096)
            c.sendall(reply)
            c.close()

    threading.Thread(target=loop, daemon=True).start()
    return s.getsockname()[1]


P407 = fakeproxy(b"HTTP/1.1 407 No\r\nContent-Length: 0\r\n\r\n")
PJUNK = fakeproxy(b"HTTP/1.1 200 OK\r\n\r\njunkjunk")


def case(name, env, channel, log=None, secs=4):
    pw = "pw" + secrets.token_hex(6)
    user = "us" + secrets.token_hex(4)
    tok = "tk" + secrets.token_hex(16)
    e = {
        k: v
        for k, v in os.environ.items()
        if "proxy" not in k.lower() and k not in ("SSL_CERT_FILE",)
    }
    e.update(
        {k: v.format(U=user, P=pw, C=free(), A=P407, J=PJUNK) for k, v in env.items()}
    )
    e["P_TOK"] = tok
    e["PYTHONPATH"] = os.getcwd()
    if log:
        e["PROBE_LOG"] = log
    port = free()
    cmd = [
        "sandbox-exec",
        "-p",
        SB,
        py,
        "-m",
        "cantus",
        "serve",
        "--registry-import",
        "reg:registry",
        "--port",
        str(port),
    ]
    if channel:
        cmd += ["--channels", channel]
    p = subprocess.Popen(
        cmd, env=e, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, cwd=os.getcwd()
    )
    try:
        p.wait(secs)
        st = p.returncode
    except subprocess.TimeoutExpired:
        p.send_signal(signal.SIGINT)
        st = "runs"
    out = p.communicate(timeout=20)[0].decode()
    b = base64.b64encode(f"{user}:{pw}".encode()).decode()
    n = {
        "pw": out.count(pw),
        "user": out.count(user),
        "b64": out.count(b),
        "tok": out.count(tok),
        "tok8": out.count(tok[:8]),
    }
    lines = out.strip().splitlines()
    show = (
        [line for line in lines if any(x in line for x in (pw, user, tok[:8]))][:2]
        or [line for line in lines if "unexpected" in line][:1]
        or lines[-1:]
    )
    for a, bb in ((pw, "<PW>"), (user, "<USER>"), (tok, "<TOK>"), (tok[:8], "<TOK8>")):
        show = [s.replace(a, bb) for s in show]
    return f"{name:34} st={st} lines={len(lines)} {n}\n      " + "\n      ".join(
        s[:220] for s in show
    )


C = "disc:channel"
cs = [
    ("no @host", {"HTTPS_PROXY": "http://{U}:{P}"}, None),
    ("port abc", {"HTTPS_PROXY": "http://{U}:{P}@127.0.0.1:abc"}, None),
    ("raw / in pw", {"HTTP_PROXY": "http://{U}:x{P}/y@127.0.0.1:9"}, None),
    ("socks4", {"ALL_PROXY": "socks4://{U}:{P}@127.0.0.1:9"}, None),
    ("socks5 no socksio", {"ALL_PROXY": "socks5://{U}:{P}@127.0.0.1:9"}, None),
    ("no_proxy v6", {"NO_PROXY": "fe80::/10"}, None),
    ("SSL_CERT_FILE", {"SSL_CERT_FILE": "/nope/ca.pem"}, None),
    ("disc no scheme", {"HTTPS_PROXY": "{U}:{P}@127.0.0.1:{C}"}, C),
    ("disc query", {"HTTPS_PROXY": "http://{U}:{P}@127.0.0.1:{C}/?x"}, C),
    ("disc WSS_PROXY port", {"WSS_PROXY": "http://{U}:{P}"}, C),
    ("disc WSS_PROXY sch", {"WSS_PROXY": "{U}:{P}@127.0.0.1:1"}, C),
    ("disc user only", {"HTTPS_PROXY": "http://{P}@127.0.0.1:{C}"}, C),
    ("disc closed port", {"HTTPS_PROXY": "http://{U}:{P}@127.0.0.1:{C}"}, C),
    ("disc 407", {"HTTPS_PROXY": "http://{U}:{P}@127.0.0.1:{A}"}, C),
    ("disc junk TLS", {"HTTPS_PROXY": "http://{U}:{P}@127.0.0.1:{J}"}, C),
    ("disc port 99999", {"HTTPS_PROXY": "http://{U}:{P}@127.0.0.1:99999"}, C),
    ("disc socks WSS", {"WSS_PROXY": "socks5://{U}:{P}@127.0.0.1:{C}"}, C),
    ("disc 407 DEBUG", {"HTTPS_PROXY": "http://{U}:{P}@127.0.0.1:{A}"}, C, "DEBUG"),
]
print(
    subprocess.run(
        [
            py,
            "-c",
            "import websockets,httpx,fastapi,sys;print(sys.version.split()[0],'ws',websockets.__version__,'httpx',httpx.__version__,'fastapi',fastapi.__version__)",
        ],
        capture_output=True,
        text=True,
    ).stdout
)
with ThreadPoolExecutor(3) as ex:
    for r in ex.map(lambda c: case(*c), cs):
        print(r)
