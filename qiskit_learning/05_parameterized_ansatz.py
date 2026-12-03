"""验证单量子比特参数化 ansatz：|psi(theta)> = Ry(theta)|0>。"""

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit import Parameter
from qiskit.quantum_info import Statevector


def format_statevector(vector: np.ndarray) -> str:
    """将本例的实数振幅以稳定、易读的格式输出。"""
    return "[" + ", ".join(
        f"{amplitude.real:.8f}".rstrip("0").rstrip(".")
        for amplitude in vector
    ) + "]"


if __name__ == "__main__":
    # Parameter 创建符号参数；同一个线路可在之后绑定多个 theta 数值。
    theta = Parameter("theta")
    # QuantumCircuit(1) 创建一个量子比特 q0，默认初始状态为 |0>。
    qc = QuantumCircuit(1)
    # qc.ry(theta, 0) 对 q0 施加参数为 theta 的 Y 轴旋转门。
    qc.ry(theta, 0)

    parameter_values = (0, np.pi / 2, np.pi, 2 * np.pi)
    for theta_value in parameter_values:
        # assign_parameters 将符号参数绑定为数值，返回可用于模拟的无参数电路。
        bound_qc = qc.assign_parameters({theta: theta_value})
        qiskit_statevector = Statevector.from_instruction(bound_qc).data

        # Ry(theta)|0> = cos(theta/2)|0> + sin(theta/2)|1>。
        theoretical_statevector = np.array(
            [np.cos(theta_value / 2), np.sin(theta_value / 2)], dtype=complex
        )
        matches_theory = np.allclose(qiskit_statevector, theoretical_statevector)

        print(f"theta = {theta_value:.12g}")
        print("Qiskit statevector   =", format_statevector(qiskit_statevector))
        print("Theory statevector   =", format_statevector(theoretical_statevector))
        print("np.allclose result   =", matches_theory)
        print()

    # theta = 2*pi 时向量为 -|0>。它与 |0> 仅相差 global phase -1，
    # 因而任意 measurement 的概率分布与 |0> 完全相同。
