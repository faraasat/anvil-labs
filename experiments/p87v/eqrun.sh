set -e
W=/kaggle/working
wget -q -O raw.tgz 'https://zenodo.org/records/25776469/files/p87v-raw-logs.tar.gz?download=1'
echo "c370c30fffd71665b6a3b56e53954997  raw.tgz" | md5sum -c
tar xzf raw.tgz p87v-raw-logs/shots; rm raw.tgz
for N in 33 34 35; do
  gunzip -c p87v-raw-logs/shots/shots_$N.npy.gz > shots_$N.npy
  NP=4 python -u qmts.py $N shots_$N.npy $W/qr_$N.csv 1000 20270401; wc -l $W/qr_$N.csv
  NP=4 python -u em_control.py $N shots_$N.npy $W/eu_$N.csv 1000; wc -l $W/eu_$N.csv
  python score_equiv.py $W $W/equiv_33_35.json
done
