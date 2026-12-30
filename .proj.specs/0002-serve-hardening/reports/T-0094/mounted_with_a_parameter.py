"""The second way in of T-0094: the application mounted under a path with a parameter.

The argument is a path whose first part is a regular expression in place of a tenant's name. It is left out here.
"""

import sys

import starlette
from fastapi import FastAPI
from fastapi.testclient import TestClient

from cantus import Registry
from cantus.serve import serve

ran = []
app = serve(Registry())
app.add_api_route("/tools/add", lambda: ran.append(1) or "x", methods=["POST"])
parent = FastAPI()
parent.mount("/{tenant}", app)
client = TestClient(parent, base_url="http://127.0.0.1:8765")
for name, path in (("an ordinary path", "/school/tools/add"), ("a pattern", sys.argv[1])):
    ran.clear()
    answer = client.post(path, content="{}", headers={"content-type": "text/plain"})
    print("starlette", starlette.__version__, name, answer.status_code, "RAN" if ran else "-")
