"""TLS 1.2 servers for T-0069, each in a process of its own, a thread for each connection. Needs pyOpenSSL (only here), with cryptography<47:
the OpenSSL 4 of later ones quietly takes a small group in place of the one that it is given.

usage: <env>/bin/python -I servers.py <folder> <kind>      prints its port

kind is a list joined with "+": `usual` (ECDHE) or `dhe` (a group of 10,000 bits), `chain` (a costly certificate chain),
`close` (one answer for each connection), `again` (asks for renegotiation 5 ms after the last one, until the client is gone), `once` (asks for one, then answers),
`proxy` (a forward proxy for http:// that answers itself, and a tunnel for CONNECT).
"""

import base64
import datetime
import ipaddress
import json
import pathlib
import select
import socket
import sys
import threading
import time

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import NameOID
from OpenSSL import SSL

# The longest that OpenSSL takes. No prime, which nothing here needs: only its length counts.
MODULUS = (1 << 9999) + int.from_bytes(b"close-out" * 130, "big") * 2 + 1
LINKS = 69  # as many as fit into OpenSSL's 100 kB
COUNT = {"connections": 0, "again": 0, "refused": 0, "requests": 0}


def der(tag, raw):
    size = len(raw)
    return bytes([tag]) + (bytes([size]) if size < 128 else b"\x82" + size.to_bytes(2, "big")) + raw


def pem(key):
    return key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption())


def make(folder):
    """`usual`: a certificate that signs itself. `chain`: a root, LINKS authorities whose key has an exponent of 3071 bits, a leaf."""
    now = datetime.datetime.now(datetime.timezone.utc)

    def signed(name, key, issuer, issuer_key, authority):
        def named(text):
            return x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, text)])

        built = (x509.CertificateBuilder().subject_name(named(name)).issuer_name(named(issuer)).public_key(key.public_key())
                 .serial_number(x509.random_serial_number()).not_valid_before(now - datetime.timedelta(hours=1))
                 .not_valid_after(now + datetime.timedelta(days=2))
                 .add_extension(x509.BasicConstraints(ca=authority, path_length=None), critical=True)
                 .add_extension(x509.SubjectKeyIdentifier.from_public_key(key.public_key()), critical=False)
                 .add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(issuer_key.public_key()), critical=False))
        if authority:
            built = built.add_extension(x509.KeyUsage(True, False, False, False, False, True, True, False, False), critical=True)
        if name == "localhost":
            names = [x509.DNSName("localhost"), x509.IPAddress(ipaddress.ip_address("127.0.0.1"))]
            built = built.add_extension(x509.SubjectAlternativeName(names), critical=False)
        return built.sign(issuer_key, hashes.SHA256()).public_bytes(serialization.Encoding.PEM)

    root, leaf = (rsa.generate_private_key(65537, 2048) for _ in range(2))
    numbers = rsa.generate_private_key(65537, 3072).private_numbers()
    p, q = numbers.p, numbers.q
    phi, d = (p - 1) * (q - 1), 65537
    while True:  # the usual two exponents, swapped, so that checking a signature is the dear half
        try:
            e = pow(d, -1, phi)
            break
        except ValueError:
            d += 2
    dear = rsa.RSAPrivateNumbers(p, q, d, d % (p - 1), d % (q - 1), pow(q, -1, p), rsa.RSAPublicNumbers(e, p * q)).private_key()
    usual = signed("localhost", leaf, "localhost", leaf, True)
    top = signed("root", root, "root", root, True)
    links, issuer, issuer_key = [], "root", root
    for n in range(LINKS):
        links.append(signed(f"a{n}", dear, issuer, issuer_key, True))
        issuer, issuer_key = f"a{n}", dear
    last = signed("localhost", leaf, issuer, issuer_key, False)
    folder.joinpath("trusted.pem").write_bytes(usual + top)
    folder.joinpath("usual.pem").write_bytes(usual)
    folder.joinpath("chain.pem").write_bytes(last + b"".join(reversed(links)))
    folder.joinpath("key.pem").write_bytes(pem(leaf))
    numbers = b"".join(der(2, n.to_bytes(n.bit_length() // 8 + 1, "big")) for n in (MODULUS, 2))
    body = base64.encodebytes(der(0x30, numbers)).decode()
    folder.joinpath("dh.pem").write_text(f"-----BEGIN DH PARAMETERS-----\n{body}-----END DH PARAMETERS-----\n")


def context(folder, kind):
    made = SSL.Context(SSL.TLS_SERVER_METHOD)
    made.set_max_proto_version(SSL.TLS1_2_VERSION)
    made.use_certificate_chain_file(str(folder / ("chain.pem" if "chain" in kind else "usual.pem")))
    made.use_privatekey_file(str(folder / "key.pem"))
    made.set_cipher_list(b"DHE-RSA-AES128-GCM-SHA256" if "dhe" in kind else b"ECDHE-RSA-AES128-GCM-SHA256")
    made.set_options(SSL.OP_NO_TICKET)  # with a session to resume, a renegotiation costs nothing
    made.set_session_cache_mode(SSL.SESS_CACHE_OFF)
    if "dhe" in kind:
        made.load_tmp_dh(str(folder / "dh.pem"))
    return made


ANSWERS = {
    "/health": {"status": "ok", "cantus_version": "9"},
    "/introspection": {"sessions": [{"id": "r0", "source": "s", "status": "completed", "event_count": 1, "started_at": ""}], "tools": [],
                       "permissions": {}, "queues": [], "dataflow": {"nodes": [], "edges": []}},
    "/count": COUNT,
}


def pump(one, two):
    """Bytes both ways between a TLS connection and a socket."""
    while True:
        if not one.pending():
            ready, _, _ = select.select([one, two], [], [], 10)
            if not ready:
                return
            if two in ready:
                data = two.recv(65536)
                if not data:
                    return
                one.sendall(data)
                continue
        data = one.recv(65536)
        two.sendall(data)


def again(link, raw, once):
    """Asks for one renegotiation after the other, or for one. Ends with an exception, when the client leaves or refuses."""
    raw.setblocking(False)
    while True:
        time.sleep(0.005)
        link.renegotiate()
        while link.renegotiate_pending():
            try:  # the first call sends the wish; it takes both calls to get through the handshake
                link.do_handshake()
                link.recv(1)
            except SSL.WantReadError:
                if link.renegotiate_pending() and not select.select([raw], [], [], 10)[0]:
                    raise OSError("the client is silent") from None
            except SSL.WantWriteError:
                select.select([], [raw], [], 10)
        COUNT["again"] += 1
        if once:
            raw.setblocking(True)
            return


def talk(made, raw, kind):
    link = SSL.Connection(made, raw)
    link.set_accept_state()
    raw.settimeout(None)
    link.do_handshake()
    COUNT["connections"] += 1
    head = b""
    while True:
        while b"\r\n\r\n" not in head:
            head += link.recv(65536)
        first, _, head = head.partition(b"\r\n\r\n")
        method, target = first.split(b" ")[:2]
        path = "/" + target.decode().split("://")[-1].partition("/")[2]
        if method == b"CONNECT":
            host, port = target.rsplit(b":", 1)
            with socket.create_connection((host.decode(), int(port))) as other:
                link.sendall(b"HTTP/1.1 200 OK\r\n\r\n")
                return pump(link, other)
        COUNT["requests"] += path != "/count"
        if {"again", "once"} & set(kind) and path != "/count":
            again(link, raw, "once" in kind)
        body = json.dumps(ANSWERS.get(path, {"run_id": "r0", "steps": []})).encode()
        link.sendall(b"HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nContent-Length: %d\r\n\r\n" % len(body) + body)
        if "close" in kind:
            link.shutdown()
            return


def main():
    folder, kind = pathlib.Path(sys.argv[1]), sys.argv[2].split("+")
    made = context(folder, kind)
    listener = socket.create_server(("127.0.0.1", 0), backlog=64)
    print(listener.getsockname()[1], flush=True)

    def one(raw):
        with raw:
            try:
                talk(made, raw, kind)
            except SSL.Error as exc:
                COUNT["refused"] += "renegotiation" in str(exc)
                if "-v" in sys.argv:
                    print(repr(exc), file=sys.stderr, flush=True)
            except OSError:
                pass

    while True:
        threading.Thread(target=one, args=(listener.accept()[0],), daemon=True).start()


if __name__ == "__main__":
    main()
