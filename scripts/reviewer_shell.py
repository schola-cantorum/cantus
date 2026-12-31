#!/usr/bin/env python3
"""The one tool of `harness-reviewer-shell`: run a command in `.scratch/review-copy/`, in a sandbox.

The role file starts this as an MCP server over stdin and stdout. A command can write only in the copy
and connect only to this computer. It can still read what the user can read, and reach any program that
listens on this computer. What the role may be used for, and when to give it up, is in
docs/agents/claude-orchestration.md. Python 3.10+, standard library.
"""

from __future__ import annotations

import contextlib
import json
import os
import signal
import subprocess
import sys
import tempfile
from pathlib import Path

COPY = Path(__file__).resolve().parents[1] / ".scratch" / "review-copy"
LIMIT = 600
SANDBOX = Path("/usr/bin/sandbox-exec")
# `network*` with a local address would also let UDP out, so each operation is named.
PROFILE = f"""(version 1)
(allow default)
(deny network*)
(allow network-bind network-inbound (local ip "localhost:*"))
(allow network-outbound (remote ip "localhost:*"))
(deny mach-lookup)
(deny appleevent-send)
(deny file-write*)
(allow file-write* (subpath {json.dumps(str(COPY), ensure_ascii=False)}) (literal "/dev/null"))
"""
TOOL = {
    "name": "run",
    "description": "Run a bash command in the copy of the checkout. It can write only there; of the network it has loopback. "
    "What a call started ends with the call, after 10 minutes at the latest.",
    "inputSchema": {"type": "object", "properties": {"command": {"type": "string"}}, "required": ["command"]},
}


def run(command: str) -> str:
    if COPY.resolve() != COPY or not COPY.is_dir():
        return f"nothing was run: there is no copy at {COPY}, or it is a link"
    if not SANDBOX.exists():
        return f"nothing was run: this system has no {SANDBOX}"
    folder = f"{COPY}/.scratch/tmp"
    path = f"{COPY}/.venv/bin:/usr/bin:/bin:/usr/sbin:/sbin"
    with tempfile.TemporaryFile() as output:
        # The folder is made inside the sandbox: a command could have put a link in its place.
        process = subprocess.Popen(
            [SANDBOX, "-p", PROFILE, "/bin/bash", "-c", f'mkdir -p "$TMPDIR"\n{command}'],
            cwd=COPY,
            env={"PATH": path, "HOME": folder, "TMPDIR": folder, "LANG": "en_US.UTF-8"},
            stdin=subprocess.DEVNULL,
            stdout=output,
            stderr=subprocess.STDOUT,
            start_new_session=True,
        )
        try:
            end = f"[status {process.wait(LIMIT)}]"
        except subprocess.TimeoutExpired:
            end = f"[stopped after {LIMIT} s]"
        finally:
            with contextlib.suppress(ProcessLookupError, PermissionError):
                os.killpg(process.pid, signal.SIGKILL)
            process.wait()
        output.seek(0)
        return output.read().decode(errors="replace") + end


def answer(message: dict) -> dict:
    parameters = message.get("params") or {}
    method = message.get("method")
    if method == "initialize":
        info = {"name": "copy", "version": "1"}
        version = parameters.get("protocolVersion")
        return {"result": {"protocolVersion": version, "capabilities": {"tools": {}}, "serverInfo": info}}
    if method == "tools/list":
        return {"result": {"tools": [TOOL]}}
    if method != "tools/call":
        return {"error": {"code": -32601, "message": f"no method {method}"}}
    command = (parameters.get("arguments") or {}).get("command")
    if parameters.get("name") != "run" or not isinstance(command, str):
        return {"error": {"code": -32602, "message": "the only tool is `run`, with a text `command`"}}
    return {"result": {"content": [{"type": "text", "text": run(command)}]}}


def main() -> None:
    for line in sys.stdin:
        try:
            message = json.loads(line)
        except ValueError:
            reply = {"id": None, "error": {"code": -32700, "message": "not JSON"}}
        else:
            if "id" not in message:
                continue
            reply = {"id": message["id"], **answer(message)}
        print(json.dumps({"jsonrpc": "2.0", **reply}), flush=True)


if __name__ == "__main__":
    main()
