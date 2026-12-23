"""Run the real `cantus tui` in a pseudo-terminal for a few polls and print its screen as text."""
import os
import pty
import re
import select
import sys
import time

url, seconds = sys.argv[1], float(sys.argv[2])
pid, fd = pty.fork()
if pid == 0:
    os.environ.update(TERM="xterm-256color", COLUMNS="120", LINES="40")
    os.execvp("cantus", ["cantus", "tui", "--url", url, "--auth-mode", "bearer", "--poll-interval", "2.0"])
chunks, end = [], time.time() + seconds
while time.time() < end:
    ready, _, _ = select.select([fd], [], [], 0.5)
    if ready:
        try:
            chunks.append(os.read(fd, 65536))
        except OSError:
            break
os.write(fd, b"q")
time.sleep(1)
os.kill(pid, 15)
raw = b"".join(chunks).decode("utf-8", "replace")
text = re.sub(r"\x1b\[[0-9;?<>=]*[A-Za-z]|\x1b[()][A-Za-z0-9]|\x1b\][^\x07\x1b]*(\x07|\x1b\\)|\x1b[=>]", " ", raw)
words = " ".join(text.split())
print("raw bytes:", len(raw))
for needle in ("up · cantus", "server unreachable", "403", "401", "Remote access"):
    hits = [m.start() for m in re.finditer(re.escape(needle), words)]
    print(f"{needle!r}: {len(hits)} occurrence(s)", ("…" + words[max(0, hits[-1] - 60): hits[-1] + 90] + "…") if hits else "")
