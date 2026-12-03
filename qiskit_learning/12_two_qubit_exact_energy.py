"""用 Pauli 逐项期望值与整体矩阵两种方式计算双量子比特精确能量。"""
import numpy as np
from vqe_utils import TWO_QUBIT_TERMS, direct_matrix_energy, exact_pauli_expectation, two_qubit_ansatz

for parameters in ((0.0, 0.0, 0.0), (np.pi/2, np.pi/3, -np.pi/4), (0.7, -1.2, 2.1)):
    circuit = two_qubit_ansatz(parameters)
    print(f"parameters = {parameters}")
    term_energy = 0.0
    for label, coefficient in TWO_QUBIT_TERMS:
        expectation = exact_pauli_expectation(circuit, label)
        term_energy += coefficient * expectation
        print(f"<{label}> = {expectation:+.10f}; contribution = {coefficient * expectation:+.10f}")
    matrix_energy = direct_matrix_energy(parameters)
    print(f"Pauli-term energy = {term_energy:.12f}")
    print(f"matrix <psi|H|psi> = {matrix_energy:.12f}")
    print("match =", np.allclose(term_energy, matrix_energy))
    print()
