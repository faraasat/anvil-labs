#!/bin/sh
# P87n pipeline (resumable): dev grid, theta* choice, test N=27..32, Part B at N=27..30. Run from ~/p87n with ~/v venv.
cd ~/p87n; mkdir -p out
( while true; do gcloud storage rsync -r out ${BUCKET:?set BUCKET to a gs:// bucket}/p87n -q >/dev/null 2>&1; sleep 300; done ) &
PY=~/v/bin/python
for N in 22 24 26; do for TH in -0.0005 -0.001 -0.002 -0.005; do
  f=out/dev_${N}_${TH}.json; [ -s $f ] || $PY qsim.py run $N $TH $f
done; done
[ -s out/theta_star.txt ] || $PY choose_theta.py out > out/theta_star.txt
TS=$(cat out/theta_star.txt)
for N in 27 28 29 30; do
  f=out/test_${N}.json
  if [ ! -s $f ]; then
    if [ $N -le 30 ]; then $PY qsim.py run $N $TS $f out/shots_$N.npy 100000; else $PY qsim.py run $N $TS $f; fi
  fi
done
for N in 27 28 29 30; do [ -s out/partB_$N.csv ] && [ $(wc -l < out/partB_$N.csv) -ge 201 ] || NP=16 $PY qmts.py $N out/shots_$N.npy out/partB_$N.csv 100 20270400 ; done
for N in 31 32; do [ -s out/test_$N.json ] || $PY qsim.py run $N $TS out/test_$N.json; done
date -u > out/done.flag; gcloud storage rsync -r out ${BUCKET:?set BUCKET to a gs:// bucket}/p87n -q
