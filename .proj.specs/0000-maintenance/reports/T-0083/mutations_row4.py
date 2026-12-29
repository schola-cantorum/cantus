"""Mutations of T-0083, row 4: `cantus serve --auth-mode` hands over something else than `Settings` with a member of `AuthMode`.

Run from the repository root with its Python, `cantus` on PATH. `tests/serve/test_config.py` runs first: it reloads `cantus.config`.
In a clone of its own: `cantus/cli.py` is changed for each case and put back.
"""

import subprocess
import sys
from pathlib import Path

def where() -> str:
    """The commit and the environment of this run."""
    import platform
    from importlib.metadata import version

    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    return f"commit {commit}, {platform.platform()}, Python {platform.python_version()}, uvicorn {version('uvicorn')}"


CLI = Path("cantus/cli.py")
MODE = "        settings.auth_mode = AuthMode(args.auth_mode)\n"
APP = "app = _build_app(registry, channels=channels, settings=settings)"
CASES = {
    "control": (MODE, MODE),
    "the mode is the text": (MODE, "        object.__setattr__(settings, 'auth_mode', args.auth_mode)\n"),
    "a plain object": (APP, APP.replace("settings=settings", "settings=__import__('types').SimpleNamespace(auth_mode=settings.auth_mode)")),
}
TEST = [sys.executable, "-m", "pytest", "-q", "--no-cov", "-p", "no:cacheprovider", "-W", "ignore", "tests/serve/test_config.py", "tests/cli/test_auth_mode_mapping.py"]
BOTH = {"test_bearer_kebab_maps_to_bearer_enum", "test_api_key_kebab_maps_to_api_key_enum"}
original, wrong = CLI.read_text(), 0
print(where())
for name, (old, new) in CASES.items():
    assert original.count(old) == 1, name
    try:
        CLI.write_text(original.replace(old, new))
        out = subprocess.run(TEST, capture_output=True, text=True).stdout.splitlines()
    finally:
        CLI.write_text(original)
    failed = [x.split("::")[1].split(" - ")[0] for x in out if x.startswith("FAILED")]
    line = next((x[1:].strip()[:150] for x in out if x.startswith("E  ")), "")
    ok = set(failed) == (set() if name == "control" else BOTH) and (" passed" in out[-1] and "error" not in out[-1])
    wrong += not ok
    print(f"{'as expected' if ok else 'WRONG      '} | {name} | failed: {', '.join(failed) or 'none'} | {line} | {out[-1].strip('= ')}")
sys.exit(bool(wrong))
