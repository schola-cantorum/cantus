"""tls_server.py <port> <mode-file> <folder>: the stub of server.py behind TLS 1.2 (T-0069). The word in the mode file, at the start:

tls-usual        the usual key exchange, ECDHE
tls-dhe          finite-field DHE and nothing else, with a group of 10,000 bits, the dearest that OpenSSL takes
tls-dhe-close    the same, and it closes each connection after one answer
tls-dhe-proxy    the same as tls-dhe; the client takes it for a proxy, and it answers for whatever server is asked for

`make` puts the certificate and the group into the folder. Beside the lines of server.py the log has `refused <time> <reason>`
for each handshake that failed.
"""

import base64
import datetime
import ipaddress
import pathlib
import ssl
import sys
from http.server import ThreadingHTTPServer

import server
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import NameOID

MODULUS = (1 << 9999) + int.from_bytes(b"no prime " * 130, "big") * 2 + 1  # only its length counts


def make(folder: pathlib.Path) -> None:
    key, now = rsa.generate_private_key(65537, 2048), datetime.datetime.now(datetime.timezone.utc)
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "localhost")])
    signed = (
        x509.CertificateBuilder().subject_name(name).issuer_name(name).public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - datetime.timedelta(hours=1)).not_valid_after(now + datetime.timedelta(days=1))
        .add_extension(x509.SubjectAlternativeName([x509.IPAddress(ipaddress.ip_address("127.0.0.1"))]), critical=False)
        .add_extension(x509.BasicConstraints(ca=True, path_length=None), critical=True)
        .sign(key, hashes.SHA256())
    )
    (folder / "tls-cert.pem").write_bytes(signed.public_bytes(serialization.Encoding.PEM))
    secret = key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption())
    (folder / "tls-key.pem").write_bytes(secret)
    numbers = b"".join(_der(2, n.to_bytes(n.bit_length() // 8 + 1, "big")) for n in (MODULUS, 2))
    group = base64.encodebytes(_der(0x30, numbers)).decode()
    (folder / "tls-dh.pem").write_text(f"-----BEGIN DH PARAMETERS-----\n{group}-----END DH PARAMETERS-----\n")


def _der(tag: int, raw: bytes) -> bytes:
    size = len(raw)
    return bytes([tag]) + (bytes([size]) if size < 128 else b"\x82" + size.to_bytes(2, "big")) + raw


def context(folder: pathlib.Path, mode: str) -> ssl.SSLContext:
    made = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    made.load_cert_chain(folder / "tls-cert.pem", folder / "tls-key.pem")
    made.maximum_version = ssl.TLSVersion.TLSv1_2
    if "dhe" in mode:
        made.set_ciphers("DHE-RSA-AES128-GCM-SHA256")
        made.load_dh_params(folder / "tls-dh.pem")
    return made


class Handler(server.Handler):
    def do_GET(self):
        self.path = "/" + self.path.partition("://")[2].partition("/")[2] if "://" in self.path else self.path
        super().do_GET()
        self.close_connection = self.close_connection or server.MODE.read_text().strip() == "tls-dhe-close"


class Server(ThreadingHTTPServer):
    def __init__(self, port: int, made: ssl.SSLContext):
        super().__init__(("127.0.0.1", port), Handler)
        self.made = made

    def finish_request(self, request, client_address):  # in the thread of the connection
        try:
            secured = self.made.wrap_socket(request, server_side=True)
        except OSError as exc:
            server.log("refused", getattr(exc, "reason", None) or type(exc).__name__, "")
            return
        with secured:
            super().finish_request(secured, client_address)


if __name__ == "__main__":
    Server(int(sys.argv[1]), context(pathlib.Path(sys.argv[3]), server.MODE.read_text().strip())).serve_forever()
