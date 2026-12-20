"""theta* = argmax over the grid of the geometric mean over N=22,24,26 of r = p_q/p_U (registered rule). python choose_theta.py OUTDIR"""
import sys, json, glob, math, collections
d = collections.defaultdict(list)
for f in glob.glob(sys.argv[1] + "/dev_*.json"):
    r = json.load(open(f)); d[r["theta"]].append(r["r"])
best = max(d, key=lambda t: sum(math.log(x) for x in d[t]) / len(d[t]) if len(d[t]) == 3 else -1e9)
print(best)
sys.stderr.write(json.dumps({str(t): math.exp(sum(math.log(x) for x in v) / len(v)) for t, v in d.items()}) + "\n")
