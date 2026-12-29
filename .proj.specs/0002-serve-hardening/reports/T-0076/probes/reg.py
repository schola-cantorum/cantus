import logging
import os
from cantus import Registry

lvl = os.environ.get("PROBE_LOG")
if lvl:
    logging.basicConfig(level=lvl)
registry = Registry()
