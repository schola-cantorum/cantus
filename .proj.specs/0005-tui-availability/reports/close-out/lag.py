"""J13 and J14: how long one refresh holds the event loop, in which the keys are handled, with a hostile server.

usage: <env>/bin/python -I lag.py <label>      (the server is this file again, in a process of its own)

The real app with the real client, in Textual's pilot (no terminal: what drawing on one costs is not in the numbers).
"""

import asyncio
import base64
import json
import os
import pathlib
import socket
import ssl
import subprocess
import sys
import tempfile
import time


# As long as OpenSSL takes: 10,000 bits. It is no prime, which nothing here needs: only the time counts. A group with a
# name, such as ffdhe8192, costs far less, because OpenSSL knows that a short exponent is enough for it.
MODULUS = (1 << 9999) + int.from_bytes(b"close-out" * 130, "big") * 2 + 1


def der(tag, raw):
    size = len(raw)
    return bytes([tag]) + (bytes([size]) if size < 128 else b"\x82" + size.to_bytes(2, "big")) + raw


def certificate(work):
    subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-keyout", work / "key.pem", "-out", work / "cert.pem",
                    "-days", "2", "-subj", "/CN=localhost", "-addext", "subjectAltName=IP:127.0.0.1"], check=True, capture_output=True)
    numbers = b"".join(der(2, n.to_bytes(n.bit_length() // 8 + 1, "big")) for n in (MODULUS, 2))
    (work / "dh.pem").write_text("-----BEGIN DH PARAMETERS-----\n" + base64.encodebytes(der(0x30, numbers)).decode() + "-----END DH PARAMETERS-----\n")


def answers(large):
    """What the paths answer: (roll-up, health, trace). `large`: 1 MiB each, every pane full of values that differ."""
    letters = iter([chr(code) for code in range(0x4E00, 0x9FA0)] * 40)
    count, size = (110, 490) if large else (2, 5)

    def text():
        return "".join(next(letters) for _ in range(size))

    def full(value):
        body = json.dumps(value, ensure_ascii=False).encode()
        return body[:-1] + b',"more":[' + b"[]," * ((1_048_500 - len(body)) // 3) + b"0]}" if large else body

    several = range(count)
    return (
        full({"sessions": [{"id": f"r{n}", "source": text(), "status": "completed", "event_count": 1, "started_at": ""} for n in several],
              "tools": [{"name": f"t{n}", "description": text(), "args_schema": {}} for n in several],
              "permissions": {"auth_mode": "none", "gated_routes": [text() for _ in several]}, "queues": [],
              "dataflow": {"nodes": [{"id": str(n), "kind": "tool", "label": text()} for n in several], "edges": []}}),
        full({"status": "ok", "cantus_version": "9"}),
        full({"run_id": "r0", "steps": [{"index": n, "kind": "action", "type": "T", "summary": text()} for n in several]}),
    )


async def server(kind, work):
    if not (work / "dh.pem").exists():
        certificate(work)
    rollup, health, trace = answers(kind == "large")
    context, seen = None, set()
    if kind.startswith("tls"):
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.load_cert_chain(work / "cert.pem", work / "key.pem")
        context.maximum_version = ssl.TLSVersion.TLSv1_2
        if kind.startswith("tls-long"):
            context.set_ciphers("DHE-RSA-AES128-GCM-SHA256")
            context.load_dh_params(work / "dh.pem")
    connections = rollups = 0

    async def one(reader, writer):
        nonlocal connections, rollups
        connections += 1
        if context:
            seen.add(writer.get_extra_info("cipher")[0])
        try:
            while head := await reader.readuntil(b"\r\n\r\n"):
                body = trace if b"/workflows/" in head else health if b" /health" in head else rollup
                if b" /stop" in head:
                    body = json.dumps([connections - 1, rollups, sorted(seen)]).encode()
                rollups += body is rollup
                writer.write(b"HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nContent-Length: %d\r\n\r\n" % len(body) + body)
                await writer.drain()
                if kind.endswith("close"):
                    return writer.close()
        except (asyncio.IncompleteReadError, OSError):
            writer.close()

    listening = await asyncio.start_server(one, "127.0.0.1", 0, ssl=context)
    print(listening.sockets[0].getsockname()[1], flush=True)
    await listening.serve_forever()


def stop(port, kind, work):
    """What the server counted: its connections, and the ciphers."""
    connection = socket.create_connection(("127.0.0.1", port), 5)
    if kind.startswith("tls"):
        connection = ssl.create_default_context(cafile=work / "cert.pem").wrap_socket(connection, server_hostname="127.0.0.1")
    with connection:
        connection.sendall(b"GET /stop HTTP/1.1\r\nHost: x\r\n\r\n")
        return json.loads(connection.recv(65536).partition(b"\r\n\r\n")[2])


async def measure(url, presses=6):
    from cantus.tui.app import CantusTUI

    gaps, done = [], False

    async def watch():
        last = time.perf_counter()
        while not done:
            await asyncio.sleep(0.001)
            now = time.perf_counter()
            gaps.append(now - last)
            last = now

    app = CantusTUI(url=url, poll_interval=3600)
    async with app.run_test(size=(140, 40)) as pilot:
        await asyncio.sleep(2)
        up = "up ·" in app.query_one("#health").body
        watching = asyncio.create_task(watch())
        begun = time.perf_counter()
        for _ in range(presses):
            await pilot.press("r")
            await asyncio.sleep(2)
        spent, done = time.perf_counter() - begun, True
        await watching
        title = app.query_one("#sessions").border_title
    long = [gap for gap in gaps if gap > 0.05]
    return (f"up after 2 s: {up} | Sessions title {str(title)!r} | longest hold {max(gaps):.2f} s | holds over 0.05 s: {len(long)}, "
            f"together {sum(long):.1f} of {spent:.0f} s ({sum(long) / spent:.0%})")


def main():
    if sys.argv[1] == "--server":
        return asyncio.run(server(sys.argv[2], pathlib.Path(sys.argv[3])))
    for name in list(os.environ):
        if "proxy" in name.lower() or name.startswith("CANTUS"):
            del os.environ[name]
    work = pathlib.Path(tempfile.mkdtemp())
    certificate(work)
    os.environ["SSL_CERT_FILE"] = str(work / "cert.pem")
    print("######", sys.argv[1])
    for kind, what in (("small", "J14 control: small answers"), ("large", "J14: 1 MiB for each answer, all panes full"),
                       ("tls", "J13 control: https, usual key exchange"), ("tls-long", "J13: 10,000 bits, the server keeps connections"),
                       ("tls-long-close", "J13: 10,000 bits, the server closes each")):
        process = subprocess.Popen([sys.executable, "-I", __file__, "--server", kind, work], stdout=subprocess.PIPE, text=True)
        try:
            port = int(process.stdout.readline())
            result = asyncio.run(measure(f"{'https' if kind.startswith('tls') else 'http'}://127.0.0.1:{port}"))
            connections, rollups, ciphers = stop(port, kind, work)
            print(f"{what} | {result} | connections {connections}, refreshes {rollups} | {', '.join(ciphers) or 'no TLS'}", flush=True)
        finally:
            process.terminate()
            process.wait(10)


if __name__ == "__main__":
    main()
