"""S8-3 (curl): the guide's `curl` step against a real `cantus serve` of a wheel.
usage: s8_guide.py <venv> <guide> <workdir>"""

import re
import socket
import subprocess
import sys
import time
from pathlib import Path

venv, guide, work = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
work.mkdir(parents=True, exist_ok=True)
(work / "app_echo.py").write_text(
    'import cantus\nfrom cantus import tool\nfrom cantus.core.registry import Registry\n\n\n@tool\ndef echo(value: str) -> str:\n    """Return the text it was given."""\n    return value\n\n\nregistry = Registry(tools=[echo])\nprint("server cantus", cantus.__file__, flush=True)\n'
)
text = guide.read_text(encoding="utf-8")
[curl] = [c for c in re.findall(r"```bash\n(.*?)```", text, re.S) if "curl" in c]
with socket.socket() as s:
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]


def up():
    with socket.socket() as s:
        s.settimeout(0.2)
        return s.connect_ex(("127.0.0.1", port)) == 0


assert not up()
env = {"PATH": f"{venv}/bin:/usr/bin:/bin:/usr/sbin", "HOME": str(work), "PYTHONPATH": str(work)}
print(
    "strays before:",
    subprocess.run(["pgrep", "-fl", "cantus serve"], capture_output=True, text=True).stdout.strip()
    or "none",
)
log = open(work / "server.log", "w")
p = subprocess.Popen(
    [venv / "bin/cantus", "serve", "--registry-import", "app_echo:registry", "--port", str(port)],
    cwd=work,
    env=env,
    stdout=log,
    stderr=log,
)
try:
    t = time.time()
    while not up() and time.time() - t < 20 and p.poll() is None:
        time.sleep(0.05)
    print(
        "bound by pid",
        p.pid,
        subprocess.run(
            [
                "/usr/sbin/lsof",
                "-nP",
                f"-iTCP:{port}",
                "-sTCP:LISTEN",
                "-a",
                "-p",
                str(p.pid),
                "-t",
            ],
            capture_output=True,
            text=True,
        ).stdout.strip(),
    )

    def sh(label, cmd):
        r = subprocess.run(
            [
                "bash",
                "-c",
                cmd.replace(":8765", f":{port}").rstrip() + ' -s -w "\\n%{http_code}\\n"',
            ],
            capture_output=True,
            text=True,
        )
        print(f"== {label}\n{cmd.strip()}\n-> {r.stdout.strip()}")

    sh("the guide's curl step", curl)
    sh(
        "the same without the header (0.7.0 style)",
        re.sub(r'  -H "Content-Type: application/json" \\\n', "", curl),
    )
    print("== a public address without authentication")
    r = subprocess.run(
        [
            venv / "bin/cantus",
            "serve",
            "--registry-import",
            "app_echo:registry",
            "--host",
            "0.0.0.0",
            "--port",
            str(port + 1),
        ],
        cwd=work,
        env=env,
        capture_output=True,
        text=True,
        timeout=20,
    )
    print("exit", r.returncode, "|", r.stderr.strip()[:160])
finally:
    p.terminate()
    p.wait(10)
print("stopped by pid", p.pid, "status", p.returncode, "| port open after:", up())
print(
    "strays after:",
    subprocess.run(["pgrep", "-fl", "cantus serve"], capture_output=True, text=True).stdout.strip()
    or "none",
)
print("--- server log")
print((work / "server.log").read_text())
