"""Compact SVG versions of the three main-paper figures (small files for upload). Same data as main_figures.py:
results/p87/full/summary.json (N=27-37) and results/p87g/summary.json (N=40-50)."""
import json, math
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; OUT = ROOT / "papers/P87-labs-seed-control/figures"
A = json.load(open(ROOT / "results/p87/full/summary.json")); G = json.load(open(ROOT / "results/p87g/summary.json"))["cells"]
COL = {"R": "#000000", "U": "#E69F00", "UP": "#56B4E9", "SA": "#D55E00"}
f = lambda v: f"{v:.0f}"
DEFS = '<defs><circle id="o" r="3"/><rect id="s" x="-3" y="-3" width="6" height="6"/><path id="t" d="M0-4L4 3H-4Z"/><path id="d" d="M0-4L4 0L0 4L-4 0Z"/></defs>'
def head(w, h): return f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {w} {h}" font-family="sans-serif" font-size="9">' + DEFS
def marker(kind, x, y, col, hollow=False, r=3):
    k = {"o": "o", "s": "s", "^": "t", "D": "d"}[kind]
    return f'<use xlink:href="#{k}" x="{f(x)}" y="{f(y)}" fill="{"#fff" if hollow else col}" stroke="{col}"/>'
def frame(x0, y0, w, h, xt, yt, xl, yl, px, py):
    s = f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="none" stroke="#000"/>'
    for v in xt: s += f'<path d="M{f(px(v))} {y0+h}v4" stroke="#000"/><text x="{f(px(v))}" y="{y0+h+14}" text-anchor="middle">{v}</text>'
    for e in yt: s += f'<path d="M{x0} {f(py(10.0**e))}h-4" stroke="#000"/><text x="{x0-7}" y="{f(py(10.0**e)+3)}" text-anchor="end">1e{e}</text>'
    s += f'<text x="{x0+w/2}" y="{y0+h+28}" text-anchor="middle">{xl}</text><text transform="translate(11 {y0+h/2}) rotate(-90)" text-anchor="middle">{yl}</text>'
    return s
def fig2():
    W, H, x0, y0, w, h = 340, 260, 48, 8, 285, 200
    lo, hi = 5, 10.18; px = lambda n: x0 + (n - 26) / 25 * w; py = lambda v: y0 + h - (math.log10(v) - lo) / (hi - lo) * h
    s = head(W, H) + frame(x0, y0, w, h, [30, 35, 40, 45, 50], range(5, 11), "Sequence length N", "Median evaluations to optimum", px, py)
    s += f'<path d="M{f(px(38.5))} {y0}V{y0+h}" stroke="#999" stroke-dasharray="1 3"/><text x="{f(px(32))}" y="{y0+14}" text-anchor="middle" font-size="8" fill="#444">N = 27 to 37</text><text x="{f(px(45.5))}" y="{y0+14}" text-anchor="middle" font-size="8" fill="#444">N = 40 to 50</text>'
    T = A["per_N_table"]; N1 = range(27, 38); N2 = [40, 42, 44, 46, 48, 50]
    series = [("Random start", "o", COL["R"], [(n, T["R"][str(n)]["Q50_TTS"], False) for n in N1]),
              ("Uniform seed", "s", COL["U"], [(n, T["C-RAND"][str(n)]["Q50_TTS"], False) for n in N1]),
              ("Uniform pool", "^", COL["UP"], [(n, G[f"C-RAND-DIV|{n}"]["km_median"], G[f"C-RAND-DIV|{n}"]["median_censored"]) for n in N2]),
              ("Annealing pool", "D", COL["SA"], [(n, G[f"C-SA-DIV|{n}"]["km_median"], G[f"C-SA-DIV|{n}"]["median_censored"]) for n in N2])]
    for name, k, c, pts in series:
        s += f'<polyline fill="none" stroke="{c}" points="{" ".join(f(px(n))+","+f(py(v)) for n,v,_ in pts)}"/>'
    # random start N=40-50 in black
    pts = [(n, G[f"R|{n}"]["km_median"], G[f"R|{n}"]["median_censored"]) for n in N2]
    s += f'<polyline fill="none" stroke="#000" points="{" ".join(f(px(n))+","+f(py(v)) for n,v,_ in pts)}"/>'
    series.append(("", "o", COL["R"], pts))
    for name, k, c, pts in series:
        for n, v, cen in pts:
            s += marker(k, px(n), py(v), c, hollow=cen)
            if cen: s += f'<path d="M{f(px(n))} {f(py(v)-6)}v-8m-2.5 3l2.5-3l2.5 3" fill="none" stroke="{c}"/>'
    lx, ly = x0 + 190, y0 + h - 62
    for i, (name, k, c, _) in enumerate([s_ for s_ in series if s_[0]]):
        y = ly + i * 13; s += f'<path d="M{lx} {y}h14" stroke="{c}"/>' + marker(k, lx + 7, y, c) + f'<text x="{lx+20}" y="{y+3}">{name}</text>'
    return s + '</svg>'
def fig3():
    W, H, x0, y0, w, h = 340, 240, 48, 8, 285, 190
    lo, hi = 6, 10; px = lambda n: x0 + (n - 39) / 6 * w; py = lambda v: y0 + h - (math.log10(v) - lo) / (hi - lo) * h
    s = head(W, H) + frame(x0, y0, w, h, [40, 42, 44], range(6, 11), "Sequence length N", "Median evaluations to optimum", px, py)
    off = {"R": -0.5, "UP": 0.0, "SA": 0.5}
    for arm, key, k in (("R", "R", "o"), ("UP", "C-RAND-DIV", "^"), ("SA", "C-SA-DIV", "D")):
        for n in (40, 42, 44):
            c = G[f"{key}|{n}"]; m = c["km_median"]; tot = m + c["c_seed"]; x = px(n + off[arm])
            if arm != "R": s += f'<path d="M{f(x)} {f(py(m))}V{f(py(tot))}" stroke="{COL[arm]}"/>' + marker(k, x, py(tot), COL[arm], hollow=True)
            s += marker(k, x, py(m), COL[arm])
    lx, ly = x0 + 8, y0 + 12
    for i, (name, k, c, hol) in enumerate([("Random start", "o", COL["R"], False), ("Uniform pool", "^", COL["UP"], False), ("Annealing pool", "D", COL["SA"], False), ("Median plus seed cost", "o", "#444", True)]):
        xx = lx + (i // 2) * 105; yy = ly + (i % 2) * 13
        s += marker(k, xx + 4, yy, c, hol) + f'<text x="{xx+13}" y="{yy+3}" font-size="8">{name}</text>'
    return s + '</svg>'
def fig4():
    W, H = 340, 300
    def box(x, y, w, h, lines, dash=False):
        s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="#fff" stroke="#000"' + (' stroke-dasharray="4 2"' if dash else '') + '/>'
        for i, t in enumerate(lines): s += f'<text x="{x+w/2}" y="{y+h/2+3-(len(lines)-1)*5.5+i*11}" text-anchor="middle" font-size="8">{t}</text>'
        return s
    s = head(W, H) + '<text x="72" y="12" text-anchor="middle" font-weight="bold">Seed source</text><text x="215" y="12" text-anchor="middle" font-weight="bold">Search</text><text x="300" y="12" text-anchor="middle" font-weight="bold">Outcome</text>'
    src = [("Random start (R)", 0), ("Uniform seed (C-RAND)", 0), ("Annealing seed (C-SA-40N)", 0), ("Annealing pool (C-SA-DIV)", 0), ("Uniform pool (C-RAND-DIV)", 0), ("Quantum circuit", 1), ("Learned model (L-DIV)", 1)]
    for i, (t, d) in enumerate(src):
        y = 22 + i * 36; s += box(4, y, 140, 26, [t], bool(d)) + f'<path d="M144 {y+13}L170 {112+i*11}" stroke="#000"/>'
    s += box(170, 100, 96, 100, ["Memetic", "tabu search", "", "K = 100", "crossover 0.9", "mutation 1/N", "tabu walk"])
    s += '<path d="M266 150h26" stroke="#000"/><path d="M292 146l6 4l-6 4z"/>' + box(298, 128, 38, 44, ["Time to", "solution"])
    s += '<text x="4" y="292" font-size="7.5" fill="#222">Solid boxes: arms of Table 1. Dashed boxes: Online Resource 1 only.</text>'
    return s + '</svg>'
for n, fn in (("fig2_tts_scaling", fig2), ("fig3_seed_cost", fig3), ("fig4_pipeline", fig4)):
    t = fn(); open(OUT / f"{n}.svg", "w").write(t); print(n, len(t))
