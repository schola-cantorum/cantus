"""Stage 8 of T-0048: the commands on the changed pages, in real shells.

    .venv/bin/python .proj.specs/0000-maintenance/reports/T-0048/stage8/run.py <empty work directory>

Run from the repository root. Every command is read from the pages, gets ` --dry-run` appended and is fed
on standard input to an interactive `zsh -f` and `bash --norc`, so nothing is installed. The package caches are
new directories inside the work directory, so every answer comes from the network (PyPI).
"""

import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path.cwd()
WORK = Path(sys.argv[1]).resolve()
assert not any(WORK.iterdir()), "the work directory must be empty"
PAGES = [
    "README.md", "README.zhTW.md", "docs/quickstart-desktop.md",
    *(f"docs/site/{loc}{page}" for loc in ("", "zh-tw/") for page in (
        "quickstart-desktop.md", "protocols/adapters.md", "channels/discord.md",
        "channels/google-chat.md", "channels/line.md", "channels/telegram.md")),
]
# A package each extra declares in pyproject.toml, to see that the extra arrived and not only the name.
MARKER = {
    "runtime": "transformers", "serve": "fastapi", "tui": "textual", "mlx": "mlx-lm", "openai": "openai",
    "anthropic": "anthropic", "google": "google-genai", "groq": "groq", "mcp": "mcp",
    "langchain": "langchain-core", "dspy": "dspy", "huggingface": "smolagents",
    "openhands": None,  # empty on this Python: the extra applies to 3.12 only
}
SHELLS = {"zsh": ["/bin/zsh", "-f", "-i"], "bash": ["/bin/bash", "--norc", "-i"]}

commands: dict[str, list[str]] = {}
for page in PAGES:
    for found in re.findall(r'(?:uv )?pip install "cantus-agent\[[^`\n]*', (ROOT / page).read_text(encoding="utf-8")):
        commands.setdefault(found, []).append(page)

subprocess.run(["uv", "venv", "-q", "-p", "3.13", str(WORK / "uv-env")], check=True)
subprocess.run([sys.executable, "-m", "venv", str(WORK / "pip-env")], check=True)


def run(job: tuple[int, str, str, str]) -> tuple[int, str, list[str]]:
    number, shell, environment, line = job
    cwd = WORK / f"cwd-{number}"
    cwd.mkdir()
    env = {
        "HOME": str(WORK), "TERM": "dumb", "VIRTUAL_ENV": str(WORK / environment), "PS1": "", "PROMPT": "",
        "PATH": f"{WORK / environment / 'bin'}:{os.environ['PATH']}",
        "PIP_CACHE_DIR": str(WORK / "pip-cache"), "UV_CACHE_DIR": str(WORK / "uv-cache"),
        "PIP_DISABLE_PIP_VERSION_CHECK": "1", "NO_COLOR": "1",
    }
    done = subprocess.run(SHELLS[shell], input=f"{line}\nexit $?\n", cwd=cwd, env=env,
                          capture_output=True, text=True, timeout=400)
    return done.returncode, done.stdout + done.stderr, sorted(p.name for p in cwd.iterdir())


PAGE, CONTROL = "page", "control"
jobs = []
for command in commands:
    environment = "uv-env" if command.startswith("uv ") else "pip-env"
    jobs += [(PAGE, shell, environment, f"{command} --dry-run") for shell in SHELLS]
for shell in SHELLS:
    jobs += [
        (CONTROL, shell, "pip-env", "pip install cantus-agent[serve] --dry-run"),
        (CONTROL, shell, "pip-env", "pip install --dry-run cantus-agent[serve]>=0.7.0"),
        (CONTROL, shell, "uv-env", "uv pip install cantus-agent[serve] --dry-run"),
        (CONTROL, shell, "uv-env", 'pip install "cantus-agent[serve]" --dry-run'),
    ]
with ThreadPoolExecutor(max_workers=6) as pool:
    results = list(pool.map(run, [(i, *job[1:]) for i, job in enumerate(jobs)]))

for shell, argv in SHELLS.items():
    print(shell, subprocess.run([argv[0], "--version"], capture_output=True, text=True).stdout.splitlines()[0])
for tool in ("uv --version", f"{WORK}/pip-env/bin/pip --version"):
    print(subprocess.run(tool.split(), capture_output=True, text=True).stdout.strip().replace(str(WORK), "<work>"))
print("\nCommands and the pages they come from:")
for command, pages in commands.items():
    print(f"  {command}\n      {len(pages)}x: {', '.join(sorted(set(pages)))}")

bad = 0
for (kind, shell, environment, line), (code, output, files) in zip(jobs, results, strict=True):
    lines = [text for text in output.replace(str(WORK), "<work>").splitlines() if text.strip()]
    plan = [t for t in lines if t.startswith("Would install") or t.lstrip().startswith("+ ")]
    if kind == PAGE:
        extras = re.search(r"\[([\w,]+)\]", line).group(1).split(",")
        text = "\n".join(plan)
        names = ["cantus-agent", *(MARKER[extra] for extra in extras if MARKER[extra])]
        versions = {n: re.search(rf"(?<![\w-]){n}(?:==|-)(\d[\d.]*\d)", text) for n in names}
        ok = code == 0 and not files and all(versions.values()) and versions["cantus-agent"].group(1) == "0.7.0"
        bad += not ok
        found = ", ".join(f"{n} {m.group(1) if m else 'MISSING'}" for n, m in versions.items())
        print(f"\n{'PASS' if ok else 'FAIL'} [{shell}, {environment}] {line}\n    exit {code}; would install: {found}")
        if not ok:
            print("    " + "\n    ".join(lines[-6:]))
    else:
        print(f"\nCONTROL [{shell}, {environment}] {line}\n    exit {code}; files left behind: {files or 'none'}")
        shown = [t for t in lines if re.search("no matches|not found|error|ERROR|Would install", t)][:3]
        print("    " + "\n    ".join(t[:200] for t in shown))
print(f"\n{len(commands)} distinct commands, {2 * len(commands)} runs, {bad} failed")
sys.exit(bool(bad))
