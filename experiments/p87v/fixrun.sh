set -e
W=/kaggle/working; python -u qsym.py check
for N in $@; do
  python -u qsym.py run $N $W 1000000; python check_p.py $N $W
  NP=4 python -u qmts.py $N $W/shots_$N.npy $W/qr_$N.csv 1000 20270401; wc -l $W/qr_$N.csv
  NP=4 python -u em_control.py $N $W/shots_$N.npy $W/eu_$N.csv 1000; wc -l $W/eu_$N.csv
  gzip -f $W/shots_$N.npy
done
