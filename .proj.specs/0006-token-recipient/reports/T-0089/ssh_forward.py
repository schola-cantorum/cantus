"""Does ssh go on when 127.0.0.1:PORT is taken? A private sshd on loopback, keys made for this run."""
import getpass, os, pathlib, socket, subprocess, sys, time
here = pathlib.Path(__file__).parent
def free():
    s = socket.socket(); s.bind(("127.0.0.1", 0)); p = s.getsockname()[1]; s.close(); return p
port, taken = free(), free()
(here / "cfg").write_text(f"Port {port}\nListenAddress 127.0.0.1\nHostKey {here}/host\nAuthorizedKeysFile {here}/auth\nStrictModes no\nUsePAM no\nPidFile none\nPasswordAuthentication no\n")
d = subprocess.Popen(["/usr/sbin/sshd", "-D", "-e", "-f", str(here / "cfg")], stderr=open(here / "sshd.err", "w"))
holder = socket.socket(); holder.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1); holder.bind(("127.0.0.1", taken)); holder.listen()
time.sleep(1)
print(subprocess.run(["ssh", "-V"], capture_output=True, text=True).stderr.strip())
try:
    for name, args in {
        "-L P:127.0.0.1:P": ["-L", f"{taken}:127.0.0.1:{taken}"],
        "ExitOnForwardFailure, -L P:127.0.0.1:P": ["-o", "ExitOnForwardFailure=yes", "-L", f"{taken}:127.0.0.1:{taken}"],
        "ExitOnForwardFailure, -L 127.0.0.1:P:127.0.0.1:P": ["-o", "ExitOnForwardFailure=yes", "-L", f"127.0.0.1:{taken}:127.0.0.1:{taken}"],
    }.items():
        r = subprocess.run(["ssh", "-F", "none", "-i", str(here / "me"), "-o", "IdentitiesOnly=yes", "-o", "StrictHostKeyChecking=no", "-o", "UserKnownHostsFile=/dev/null", "-o", "LogLevel=INFO", "-p", str(port), *args, f"{getpass.getuser()}@127.0.0.1", "echo LOGGED-IN"], capture_output=True, text=True, timeout=20)
        said = [l.replace(str(taken), "P") for l in r.stderr.splitlines() if "forward" in l or "bind" in l or "denied" in l]
        print(f"{name}: {'goes on' if 'LOGGED-IN' in r.stdout else 'stops'}, status {r.returncode}; {said}")
finally:
    d.terminate(); d.wait(); holder.close()
