"""S8-2: verify_page on the serve page with the installed wheel. Run from a copy that holds only
tests/docs and docs/site: <wheel venv>/bin/python -B s8_page.py <copy>"""

import os
import sys
from pathlib import Path

copy = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(copy))
import cantus  # noqa: E402
from tests.docs.pages import ROOT  # noqa: E402
from tests.docs.runner import verify_page  # noqa: E402

assert "PYTHONPATH" not in os.environ and ROOT == copy and not (copy / "cantus").exists()
print("cwd", os.getcwd())
print("cantus", cantus.__version__, cantus.__file__)
page = copy / "docs/site/protocols/serve.md"
outcome = verify_page(page.read_text(encoding="utf-8"), name="docs/site/protocols/serve.md")
print(
    "ok",
    outcome.ok,
    "executed",
    outcome.executed,
    "skipped",
    outcome.skipped,
    "problems",
    outcome.problems,
)
print("--- stdout")
print(outcome.run.stdout, end="")
print("--- stderr")
print(outcome.run.stderr, end="")
# Which cantus did the page's own subprocess import? The runner puts ROOT (the copy) on its path.
probe = verify_page(
    "```python\nimport cantus\nprint('page subprocess cantus', cantus.__file__)\n```\n\nYou should see:\n\n```text\npage subprocess\n```\n"
)
print(probe.run.stdout, end="")
# Control: the same page with one expected line changed must fail.
control = verify_page(
    page.read_text(encoding="utf-8").replace("foreign Host: 400", "foreign Host: 200")
)
print("control (expected line changed) ok:", control.ok, control.problems[0].splitlines()[0])
