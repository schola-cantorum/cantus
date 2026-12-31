#!/bin/bash
# build.sh <repo> <commit> <outdir> <python> <extras>: wheel of a commit from a git archive, installed in a fresh venv
set -e; R=$1; C=$(git -C "$R" rev-parse "$2"); O=$3; rm -rf "$O"; mkdir -p "$O/src"
git -C "$R" archive "$C" | tar -x -C "$O/src"
(cd "$O/src" && uv build -q --wheel -o "$O/dist")
W=$(ls "$O"/dist/*.whl); uv venv -q --python "$4" "$O/venv"; uv pip install -q --python "$O/venv/bin/python" "$W[$5]"
echo "commit $C"; echo "wheel $(basename "$W") sha256 $(shasum -a 256 "$W" | cut -d' ' -f1)"
(cd "$O" && "$O/venv/bin/python" -I -c "import cantus,sys,platform,fastapi,starlette,uvicorn;print('python',sys.version.split()[0],platform.platform());print('cantus',cantus.__version__,cantus.__file__);print('fastapi',fastapi.__version__,'starlette',starlette.__version__,'uvicorn',uvicorn.__version__)")
