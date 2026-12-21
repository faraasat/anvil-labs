"""P87o-5: multi-instance replication of the maximum-cut / spin-glass study (registered in docs/phases/p87o-multi-instance.md).
Runs the cases of experiments/p87j/maxcut.py (MC) or sg.py (SG) on instance k (k>=1) of size n.
usage: python multi.py PROB(mc|sg) CASE(gen|bar|mts|saw) K N [same options as maxcut.py]"""
import sys, os, importlib
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "p87j"))
prob, case, k = sys.argv[1], sys.argv[2], int(sys.argv[3]); argv = sys.argv[4:]
mod = importlib.import_module({"mc": "maxcut", "sg": "sg"}[prob])
base = {"mc": 20270100, "sg": 20270200}[prob] + 1000 * k
mod.inst = lambda n, gseed=None: mod.gen3reg(n, base + n)
sys.argv = ["x", case] + argv
mod.main()
