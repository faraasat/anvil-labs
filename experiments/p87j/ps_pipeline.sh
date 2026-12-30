#!/bin/sh
# right-sized pool arm: S = ceil(ln2 / p_pred) samples per pool (p_pred from the committed predictions). usage: ps_pipeline.sh
cd ~; mkdir -p ps; cd ps
for D in mc sg; do
  P=maxcut.py; [ $D = sg ] && P=sg.py; BASE=20270100; [ $D = sg ] && BASE=20270200
  mkdir -p $D; cp ~/$P ~/p87_runner.py $D/; cp ~/gen_$D.csv $D/gen.csv; cp ~/pred_$D.json $D/predictions.json
  cd $D; mkdir -p pool_out
  for n in 110 150 190 230; do
    S=$(~/v/bin/python -c "import json,math;print(math.ceil(math.log(2)/json.load(open('predictions.json'))['$n']['p_pred']))")
    e=$(grep "^gen,$n," gen.csv | head -1 | cut -d, -f3)
    for r in $(seq 0 99); do echo "$P $n $e $S $r $((BASE+5))"; done
  done | xargs -P 16 -L 1 sh -c '[ -s pool_out/PS_$1_$4.csv ] || ~/v/bin/python $0 mts --n $1 --eopt $2 --arm SADIV --nsamp $3 --run $4 --master $5 --cap 2000000000 --out pool_out/PS_$1_$4.csv >/dev/null'
  cd ..
done
date -u > ps.done
gcloud storage rsync -r . ${BUCKET:?set BUCKET to a gs:// bucket}/ps -q >/dev/null 2>&1
