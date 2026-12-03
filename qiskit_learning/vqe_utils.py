"""VQE 学习脚本共用的小工具：ansatz、Pauli 哈密顿量、手动测量与 PNG 作图。"""

from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")  # 在非交互式终端中稳定生成 PNG，不弹出窗口。
import matplotlib.pyplot as plt
from qiskit import QuantumCircuit, transpile
from qiskit.circuit import Parameter
from qiskit.quantum_info import Pauli, SparsePauliOp, Statevector
from qiskit_aer import AerSimulator


TWO_QUBIT_TERMS = (
    ("II", -1.052373245772859),
    ("ZI", 0.39793742484318045),
    ("IZ", -0.39793742484318045),
    ("ZZ", -0.01128010425623538),
    ("XX", 0.18093119978423156),
)
PAULI_MATRICES = {
    "I": np.eye(2, dtype=complex),
    "X": np.array([[0, 1], [1, 0]], dtype=complex),
    "Z": np.array([[1, 0], [0, -1]], dtype=complex),
}


def single_qubit_ansatz(theta: float) -> QuantumCircuit:
    """返回 |psi(theta)> = Ry(theta)|0>。"""
    qc = QuantumCircuit(1)
    qc.ry(float(theta), 0)
    return qc


def two_qubit_parameterized_ansatz() -> tuple[QuantumCircuit, tuple[Parameter, Parameter, Parameter]]:
    """返回 3 参数线路：Ry(t0)q0、Ry(t1)q1、CX(0,1)、Ry(t2)q1。"""
    theta0, theta1, theta2 = Parameter("theta0"), Parameter("theta1"), Parameter("theta2")
    qc = QuantumCircuit(2)
    qc.ry(theta0, 0)
    qc.ry(theta1, 1)
    qc.cx(0, 1)
    qc.ry(theta2, 1)
    return qc, (theta0, theta1, theta2)


def two_qubit_ansatz(parameters: np.ndarray | list[float] | tuple[float, ...]) -> QuantumCircuit:
    """绑定 3 个实数参数，得到可用于 Statevector 或测量的两比特 ansatz。"""
    qc, symbols = two_qubit_parameterized_ansatz()
    values = np.asarray(parameters, dtype=float)
    if values.shape != (3,):
        raise ValueError("two_qubit_ansatz 需要恰好 3 个参数")
    return qc.assign_parameters(dict(zip(symbols, values)))


def statevector(circuit: QuantumCircuit) -> Statevector:
    """计算无测量电路的精确 statevector。"""
    return Statevector.from_instruction(circuit)


def pauli_matrix(label: str) -> np.ndarray:
    """按 Qiskit 标签的 |q1 q0> 左到右顺序构造矩阵。"""
    result = PAULI_MATRICES[label[0]]
    for letter in label[1:]:
        result = np.kron(result, PAULI_MATRICES[letter])
    return result


def hamiltonian_operator() -> SparsePauliOp:
    """返回固定 benchmark Hamiltonian 的 Qiskit SparsePauliOp。"""
    return SparsePauliOp.from_list(list(TWO_QUBIT_TERMS))


def hamiltonian_matrix() -> np.ndarray:
    """由同一 Pauli 系数显式构造 4×4 NumPy 矩阵。"""
    return sum(coefficient * pauli_matrix(label) for label, coefficient in TWO_QUBIT_TERMS)


def exact_pauli_expectation(circuit: QuantumCircuit, label: str) -> float:
    """以 statevector 计算明确 Pauli 项的精确期望值。"""
    value = statevector(circuit).expectation_value(Pauli(label))
    return float(np.real_if_close(value))


def exact_energy(parameters: np.ndarray | list[float] | tuple[float, ...]) -> float:
    """逐项求和计算固定双量子比特 Hamiltonian 的精确能量。"""
    qc = two_qubit_ansatz(parameters)
    return float(sum(coefficient * exact_pauli_expectation(qc, label)
                     for label, coefficient in TWO_QUBIT_TERMS))


def direct_matrix_energy(parameters: np.ndarray | list[float] | tuple[float, ...]) -> float:
    """使用 <psi|H|psi> 的整体 NumPy 矩阵计算能量，用于交叉验证。"""
    vector = statevector(two_qubit_ansatz(parameters)).data
    return float(np.real_if_close(np.vdot(vector, hamiltonian_matrix() @ vector)))


def measurement_circuit(circuit: QuantumCircuit, label: str) -> QuantumCircuit:
    """为 Pauli label 添加显式 basis rotation 与 computational-basis measurement。"""
    n_qubits = circuit.num_qubits
    measured = QuantumCircuit(n_qubits, n_qubits)
    measured.compose(circuit, inplace=True)
    # 标签最左边是 q(n-1)，故 label 的索引 i 对应量子比特 n-1-i。
    for index, letter in enumerate(label):
        qubit = n_qubits - 1 - index
        if letter == "X":
            measured.h(qubit)  # H X H = Z：用 H 后的 Z basis 测量 X。
        elif letter not in ("I", "Z"):
            raise ValueError(f"只支持 I、X、Z，本次得到 {letter}")
    for qubit in range(n_qubits):
        measured.measure(qubit, qubit)
    return measured


def run_counts(circuit: QuantumCircuit, shots: int, seed: int) -> dict[str, int]:
    """以给定 seed 运行 AerSimulator，确保 shots 实验可复现。"""
    backend = AerSimulator()
    compiled = transpile(circuit, backend)
    return dict(backend.run(compiled, shots=shots, seed_simulator=seed).result().get_counts(compiled))


def pauli_expectation_from_counts(counts: dict[str, int], label: str, shots: int) -> float:
    """按每个结果的 Pauli 本征值乘积，手动由 counts 计算期望值。"""
    if set(label) == {"I"}:
        return 1.0
    total = 0
    for outcome, count in counts.items():
        eigenvalue = 1
        # outcome 与 label 都按 q(n-1)...q0 左到右；I 不影响本征值。
        for bit, letter in zip(outcome.replace(" ", ""), label):
            if letter != "I" and bit == "1":
                eigenvalue *= -1
        total += eigenvalue * count
    return total / shots


def shot_pauli_expectation(circuit: QuantumCircuit, label: str, shots: int, seed: int) -> tuple[float, dict[str, int]]:
    """显式旋转基、测量，并从 counts 手动返回一个 Pauli 项期望值。"""
    if set(label) == {"I"}:
        return 1.0, {}
    counts = run_counts(measurement_circuit(circuit, label), shots, seed)
    return pauli_expectation_from_counts(counts, label, shots), counts


def shot_energy(parameters: np.ndarray | list[float] | tuple[float, ...], shots: int, seed: int) -> tuple[float, dict[str, float], dict[str, dict[str, int]]]:
    """手动测量每一个非 I Pauli 项并按系数求和。"""
    qc = two_qubit_ansatz(parameters)
    expectations, all_counts = {}, {}
    for offset, (label, coefficient) in enumerate(TWO_QUBIT_TERMS):
        expectation, counts = shot_pauli_expectation(qc, label, shots, seed + offset)
        expectations[label] = expectation
        all_counts[label] = counts
    energy = sum(dict(TWO_QUBIT_TERMS)[label] * value for label, value in expectations.items())
    return float(energy), expectations, all_counts


def fidelity(vector_a: np.ndarray, vector_b: np.ndarray) -> float:
    """返回纯态保真度 |<a|b>|²，并消除微小浮点超界。"""
    value = abs(np.vdot(vector_a, vector_b)) ** 2
    return float(np.clip(value.real, 0.0, 1.0))


def save_line_plot(path: str | Path, lines: list[tuple[np.ndarray, np.ndarray, tuple[int, int, int]]],
                   title: str, x_label: str, y_label: str, point: tuple[float, float] | None = None,
                   legend_labels: tuple[str, ...] | None = None) -> None:
    """以 Matplotlib 生成含标题、坐标轴、网格和图例的标准 PNG。"""
    figure, axis = plt.subplots(figsize=(9, 5.6), dpi=120)
    for index, (x_values, y_values, colour) in enumerate(lines):
        label = legend_labels[index] if legend_labels else f"series {index + 1}"
        axis.plot(x_values, y_values, color=np.asarray(colour) / 255, linewidth=2, label=label)
    if point is not None:
        axis.scatter(*point, color="black", zorder=5, label="theoretical minimum")
    axis.set_title(title)
    axis.set_xlabel(x_label)
    axis.set_ylabel(y_label)
    axis.grid(True, alpha=0.3)
    axis.legend()
    figure.tight_layout()
    figure.savefig(path, format="png")
    plt.close(figure)
