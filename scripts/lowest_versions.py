"""Shows that an environment really holds the lowest versions that cantus declares (T-0034).

    python scripts/lowest_versions.py dev serve providers tui huggingface
    python scripts/lowest_versions.py --core
    python scripts/lowest_versions.py --core providers

The job `lowest` of .github/workflows/test.yml installs with `uv pip install --resolution
lowest-direct` and runs the first line before pytest. For each direct dependency of cantus and of
the named extras it compares the installed version with the declared lower bound, and imports the
package, and makes the client of a provider: the test suite skips a module whose import fails, and
would stay green. A package that
cannot be at its bound stands in LIFTED with the reason; every other difference is a failure.

The other lines are for an environment without `serve`. There nothing is lifted: pydantic is at its
bound as well, httpx is the newest, and the core runs a tool through an agent.

Status 0 when all is as declared, 1 otherwise, 2 for a wrong call. Standard library only: `--core` has nothing else.
"""

from __future__ import annotations

import importlib
import json
import re
import sys
from importlib import metadata

# The module to import for each distribution whose name is not that of its module.
MODULES = {
    "google-cloud-pubsub": "google.cloud.pubsub_v1",
    "google-genai": "google.genai",
    "pydantic-settings": "pydantic_settings",
    "pynacl": "nacl.signing",
    "pytest-cov": "pytest_cov",
    "pytest-recording": "pytest_recording",
    "pyyaml": "yaml",
}
# Imported is not enough: an old SDK can fail as soon as its client is made. That sends nothing.
CLIENTS = {"anthropic": "Anthropic", "google-genai": "Client", "groq": "Groq", "openai": "OpenAI"}
# Direct dependencies that this environment cannot hold at their bound, and why.
LIFTED = {
    "pydantic": "pydantic-settings, of `serve`, asks for 2.7; `--core` tests the bound",
}


def _release(version: str) -> tuple[int, ...]:
    """`0.30` and `0.30.0` are one version."""
    numbers = [int(n) for n in re.match(r"\d+(?:\.\d+)*", version)[0].split(".")]  # type: ignore[index]
    while len(numbers) > 1 and numbers[-1] == 0:
        numbers.pop()
    return tuple(numbers)


def declared(requires: list[str], extras: set[str]) -> dict[str, str | None]:
    """The lower bound of each direct dependency without an extra and of ``extras``; None without a bound."""
    bounds: dict[str, str | None] = {}
    for text in requires:
        requirement, _, marker = text.partition(";")
        extra = re.fullmatch(r"\s*extra\s*==\s*['\"]([\w-]+)['\"]\s*", marker)
        if marker and not extra:
            of = re.search(r"extra\s*==\s*['\"]([\w-]+)['\"]", marker)
            if of is None or of[1] in extras:
                raise SystemExit(f"cannot judge the marker of {text!r}")
            continue
        if extra and extra[1] not in extras:
            continue
        name, inner, spec = re.match(r"\s*([\w.-]+)\s*(?:\[([^\]]*)\])?\s*(.*)", requirement).groups()  # type: ignore[union-attr]
        if name == "cantus-agent":  # an extra that is made of others
            found = declared(requires, {e.strip() for e in inner.split(",")})
        else:
            low = re.search(r">=\s*([\w.]+)", spec)
            found = {name.lower(): low[1] if low else None}
        for other, bound in found.items():
            if bounds.setdefault(other, bound) != bound:
                raise SystemExit(f"{other} has two bounds, {bounds[other]} and {bound}: only the higher one is installed")
    return bounds


def problems(bounds: dict[str, str | None], lifted: dict[str, str]) -> list[str]:
    """One line for each dependency that is not at its bound, or cannot be imported."""
    found = []
    for name, bound in sorted(bounds.items()):
        try:
            installed = metadata.version(name)
        except metadata.PackageNotFoundError:
            found.append(f"{name} is not installed")
            continue
        print(f"{name:24} declared {bound or 'nothing':10} installed {installed}")
        if bound is None:
            found.append(f"{name} has no lower bound")
        elif _release(installed) != _release(bound) and name not in lifted:
            found.append(f"{name} is {installed}, not {bound}: what lifts it belongs into LIFTED, or the bound is raised")
        elif _release(installed) == _release(bound) and name in lifted:
            found.append(f"{name} is at its bound {bound}: take it out of LIFTED")
        try:
            module = importlib.import_module(MODULES.get(name, name.replace("-", "_")))
            if name in CLIENTS:
                getattr(module, CLIENTS[name])(api_key="not-a-key")
        except Exception as error:
            found.append(f"{name} {installed} cannot be used: {type(error).__name__}: {error}")
    return found


def run_a_tool() -> list[str]:
    """A tool runs through an agent whose model is a script."""
    from cantus import Agent, tool

    ran = []

    @tool
    def add(a: int, b: int) -> int:
        """Add two numbers."""
        ran.append((a, b))
        return a + b

    class Model:
        replies = [
            {"thought": "use a tool", "action": {"tool_name": "add", "args": {"a": 17, "b": 25}}},
            {"thought": "done", "action": {"final_answer": "42"}},
        ]

        def generate(self, prompt: str, **_: object) -> str:
            return json.dumps(self.replies[len(ran)])

    last = Agent(model=Model(), tools=[add]).run("What is 17 plus 25?").stream[-1]
    if ran != [(17, 25)] or getattr(last, "answer", None) != "42":
        return [f"the agent did not run the tool as asked: ran {ran}, ended with {last!r}"]
    print("a tool ran through an agent")
    return []


def main(arguments: list[str]) -> int:
    core = arguments[:1] == ["--core"]
    extras = arguments[1:] if core else arguments
    if not arguments or any(a.startswith("-") for a in extras):
        print(__doc__, file=sys.stderr)
        return 2
    print("Python", sys.version.split()[0], sys.executable)
    requires = metadata.requires("cantus-agent") or []
    if unknown := [a for a in extras if not any(re.search(rf"extra\s*==\s*['\"]{re.escape(a)}['\"]", t) for t in requires)]:
        print("cantus has no extra", *unknown, file=sys.stderr)
        return 2
    bounds = declared(requires, set(extras))
    found = problems(bounds, {} if core else LIFTED)
    if core and not found:
        found = run_a_tool()
    for line in found:
        print("FAIL:", line, file=sys.stderr)
    return 1 if found or not bounds else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
