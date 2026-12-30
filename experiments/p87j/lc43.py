"""N=43 blind runs continued to cap 3e10, same seeds. python lc43.py ARM OUT.csv"""
import sys, os, csv, types, multiprocessing as mp
import p87_runner as pr
ARM, OUT = sys.argv[1:3]; CAP = 30_000_000_000
def one(r): return pr.case_mts(types.SimpleNamespace(N=43, arm=ARM, run=r, master=20270003, cap=CAP))
if __name__ == "__main__":
    f = open(OUT, "w", newline=""); w = None
    with mp.Pool(os.cpu_count()) as p:
        for row in p.imap_unordered(one, range(100)):
            if w is None: w = csv.DictWriter(f, fieldnames=list(row)); w.writeheader()
            w.writerow(row); f.flush(); print(row["run"], row["status"], row["tts1"], row["core_s"], flush=True)
