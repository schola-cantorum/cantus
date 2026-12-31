"""What the process holds after 60 answers with a long line; usage: python memory.py <status|tabs|plain> <characters> [pieces]."""
import asyncio
import resource
import sys

from cantus.tui.client import IntrospectionClient

KIND, SIZE, PIECES = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 1
REASON = b"R" * SIZE if KIND == "status" else b"OK"
VALUE = {"status": b"y", "tabs": b"\ty" * (SIZE // 2), "plain": b"y" * SIZE}[KIND]
ANSWER = b"HTTP/1.1 200 " + REASON + b"\r\nx: " + VALUE + b"\r\ncontent-length: 2\r\n\r\n{}"
UNIT = 2**20 if sys.platform == "darwin" else 2**10


async def answer(reader, writer):
    try:
        await reader.readuntil(b"\r\n\r\n")
        step = -(-len(ANSWER) // PIECES)
        for at in range(0, len(ANSWER), step):
            writer.write(ANSWER[at : at + step])
            await writer.drain()
            await asyncio.sleep(0.02 if PIECES > 1 else 0)
    except OSError:
        pass
    writer.close()


async def main():
    server = await asyncio.start_server(answer, "127.0.0.1", 0)
    client = IntrospectionClient(f"http://127.0.0.1:{server.sockets[0].getsockname()[1]}")

    def held():
        return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / UNIT

    await client.health()
    first = held()
    for _ in range(59):
        result = await client.health()
    print(f"{KIND:6} {SIZE:6} characters in {PIECES} piece(s): after 1 answer {first:4.0f} MB, after 60 {held():4.0f} MB; {(result.error or 'taken')[:75]}")


asyncio.run(main())
