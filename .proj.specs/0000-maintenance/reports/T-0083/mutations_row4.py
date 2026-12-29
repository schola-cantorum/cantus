"""Mutations of T-0083, row 4: `cantus serve --auth-mode bearer` hands over something else than `Settings` with `AuthMode.BEARER`.

Run from the repository root with its Python, `cantus` on PATH. `tests/serve/test_config.py` runs first: it reloads `cantus.config`.
"""

import subprocess
import sys
from pathlib import Path

CLI = Path("cantus/cli.py")
MODE = "        settings.auth_mode = AuthMode(args.auth_mode)\n"
APP = "app = _build_app(registry, channels=channels, settings=settings)"
CASES = {
    "control": (MODE, MODE),
    "the mode is the text": (MODE, "        object.__setattr__(settings, 'auth_mode', args.auth_mode)\n"),
    "a plain object": (APP, APP.replace("settings=settings", "settings=__import__('types').SimpleNamespace(auth_mode=settings.auth_mode)")),
}
TEST = [sys.executable, "-m", "pytest", "-q", "--no-cov", "-p", "no:cacheprovider", "-W", "ignore", "tests/serve/test_config.py", "tests/cli/test_auth_mode_mapping.py"]
original, wrong = CLI.read_text(), 0
for name, (old, new) in CASES.items():
    assert original.count(old) == 1, name
    try:
        CLI.write_text(original.replace(old, new))
        out = subprocess.run(TEST, capture_output=True, text=True).stdout.splitlines()
    finally:
        CLI.write_text(original)
    failed = [x.split("::")[1].split(" - ")[0] for x in out if x.startswith("FAILED")]
    line = next((x[1:].strip()[:150] for x in out if x.startswith("E  ")), "")
    ok = ("test_bearer_kebab_maps_to_bearer_enum" in failed) == (name != "control") and (name != "control" or not failed)
    wrong += not ok
    print(f"{'as expected' if ok else 'WRONG      '} | {name} | failed: {', '.join(failed) or 'none'} | {line} | {out[-1].strip('= ')}")
sys.exit(bool(wrong))
