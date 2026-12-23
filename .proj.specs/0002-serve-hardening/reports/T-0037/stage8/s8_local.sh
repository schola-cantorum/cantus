#!/bin/bash
# T-0037 stage 8, local rows (AC-15 and the WebSocket row). Run from a directory outside the checkout.
set -u
V=$1; P=$2; LAN=$3
export PATH="$V/bin:/usr/bin:/bin:/usr/sbin:/sbin"; export PYTHONPATH="$PWD"  # the run directory, outside the checkout, so `cantus` can import s8_registry
wait_port(){ for i in $(seq 1 60); do lsof -nP -iTCP:$P -sTCP:LISTEN -a -p $1 >/dev/null 2>&1 && return 0; perl -e 'select(undef,undef,undef,0.2)'; done; return 1; }
echo "## build"; python -c "import cantus,sys,platform; print(cantus.__file__); print(cantus.__version__, sys.version.split()[0], platform.platform())"
echo "## strays before"; pgrep -fl "cantus serve|s8_uvicorn_any" || echo none
lsof -nP -iTCP:$P -sTCP:LISTEN >/dev/null && { echo "port $P busy"; exit 2; }

echo; echo "## 1. cantus serve --host 0.0.0.0 (auth none)"
cantus serve --registry-import s8_registry:registry --host 0.0.0.0 --port $P > 1.out 2> 1.err; echo "exit status: $?"
echo "stderr:"; cat 1.err; echo "uvicorn start lines in stderr: $(grep -c 'Uvicorn running\|Started server process' 1.err)"
lsof -nP -iTCP:$P -sTCP:LISTEN >/dev/null && echo "port $P LISTENING" || echo "port $P not listening"

echo; echo "## 2. cantus serve --host 127.0.0.1 --allow-unauthenticated-remote"
cantus serve --registry-import s8_registry:registry --host 127.0.0.1 --port $P --allow-unauthenticated-remote > 2.out 2> 2.err & PID=$!
wait_port $PID && echo "pid $PID bound $P" || echo "NOT BOUND"
curl -s -o 2.body -w "local POST /tools/add: %{http_code} " -X POST -H 'Content-Type: application/json' -d '{"a":1,"b":2}' http://127.0.0.1:$P/tools/add; cat 2.body; echo
curl -s -o 2r.body -w "relayed POST /tools/add (X-Forwarded-For): %{http_code} " -X POST -H 'Content-Type: application/json' -H 'X-Forwarded-For: 1.2.3.4' -d '{"a":1,"b":2}' http://127.0.0.1:$P/tools/add; cat 2r.body; echo
kill $PID; wait $PID 2>/dev/null
echo "stderr:"; cat 2.err; echo "opt-out warning count: $(grep -c 'allow_unauthenticated_remote is set' 2.err)"

echo; echo "## 3. uvicorn.run(app, host=\"0.0.0.0\") with default Settings; LAN address $LAN"
python s8_uvicorn_any.py $P > 3.out 2> 3.err & PID=$!
wait_port $PID && echo "pid $PID bound $P" || echo "NOT BOUND"
curl -s -o 3lan.body -w "POST http://$LAN:$P/tools/add: %{http_code} " -X POST -H 'Content-Type: application/json' -d '{"a":1,"b":2}' http://$LAN:$P/tools/add; cat 3lan.body; echo
curl -s -o 3lo.body -w "POST http://127.0.0.1:$P/tools/add: %{http_code} " -X POST -H 'Content-Type: application/json' -d '{"a":1,"b":2}' http://127.0.0.1:$P/tools/add; cat 3lo.body; echo
echo; echo "## 4. real WebSocket handshakes against the same process"
python s8_ws_client.py $P direct
python s8_ws_client.py $P relay
curl -s -i -m 5 -H 'Connection: Upgrade' -H 'Upgrade: websocket' -H 'Sec-WebSocket-Version: 13' -H 'Sec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==' -H 'X-Forwarded-For: 1.2.3.4' http://127.0.0.1:$P/ws | tr -d '\r' | sed 's/^/  curl> /'
echo
kill $PID; wait $PID 2>/dev/null
echo "server stderr:"; cat 3.err
echo; echo "## strays after"; pgrep -fl "cantus serve|s8_uvicorn_any" || echo none
lsof -nP -iTCP:$P -sTCP:LISTEN >/dev/null && echo "port $P still listening" || echo "port $P free"
