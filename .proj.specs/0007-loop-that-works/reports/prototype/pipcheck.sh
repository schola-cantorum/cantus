# Throwaway: row K2. pipcheck.sh <checkout of 0.7.3> <prototype>; no network: --no-index, --no-deps
set -e; T=$(mktemp -d); cp -R "$1" $T/a; cp -R "$2" $T/b; mkdir $T/w $T/dev
sed -i.bak 's/^version = .*/version = "0.8.0"/; s/^requires-python = .*/requires-python = ">=3.12"/' $T/b/pyproject.toml
uv build -q --offline --wheel -o $T/w $T/a; uv build -q --offline --wheel -o $T/w $T/b
sed -i.bak 's/^version = .*/version = "0.8.0.dev0"/' $T/b/pyproject.toml; cp $T/w/*0.7.3* $T/dev; uv build -q --offline --wheel -o $T/dev $T/b
sed -i.bak 's/^version = .*/version = "0.8.0"/; s/^requires-python = .*/requires-python = ">=3.10"/' $T/b/pyproject.toml; mkdir $T/no; cp $T/w/*0.7.3* $T/no; uv build -q --offline --wheel -o $T/no $T/b
for v in 3.11 3.12; do uv venv -q --offline --python $v $T/v$v; P=$(uv python find --offline $v); $P -m venv $T/p$v
 for i in w dev no; do $T/p$v/bin/python -m pip install -q --disable-pip-version-check --no-index --no-deps --force-reinstall --find-links $T/$i cantus-agent; echo "$v, index '$i' (w: 0.8.0 needs 3.12; dev: 0.8.0.dev0; no: 0.8.0 without the bound): $($T/p$v/bin/python -m pip list --disable-pip-version-check 2>/dev/null | grep cantus)"; done; done; rm -rf "$T"
