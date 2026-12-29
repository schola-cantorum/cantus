"""What gRPC prints for a proxy value; with and without the channel option."""

import subprocess
import sys
import os

code = """
import grpc,sys
o=[("grpc.enable_http_proxy",0)] if sys.argv[1]=="1" else []
c=grpc.insecure_channel("10.255.255.1:9",options=o)
try: c.unary_unary("/a/b")(b"",timeout=.4)
except grpc.RpcError as e: print("RPC",e.code().name,(e.details() or "").replace("\\n"," ")[:150])
"""
SB = '(version 1)(allow default)(deny network-outbound (remote ip "*:*"))(allow network-outbound (remote ip "localhost:*"))'
from concurrent.futures import ThreadPoolExecutor  # noqa: E402

V = [
    "student:SEC@127.0.0.1:9",
    "110123:SEC@127.0.0.1:9",
    "us_er:SEC@h:9",
    "STU:SEC@127.0.0.1:9",
    "STU@127.0.0.1:9",
    "127.0.0.1:9",
    "http://STU:SEC",
    "https://STU:SEC@127.0.0.1:9",
    "socks5://STU:SEC@127.0.0.1:9",
    "//STU:SEC@127.0.0.1:9",
    ":SEC@h",
    " http://STU:SEC@127.0.0.1:9",
    "http://STU:SEC@127.0.0.1:9",
    "http://STU:SEC@127.0.0.1:abc",
    "http:STU:SEC@127.0.0.1:9",
    "http://",
    "http://STU:SEC@",
]
V += [
    f"http://STU:a{c}SEC@127.0.0.1:9"
    for c in [
        "|",
        "\\",
        "[",
        "]",
        '"',
        "%zz",
        "%",
        " ",
        "é",
        "/",
        "?",
        "#",
        "@",
        ":",
        "<",
        "^",
        "{",
        "`",
        "\t",
    ]
]


def run(v, opt):
    e = {k: x for k, x in os.environ.items() if "proxy" not in k.lower()}
    e["https_proxy"] = v
    r = subprocess.run(
        ["sandbox-exec", "-p", SB, sys.executable, "-c", code, opt],
        env=e,
        capture_output=True,
        text=True,
    )
    return r.stdout + r.stderr


def one(v):
    a, b = run(v, "0"), run(v, "1")
    hit = [
        line
        for line in a.splitlines()
        if "http_proxy_mapper" in line or "SEC" in line or "STU" in line or "student" in line
    ]
    def f(o):
        return (
            "LEAK"
            if any(x in o for x in ("SEC", "STU", "student", "us_er", "110123"))
            else "-"
        )
    return f"{v!r:46} today={f(a):5} option={f(b):5} mapper={'yes' if 'http_proxy_mapper' in a else 'no '} {(hit or [''])[0].split('] ')[-1][:170]}"


with ThreadPoolExecutor(3) as ex:
    print("\n".join(ex.map(one, V)))
