import sys
mode, port = sys.argv[1], int(sys.argv[2])
if "wide" in mode:  # registered before OpenSSL, so it runs after OpenSSL's own cleanup
    import ctypes
    libc = ctypes.CDLL(None); libc.__cxa_atexit.argtypes = [ctypes.c_void_p]*3
    libc.__cxa_atexit(ctypes.cast(libc.sleep, ctypes.c_void_p), 3, None)
import atexit, os, socket, ssl, threading, time
c = ssl.create_default_context(); c.check_hostname = False; c.verify_mode = ssl.CERT_NONE
i, o = ssl.MemoryBIO(), ssl.MemoryBIO()
s = socket.create_connection(("127.0.0.1", port)); obj = c.wrap_bio(i, o, server_hostname="localhost")
try: obj.do_handshake()
except ssl.SSLWantReadError: pass
s.sendall(o.read()); s.settimeout(0.5)
try:
    while True:
        d = s.recv(65536)
        if not d: break
        i.write(d)
except TimeoutError: pass
go = threading.Event()
def work():
    go.set()
    try: obj.do_handshake()
    except ssl.SSLError: pass
t = threading.Thread(target=work, daemon="wait" not in mode)
if "idle" not in mode: t.start(); go.wait(); time.sleep(0.02)
atexit.register(lambda: print("alive" if t.is_alive() else "ended", flush=True))
if "hard" in mode: print("alive" if t.is_alive() else "ended", flush=True); os._exit(0)
sys.exit(0)
