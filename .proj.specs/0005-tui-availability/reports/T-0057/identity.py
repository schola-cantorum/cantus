"""Which build a probe ran on: `cantus.__version__` is 0.7.1 on both sides until the release."""

from __future__ import annotations

import hashlib
import sys
from importlib.metadata import version
from pathlib import Path


def build() -> str:
    import cantus.cli
    import cantus.tui

    code = hashlib.sha256()
    for path in [Path(cantus.cli.__file__), *sorted(Path(cantus.tui.__file__).parent.glob("*.py"))]:
        code.update(path.read_bytes())
    libraries = [f"{name} {version(name)}" for name in ("cantus-agent", "textual", "httpx", "httpcore", "anyio")]
    python = sys.version.split()[0]
    return f"Python {python}, {', '.join(libraries)}, sha256 of cli.py and tui/*.py {code.hexdigest()[:16]}"


if __name__ == "__main__":
    print(build())
