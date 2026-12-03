"""将 exact diagonalization 与重新执行的 exact VQE 优化放在同一最终摘要中。"""
import numpy as np
from scipy.optimize import minimize
from vqe_utils import exact_energy, fidelity, hamiltonian_matrix, save_line_plot, statevector, two_qubit_ansatz

matrix = hamiltonian_matrix()
eigenvalues, eigenvectors = np.linalg.eigh(matrix)
history = []
def objective(parameters):
    energy = exact_energy(parameters)
    history.append(energy)
    return energy

initial = np.array([0.2, -0.4, 0.7])
result = minimize(objective, initial, method="Powell", options={"xtol": 1e-10, "ftol": 1e-12, "maxiter": 500})
final_vector = statevector(two_qubit_ansatz(result.x)).data
absolute_error = abs(result.fun - eigenvalues[0])
relative_error = absolute_error / max(abs(eigenvalues[0]), 1e-15)
print("Final exact-diagonalization comparison")
print("all exact eigenvalues =", eigenvalues)
print(f"exact ground-state energy = {eigenvalues[0]:.12f}")
print(f"VQE ground-state energy = {result.fun:.12f}")
print(f"absolute energy error = {absolute_error:.3e}")
print(f"relative energy error = {relative_error:.3e}")
print(f"state fidelity = {fidelity(final_vector, eigenvectors[:, 0]):.12f}")
print("optimal parameters =", result.x)
print(f"iterations = {result.nit}; energy evaluations = {result.nfev}; success = {result.success}")
calls = np.arange(1, len(history)+1)
save_line_plot("results/final_comparison.png", [(calls, np.array(history), (148,103,189)), (calls, np.full(len(calls), eigenvalues[0]), (214,39,40))], "Final VQE vs exact ground energy", "energy evaluation", "energy", legend_labels=("VQE energy", "exact ground energy"))
print("saved results/final_comparison.png")
