"""P87v: registered prediction of p and of the highest price per shot at N=33 to 37, from N=27 to 32 only. python predict_price.py P87T_B.csv KNOWN_P.json OUT.json
Price in evaluations: p / mu, mu = successes / total cost of the restarted random start (P87t runs, 100 per length, cutoff 1e7), the rate form of p87v-price-bound.md with no head start."""
import csv, json, math, sys
K = {int(k): v["p_q"] for k, v in json.load(open(sys.argv[2])).items()}; cost, hit = {}, {}
for r in csv.DictReader(open(sys.argv[1])):
    if r["kind"] == "restart" and r["par"] == "10000000" and int(r["N"]) <= 37:
        n = int(r["N"]); cost[n] = cost.get(n, 0) + float(r["a"]); hit[n] = hit.get(n, 0) + (r["status"] == "1")
x = sorted(K); y = [math.log(K[n]) for n in x]; m = len(x); xb = sum(x) / m; yb = sum(y) / m; sxx = sum((a - xb) ** 2 for a in x)
b = sum((a - xb) * (c - yb) for a, c in zip(x, y)) / sxx; s = math.sqrt(sum((c - yb - b * (a - xb)) ** 2 for a, c in zip(x, y)) / (m - 2)); T = 2.776445  # t, 4 degrees of freedom, 95%
out = dict(base_p=math.exp(b), resid_sd=s, rows=[])
for n in range(27, 38):
    c = cost[n] / hit[n]; f = yb + b * (n - xb); h = T * s * math.sqrt(1 + 1 / m + (n - xb) ** 2 / sxx); rel = 1.96 / math.sqrt(hit[n])
    row = dict(N=n, runs=hit[n], mean_restarted_cost=c, p_known=K.get(n), price_known=K[n] * c if n in K else None)
    if n > 32:  # interval of p, widened by the sampling error of the measured mean cost
        w = math.sqrt(h * h + rel * rel); row.update(p_pred=math.exp(f), p_lo=math.exp(f - h), p_hi=math.exp(f + h), price_pred=math.exp(f) * c, price_lo=math.exp(f - w) * c, price_hi=math.exp(f + w) * c)
    out["rows"].append(row); print({k: (float("%.3g" % v) if isinstance(v, float) else v) for k, v in row.items() if v is not None})
print("p falls by a factor", 1 / math.exp(b), "per site; residual sd", s); json.dump(out, open(sys.argv[3], "w"), indent=1)
