"""A transport that nobody closed is collected after its server closed: does Server._wakeup run twice?

Usage: python asyncio-server-warning.py <number of connections>; 1 is the control, 2 shows the warning.
"""
import asyncio
import gc
import socket
import sys
import warnings

warnings.simplefilter("ignore")
seen = []
sys.unraisablehook = lambda u: seen.append(f"{type(u.exc_value).__name__}: {u.exc_value}")


async def main():
    kept = []

    class Cycle:
        """Only the collector ends it, so weak references go before __del__ runs."""

    class P(asyncio.Protocol):
        def connection_made(self, transport):
            transport.pause_reading()
            kept.append(transport)

    loop = asyncio.get_running_loop()
    server = await loop.create_server(P, "127.0.0.1", 0)
    many = int(sys.argv[1])
    clients = [socket.create_connection(server.sockets[0].getsockname()) for _ in range(many)]
    while len(kept) < many:
        await asyncio.sleep(0.01)
    await asyncio.sleep(0.05)
    kind = type(getattr(server, "_clients", None)).__name__
    gc.disable()
    cycle = Cycle()
    cycle.me = cycle
    cycle.transports = list(kept)
    kept.clear()
    cycle = None
    server.close()
    await asyncio.sleep(0)
    gc.collect()
    for client in clients:
        client.close()
    return kind


print(sys.version.split()[0], sys.argv[1], "clients:", asyncio.run(main()), "unraisable:", seen)
