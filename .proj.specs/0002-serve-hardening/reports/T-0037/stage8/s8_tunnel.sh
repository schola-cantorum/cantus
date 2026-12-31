#!/bin/bash
# T-0037 stage 8, AC-17 (TR-75): a real cloudflared quick tunnel in front of a ticket-build cantus serve.
set -u
V=$1; P=$2
export PATH="$V/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin"; export PYTHONPATH="$PWD"
wait_port(){ for i in $(seq 1 60); do lsof -nP -iTCP:$P -sTCP:LISTEN -a -p $1 >/dev/null 2>&1 && return 0; perl -e 'select(undef,undef,undef,0.2)'; done; return 1; }
echo "## build"; python -c "import cantus,sys; print(cantus.__file__, cantus.__version__, sys.version.split()[0])"; cloudflared --version
echo "## strays before"; pgrep -fl "cantus serve|cloudflared tunnel" || echo none
lsof -nP -iTCP:$P -sTCP:LISTEN >/dev/null && { echo "port $P busy"; exit 2; }

echo; echo "## A. cantus serve with LINE mounted, auth none"
cantus serve --registry-import s8_registry:registry --channels s8_registry:line --port $P > A.out 2> A.err & SP=$!
wait_port $SP && echo "server pid $SP bound $P" || { echo "NOT BOUND"; cat A.err; exit 3; }
curl -s -o /dev/null -w "control, direct loopback POST /tools/add: %{http_code}\n" -X POST -H 'Content-Type: application/json' -d '{"a":1,"b":2}' http://127.0.0.1:$P/tools/add

URL=""; CP=""
for attempt in 1 2 3 4 5 6; do
  cloudflared tunnel --no-autoupdate --url http://127.0.0.1:$P > cf.log 2>&1 & CP=$!
  for i in $(seq 1 100); do
    URL=$(grep -oE 'https://[a-z0-9-]+\.trycloudflare\.com' cf.log | grep -v '//api\.' | head -1); [ -n "$URL" ] && break
    grep -q "failed to request quick Tunnel\|failed to parse quick Tunnel" cf.log && break
    perl -e 'select(undef,undef,undef,0.3)'
  done
  [ -n "$URL" ] && break
  echo "tunnel attempt $attempt failed: $(grep -m1 'failed' cf.log)"; kill $CP 2>/dev/null; wait $CP 2>/dev/null; sleep 3
done
[ -z "$URL" ] && { echo "NO TUNNEL: quick-tunnel service unavailable"; kill $SP; wait $SP 2>/dev/null; exit 4; }
H=${URL#https://}; echo "tunnel: https://<quick-tunnel-host>"; echo "$URL" > tunnel.url
IP=""; for i in $(seq 1 60); do IP=$(curl -s -m 10 -H 'accept: application/dns-json' "https://cloudflare-dns.com/dns-query?name=$H&type=A" | grep -oE '"data":"[0-9.]+"' | head -1 | grep -oE '[0-9.]+'); [ -n "$IP" ] && break; sleep 2; done
echo "resolved over DoH: ${IP:+yes}"; R="--resolve $H:443:$IP"
for i in $(seq 1 40); do code=$(curl -s $R -m 15 -o A.tools.body -w "%{http_code}" -X POST -H 'Content-Type: application/json' -d '{"a":1,"b":2}' "$URL/tools/add"); [ "$code" != 000 ] && [ "$code" != 530 ] && [ "$code" != 502 ] && break; sleep 2; done
echo "through tunnel POST /tools/add: $code $(cat A.tools.body)"
code=$(curl -s $R -m 15 -o A.line.body -w "%{http_code}" -X POST -H 'Content-Type: application/json' -H 'x-line-signature: bad' -d '{"events":[]}' "$URL/channels/line")
echo "through tunnel POST /channels/line (bad signature): $code $(cat A.line.body)"
kill $SP; wait $SP 2>/dev/null
echo "server log, refusals and requests:"; grep -E "refused|POST" A.err | sed -E 's/[0-9]{1,3}(\.[0-9]{1,3}){3}/<ip>/g'

echo; echo "## B. cantus serve --auth-mode bearer (throwaway token), TUI through the tunnel"
export CANTUS_SERVE_BEARER_TOKEN=$(openssl rand -hex 16)
cantus serve --registry-import s8_registry:registry --channels s8_registry:line --port $P --auth-mode bearer > B.out 2> B.err & SP=$!
wait_port $SP && echo "server pid $SP bound $P" || echo "NOT BOUND"
for i in $(seq 1 20); do code=$(curl -s $R -m 15 -o B.none.body -w "%{http_code}" "$URL/health"); [ "$code" = 401 ] && break; sleep 2; done
echo "through tunnel GET /health without token: $code $(cat B.none.body)"
code=$(curl -s $R -m 15 -o B.tok.body -w "%{http_code}" -H "Authorization: Bearer $CANTUS_SERVE_BEARER_TOKEN" "$URL/health"); echo "through tunnel GET /health with token (Authorization: <redacted>): $code $(cat B.tok.body)"
ok=no; for i in $(seq 1 90); do python -c "import socket,sys; socket.getaddrinfo('$H',443)" 2>/dev/null && { ok=yes; break; }; sleep 2; done
echo "system resolver knows the tunnel host: $ok"
if [ "$ok" = yes ]; then echo "command: cantus tui --url https://<quick-tunnel-host> --auth-mode bearer --poll-interval 2.0 (pseudo-terminal, 12 s, then q)"; python s8_tui_pty.py "$URL" 12; else echo "TUI through the tunnel: NOT RUN (the tunnel host does not resolve through the system resolver)"; fi
kill $SP $CP; wait $SP $CP 2>/dev/null
echo "server log (requests through the tunnel):"; grep -E "GET|refused" B.err | sed -E 's/[0-9]{1,3}(\.[0-9]{1,3}){3}/<ip>/g' | sort | uniq -c | head -12
echo; echo "## strays after"; pgrep -fl "cantus serve|cloudflared tunnel|cantus tui" || echo none
lsof -nP -iTCP:$P -sTCP:LISTEN >/dev/null && echo "port $P still listening" || echo "port $P free"
