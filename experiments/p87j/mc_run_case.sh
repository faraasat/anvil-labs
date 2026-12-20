#!/bin/sh
# usage: mc_run_case.sh outdir master kind n arg   (kind: bar|R|SADIV|saw; arg = rep or run). eopt from gen.csv in cwd.
od=$1; ms=$2; kind=$3; n=$4; a=$5
e=$(grep "^gen,$n," gen.csv | head -1 | cut -d, -f3)
f="$od/${kind}_${n}_${a}.csv"
[ -s "$f" ] && exit 0
case $kind in
  bar) ~/v/bin/python maxcut.py bar --n $n --eopt $e --rep $a --master $ms --out "$f" >/dev/null ;;
  saw) ~/v/bin/python maxcut.py saw --n $n --eopt $e --run $a --master $ms --cap 2000000000 --out "$f" >/dev/null ;;
  *)   ~/v/bin/python maxcut.py mts --n $n --eopt $e --arm $kind --run $a --master $ms --cap 2000000000 --out "$f" >/dev/null ;;
esac
