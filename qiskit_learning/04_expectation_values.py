"""显式计算 Pauli observable 的精确与有限 shots 期望值。"""

from qiskit import QuantumCircuit, transpile
from qiskit.quantum_info import Pauli, Statevector
from qiskit_aer import AerSimulator


SHOTS = 1000


def real_expectation(statevector: Statevector, pauli_label: str) -> float:
    """用 Statevector 与明确写出的 Pauli observable 计算 <psi|A|psi>。"""
    observable = Pauli(pauli_label)
    value = statevector.expectation_value(observable)
    if abs(value.imag) > 1e-12:
        raise ValueError(f"期望值应为实数，实际得到 {value}")
    return float(value.real)


def measured_single_qubit_circuit(prepared: QuantumCircuit, measure_x: bool = False) -> QuantumCircuit:
    """制备单比特态，必要时用 H 旋转到 X 的测量基，再测量 Z basis。"""
    measured = QuantumCircuit(1, 1)
    measured.compose(prepared, inplace=True)
    if measure_x:
        # H X H = Z：测量 X 等价于先施加 H、再进行 computational/Z-basis measurement。
        measured.h(0)
    measured.measure(0, 0)
    return measured


def measured_two_qubit_circuit(prepared: QuantumCircuit, measure_xx: bool = False) -> QuantumCircuit:
    """制备两比特态，必要时对两个比特做 H⊗H 后逐个测量。"""
    measured = QuantumCircuit(2, 2)
    measured.compose(prepared, inplace=True)
    if measure_xx:
        # 对 q0 与 q1 都施加 H，将 X0 X1 的测量转换为 Z-basis parity 测量。
        measured.h(0)
        measured.h(1)
    # q0 写入 c0、q1 写入 c1；counts 字符串按 |q1 q0> 显示。
    measured.measure(0, 0)
    measured.measure(1, 1)
    return measured


def run_counts(circuit: QuantumCircuit) -> dict[str, int]:
    """用当前推荐的 AerSimulator + transpile + backend.run 接口取得 counts。"""
    backend = AerSimulator()
    compiled = transpile(circuit, backend)
    return dict(backend.run(compiled, shots=SHOTS).result().get_counts(compiled))


def z_expectation_from_counts(counts: dict[str, int]) -> float:
    """按 Z 的本征值 |0>→+1、|1>→-1 手动计算 (N0-N1)/shots。"""
    n0 = counts.get("0", 0)
    n1 = counts.get("1", 0)
    return (n0 - n1) / SHOTS


def parity_expectation_from_counts(counts: dict[str, int]) -> float:
    """手动计算两比特 Z⊗Z（或旋转后的 X⊗X）奇偶校验期望值。"""
    # counts 的键是 |q1 q0>：00/11 的 Z 本征值乘积为 +1，01/10 为 -1。
    n00 = counts.get("00", 0)
    n01 = counts.get("01", 0)
    n10 = counts.get("10", 0)
    n11 = counts.get("11", 0)
    return (n00 + n11 - n01 - n10) / SHOTS


def print_single_experiment(number: int, state_name: str, observable: str,
                            prepared: QuantumCircuit, measure_x: bool = False) -> None:
    """报告一个单比特 observable 的精确期望值与手动 shots 估计。"""
    exact = real_expectation(Statevector.from_instruction(prepared), observable)
    counts = run_counts(measured_single_qubit_circuit(prepared, measure_x))
    shot_based = z_expectation_from_counts(counts)
    print(f"Experiment {number}")
    print(f"State = {state_name}")
    print(f"Observable = {observable}")
    print(f"Exact <{observable}> = {exact:.6f}")
    print(f"measurement counts ({SHOTS} shots) = {counts}")
    print(f"Shot-based <{observable}> = {shot_based:.6f}")
    print()


if __name__ == "__main__":
    # QuantumCircuit(1) 创建一个未测量的单量子比特电路，初始态是 |0>。
    zero = QuantumCircuit(1)
    print_single_experiment(1, "|0>", "Z", zero)

    one = QuantumCircuit(1)
    # qc.x(0) 将 q0 从 |0> 翻转为 |1>。
    one.x(0)
    print_single_experiment(2, "|1>", "Z", one)

    plus = QuantumCircuit(1)
    # qc.h(0) 制备 |+> = (|0> + |1>) / sqrt(2)。有限 shots 会带来统计误差。
    plus.h(0)
    print_single_experiment(3, "|+>", "Z", plus)
    print_single_experiment(4, "|+>", "X", plus, measure_x=True)

    bell = QuantumCircuit(2)
    bell.h(0)
    bell.cx(0, 1)
    bell_statevector = Statevector.from_instruction(bell)

    # Qiskit Pauli 标签从左到右对应 q1、q0：IZ 是 Z0，ZI 是 Z1。
    z0_label, z1_label, z0z1_label, x0x1_label = "IZ", "ZI", "ZZ", "XX"
    print("Bell state:")
    print("State = |Phi+> = (|00> + |11>) / sqrt(2)")
    print(f"Observable Z0 = Pauli('{z0_label}')")
    print(f"Exact <Z0> = {real_expectation(bell_statevector, z0_label):.6f}")
    print(f"Observable Z1 = Pauli('{z1_label}')")
    print(f"Exact <Z1> = {real_expectation(bell_statevector, z1_label):.6f}")
    print(f"Observable Z0 Z1 = Pauli('{z0z1_label}')")
    print(f"Exact <Z0 Z1> = {real_expectation(bell_statevector, z0z1_label):.6f}")
    print(f"Observable X0 X1 = Pauli('{x0x1_label}')")
    print(f"Exact <X0 X1> = {real_expectation(bell_statevector, x0x1_label):.6f}")

    zz_counts = run_counts(measured_two_qubit_circuit(bell))
    xx_counts = run_counts(measured_two_qubit_circuit(bell, measure_xx=True))
    print(f"Z0 Z1 measurement counts ({SHOTS} shots) = {zz_counts}")
    print(f"Shot-based <Z0 Z1> = {parity_expectation_from_counts(zz_counts):.6f}")
    print(f"X0 X1 measurement counts after H⊗H ({SHOTS} shots) = {xx_counts}")
    print(f"Shot-based <X0 X1> = {parity_expectation_from_counts(xx_counts):.6f}")
    print()

    # 实际验证 Pauli 字符串顺序：制备 |q1 q0> = |01>，即只对 q0 执行 X。
    ordering_test = QuantumCircuit(2)
    ordering_test.x(0)
    ordering_statevector = Statevector.from_instruction(ordering_test)
    print("Pauli string / qubit ordering verification:")
    print("Test state = |q1 q0> = |01>")
    print(f"<Pauli('ZI')> = {real_expectation(ordering_statevector, 'ZI'):.6f}  (Z acts on q1)")
    print(f"<Pauli('IZ')> = {real_expectation(ordering_statevector, 'IZ'):.6f}  (Z acts on q0)")
