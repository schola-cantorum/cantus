"""Throwaway prototype of T-0102 (W-2): what a confined command can still do. macOS only.

    <python> confine.py <folder that is the copy> [control]

Runs tries.py in the sandbox, or without it (`control`). Not the implementation.
"""

import json
import os
import sys

copy = os.path.realpath(sys.argv[1])
profile = f"""(version 1)
(allow default)
(deny network*)
(allow network-bind network-inbound (local ip "localhost:*"))
(allow network-outbound (remote ip "localhost:*"))
(deny mach-lookup)
(deny appleevent-send)
(deny file-write*)
(allow file-write* (subpath {json.dumps(copy)}) (literal "/dev/null"))
"""
tries = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tries.py")
command = [sys.executable, "-I", tries]
if sys.argv[2:] != ["control"]:
    command = ["/usr/bin/sandbox-exec", "-p", profile, *command]
os.chdir(copy)
open("../victim", "w").close()
os.execv(command[0], command)
