#!/bin/bash
# T-0039 stage 8, process rows: curl against a real `cantus serve` (TR-33, TR-18), and real WebSocket
# handshakes (TR-26). Run from a new directory outside the checkout that holds probe_tools.py and s8_ws_app.py.
set -u
V=$1; P=$2
export PATH="$V/bin:/usr/bin:/bin:/usr/sbin:/sbin"; export PYTHONPATH="$PWD"
wait_port(){ for i in $(seq 1 60); do lsof -nP -iTCP:$P -sTCP:LISTEN -a -p $1 >/dev/null 2>&1 && return 0; perl -e 'select(undef,undef,undef,0.2)'; done; return 1; }
post(){ curl -s -o body.tmp -w "$1: %{http_code} " "${@:2}" -d '{"a":1,"b":2}' http://127.0.0.1:$P/tools/add; cat body.tmp; echo; }
marker(){ [ -f marker.txt ] && tr '\n' ';' < marker.txt || echo absent; }
echo "## build"; python -c "import cantus,sys,platform,uvicorn,fastapi; print(cantus.__file__); print('cantus', cantus.__version__, 'python', sys.version.split()[0], 'uvicorn', uvicorn.__version__, 'fastapi', fastapi.__version__, platform.platform())"
echo "## strays before"; pgrep -fl "cantus serve|s8_ws_app" || echo none
lsof -nP -iTCP:$P -sTCP:LISTEN >/dev/null && { echo "port $P busy"; exit 2; }
rm -f marker.txt

echo; echo "## 1. cantus serve on defaults (port $P)"
cantus serve --registry-import probe_tools:registry --port $P > 1.out 2> 1.err & PID=$!
wait_port $PID && echo "pid $PID bound $P" || { echo "NOT BOUND"; cat 1.err; exit 3; }
post "curl -d alone (a form type)"
echo "marker.txt: $(marker)"
post "with Content-Type: text/plain" -H "Content-Type: text/plain"
echo "marker.txt: $(marker)"
post "with Content-Type: application/json and Origin http://localhost:8899" -H "Content-Type: application/json" -H "Origin: http://localhost:8899"
echo "marker.txt: $(marker)"
post "with Content-Type: application/json and Origin http://127.0.0.1:$P (own)" -H "Content-Type: application/json" -H "Origin: http://127.0.0.1:$P"
echo "marker.txt: $(marker)"
post "with Content-Type: application/json, no Origin" -H "Content-Type: application/json"
echo "marker.txt: $(marker)"
kill $PID; wait $PID 2>/dev/null
echo "server stderr:"; cat 1.err; echo "server stdout:"; cat 1.out

echo; echo "## 2. real WebSocket handshakes (script-built app on 127.0.0.1:$P)"
python s8_ws_app.py $P > 2.out 2> 2.err & PID=$!
wait_port $PID && echo "pid $PID bound $P" || { echo "NOT BOUND"; cat 2.err; exit 3; }
ws(){ curl -s -m 5 -o ws.body -w "$1: HTTP %{http_code} " "${@:2}" -H 'Connection: Upgrade' -H 'Upgrade: websocket' -H 'Sec-WebSocket-Version: 13' -H 'Sec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==' http://127.0.0.1:$P/ws; head -c 200 ws.body | tr -d '\000-\010\016-\037' ; echo; }
ws "handshake with Origin http://localhost:8899" -H "Origin: http://localhost:8899"
ws "handshake with Origin http://127.0.0.1:$P (own)" -H "Origin: http://127.0.0.1:$P"
ws "handshake without Origin"
kill $PID; wait $PID 2>/dev/null
echo "server stderr:"; cat 2.err

echo; echo "## strays after"; pgrep -fl "cantus serve|s8_ws_app" || echo none
lsof -nP -iTCP:$P -sTCP:LISTEN >/dev/null && echo "port $P still listening" || echo "port $P free"
