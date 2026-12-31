#!/bin/zsh
# Stage 8 for T-0036: the installed console script and interpreter, in zsh, from a wheel built
# out of a `git archive` of the ticket commit. Usage: s8_t0036.zsh <repo> <commit> <workdir>
set -u
REPO=$1; COMMIT=$2; W=$3
rm -rf $W; mkdir -p $W/src $W/dist; cd $W
echo "## build"; echo "commit: $(git -C $REPO rev-parse $COMMIT)"
git -C $REPO archive $COMMIT | tar -x -C $W/src
uv build --wheel --out-dir $W/dist $W/src 2>&1 | tail -1
WHEEL=$(ls $W/dist/*.whl); echo "wheel: ${WHEEL:t}  sha256: $(shasum -a 256 $WHEEL | cut -d' ' -f1)"
marker='import cantus, cantus._install_hint, importlib.metadata as m; print("version", m.version("cantus-agent"), "| cantus from", cantus.__file__.replace("'$W'/", "<work>/"))'

echo; echo "## A. uv venv (no pip), no extras"
uv venv -q $W/a; VIRTUAL_ENV=$W/a uv pip install -q $WHEEL
source $W/a/bin/activate
echo "\$ which pip -> $(which pip 2>&1 | sed "s#$W/#<work>/#")"; echo "\$ python -m pip -> $(python -m pip --version 2>&1 | head -1)"
echo "\$ cantus serve --registry-import x:y"; cantus serve --registry-import x:y; echo "exit=$?"
echo "\$ cantus tui"; cantus tui; echo "exit=$?"
echo "\$ cantus --help (first line)"; cantus --help | head -1; echo "exit=${pipestatus[1]}"
echo "\$ python -c 'import cantus.serve'"; python -c 'import cantus.serve' 2>&1 | tail -1
LINE=$(cantus serve --registry-import x:y 2>&1)
UVCMD=$(print -r -- "$LINE" | sed -E 's/.*in a uv environment: (uv pip install "[^"]*").*/\1/')
echo "\$ $UVCMD    # copied from the line above"; eval "$UVCMD" 2>&1 | tail -1; echo "exit=$?"
echo "\$ python -c 'import cantus.serve; print(ok)'"; python -c 'import cantus.serve; print("import cantus.serve: ok")'
python -c "$marker"
deactivate

echo; echo "## B. uv venv with only the tui extra"
uv venv -q $W/b; VIRTUAL_ENV=$W/b uv pip install -q "${WHEEL}[tui]"
PORT=$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1",0)); print(s.getsockname()[1])' 2>/dev/null || echo 18765)
echo "pydantic_settings present: $($W/b/bin/python -c 'import importlib.util as u; print(u.find_spec("pydantic_settings") is not None)')"
tmux kill-session -t s8t0036 2>/dev/null
tmux new-session -d -s s8t0036 -x 100 -y 30 "$W/b/bin/cantus tui --url http://127.0.0.1:$PORT; echo EXITED=\$?; sleep 30"
sleep 4; echo "--- tmux pane after 4 s (cantus tui --url http://127.0.0.1:<free port>) ---"; tmux capture-pane -p -t s8t0036 | sed '/^ *$/d' | head -12
PANEPID=$(tmux list-panes -t s8t0036 -F '#{pane_pid}'); echo "pane process: $(ps -o command= -p $PANEPID | cut -c1-60 | sed "s#$W/#<work>/#")"
tmux kill-session -t s8t0036; echo "stopped tmux session s8t0036 (pane pid $PANEPID)"

echo; echo "## C. python -m venv (has pip), no extras"
python3.13 -m venv $W/c 2>/dev/null || /usr/bin/python3 -m venv $W/c
$W/c/bin/python -m pip install -q $WHEEL 2>&1 | tail -1
source $W/c/bin/activate
LINE=$(cantus serve --registry-import x:y 2>&1); echo "$LINE"
PIPCMD=$(print -r -- "$LINE" | sed -E 's/.*Run: (pip install "[^"]*").*/\1/')
echo "\$ $PIPCMD    # copied from the line above"; eval "$PIPCMD" -q 2>&1 | tail -1; echo "exit=$?"
python -c 'import cantus.serve; print("import cantus.serve: ok")'
python -c "$marker"
deactivate
