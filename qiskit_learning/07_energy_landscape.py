"""扫描单量子比特 H=Z 的能量地形并保存 PNG。"""
import numpy as np
from qiskit.quantum_info import Pauli
from vqe_utils import save_line_plot, single_qubit_ansatz, statevector

thetas = np.linspace(0, 2*np.pi, 201)
energies = np.array([statevector(single_qubit_ansatz(t)).expectation_value(Pauli("Z")).real for t in thetas])
minimum_index = int(np.argmin(energies))
print(f"sample count = {len(thetas)}")
print(f"discrete minimum: theta={thetas[minimum_index]:.8f}, E={energies[minimum_index]:.8f}")
print("theoretical minimum: theta=pi, E=-1")
save_line_plot("results/energy_landscape.png", [(thetas, energies, (31,119,180)), (thetas, np.cos(thetas), (214,39,40))], "Energy landscape: H=Z", "theta", "E(theta)", (np.pi, -1.0), ("Qiskit statevector", "theory: cos(theta)"))
print("saved results/energy_landscape.png")
