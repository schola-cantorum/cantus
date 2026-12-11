#!/bin/bash
# T-0040 stage 8, process rows: curl against a real `cantus serve` (AC-09: TR-52, TR-53, D21, D23).
# Run from a new directory outside the checkout that holds probe_tools.py. $1 = venv, $2 = port.
set -u
V=$1; P=$2; TOKEN=s8-token-$$
export PATH="$V/bin:/usr/bin:/bin:/usr/sbin:/sbin"; export PYTHONPATH="$PWD"
wait_port(){ for i in $(seq 1 60); do lsof -nP -iTCP:$P -sTCP:LISTEN -a -p $1 >/dev/null 2>&1 && return 0; perl -e 'select(undef,undef,undef,0.2)'; done; return 1; }
FOUR="/openapi.json /docs /redoc /docs/oauth2-redirect"
get(){ # label, then curl options
  for path in $FOUR; do
    printf '%s GET  %s: %s ' "$1" "$path" "$(curl -s -o body.tmp -w '%{http_code} %{content_type}' "${@:2}" http://127.0.0.1:$P$path)"; head -c 60 body.tmp | tr '\n' ' '; echo
    printf '%s HEAD %s: %s\n' "$1" "$path" "$(curl -s -I -o /dev/null -w '%{http_code}' "${@:2}" http://127.0.0.1:$P$path)"
  done; }
echo "## build"; python -c "import cantus,sys,platform,uvicorn,fastapi; print(cantus.__file__); print('cantus', cantus.__version__, 'python', sys.version.split()[0], 'uvicorn', uvicorn.__version__, 'fastapi', fastapi.__version__, platform.platform())"
echo "## strays before"; pgrep -fl "cantus serve" || echo none
lsof -nP -iTCP:$P -sTCP:LISTEN >/dev/null && { echo "port $P busy"; exit 2; }

echo; echo "## 1. cantus serve --auth-mode bearer (port $P; the token is random per run and not printed)"
CANTUS_SERVE_BEARER_TOKEN=$TOKEN cantus serve --registry-import probe_tools:registry --auth-mode bearer --port $P > 1.out 2> 1.err & PID=$!
wait_port $PID && echo "pid $PID bound $P" || { echo "NOT BOUND"; cat 1.err; exit 3; }
get "no token   "
get "wrong token" -H "Authorization: Bearer wrong"
get "token      " -H "Authorization: Bearer $TOKEN"
echo "paths in /openapi.json with the token: $(curl -s -H "Authorization: Bearer $TOKEN" http://127.0.0.1:$P/openapi.json | python -c 'import json,sys; print(sorted(p for p in json.load(sys.stdin)["paths"] if p.startswith("/tools")))')"
echo "documentation routes in gated_routes: $(curl -s -H "Authorization: Bearer $TOKEN" http://127.0.0.1:$P/introspection/permissions | python -c 'import json,sys; print([p for p in json.load(sys.stdin)["gated_routes"] if "doc" in p or "openapi" in p])')"
printf 'POST /docs with the token: %s\n' "$(curl -s -o /dev/null -w '%{http_code}' -X POST -H "Authorization: Bearer $TOKEN" http://127.0.0.1:$P/docs)"
kill $PID; wait $PID 2>/dev/null
echo "server stderr:"; sed "s/$TOKEN/<token>/g" 1.err; echo "server stdout:"; cat 1.out

echo; echo "## 2. a documentation URL under /channels/ (D23)"
for mode in none bearer; do
  CANTUS_SERVE_BEARER_TOKEN=$TOKEN CANTUS_SERVE_DOCS_URL=/channels/docs cantus serve --registry-import probe_tools:registry --auth-mode $mode --port $P > 2.out 2> 2.err; echo "auth $mode: exit $?"; cat 2.err
  lsof -nP -iTCP:$P -sTCP:LISTEN >/dev/null && echo "port $P listening (unexpected)" || echo "port $P not bound"
done

for v in "/{p}/docs"; do CANTUS_SERVE_DOCS_URL=$v cantus serve --registry-import probe_tools:registry --port $P > 2.out 2> 2.err; echo "docs_url $v, auth none: exit $?"; cat 2.err; done
echo; echo "## 3. cantus serve with auth off (port $P)"
cantus serve --registry-import probe_tools:registry --port $P > 3.out 2> 3.err & PID=$!
wait_port $PID && echo "pid $PID bound $P" || { echo "NOT BOUND"; cat 3.err; exit 3; }
get "auth off   "
kill $PID; wait $PID 2>/dev/null
echo "server stderr:"; cat 3.err

echo; echo "## strays after"; pgrep -fl "cantus serve" || echo none
lsof -nP -iTCP:$P -sTCP:LISTEN >/dev/null && echo "port $P still listening" || echo "port $P free"
