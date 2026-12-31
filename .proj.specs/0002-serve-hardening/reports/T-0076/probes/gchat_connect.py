"""Google Chat under a real `cantus serve`: does gRPC print the proxy address? Loopback only (sandbox)."""

import json
import os
import secrets
import signal
import socket
import subprocess
import sys
import tempfile
from cryptography.hazmat.primitives import serialization as s
from cryptography.hazmat.primitives.asymmetric import rsa

SB = '(version 1)(allow default)(deny network-outbound (remote ip "*:*"))(allow network-outbound (remote ip "localhost:*"))'
key = (
    rsa.generate_private_key(65537, 2048)
    .private_bytes(s.Encoding.PEM, s.PrivateFormat.PKCS8, s.NoEncryption())
    .decode()
)
d = tempfile.mkdtemp()
f = d + "/sa.json"
json.dump(
    {
        "type": "service_account",
        "project_id": "p",
        "private_key_id": "x",
        "private_key": key,
        "client_email": "a@b",
        "token_uri": "https://127.0.0.1:9/t",
    },
    open(f, "w"),
)
open(d + "/gchat_mod.py", "w").write(
    "from cantus import Registry\nfrom cantus.serve.channels.googlechat import GoogleChatPubSubChannel\nregistry=Registry()\nchannel=GoogleChatPubSubChannel(%r,'projects/p/subscriptions/s','sp')\n"
    % f
)
for var, form in [
    ("https_proxy", "110123:{P}@127.0.0.1:9"),
    ("http_proxy", "110123:{P}@127.0.0.1:9"),
    ("grpc_proxy", "110123:{P}@127.0.0.1:9"),
    ("https_proxy", "us_er:{P}@127.0.0.1:9"),
    ("https_proxy", "student:{P}@127.0.0.1:9"),
    ("https_proxy", "http://110123:{P}@127.0.0.1:9"),
    ("HTTPS_PROXY", "110123:{P}@127.0.0.1:9"),
]:
    pw = "pw" + secrets.token_hex(6)
    e = {k: v for k, v in os.environ.items() if "proxy" not in k.lower()}
    e[var] = form.format(P=pw)
    e["PYTHONPATH"] = d
    k = socket.socket()
    k.bind(("127.0.0.1", 0))
    port = k.getsockname()[1]
    k.close()
    p = subprocess.Popen(
        [
            "sandbox-exec",
            "-p",
            SB,
            sys.executable,
            "-m",
            "cantus",
            "serve",
            "--registry-import",
            "gchat_mod:registry",
            "--channels",
            "gchat_mod:channel",
            "--port",
            str(port),
        ],
        env=e,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    try:
        p.wait(5)
    except subprocess.TimeoutExpired:
        p.send_signal(signal.SIGINT)
    try:
        o = p.communicate(timeout=8)[0].decode(errors="replace")
    except subprocess.TimeoutExpired:
        p.kill()
        o = p.communicate()[0].decode(errors="replace")
    print(var, form, "password:", o.count(pw), "| lines:", len(o.splitlines()))
    print(
        "   ",
        next(
            (x.replace(pw, "<PW>")[:330] for x in o.splitlines() if pw in x),
            o.strip().splitlines()[-1][:200],
        ),
        "| started:",
        "startup complete" in o,
    )
