#!/usr/bin/env bash
# T-0066: real `cantus serve` processes whose Discord client is pointed at a loopback fake gateway.
# Run from the repository root. The four modes run at the same time, each on its own port.
set -u
here="$(cd "$(dirname "$0")" && pwd)"; root="$PWD"; work="$(mktemp -d)"
one() {
  local mode=$1 port=$2 pid lines
  if lsof -nP -iTCP:"$port" -sTCP:LISTEN >/dev/null; then echo "=== $mode: port $port is busy"; return 1; fi
  (cd "$work" && MODE=$mode PYTHONPATH="$here" CANTUS_SERVE_AUTH_MODE=none exec "$root/.venv/bin/cantus" serve \
    --host 127.0.0.1 --port "$port" --registry-import real_serve_bot:registry \
    --channels real_serve_bot:channel >"$work/$mode.log" 2>&1) & pid=$!
  for _ in $(seq 60); do curl -sf "http://127.0.0.1:$port/health" >/dev/null && break; sleep 0.2; done
  sleep 3.5
  echo "=== $mode"
  curl -s "http://127.0.0.1:$port/health"; echo
  curl -s "http://127.0.0.1:$port/introspection/queues"; echo
  echo "connect() before Ctrl-C: $(cat "$work/task-$mode.txt" 2>/dev/null || echo running)"
  lines=$(wc -l <"$work/$mode.log")
  echo "log lines about the gateway or an error, before Ctrl-C:"; head -n "$lines" "$work/$mode.log" | grep -iE 'gateway|error|exception'
  kill -INT "$pid"; wait "$pid"; echo "exit $?; such lines added at shutdown:"
  tail -n +"$((lines + 1))" "$work/$mode.log" | grep -iE 'gateway|error|exception'
}
port=19701
for mode in healthy 4004 4014 overflow; do one "$mode" "$port" >"$work/$mode.out" 2>&1 & port=$((port + 1)); done
wait
cat "$work"/{healthy,4004,4014,overflow}.out
