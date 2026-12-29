"""Stage 8 of T-0095: the README's Anthropic and Gemini blocks as printed, against a server on this computer.

Usage: stage8.py <README.md> ; run by a Python that has cantus-agent and one SDK installed, outside the checkout.
Claude's address comes from ANTHROPIC_BASE_URL; the Gemini SDK below 1 has no such variable, so there the address is added to the call.
"""

import json
import os
import re
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from importlib.metadata import version

seen = []
OK = '{"action": {"final_answer": "ok"}}'


class H(BaseHTTPRequestHandler):
    def log_message(self, *a): ...
    def do_POST(self):
        seen.append(
            (
                self.path,
                json.loads(self.rfile.read(int(self.headers["content-length"]))),
            )
        )
        a = {
            "id": "m",
            "type": "message",
            "role": "assistant",
            "model": "m",
            "content": [{"type": "text", "text": OK}],
            "stop_reason": "end_turn",
            "stop_sequence": None,
            "usage": {"input_tokens": 1, "output_tokens": 1},
        }
        g = {
            "candidates": [
                {
                    "content": {
                        "role": "model",
                        "parts": [{"text": OK, "thoughtSignature": "c2ln"}],
                    },
                    "finishReason": "STOP",
                }
            ],
            "usageMetadata": {"promptTokenCount": 1, "thoughtsTokenCount": 3},
        }
        o = json.dumps(a if "/messages" in self.path else g).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(o)))
        self.end_headers()
        self.wfile.write(o)


server = ThreadingHTTPServer(("127.0.0.1", 0), H)
threading.Thread(target=server.serve_forever, daemon=True).start()
url = f"http://127.0.0.1:{server.server_port}"
env = {
    k: v
    for k, v in os.environ.items()
    if "PROXY" not in k.upper()
    and not k.startswith(("ANTHROPIC", "GOOGLE", "GEMINI", "PYTHON"))
}
env |= {
    "ANTHROPIC_API_KEY": "placeholder",
    "GOOGLE_API_KEY": "placeholder",
    "ANTHROPIC_BASE_URL": url,
}
where = subprocess.run(
    [sys.executable, "-c", "import cantus; print('site-packages' in cantus.__file__)"],
    capture_output=True,
    text=True,
    env=env,
).stdout.strip()
print(
    f"cantus-agent {version('cantus-agent')} from site-packages: {where}; Python {sys.version.split()[0]}"
)
blocks = [
    b
    for b in re.findall(
        r"```python\n(.*?)```", open(sys.argv[1], encoding="utf-8").read(), re.S
    )
    if re.search(r'load_chat_model\("(anthropic|google)/', b)
]
for block in blocks:
    name = re.search(r'load_chat_model\("(.+?)"', block)[1]
    if name.startswith("google/"):
        block = block.replace(
            f'load_chat_model("{name}")',
            f'load_chat_model("{name}", http_options={{"base_url": "{url}"}})',
        )
    seen.clear()
    r = subprocess.run(
        [sys.executable, "-W", "ignore", "-c", block],
        capture_output=True,
        text=True,
        env=env,
        timeout=60,
    )
    print(
        f"{name}: status {r.returncode}, prints {r.stdout.strip()!r}, last line of stderr {(r.stderr.strip().splitlines() or [''])[-1][:170]!r}, requests {len(seen)}"
    )
    for path, body in seen[:1]:
        body.pop("messages", None)
        body.pop("contents", None)
        print("   sent to", path, json.dumps(body))
