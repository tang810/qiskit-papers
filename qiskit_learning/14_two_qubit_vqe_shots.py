"""以显式 basis rotation 与 counts 手动估计固定双量子比特态的 Pauli 能量。"""
import numpy as np
from vqe_utils import exact_energy, save_line_plot, shot_energy

parameters = np.array([0.12, 2.03, -1.12])
exact = exact_energy(parameters)
print("fixed parameters =", parameters)
print(f"exact energy = {exact:.12f}\n")
shots_values = (100, 1000, 10000)
energies, errors = [], []
for shots in shots_values:
    energy, expectations, counts = shot_energy(parameters, shots=shots, seed=20260921)
    error = abs(energy - exact)
    energies.append(energy); errors.append(error)
    print(f"shots = {shots}")
    print("manual Pauli expectations =", expectations)
    print("measurement counts =", counts)
    print(f"shot-based energy = {energy:.12f}; absolute error = {error:.12f}\n")

save_line_plot("results/shots_comparison.png", [(np.array(shots_values, dtype=float), np.array(energies), (255,127,14)), (np.array(shots_values, dtype=float), np.full(3, exact), (31,119,180))], "Shots comparison: exact vs manual Pauli energy", "shots", "energy", legend_labels=("manual shots energy", "exact energy"))
print("saved results/shots_comparison.png")
