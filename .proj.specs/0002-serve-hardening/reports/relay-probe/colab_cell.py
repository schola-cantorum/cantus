# T-0037 relay probe, Colab port proxy. Paste this whole file into ONE Colab code cell and run it.
# It installs uvicorn if missing, starts the echo server from echo_scope.py on 127.0.0.1:8765 in the
# background, and prints the Colab proxy URL for that port. Open the URL in a new browser tab (that
# GET is the probe request), then run the redacting cell of colab_probe.ipynb to print what the
# server saw; the raw record holds the Colab proxy token, so do not copy it out.
# Nothing here imports cantus or runs a Tool.

import subprocess
import sys
import textwrap
import time

subprocess.run([sys.executable, "-m", "pip", "install", "-q", "uvicorn"], check=True)

ECHO = textwrap.dedent('''
    import json, os, time, uvicorn

    async def app(scope, receive, send):
        if scope["type"] == "lifespan":
            while True:
                m = await receive()
                if m["type"] == "lifespan.startup":
                    await send({"type": "lifespan.startup.complete"})
                elif m["type"] == "lifespan.shutdown":
                    await send({"type": "lifespan.shutdown.complete"})
                    return
        if scope["type"] != "http":
            return
        record = {
            "label": "colab",
            "time": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
            "server": scope.get("server"),
            "client": scope.get("client"),
            "root_path": scope.get("root_path", ""),
            "method": scope["method"],
            "path": scope["path"],
            "headers": [[k.decode("latin-1"), v.decode("latin-1")] for k, v in scope["headers"]],
        }
        with open("/content/relay-probe.jsonl", "a") as f:
            f.write(json.dumps(record) + "\\n")
        body = json.dumps(record, indent=2).encode()
        await send({"type": "http.response.start", "status": 200,
                    "headers": [(b"content-type", b"application/json")]})
        await send({"type": "http.response.body", "body": body})

    uvicorn.run(app, host="127.0.0.1", port=8765)
''')
with open("/content/echo_scope_colab.py", "w") as f:
    f.write(ECHO)
server = subprocess.Popen([sys.executable, "/content/echo_scope_colab.py"])
time.sleep(3)

from google.colab.output import eval_js  # noqa: E402

print("Open this URL in a new tab:", eval_js("google.colab.kernel.proxyPort(8765)"))
print("Then run the redacting cell of colab_probe.ipynb (its last cell) and copy only that output:")
print("the raw file holds the Colab proxy token in its cookie header.")
