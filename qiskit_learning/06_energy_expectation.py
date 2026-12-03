"""验证 Ry(theta)|0> 在 H=Z 下的精确能量 E(theta)=cos(theta)。"""
import numpy as np
from qiskit.quantum_info import Pauli
from vqe_utils import single_qubit_ansatz, statevector

for theta in (0, np.pi/2, np.pi, 3*np.pi/2, 2*np.pi):
    energy = statevector(single_qubit_ansatz(theta)).expectation_value(Pauli("Z")).real
    print(f"theta={theta:.12g}, Qiskit E={energy:.8f}, cos(theta)={np.cos(theta):.8f}, match={np.allclose(energy, np.cos(theta))}")
