"""不依赖 pytest 的 VQE 项目自动化验收。"""
import unittest
import numpy as np
from scipy.optimize import minimize
from qiskit.quantum_info import Pauli
from vqe_utils import (direct_matrix_energy, exact_energy, fidelity, hamiltonian_matrix,
                       hamiltonian_operator, shot_energy, single_qubit_ansatz, statevector,
                       two_qubit_ansatz)


class TestVQE(unittest.TestCase):
    def test_ry_statevector_matches_theory(self):
        theta = np.pi / 3
        actual = statevector(single_qubit_ansatz(theta)).data
        theory = np.array([np.cos(theta / 2), np.sin(theta / 2)], dtype=complex)
        self.assertTrue(np.allclose(actual, theory))

    def test_z_expectation_is_cosine(self):
        for theta in (0, np.pi / 2, np.pi, 1.7):
            value = statevector(single_qubit_ansatz(theta)).expectation_value(Pauli("Z")).real
            self.assertAlmostEqual(value, np.cos(theta), places=12)

    def test_qiskit_and_numpy_hamiltonian_matrices_match(self):
        self.assertTrue(np.allclose(hamiltonian_operator().to_matrix(), hamiltonian_matrix()))

    def test_term_energy_and_matrix_energy_match(self):
        parameters = np.array([0.7, -1.2, 2.1])
        self.assertAlmostEqual(exact_energy(parameters), direct_matrix_energy(parameters), places=12)

    def test_exact_eigenvalues_are_sorted_and_ground_is_known(self):
        values = np.linalg.eigvalsh(hamiltonian_matrix())
        self.assertTrue(np.all(np.diff(values) >= 0))
        self.assertAlmostEqual(values[0], -1.857275030202, places=10)

    def test_single_qubit_vqe_reaches_minus_one(self):
        result = minimize(lambda x: statevector(single_qubit_ansatz(x[0])).expectation_value(Pauli("Z")).real,
                          [0.35], method="BFGS")
        self.assertLess(result.fun, -0.999999)

    def test_two_qubit_vqe_energy_near_exact_ground(self):
        result = minimize(exact_energy, [0.2, -0.4, 0.7], method="Powell",
                          options={"xtol": 1e-8, "ftol": 1e-10, "maxiter": 300})
        ground = np.linalg.eigvalsh(hamiltonian_matrix())[0]
        self.assertLess(abs(result.fun - ground), 1e-8)

    def test_final_state_is_normalized(self):
        vector = statevector(two_qubit_ansatz([0.7, -1.2, 2.1])).data
        self.assertAlmostEqual(np.vdot(vector, vector).real, 1.0, places=12)

    def test_fidelity_in_unit_interval(self):
        vector_a = statevector(two_qubit_ansatz([0.1, 0.2, 0.3])).data
        vector_b = statevector(two_qubit_ansatz([-0.4, 0.5, 0.6])).data
        value = fidelity(vector_a, vector_b)
        self.assertGreaterEqual(value, 0.0)
        self.assertLessEqual(value, 1.0)

    def test_shots_estimation_has_reasonable_error(self):
        parameters = np.array([0.12, 2.03, -1.12])
        shot_value, _, _ = shot_energy(parameters, shots=10000, seed=20260921)
        self.assertLess(abs(shot_value - exact_energy(parameters)), 0.04)


if __name__ == "__main__":
    unittest.main(verbosity=2)
