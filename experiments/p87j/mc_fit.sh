#!/bin/sh
cd ~; mkdir -p fit_out
for n in 60 80 100 120 140 160 180 200 110 150 190 230; do grep -q "^gen,$n," gen.csv || ~/v/bin/python maxcut.py gen --n $n --out gen.csv >/dev/null; done
( for n in 60 80 100 120 140 160 180 200; do
    for r in $(seq 0 29); do echo "20270101 bar $n $r"; done
    for r in $(seq 0 99); do echo "20270102 R $n $r"; echo "20270103 saw $n $r"; done
  done ) > fit_cases.txt
cat fit_cases.txt | xargs -P 8 -L 1 sh -c 'sh ~/mc_run_case.sh fit_out $0 $1 $2 $3'
echo fit_done > fit_done.flag
