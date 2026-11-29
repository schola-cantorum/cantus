#!/usr/bin/env bash
# scripts/smoke_install.sh — tri-platform install smoke for cantus-agent.
#
# This script is the smoke. The cross-platform-install workflow runs it on
# Linux, macOS and Windows (Git Bash), and contributors and students can run it
# on their own machine. It needs `uv`; local mode also needs `git` and a git
# checkout (a downloaded ZIP is not enough).
#
# Usage:
#   bash scripts/smoke_install.sh            # build this checkout's wheel and test it
#   bash scripts/smoke_install.sh 0.7.0      # test cantus-agent==0.7.0 from PyPI
#                                            # (0.7.0 or later: earlier releases have no `tool`)
#
# What it writes where:
# - Everything goes into one temporary directory that is deleted on exit: a
#   virtual environment, and in local mode a copy of the checkout's tracked files
#   (with your uncommitted edits) and the sdist and wheel `uv build` makes from
#   that copy (an sdist, then the wheel from the sdist, as the release does).
#   The checkout itself is only read, and your own Python and the repository's
#   .venv are left untouched.
# - The `[runtime]` step downloads several GB (torch and friends). uv keeps the
#   downloads in its cache for next time; `uv cache clean` removes them.
#
# The installed-package check runs with `python -I`, so the current directory
# and PYTHON* variables never reach sys.path, and it asserts that cantus came
# from the environment's site-packages. Step 8 deliberately runs it once without
# `-I` from the checkout and expects it to fail. Exits non-zero on the first
# failing step.
#
# Optional: SMOKE_PYTHON selects the interpreter for the virtual environment
# (passed to `uv venv --python`: a version such as 3.12 or a path). When CI=true
# it is required.

set -euo pipefail

VERSION="${1:-}"
if [ -n "$VERSION" ]; then
  # A PEP 440 release, pre-release, post or dev version only: nothing else may
  # reach the requirement string.
  if ! [[ "$VERSION" =~ ^[0-9]+(\.[0-9]+){1,3}((a|b|rc)[0-9]+)?(\.post[0-9]+)?(\.dev[0-9]+)?$ ]]; then
    echo "FAIL: '$VERSION' is not a version number such as 0.7.0" >&2
    exit 2
  fi
  MODE="pypi"
else
  MODE="local"
fi

command -v uv > /dev/null || { echo "FAIL: uv is not on PATH" >&2; exit 2; }

REPO="$(CDPATH='' cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
if [ "$MODE" = "local" ]; then
  command -v git > /dev/null || { echo "FAIL: local mode needs git on PATH" >&2; exit 2; }
  if ! git -C "$REPO" rev-parse --is-inside-work-tree > /dev/null 2>&1; then
    echo "FAIL: local mode needs a git checkout; $REPO is not one" >&2
    exit 2
  fi
fi

SMOKE_TMP="$(mktemp -d "${TMPDIR:-/tmp}/cantus-smoke.XXXXXX")"
trap 'rm -rf "$SMOKE_TMP"' EXIT
# An absolute path, so Step 8 still finds the venv after it changes directory
# (TMPDIR may be relative).
SMOKE_TMP="$(CDPATH='' cd -- "$SMOKE_TMP" && pwd)"
# Git Bash on Windows: hand native tools (uv, python.exe) a Windows path such as
# C:/Users/.../Temp/..., because MSYS does not convert every argument form; a
# wheel path followed by [extras] reaches uv unconverted as D:/tmp/....
if command -v cygpath > /dev/null 2>&1; then
  SMOKE_TMP="$(cygpath -m "$SMOKE_TMP")"
fi

echo "==> Step 0: virtual environment in a temporary directory"
# In CI the workflow must name the interpreter; an empty value would let uv pick
# one silently and the gate would no longer say which Python it tested.
if [ "${CI:-}" = "true" ] && [ -z "${SMOKE_PYTHON:-}" ]; then
  echo "FAIL: CI is set but SMOKE_PYTHON is empty; pass the interpreter to test" >&2
  exit 2
fi
if [ -n "${SMOKE_PYTHON:-}" ]; then
  uv venv --quiet --python "$SMOKE_PYTHON" "$SMOKE_TMP/venv"
else
  uv venv --quiet "$SMOKE_TMP/venv"
fi
if [ -x "$SMOKE_TMP/venv/bin/python" ]; then
  VENV_PY="$SMOKE_TMP/venv/bin/python"
  CANTUS_BIN="$SMOKE_TMP/venv/bin/cantus"
elif [ -x "$SMOKE_TMP/venv/Scripts/python.exe" ]; then
  VENV_PY="$SMOKE_TMP/venv/Scripts/python.exe"
  CANTUS_BIN="$SMOKE_TMP/venv/Scripts/cantus.exe"
else
  echo "FAIL: uv venv created no interpreter under $SMOKE_TMP/venv" >&2
  exit 1
fi
"$VENV_PY" -I -c "import sys; print('venv python', sys.version.split()[0], 'based on', sys.base_prefix)"

# tracked_files PATHSPEC... -> NUL-separated tracked paths that exist in the
# working tree (a tracked file deleted but not yet committed is skipped).
tracked_files() {
  git -C "$REPO" ls-files -z -- "$@" | while IFS= read -r -d '' name; do
    if [ -e "$REPO/$name" ]; then printf '%s\0' "$name"; fi
  done
}

if [ "$MODE" = "local" ]; then
  echo "==> Step 1: copy the tracked files, then uv build (an sdist, then the wheel from the sdist)"
  mkdir "$SMOKE_TMP/src"
  tracked_files | (cd "$REPO" && tar --null -T - -cf -) | tar -xf - -C "$SMOKE_TMP/src"
  uv build --quiet --out-dir "$SMOKE_TMP/dist" "$SMOKE_TMP/src"
  shopt -s nullglob
  sdists=("$SMOKE_TMP"/dist/*.tar.gz)
  wheels=("$SMOKE_TMP"/dist/*.whl)
  shopt -u nullglob
  if [ "${#sdists[@]}" -ne 1 ] || [ "${#wheels[@]}" -ne 1 ]; then
    echo "FAIL: expected one sdist and one wheel, found ${#sdists[@]} and ${#wheels[@]}" >&2
    exit 1
  fi
  WHEEL="${wheels[0]}"
  echo "built $(basename "${sdists[0]}") and, from it, $(basename "$WHEEL")"
fi

# requirement EXTRAS -> the requirement to install, with EXTRAS (comma-separated) if any.
requirement() {
  local extras="${1:-}"
  if [ "$MODE" = "local" ]; then
    printf '%s' "${WHEEL}${extras:+[$extras]}"
  else
    printf '%s' "cantus-agent${extras:+[$extras]}==${VERSION}"
  fi
}

# The installed-package check. Fails closed: cantus must resolve inside this
# environment's purelib, and the distribution's version must match the module's.
# shellcheck disable=SC2016  # Python source: the backticks are literal text.
CHECK='
import importlib.metadata as md
import sys
import sysconfig
from pathlib import Path

try:
    from cantus import Agent, load_chat_model, tool
except ImportError as exc:
    sys.exit(f"FAIL: {exc} (cantus-agent releases before 0.7.0 have no `tool`)")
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

echo "==> Step 2: uv pip install $(requirement)"
uv pip install --quiet --python "$VENV_PY" "$(requirement)"

echo "==> Step 3: import check (python -I)"
"$VENV_PY" -I -c "$CHECK"

echo "==> Step 4: uv pip install $(requirement serve,openai) and cantus serve --help"
uv pip install --quiet --python "$VENV_PY" "$(requirement serve,openai)"
help_text="$("$CANTUS_BIN" serve --help)"
echo "${help_text%%$'\n'*}"
echo "ok: cantus serve --help"

echo "==> Step 5: uv pip install $(requirement runtime)"
uv pip install --quiet --python "$VENV_PY" "$(requirement runtime)"

echo "==> Step 6: bitsandbytes presence assertion (in the smoke environment)"
installed="$(uv pip list --python "$VENV_PY")"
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
  tracked_files 'cantus/*.py' cantus/py.typed | "$VENV_PY" -I -c '
import importlib.metadata as md
import sys

expected = {name for name in sys.stdin.read().split("\0") if name}
if not expected:
    sys.exit("FAIL: git listed no tracked files under cantus/")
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
    print(f"tracked but not installed: {name}")
for name in extra:
    print(f"installed but not tracked: {name}")
if missing or extra:
    sys.exit("FAIL: the installed files differ from the tracked sources")
print(f"ok: {len(installed)} file names match the tracked sources (names, not contents)")
'

  echo "==> Step 8: negative check (the same check from the checkout, without -I, must fail)"
  # -B keeps .pyc files out of the checkout; PYTHONPATH and PYTHONSAFEPATH are
  # cleared so only the current directory decides where cantus comes from.
  if (cd "$REPO" && env -u PYTHONPATH -u PYTHONSAFEPATH "$VENV_PY" -B -c "$CHECK") \
      > "$SMOKE_TMP/negative.log" 2>&1; then
    cat "$SMOKE_TMP/negative.log"
    echo "FAIL: the check accepted an import from the source tree" >&2
    exit 1
  fi
  if ! grep -q 'outside the environment site-packages' "$SMOKE_TMP/negative.log"; then
    cat "$SMOKE_TMP/negative.log"
    echo "FAIL: the check failed for a reason other than the source-tree import" >&2
    exit 1
  fi
  grep 'cantus.__file__' "$SMOKE_TMP/negative.log"
  # Confirm the rejected module really was the checkout's own cantus/.
  (cd "$REPO" && env -u PYTHONPATH -u PYTHONSAFEPATH "$VENV_PY" -B -c '
import sys
from pathlib import Path
import cantus
module = Path(cantus.__file__).resolve()
if not module.is_relative_to((Path.cwd() / "cantus").resolve()):
    sys.exit(f"FAIL: the rejected import was {module}, not the checkout source tree")
')
  echo "ok: the check rejects cantus imported from the checkout's source tree"
fi

echo "==> Smoke install OK ($MODE mode)"
