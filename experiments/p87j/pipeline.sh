#!/bin/sh
# usage: pipeline.sh DIR PROG BASE   (resumable; syncs to ${BUCKET:?set BUCKET to a gs:// bucket}/DIR every 5 min)
D=$1; P=$2; BASE=$3; mkdir -p ~/$D; cd ~/$D || exit 1
cp ~/p87_runner.py ~/$P ~/run_case.sh ~/predict_mc.py . 2>/dev/null
B=${BUCKET:?set BUCKET to a gs:// bucket}/$D
( while true; do gcloud storage rsync -r . $B -q >/dev/null 2>&1; sleep 300; done ) & SY=$!
NS="60 80 100 120 140 160 180 200 110 150 190 230"
for n in $NS; do grep -q "^gen,$n," gen.csv 2>/dev/null || timeout 1800 ~/v/bin/python $P gen --n $n --out gen.csv >/dev/null; done
mkdir -p fit_out blind_out
( for n in 60 80 100 120 140 160 180 200; do
    for r in $(seq 0 29); do echo "$((BASE+1)) bar $n $r"; done
    for r in $(seq 0 99); do echo "$((BASE+2)) R $n $r"; echo "$((BASE+3)) saw $n $r"; done
  done ) | xargs -P 8 -L 1 sh -c 'sh run_case.sh '$P' fit_out $0 $1 $2 $3'
[ -s predictions.json ] || { ~/v/bin/python predict_mc.py fit_out predictions.json > predict.log 2>&1; date -u +%FT%TZ > predictions.time; sha256sum predictions.json > predictions.sha; }
gcloud storage rsync -r . $B -q >/dev/null 2>&1
( for n in 110 150 190 230; do
    for r in $(seq 0 29); do echo "$((BASE+4)) bar $n $r"; done
    for r in $(seq 0 99); do echo "$((BASE+4)) R $n $r"; echo "$((BASE+4)) SADIV $n $r"; echo "$((BASE+4)) saw $n $r"; done
  done ) | xargs -P 8 -L 1 sh -c 'sh run_case.sh '$P' blind_out $0 $1 $2 $3'
date -u +%FT%TZ > done.flag; gcloud storage rsync -r . $B -q >/dev/null 2>&1; kill $SY
