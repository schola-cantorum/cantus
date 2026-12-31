#!/bin/bash
# T-0038 stage 8, local rows (TR-71, TR-12 on the real surface, the WebSocket row). Run from a directory outside the checkout.
set -u
V=$1; P=$2; LABEL=$3
export PATH="$V/bin:/usr/bin:/bin:/usr/sbin:/sbin"; export PYTHONPATH="$PWD"  # the run directory, so `cantus` can import s8_registry
wait_port(){ for i in $(seq 1 60); do lsof -nP -iTCP:$P -sTCP:LISTEN -a -p $1 >/dev/null 2>&1 && return 0; perl -e 'select(undef,undef,undef,0.2)'; done; return 1; }
post(){ curl -s -o body.tmp -w "$1: %{http_code} " -X POST -H 'Content-Type: application/json' "${@:2}" -d '{"a":1,"b":2}' http://127.0.0.1:$P/tools/add; cat body.tmp; echo; }
echo "## build ($LABEL)"; python -c "import cantus,sys,platform,uvicorn,importlib.util as u; print(cantus.__file__); print('cantus', cantus.__version__, 'python', sys.version.split()[0], 'uvicorn', uvicorn.__version__, 'httptools', bool(u.find_spec('httptools')), platform.platform())"
echo "## strays before"; pgrep -fl "cantus serve|s8_ws_app" || echo none
lsof -nP -iTCP:$P -sTCP:LISTEN >/dev/null && { echo "port $P busy"; exit 2; }
rm -f calls.txt

echo; echo "## 1. cantus serve on defaults"
cantus serve --registry-import s8_registry:registry --port $P > 1.out 2> 1.err & PID=$!
wait_port $PID && echo "pid $PID bound $P" || { echo "NOT BOUND"; cat 1.err; exit 3; }
post "forged Host attacker.example:$P" -H "Host: attacker.example:$P"
echo "calls.txt after the forged request: $( [ -f calls.txt ] && cat calls.txt || echo absent )"
post "default Host"
echo "calls.txt after the default request: $( [ -f calls.txt ] && cat calls.txt || echo absent )"
post "Host 0.0.0.0:$P" -H "Host: 0.0.0.0:$P"
post "Host localhost:1" -H "Host: localhost:1"
echo "-- raw socket (no curl): missing and repeated Host"
python s8_raw.py $P none; python s8_raw.py $P two; python s8_raw.py $P two-same
echo "calls.txt at the end: $(cat calls.txt 2>/dev/null | tr '\n' ';')"
kill $PID; wait $PID 2>/dev/null
echo "server stderr:"; cat 1.err

if [ "$LABEL" = "ticket-build" ]; then
echo; echo "## 2. real WebSocket handshakes (script-built app on 127.0.0.1)"
python s8_ws_app.py $P > 2.out 2> 2.err & PID=$!
wait_port $PID && echo "pid $PID bound $P" || { echo "NOT BOUND"; cat 2.err; exit 3; }
python s8_ws_client.py $P
# The websockets client adds its own Host header beside a given one, and uvicorn's HTTP layer then
# answers the duplicate before the app (see local.vacuous-1.log). curl sends exactly one Host.
curl -s -m 5 -o ws.body -w "handshake with Host attacker.example:$P (curl): HTTP %{http_code} " -H "Host: attacker.example:$P" -H 'Connection: Upgrade' -H 'Upgrade: websocket' -H 'Sec-WebSocket-Version: 13' -H 'Sec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==' http://127.0.0.1:$P/ws; cat ws.body; echo
curl -s -m 5 -o ws2.body -w "handshake with the default Host (curl): HTTP %{http_code}\n" -H 'Connection: Upgrade' -H 'Upgrade: websocket' -H 'Sec-WebSocket-Version: 13' -H 'Sec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==' http://127.0.0.1:$P/ws
kill $PID; wait $PID 2>/dev/null
echo "server stderr:"; cat 2.err

fi
echo; echo "## strays after"; pgrep -fl "cantus serve|s8_ws_app" || echo none
lsof -nP -iTCP:$P -sTCP:LISTEN >/dev/null && echo "port $P still listening" || echo "port $P free"
