"""`CantusTUI` on a machine where one tick costs a fixed time; `intervals.py --tick-ms` runs it.

usage: slow_tick.py <url> <interval> <milliseconds>
"""

import sys
import time

from cantus.tui.app import CantusTUI


class Slow(CantusTUI):
    def _tick(self) -> None:
        time.sleep(float(sys.argv[3]) / 1000)
        super()._tick()


Slow(url=sys.argv[1], poll_interval=float(sys.argv[2])).run()
