"""Compact SVG versions of the two paper figures from results/p87/full/summary.json and results/p87b/summary.json."""
import json, math, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "papers/P87-labs-seed-control/figures"
A = json.load(open(ROOT / "results/p87/full/summary.json")); B = json.load(open(ROOT / "results/p87b/summary.json"))
def f(x): return f"{x:.1f}"
def axes(x0, y0, w, h, xl, yl, xt, yt):
    s = f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="none" stroke="#000"/>'
    for v, px in xt: s += f'<line x1="{f(px)}" y1="{y0+h}" x2="{f(px)}" y2="{y0+h+4}" stroke="#000"/><text x="{f(px)}" y="{y0+h+15}" font-size="10" text-anchor="middle">{v}</text>'
    for v, py in yt: s += f'<line x1="{x0-4}" y1="{f(py)}" x2="{x0}" y2="{f(py)}" stroke="#000"/><text x="{x0-7}" y="{f(py+3)}" font-size="10" text-anchor="end">{v}</text>'
    s += f'<text x="{x0+w/2}" y="{y0+h+32}" font-size="11" text-anchor="middle">{xl}</text><text transform="translate({x0-42},{y0+h/2}) rotate(-90)" font-size="11" text-anchor="middle">{yl}</text>'
    return s
def fig1():
    Q = A["G_REP_a"]["Q50_by_N"]; Ns = list(range(27, 38)); W, H = 800, 330
    s = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="sans-serif">'
    x0, y0, w, h = 70, 20, 300, 240
    px = lambda n: x0 + (n - 26) / 12 * w
    lo, hi = math.log10(1e5), math.log10(3e8); py = lambda v: y0 + h - (math.log10(v) - lo) / (hi - lo) * h
    s += axes(x0, y0, w, h, "N", "evaluations to optimum (log scale)", [(n, px(n)) for n in range(28, 38, 2)], [(f"1e{e}", py(10.0**e)) for e in (5, 6, 7, 8)])
    import numpy as np
    b, a = np.polyfit(Ns, [math.log(Q[str(n)]) for n in Ns], 1)
    s += f'<polyline fill="none" stroke="#1f77b4" stroke-width="1.5" points="{" ".join(f(px(n))+","+f(py(math.exp(a+b*n))) for n in (27,37))}"/>'
    s += f'<polyline fill="none" stroke="#888" stroke-dasharray="5,3" points="{" ".join(f(px(n))+","+f(py(math.exp(a+b*27)*1.37**(n-27))) for n in (27,37))}"/>'
    s += f'<line x1="{x0}" y1="{f(py(2e8))}" x2="{x0+w}" y2="{f(py(2e8))}" stroke="#c00" stroke-dasharray="2,2"/><text x="{x0+4}" y="{f(py(2e8)+11)}" font-size="9" fill="#c00">per-run cap 2e8</text>'
    for n in Ns: s += f'<circle cx="{f(px(n))}" cy="{f(py(Q[str(n)]))}" r="3.5" fill="#1f77b4"/>'
    s += f'<text x="{x0+10}" y="{y0+44}" font-size="10" fill="#1f77b4">dots: R, median of replicate medians; line: OLS base {math.exp(b):.3f}</text><text x="{x0+10}" y="{y0+58}" font-size="10" fill="#555">dashed: slope 1.37 (published MTS)</text>'
    s += '<text x="70" y="12" font-size="11" font-weight="bold">a</text>'
    x1 = 470; px2 = lambda n: x1 + (n - 26) / 12 * w; py2 = lambda p: y0 + h - p / 100 * h
    s += axes(x1, y0, w, h, "N", "replicates with an optimal best seed (%)", [(n, px2(n)) for n in range(28, 38, 2)], [(v, py2(v)) for v in (0, 25, 50, 75, 100)])
    s += f'<line x1="{x1}" y1="{f(py2(50))}" x2="{x1+w}" y2="{f(py2(50))}" stroke="#000" stroke-dasharray="2,3"/><text x="{x1+w-4}" y="{f(py2(50)-4)}" font-size="9" text-anchor="end">registered ceiling rule, 50%</text>'
    cols = {"C-SA-4N": "#1f77b4", "C-SA-40N": "#ff7f0e", "C-SA-400N": "#2ca02c", "C-TABU": "#d62728", "C-RAND": "#9467bd"}
    for i, arm in enumerate(cols):
        sh = A["G_CEIL"]["seeded_arms"][arm]["seed_optimal_share_by_N"]
        s += f'<polyline fill="none" stroke="{cols[arm]}" stroke-width="1.3" points="{" ".join(f(px2(n))+","+f(py2(100*sh[str(n)])) for n in Ns)}"/>'
        s += f'<rect x="{x1+8}" y="{y0+h-98+i*14}" width="10" height="3" fill="{cols[arm]}"/><text x="{x1+22}" y="{y0+h-94+i*14}" font-size="10">{arm}</text>'
    s += f'<text x="{x1}" y="12" font-size="11" font-weight="bold">b</text></svg>'
    return s
def fig2():
    W, H = 800, 330; s = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="sans-serif">'
    x0, y0, w, h = 70, 20, 320, 240; ymax = 0.55; py = lambda v: y0 + h - (v + 0.05) / (ymax + 0.05) * h
    Ns = [5, 6, 7, 8]; P = B["per_N"]
    s += axes(x0, y0, w, h, "N (CZ gates in the transpiled circuit)", "mean-energy gain over uniform (sd units)", [(f"{n} ({P[str(n)]['CZ']})", x0 + (i + .5) / 4 * w) for i, n in enumerate(Ns)], [(v, py(v)) for v in (0, 0.1, 0.2, 0.3, 0.4, 0.5)])
    s += f'<line x1="{x0}" y1="{f(py(0))}" x2="{x0+w}" y2="{f(py(0))}" stroke="#000" stroke-width=".5"/>'
    bw = 18
    for i, n in enumerate(Ns):
        cx = x0 + (i + .5) / 4 * w; p = P[str(n)]
        for j, (v, se, c) in enumerate([(p["g_noiseless"], 0, "#888"), (p["g_hw"], p["se_hw"], "#1f77b4"), (p["g_ctl"], p["se_ctl"], "#ff7f0e")]):
            xx = cx + (j - 1.5) * bw; y1, y2 = sorted([py(0), py(v)])
            s += f'<rect x="{f(xx)}" y="{f(y1)}" width="{bw}" height="{f(y2-y1)}" fill="{c}"/>'
            if se: s += f'<line x1="{f(xx+bw/2)}" y1="{f(py(v-1.96*se))}" x2="{f(xx+bw/2)}" y2="{f(py(v+1.96*se))}" stroke="#000"/>'
    for j, (t, c) in enumerate([("noiseless circuit", "#888"), ("Garnet, encoded", "#1f77b4"), ("Garnet, sign-scrambled control", "#ff7f0e")]):
        s += f'<rect x="{x0+w-190}" y="{y0+8+j*14}" width="10" height="9" fill="{c}"/><text x="{x0+w-176}" y="{y0+16+j*14}" font-size="10">{t}</text>'
    s += '<text x="70" y="12" font-size="11" font-weight="bold">a</text>'
    x1 = 470; sc = B["noiseless_scaling"]; Nn = list(range(5, 21)); px = lambda n: x1 + (n - 4) / 17 * w
    py2 = lambda v: y0 + h - v / 28 * h
    s += axes(x1, y0, w, h, "N", "noiseless, theta = -0.002", [(n, px(n)) for n in range(5, 21, 5)], [(v, py2(v)) for v in (0, 5, 10, 15, 20, 25)])
    s += f'<polyline fill="none" stroke="#ff7f0e" stroke-width="1.5" points="{" ".join(f(px(n))+","+f(py2(sc[str(n)]["-0.002"][1])) for n in Nn)}"/>'
    s += f'<polyline fill="none" stroke="#1f77b4" stroke-width="1.5" points="{" ".join(f(px(n))+","+f(py2(sc[str(n)]["-0.002"][0])) for n in Nn)}"/>'
    s += f'<text x="{x1+10}" y="{y0+18}" font-size="10" fill="#ff7f0e">optimum enrichment r (x uniform)</text><text x="{x1+10}" y="{y0+32}" font-size="10" fill="#1f77b4">mean gain (sd units)</text><text x="{x1}" y="12" font-size="11" font-weight="bold">b</text></svg>'
    return s
(OUT / "fig1_classical_seeds.svg").write_text(fig1()); (OUT / "fig2_quantum_arm.svg").write_text(fig2())
print(len(fig1()), len(fig2()))
