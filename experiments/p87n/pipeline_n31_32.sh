#!/bin/sh
cd ~/p87n; mkdir -p out2
( while true; do gcloud storage rsync -r out2 ${BUCKET:?set BUCKET to a gs:// bucket}/p87n2 -q >/dev/null 2>&1; sleep 300; done ) &
PY=~/v/bin/python
for N in 31 32; do
  [ -s out2/test_$N.json ] || $PY qsim.py run $N -0.002 out2/test_$N.json out2/shots_$N.npy 100000
done
for N in 31 32; do
  [ -s out2/partB_$N.csv ] && [ $(wc -l < out2/partB_$N.csv) -ge 201 ] || NP=16 $PY qmts.py $N out2/shots_$N.npy out2/partB_$N.csv 100 20270400
done
date -u > out2/done.flag; gcloud storage rsync -r out2 ${BUCKET:?set BUCKET to a gs:// bucket}/p87n2 -q
