"""检查三参数双量子比特 ansatz 的 statevector 与归一化。"""
import numpy as np
from vqe_utils import statevector, two_qubit_ansatz, two_qubit_parameterized_ansatz

symbolic, symbols = two_qubit_parameterized_ansatz()
print("Parameterized circuit:")
print(symbolic.draw("text"))
print("CNOT has control q0 and target q1; it can correlate the two qubits.")
print("Statevector amplitudes are ordered |q1 q0>: [|00>, |01>, |10>, |11>].\n")
for values in ((0.0, 0.0, 0.0), (np.pi/2, np.pi/3, -np.pi/4), (0.7, -1.2, 2.1)):
    vector = statevector(two_qubit_ansatz(values)).data
    print(f"parameters theta0, theta1, theta2 = {values}")
    print("statevector =", vector)
    print(f"normalization = {np.vdot(vector, vector).real:.12f}")
    print()
