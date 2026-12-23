"""Send a raw HTTP/1.1 request with no Host header, or with two, and print the status line and body."""
import socket
import sys

port, mode = int(sys.argv[1]), sys.argv[2]
body = b'{"a": 1, "b": 2}'
hosts = {"none": b"", "two": b"Host: 127.0.0.1\r\nHost: attacker.example\r\n", "two-same": b"Host: 127.0.0.1\r\nHost: 127.0.0.1\r\n"}[mode]
request = (
    b"POST /tools/add HTTP/1.1\r\n" + hosts + b"Content-Type: application/json\r\n"
    b"Content-Length: " + str(len(body)).encode() + b"\r\nConnection: close\r\n\r\n" + body
)
with socket.create_connection(("127.0.0.1", port), timeout=5) as conn:
    conn.sendall(request)
    data = b""
    while chunk := conn.recv(4096):
        data += chunk
head, _, payload = data.partition(b"\r\n\r\n")
print(f"{mode}: {head.splitlines()[0].decode()} | server header: "
      f"{[line.decode() for line in head.splitlines() if line.lower().startswith(b'server:')]} | body: {payload.decode()!r}")
