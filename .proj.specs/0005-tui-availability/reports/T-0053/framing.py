"""29 shapes of hostile framing through the real client: processor time for each, and what the client says.

usage, from the repository root: .venv/bin/python <this file>
"""

import asyncio
import os
import sys
import time

sys.path.insert(0, os.getcwd())

from cantus.tui.client import IntrospectionClient  # noqa: E402
from tests.tui.loopback import serve  # noqa: E402

N = 90_000
H = b"HTTP/1.1 200 OK\r\n"
C = H + b"transfer-encoding: chunked\r\n\r\n"
SHAPES = {
    "spaces nul": H+b"a:"+b" "*N+b"\0\r\n\r\n",
    "tabs vt": H+b"a:"+b"\t"*N+b"\x0b\r\n\r\n",
    "x sp": H+b"a: "+b"x "*(N//2)+b"\0\r\n\r\n",
    "98 sp x repeated": H+b"".join(b"a%d:"%i+b" " * 98+b"\0\r\n" for i in range(900))+b"\r\n",
    "98 sp ok repeated": H+b"".join(b"a%d:"%i+b" " * 98+b"x\r\n" for i in range(900))+b"\r\n",
    "value then sp": H+b"a: b"+b" "*N+b"\0\r\n\r\n",
    "name": H+b"a"*N+b"\0:\r\n\r\n",
    "no colon sp": H+b" "*N+b"\0\r\n\r\n",
    "reason": b"HTTP/1.1 200 "+b" "*N+b"\0\r\n\r\n",
    "status sp": b"HTTP/1.1"+b" "*N+b"\0\r\n\r\n",
    "folds": H+b"a:\n"+b" \n"*(N//2)+b" \0\r\n\r\n",
    "folds x": H+b"a: b\n"+b" x\n"*(N//3)+b"\r\n",
    "many": H+b"a:\n"*(N//3)+b"\r\n",
    "many cl": H+b"content-length: 2\r\n"*(N//20)+b"\r\n{}",
    "cl commas": H+b"content-length: "+b"2,"*(N//2)+b"2\r\n\r\n{}",
    "te": H+b"transfer-encoding: "+b"x,"*(N//2)+b"\r\n\r\n",
    "chunk sp": C+b"5"+b" "*N+b"\0\r\n",
    "chunk ext": C+b"5;"+b" "*N+b"\0\r\n",
    "chunk ext, lone LF": C + b"5;" + b" " * N + b"\nx\r\n",
    "chunk ext x, lone LF": C + b"5;a" + b"\t" * N + b"\nx\r\n",
    "98 sp x in a chunk line": C + b"5;" + (b" " * 98 + b"x") * 900 + b"\n\r\n",
    "spaces in the body": H + b"content-length: 90003\r\n\r\n[1" + b" " * N + b"]",
    "trailer": C+b"0\r\na:"+b" "*N+b"\0\r\n\r\n",
    "set-cookie eq": H+b"set-cookie: "+b"a=b;"*(N//4)+b"\r\n\r\n",
    "ctype": H+b"content-type: "+b"a;"*(N//2)+b"\r\ncontent-length: 2\r\n\r\n{}",
    "enc commas": H+b"content-encoding: "+b","*N+b"\r\ncontent-length: 2\r\n\r\n{}",
    "link": H+b"link: "+b"<"*N+b"\r\ncontent-length: 2\r\n\r\n{}",
    "one byte crlf": b"\r\n"*(N//2),
    "lf": b"\n"*N,
}


async def main():
    for name, answer in SHAPES.items():

        async def script(peer, answer=answer):
            await peer.request()
            await peer.send(answer)

        async with serve(script) as server:
            client = IntrospectionClient(f"http://127.0.0.1:{server.port}", timeout=1)
            start = time.thread_time()
            result = await client.snapshot()
            print(f"{name:22}{time.thread_time() - start:6.2f} s  {(result.error or 'ok')[:70]}", flush=True)


asyncio.run(main())
