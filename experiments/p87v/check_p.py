"""stop unless the reduced circuit reproduces P87n: python check_p.py N DIR"""
import json, sys
N, D = sys.argv[1:3]; k = json.load(open("known_p.json"))[N]; q = json.load(open(f"{D}/q_{N}.json")); print(N, "p", q["p_q"], "known", k["p_q"], "gain", q["gain"], k["gain"], "norm", q["norm"])
assert abs(q["p_q"] / k["p_q"] - 1) < 0.01 and q["n_opt"] == k["n_opt"] and abs(q["gain"] - k["gain"]) < 1e-3 and abs(q["norm"] - 1) < 1e-3
