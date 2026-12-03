"""完整单量子比特 VQE：优化、精确对角化、能量误差与 fidelity。"""
import numpy as np
from scipy.optimize import minimize
from qiskit.quantum_info import Pauli
from vqe_utils import fidelity, single_qubit_ansatz, statevector

history = []
def objective(x):
    energy = float(statevector(single_qubit_ansatz(x[0])).expectation_value(Pauli("Z")).real)
    history.append((float(x[0]), energy)); return energy

result = minimize(objective, [0.61], method="BFGS", options={"gtol": 1e-10})
hamiltonian = np.array([[1, 0], [0, -1]], dtype=complex)
eigenvalues, eigenvectors = np.linalg.eigh(hamiltonian)
exact_energy = float(eigenvalues[0]); exact_ground = eigenvectors[:, 0]
final_state = statevector(single_qubit_ansatz(result.x[0])).data
print(f"optimal theta = {result.x[0]:.10f} (mod 2pi = {result.x[0]%(2*np.pi):.10f})")
print(f"VQE energy = {result.fun:.12f}; exact ground energy = {exact_energy:.12f}")
print(f"absolute energy error = {abs(result.fun-exact_energy):.3e}")
print(f"final statevector = {final_state}")
print(f"fidelity with |1> ground state = {fidelity(final_state, exact_ground):.12f}")
print(f"iterations = {result.nit}; energy evaluations = {result.nfev}; converged = {result.success}")
