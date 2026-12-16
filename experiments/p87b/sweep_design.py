"""P87b-2 gate-count sweep: first K Eq.7 terms (K prefix of the term list), N=4,5,6, theta=-0.005; noiseless gain per K and CZ count."""
import os, sys, itertools, json
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from common import *
from qiskit.quantum_info import Statevector
from iqm.iqm_client import IQMClient
def prefix_circuit(N, th, K, rng=None, measure=True):
    op = pauli_op(N, 1.0, rng); op = SparsePauliOp(op.paulis[:K], op.coeffs[:K] * th)
    qc = QuantumCircuit(N, N if measure else 0); qc.h(range(N))
    qc.append(PauliEvolutionGate(op, time=1.0, synthesis=LieTrotter(reps=1)), range(N))
    if measure: qc.measure(range(N), range(N))
    return qc
if __name__ == "__main__":
    tok=[l.strip().split("=",1)[1] for l in open(os.path.expanduser("~/.iqm/iqm.env")) if l.startswith("IQM_TOKEN=")][0]
    c=IQMClient.from_url("https://resonance.iqm.tech",quantum_computer="garnet",token=tok); names,cm=garnet_cmap(c)
    out={}
    for N,Ks in [(4,[8]),(5,[6,10,14,20]),(6,[10,20,30,40])]:
        allb=np.array(list(itertools.product([0,1],repeat=N))); E=labs_energy(allb); idx=np.array([sum(int(b)<<q for q,b in enumerate(r)) for r in allb])
        for K in Ks:
            p=np.abs(Statevector(prefix_circuit(N,-0.005,K,measure=False)).data)**2
            g=(E.mean()-(p[idx]*E).sum())/E.std()
            cz=min(transpile_garnet(prefix_circuit(N,-0.005,K),cm,seed=s).count_ops().get('cz',0) for s in range(3))
            out[f"{N}_{K}"]=dict(N=N,K=K,cz=cz,g_noiseless=float(g)); print(N,K,cz,round(g,3))
    json.dump(out,open(os.path.join(os.path.dirname(__file__),"sweep_design.json"),"w"))
