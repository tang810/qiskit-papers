"""用经典优化器最小化量子 statevector 给出的单比特能量。"""
import numpy as np
from scipy.optimize import minimize
from qiskit.quantum_info import Pauli
from vqe_utils import save_line_plot, single_qubit_ansatz, statevector

history = []
def objective(x):
    theta = float(x[0])
    energy = float(statevector(single_qubit_ansatz(theta)).expectation_value(Pauli("Z")).real)
    history.append((theta, energy))
    return energy

initial = np.array([0.35])
result = minimize(objective, initial, method="BFGS", options={"gtol": 1e-10})
calls = np.arange(1, len(history)+1)
energies = np.array([entry[1] for entry in history])
print(f"initial theta = {initial[0]:.8f}")
print(f"optimal theta = {result.x[0]:.8f} (mod 2pi = {result.x[0] % (2*np.pi):.8f})")
print(f"minimum energy = {result.fun:.10f}")
print(f"iterations = {result.nit}; energy evaluations = {result.nfev}; converged = {result.success}")
save_line_plot("results/single_qubit_convergence.png", [(calls, energies, (31,119,180))], "Single-qubit VQE convergence", "energy evaluation", "E", legend_labels=("exact statevector energy",))
print("saved results/single_qubit_convergence.png")
