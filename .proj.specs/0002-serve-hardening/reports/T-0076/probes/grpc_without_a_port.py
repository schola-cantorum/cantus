"""What gRPC says for a proxy without a port: refused at the default port, or no such host."""

import subprocess
import sys
import os

C = """
import grpc
c=grpc.insecure_channel("target.invalid:9")
try: c.unary_unary("/a/b")(b"",timeout=2)
except grpc.RpcError as e: print(repr(e.details())[:200])
"""
for v in [
    "http://u:S@127.0.0.1",
    "http://u:S@127.0.0.1\n",
    "http://u:S@127.0.0.1 ",
    "http://u:S@127.0.0.1:",
    "http://u:S@localhost\n",
    "http://u:S@localhost",
    "http://u:S@127.0.0.1/ ",
]:
    e = {k: x for k, x in os.environ.items() if "proxy" not in k.lower()}
    e["https_proxy"] = v
    print(
        repr(v),
        subprocess.run(
            [sys.executable, "-c", C], env=e, capture_output=True, text=True
        ).stdout.strip()[:210],
    )
