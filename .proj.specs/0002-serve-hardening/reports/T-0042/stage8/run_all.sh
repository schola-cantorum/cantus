#!/bin/bash
# run_all.sh <stage8 dir> <S8 outdir> <repo> <commit>: S8-2, S8-3, S8-4 on built wheels, each from outside every checkout
D=$1; S8=$2; R=$3; C=$4; unset PYTHONPATH
rm -rf $S8/copy $S8/w-*; mkdir -p $S8/copy; git -C $R archive $C tests/docs docs/site tests/__init__.py 2>/dev/null | tar -x -C $S8/copy
git -C $R show $C:docs/migrations/MIGRATION_v0.7.0_to_v0.7.1.md > $S8/guide.md; cp -r $D $S8/scripts-$$; X=$S8/scripts-$$
cd $S8
$S8/ticket/venv/bin/python -B $X/s8_page.py $S8/copy > s8-2.txt 2>&1; echo "s8-2 exit $?"
$S8/ticket/venv/bin/python -B $X/s8_guide.py $S8/ticket/venv $S8/guide.md $S8/w-guide > s8-3-curl.txt 2>&1; echo "s8-3 curl exit $?"
$S8/ticket/venv/bin/python -B $X/run_s11.py $S8/ticket/venv $S8/w-ticket > s8-4-ticket.txt 2>&1; echo "s8-4 ticket exit $?"
$S8/base/venv/bin/python -B $X/run_s11.py $S8/base/venv $S8/w-base > s8-4-base.txt 2>&1; echo "s8-4 base exit $?"
rm -rf $X
