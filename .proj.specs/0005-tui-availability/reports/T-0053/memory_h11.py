"""What h11 alone keeps after 300 answers of one shape; usage: python memory_h11.py <status|tabs|spaces|long|ext|extsp> <size>, with h11 on the path."""

import resource
import sys
import h11

kind, n = sys.argv[1], int(sys.argv[2])
H = b"HTTP/1.1 200 OK\r\n"
L = b"content-length: 2\r\n\r\n{}"
d = {
    "status": b"HTTP/1.1 200 " + b"R" * (n - 15) + b"\r\n" + L,
    "tabs": H + b"x:x" + b"\ty" * n + b"\r\n" + L,
    "spaces": H + b"x:x" + b" y" * n + b"\r\n" + L,
    "long": H + b"x:x" + b" yyyyyyyy" * n + b"\r\n" + L,
    "ext": H
    + b"transfer-encoding: chunked\r\n\r\n2;"
    + b"x" * (n - 4)
    + b"\r\n{}\r\n0\r\n\r\n",
    "extsp": H
    + b"transfer-encoding: chunked\r\n\r\n2"
    + b" ;x" * ((n - 4) // 3)
    + b"\r\n{}\r\n0\r\n\r\n",
}[kind]
if len(d) > 102000:
    print(f"{sys.version[:4]} {kind:6} {n:6}  too long")
    sys.exit()


def one():
    c = h11.Connection(h11.CLIENT)
    c.send(h11.Request(method="GET", target="/", headers=[("host", "x")]))
    c.send(h11.EndOfMessage())
    c.receive_data(d)
    try:
        while not isinstance(c.next_event(), (h11.EndOfMessage,)):
            pass
    except h11.RemoteProtocolError:
        pass


b = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20
for i in range(300):
    one()
print(
    f"{sys.version[:4]} {kind:6} {n:6} +{resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20 - b:4.0f} MB"
)
