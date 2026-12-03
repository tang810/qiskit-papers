"""使用精确 statevector 期望值进行三参数双量子比特 VQE 优化。"""
import numpy as np
from scipy.optimize import minimize
from vqe_utils import exact_energy, fidelity, hamiltonian_matrix, save_line_plot, statevector, two_qubit_ansatz

starts = (np.array([0.2, -0.4, 0.7]), np.array([1.1, 2.0, -1.3]), np.array([-2.0, 0.5, 2.4]))
all_runs = []
for start_index, initial in enumerate(starts, 1):
    history = []
    def objective(parameters):
        energy = exact_energy(parameters)
        history.append((np.array(parameters, dtype=float).copy(), energy))
        return energy
    # Powell 不依赖有限差分梯度，在已到达机器精度附近时不会报告 BFGS 的 precision-loss 状态。
    result = minimize(objective, initial, method="Powell", options={"xtol": 1e-10, "ftol": 1e-12, "maxiter": 500})
    all_runs.append((result, history, initial))
    print(f"start {start_index}: initial={initial}, energy={result.fun:.12f}, success={result.success}, evaluations={result.nfev}")

best, best_history, best_initial = min(all_runs, key=lambda item: item[0].fun)
eigenvalues, eigenvectors = np.linalg.eigh(hamiltonian_matrix())
final_vector = statevector(two_qubit_ansatz(best.x)).data
print("\nBest exact VQE result")
print("initial parameters =", best_initial)
print("optimal parameters =", best.x)
print(f"VQE minimum energy = {best.fun:.12f}")
print(f"exact ground-state energy = {eigenvalues[0]:.12f}")
print(f"absolute energy error = {abs(best.fun-eigenvalues[0]):.3e}")
print(f"optimization success = {best.success}; iterations = {best.nit}; energy evaluations = {best.nfev}")
print("final statevector =", final_vector)
print(f"fidelity with exact ground state = {fidelity(final_vector, eigenvectors[:, 0]):.12f}")
calls = np.arange(1, len(best_history)+1)
save_line_plot("results/two_qubit_convergence.png", [(calls, np.array([entry[1] for entry in best_history]), (44,160,44))], "Two-qubit exact VQE convergence", "energy evaluation", "E", legend_labels=("exact statevector energy",))
print("saved results/two_qubit_convergence.png")
