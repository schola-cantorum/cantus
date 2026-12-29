import asyncio
import io
import logging
import socket
import threading
import httpx

buf = io.StringIO()
logging.basicConfig(stream=buf, level="DEBUG")
# SOCKS5 server that takes a login then closes
s = socket.socket()
s.bind(("127.0.0.1", 0))
s.listen(5)


def loop():
    while True:
        c, _ = s.accept()
        c.recv(99)
        c.sendall(b"\x05\x02")
        c.recv(99)
        c.sendall(b"\x01\x00")
        c.recv(99)
        c.close()


threading.Thread(target=loop, daemon=True).start()


async def main():
    async with httpx.AsyncClient(
        proxy=f"socks5://student:SECRETPW@127.0.0.1:{s.getsockname()[1]}"
    ) as c:
        try:
            await c.get("https://example.invalid/")
        except Exception as e:
            print("socks", type(e).__name__, str(e)[:80])
    print([line[:260] for line in buf.getvalue().splitlines() if "SECRETPW" in line])
    # two addresses, nobody listens
    k = socket.socket()
    k.bind(("127.0.0.1", 0))
    p = k.getsockname()[1]
    k.close()
    try:
        await asyncio.open_connection("localhost", p)
    except OSError as e:
        print("two addresses:", type(e).__name__, e.errno, e)


asyncio.run(main())
