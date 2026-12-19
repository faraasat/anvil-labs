#!/bin/sh
# usage: run_case.sh PROG outdir master kind n arg ; eopt from gen.csv in cwd; skips finished cases
P=$1; od=$2; ms=$3; kind=$4; n=$5; a=$6
e=$(grep "^gen,$n," gen.csv | head -1 | cut -d, -f3)
f="$od/${kind}_${n}_${a}.csv"
[ -s "$f" ] && exit 0
case $kind in
  bar) ~/v/bin/python $P bar --n $n --eopt $e --rep $a --master $ms --out "$f" >/dev/null ;;
  saw) ~/v/bin/python $P saw --n $n --eopt $e --run $a --master $ms --cap 2000000000 --out "$f" >/dev/null ;;
  *)   ~/v/bin/python $P mts --n $n --eopt $e --arm $kind --run $a --master $ms --cap 2000000000 --out "$f" >/dev/null ;;
esac
