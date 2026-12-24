#!/bin/zsh
# argv: directory of this script's python, optional PYTHONPATH for a baseline
PY=$1; HERE=${0:A:h}
free(){ $PY -c "import socket;s=socket.socket();s.bind(('127.0.0.1',0));print(s.getsockname()[1])"; }
for kw in '{}' '{"auth_mode":"bearer","bearer_token":"tok-1"}'; do
 P=$(free); L=$(mktemp); PYTHONPATH=$2 $PY $HERE/student_app.py $P "$kw" > $L 2>&1 & PID=$!
 for i in {1..80}; do curl -s -o /dev/null http://127.0.0.1:$P/health && break; sleep 0.1; done
 echo "== settings $kw"
 q(){ printf '%-46s' "$1"; shift; curl -s --max-time 5 --path-as-is -w ' [%{http_code}]\n' "$@"; }
 E=(-H "Host: evil.example:$P" -H "Origin: http://evil.example" -H "Content-Type: text/plain" --data x); Y=(-H "Host: evil.example" -H "X-Forwarded-For: 1.2.3.4")
 q "cross-site POST /bot/run" $E http://127.0.0.1:$P/bot/run
 q "cross-site POST /channels/run" $E http://127.0.0.1:$P/channels/run
 q "cross-site POST /%63hannels/run (encoded c)" $E http://127.0.0.1:$P/%63hannels/run
 q "relayed GET /index.html" $Y http://127.0.0.1:$P/index.html
 q "relayed GET /channels/..%2Findex.html" $Y http://127.0.0.1:$P/channels/..%2Findex.html
 $PY - $P <<'PYEOF'
import sys,asyncio,websockets
p=sys.argv[1]
async def go(path):
    try:
        async with websockets.connect(f"ws://127.0.0.1:{p}{path}",origin="http://evil.example",additional_headers={"X-Forwarded-For":"1.2.3.4"}) as w:
            await w.send("hi"); return "accepted, read back: "+await w.recv()
    except Exception as e: return f"{type(e).__name__}: {e}"
for path in ("/bot/ws","/channels/ws"): print(f"{'cross-origin WebSocket '+path:46}"+asyncio.run(go(path)))
PYEOF
 kill $PID; wait $PID 2>/dev/null; echo "-- server output"; cat $L; rm $L
done
