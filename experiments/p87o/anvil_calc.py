"""ANVIL calculator. Inputs: p (optimum probability per sample), c (evaluations per sample), T0 (random-start median, evaluations),
K (pool size, evaluations to form the pool), q (target probability, default 0.5).
Outputs: exact sample count S_q, ratio R = ln2*c/(p*T0), break-even cost c* = (T0-K)/S_q, and a verdict.
Verdicts: 'pays' = the assumption-free sufficient condition ln2*c/p + c + K < T0 holds;
'cannot pay' = the necessary condition fails (valid under assumptions A and B of Section 2.3);
'unresolved' = in between.  Usage: python anvil_calc.py P C T0 [K] [q]"""
import math, sys
def anvil(p, c, T0, K=0.0, q=0.5):
    a = -math.log1p(-p)
    Sq = math.ceil(math.log(1 - q) / math.log1p(-p))
    S_half = math.ceil(math.log(0.5) / math.log1p(-p))
    R = math.log(2) * c / (p * T0)
    cstar = (T0 - K) / S_half
    if math.log(2) * c / p + c + K < T0: v = "pays"
    elif c * math.log(2) >= T0 * a: v = "cannot pay (necessary condition fails, under A and B)"
    else: v = "unresolved"
    return dict(S_q=Sq, R=R, c_star=cstar, verdict=v, charged_cost_at_S_q=Sq * c + K)
if __name__ == "__main__":
    a = [float(x) for x in sys.argv[1:]]
    if len(a) < 3: sys.exit(__doc__)
    r = anvil(*a)
    for k, v in r.items(): print(f"{k}: {v:.6g}" if isinstance(v, float) else f"{k}: {v}")
