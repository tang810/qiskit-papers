from pathlib import Path
import sys
import unittest
import numpy as np

ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from qec_benchmark.repetition_code import majority_decode, simulate_repetition_code
from qec_benchmark.surface_code import make_rotated_memory_circuit, run_surface_code_experiment


class QecBenchmarkTests(unittest.TestCase):
    def test_repetition_code_corrects_zero_and_one_bit_error(self):
        values = np.array([[0, 0, 0], [1, 0, 0], [0, 1, 0], [0, 0, 1], [1, 1, 0]])
        np.testing.assert_array_equal(majority_decode(values), np.array([0, 0, 0, 0, 1]))

    def test_zero_noise_surface_code_has_zero_decoder_failures(self):
        result = run_surface_code_experiment(distance=3, physical_error_rate=0.0, shots=1000, seed=1)
        self.assertEqual(result.decoded_logical_failures, 0)
        self.assertAlmostEqual(result.logical_error_95_upper_bound, .003)

    def test_decoder_beats_raw_observable_failure_rate_at_low_noise(self):
        result = run_surface_code_experiment(distance=3, physical_error_rate=.004, shots=5000, seed=2)
        self.assertLess(result.logical_error_rate, result.raw_logical_error_rate)

    def test_only_odd_distances_are_accepted(self):
        with self.assertRaises(ValueError):
            make_rotated_memory_circuit(distance=4, rounds=4, physical_error_rate=.001)


if __name__ == "__main__": unittest.main()
