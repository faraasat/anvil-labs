"""P87t: regenerate the per-run table of the N = 27 to 37 study from the original code and seeds, as CSV.
python regenerate_n27_37.py REPO OUTDIR SHARD NSHARDS. Calls scripts/p87/run_full.py unit() unchanged; sharding does not change any number."""
import sys, os, csv, gzip, json, time
from multiprocessing import Pool
REPO, OUT, SHARD, NSH = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
sys.path.insert(0, os.path.join(REPO, "scripts", "p87"))
import run_full as F

ARMS = ["R", "C-SA-4N", "C-SA-40N", "C-SA-400N", "C-TABU", "C-RAND", "C-DIV"]
units = [(N, rep, tuple(ARMS + (["R2", "SINGLE"] if N in F.CB_N else []))) for N in sorted(F.NS, reverse=True) for rep in range(30)]
mine = [u for i, u in enumerate(units) if i % NSH == SHARD]
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    t0, infos = time.time(), []
    with Pool(os.cpu_count()) as pool, gzip.open(os.path.join(OUT, f"p87_n27_37_runs_{SHARD}.csv.gz"), "wt", newline="") as g:
        w = csv.writer(g)
        w.writerow(["arm", "N", "replicate", "run", "tts_primary", "tts_secondary", "status"])
        for k, (res, info) in enumerate(pool.imap_unordered(F.unit, mine, chunksize=1)):
            for arm, tt in res.items():
                for r, x in enumerate(tt):
                    w.writerow([arm, info["N"], info["rep"], r, *map(int, x)])
            g.flush()
            infos.append(info)
            json.dump(infos, open(os.path.join(OUT, f"p87_n27_37_info_{SHARD}.json"), "w"))
            print(k + 1, "/", len(mine), "N", info["N"], "rep", info["rep"], round(time.time() - t0), "s", flush=True)
    print("done")
