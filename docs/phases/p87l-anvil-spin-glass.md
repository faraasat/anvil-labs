# P87l: ANVIL on a third problem, ±J spin glass on random 3-regular graphs (registered 2026-12-20, before any run)
Verdict: pending.
Same design as P87k (docs/phases/p87k-anvil-second-problem.md), changed only in the energy: E = sum over edges of w_ij s_i s_j with w_ij = ±1 fair coin (experiments/p87j/sg.py, graph seed 20270200 + n). Exact optimum by CP-SAT with a proof flag; lengths whose optimum is not proven within 30 min are dropped and reported.
Fit n = 60..200 step 20, blind n = 110, 150, 190, 230, masters 20270201 (p), 20270202 (random start), 20270203 (walk), 20270204 (blind). Predictions from experiments/p87j/predict_mc.py are written to predictions.json with a UTC timestamp and sha256 on the VM before any blind run starts (pipeline.sh) and copied to results/p87l_predictions.json unchanged.
Scoring and kill rule as P87k. Sanity check before the blind phase: sg.py exact optimum equals brute force at n=16.
