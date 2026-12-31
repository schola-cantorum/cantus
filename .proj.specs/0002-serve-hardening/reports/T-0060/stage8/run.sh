#!/bin/bash
# run.sh <python> <outdir> <ticket venv> <main venv> <0.7.0 venv>: twelve servers, each on its own free port
H=$(cd "$(dirname "$0")" && pwd); PY=$1; O=$2; mkdir -p "$O"
pgrep -fl "cantus serve" || echo "no stray cantus serve before the run"
for b in ticket:$3 main:$4 v0.7.0:$5; do for a in none bearer; do for m in 1 0; do
  "$PY" -I "$H/drive.py" "${b%%:*}" "${b#*:}" $a $m "$O/${b%%:*}-$a-$m" > "$O/${b%%:*}-$a-$m.txt" 2>&1 &
done; done; done; wait
for b in ticket main v0.7.0; do cat "$O/$b"-*-?.txt > "$O/$b.txt"; done
pgrep -fl "cantus serve" || echo "no cantus serve left"
