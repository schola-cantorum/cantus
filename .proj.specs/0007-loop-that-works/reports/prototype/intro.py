# ruff: noqa
"""Throwaway: row E1. A real uvicorn on 127.0.0.1; host code hands the stream of an agent to the introspection, which a client reads over HTTP."""
import json, socket, threading, time, urllib.request, uvicorn
from cantus import Agent, Registry, tool
from cantus.serve import serve
@tool
def a(n: int) -> int: return n
class M:
    def generate(s, p, **k): return json.dumps({"thought": "", "action": {"tool_name": "a", "args": {"n": "SECRET"}}})
stream = Agent(M(), tools=[a]).run("q", max_retries=0, max_iterations=1).stream
s = socket.socket(); s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]; s.close()
app = serve(Registry(tools=[a])); t = app.state.session_tracker; i = t.start("agent"); t.finish(i, status="completed", stream=stream)
srv = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="error")); th = threading.Thread(target=srv.run); th.start()
while not srv.started: time.sleep(0.05)
body = urllib.request.urlopen(f"http://127.0.0.1:{port}/introspection/workflows/{i}").read().decode()
for x in json.loads(body)["steps"]: print(x["type"], "|", x["summary"])
import cantus, platform; print("identity:", cantus.__version__, *cantus.__file__.split("/")[-3:], platform.python_version())
print("a value in the answer:", "SECRET" in body); srv.should_exit = True; th.join()
