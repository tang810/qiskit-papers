"""定义固定的双量子比特 benchmark Hamiltonian 并与 NumPy 矩阵交叉验证。"""
import numpy as np
from vqe_utils import TWO_QUBIT_TERMS, hamiltonian_matrix, hamiltonian_operator

operator = hamiltonian_operator()
qiskit_matrix = operator.to_matrix()
numpy_matrix = hamiltonian_matrix()
print("Pauli terms (left-to-right labels act on q1, q0):")
for label, coefficient in TWO_QUBIT_TERMS:
    print(f"{coefficient:+.15f} * {label}")
print("\nQiskit SparsePauliOp matrix:\n", qiskit_matrix)
print("\nNumPy constructed matrix:\n", numpy_matrix)
print("matrices match =", np.allclose(qiskit_matrix, numpy_matrix))
eigenvalues = np.linalg.eigvalsh(numpy_matrix)
print("eigenvalues =", eigenvalues)
print(f"exact ground-state energy = {eigenvalues[0]:.12f}")
