#!/bin/sh
cd ~; mkdir -p out3
( while true; do gcloud storage rsync -r out3 ${BUCKET:?set BUCKET to a gs:// bucket}/p87j_longcap -q >/dev/null 2>&1; gcloud storage cp saw_scaling.csv ${BUCKET:?set BUCKET to a gs:// bucket}/p87j_longcap/ -q >/dev/null 2>&1; sleep 300; done ) &
cat longcap_cases.txt | xargs -P 16 -L 1 sh -c '[ -s out3/m_$0_$1_$2.csv ] || ~/v/bin/python p87_runner.py mts --N $0 --arm $1 --run $2 --master 20270003 --cap 6000000000 --out out3/m_$0_$1_$2.csv >/dev/null'
date -u > out3.done; gcloud storage rsync -r out3 ${BUCKET:?set BUCKET to a gs:// bucket}/p87j_longcap -q; gcloud storage cp out3.done ${BUCKET:?set BUCKET to a gs:// bucket}/p87j_longcap/ -q
