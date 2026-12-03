"""单量子比特的测量实验：|0>、X 门和 H 门。"""

from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator


SHOTS = 1000


def run_measurement_experiment(title: str, apply_gate=None) -> dict[str, int]:
    """建立一个单量子比特电路，施加可选门后测量并返回计数。"""
    # QuantumCircuit(1, 1) 表示 1 个量子比特和 1 个经典比特。
    qc = QuantumCircuit(1, 1)

    if apply_gate is not None:
        apply_gate(qc)

    # measurement 将量子比特的状态投影为经典的 0 或 1，并把结果写入经典比特。
    qc.measure(0, 0)

    # shots=1000 表示将同一个电路独立重复执行 1000 次以统计测量结果。
    backend = AerSimulator()
    compiled_qc = transpile(qc, backend)
    result = backend.run(compiled_qc, shots=SHOTS).result()
    counts = dict(result.get_counts(compiled_qc))

    print(f"{title}")
    print(f"shots = {SHOTS}")
    print(f"measurement counts = {counts}")
    print()
    return counts


def apply_x_gate(qc: QuantumCircuit) -> None:
    # qc.x(0) 表示对索引为 0 的量子比特施加 X（比特翻转）门：|0> 变为 |1>。
    qc.x(0)


def apply_h_gate(qc: QuantumCircuit) -> None:
    # qc.h(0) 表示对索引为 0 的量子比特施加 H（Hadamard）门，生成等权叠加态。
    qc.h(0)


if __name__ == "__main__":
    run_measurement_experiment("实验 A：初始 |0> 直接测量")
    run_measurement_experiment("实验 B：|0> -> X gate -> measurement", apply_x_gate)
    run_measurement_experiment("实验 C：|0> -> H gate -> measurement", apply_h_gate)
