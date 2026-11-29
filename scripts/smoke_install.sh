#!/usr/bin/env bash
# scripts/smoke_install.sh — tri-platform install smoke for cantus-agent.
#
# This script is the smoke. The cross-platform-install workflow runs it on
# Linux, macOS and Windows (Git Bash), and contributors and students can run it
# on their own machine. It needs `uv`; local mode also needs `git`.
#
# Usage:
#   bash scripts/smoke_install.sh            # build the checkout's wheel and test it
#   bash scripts/smoke_install.sh 0.7.0      # test cantus-agent==0.7.0 from PyPI
#                                            # (0.7.0 or later: earlier releases have no `tool`)
#
# It installs into a throwaway virtual environment under a temporary directory
# and deletes it on exit, so your own Python and the repository's .venv are left
# untouched. Local mode builds with `uv build` (an sdist, then the wheel from that
# sdist, as the release does) into the same temporary directory.
#
# Every check imports cantus with `python -I`, so the current directory is never
# on sys.path, and asserts that cantus came from the environment's site-packages.
# Exits non-zero on the first failing step.
#
# Optional: SMOKE_PYTHON selects the interpreter for the virtual environment
# (passed to `uv venv --python`, for example 3.12).

set -euo pipefail

VERSION="${1:-}"
if [ -n "$VERSION" ]; then
  # Only a plain release version may reach the requirement string.
  if ! [[ "$VERSION" =~ ^[0-9]+(\.[0-9]+){1,3}((a|b|rc)[0-9]+)?(\.post[0-9]+)?(\.dev[0-9]+)?$ ]]; then
    echo "FAIL: '$VERSION' is not a version number such as 0.7.0" >&2
    exit 2
  fi
  MODE="pypi"
else
  MODE="local"
fi

command -v uv > /dev/null || { echo "FAIL: uv is not on PATH" >&2; exit 2; }

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TMP="$(mktemp -d "${TMPDIR:-/tmp}/cantus-smoke.XXXXXX")"
trap 'rm -rf "$TMP"' EXIT

echo "==> Step 0: virtual environment in a temporary directory"
if [ -n "${SMOKE_PYTHON:-}" ]; then
  uv venv --quiet --python "$SMOKE_PYTHON" "$TMP/venv"
else
  uv venv --quiet "$TMP/venv"
fi
if [ -x "$TMP/venv/bin/python" ]; then
  VENV_PY="$TMP/venv/bin/python"
  CANTUS_BIN="$TMP/venv/bin/cantus"
else
  VENV_PY="$TMP/venv/Scripts/python.exe"
  CANTUS_BIN="$TMP/venv/Scripts/cantus.exe"
fi
"$VENV_PY" -I -c "import sys; print('venv python', sys.version.split()[0], sys.prefix)"

if [ "$MODE" = "local" ]; then
  echo "==> Step 1: uv build (sdist, then the wheel from the sdist)"
  uv build --quiet --out-dir "$TMP/dist" "$REPO"
  shopt -s nullglob
  wheels=("$TMP"/dist/*.whl)
  shopt -u nullglob
  if [ "${#wheels[@]}" -ne 1 ]; then
    echo "FAIL: expected one wheel in the build output, found ${#wheels[@]}" >&2
    exit 1
  fi
  WHEEL="${wheels[0]}"
  echo "built $(basename "$WHEEL")"
fi

# spec EXTRAS -> the requirement to install, with EXTRAS (comma-separated) if any.
spec() {
  local extras="${1:-}"
  if [ "$MODE" = "local" ]; then
    printf '%s' "${WHEEL}${extras:+[$extras]}"
  else
    printf '%s' "cantus-agent${extras:+[$extras]}==${VERSION}"
  fi
}

# The installed-package check. Fails closed: cantus must resolve inside this
# environment's purelib, and the distribution's version must match the module's.
CHECK='
import importlib.metadata as md
import sys
import sysconfig
from pathlib import Path

from cantus import Agent, load_chat_model, tool  # noqa: F401
import cantus

module = Path(cantus.__file__).resolve()
purelib = Path(sysconfig.get_paths()["purelib"]).resolve()
dist_version = md.version("cantus-agent")
print(f"cantus.__file__ = {module}")
print(f"purelib         = {purelib}")
print(f"version         = {dist_version} (distribution), {cantus.__version__} (module)")
if not module.is_relative_to(purelib):
    sys.exit("FAIL: cantus was imported from outside the environment site-packages")
if dist_version != cantus.__version__:
    sys.exit("FAIL: the installed distribution and the imported module disagree on the version")
print("ok: cantus is the installed package")
'

echo "==> Step 2: uv pip install $(spec)"
uv pip install --quiet --python "$VENV_PY" "$(spec)"

echo "==> Step 3: import check (python -I)"
"$VENV_PY" -I -c "$CHECK"

echo "==> Step 4: uv pip install $(spec serve,openai) and cantus serve --help"
uv pip install --quiet --python "$VENV_PY" "$(spec serve,openai)"
"$CANTUS_BIN" serve --help > /dev/null
echo "ok: cantus serve --help"

echo "==> Step 5: uv pip install $(spec runtime)"
uv pip install --quiet --python "$VENV_PY" "$(spec runtime)"

echo "==> Step 6: bitsandbytes presence assertion (in the smoke environment)"
installed="$(uv pip list --python "$VENV_PY" 2>/dev/null)"
case "$(uname -s)" in
  Linux*)
    if ! grep -qi '^bitsandbytes' <<< "$installed"; then
      echo "FAIL: bitsandbytes missing on Linux runtime extras" >&2
      exit 1
    fi
    echo "ok: bitsandbytes present on Linux"
    ;;
  Darwin*|MINGW*|MSYS*|CYGWIN*)
    if grep -qi '^bitsandbytes' <<< "$installed"; then
      echo "FAIL: bitsandbytes unexpectedly present on $(uname -s)" >&2
      exit 1
    fi
    echo "ok: bitsandbytes absent on $(uname -s)"
    ;;
  *)
    echo "warn: skipping bitsandbytes assertion on unrecognised OS $(uname -s)"
    ;;
esac

if [ "$MODE" = "local" ]; then
  echo "==> Step 7: file-integrity check (installed files vs tracked sources)"
  git -C "$REPO" ls-files -- 'cantus/*.py' cantus/py.typed | "$VENV_PY" -I -c '
import importlib.metadata as md
import sys

expected = set(sys.stdin.read().split())
installed = set()
for path in md.files("cantus-agent") or []:
    name = str(path).replace("\\", "/")
    # Count a file only if the wheel recorded it and it is on disk.
    if name.startswith("cantus/") and (name.endswith(".py") or name == "cantus/py.typed"):
        if path.locate().exists():
            installed.add(name)
missing = sorted(expected - installed)
extra = sorted(installed - expected)
for name in missing:
    print(f"missing from the wheel: {name}")
for name in extra:
    print(f"in the wheel but not tracked: {name}")
if not expected:
    sys.exit("FAIL: git listed no tracked files under cantus/")
if missing or extra:
    sys.exit("FAIL: the installed files differ from the tracked sources")
print(f"ok: {len(installed)} files match the tracked sources")
'

  echo "==> Step 8: negative check (the same check from the repository root, without -I, must fail)"
  if (cd "$REPO" && "$VENV_PY" -c "$CHECK") > "$TMP/negative.log" 2>&1; then
    cat "$TMP/negative.log"
    echo "FAIL: the check accepted an import from the source tree" >&2
    exit 1
  fi
  if ! grep -q 'outside the environment site-packages' "$TMP/negative.log"; then
    cat "$TMP/negative.log"
    echo "FAIL: the check failed for a reason other than the source-tree import" >&2
    exit 1
  fi
  grep 'cantus.__file__' "$TMP/negative.log"
  echo "ok: the check rejects cantus imported from the source tree"
fi

echo "==> Smoke install OK ($MODE mode)"
