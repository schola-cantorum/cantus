"""Stage 8 of T-0094: an application of `serve()` under uvicorn with `app.root_path`, raw requests on loopback."""

import pathlib
import socket
import subprocess
import sys
import tempfile
import time

APP = '''
import sys, uvicorn
from cantus import Registry
from cantus.serve import serve
registry = Registry()
app = serve(registry)
def add():
    print("TOOL ROUTE RAN", flush=True)
app.add_api_route("/tools/add", add, methods=["POST"])
app.root_path = "/api/v1.0"  # uvicorn's own option puts the prefix before every path, so nothing gets past the guard there
uvicorn.run(app, port=int(sys.argv[1]))
'''


def ask(port, path):
    with socket.create_connection(("127.0.0.1", port), 5) as s:
        s.sendall(f"POST {path} HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\nConnection: close\r\nContent-Type: text/plain\r\nContent-Length: 2\r\n\r\n{{}}".encode())
        return s.recv(4096).split()[1].decode()


for venv in sys.argv[1:]:
    python = str(pathlib.Path(venv, "bin/python").absolute())
    say = "import cantus,fastapi,starlette,uvicorn;print('cantus',cantus.__version__,'fastapi',fastapi.__version__,'starlette',starlette.__version__,'uvicorn',uvicorn.__version__)"
    print("==", pathlib.Path(venv).name, subprocess.run([python, "-I", "-c", say], capture_output=True, text=True).stdout.strip())
    with tempfile.TemporaryDirectory() as folder, socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
        probe.close()
        pathlib.Path(folder, "app.py").write_text(APP)
        with open(pathlib.Path(folder, "out"), "w") as out:
            server = subprocess.Popen([python, "app.py", str(port)], cwd=folder, stdout=out, stderr=subprocess.STDOUT)
            try:
                for _ in range(150):
                    if "running on" in pathlib.Path(folder, "out").read_text():
                        break
                    time.sleep(0.1)
                for path in ("/api/v1.0/tools/add", "/api/v1x0/tools/add", "/tools/add"):
                    before = pathlib.Path(folder, "out").read_text().count("RAN")
                    status = ask(port, path)
                    time.sleep(0.1)
                    ran = pathlib.Path(folder, "out").read_text().count("RAN") > before
                    print(f"  text/plain POST {path:22} {status} {'the route RAN' if ran else '-'}")
            finally:
                server.terminate()
                server.wait(10)
