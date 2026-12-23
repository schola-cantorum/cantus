#!/bin/bash
set -u
# Usage: cf.sh <empty-work-dir> <port>. Starts echo_scope.py and a cloudflared quick tunnel in front of it,
# sends one POST and one GET through the tunnel, and stops both by pid.
ROOT=$(git -C "$(dirname "$0")" rev-parse --show-toplevel)  # repository root
D=$1; PORT=$2; cd "$D"; rm -f cf.jsonl
echo "== strays before:"; pgrep -fl "echo_scope.py|cloudflared tunnel" || echo none
if lsof -nP -iTCP:$PORT -sTCP:LISTEN >/dev/null; then echo "port $PORT busy"; exit 2; fi
RELAY_PROBE_LOG=$D/cf.jsonl $ROOT/.venv/bin/python $ROOT/.proj.specs/0002-serve-hardening/reports/relay-probe/echo_scope.py --port $PORT --label cloudflared > echo.log 2>&1 &
EP=$!
for i in $(seq 1 50); do lsof -nP -iTCP:$PORT -sTCP:LISTEN -a -p $EP >/dev/null 2>&1 && break; perl -e 'select(undef,undef,undef,0.2)'; done
lsof -nP -iTCP:$PORT -sTCP:LISTEN -a -p $EP >/dev/null || { echo "echo not bound"; kill $EP; exit 3; }
echo "== echo pid $EP bound on $PORT"
curl -s -o /dev/null -w "control direct: %{http_code}\n" -X POST -H 'Content-Type: application/json' -d '{"a":1}' http://127.0.0.1:$PORT/tools/add
URL=""; CP=""
for attempt in 1 2 3 4; do
  cloudflared tunnel --no-autoupdate --url http://127.0.0.1:$PORT > cf.log 2>&1 &
  CP=$!
  for i in $(seq 1 100); do
    URL=$(grep -oE 'https://[a-z0-9-]+\.trycloudflare\.com' cf.log | grep -v '//api\.' | head -1)
    [ -n "$URL" ] && break
    grep -q "failed to request quick Tunnel\|failed to parse quick Tunnel" cf.log && break
    perl -e 'select(undef,undef,undef,0.3)'
  done
  [ -n "$URL" ] && break
  echo "== attempt $attempt failed: $(grep -m1 'failed' cf.log)"; kill $CP 2>/dev/null; wait $CP 2>/dev/null
done
echo "== tunnel url: ${URL:-none}"
if [ -n "$URL" ]; then
  H=${URL#https://}; IP=""
  for i in $(seq 1 60); do IP=$(curl -s -m 10 -H 'accept: application/dns-json' "https://cloudflare-dns.com/dns-query?name=$H&type=A" | grep -oE '"data":"[0-9.]+"' | head -1 | grep -oE '[0-9.]+'); [ -n "$IP" ] && break; perl -e 'select(undef,undef,undef,2)'; done
  echo "== resolved $H -> ${IP:-none}"
  R="--resolve $H:443:$IP"
  for i in $(seq 1 60); do code=$(curl -s $R -m 15 -o resp.json -w "%{http_code}" -X POST -H 'Content-Type: application/json' -d '{"a":1,"b":2}' "$URL/tools/add"); [ "$code" = 200 ] && break; perl -e 'select(undef,undef,undef,2)'; done
  echo "tunnel POST: $code"
  curl -s $R -m 15 -o /dev/null -w "tunnel GET: %{http_code}\n" "$URL/health"
else
  echo "== cloudflared log tail:"; tail -20 cf.log
fi
kill $CP; kill $EP; wait $CP $EP 2>/dev/null
echo "== strays after:"; pgrep -fl "echo_scope.py|cloudflared tunnel" || echo none
