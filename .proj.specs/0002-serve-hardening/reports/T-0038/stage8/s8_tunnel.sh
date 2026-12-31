#!/bin/bash
# T-0038 stage 8, H2 through a real cloudflared quick tunnel in front of a ticket-build cantus serve.
set -u
V=$1; P=$2
export PATH="$V/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin"; export PYTHONPATH="$PWD"
wait_port(){ for i in $(seq 1 60); do lsof -nP -iTCP:$P -sTCP:LISTEN -a -p $1 >/dev/null 2>&1 && return 0; perl -e 'select(undef,undef,undef,0.2)'; done; return 1; }
redact(){ sed -E "s/$H/<quick-tunnel-host>/g; s/[0-9]{1,3}(\.[0-9]{1,3}){3}/<ip>/g; s/[0-9a-f]{1,4}(:[0-9a-f]{0,4}){3,7}/<ip6>/g"; }
echo "## build"; python -c "import cantus,sys,uvicorn; print(cantus.__file__, cantus.__version__, sys.version.split()[0], 'uvicorn', uvicorn.__version__)"; cloudflared --version
echo "## strays before"; pgrep -fl "cantus serve|cloudflared tunnel" || echo none
lsof -nP -iTCP:$P -sTCP:LISTEN >/dev/null && { echo "port $P busy"; exit 2; }
rm -f calls.txt

URL=""; CP=""; H="none"
for attempt in 1 2 3 4 5 6; do
  cloudflared tunnel --no-autoupdate --url http://127.0.0.1:$P > cf.log 2>&1 & CP=$!
  for i in $(seq 1 100); do
    URL=$(grep -oE 'https://[a-z0-9-]+\.trycloudflare\.com' cf.log | grep -v '//api\.' | head -1); [ -n "$URL" ] && break
    grep -q "failed to request quick Tunnel\|failed to parse quick Tunnel" cf.log && break
    perl -e 'select(undef,undef,undef,0.3)'
  done
  [ -n "$URL" ] && break
  echo "tunnel attempt $attempt failed: $(grep -m1 'failed' cf.log | cut -c1-160)"; kill $CP 2>/dev/null; wait $CP 2>/dev/null; sleep 3
done
[ -z "$URL" ] && { echo "NO TUNNEL: quick-tunnel service unavailable"; exit 4; }
H=${URL#https://}; echo "tunnel: https://<quick-tunnel-host>"
IP=""; for i in $(seq 1 60); do IP=$(curl -s -m 10 -H 'accept: application/dns-json' "https://cloudflare-dns.com/dns-query?name=$H&type=A" | grep -oE '"data":"[0-9.]+"' | head -1 | grep -oE '[0-9.]+'); [ -n "$IP" ] && break; sleep 2; done
echo "resolved over DoH: ${IP:+yes}"; R="--resolve $H:443:$IP"
req(){ # label, outfile, curl args...
  local label=$1 out=$2 code; shift 2
  for i in $(seq 1 40); do code=$(curl -s $R -m 15 -o $out -w "%{http_code}" "$@"); [ "$code" != 000 ] && [ "$code" != 530 ] && [ "$code" != 502 ] && break; sleep 2; done
  echo "$label: $code $(head -c 200 $out | redact)"
}
POST=(-X POST -H 'Content-Type: application/json' -d '{"a":1,"b":2}')

echo; echo "## A. auth none with the opt-out, no allowed_hosts"
cantus serve --registry-import s8_registry:registry --port $P --allow-unauthenticated-remote > A.out 2> A.err & SP=$!
wait_port $SP && echo "server pid $SP bound $P" || { echo "NOT BOUND"; cat A.err; kill $CP; exit 3; }
curl -s -o /dev/null -w "control, direct loopback POST /tools/add: %{http_code}\n" "${POST[@]}" http://127.0.0.1:$P/tools/add
req "through tunnel POST /tools/add" A.body "${POST[@]}" "$URL/tools/add"
echo "calls.txt: $(cat calls.txt 2>/dev/null | tr '\n' ';')"
kill $SP; wait $SP 2>/dev/null
echo "server log, refusals:"; grep -E "refused" A.err | redact

echo; echo "## A2. the same server with the tunnel host in CANTUS_SERVE_ALLOWED_HOSTS"
CANTUS_SERVE_ALLOWED_HOSTS="[\"$H\"]" cantus serve --registry-import s8_registry:registry --port $P --allow-unauthenticated-remote > A2.out 2> A2.err & SP=$!
wait_port $SP && echo "server pid $SP bound $P" || echo "NOT BOUND"
req "through tunnel POST /tools/add" A2.body "${POST[@]}" "$URL/tools/add"
kill $SP; wait $SP 2>/dev/null
echo "server log, refusals: $(grep -c refused A2.err)"

echo; echo "## B. --auth-mode bearer (throwaway token), no allowed_hosts"
export CANTUS_SERVE_BEARER_TOKEN=$(openssl rand -hex 16)
cantus serve --registry-import s8_registry:registry --port $P --auth-mode bearer > B.out 2> B.err & SP=$!
wait_port $SP && echo "server pid $SP bound $P" || echo "NOT BOUND"
req "through tunnel POST /tools/add without a token" B.none.body "${POST[@]}" "$URL/tools/add"
req "through tunnel POST /tools/add with the token (Authorization: <redacted>)" B.tok.body "${POST[@]}" -H "Authorization: Bearer $CANTUS_SERVE_BEARER_TOKEN" "$URL/tools/add"
req "through tunnel GET /openapi.json without a token" B.docs.body "$URL/openapi.json"
req "through tunnel GET /openapi.json with the token" B.docs2.body -H "Authorization: Bearer $CANTUS_SERVE_BEARER_TOKEN" "$URL/openapi.json"
kill $SP $CP; wait $SP $CP 2>/dev/null
echo "server log, refusals:"; grep -E "refused" B.err | redact
echo; echo "## strays after"; pgrep -fl "cantus serve|cloudflared tunnel" || echo none
lsof -nP -iTCP:$P -sTCP:LISTEN >/dev/null && echo "port $P still listening" || echo "port $P free"
