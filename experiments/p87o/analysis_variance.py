"""P87o-8: between-instance variance of the charged ratio and of the log walk ratio (post hoc, exploratory).
For each problem and size, a DerSimonian-Laird random-effects model on log(pool/random start) over the ten instances:
within-instance standard error from the 95% interval of the observed ratio, tau = between-instance SD of the log ratio.
Also the correlation of log(R_pred) with log(observed ratio) across the 40 instances.
Data: results/p87o/multi.json. Standard library only. Usage: python analysis_variance.py results/p87o/multi.json results/p87o/variance.json"""
import json, math, sys
d = json.load(open(sys.argv[1]))
def dl(y, se):
    w = [1 / s**2 for s in se]; mu_f = sum(a*b for a, b in zip(w, y)) / sum(w)
    q = sum(a*(b-mu_f)**2 for a, b in zip(w, y)); k = len(y)
    tau2 = max(0.0, (q-(k-1)) / (sum(w)-sum(a*a for a in w)/sum(w)))
    ws = [1/(s**2+tau2) for s in se]; mu = sum(a*b for a, b in zip(ws, y))/sum(ws); sem = math.sqrt(1/sum(ws))
    return dict(mu=mu, ratio=math.exp(mu), lo=math.exp(mu-1.96*sem), hi=math.exp(mu+1.96*sem), tau=math.sqrt(tau2), Q=q, k=k, I2=max(0.0, (q-(k-1))/q) if q > 0 else 0.0)
def tr(x): return [math.log(v) for v in x]
out = {}; allx = []; ally = []
for cell, c in d.items():
    res = {}
    for key in ("pool_over_R", "walk_over_R"):
        y = []; se = []
        for i in c["instances"]:
            pt, lo, hi = i[key]; y.append(math.log(pt)); se.append((math.log(hi)-math.log(lo))/(2*1.96))
        res[key] = dl(y, se)
    res["R_pred_range"] = [min(i["R_pred"] for i in c["instances"]), max(i["R_pred"] for i in c["instances"])]
    out[cell] = res
    for i in c["instances"]:
        allx.append(math.log(i["R_pred"])); ally.append(math.log(i["pool_over_R"][0]))
n = len(allx); mx = sum(allx)/n; my = sum(ally)/n
r = sum((a-mx)*(b-my) for a, b in zip(allx, ally)) / math.sqrt(sum((a-mx)**2 for a in allx)*sum((b-my)**2 for b in ally))
out["corr_logRpred_logobserved_40"] = r
# within-cell correlation (removes the between-size shift)
cc = {}
for cell, c in d.items():
    xs = [math.log(i["R_pred"]) for i in c["instances"]]; ys = [math.log(i["pool_over_R"][0]) for i in c["instances"]]
    a = sum(xs)/len(xs); b = sum(ys)/len(ys)
    cc[cell] = sum((u-a)*(v-b) for u, v in zip(xs, ys))/math.sqrt(sum((u-a)**2 for u in xs)*sum((v-b)**2 for v in ys))
out["within_cell_corr"] = cc
json.dump(out, open(sys.argv[2], "w"), indent=1)
print(json.dumps(out, indent=1))
