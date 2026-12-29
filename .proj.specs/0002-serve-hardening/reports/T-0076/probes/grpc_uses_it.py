"""Which addresses gRPC really uses as a proxy: a proxy on loopback notes each CONNECT."""

import os
import socket
import subprocess
import sys
import threading

CODE = """
import grpc
channel = grpc.insecure_channel("target.invalid:9")
try:
    channel.unary_unary("/a/b")(b"", timeout=1.5)
except grpc.RpcError:
    pass
"""
listener = socket.socket()
listener.bind(("127.0.0.1", 0))
listener.listen(9)
port = listener.getsockname()[1]
seen = []


def serve():
    while True:
        client, _ = listener.accept()
        seen.append(client.recv(4096).split(b"\r\n")[0].decode(errors="replace"))
        client.sendall(b"HTTP/1.1 502 No\r\n\r\n")
        client.close()


threading.Thread(target=serve, daemon=True).start()
for form in [
    "http://u:SECRET@127.0.0.1:{p}",
    "http://u:SECRET@127.0.0.1:{p}/",
    "http://u:SECRET@127.0.0.1:{p}/a b",
    "http://u:SECRET@127.0.0.1:{p} ",
    "http://u:SECRET@127.0.0.1:{p}\n",
    "http://u:SECRET@127.0.0.1:{p}\r\n",
    "http://u:SECRET@127.0.0.1:{p}\t",
    "http://u:SECRET@127.0.0.1:{p} \n ",
    "http://u:SECRET@127.0.0.1:{p}x",
    "http://u:SECRET@127.0.0.1: {p}",
    "http://u:SECRET@127.0.0.1:+{p}",
    "http://u:SECRET@127.0.0.1:0{p}",
    "http://u:SECRET@127.0.0.1 :{p}",
    "http://u:SECRET@ 127.0.0.1:{p}",
    " http://u:SECRET@127.0.0.1:{p}",
    "http://u:SECRET@127.0.0.1:{p}/?a=b",
    "http://u:SECRET@127.0.0.1:{p}#x",
    "HTTP://u:SECRET@127.0.0.1:{p}",
    "http://u:a@SECRET@127.0.0.1:{p}",
    "http://u:a%40SECRET@127.0.0.1:{p}",
    "http://u:a%2FSECRET@127.0.0.1:{p}",
    "http://u:a%3ASECRET@127.0.0.1:{p}",
    "http://u%3ASECRET",
    "http://[u:SECRET]",
    "http://[u:SECRET]:{p}",
    "http://u:010203SECRET",
    "http://u:SECRET@127.0.0.1\n",
    "http://u:SECRET@127.0.0.1:",
    "http://u:SECRET@127.0.0.1:{p}\v",
]:
    seen.clear()
    env = {k: v for k, v in os.environ.items() if "proxy" not in k.lower()}
    env["https_proxy"] = form.format(p=port)
    done = subprocess.run([sys.executable, "-c", CODE], env=env, capture_output=True, text=True)
    printed = "prints the address" if "SECRET" in done.stdout + done.stderr else "-"
    print(f"{form!r:45} {'USED ' + seen[0] if seen else 'not used':40} {printed}")
