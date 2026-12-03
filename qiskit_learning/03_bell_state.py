"""双量子比特、张量积与 Bell 态的基础实验。"""

from qiskit import QuantumCircuit, transpile
from qiskit.quantum_info import Statevector
from qiskit_aer import AerSimulator


SHOTS = 1000


def format_statevector(statevector: Statevector) -> str:
    """把本例虚部为 0 的复振幅显示为简洁的实数向量。"""
    return "[" + ", ".join(
        f"{amplitude.real:.8f}".rstrip("0").rstrip(".")
        for amplitude in statevector.data
    ) + "]"


def measured_two_qubit_circuit(prepared: QuantumCircuit) -> QuantumCircuit:
    """在已制备的两比特态后加入 q0->c0、q1->c1 的 computational-basis 测量。"""
    measured = QuantumCircuit(2, 2)
    measured.compose(prepared, inplace=True)
    # measurement 把量子态投影到 Z/computational basis，并写入经典比特。
    measured.measure(0, 0)
    measured.measure(1, 1)
    return measured


def normalized_counts(counts: dict[str, int]) -> dict[str, int]:
    """补齐四种 |q1 q0> 输出，方便直接查看所有联合概率。"""
    return {outcome: counts.get(outcome, 0) for outcome in ("00", "01", "10", "11")}


if __name__ == "__main__":
    # QuantumCircuit(2) 表示两个量子比特 q0、q1；此处不创建经典比特，因此不能测量。
    initial = QuantumCircuit(2)
    print("实验 A：初始双量子比特 |00>")
    print("statevector =", format_statevector(Statevector.from_instruction(initial)))
    print()

    h_on_q0 = QuantumCircuit(2)
    # qc.h(0) 对 q0 施加 Hadamard 门。Qiskit statevector 的基矢显示顺序为 |q1 q0>。
    # 所以结果是 (|00> + |01>) / sqrt(2)，向量为 [1/sqrt(2), 1/sqrt(2), 0, 0]。
    h_on_q0.h(0)
    print("实验 B：对 q0 执行 H gate")
    print("statevector =", format_statevector(Statevector.from_instruction(h_on_q0)))
    print()

    bell = h_on_q0.copy()
    # qc.cx(0, 1) 的 control 是 q0、target 是 q1；它把叠加态制备成 Bell 态 |Phi+>。
    bell.cx(0, 1)
    bell_statevector = Statevector.from_instruction(bell)
    print("实验 C：对 q0 -> q1 执行 CX，得到 Bell state |Phi+>")
    print("Bell state statevector =", format_statevector(bell_statevector))
    print()

    bell_measured = measured_two_qubit_circuit(bell)
    print("Bell state circuit（测量结果的字符串按 |q1 q0> 显示）：")
    print(bell_measured.draw("text"))
    print()

    # shots=1000 表示对该电路独立重复测量 1000 次，用 counts 估计联合概率。
    backend = AerSimulator()
    compiled = transpile(bell_measured, backend)
    raw_counts = dict(backend.run(compiled, shots=SHOTS).result().get_counts(compiled))
    counts = normalized_counts(raw_counts)

    print(f"{SHOTS} shots measurement counts = {counts}")
    print("P(00) = {:.3f}".format(counts["00"] / SHOTS))
    print("P(01) = {:.3f}".format(counts["01"] / SHOTS))
    print("P(10) = {:.3f}".format(counts["10"] / SHOTS))
    print("P(11) = {:.3f}".format(counts["11"] / SHOTS))
