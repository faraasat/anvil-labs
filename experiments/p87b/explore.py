import os, sys, itertools
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from common import *
from qiskit.quantum_info import Statevector
rng=np.random.default_rng(1)
for N in [5,6,7,8]:
    allb=np.array(list(itertools.product([0,1],repeat=N)))  # row index i -> bits big-endian pos0 first
    E=labs_energy(allb); mu=E.mean(); sd=E.std(); Eopt=E.min()
    # statevector index: qiskit little-endian: index = sum b_q 2^q (qubit q = position q)
    idx=np.array([sum(int(b)<<q for q,b in enumerate(row)) for row in allb])
    for th in [-0.0005,-0.001,-0.002,-0.005,-0.01,-0.02,-0.05]:
        qc=dcqo_circuit(N,th,measure=False)
        p=np.abs(Statevector(qc).data)**2; pr=p[idx]
        gain=(mu-(pr*E).sum())/sd
        qs=dcqo_circuit(N,th,scramble_rng=rng,measure=False); ps=np.abs(Statevector(qs).data)**2
        gs=(mu-(ps[idx]*E).sum())/sd
        print(N,th,"gain_sd %.4f ctrl %.4f popt*2^N %.3f"%(gain,gs,pr[E==Eopt].sum()/ (E==Eopt).mean()))
