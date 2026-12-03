"""单量子比特的 statevector 实验：不做测量，直接查看量子态振幅。"""

from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector


def format_real_amplitudes(statevector: Statevector) -> str:
    """将本例的实数振幅显示为简洁的学习用向量格式。"""
    # Statevector.data 的元素本质上是复数；本例虚部均为 0，因此只显示实部。
    return "[" + ", ".join(f"{amplitude.real:.8f}".rstrip("0").rstrip(".")
                            for amplitude in statevector.data) + "]"


def display_statevector(title: str, circuit: QuantumCircuit) -> None:
    # statevector 保存量子态的复振幅；它不同于 measurement counts，后者是多次测量的次数统计。
    statevector = Statevector.from_instruction(circuit)
    print(title)
    print(format_real_amplitudes(statevector))
    print()


if __name__ == "__main__":
    # QuantumCircuit(1) 表示只创建 1 个量子比特；这里不需要经典比特，因为不做 measurement。
    initial_circuit = QuantumCircuit(1)
    display_statevector("初始状态 |0> 的 statevector：", initial_circuit)

    h_circuit = QuantumCircuit(1)
    # qc.h(0) 表示对第 0 个量子比特施加 H 门，得到 (|0> + |1>) / sqrt(2)。
    h_circuit.h(0)
    display_statevector("H|0> = (|0> + |1>)/sqrt(2) 的 statevector：", h_circuit)
