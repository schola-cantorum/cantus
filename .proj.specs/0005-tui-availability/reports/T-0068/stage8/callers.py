"""A student's script that calls `run_tui` or `CantusTUI` with an interval that cannot work: it ends with a ValueError.

usage: callers.py run_tui|CantusTUI   (with an installed build's python, in a terminal, from outside the checkout)
"""

import signal
import sys

import cantus
from cantus.tui import run_tui
from cantus.tui.app import CantusTUI

signal.alarm(10)  # a build that hangs ends by itself
print(cantus.__file__, sys.version.split()[0], sys.platform)
if sys.argv[1] == "run_tui":
    run_tui("http://127.0.0.1:9", poll_interval=-1)
else:
    CantusTUI(url="http://127.0.0.1:9", poll_interval=-1).run()
