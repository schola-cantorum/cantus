#!/bin/bash
# usage: run.sh <python of a build>; prints every line of the table in test-plan.md, one after the other
here=$(cd "$(dirname "$0")" && pwd)
"$1" -c 'import platform, textual; print("#", platform.platform(), "Python", platform.python_version(), "textual", textual.__version__)'
while read -r line; do "$1" "$here/measure.py" $line; done <<'LIST'
cell 200000 x
cell 200000 cjk
cell 900000 del
rows 900000 del
auth 1000000 del
trace 1000 x mixed
trace 50000 han mixed
trace 100000 han mixed
trace 100000 han mixed 80x24
trace 200000 han mixed
trace 100000 x
trace 100000 emoji
trace 100000 han
trace 100000 han full
trace 200000 han
trace 1000 x full
trace 1000000 del
LIST
