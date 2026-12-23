#!/bin/bash
# s8_site.sh <repo> <commit> <workdir> <this dir>: build the documentation site of a commit outside the checkout, serve
# it on a free port, read it with a real Chromium (agent-browser), stop the server by pid.
set -e; R=$1; C=$2; W=$3; X=$4; rm -rf "$W"; mkdir -p "$W/site" "$W/out"
git -C "$R" archive "$C" | tar -x -C "$W/site"; ln -s "$(cd "$R/node_modules" && pwd -P)" "$W/site/node_modules"; cd "$W/site"
npm run docs:build 2>&1 | grep -E "complete|dead" || true
P=$(python3 -c "import socket;s=socket.socket();s.bind(('127.0.0.1',0));print(s.getsockname()[1])")
lsof -nP -iTCP:$P -sTCP:LISTEN && exit 2 || echo "port $P free"
node_modules/.bin/vitepress preview docs/site --port $P --host 127.0.0.1 > "$W/preview.log" 2>&1 & PID=$!
for i in $(seq 60); do lsof -nP -iTCP:$P -sTCP:LISTEN -t >/dev/null && break; perl -e 'select(undef,undef,undef,0.25)'; done
echo "commit $(git -C "$R" rev-parse "$C"); server pid $PID, listener $(lsof -nP -iTCP:$P -sTCP:LISTEN -t)"
B="agent-browser --session s8"
for page in protocols/serve zh-tw/protocols/serve; do
  $B open "http://127.0.0.1:$P/$page" >/dev/null; sleep 2; echo "== $page"; $B eval "$(cat "$X/s8_page.js")"
  $B screenshot "$W/out/s8-1-$(echo $page | tr / -).png" >/dev/null
done
for page in changelog tui zh-tw/tui; do $B open "http://127.0.0.1:$P/$page" >/dev/null; sleep 2; echo "== $page"
  $B eval "(()=>{const h=[...document.querySelectorAll('.vp-doc a')].map(a=>a.href);return {guideLinks:h.filter(x=>x.includes('MIGRATION_v0.7.0_to_v0.7.1')),changelogLinks:h.filter(x=>/changelog/.test(x)).map(x=>new URL(x).pathname)}})()"; done
$B close >/dev/null; kill $PID; sleep 1; lsof -nP -iTCP:$P -sTCP:LISTEN || echo "port $P closed; pid $PID stopped"
