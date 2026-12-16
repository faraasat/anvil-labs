"""P87b shared code: LABS energy, Eq. 7 term list (same index reading as scripts/p87/dcqo.py), DCQO l=1 circuit, Garnet transpile."""
import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit.quantum_info import SparsePauliOp
from qiskit.synthesis import LieTrotter
from qiskit.circuit.library import PauliEvolutionGate
from qiskit.transpiler import CouplingMap


def labs_energy(bits):
    """bits: array (..., N) of 0/1 with position i = column i; spin = 1-2b."""
    s = 1 - 2 * np.asarray(bits, dtype=np.int64)
    N = s.shape[-1]
    E = np.zeros(s.shape[:-1], dtype=np.int64)
    for k in range(1, N):
        c = (s[..., : N - k] * s[..., k:]).sum(-1)
        E += c * c
    return E


def eq7_terms(N):
    """(coef, p, zs) 0-based; h=-1 included; 2-body index read i+2k (logged fact in docs/phases/p87-labs-seed-control.md)."""
    T = []
    for i in range(1, N - 1):
        for k in range(1, (N - i) // 2 + 1):
            j = i + 2 * k
            T.append((-4, i - 1, (j - 1,)))
            T.append((-4, j - 1, (i - 1,)))
    for i in range(1, N - 2):
        for t in range(1, (N - i - 1) // 2 + 1):
            for k in range(t + 1, N - i - t + 1):
                quart = [i, i + t, i + k, i + k + t]
                for p in quart:
                    T.append((-8, p - 1, tuple(q - 1 for q in quart if q != p)))
    return T


def pauli_op(N, theta, scramble_rng=None):
    labels, coefs = [], []
    for c, p, zs in eq7_terms(N):
        lab = ["I"] * N
        lab[p] = "Y"
        for q in zs:
            lab[q] = "Z"
        labels.append("".join(lab[::-1]))  # qiskit: rightmost = qubit 0
        s = 1.0 if scramble_rng is None else float(scramble_rng.choice([-1.0, 1.0]))
        coefs.append(s * c * theta)
    return SparsePauliOp(labels, coefs)


def dcqo_circuit(N, theta, scramble_rng=None, measure=True):
    """|+>^N, one first-order Trotter step of exp(-i theta B). scramble_rng: random sign per term (matched control, same Pauli strings)."""
    qc = QuantumCircuit(N, N if measure else 0)
    qc.h(range(N))
    op = pauli_op(N, 1.0, scramble_rng)
    op = SparsePauliOp(op.paulis, op.coeffs * theta)
    qc.append(PauliEvolutionGate(op, time=1.0, synthesis=LieTrotter(reps=1)), range(N))
    if measure:
        qc.measure(range(N), range(N))
    return qc


def garnet_cmap(client):
    arch = client.get_static_quantum_architecture()
    names = list(arch.qubits)
    idx = {q: i for i, q in enumerate(names)}
    cm = CouplingMap([[idx[u], idx[v]] for u, v in arch.connectivity] + [[idx[v], idx[u]] for u, v in arch.connectivity])
    return names, cm


def transpile_garnet(qc, cm, seed=7, level=3):
    return transpile(qc, basis_gates=["r", "cz"], coupling_map=cm, optimization_level=level, seed_transpiler=seed)
